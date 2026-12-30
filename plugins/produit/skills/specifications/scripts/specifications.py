#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6", "gherkin-official>=29"]
# ///
"""Relie le modèle du métier et les règles d'un produit à ses fonctions, et dit lesquelles sont prêtes à coder.

Lit dans le projet :
- produit/domaine.yaml : contextes, langage, agrégats avec leurs commandes et leurs événements, politiques, vues, questions ;
- produit/specifications/F-NN-….feature : les règles d'une fonction et leurs exemples, en Gherkin ;
- produit/fonctions.yaml : ce que contient la première version ;
- s'ils existent, produit/maquette/maquette.html, produit/design/systeme.yaml, les notes d'entretien, le registre des
  sources et les journaux de décisions : ce que les règles et le modèle citent doit s'y trouver.

Écrit les tableaux et le schéma dans produit/domaine.md, entre les lignes « <!-- domaine … --> » et
« <!-- fin du domaine --> », sans toucher au reste.

Codes de sortie : 0 si les fichiers sont bien formés, quel que soit l'état des fonctions ; 1 s'il y a quelque chose à
corriger (rien n'est écrit) ; 2 si le dossier n'est pas un projet, n'a pas de produit/fonctions.yaml, ou pas encore de
produit/domaine.yaml.

Usage : uv run specifications.py [--dossier <projet>] [--simulation]
"""

from __future__ import annotations

import argparse
import re
import sys
import unicodedata
from collections import Counter
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import quote

from gherkin.errors import ParserError
from gherkin.parser import Parser

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "premiere-version/scripts"))
import premiere_version as pv  # noqa: E402

DOMAINE = "produit/domaine.yaml"
DOCUMENT = "produit/domaine.md"
SPECIFICATIONS = "produit/specifications"
MAQUETTE = "produit/maquette/maquette.html"
SYSTEME = "produit/design/systeme.yaml"
ENTRETIENS = "etudes/clients/entretiens"
REGISTRE = "business/sources.md"
TRACES = ("produit/decisions.md", "business/decisions.md", "business/contexte.md", "business/hypotheses.yaml")
LIGNES_ZONE = ("<!-- domaine : rempli par specifications.py -->", "<!-- fin du domaine -->")
ZONE = re.compile(r"(<!--\s*domaine\b[^>]*-->)(.*?)(<!--\s*fin du domaine\s*-->)", re.DOTALL)

LONGUEUR = 160            # caractères : le texte tient dans une case de tableau
MOTS_MAXIMUM = 600        # hors tableaux du script
CONTEXTES_MAXIMUM = 2     # à construire par une personne : au-delà, le découpage coûte plus qu'il ne protège
REGLES_MAXIMUM = 7        # par fonction : au-delà, elle en cache deux
QUESTIONS_MAXIMUM = 10
PAS_MAXIMUM = 7           # par exemple ; Cucumber en conseille de 3 à 5
MOTS_D_UNE_PHRASE = 4     # en dessous, une citation est un nom ou une valeur

TYPES = {"coeur": "cœur", "soutien": "soutien", "generique": "générique"}
RELATIONS = {pv.sans_accents(r): r for r in ("partenariat", "noyau partagé", "client-fournisseur", "conformiste",
                                             "couche anticorruption", "service ouvert", "langage publié")}
LANGUES = {"fr": "en français", "en": "en anglais"}
REPONDENT = ("fondateur", "clients", "professionnel")
BON_SENS = "bon sens"

CLES = ("coeur", "langue_du_code", "contextes", "relations", "langage", "agregats", "valeurs", "politiques", "vues", "questions")
CLES_CONTEXTE = ("type", "role", "avec", "fonctions")
CLES_RELATION = ("amont", "aval", "type", "passe")
CLES_MOT = ("sens", "pas", "code")
CLES_AGREGAT = ("contexte", "est", "simple", "vient_de", "donnees", "personnelles", "cite", "etats", "commandes")
CLES_COMMANDE = ("fonction", "qui", "de", "vers", "donne", "ecrans")
CLES_POLITIQUE = ("fonction", "quand", "alors")
CLES_VUE = ("fonction", "montre", "depuis", "ecrans")
CLES_QUESTION = ("demande", "en_attendant", "qui", "bloque", "reponse", "le")

NOM = re.compile(r"[A-Z][A-Za-z0-9]*")
ID_REGLE = re.compile(r"R-\d{2,}")
ID_QUESTION = re.compile(r"Q-\d{2,}")
ENTRETIEN = re.compile(r"\bE-\d{2,3}\b")
SOURCE = re.compile(r"\bS-\d{3,}\b")
QUESTION = re.compile(r"\bQ-\d{2,}\b")
MOTIF = re.compile(r"\bM-\d{2,}\b")
DECISION = re.compile(r"\bfondateur\b\D{0,6}(\d{4}-\d{2}-\d{2})", re.IGNORECASE)
CITE = re.compile(r"\b(?:F-\d{2,}|P-\d+|R-\d{2,}|Q-\d{2,})\b")
TITRE = re.compile(r"(F-\d{2,}|R-\d{2,})\s*[·:—-]\s*(.+)")
ETIQUETTE = re.compile(r"^\s*(s['’]applique à|d['’]après)\s*:\s*(.*)$", re.IGNORECASE)
LIGNE_INTERFACE = re.compile(r"^\s*Interface :")  # écrite par design.py : les clics et les motifs de la fonction
MOT_CLE_ESPACE = re.compile(r"^\s*(Fonctionnalité|Règle|Exemples?|Scénario|Plan du [sS]cénario|Contexte)\s+:")
PERSONNELLE = re.compile(r"^(?:nom|prenom|telephone|portable|mobile|courriel|email|mail|adresse|naissance|photo|iban|cin)s?(?:_|$)"
                         r"|_(?:nom|prenom|telephone|courriel|email|adresse|naissance|photo)$")
INTERFACE = re.compile(r"\b(?:cli(?:que|quent|quer|c)|appu(?:ie|ient|yer) sur|boutons?|formulaires?|onglets?|pop-?up|api|json|http|"
                       r"base de données|endpoint|sql)\b", re.IGNORECASE)
CITATION = re.compile(r"«\s*([^«»<>]+?)\s*»")  # sans « <valeur> » : les textes d'un plan changent à chaque ligne
JOUR_RELATIF = re.compile(r"\b(?:aujourd['’]hui|demain|hier|ce soir|ce matin|la veille|cette semaine|ce mois-ci)\b", re.IGNORECASE)
JOUR_DIT = re.compile(r"\b(?:on est|nous sommes|il est)\b|\d{4}-\d{2}-\d{2}|\b\d{1,2}(?:er)? (?:" + "|".join(pv.MOIS) + r")\b", re.IGNORECASE)


@dataclass(frozen=True)
class Contexte:
    nom: str
    type: str
    role: str
    avec: str
    fonctions: tuple[str, ...]   # celles qui n'ont ni commande ni vue dans le modèle


@dataclass(frozen=True)
class Relation:
    amont: str
    aval: str
    type: str
    passe: str


@dataclass(frozen=True)
class Mot:
    contexte: str
    mot: str
    sens: str
    pas: tuple[str, ...]
    code: str


@dataclass(frozen=True)
class Brique:
    """Ce qui réalise une partie d'une fonction, et qu'une règle peut citer : commande, politique ou vue."""
    nom: str
    genre: str                   # « commande », « politique » ou « vue »
    fonctions: tuple[str, ...]   # un même geste sert parfois deux fonctions
    ecrans: tuple[str, ...] = ()
    agregat: str = ""            # celui que la commande change
    qui: str = ""
    de: tuple[str, ...] = ()
    vers: str = ""
    donne: dict[str, str] = field(default_factory=dict)  # événement : ce qu'il porte
    quand: str = ""
    alors: str = ""
    montre: str = ""
    depuis: tuple[str, ...] = ()


@dataclass(frozen=True)
class Agregat:
    nom: str
    contexte: str
    est: str
    simple: bool
    vient_de: str                # quand aucune commande ne le crée : calculé, ou entré à la main
    donnees: dict[str, str]
    personnelles: dict[str, str]
    cite: tuple[str, ...]
    etats: tuple[str, ...]


@dataclass(frozen=True)
class Question:
    ident: str
    demande: str
    en_attendant: str
    qui: str
    bloque: tuple[str, ...]
    reponse: str
    le: str


@dataclass(frozen=True)
class Domaine:
    coeur: str
    langue: str                  # celle des noms dans le code
    contextes: dict[str, Contexte]
    relations: tuple[Relation, ...]
    langage: tuple[Mot, ...]
    agregats: dict[str, Agregat]
    valeurs: dict[str, str]
    briques: dict[str, Brique]
    questions: dict[str, Question]

    def de_genre(self, genre: str) -> list[Brique]:
        return [b for b in self.briques.values() if b.genre == genre]

    def commandes_de(self, agregat: str) -> list[Brique]:
        return [b for b in self.briques.values() if b.agregat == agregat]

    def briques_de(self, fonction: str) -> list[Brique]:
        return [b for b in self.briques.values() if fonction in b.fonctions]

    def contextes_de(self, fonction: str) -> list[str]:
        return [c.nom for c in self.contextes.values() if fonction in c.fonctions]

    def creations(self, agregat: str) -> list[Brique]:
        return [b for b in self.commandes_de(agregat) if not b.de]

    def refus(self, agregat: Agregat) -> list[str]:
        """Les gestes qu'un état interdit : autant de cas d'erreur à prévoir."""
        interdits = {b.nom: [e for e in agregat.etats if e not in b.de] for b in self.commandes_de(agregat.nom) if b.de}
        return [f"{nom} si {' ou '.join(etats)}" for nom, etats in interdits.items() if etats]

    @property
    def evenements(self) -> dict[str, str]:
        return {nom: porte for b in self.briques.values() for nom, porte in b.donne.items()}


@dataclass(frozen=True)
class Regle:
    ident: str
    texte: str
    fonction: str
    lieu: str
    concerne: tuple[str, ...]
    origines: tuple[str, ...]    # E-…, S-…, Q-…, M-…, « fondateur, AAAA-MM-JJ » ou « bon sens »
    exemples: int
    a_la_main: int               # exemples marqués @a-la-main : une personne les vérifie, pas un test

    def d_ou_elle_vient(self, questions: dict[str, Question]) -> str:
        """Le maillon le plus faible l'emporte : une règle racontée mais en question reste supposée."""
        citees = [questions[o] for o in self.origines if o in questions]
        if any(not q.reponse for q in citees):
            return "supposée"
        if any(ENTRETIEN.fullmatch(o) for o in self.origines):
            return "racontée"
        if citees or any(DECISION.search(o) for o in self.origines):
            return "décidée"
        if any(SOURCE.fullmatch(o) for o in self.origines):
            return "lue"
        return "commune" if any(MOTIF.fullmatch(o) for o in self.origines) else BON_SENS


@dataclass
class Specification:
    fonction: str
    lieu: str
    titre: str
    texte: str                                         # tout le fichier, pour y chercher les mots
    regles: list[Regle] = field(default_factory=list)
    remarques: list[str] = field(default_factory=list)  # ce qui ne bloque pas


class Ecrans(HTMLParser):
    """Les écrans de la maquette, avec les fonctions qu'ils montrent et leur texte."""

    def __init__(self, page: str) -> None:
        super().__init__(convert_charrefs=True)
        self.fonctions: dict[str, set[str]] = {}
        self.textes: dict[str, str] = {}
        self.courant = ""
        self.feed(page)

    def handle_starttag(self, balise: str, liste) -> None:
        attributs = {nom: valeur or "" for nom, valeur in liste}
        if "ecran" in attributs.get("class", "").split() and attributs.get("id"):
            self.courant = attributs["id"]
            self.fonctions[self.courant] = set(attributs.get("data-fonctions", "").split())
            self.textes[self.courant] = ""
        if self.courant:  # un exemple dans un champ se lit aussi à l'écran
            self.textes[self.courant] += "".join(f" {attributs.get(nom, '')}" for nom in ("placeholder", "value", "aria-label", "alt"))

    def handle_endtag(self, balise: str) -> None:
        if balise == "main":  # ce qui suit la planche est le code de la page
            self.courant = ""

    def handle_data(self, texte: str) -> None:
        if self.courant:
            self.textes[self.courant] += f" {texte}"


# ---------------------------------------------------------------------------
# Lecture du modèle
# ---------------------------------------------------------------------------

def en_mots(texte: str) -> str:
    """Les mots seuls : deux textes identiques le restent si la ponctuation ou une balise les sépare."""
    return " ".join(re.findall(r"\w+", pv.sans_accents(texte)))


def nom_possible(brut: str) -> str:
    """« réparation prête » donne « ReparationPrete » : ce que le modèle, et donc le code, peut porter."""
    lettres = unicodedata.normalize("NFKD", brut.replace("œ", "oe").replace("Œ", "Oe"))
    sans_accents = "".join(c for c in lettres if not unicodedata.combining(c))
    return "".join(m[:1].upper() + m[1:] for m in re.split(r"[^A-Za-z0-9]+", sans_accents)) or "Exemple"


def entrees(brut: object, section: str, problemes: list[str], courtes: bool = False) -> dict[str, object]:
    """Une section « Nom: {…} » du modèle, ou « Nom: "…" » quand elle est courte."""
    lieu = f"{Path(DOMAINE).name} · {section}"
    if brut is None:
        return {}
    if not isinstance(brut, dict):
        problemes.append(f"{lieu} : écris une entrée par ligne, « Nom: {{…}} ».")
        return {}
    lues = {}
    for cle, valeur in brut.items():
        if not NOM.fullmatch(str(cle)):
            problemes.append(f"{lieu} · {cle} : ce nom ira dans le code, sans accent ni espace, avec une majuscule, comme "
                             f"« {nom_possible(str(cle))} ».")
        elif not isinstance(valeur, str if courtes else dict):
            problemes.append(f"{lieu} · {cle} : attendu « {cle}: " + ("\"…\" »." if courtes else "{…} »."))
        else:
            lues[str(cle)] = valeur
    return lues


def lire_table(brut: object, lieu: str, problemes: list[str]) -> dict[str, str]:
    """Un champ « {cle: "texte"} »."""
    if brut is None:
        return {}
    if not isinstance(brut, dict):
        problemes.append(f"{lieu} : écris « nom: \"ce que c'est\" ».")
        return {}
    return {str(cle): " ".join(str(v or "").split()) for cle, v in brut.items()}


def lire_donne(brut: object) -> dict[str, str]:
    if isinstance(brut, dict):
        return {str(nom): " ".join(str(porte or "").split()) for nom, porte in brut.items()}
    return {nom: "" for nom in pv.liste(brut)}


class Lecteur:
    """Lit produit/domaine.yaml et relève tout ce qui est à corriger, en une fois."""

    def __init__(self, donnees: dict, version: pv.Version, ecrans: Ecrans | None, problemes: list[str]) -> None:
        self.donnees, self.version, self.ecrans, self.problemes = donnees, version, ecrans, problemes
        self.fichier = Path(DOMAINE).name
        self.fonctions = {f.ident: f for f in version.fonctions}

    def signaler(self, lieu: str, message: str) -> None:
        self.problemes.append(f"{self.fichier} · {lieu} : {message}")

    def texte(self, brut: dict, cle: str, lieu: str, pourquoi: str = "") -> str:
        return pv.texte(brut, cle, f"{self.fichier} · {lieu}", self.problemes, pourquoi, LONGUEUR)

    def cles(self, brut: dict, attendues: tuple[str, ...], lieu: str) -> None:
        pv.signaler_inconnues(brut, attendues, f"{self.fichier} · {lieu}", self.problemes)

    def fonctions_de(self, brut: dict, cle: str, lieu: str, obligatoire: bool = False) -> tuple[str, ...]:
        citees = tuple(pv.liste(brut.get(cle)))
        if obligatoire and not citees:
            self.signaler(lieu, f"{cle} : dis laquelle elle réalise, comme F-01.")
        for ident in citees:
            if ident not in self.fonctions:
                self.signaler(lieu, f"« {ident} » n'est pas dans {pv.FONCTIONS}.")
            elif self.fonctions[ident].quand not in ("v1", "a la main"):
                self.signaler(lieu, f"{ident} est « {pv.QUAND[self.fonctions[ident].quand]} » : ce qui attend ne se modélise pas.")
        return citees

    def ecrans_de(self, brut: dict, lieu: str) -> tuple[str, ...]:
        cites = tuple(e.lstrip("#") for e in pv.liste(brut.get("ecrans")))
        if cites and self.ecrans is None:
            self.signaler(lieu, f"cite des écrans, mais {MAQUETTE} n'existe pas.")
        elif inconnus := [e for e in cites if e not in self.ecrans.fonctions] if cites else []:
            self.signaler(lieu, f"{pv.enumerer(['#' + e for e in inconnus])} n'est pas un écran de la maquette.")
        return cites

    def lire(self) -> Domaine:
        self.cles(self.donnees, CLES, "sections")
        contextes = {nom: self.contexte(nom, brut) for nom, brut in entrees(self.donnees.get("contextes"), "contextes", self.problemes).items()}
        if not contextes:
            self.signaler("contextes", "il en faut au moins un, le cœur : ce que tu construis avec soin.")
        langage = self.langage(contextes)
        briques: list[Brique] = []
        agregats = {nom: self.agregat(nom, brut, contextes, briques)
                    for nom, brut in entrees(self.donnees.get("agregats"), "agregats", self.problemes).items()}
        for nom, agregat in agregats.items():
            if inconnus := [a for a in agregat.cite if a not in agregats]:
                self.signaler(nom, f"cite {pv.enumerer(inconnus)}, qui n'est pas un agrégat du modèle.")
        valeurs = entrees(self.donnees.get("valeurs"), "valeurs", self.problemes, courtes=True)
        briques += [self.politique(nom, brut) for nom, brut in entrees(self.donnees.get("politiques"), "politiques", self.problemes).items()]
        briques += [self.vue(nom, brut, agregats) for nom, brut in entrees(self.donnees.get("vues"), "vues", self.problemes).items()]
        evenements = {e for b in briques for e in b.donne}  # deux commandes peuvent donner le même
        self.noms_uniques([*contextes, *agregats, *valeurs, *(b.nom for b in briques), *evenements])
        langue = str(self.donnees.get("langue_du_code") or "")
        if langue not in LANGUES:
            self.signaler("langue_du_code", f"dis dans quelle langue s'écrivent les noms du code : {' ou '.join(LANGUES)}.")
        domaine = Domaine(self.texte(self.donnees, "coeur", "coeur", "ce que le logiciel doit faire mieux qu'aujourd'hui"), langue,
                          contextes, self.relations(contextes), langage, agregats, valeurs, {b.nom: b for b in briques}, self.questions())
        self.liens(domaine)
        return domaine

    def contexte(self, nom: str, brut: dict) -> Contexte:
        self.cles(brut, CLES_CONTEXTE, nom)
        type_ = pv.sans_accents(brut.get("type", "")).replace("œ", "oe")
        if type_ not in TYPES:
            self.signaler(nom, f"type « {brut.get('type')} » inconnu. Attendus : {', '.join(TYPES)}.")
        return Contexte(nom, type_, self.texte(brut, "role", nom, "ce dont il s'occupe"), self.texte(brut, "avec", nom),
                        self.fonctions_de(brut, "fonctions", nom))

    def relations(self, contextes: dict[str, Contexte]) -> tuple[Relation, ...]:
        lues = []
        brut = self.donnees.get("relations") or []
        for rang, r in enumerate(brut if isinstance(brut, list) else [brut], 1):
            lieu = f"relations, n° {rang}"
            if not isinstance(r, dict):
                self.signaler(lieu, f"écris {{{', '.join(f'{c}: …' for c in CLES_RELATION)}}}.")
                continue
            self.cles(r, CLES_RELATION, lieu)
            for bout in ("amont", "aval"):
                if str(r.get(bout)) not in contextes:
                    self.signaler(lieu, f"{bout} « {r.get(bout)} » n'est pas un contexte.")
            type_ = pv.sans_accents(r.get("type", ""))
            if type_ not in RELATIONS:
                self.signaler(lieu, f"type « {r.get('type')} » inconnu. Attendus : {', '.join(RELATIONS.values())}.")
            lues.append(Relation(str(r.get("amont")), str(r.get("aval")), RELATIONS.get(type_, ""),
                                 self.texte(r, "passe", lieu, "ce qui passe de l'un à l'autre")))
        return tuple(lues)

    def langage(self, contextes: dict[str, Contexte]) -> tuple[Mot, ...]:
        lus = []
        brut = self.donnees.get("langage")
        if not isinstance(brut, dict) or not brut:
            self.signaler("langage", "il manque : les mots du métier, rangés par contexte, chacun avec un seul sens.")
            return ()
        for contexte, mots in brut.items():
            if contexte not in contextes or not isinstance(mots, dict):
                self.signaler(f"langage · {contexte}", "range chaque mot sous un contexte du modèle, « Contexte: {mot: \"sens\"} ».")
                continue
            for mot, valeur in mots.items():
                lieu = f"langage · {mot}"
                fiche = valeur if isinstance(valeur, dict) else {"sens": valeur}
                self.cles(fiche, CLES_MOT, lieu)
                lus.append(Mot(str(contexte), str(mot), self.texte(fiche, "sens", lieu, "ce qu'il veut dire ici"),
                               tuple(pv.liste(fiche.get("pas"))), str(fiche.get("code") or "")))
        return tuple(lus)

    def agregat(self, nom: str, brut: dict, contextes: dict[str, Contexte], briques: list[Brique]) -> Agregat:
        self.cles(brut, CLES_AGREGAT, nom)
        if str(brut.get("contexte")) not in contextes:
            self.signaler(nom, f"contexte « {brut.get('contexte')} » inconnu.")
        etats = tuple(pv.liste(brut.get("etats")))
        for commande, detail in entrees(brut.get("commandes"), f"{nom} · commandes", self.problemes).items():
            briques.append(self.commande(commande, detail, nom, etats))
        donnees = lire_table(brut.get("donnees"), f"{self.fichier} · {nom} · donnees", self.problemes)
        personnelles = lire_table(brut.get("personnelles"), f"{self.fichier} · {nom} · personnelles", self.problemes)
        for donnee, pourquoi in personnelles.items():
            if donnee not in donnees:
                self.signaler(nom, f"personnelles · « {donnee} » n'est pas dans ses donnees.")
            if not pourquoi:
                self.signaler(nom, f"personnelles · {donnee} : dis pourquoi on la garde, et jusqu'à quand.")
        return Agregat(nom, str(brut.get("contexte")), self.texte(brut, "est", nom, "ce qu'il représente, en une phrase"),
                       brut.get("simple") is True, self.texte(brut, "vient_de", nom), donnees, personnelles,
                       tuple(pv.liste(brut.get("cite"))), etats)

    def commande(self, nom: str, brut: dict, agregat: str, etats: tuple[str, ...]) -> Brique:
        self.cles(brut, CLES_COMMANDE, nom)
        de, vers = tuple(pv.liste(brut.get("de"))), self.texte(brut, "vers", nom)
        if inconnus := [e for e in (*de, vers) if e and e not in etats]:
            self.signaler(nom, f"{pv.enumerer(inconnus)} n'est pas dans les etats de {agregat}"
                          + (f" ({', '.join(etats)})." if etats else ", qui n'en a pas."))
        if etats and not de and not vers:
            self.signaler(nom, "dis où elle mène (`vers`), ou dans quels états elle est permise (`de`).")
        donne = lire_donne(brut.get("donne"))
        if not donne:
            self.signaler(nom, "quel événement donne-t-elle ? Un fait au passé, comme `donne: VeloNote`.")
        for evenement in donne:
            if not NOM.fullmatch(evenement):
                self.signaler(nom, f"donne « {evenement} » : ce nom ira dans le code, comme « {nom_possible(evenement)} ».")
        return Brique(nom, "commande", self.fonctions_de(brut, "fonction", nom, True), self.ecrans_de(brut, nom), agregat,
                      self.texte(brut, "qui", nom), de, vers, donne)

    def politique(self, nom: str, brut: dict) -> Brique:
        self.cles(brut, CLES_POLITIQUE, nom)
        return Brique(nom, "politique", self.fonctions_de(brut, "fonction", nom, True),
                      quand=self.texte(brut, "quand", nom, "l'événement, ou l'heure, qui la déclenche"),
                      alors=self.texte(brut, "alors", nom, "la commande qu'elle lance, ou ce qui se passe"))

    def vue(self, nom: str, brut: dict, agregats: dict[str, Agregat]) -> Brique:
        self.cles(brut, CLES_VUE, nom)
        depuis = tuple(pv.liste(brut.get("depuis")))
        if not depuis or any(a not in agregats for a in depuis):
            self.signaler(nom, "depuis : cite les agrégats d'où viennent ses données.")
        return Brique(nom, "vue", self.fonctions_de(brut, "fonction", nom, True), self.ecrans_de(brut, nom),
                      montre=self.texte(brut, "montre", nom, "ce qu'on y lit, et dans quel ordre"), depuis=depuis)

    def questions(self) -> dict[str, Question]:
        brut = self.donnees.get("questions") or {}
        if not isinstance(brut, dict):
            self.signaler("questions", "écris « Q-01: {demande: …, en_attendant: …, qui: …, bloque: […]} ».")
            return {}
        lues = {}
        for ident, q in brut.items():
            ident = str(ident)
            if not ID_QUESTION.fullmatch(ident) or not isinstance(q, dict):
                self.signaler(f"questions · {ident}", f"écris « Q-01: {{{', '.join(f'{c}: …' for c in CLES_QUESTION[:4])}}} ».")
                continue
            self.cles(q, CLES_QUESTION, ident)
            qui = pv.sans_accents(q.get("qui", ""))
            if qui not in REPONDENT:
                self.signaler(ident, f"qui « {q.get('qui')} » inconnu : qui peut répondre ? {', '.join(REPONDENT)}.")
            reponse, le = self.texte(q, "reponse", ident), str(q.get("le") or "")
            if bool(reponse) != bool(le) or (le and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", le)):
                self.signaler(ident, "une réponse porte sa date : `reponse: \"…\"` et `le: AAAA-MM-JJ` vont ensemble.")
            lues[ident] = Question(ident, self.texte(q, "demande", ident, "la question, telle qu'on la pose"),
                                   self.texte(q, "en_attendant", ident, "ce qu'on suppose sans réponse"), qui,
                                   self.fonctions_de(q, "bloque", ident), reponse, le)
        return lues

    def noms_uniques(self, noms: list[str]) -> None:
        if doubles := [nom for nom, n in Counter(noms).items() if n > 1]:
            self.signaler(pv.enumerer(doubles), "ce nom désigne deux choses du modèle. Une règle qui le cite serait ambiguë.")

    def liens(self, domaine: Domaine) -> None:
        """Ce que les politiques citent, et la place de chaque fonction dans le modèle."""
        commandes = {b.nom for b in domaine.de_genre("commande")}
        for politique in domaine.de_genre("politique"):
            if NOM.fullmatch(politique.quand) and politique.quand not in domaine.evenements:
                self.signaler(politique.nom, f"quand « {politique.quand} » : aucune commande ne donne cet événement.")
            if NOM.fullmatch(politique.alors) and politique.alors not in commandes:
                self.signaler(politique.nom, f"alors « {politique.alors} » n'est pas une commande du modèle.")
        lancees = {p.alors for p in domaine.de_genre("politique")}
        for commande in domaine.de_genre("commande"):
            if not commande.qui and commande.nom not in lancees:
                self.signaler(commande.nom, "personne ne la lance : dis `qui`, ou écris la politique qui la déclenche.")
        for f in self.version.prises("v1"):
            if not domaine.briques_de(f.ident) and not domaine.contextes_de(f.ident):
                self.signaler(f.ident, f"« {f.nom} » n'est nulle part dans le modèle. Donne-lui une commande ou une vue, ou "
                              "range-la dans les `fonctions` d'un contexte.")


# ---------------------------------------------------------------------------
# Lecture des règles
# ---------------------------------------------------------------------------

def lire_origines(brut: str, lieu: str, racine: Path, questions: dict[str, Question], problemes: list[str]) -> tuple[str, ...]:
    origines = [*ENTRETIEN.findall(brut), *SOURCE.findall(brut), *QUESTION.findall(brut), *MOTIF.findall(brut)]
    dates = DECISION.findall(brut)
    if re.search(rf"\b{BON_SENS}\b", brut, re.IGNORECASE):
        origines.append(BON_SENS)
    if not origines and not dates:
        problemes.append(f"{lieu} · D'après : dis d'où vient cette règle, un entretien (E-02), une source (S-014), une décision "
                         f"(« fondateur, 2026-11-29 »), une question ouverte (Q-03), un motif du design system (M-02), ou « {BON_SENS} » si "
                         "personne ne la discuterait.")
    for ident in ENTRETIEN.findall(brut):
        if not any((racine / ENTRETIENS).glob(f"{ident}*.md")):
            problemes.append(f"{lieu} · D'après : {ident} n'a pas de notes dans {ENTRETIENS}/.")
    registre = racine / REGISTRE
    sources = registre.read_text(encoding="utf-8", errors="replace") if registre.is_file() else ""
    problemes += [f"{lieu} · D'après : {ident} n'est pas dans {REGISTRE}." for ident in SOURCE.findall(brut) if ident not in sources]
    problemes += [f"{lieu} · D'après : {ident} n'est pas dans les questions de {Path(DOMAINE).name}."
                  for ident in QUESTION.findall(brut) if ident not in questions]
    if cites := MOTIF.findall(brut):
        motifs = pv.lire_yaml(racine / SYSTEME, []).get("motifs") if (racine / SYSTEME).is_file() else None
        connus = motifs if isinstance(motifs, dict) else {}
        problemes += [f"{lieu} · D'après : {ident} n'est pas dans les motifs de {SYSTEME}." for ident in cites if ident not in connus]
    traces = "".join((racine / t).read_text(encoding="utf-8", errors="replace") for t in TRACES if (racine / t).is_file())
    for jour in dates:
        if jour not in traces:
            problemes.append(f"{lieu} · D'après : aucune décision du {jour} dans les journaux du projet. Si le fondateur vient de "
                             f"trancher, consigne-la d'abord dans {TRACES[0]}.")
        origines.append(f"fondateur, {jour}")
    return tuple(dict.fromkeys(origines))


def dire_erreur_gherkin(erreur: ParserError, lignes: list[str]) -> str:
    numero = (getattr(erreur, "location", None) or {}).get("line", 0)
    ligne = lignes[numero - 1].strip() if 0 < numero <= len(lignes) else ""
    if not ligne or "got '#EOF'" in str(erreur) or "unexpected end of file" in str(erreur):
        return ":fin : le fichier s'arrête trop tôt."
    if "inconsistent cell count" in str(erreur):
        return f":{numero} : une ligne du tableau n'a pas autant de cases que les autres."
    return f":{numero} : Gherkin ne comprend pas « {ligne[:70]} » à cet endroit."


def lire_specification(chemin: Path, racine: Path, version: pv.Version, domaine: Domaine, problemes: list[str]) -> Specification | None:
    nom = chemin.name
    contenu = chemin.read_text(encoding="utf-8", errors="replace")
    lignes = contenu.splitlines()
    espaces = [n for n, ligne in enumerate(lignes, 1) if MOT_CLE_ESPACE.match(ligne)]
    problemes += [f"{nom}:{n} : « {lignes[n - 1].strip().split(':')[0]}: » s'écrit sans espace avant les deux-points, sinon Gherkin y "
                  "voit un simple texte." for n in espaces]
    if not re.match(r"\s*#\s*language\s*:\s*fr\s*\n", contenu):
        problemes.append(f"{nom}:1 : la première ligne doit être « # language: fr ».")
        return None
    try:
        fichier = Parser().parse(contenu).get("feature")
    except ParserError as erreur:
        problemes += dict.fromkeys(nom + dire_erreur_gherkin(e, lignes) for e in getattr(erreur, "errors", [erreur]))
        return None
    ident = pv.ID_FONCTION.match(nom)[0]
    titre = TITRE.fullmatch(fichier["name"].strip()) if fichier else None
    if not titre or titre[1] != ident:
        problemes.append(f"{nom} : le titre s'écrit « Fonctionnalité: {ident} · <son nom> ».")
        return None
    connues = {f.ident: f for f in version.fonctions}
    if ident not in connues or connues[ident].quand not in ("v1", "a la main"):
        problemes.append(f"{nom} : {ident} ne fait pas partie de la première version, dans {pv.FONCTIONS}.")
        return None

    spec = Specification(ident, nom, titre[2].strip(), contenu)
    if pv.sans_accents(spec.titre) != pv.sans_accents(connues[ident].nom):
        spec.remarques.append(f"{nom} : {ident} s'appelle « {connues[ident].nom} » dans {Path(pv.FONCTIONS).name}")
    fond = " ".join(s["text"] for enfant in fichier["children"] for s in enfant.get("background", {}).get("steps", []))
    for enfant in fichier["children"]:
        if "scenario" in enfant:
            problemes.append(f"{nom}:{enfant['scenario']['location']['line']} : l'exemple « {enfant['scenario']['name']} » n'illustre "
                             "aucune règle. Place-le sous une « Règle: ».")
        elif "rule" in enfant:
            lire_regle(enfant["rule"], spec, fond, racine, domaine, problemes)
    if not any("rule" in enfant for enfant in fichier["children"]) and not espaces:
        problemes.append(f"{nom} : aucune « Règle: ». Une fonction se décrit par ses règles, chacune avec ses exemples.")
    return spec


def lire_regle(brut: dict, spec: Specification, fond: str, racine: Path, domaine: Domaine, problemes: list[str]) -> None:
    ligne = f"{spec.lieu}:{brut['location']['line']}"
    titre = TITRE.fullmatch(brut["name"].strip())
    if not titre or not ID_REGLE.fullmatch(titre[1]):
        problemes.append(f"{ligne} : une règle s'écrit « Règle: R-01 · <ce qui est toujours vrai> ».")
        return
    ident, texte = titre[1], titre[2].strip()
    lieu = f"{ligne} · {ident}"
    if len(texte) > LONGUEUR:
        problemes.append(f"{lieu} : {len(texte)} caractères, {LONGUEUR} au plus. Une règle longue en cache souvent deux.")
    etiquettes = {pv.sans_accents(m[1]).replace("’", "'"): m[2] for m in map(ETIQUETTE.match, brut["description"].splitlines()) if m}
    concerne = tuple(filter(None, (n.strip(" .") for n in etiquettes.get("s'applique a", "").split(","))))
    possibles = {*domaine.contextes, *domaine.agregats, *domaine.valeurs, *domaine.briques}
    if not concerne:
        problemes.append(f"{lieu} : il manque la ligne « S'applique à : », avec la commande, la vue, la politique, l'agrégat, la "
                         "valeur ou le contexte qui la fait respecter.")
    elif inconnus := [n for n in concerne if n not in possibles]:
        problemes.append(f"{lieu} · S'applique à : {pv.enumerer(inconnus)} n'est pas dans {Path(DOMAINE).name}.")
    if "d'apres" not in etiquettes:
        problemes.append(f"{lieu} : il manque la ligne « D'après : », qui dit d'où vient cette règle.")
    origines = lire_origines(etiquettes["d'apres"], lieu, racine, domaine.questions, problemes) if "d'apres" in etiquettes else ()

    exemples = a_la_main = 0
    fond += " " + " ".join(s["text"] for enfant in brut["children"] for s in enfant.get("background", {}).get("steps", []))
    for exemple in (enfant["scenario"] for enfant in brut["children"] if "scenario" in enfant):
        ici = f"{spec.lieu}:{exemple['location']['line']}"
        cas = sum(len(tableau["tableBody"]) for tableau in exemple["examples"])
        if "Plan" in exemple["keyword"] and not cas:
            problemes.append(f"{ici} : ce plan n'a pas de tableau « Exemples: ».")
        exemples += cas or 1
        a_la_main += (cas or 1) * any(pv.sans_accents(t["name"]) == "@a la main" for t in exemple["tags"])
        relire_exemple(exemple, f"{spec.lieu}:{exemple['location']['line']}", fond, spec, problemes)
    if not exemples:
        problemes.append(f"{lieu} : aucun « Exemple: ». Sans exemple, personne ne saura si elle est respectée.")
    elif exemples == 1:
        spec.remarques.append(f"{ident} : un seul exemple. Montre aussi le cas juste à côté, celui où elle dit non")
    spec.regles.append(Regle(ident, texte, spec.fonction, ligne, concerne, origines, exemples, a_la_main))


def relire_exemple(exemple: dict, lieu: str, fond: str, spec: Specification, problemes: list[str]) -> None:
    etapes = exemple["steps"]
    genres = [e["keywordType"] for e in etapes]
    if "Outcome" not in genres:
        problemes.append(f"{lieu} : l'exemple « {exemple['name']} » n'a pas de « Alors ». Que doit-on constater ?")
    if "Action" not in genres:
        problemes.append(f"{lieu} : l'exemple « {exemple['name']} » n'a pas de « Quand ». Que fait la personne, ou que se passe-t-il ?")
    elif genres.count("Action") > 1:
        spec.remarques.append(f"{lieu} : deux « Quand » dans un exemple, ce sont deux exemples")
    if len(etapes) > PAS_MAXIMUM:
        spec.remarques.append(f"{lieu} : {len(etapes)} lignes dans un exemple, on n'y voit plus la règle")
    texte = " ".join(e["text"] for e in etapes)
    if JOUR_RELATIF.search(texte) and not JOUR_DIT.search(f"{fond} {texte}"):
        spec.remarques.append(f"{lieu} : « {JOUR_RELATIF.search(texte)[0]} », mais quel jour est-on ? Ajoute « Étant donné qu'on est… »")


def lire_specifications(racine: Path, version: pv.Version, domaine: Domaine, problemes: list[str]) -> dict[str, Specification]:
    specs: dict[str, Specification] = {}
    dossier = racine / SPECIFICATIONS
    for chemin in sorted(dossier.glob("*.feature")) if dossier.is_dir() else []:
        ident = pv.ID_FONCTION.match(chemin.name)
        if not ident:
            problemes.append(f"{chemin.name} : le nom du fichier commence par l'identifiant de la fonction, comme F-01-noter-un-velo.feature.")
        elif ident[0] in specs:
            problemes.append(f"{chemin.name} : {ident[0]} est déjà décrite dans {specs[ident[0]].lieu}. Un seul fichier par fonction.")
        elif spec := lire_specification(chemin, racine, version, domaine, problemes):
            specs[ident[0]] = spec
    vues: dict[str, str] = {}
    for regle in (r for s in specs.values() for r in s.regles):
        if regle.ident in vues:
            problemes.append(f"{regle.lieu} : {regle.ident} existe déjà ({vues[regle.ident]}). Un identifiant ne sert qu'une fois.")
        vues[regle.ident] = regle.lieu
    return specs


# ---------------------------------------------------------------------------
# État et signaux
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Bilan:
    version: pv.Version
    premiere: pv.Bilan
    domaine: Domaine
    specs: dict[str, Specification]
    ecrans: Ecrans | None
    journal: str                 # les décisions, qui citent parfois une règle abandonnée

    @property
    def regles(self) -> list[Regle]:
        return [r for ident in sorted(self.specs) for r in self.specs[ident].regles]

    @property
    def ouvertes(self) -> list[Question]:
        """Celles qui bloquent d'abord."""
        return sorted((q for q in self.domaine.questions.values() if not q.reponse), key=lambda q: not q.bloque)

    @property
    def decrites(self) -> list[pv.Fonction]:
        """Ce qu'on construit, et ce qui se fait à la main avec l'aide du logiciel."""
        return [f for f in self.version.fonctions
                if f.quand == "v1" or (f.quand == "a la main" and (f.ident in self.specs or self.domaine.briques_de(f.ident)))]

    def regles_de(self, nom: str) -> list[Regle]:
        """Les règles d'un agrégat : les siennes, et celles de ses commandes."""
        noms = {nom, *(b.nom for b in self.domaine.commandes_de(nom))}
        return [r for r in self.regles if noms & set(r.concerne)]

    def sans_regle(self, ident: str) -> list[str]:
        """Ce que le modèle prévoit pour cette fonction, et qu'aucune règle ne décrit."""
        citees = {nom for r in self.regles for nom in r.concerne}
        briques = [b.nom for b in self.domaine.briques_de(ident) if b.nom not in citees and b.agregat not in citees]
        return briques + [c for c in self.domaine.contextes_de(ident) if c not in citees]

    def etat(self, fonction: pv.Fonction) -> str:
        if fonction.reelles is not None:
            return "livrée"
        if fonction.ident not in self.specs:
            return "à détailler"
        manques = []
        if oubliees := self.sans_regle(fonction.ident):
            manques.append(f"à compléter, aucune règle pour {pv.enumerer(oubliees)}")
        if bloquent := [q.ident for q in self.ouvertes if fonction.ident in q.bloque]:
            manques.append(f"à trancher : {pv.enumerer(bloquent)}")
        return " ; ".join(manques) or "prête à coder"

    def compter_origines(self, regles: list[Regle]) -> str:
        compte = Counter(r.d_ou_elle_vient(self.domaine.questions) for r in regles)
        accord = {"racontée": "racontées", "lue": "lues", "décidée": "décidées", "supposée": "supposées", "commune": "communes",
                  BON_SENS: f"de {BON_SENS}"}
        return ", ".join(f"{compte[o]} {o if compte[o] == 1 and o != BON_SENS else accord[o]}" for o in accord if compte[o])

    @property
    def signaux(self) -> list[str]:
        """Ce qui ne bloque pas, mais mérite un regard."""
        return [*self.signaux_du_modele(), *self.signaux_des_regles(), *self.signaux_du_langage(), *self.signaux_de_la_maquette()]

    def signaux_du_modele(self) -> list[str]:
        d, trouves = self.domaine, []
        coeurs = [c.nom for c in d.contextes.values() if c.type == "coeur"]
        if len(coeurs) != 1:
            trouves.append("aucun contexte n'est le cœur : où mets-tu ton soin ?" if not coeurs else
                           f"{pv.enumerer(coeurs)} : {len(coeurs)} cœurs. Lequel fait que les clients paient ?")
        a_construire = [c.nom for c in d.contextes.values() if c.type != "generique" or not c.avec]
        if len(a_construire) > CONTEXTES_MAXIMUM:
            trouves.append(f"{len(a_construire)} contextes à construire ({', '.join(a_construire)}), {CONTEXTES_MAXIMUM} au plus pour une "
                           "personne : réunis-les, ou prends un service existant")
        for c in d.contextes.values():
            modeles = [a.nom for a in d.agregats.values() if a.contexte == c.nom and not a.simple]
            if c.type == "generique" and modeles:
                trouves.append(f"{c.nom} est générique et tu y modélises {pv.enumerer(modeles)} : un service existant le fait déjà")
        for a in d.agregats.values():
            commandes = d.commandes_de(a.nom)
            if not a.vient_de and (not commandes or (a.etats and not d.creations(a.nom))):
                trouves.append(f"{a.nom} : rien ne le crée. D'où viennent les premiers ? Donne-lui une commande, ou dis-le dans `vient_de`")
            atteints = {b.vers for b in commandes} | ({a.etats[0]} if a.vient_de and a.etats else set())
            if perdus := [e for e in a.etats if e not in atteints] if commandes else []:
                trouves.append(f"{a.nom} : aucune commande ne mène à « {pv.enumerer(perdus)} »")
            decrites = commandes and all(f in self.specs for b in commandes for f in b.fonctions)
            if decrites and not a.simple and not self.regles_de(a.nom):
                trouves.append(f"{a.nom} : aucune règle ne le protège. Une simple fiche suffit, marque-le `simple: true`")
            if cachees := [c for c in a.donnees if PERSONNELLE.search(pv.sans_accents(c)) and c not in a.personnelles]:
                trouves.append(f"{a.nom} · {pv.enumerer(cachees)} : une donnée personnelle ? Dis dans `personnelles` pourquoi on la garde "
                               "et jusqu'à quand")
        if self.ecrans:
            for f in self.version.prises("v1"):
                cites = {e for b in d.briques.values() for e in b.ecrans}
                if oublies := [f"#{e}" for e, fonctions in self.ecrans.fonctions.items() if f.ident in fonctions and e not in cites]:
                    if d.briques_de(f.ident):
                        trouves.append(f"{f.ident} : la maquette la montre dans {pv.enumerer(oublies)}, que le modèle ne cite pas")
        if len(self.ouvertes) > QUESTIONS_MAXIMUM:
            trouves.append(f"{len(self.ouvertes)} questions ouvertes : garde les {QUESTIONS_MAXIMUM} qui changeraient le code")
        return trouves

    def signaux_des_regles(self) -> list[str]:
        d = self.domaine
        trouves = [r for ident in sorted(self.specs) for r in self.specs[ident].remarques]
        for r in self.regles:
            agregats = sorted({d.briques[n].agregat if n in d.briques else n for n in r.concerne
                               if (n in d.briques and d.briques[n].agregat) or n in d.agregats})
            if len(agregats) > 1:
                trouves.append(f"{r.ident} dépend de {pv.enumerer(agregats)}. S'ils doivent changer au même instant, c'est un seul "
                               "agrégat ; sinon, l'un réagit à l'autre par une politique")
        for spec in self.specs.values():
            if len(spec.regles) > REGLES_MAXIMUM:
                trouves.append(f"{spec.fonction} : {len(spec.regles)} règles, elle en cache sans doute deux. Découpe-la, et revois son estimation")
        supposees = [r for r in self.regles if r.d_ou_elle_vient(d.questions) == "supposée"]
        if len(supposees) * 2 > len(self.regles):
            trouves.append(f"{len(supposees)} règles sur {len(self.regles)} sont supposées : fais-les confirmer avant de coder ce qui "
                           "coûterait cher à refaire")
        return trouves

    def signaux_de_la_maquette(self) -> list[str]:
        """Les phrases que les règles promettent, et qu'aucun écran ne montre."""
        if not self.ecrans:
            return []
        trouves, montre = [], "\n".join(map(en_mots, self.ecrans.textes.values()))
        for spec in self.specs.values():
            phrases = dict.fromkeys(CITATION.findall(spec.texte))
            absentes = [p for p in phrases if len(en_mots(p).split()) >= MOTS_D_UNE_PHRASE and en_mots(p) not in montre]
            if absentes:
                trouves.append(f"{spec.fonction} : la maquette ne montre pas " + " ; ".join(f"« {p} »" for p in absentes[:3])
                               + (f", ni {len(absentes) - 3} autres" if len(absentes) > 3 else "") + ". Reprends ses mots, ou dis que "
                               "ces textes restent à y dessiner")
        return trouves

    def signaux_du_langage(self) -> list[str]:
        """Les mots à ne pas dire, et ceux de l'écran là où l'on attend ceux du métier."""
        trouves = []
        textes = {spec.lieu: spec.texte for spec in self.specs.values()}
        if self.ecrans:
            textes |= {f"maquette, #{ident}": texte for ident, texte in self.ecrans.textes.items()}
        noms = [*self.domaine.agregats, *self.domaine.briques, *self.domaine.evenements]
        textes[f"les noms de {Path(DOMAINE).name}"] = " ".join(re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", n) for n in noms)
        for mot in self.domaine.langage:
            for refuse in mot.pas:
                motif = re.compile(rf"\b{re.escape(pv.sans_accents(refuse))}(?:s|x|es)?\b")
                if lieux := [lieu for lieu, texte in textes.items() if motif.search(pv.sans_accents(texte))]:
                    trouves.append(f"« {refuse} » se dit « {mot.mot} » : {', '.join(lieux[:4])}" + ("…" if len(lieux) > 4 else ""))
        admis = {pv.sans_accents(m.mot) for m in self.domaine.langage}
        for spec in self.specs.values():
            etapes = [ligne for ligne in spec.texte.splitlines()
                      if not ETIQUETTE.match(ligne) and not LIGNE_INTERFACE.match(ligne) and not ligne.lstrip().startswith("#")]
            vus = dict.fromkeys(m[0].lower() for m in INTERFACE.finditer("\n".join(etapes)) if pv.sans_accents(m[0]) not in admis)
            if vus:
                trouves.append(f"{spec.lieu} parle de l'écran ou de la technique ({', '.join(vus)}) : décris ce que la personne fait et "
                               "obtient, la règle survivra à l'écran")
        return trouves

    @property
    def libres(self) -> str:
        """Les prochains numéros. Celui d'une règle abandonnée, que le journal cite encore, ne ressert pas."""
        def suivant(lettre: str, pris: list[str]) -> str:
            numeros = [int(i[2:]) for i in (*pris, *re.findall(rf"\b{lettre}-\d{{2,}}\b", self.journal))]
            return f"{lettre}-{max(numeros, default=0) + 1:02}"

        return f"{suivant('R', [r.ident for r in self.regles])} et {suivant('Q', list(self.domaine.questions))}"


# ---------------------------------------------------------------------------
# Restitution
# ---------------------------------------------------------------------------

COULEURS = {"commande": "fill:#a9d6f5,stroke:#2d7ab3,color:#0b2a42", "evenement": "fill:#ffc078,stroke:#b8690a,color:#3d2300",
            "politique": "fill:#dcc2f2,stroke:#7d4fab,color:#2c1447", "vue": "fill:#bfe5b8,stroke:#4c8f41,color:#14330e"}


def dessiner(domaine: Domaine) -> str:
    """Le tableau d'Event Storming : qui lance quoi, ce que ça produit, ce que ça déclenche."""
    lignes = ["flowchart LR"]
    for agregat in domaine.agregats.values():
        commandes = domaine.commandes_de(agregat.nom)
        if not commandes:
            continue
        lignes.append(f"  subgraph {agregat.nom}_groupe[{agregat.nom}]")
        for b in commandes:
            lignes += [f"    {b.nom}[{b.nom}]:::commande --> {e}([{e}]):::evenement" for e in b.donne]
        lignes += ["  end", f"  style {agregat.nom}_groupe fill:#fff6c9,stroke:#b7a13a,color:#3d3500"]
    commandes = {b.nom for b in domaine.de_genre("commande")}
    for p in domaine.de_genre("politique"):
        depart = p.quand if p.quand in domaine.evenements else f'{p.nom}_quand(["{sans_guillemets(p.quand)}"])'
        arrivee = p.alors if p.alors in commandes else f'{p.nom}_alors["{sans_guillemets(p.alors)}"]'
        lignes.append(f"  {depart} --> {p.nom}{{{{{p.nom}}}}}:::politique --> {arrivee}")
    for v in domaine.de_genre("vue"):
        lignes += [f"  {a}_groupe -.-> {v.nom}[/{v.nom}/]:::vue" for a in v.depuis if domaine.commandes_de(a)]
    lignes += [f"  classDef {nom} {style}" for nom, style in COULEURS.items()]
    return "```mermaid\n" + "\n".join(lignes) + "\n```\n"


def sans_guillemets(texte: str) -> str:
    return texte.replace('"', "'")


def bloc(titre: str, *corps: str) -> str:
    return f"### {titre}\n\n" + "\n".join(corps)


def tableau_des_etats(agregat: Agregat, commandes: list[Brique]) -> str:
    """Chaque case « refusée » est un cas d'erreur à prévoir."""
    def case(b: Brique, etat: str) -> str:
        if etat not in b.de:
            return "refusée"
        return f"→ {b.vers}" if b.vers and b.vers != etat else "permise"

    return pv.tableau(["Commande", *(f"si {e}" for e in agregat.etats)], [[b.nom, *(case(b, e) for e in agregat.etats)] for b in commandes])


def ecrire_agregat(agregat: Agregat, bilan: Bilan) -> str:
    d = bilan.domaine
    commandes = d.commandes_de(agregat.nom)
    intro = [f"{agregat.est[:1].upper()}{agregat.est[1:].rstrip('.')}."]
    if agregat.simple:
        intro.append("Une simple fiche, sans règle à protéger.")
    if agregat.vient_de:
        intro.append(f"D'où il vient : {agregat.vient_de.rstrip('.')}.")
    if creations := d.creations(agregat.nom) if agregat.etats else []:
        intro.append("Créé par " + ", ".join(b.nom + (f" ({b.vers})" if b.vers else "") for b in creations) + ".")
    if regles := bilan.regles_de(agregat.nom):
        intro.append("Il garantit " + ", ".join(r.ident for r in regles) + ".")
    parties = [f"#### {agregat.nom}\n\n{' '.join(intro)}\n"]
    lignes = [f"- `{nom}` : {quoi or '—'}\n" for nom, quoi in agregat.donnees.items()]
    if agregat.cite:
        lignes.append(f"- cite par leur identité : {', '.join(agregat.cite)}\n")
    if lignes:
        parties.append("".join(lignes))
    if suivantes := [b for b in commandes if b.de]:
        finaux = [e for e in agregat.etats if not any(e in b.de for b in suivantes)]
        parties.append(tableau_des_etats(agregat, suivantes) + (f"\nOn n'en sort plus : {pv.enumerer(finaux)}.\n" if finaux else ""))
    return "\n".join(parties)


def ecrire_zone(bilan: Bilan) -> str:
    d = bilan.domaine
    parties = [f"Le cœur : **{d.coeur.rstrip('.')}.**\n"]
    if (verdict := bilan.premiere.verdict) not in ("prête à construire", "construite"):
        parties.append(f"La première version est encore « {verdict} » : ce que diront les clients peut changer ce qui suit.\n")
    parties.append(bloc("Où en est chaque fonction", pv.tableau(
        ["Fonction", "Règles", "D'où elles viennent", "Exemples", "Heures prévues", "État"],
        [[nommer(bilan, f), *resumer(bilan, f), pv.fourchette(f.heures) if f.heures and f.quand == "v1" else "", bilan.etat(f)]
         for f in bilan.decrites])))
    if bilan.ouvertes:
        parties.append(bloc("Questions ouvertes", pv.tableau(
            ["Question", "En attendant", "Qui répond", "Bloque"],
            [[f"{q.ident} · {q.demande}", q.en_attendant, q.qui, ", ".join(q.bloque)] for q in bilan.ouvertes])))
    if bilan.signaux:
        parties.append(bloc("À surveiller", "".join(f"- {s}\n" for s in bilan.signaux)))
    parties.append(bloc("Les contextes", pv.tableau(
        ["Contexte", "Type", "Rôle", "Comment"],
        [[c.nom, TYPES[c.type], c.role, f"avec {c.avec}" if c.avec else "à construire"] for c in d.contextes.values()]),
        *([pv.tableau(["Amont", "Aval", "Relation", "Ce qui passe"], [[r.amont, r.aval, r.type, r.passe] for r in d.relations])]
          if d.relations else [])))
    parties.append(bloc("Le langage", f"Les noms du code sont {LANGUES[d.langue]}.\n", pv.tableau(
        ["Mot", "Sens", "Contexte", "On ne dit pas"],
        [[m.mot + (f" (`{m.code}`)" if m.code else ""), m.sens, m.contexte, ", ".join(m.pas)] for m in d.langage]
        + [[f"`{nom}`", sens, "objet-valeur", ""] for nom, sens in d.valeurs.items()])))
    if d.briques:
        parties.append(bloc("Ce qui se passe", dessiner(d), pv.tableau(
            ["Étape", "Qui", "Commande", "Agrégat", "Événement", "Écrans"], lignes_du_parcours(bilan))))
    if politiques := d.de_genre("politique"):
        parties.append(bloc("Les politiques", pv.tableau(
            ["Politique", "Quand", "Alors", "Fonction"], [[p.nom, p.quand, p.alors, ", ".join(p.fonctions)] for p in politiques])))
    if vues := d.de_genre("vue"):
        parties.append(bloc("Les vues", pv.tableau(
            ["Vue", "Ce qu'elle montre", "Depuis", "Écrans", "Fonction"],
            [[v.nom, v.montre, ", ".join(v.depuis), dire_ecrans(v.ecrans), ", ".join(v.fonctions)] for v in vues])))
    if d.agregats:
        parties.append(bloc("Les agrégats", *(ecrire_agregat(a, bilan) for a in d.agregats.values())))
    if bilan.regles:
        parties.append(bloc("Les règles", pv.tableau(
            ["Règle", "S'applique à", "D'après", "Exemples"],
            [[f"{r.ident} · {r.texte}", ", ".join(r.concerne), dire_origine(r, d.questions), dire_exemples(r)] for r in bilan.regles])))
    if personnelles := [[f"{a.nom} · {c}", pourquoi] for a in d.agregats.values() for c, pourquoi in a.personnelles.items()]:
        parties.append(bloc("Les données personnelles", pv.tableau(["Donnée", "Pourquoi, et jusqu'à quand"], personnelles),
                            "À faire valider par un professionnel.\n"))
    if tranchees := [q for q in d.questions.values() if q.reponse]:
        parties.append(bloc("Questions tranchées", "".join(f"- {q.ident} · {q.demande} → {q.reponse} ({q.le})\n" for q in tranchees)))
    return "\n".join(parties)


def nommer(bilan: Bilan, fonction: pv.Fonction) -> str:
    """La fonction, avec un lien vers ses règles si elles sont écrites."""
    intitule = f"{fonction.ident} · {fonction.nom}"
    spec = bilan.specs.get(fonction.ident)
    return f"[{intitule}](specifications/{quote(spec.lieu)})" if spec else intitule


def resumer(bilan: Bilan, fonction: pv.Fonction) -> list[str]:
    regles = bilan.specs[fonction.ident].regles if fonction.ident in bilan.specs else []
    if not regles:
        return ["", "", ""]
    return [str(len(regles)), bilan.compter_origines(regles), str(sum(r.exemples for r in regles))]


def dire_ecrans(ecrans: tuple[str, ...]) -> str:
    return ", ".join(f"#{e}" for e in ecrans)


def dire_origine(regle: Regle, questions: dict[str, Question]) -> str:
    vient = regle.d_ou_elle_vient(questions)
    return ", ".join(regle.origines) + ("" if vient == BON_SENS else f" ({vient})")


def dire_exemples(regle: Regle) -> str:
    return str(regle.exemples) + (f", dont {regle.a_la_main} à la main" if regle.a_la_main else "")


def lignes_du_parcours(bilan: Bilan) -> list[list[str]]:
    """Les commandes, dans l'ordre du parcours du client."""
    fonctions = {f.ident: f for f in bilan.version.fonctions}
    ordre = {etape: rang for rang, etape in enumerate(bilan.version.parcours)}

    def etapes(b: Brique) -> list[str]:
        return sorted({e for f in b.fonctions for e in fonctions[f].etapes}, key=ordre.get)

    commandes = sorted(bilan.domaine.de_genre("commande"), key=lambda b: min((ordre[e] for e in etapes(b)), default=len(ordre)))
    lancees = {p.alors: p.nom for p in bilan.domaine.de_genre("politique")}
    return [[", ".join(etapes(b)), b.qui or lancees.get(b.nom, ""), f"{b.nom} ({', '.join(b.fonctions)})", b.agregat,
             ", ".join(nom + (f" : {porte}" if porte else "") for nom, porte in b.donne.items()), dire_ecrans(b.ecrans)] for b in commandes]


def relire_document(contenu: str, bilan: Bilan) -> list[str]:
    """Ce qui cloche dans le texte écrit autour des tableaux."""
    autour = ZONE.sub("", contenu)
    connus = {*bilan.version.parcours, *(f.ident for f in bilan.version.fonctions), *bilan.domaine.questions, *(r.ident for r in bilan.regles)}
    remarques = []
    if inconnus := sorted(set(CITE.findall(autour)) - connus):
        remarques.append(f"{DOCUMENT} cite {pv.enumerer(inconnus)}, qui n'existe pas.")
    if (mots := len(pv.MOT.findall(autour))) > MOTS_MAXIMUM:
        remarques.append(f"{DOCUMENT} compte {mots} mots hors tableaux, {MOTS_MAXIMUM} au plus : raccourcis-le.")
    return remarques


def raconter(bilan: Bilan) -> None:
    d = bilan.domaine
    print(f"Modèle : {pv.pluriel(len(d.contextes), 'contexte')}, {pv.pluriel(len(d.agregats), 'agrégat')}, "
          f"{pv.pluriel(len(d.de_genre('commande')), 'commande')}, {pv.pluriel(len(d.de_genre('politique')), 'politique')}, "
          f"{pv.pluriel(len(d.de_genre('vue')), 'vue')}.")
    if bilan.regles:
        print(f"Règles : {len(bilan.regles)}, dont {bilan.compter_origines(bilan.regles)}.")
    print(f"Première version : {bilan.premiere.verdict}.")
    for f in bilan.decrites:
        print(f"- {f.ident} · {f.nom} : {bilan.etat(f)}")
    for q in bilan.ouvertes:
        print(f"- {q.ident} · {q.demande} (en attendant : {q.en_attendant.rstrip('.')} ; répond : {q.qui}"
              + (f" ; bloque {', '.join(q.bloque)})" if q.bloque else ")"))
    for a in d.agregats.values():
        if refus := d.refus(a):
            print(f"- {a.nom} refuse : {' ; '.join(refus)}")
    print(f"Prochains identifiants libres : {bilan.libres}.")
    if bilan.signaux:
        print(f"\nÀ surveiller ({len(bilan.signaux)})\n" + "\n".join(f"- {s}" for s in bilan.signaux))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Relie le modèle du métier et ses règles aux fonctions, et dit lesquelles sont prêtes à coder.")
    parser.add_argument("--dossier", default=".", help="dossier du projet (par défaut : le dossier courant)")
    parser.add_argument("--simulation", action="store_true", help="contrôle et montre l'état des fonctions, sans rien écrire")
    args = parser.parse_args(argv)

    depart = Path(args.dossier).expanduser().resolve()
    racine = pv.trouver_projet(depart)
    if racine is None:
        print(f"Erreur : pas de projet.yaml dans {depart} ni au-dessus. Crée le projet avec /socle:nouveau-projet.")
        return 2
    if not (racine / pv.FONCTIONS).is_file():
        print(f"Erreur : {pv.FONCTIONS} n'existe pas encore. Ce qu'on construit se décide d'abord, avec /produit:premiere-version.")
        return 2
    if not (racine / DOMAINE).is_file():
        print(f"Erreur : {DOMAINE} n'existe pas encore. C'est le modèle du métier, à écrire d'abord.")
        return 2

    problemes: list[str] = []
    version, temps = pv.lire_version(racine, problemes), pv.lire_temps(racine, problemes)
    donnees = pv.lire_yaml(racine / DOMAINE, problemes)
    bilan = None
    if not problemes:
        maquette = racine / MAQUETTE
        ecrans = Ecrans(maquette.read_text(encoding="utf-8", errors="replace")) if maquette.is_file() else None
        domaine = Lecteur(donnees, version, ecrans, problemes).lire()
        specs = lire_specifications(racine, version, domaine, problemes)
        journal = racine / TRACES[0]
        bilan = Bilan(version, pv.Bilan(version, temps), domaine, specs, ecrans,
                      journal.read_text(encoding="utf-8") if journal.is_file() else "")
    if problemes or bilan is None:
        print(f"À corriger ({len(problemes)}), rien n'a été écrit :")
        for probleme in problemes:
            print(f"- {probleme}")
        return 1

    raconter(bilan)
    document = racine / DOCUMENT
    avant = document.read_text(encoding="utf-8") if document.is_file() else ""
    for remarque in relire_document(avant, bilan):
        print(f"À revoir : {remarque}")
    if args.simulation:
        print("Simulation : rien n'a été écrit.")
        return 0
    deux_lignes = "\n".join(LIGNES_ZONE)
    if not avant:
        print(f"{DOCUMENT} n'existe pas encore. Écris-le avec ces deux lignes à l'endroit des tableaux, puis relance-moi :\n{deux_lignes}")
        return 0
    if len(ZONE.findall(avant)) != 1:
        print(f"{DOCUMENT} n'a pas été modifié : il lui faut ces deux lignes, une seule fois, à l'endroit des tableaux :\n{deux_lignes}")
        return 1
    apres = ZONE.sub(lambda m: f"{m.group(1)}\n\n{ecrire_zone(bilan)}\n{m.group(3)}", avant)
    if apres == avant:
        print(f"{DOCUMENT} était déjà à jour.")
        return 0
    document.write_text(apres, encoding="utf-8")
    print(f"{DOCUMENT} est à jour. Relis les phrases autour : elles citent peut-être un ancien état.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
