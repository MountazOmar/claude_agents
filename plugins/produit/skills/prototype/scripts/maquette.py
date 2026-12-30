#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6", "websockets>=13"]
# ///
"""Vérifie la maquette d'un produit et en tire des images à regarder.

Lit dans le projet :
- produit/maquette/maquette.html : un écran par élément de classe « ecran », reliés entre eux par des liens ;
- produit/fonctions.yaml : les étapes du parcours et les fonctions que la maquette doit montrer.

Contrôle d'abord le fichier : chaque étape a son écran, chaque lien mène quelque part, tout se rejoint depuis le
départ, et rien ne vient d'Internet. Ouvre ensuite chaque écran dans Firefox, sans fenêtre et coupé d'Internet, à la
largeur de deux téléphones (ou d'un ordinateur) : ce qui dépasse, ce qui est trop pâle, trop petit ou hors de vue.
Les images vont dans produit/maquette/captures/, que git ignore.

Avec --nouvelle, crée la maquette à partir de la page de base, sans jamais remplacer un fichier.
Avec --servir, la montre aux téléphones du même réseau jusqu'à Ctrl+C. Ce fichier est le seul servi.

Codes de sortie : 0 s'il n'y a rien à corriger ; 1 sinon ; 2 si le dossier n'est pas un projet, n'a pas de
produit/fonctions.yaml, ou n'a pas encore de maquette.

Usage : uv run maquette.py [--dossier <projet>] [--nouvelle | --servir | --sans-navigateur | --ecrans "noter velo"]
"""

from __future__ import annotations

import argparse
import base64
import html
import itertools
import json
import os
import queue
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import unicodedata
import zlib
from collections import Counter
from contextlib import contextmanager, suppress
from dataclasses import dataclass, field
from html.parser import HTMLParser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import yaml

FONCTIONS = "produit/fonctions.yaml"
MAQUETTE = "produit/maquette/maquette.html"
CAPTURES = "produit/maquette/captures"
BASE = Path(__file__).resolve().parents[1] / "assets/base.html"
MESURES = Path(__file__).resolve().with_name("mesurer.js")

TELEPHONES = ((390, 844), (360, 740))  # le premier sert aussi aux images ; 360 px est la largeur la plus courante
ORDINATEUR = ((1280, 800),)
HAUTEUR_IMAGE = 1400                   # au-delà, l'image d'un écran est coupée
PAR_PLANCHE = 4                        # quatre téléphones de front tiennent dans une image lisible
PORT = 8410
ATTENTE = 20                           # secondes laissées à Firefox pour répondre

ID_ECRAN = re.compile(r"[a-z][a-z0-9-]*")
ID_ETAPE = re.compile(r"P-\d+")
ID_FONCTION = re.compile(r"F-\d{2,}")
VENU_D_AILLEURS = re.compile(r"""url\(\s*["']?(?!data:|#)([^"')]+)|@import\s+([^;]+)""")
RESTE = re.compile(r"\b(?:[Ll]orem|[Ii]psum|TODO|FIXME|XXX+)\b|\{\{|\[(?:…|\.\.\.|[^\][]*\bà (?:compléter|remplacer)[^\][]*)\]")
SANS_NOM = re.compile(r"\b(?i:client|cliente|utilisateur|utilisatrice|produit|enfant|élève|société|entreprise|article|user|customer|item)"
                      r" (?:n° ?)?(?:\d{1,2}|[A-Z])\b")  # « Client A », pas « le client a payé »
NUMERO = re.compile(r"(?<![\w.,-])(?!\d\d[ .-]\d\d[ .-]20\d\d\b)(?:\+|0)\d(?:[ .-]?\d){7,13}(?![\w-])")  # ni « 06.01.2027 18 h »

# Ce que mesurer.js relève : faut-il corriger, et comment le dire
CONSTATS = {
    "débordement": (True, "la page fait {valeur} px de large pour un écran de {voulu}, à cause de {ou}{texte}"),
    "contraste": (True, "texte trop pâle, contraste de {valeur} pour {voulu} demandés : {ou}{texte}"),
    "petit texte": (True, "texte de {valeur} px, minimum {voulu} : {ou}{texte}"),
    "cible": (True, "trop petit pour un doigt, {valeur} px pour {voulu} demandés : {ou}{texte}"),
    "recouvert": (True, "caché par {valeur} tant qu'on ne fait pas défiler jusqu'en bas : {ou}{texte}"),
    "saisie": (True, "champ écrit en {valeur} px : sous {voulu}, un iPhone grossit la page dès qu'on le touche : {ou}{texte}"),
    "fixe": (True, "« position: fixed » sort du cadre sur un ordinateur, utilise « sticky » : {ou}{texte}"),
    "image absente": (True, "image qui ne s'affiche pas : {ou}{texte}"),
    "sous le bas": (False, "il faut faire défiler pour voir le bouton principal : {ou}{texte}"),
    "défile de côté": (False, "une zone défile de côté, est-ce que ça se voit ? {ou}{texte}"),
    "texte coupé": (False, "texte coupé par des points de suspension : {ou}{texte}"),
}


class ErreurProjet(Exception):
    """Le dossier ne permet pas de travailler sur une maquette."""


class NavigateurMuet(Exception):
    """Firefox ne démarre pas ou ne répond plus."""


@dataclass
class Ecran:
    ident: str
    titre: str
    etapes: tuple[str, ...]
    fonctions: tuple[str, ...]
    qui: str                 # qui le voit, si ce n'est pas l'utilisateur principal
    tache: str               # la tâche de l'essai qui commence ici, si on y arrive autrement que par un lien
    depart: bool
    fin: bool
    ordinateur: bool
    liens: list[str] = field(default_factory=list)
    texte: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class Fonction:
    nom: str
    quand: str
    etapes: tuple[str, ...]


@dataclass
class Rapport:
    corriger: list[str] = field(default_factory=list)
    regarder: list[str] = field(default_factory=list)

    def afficher(self) -> None:
        for titre, lignes in (("À corriger", self.corriger), ("À regarder", self.regarder)):
            if lignes:
                print(f"\n{titre} ({len(lignes)})")
                print("\n".join(f"- {ligne}" for ligne in lignes))


def compter(n: int, nom: str) -> str:
    return f"{n} {nom}{'s' if n > 1 else ''}"


def dire_ecrans(idents) -> str:
    return ", ".join(f"#{i}" for i in idents)


# --- Le projet

def lire_yaml(chemin: Path) -> dict:
    try:
        donnees = yaml.safe_load(chemin.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, yaml.YAMLError) as e:
        raise ErreurProjet(f"{chemin.name} est illisible : {str(e).splitlines()[0]}")
    return donnees if isinstance(donnees, dict) else {}


def lire_fonctions(projet: Path) -> tuple[dict[str, str], dict[str, Fonction]]:
    chemin = projet / FONCTIONS
    if not chemin.is_file():
        raise ErreurProjet(f"pas de {FONCTIONS} : le parcours à montrer se décide d'abord avec /produit:premiere-version")
    donnees = lire_yaml(chemin)
    parcours, fonctions = donnees.get("parcours"), donnees.get("fonctions")
    if not isinstance(parcours, dict) or not isinstance(fonctions, dict) or not all(isinstance(f, dict) for f in fonctions.values()):
        raise ErreurProjet(f"{FONCTIONS} n'a pas le format attendu : vérifie-le avec le script de /produit:premiere-version")

    def simplifier(texte) -> str:
        sans_accent = "".join(c for c in unicodedata.normalize("NFD", str(texte).lower()) if not unicodedata.combining(c))
        return re.sub(r"[\s_-]+", " ", sans_accent).strip()

    return ({str(i): str(texte) for i, texte in parcours.items()},
            {str(i): Fonction(str(f.get("nom", "")), simplifier(f.get("quand", "")),
                              tuple(str(e) for e in f.get("etapes") or ())) for i, f in fonctions.items()})


# --- Le fichier de la maquette

class Lecture(HTMLParser):
    """Relève dans le HTML ce que le contrôle doit savoir, sans l'afficher."""

    PORTEURS = {"img": "src", "script": "src", "iframe": "src", "video": "src", "audio": "src", "source": "src", "object": "data"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ecrans: list[Ecran] = []
        self.hors_ecran: tuple[str, ...] = ()
        self.langue = self.titre = ""
        self.largeur_reglee = False
        self.idents: Counter[str] = Counter()
        self.nommes: set[str] = set()                    # champs qui ont leur <label for>
        self.champs: list[tuple[str, int, str]] = []     # champs à relier : identifiant, ligne, écran
        self.erreurs: list[str] = []
        self.ailleurs: list[str] = []
        self.courant: Ecran | None = None
        self.balise, self.profondeur = "", 0
        self.ouverts: list[tuple[str, int, list[str]]] = []  # <a>, <button>, <label>, <title> et <style> en cours

    def lieu(self, ligne: int | None = None) -> str:
        return f"ligne {ligne or self.getpos()[0]}" + (f", #{self.courant.ident}" if self.courant else "")

    def handle_starttag(self, balise: str, liste) -> None:
        attributs = {nom: valeur or "" for nom, valeur in liste}
        if attributs.get("id"):
            self.idents[attributs["id"]] += 1
        self.verifier_origine(balise, attributs)
        if balise == "html":
            self.langue = attributs.get("lang", "")
        elif balise == "meta" and attributs.get("name") == "viewport":
            self.largeur_reglee = "width=device-width" in attributs.get("content", "")
        elif balise == "main":
            self.hors_ecran = tuple(attributs.get("data-hors-ecran", "").split())

        if "ecran" in attributs.get("class", "").split():
            if self.courant:
                self.erreurs.append(f"{self.lieu()} : un écran commence avant la fin du précédent")
            self.courant = Ecran(
                attributs.get("id", ""), attributs.get("data-titre", "").strip(),
                tuple(attributs.get("data-etapes", "").split()), tuple(attributs.get("data-fonctions", "").split()),
                attributs.get("data-qui", "").strip(), attributs.get("data-tache", "").strip(),
                "data-depart" in attributs, "data-fin" in attributs, attributs.get("data-appareil") == "ordinateur")
            self.ecrans.append(self.courant)
            self.balise, self.profondeur = balise, 1
            return
        if self.courant and balise == self.balise:
            self.profondeur += 1

        for _, _, morceaux in self.ouverts:  # une image nomme le lien qui la contient
            morceaux.append(attributs.get("alt") or attributs.get("aria-label") or "")
        if balise in ("a", "button", "label", "title", "style"):
            self.ouverts.append((balise, self.getpos()[0], [attributs.get("aria-label", "")]))
            if balise == "label" and attributs.get("for"):
                self.nommes.add(attributs["for"])
        if self.courant:
            self.verifier_element(balise, attributs)

    def handle_startendtag(self, balise: str, liste) -> None:
        self.handle_starttag(balise, liste)
        if balise in ("a", "button", "label", "title", "style") or balise == self.balise:
            self.handle_endtag(balise)

    def verifier_origine(self, balise: str, attributs: dict[str, str]) -> None:
        adresse = attributs.get(self.PORTEURS.get(balise, ""), "")
        if balise == "link" and {"stylesheet", "icon", "preload", "manifest"} & set(attributs.get("rel", "").lower().split()):
            adresse = attributs.get("href", "")
        for trouve in filter(None, (adresse, attributs.get("srcset"), attributs.get("poster"))):
            if not trouve.startswith(("data:", "#")):
                self.ailleurs.append(f"{self.lieu()} : <{balise}> va chercher « {trouve[:60]} »")
        self.verifier_style(attributs.get("style", ""), self.getpos()[0])

    def verifier_style(self, style: str, ligne: int) -> None:
        for trouve in VENU_D_AILLEURS.finditer(style):
            self.ailleurs.append(f"ligne {ligne + style.count(chr(10), 0, trouve.start())} : le style va chercher « {(trouve[1] or trouve[2]).strip()[:60]} »")

    def verifier_element(self, balise: str, attributs: dict[str, str]) -> None:
        if balise == "a":
            cible = attributs.get("href", "")
            if cible.startswith("#") and len(cible) > 1:
                self.courant.liens.append(cible[1:])
            elif cible in ("", "#"):
                self.erreurs.append(f"{self.lieu()} : un lien sans destination")
            else:
                self.erreurs.append(f"{self.lieu()} : le lien « {cible[:50]} » sort de la maquette, montre plutôt l'écran d'après")
        elif balise == "button":
            if not {"onclick", "popovertarget", "commandfor"} & attributs.keys() and not any(nom.startswith("data-") for nom in attributs):
                self.erreurs.append(f"{self.lieu()} : un <button> qui ne fait rien, écris <a class=\"bouton\" href=\"#…\">")
        elif balise == "form":
            self.erreurs.append(f"{self.lieu()} : un <form> recharge la page, retire la balise et garde les champs")
        elif balise == "img" and "alt" not in attributs:
            self.erreurs.append(f"{self.lieu()} : une image sans alt")
        elif balise in ("select", "textarea") or (balise == "input" and attributs.get("type") not in ("hidden", "submit", "button")):
            if not attributs.get("aria-label") and not attributs.get("aria-labelledby") and not any(b == "label" for b, *_ in self.ouverts):
                self.champs.append((attributs.get("id", ""), self.getpos()[0], self.courant.ident))

    def handle_data(self, texte: str) -> None:
        for _, _, morceaux in self.ouverts:
            morceaux.append(texte)
        if self.courant and texte.strip():
            self.courant.texte.append(" ".join(texte.split()))

    def handle_endtag(self, balise: str) -> None:
        for rang in range(len(self.ouverts) - 1, -1, -1):
            if self.ouverts[rang][0] == balise:
                _, ligne, morceaux = self.ouverts.pop(rang)
                texte = "".join(morceaux)
                if balise == "title":
                    self.titre = self.titre or texte.strip()
                elif balise == "style":
                    self.verifier_style(texte, ligne)
                elif balise in ("a", "button") and self.courant and not texte.strip():
                    self.erreurs.append(f"{self.lieu(ligne)} : <{balise}> sans texte, ajoute aria-label=\"…\"")
                break
        if self.courant and balise == self.balise:
            self.profondeur -= 1
            if not self.profondeur:
                self.courant = None


def atteints(ecrans: list[Ecran]) -> set[str]:
    """Les écrans où l'on arrive en partant du départ, ou du début d'une tâche."""
    liens = {e.ident: e.liens for e in ecrans}
    vus, reste = set(), [e.ident for e in ecrans if e.depart or e.tache]
    while reste:
        ident = reste.pop()
        if ident in liens and ident not in vus:
            vus.add(ident)
            reste += liens[ident]
    return vus


def verifier_fichier(lecture: Lecture, parcours: dict[str, str], fonctions: dict[str, Fonction], rapport: Rapport) -> None:
    ecrans, corriger, regarder = lecture.ecrans, rapport.corriger, rapport.regarder
    if not ecrans:
        corriger.append('aucun écran : ajoute des <section class="ecran" id="…" data-titre="…"> dans <main>')
        return

    # L'en-tête
    if not lecture.langue:
        corriger.append('<html> n\'a pas de langue : lang="fr", ou celle des gens qui la verront')
    if lecture.titre in ("", "Maquette"):
        corriger.append("<title> doit porter le nom du produit : il s'affiche dans l'onglet")
    if not lecture.largeur_reglee:
        corriger.append('<meta name="viewport" content="width=device-width, initial-scale=1"> a disparu : tout sera minuscule sur un téléphone')

    # Les écrans et leurs liens
    corriger += lecture.erreurs
    corriger += [f"l'identifiant « {i} » sert {n} fois" for i, n in lecture.idents.items() if n > 1]
    for e in ecrans:
        if not ID_ECRAN.fullmatch(e.ident):
            corriger.append(f"l'écran « {e.titre or '?'} » a besoin d'un id en minuscules, sans accent ni espace (ici « {e.ident} »)")
        if not e.titre:
            corriger.append(f"#{e.ident} : sans data-titre, on ne sait pas ce qu'il montre")
    departs = [e.ident for e in ecrans if e.depart]
    if len(departs) != 1:
        corriger.append("il faut un seul écran de départ, marqué data-depart" + (f" (ici {dire_ecrans(departs)})" if departs else ""))
    connus = {e.ident for e in ecrans}
    for e in ecrans:
        for cible in dict.fromkeys(e.liens):
            if cible not in connus:
                corriger.append(f"#{e.ident} : un lien mène à #{cible}, qui n'existe pas")
        if not e.fin and not any(cible in connus and cible != e.ident for cible in e.liens):
            corriger.append(f"#{e.ident} : on reste coincé, ajoute un lien pour continuer, ou data-fin si l'histoire s'arrête là")
    if departs and (perdus := [e.ident for e in ecrans if e.ident not in atteints(ecrans)]):
        corriger.append(f"aucun lien ne mène à {dire_ecrans(perdus)} : ajoute-le, ou data-tache=\"T-…\" si une tâche commence là")

    # Le parcours et les fonctions
    for connus_ici, forme, nom, cites in (
        (parcours, ID_ETAPE, "l'étape", [(i, f"#{e.ident}") for e in ecrans for i in e.etapes] + [(i, "data-hors-ecran") for i in lecture.hors_ecran]),
        (fonctions, ID_FONCTION, "la fonction", [(i, f"#{e.ident}") for e in ecrans for i in e.fonctions]),
    ):
        for ident, ou in dict.fromkeys(cites):
            if ident not in connus_ici:
                raison = "n'existe pas dans fonctions.yaml" if forme.fullmatch(ident) else "s'écrit mal : des identifiants séparés par des espaces"
                corriger.append(f"{ou} : {nom} « {ident} » {raison}")
    montrees = {i for e in ecrans for i in e.etapes}
    for ident, texte in parcours.items():
        if ident not in montrees and ident not in lecture.hors_ecran:
            corriger.append(f"{ident} n'est sur aucun écran : « {texte} ». Si elle se passe ailleurs, écris data-hors-ecran=\"{ident}\" sur <main>")
    vues = {i for e in ecrans for i in e.fonctions}
    for ident, f in fonctions.items():
        if ident in vues and f.quand in ("plus tard", "jamais"):
            regarder.append(f"{ident} « {f.nom} » est montrée alors qu'elle est « {f.quand} » : on te parlera d'elle plutôt que du reste")
        elif ident not in vues and f.quand == "v1" and f.etapes:
            regarder.append(f"{ident} « {f.nom} » fait partie de la première version, et aucun écran ne la montre")

    # Le contenu
    corriger += [f"{trouve} : la maquette doit s'afficher sans connexion" for trouve in lecture.ailleurs]
    corriger += [f"ligne {ligne}, #{ecran} : un champ sans <label>, on ne saura pas quoi y mettre"
                 for ident, ligne, ecran in lecture.champs if not ident or ident not in lecture.nommes]
    for e in ecrans:
        texte = " ".join(e.texte)
        if reste := RESTE.search(texte):
            corriger.append(f"#{e.ident} : il reste « {reste[0]} »")
        if sans_nom := list(dict.fromkeys(m[0] for m in SANS_NOM.finditer(texte))):
            regarder.append(f"#{e.ident} : « {', '.join(sans_nom[:3])} » sonne faux, donne de vrais noms inventés")
    if numeros := list(dict.fromkeys(m[0] for e in ecrans for m in NUMERO.finditer(" ".join(e.texte)))):
        regarder.append(f"un numéro complet appartient peut-être à quelqu'un, masque des chiffres : {', '.join(numeros[:3])}")


# --- Firefox

REGLAGES = {  # rien ne sort de l'ordinateur : tout passe par un relais qui n'existe pas, sauf la page servie ici
    "network.proxy.type": 1, "network.proxy.http": "127.0.0.1", "network.proxy.http_port": 9, "network.proxy.ssl": "127.0.0.1",
    "network.proxy.ssl_port": 9, "network.proxy.no_proxies_on": "127.0.0.1", "network.captive-portal-service.enabled": False,
    "network.connectivity-service.enabled": False, "datareporting.policy.dataSubmissionEnabled": False,
    "toolkit.telemetry.shutdownPingSender.enabled": False, "app.normandy.enabled": False,
    "toolkit.shutdown.fastShutdownStage": 3,  # se ferme en 0,3 s au lieu de 5
    "ui.useOverlayScrollbars": 1,             # comme sur un téléphone, la barre de défilement ne prend pas de place
}


def trouver_firefox() -> str | None:
    demande = os.environ.get("FIREFOX")
    candidats = [demande] if demande else ["firefox", "firefox-esr", "/Applications/Firefox.app/Contents/MacOS/firefox",
                                           r"C:\Program Files\Mozilla Firefox\firefox.exe"]
    return next((chemin for c in candidats if (chemin := shutil.which(c))), None)


def ouvrir_serveur(hote: str, port: int, trouver) -> ThreadingHTTPServer:
    """Un serveur qui ne connaît que les pages rendues par « trouver » : aucun fichier du disque n'est accessible."""
    class Reponse(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            page = trouver(self.path.split("?")[0])
            self.send_response(404 if page is None else 200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page or b"")))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(page or b"")

        def log_message(self, *_) -> None:
            pass

    return ThreadingHTTPServer((hote, port), Reponse)


class Session:
    """Une conversation avec Firefox, en WebDriver BiDi."""

    def __init__(self, canal) -> None:
        self.canal, self.numeros, self.erreurs = canal, itertools.count(1), []
        self.commander("session.new", capabilities={})
        self.commander("session.subscribe", events=["log.entryAdded"])
        self.onglet = self.commander("browsingContext.getTree")["contexts"][0]["context"]

    def commander(self, methode: str, **parametres) -> dict:
        numero = next(self.numeros)
        self.canal.send(json.dumps({"id": numero, "method": methode, "params": parametres}))
        while True:
            try:
                message = json.loads(self.canal.recv(timeout=ATTENTE))
            except TimeoutError:
                raise NavigateurMuet(f"pas de réponse à {methode}")
            if message.get("method") == "log.entryAdded" and message["params"].get("level") == "error":
                self.erreurs.append(message["params"].get("text") or "erreur sans message")
            elif message.get("id") == numero:
                if message.get("type") == "error":
                    raise NavigateurMuet(f"{methode} : {message.get('message')}")
                return message["result"]

    def cadrer(self, largeur: int, hauteur: int) -> None:
        self.commander("browsingContext.setViewport", context=self.onglet, viewport={"width": largeur, "height": hauteur}, devicePixelRatio=1)

    def aller(self, adresse: str) -> None:
        self.commander("browsingContext.navigate", context=self.onglet, url=adresse, wait="complete")

    def demander(self, fonction: str, *arguments: str):
        reponse = self.commander("script.callFunction", functionDeclaration=fonction, target={"context": self.onglet}, awaitPromise=True,
                                 arguments=[{"type": "string", "value": a} for a in arguments])
        if reponse["type"] == "exception":
            raise NavigateurMuet(f"la page a échoué : {reponse['exceptionDetails']['text']}")
        return json.loads(reponse["result"]["value"])

    def photographier(self, entiere: bool = False) -> bytes:
        return base64.b64decode(self.commander("browsingContext.captureScreenshot", context=self.onglet,
                                               origin="document" if entiere else "viewport")["data"])


def arreter(processus: subprocess.Popen) -> None:
    with suppress(subprocess.TimeoutExpired):
        processus.wait(8)
        return
    with suppress(PermissionError, subprocess.TimeoutExpired):
        processus.kill()
        processus.wait(5)
        return
    # Un Firefox installé par snap refuse les signaux venus d'ailleurs. systemd sait arrêter son service, et lui seul.
    with suppress(OSError, subprocess.SubprocessError):
        service = Path(f"/proc/{processus.pid}/cgroup").read_text().strip().rsplit("/", 1)[-1]
        if service.startswith("snap.firefox."):
            subprocess.run(["systemctl", "--user", "stop", service], timeout=10, capture_output=True, check=False)
            processus.wait(5)


def etiqueter(projet: Path) -> str:
    """Le début du nom du profil temporaire : un reste, s'il y en avait un, dit de quel projet il vient."""
    return f"maquette-{zlib.crc32(str(projet).encode()):08x}-"


@contextmanager
def ouvrir_firefox(firefox: str, etiquette: str):
    from websockets.exceptions import WebSocketException
    from websockets.sync.client import connect

    maison = Path.home() / "snap/firefox/common"  # un Firefox installé par snap ne voit ni /tmp ni les dossiers cachés
    profil = Path(tempfile.mkdtemp(prefix=etiquette, dir=maison if maison.is_dir() else None))
    processus = None
    try:
        (profil / "user.js").write_text("".join(f"user_pref({json.dumps(c)}, {json.dumps(v)});\n" for c, v in REGLAGES.items()), encoding="utf-8")
        processus = subprocess.Popen([firefox, "--headless", "--no-remote", "--profile", str(profil), "--remote-debugging-port", "0"],
                                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True, errors="replace")
        lignes: queue.Queue[str | None] = queue.Queue()

        def ecouter() -> None:  # jusqu'au bout, sinon Firefox se bloque une fois le tuyau plein
            for ligne in processus.stderr:
                lignes.put(ligne)
            lignes.put(None)

        threading.Thread(target=ecouter, daemon=True).start()
        adresse = None
        while adresse is None:
            try:
                ligne = lignes.get(timeout=ATTENTE)
            except queue.Empty:
                raise NavigateurMuet(f"Firefox n'a pas démarré en {ATTENTE} secondes")
            if ligne is None:
                raise NavigateurMuet("Firefox s'est arrêté en démarrant")
            if "WebDriver BiDi listening on" in ligne:
                adresse = ligne.split("listening on")[1].strip()
        with connect(f"{adresse}/session", max_size=None, open_timeout=ATTENTE) as canal:
            session = Session(canal)
            try:
                yield session
            finally:
                with suppress(NavigateurMuet, WebSocketException, OSError):
                    session.commander("browser.close")
    except (WebSocketException, OSError) as e:
        raise NavigateurMuet(str(e) or type(e).__name__)
    finally:
        if processus:
            arreter(processus)
        shutil.rmtree(profil, ignore_errors=True)


def nombre(valeur) -> str:
    return f"{valeur:g}".replace(".", ",") if isinstance(valeur, (int, float)) else str(valeur)


def relever(mesures: list[tuple[str, dict]], rapport: Rapport) -> None:
    """Une ligne par défaut, même quand il revient sur dix écrans."""
    groupes: dict[tuple[str, str], list[tuple[str, dict]]] = {}
    for ident, constat in mesures:
        groupes.setdefault((constat["genre"], constat["ou"]), []).append((ident, constat))
    for (genre, ou), cas in groupes.items():
        a_corriger, phrase = CONSTATS[genre]
        textes = list(dict.fromkeys(c["texte"] for _, c in cas if c["texte"]))
        texte = f" « {textes[0]} »" if textes else ""
        if len(textes) > 1:
            texte += f" et {compter(len(textes) - 1, 'autre')}"
        pire = min((c for _, c in cas), key=lambda c: c["valeur"] if isinstance(c.get("valeur"), (int, float)) else 0)
        ligne = phrase.format(ou=ou, texte=texte, valeur=nombre(pire.get("valeur")), voulu=nombre(pire.get("voulu")))
        (rapport.corriger if a_corriger else rapport.regarder).append(f"{dire_ecrans(dict.fromkeys(i for i, _ in cas))} : {ligne}")


def composer(images: list[tuple[Ecran, bytes, int]], hauteur_visible: int) -> str:
    """Une page qui aligne les écrans, avec un trait là où s'arrête la vue sans faire défiler."""
    figures = []
    for ecran, image, hauteur in images:
        details = " ".join((f"#{ecran.ident}", *ecran.etapes, *ecran.fonctions)) + (f" · vu par {ecran.qui}" if ecran.qui else "")
        trait = f'<hr style="top:{100 * hauteur_visible / hauteur:.2f}%">' if hauteur > hauteur_visible else ""
        figures.append(f"<figure><figcaption><b>{html.escape(ecran.titre)}</b><br>{html.escape(details)}</figcaption>"
                       f'<div><img src="data:image/png;base64,{base64.b64encode(image).decode()}">{trait}</div></figure>')
    largeur = 1240 if images[0][0].ordinateur else 372
    return ("<!doctype html><meta charset=utf-8><style>body{margin:0;padding:12px;display:flex;gap:16px;align-items:flex-start;background:#c9ccc8;"
            f"font:13px/1.35 sans-serif;color:#111}}figure{{margin:0;width:{largeur}px;flex:none}}figcaption{{min-height:44px;padding-bottom:6px}}"
            "div{position:relative}img{display:block;width:100%}hr{position:absolute;inset-inline:0;margin:0;border:0;border-top:2px dashed #d0006f}</style>"
            + "".join(figures))


def regarder_ecrans(firefox: str, projet: Path, page: bytes, ecrans: list[Ecran], depart: str | None, prefixe: str,
                    rapport: Rapport) -> list[tuple[str, list[Ecran]]]:
    """Mesure chaque écran, puis écrit les planches. Rend leur nom et ce qu'elles montrent."""
    pages = {"/": page}
    serveur = ouvrir_serveur("127.0.0.1", 0, pages.get)
    threading.Thread(target=serveur.serve_forever, daemon=True).start()
    racine = f"http://127.0.0.1:{serveur.server_address[1]}/"
    mesurer = MESURES.read_text(encoding="utf-8")
    mesures, planches = [], []
    try:
        with ouvrir_firefox(firefox, etiqueter(projet)) as session:
            session.aller(racine)
            affiches = session.demander("() => JSON.stringify([...document.querySelectorAll('.ecran')]"
                                        ".filter((e) => getComputedStyle(e).display !== 'none').map((e) => e.id))")
            if depart and affiches != [depart]:
                rapport.corriger.append(f"à l'ouverture, on voit {dire_ecrans(affiches) or 'une page vide'} au lieu de #{depart}")
            for appareil, tailles in ((False, TELEPHONES), (True, ORDINATEUR)):
                groupe, images = [e for e in ecrans if e.ordinateur is appareil], []
                for rang, (largeur, hauteur) in enumerate(tailles if groupe else ()):
                    session.cadrer(largeur, hauteur)
                    for ecran in groupe:
                        vu = session.demander(mesurer, ecran.ident)
                        if vu["affiches"] != [ecran.ident]:
                            if not rang:
                                rapport.corriger.append(f"#{ecran.ident} : en y allant, on voit {dire_ecrans(vu['affiches']) or 'une page vide'}. "
                                                        "Un style du projet change sans doute l'affichage de .ecran")
                            continue
                        mesures += [(ecran.ident, constat) for constat in vu["constats"]]
                        if not rang:
                            haut = min(max(vu["hauteur"], hauteur), HAUTEUR_IMAGE)
                            if haut > hauteur:
                                session.cadrer(largeur, haut)
                            images.append((ecran, session.photographier(), haut))
                            if haut > hauteur:
                                session.cadrer(largeur, hauteur)
                planches += [images[i:i + (1 if appareil else PAR_PLANCHE)] for i in range(0, len(images), 1 if appareil else PAR_PLANCHE)]

            dossier = projet / CAPTURES
            dossier.mkdir(parents=True, exist_ok=True)
            (dossier / ".gitignore").write_text("*\n", encoding="utf-8")
            for ancienne in dossier.glob(f"{prefixe}-*.png"):
                ancienne.unlink()
            ecrites = []
            for numero, images in enumerate(planches, start=1):
                ordinateur = images[0][0].ordinateur
                pages["/planche"] = composer(images, (ORDINATEUR if ordinateur else TELEPHONES)[0][1]).encode()
                session.cadrer(1264 if ordinateur else 24 + len(images) * 372 + (len(images) - 1) * 16, 600)
                session.aller(racine + "planche")
                (dossier / f"{prefixe}-{numero}.png").write_bytes(session.photographier(entiere=True))
                ecrites.append((f"{prefixe}-{numero}.png", [e for e, *_ in images]))
            rapport.corriger += [f"erreur de script : {texte}" for texte in dict.fromkeys(session.erreurs)]
    finally:
        serveur.shutdown()
        serveur.server_close()
    relever(mesures, rapport)
    return ecrites


# --- Les autres usages

def creer(projet: Path) -> int:
    lire_fonctions(projet)
    maquette = projet / MAQUETTE
    if maquette.exists():
        print(f"{MAQUETTE} existe déjà : rien n'a été touché, modifie-la.", file=sys.stderr)
        return 1
    nom = str(lire_yaml(projet / "projet.yaml").get("nom") or "Maquette")
    maquette.parent.mkdir(parents=True, exist_ok=True)
    maquette.write_text(BASE.read_text(encoding="utf-8").replace("<title>Maquette</title>", f"<title>{html.escape(nom)}</title>"), encoding="utf-8")
    print(f"{MAQUETTE} créée. Mets les écrans dans <main>, et la charte du projet dans :root.")
    return 0


def adresse_sur_le_reseau() -> str | None:
    with suppress(OSError), socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as prise:
        prise.connect(("192.0.2.1", 9))  # rien n'est envoyé : c'est le système qui choisit l'adresse de départ
        return prise.getsockname()[0]
    return None


def montrer(maquette: Path, port: int) -> int:
    def trouver(chemin: str) -> bytes | None:
        return maquette.read_bytes() if chemin == "/" else None  # relue à chaque fois : recharger montre la dernière version

    try:
        serveur = ouvrir_serveur("0.0.0.0", port, trouver)
    except OSError:
        serveur = ouvrir_serveur("0.0.0.0", 0, trouver)
    port, reseau = serveur.server_address[1], adresse_sur_le_reseau()
    print(f"Sur cet ordinateur : http://127.0.0.1:{port}/")
    print(f"Sur un téléphone du même Wi-Fi : http://{reseau}:{port}/" if reseau else "Aucun réseau : un téléphone ne pourra pas l'ouvrir.")
    print("Tant que cette commande tourne, tout appareil de ce réseau peut voir la maquette, et rien d'autre. Ctrl+C pour arrêter.", flush=True)
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêtée.")
    finally:
        serveur.server_close()
    return 0


def controler(projet: Path, args: argparse.Namespace) -> int:
    parcours, fonctions = lire_fonctions(projet)
    page = (projet / MAQUETTE).read_bytes()
    lecture, rapport = Lecture(), Rapport()
    lecture.feed(page.decode("utf-8", errors="replace"))
    lecture.close()
    verifier_fichier(lecture, parcours, fonctions, rapport)

    choisis = lecture.ecrans
    if args.ecrans:
        demandes = args.ecrans.replace("#", " ").replace(",", " ").split()
        if inconnus := [i for i in demandes if i not in {e.ident for e in lecture.ecrans}]:
            print(f"Écran inconnu : {dire_ecrans(inconnus)}. Les écrans : {dire_ecrans(e.ident for e in lecture.ecrans)}.", file=sys.stderr)
            return 1
        choisis = [e for e in lecture.ecrans if e.ident in demandes]

    planches, sans_images = [], ""
    if args.sans_navigateur or not choisis:
        sans_images = "aucun écran n'a été ouvert"
    elif not (firefox := trouver_firefox()):
        sans_images = "Firefox est introuvable. Installe-le, ou donne son chemin dans la variable FIREFOX"
    else:
        depart = next((e.ident for e in lecture.ecrans if e.depart), None)
        try:
            planches = regarder_ecrans(firefox, projet, page, choisis, depart, "retouche" if args.ecrans else "planche", rapport)
        except NavigateurMuet as e:
            sans_images = f"Firefox n'a pas pu servir ({e})"

    montrees = {i for e in lecture.ecrans for i in e.etapes} & parcours.keys()
    print(f"{lecture.titre or 'Maquette'} : {compter(len(lecture.ecrans), 'écran')}, {compter(len(montrees), 'étape')} sur {len(parcours)}, "
          f"langue « {lecture.langue or '?'} »")
    rapport.afficher()
    if planches:
        print("\nImages, à ouvrir une par une (le trait rose marque le bas de l'écran sans faire défiler) :")
        print("\n".join(f"- {CAPTURES}/{nom} : {dire_ecrans(e.ident for e in ecrans)}" for nom, ecrans in planches))
    if sans_images:
        print(f"\nPas d'image : {sans_images}. Rien n'est vérifié sur ce qui dépasse, le contraste ou la taille des boutons.")
    if not rapport.corriger:
        print("\nRien à corriger." if planches else "\nRien à corriger dans le fichier.")
    return 1 if rapport.corriger else 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Vérifie la maquette d'un projet et en tire des images.")
    parser.add_argument("--dossier", type=Path, default=Path("."), help="racine du projet (par défaut : le dossier courant)")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--nouvelle", action="store_true", help="crée la maquette à partir de la page de base")
    action.add_argument("--servir", action="store_true", help="la montre aux téléphones du même réseau")
    action.add_argument("--sans-navigateur", action="store_true", help="contrôle le fichier seulement")
    action.add_argument("--ecrans", help="n'ouvre que ces écrans, par exemple « noter velo »")
    parser.add_argument("--port", type=int, default=PORT, help=argparse.SUPPRESS)
    args = parser.parse_args()
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(143))  # une commande interrompue ne laisse pas de Firefox derrière elle

    projet = args.dossier.resolve()
    try:
        if not (projet / "projet.yaml").is_file():
            raise ErreurProjet(f"{projet} n'est pas un projet de la base (pas de projet.yaml)")
        if args.nouvelle:
            return creer(projet)
        if not (projet / MAQUETTE).is_file():
            raise ErreurProjet(f"pas de {MAQUETTE} : crée-la avec --nouvelle")
        return montrer(projet / MAQUETTE, args.port) if args.servir else controler(projet, args)
    except ErreurProjet as e:
        print(f"Impossible : {e}.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
