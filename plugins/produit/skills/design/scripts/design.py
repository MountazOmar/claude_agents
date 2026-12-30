#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6"]
# ///
"""Compte les clics et les champs de chaque geste, tient l'identité du produit, et accorde la maquette et les spécifications.

Lit dans le projet :
- produit/design/systeme.yaml : l'identité, ce qu'on vient faire (les gestes, leur chemin, leur limite), les motifs, les composants, les mots ;
- produit/maquette/maquette.html : les écrans ;
- produit/fonctions.yaml, puis, s'ils existent, produit/domaine.yaml, produit/specifications/F-NN-….feature,
  produit/maquette/plan-de-test.md, les notes d'entretien et le registre des sources.

Écrit :
- produit/design/tokens.css et produit/design/design-system.html : les jetons calculés, et le système à regarder ;
- les tableaux de produit/design/design-system.md, entre « <!-- design … --> » et « <!-- fin du design --> » ;
- une ligne dans produit/design/mesures.csv quand un geste coûte plus, ou moins, qu'avant ;
- l'identité dans la maquette (son premier bloc <style>), et les lignes « Interface : » des spécifications.

Avec --inventaire, décrit la maquette telle qu'elle est (boutons, champs, chemins, styles écrits à la main), sans
systeme.yaml et sans rien écrire. Avec --simulation, contrôle tout sans rien écrire.

Codes de sortie : 0 s'il n'y a rien à corriger ; 1 sinon (si l'erreur est dans systeme.yaml, rien n'est écrit) ; 2 si le
dossier n'est pas un projet, ou s'il lui manque produit/fonctions.yaml, la maquette ou systeme.yaml.

Usage : uv run design.py [--dossier <projet>] [--inventaire | --simulation]
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import difflib
import html
import io
import math
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from functools import cached_property
from html.parser import HTMLParser
from itertools import pairwise
from pathlib import Path
from typing import Collection, Iterator

import yaml

sys.dont_write_bytecode = True
SKILLS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SKILLS / "premiere-version/scripts"))
import premiere_version as pv  # noqa: E402

BASE = SKILLS / "prototype/assets/base.html"
MODELE_PAGE = Path(__file__).resolve().parents[1] / "assets/design-system.html"
SYSTEME = "produit/design/systeme.yaml"
DOCUMENT = "produit/design/design-system.md"
PAGE = "produit/design/design-system.html"
TOKENS = "produit/design/tokens.css"
MESURES = "produit/design/mesures.csv"
MAQUETTE = "produit/maquette/maquette.html"
PLAN = "produit/maquette/plan-de-test.md"
DOMAINE = "produit/domaine.yaml"
SPECIFICATIONS = "produit/specifications"
ENTRETIENS = "etudes/clients/entretiens"
REGISTRE = "business/sources.md"
LIGNES_ZONE = ("<!-- design : rempli par design.py -->", "<!-- fin du design -->")
ZONE = re.compile(r"(<!--\s*design\b[^>]*-->)(.*?)(<!--\s*fin du design\s*-->)", re.DOTALL)
REPERE = re.compile(r"<!--\s*(?:fin du )?design\b[^>]*-->\n?")

LONGUEUR, LONGUEUR_MOT = 160, 40   # caractères : une case de tableau, un bouton sur un téléphone
MOTS_MAXIMUM = 500                 # hors tableaux du script
MOTIFS_MAXIMUM = 8

IDENTITE_PAR_DEFAUT = {"accent": "#2b4a6f", "gris": "froid"}  # celle de base.html : un gris ardoise qui n'appartient à personne
ACCENTS_DE_LA_BASE = ("#2b4a6f", "#245a4c")
POLICE = 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif'
MENTION = '"Maquette · données inventées"'
GRIS = {"chaud": (75, 1), "froid": (250, 1), "neutre": (0, 0)}                     # teinte, et si elle se voit
ETATS = {"alerte": ("alerte-douce", 32, .13), "attente": ("attente-douce", 78, .09), "ok": ("ok-doux", 150, .1)}
DENSITES = {"serree": (46, 52), "normale": (50, 60), "aeree": (56, 72)}            # hauteur d'un bouton, d'une ligne
TAILLES = {"texte-note": .8125, "texte-aide": .875, "texte": 1, "texte-fort": 1.125, "texte-titre": 1.375, "texte-chiffre": 1.875,
           "texte-geant": 3.25}
ESPACES = (4, 8, 12, 16, 24, 32, 48)
ROLES = {
    "fond": "derrière tout", "surface": "listes, champs, barres", "encre": "le texte", "encre-douce": "les précisions",
    "trait": "ce qui sépare", "trait-champ": "le bord des champs", "accent": "le bouton principal", "sur-accent": "ce qu'on lit dessus",
    "accent-texte": "liens, et ce qui est choisi", "accent-doux": "fond de ce qui est choisi", "alerte": "en retard, refusé, supprimer",
    "alerte-douce": "fond d'une alerte", "attente": "pas encore, à surveiller", "attente-douce": "fond d'une attente", "ok": "fait, payé, prêt",
    "ok-doux": "fond de ce qui est fait", "barre-fond": "la barre du haut", "barre-encre": "ce qu'on lit dessus", "barre-trait": "son bord",
}
EMPLOIS = {  # parmi quelles couleurs choisir, selon ce qu'on peint
    "background": ("fond", "surface", "accent", "accent-doux", "alerte", "alerte-douce", "attente-douce", "ok-doux"),
    "border": ("trait", "trait-champ", "accent", "alerte", "attente", "ok"),
    "color": ("encre", "encre-douce", "accent-texte", "sur-accent", "alerte", "attente", "ok"),
}
PAIRES = (  # ce qui se lit sur quoi, et le contraste voulu. Les WCAG 2.2 demandent 4,5 pour un texte et 3 pour le bord d'un champ
    ("encre", "fond", 7), ("encre", "surface", 7), ("encre", "accent-doux", 4.5), ("encre-douce", "fond", 4.5),
    ("encre-douce", "surface", 4.5), ("accent", "surface", 1.15), ("sur-accent", "accent", 4.5), ("accent-texte", "fond", 4.5),
    ("accent-texte", "surface", 4.5), ("accent-texte", "accent-doux", 4.5), ("alerte", "alerte-douce", 4.5), ("alerte", "surface", 4.5),
    ("attente", "attente-douce", 4.5), ("ok", "ok-doux", 4.5), ("barre-encre", "barre-fond", 4.5), ("trait-champ", "surface", 3),
    ("trait-champ", "fond", 3),
)

COMPOSANTS = {  # ceux de base.html, dans l'ordre d'un écran
    "barre": "le titre de l'écran, et le retour", "contenu": "ce que l'écran montre, une chose sous l'autre",
    "chiffre": "le seul nombre qu'on vient chercher, en très grand", "bilan": "deux ou trois nombres qui résument",
    "liste": "des choses du même genre", "ligne": "une chose de la liste ; elle s'ouvre, se coche, ou porte son geste",
    "case": "ce qui se fait d'un seul clic, et se défait de même", "badge": "un état, dit par un mot",
    "message": "ce qui vient de se passer, et comment le défaire", "champ": "une information à taper",
    "choix": "de deux à cinq réponses, la plus courante déjà choisie", "bouton": "ce que l'écran propose de faire",
    "action-bas": "la place du bouton principal, sous le pouce", "onglets": "les rubriques du produit, partout les mêmes",
    "vide": "rien à montrer : pourquoi, et quoi faire", "fil": "une conversation", "bulle": "un message reçu ou envoyé",
    "courriel": "un courriel reçu", "page": "un écran d'ordinateur", "menu": "les rubriques, sur un ordinateur",
    "tableau": "des lignes à comparer, sur un ordinateur",
}
PARTIES = {"ecran", "retour", "texte", "valeur", "icone", "aide", "erreur", "nombre", "moi", "cochee", "ok", "attente", "alerte",
           "secondaire", "discret", "danger", "petit"}
VARIANTES = ("secondaire", "discret", "danger")
CADRES = {"li": ("ul", "ol", "menu"), **dict.fromkeys(("thead", "tbody", "tfoot", "tr", "th", "td"), ("table",))}
CONTENANTS = ("contenu", "ligne", "action-bas", "fil", "page")  # se montrent avec ce qu'ils contiennent

CLES = ("identite", "gestes", "motifs", "composants", "mots")
CLES_IDENTITE = ("caractere", "signe", "adresse", "accent", "raison", "gris", "contraste", "barre", "texte", "rayon", "densite",
                 "police", "police_titre", "couleurs")
CLES_GESTE = ("mot", "fonction", "chemin", "exception", "souvent", "clics", "champs", "motifs")
CLES_MOTIF = ("nom", "quand", "fait", "ecrans")
PERIODES = {"par jour": 20, "par semaine": 4, "par mois": 1, "le premier jour": 1}  # un mois de vingt jours ouvrés

NOM = re.compile(r"[A-Z][A-Za-z0-9]*")
ID_MOTIF = re.compile(r"M-\d{2,}")
HEXA = re.compile(r"#(?:[0-9a-f]{3}|[0-9a-f]{6})", re.IGNORECASE)
SOUVENT = re.compile(r"(\d+)\s+(?:fois\s+)?(par jour|par semaine|par mois|le premier jour)\b\W*(.*)", re.IGNORECASE)
CITE = re.compile(r"\b(?:F-\d{2,}|P-\d+|M-\d{2,})\b")
CREUX = ("valider", "ok", "oui", "non", "soumettre", "confirmer", "continuer", "suivant", "terminer", "cliquez", "cliquer")
FINISSEURS = (*CREUX, "enregistrer", "sauvegarder", "ajouter", "creer")  # au bout d'un geste qui a déjà son verbe
TU, VOUS = re.compile(r"\b(?:tu|toi|tes|ton|ta)\b", re.IGNORECASE), re.compile(r"\b(?:vous|votre|vos)\b", re.IGNORECASE)
EMOJI = re.compile(r"[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50]")
CLAVIERS = (  # libellé du champ, ce qu'il lui faut, et comment on le voit
    (re.compile(r"t[ée]l[ée]phone|portable|whatsapp|\bsms\b", re.IGNORECASE), 'type="tel"', ("tel",)),
    (re.compile(r"courriel|e-?mail|adresse [ée]lectronique", re.IGNORECASE), 'type="email"', ("email",)),
    (re.compile(r"montant|\bprix\b|somme|combien|quantit[ée]|€|\bmad\b|\bnombre\b", re.IGNORECASE), 'inputmode="decimal"',
     ("numeric", "decimal", "number")),
)
DATE = re.compile(r"\b(?:date|jour)\b", re.IGNORECASE)
FACULTATIF = re.compile(r"facultatif|optionnel", re.IGNORECASE)

DECLARATION = re.compile(r"(--[\w-]+|[a-z-]+)\s*:\s*([^;{}]+)")
COULEUR_ECRITE = re.compile(r"#[0-9a-f]{3,8}\b|\b(?:rgb|hsl|hwb|lab|lch|oklab|oklch)a?\([^)]*\)", re.IGNORECASE)
COULEUR_NOMMEE = re.compile(r"\b(?:white|black|red|green|blue|gr[ae]y|orange|yellow|pink|purple|brown|navy|teal|gold|silver)\b",
                            re.IGNORECASE)
TAILLE_ECRITE = re.compile(r"(?<![\w-])(\d*\.?\d+)(px|rem|em|%)")
ESPACE = re.compile(r"padding|margin|gap|(?:row|column)-gap|inset")
PORTE_UNE_COULEUR = re.compile(r"color|background|border|fill|stroke|shadow|outline")
ROOT = re.compile(r":root\s*\{[^}]*\}")
LIGNE_INTERFACE = re.compile(r"^[ \t]*Interface :.*\n", re.MULTILINE)
MOT_CLE = re.compile(r"\s*(?:@|(?:Contexte|Règle|Exemples?|Scénario|Plan du [sS]cénario)\s*:)")


# ---------------------------------------------------------------------------
# Couleurs. Les nuances se cherchent dans OKLab, où une même clarté se voit pareil d'une teinte à l'autre.
# ---------------------------------------------------------------------------

def composantes(hexa: str) -> list[float]:
    """Rouge, vert et bleu en lumière linéaire."""
    chiffres = hexa.lstrip("#")
    chiffres = "".join(c * 2 for c in chiffres) if len(chiffres) == 3 else chiffres
    valeurs = [int(chiffres[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in valeurs]


def vers_oklch(hexa: str) -> tuple[float, float, float]:
    """Clarté, vivacité et teinte. Matrices de Björn Ottosson, domaine public."""
    r, v, b = composantes(hexa)
    l, m, s = (x ** (1 / 3) for x in (.4122214708 * r + .5363325363 * v + .0514459929 * b,
                                      .2119034982 * r + .6806995451 * v + .1073969566 * b,
                                      .0883024619 * r + .2817188376 * v + .6299787005 * b))
    axe_a = 1.9779984951 * l - 2.4285922050 * m + .4505937099 * s
    axe_b = .0259040371 * l + .7827717662 * m - .8086757660 * s
    clarte = .2104542553 * l + .7936177850 * m - .0040720468 * s
    return clarte, math.hypot(axe_a, axe_b), math.degrees(math.atan2(axe_b, axe_a)) % 360


def depuis_oklch(clarte: float, vivacite: float, teinte: float) -> str:
    """La couleur affichable la plus proche : on perd de la vivacité plutôt que de changer de teinte."""
    while True:
        axe_a, axe_b = vivacite * math.cos(math.radians(teinte)), vivacite * math.sin(math.radians(teinte))
        l, m, s = ((clarte + .3963377774 * axe_a + .2158037573 * axe_b) ** 3, (clarte - .1055613458 * axe_a - .0638541728 * axe_b) ** 3,
                   (clarte - .0894841775 * axe_a - 1.2914855480 * axe_b) ** 3)
        rvb = (4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s,
               -.0041960863 * l - .7034186147 * m + 1.7076147010 * s)
        if vivacite <= 0 or all(-.0005 <= c <= 1.0005 for c in rvb):
            break
        vivacite = max(0., vivacite - .004)
    bornees = [min(1., max(0., c)) for c in rvb]
    return "#" + "".join(f"{round(255 * (12.92 * c if c <= .0031308 else 1.055 * c ** (1 / 2.4) - .055)):02x}" for c in bornees)


def contraste(une: str, autre: str) -> float:
    clartes = sorted(sum(p * c for p, c in zip((.2126, .7152, .0722), composantes(x))) for x in (une, autre))
    return (clartes[1] + .05) / (clartes[0] + .05)


def distance(une: str, autre: str) -> float:
    """À quel point deux couleurs se distinguent. Sous 0,04, on prend l'une pour l'autre d'un produit à l'autre."""
    return math.dist(*((c, v * math.cos(math.radians(t)), v * math.sin(math.radians(t))) for c, v, t in map(vers_oklch, (une, autre))))


def foncer(teinte: float, vivacite: float, fonds: list[str], voulu: float) -> str:
    """La plus claire de cette teinte qui se lise sur tous ces fonds."""
    bas, haut = 0., 1.
    for _ in range(24):
        milieu = (bas + haut) / 2
        if min(contraste(depuis_oklch(milieu, vivacite, teinte), f) for f in fonds) >= voulu:
            bas = milieu
        else:
            haut = milieu
    return depuis_oklch(bas, vivacite, teinte)


# ---------------------------------------------------------------------------
# Le système
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Identite:
    accent: str
    gris: str = "neutre"
    contraste: str = "normal"
    barre: str = "claire"
    texte: int = 16
    rayon: int = 10
    densite: str = "normale"
    police: str = POLICE
    police_titre: str = ""
    couleurs: tuple[tuple[str, str], ...] = ()  # imposées, à la place de celles du calcul
    caractere: str = ""
    signe: str = ""
    adresse: str = ""
    raison: str = ""

    @cached_property
    def palette(self) -> dict[str, str]:
        """Une couleur choisie, les autres calculées pour se lire dessus ou dessous."""
        teinte, visible = GRIS[self.gris]
        fort = self.contraste == "fort"
        p = {"fond": "#ffffff" if fort else depuis_oklch(.972, .005 * visible, teinte), "surface": "#ffffff"}
        p["encre"] = foncer(teinte, .012 * visible, [p["fond"]], 17 if fort else 14)
        p["encre-douce"] = foncer(teinte, .014 * visible, [p["fond"]], 8 if fort else 5.8)
        p["trait"] = foncer(teinte, .008 * visible, [p["surface"]], 1.7 if fort else 1.35)
        p["trait-champ"] = foncer(teinte, .014 * visible, [p["fond"]], 5 if fort else 3.6)
        _, vivacite, teinte = vers_oklch(self.accent)
        voulu = 7 if fort else 4.5
        doux = depuis_oklch(.95, min(vivacite * .3, .035), teinte)
        lisible = min(contraste(self.accent, f) for f in (p["fond"], p["surface"], doux)) >= voulu
        p["accent"] = self.accent.lower()
        p["sur-accent"] = "#ffffff" if contraste("#ffffff", self.accent) >= 4.5 else p["encre"]
        p["accent-texte"] = p["accent"] if lisible else foncer(teinte, vivacite, [p["fond"], doux], voulu)
        p["accent-doux"] = doux
        for nom, (nom_doux, teinte, vivacite) in ETATS.items():
            p[nom_doux] = depuis_oklch(.95, .032, teinte)
            p[nom] = foncer(teinte, vivacite, [p[nom_doux], p["fond"]], 7.5 if fort else 6)
        p |= {nom: valeur.lower() for nom, valeur in self.couleurs if not nom.startswith("barre-")}
        pleine = self.barre == "pleine"
        p |= {"barre-fond": p["accent"] if pleine else p["surface"], "barre-encre": p["sur-accent"] if pleine else p["encre"],
              "barre-trait": p["accent"] if pleine else p["trait"]}
        return p | {nom: valeur.lower() for nom, valeur in self.couleurs if nom.startswith("barre-")}

    @cached_property
    def jetons(self) -> dict[str, str]:
        touche, ligne = DENSITES[self.densite]
        return {**{nom: self.palette[nom] for nom in ROLES}, "police": self.police, "police-titre": self.police_titre or "var(--police)",
                **{nom: f"{round(self.texte * part)}px" for nom, part in TAILLES.items()},
                **{f"espace-{rang}": f"{pas}px" for rang, pas in enumerate(ESPACES, start=1)},
                "rayon-petit": f"{round(self.rayon * .6)}px", "rayon": f"{self.rayon}px", "rayon-grand": f"{round(self.rayon * 1.6)}px",
                "touche": f"{touche}px", "ligne": f"{ligne}px"}

    def ecrire(self, mention: str = "") -> str:
        lignes = {**self.jetons, **({"mention": mention} if mention else {})}
        return ":root {\n" + "".join(f"  --{nom}: {valeur};\n" for nom, valeur in lignes.items()) + "}"

    @property
    def illisibles(self) -> list[tuple[str, str, float, float]]:
        """Les paires trop peu contrastées, avec leur contraste et celui qu'il faut."""
        mesurees = [(dessus, dessous, contraste(self.palette[dessus], self.palette[dessous]), voulu) for dessus, dessous, voulu in PAIRES]
        return [paire for paire in mesurees if paire[2] < paire[3] - .005]

    @property
    def fait_peur(self) -> bool:
        """Un bouton rouge dit « danger » avant de dire ce qu'il fait."""
        _, vivacite, teinte = vers_oklch(self.accent)
        return vivacite >= .08 and abs((teinte - ETATS["alerte"][1] + 180) % 360 - 180) < 18


@dataclass(frozen=True)
class Geste:
    nom: str
    mot: str
    fonctions: tuple[str, ...]
    chemin: tuple[str, ...]
    exception: tuple[str, ...]
    souvent: str
    par_mois: int | None
    clics: int                 # au plus
    champs: dict[str, str]     # l'identifiant du champ, et ce qui le rend nécessaire
    motifs: tuple[str, ...]

    @property
    def verbe(self) -> str:
        return premier_mot(self.mot)

    @property
    def laisses(self) -> set[str]:
        """Ceux que ce geste traverse sans les remplir, comme la recherche d'une liste où l'on vient ajouter."""
        return {ident for ident, raison in self.champs.items() if pv.sans_accents(raison).startswith("laisse vide")}


@dataclass(frozen=True)
class Motif:
    ident: str
    nom: str
    quand: str
    fait: str
    ecrans: tuple[str, ...]


@dataclass(frozen=True)
class Systeme:
    identite: Identite
    gestes: dict[str, Geste]
    motifs: dict[str, Motif]
    composants: dict[str, str]
    mots: dict[str, str]

    @property
    def verbes(self) -> dict[str, str]:
        """Le premier mot de chaque bouton permis, et l'expression dont il vient."""
        return {premier_mot(m): m for m in (*self.mots, *(g.mot for g in self.gestes.values() if g.clics))}

    def gestes_de(self, fonction: str) -> list[Geste]:
        return [g for g in self.gestes.values() if fonction in g.fonctions]


def virgule(valeur: float) -> str:
    """Arrondi vers le bas : un contraste de 4,46 ne s'annonce pas à 4,5."""
    return pv.nombre(math.floor(valeur * 10) / 10)


def lire_texte(chemin: Path, problemes: list[str]) -> str:
    """Le contenu d'un fichier que le script va peut-être réécrire : dans un autre encodage, il s'abîmerait."""
    try:
        return chemin.read_text(encoding="utf-8") if chemin.is_file() else ""
    except UnicodeDecodeError:
        problemes.append(f"{chemin.name} : enregistré dans un autre encodage. Enregistre-le en UTF-8.")
        return ""


def lire_les_preuves(racine: Path) -> str:
    """Les entretiens notés et les sources inscrites : ce qu'une fréquence peut citer."""
    registre = racine / REGISTRE
    return " ".join(c.name for c in (racine / ENTRETIENS).glob("E-*.md")) + (
        registre.read_text(encoding="utf-8", errors="replace") if registre.is_file() else "")


def premier_mot(libelle: str) -> str:
    mots = re.findall(r"\w+", pv.sans_accents(libelle))
    return mots[0] if mots else ""


def en_mots(texte: str) -> str:
    return " ".join(re.findall(r"\w+", pv.sans_accents(texte)))


def dire_cout(clics: int, champs: int) -> str:
    if not clics and not champs:
        return "visible sans rien toucher"
    return pv.pluriel(clics, "clic") + (f", {pv.pluriel(champs, 'champ')}" if champs else "")


def dire_ecrans(ecrans, combien: int = 5) -> str:
    noms = [f"#{e}" for e in dict.fromkeys(ecrans)]
    return ", ".join(noms[:combien]) + (f" et {len(noms) - combien} autres" if len(noms) > combien else "")


class Lecteur:
    """Lit systeme.yaml. Chaque erreur dit où elle est et comment la corriger."""

    fichier = Path(SYSTEME).name

    def __init__(self, donnees: dict, version: pv.Version, maquette: "Maquette", preuves: str, problemes: list[str]) -> None:
        self.donnees, self.maquette, self.preuves, self.problemes = donnees, maquette, preuves, problemes
        self.fonctions = {f.ident: f for f in version.fonctions}

    def signaler(self, lieu: str, message: str) -> None:
        self.problemes.append(f"{self.fichier} · {lieu} : {message}")

    def texte(self, brut: dict, cle: str, lieu: str, pourquoi: str = "", maximum: int = LONGUEUR) -> str:
        return pv.texte(brut, cle, f"{self.fichier} · {lieu}", self.problemes, pourquoi, maximum)

    def section(self, nom: str) -> dict:
        brut = self.donnees.get(nom)
        if brut is not None and not isinstance(brut, dict):
            self.signaler(nom, "écris une entrée par ligne, « nom: … ».")
        return brut if isinstance(brut, dict) else {}

    def choix(self, brut: dict, cle: str, possibles, defaut: str) -> str:
        valeur = pv.sans_accents(brut[cle]) if brut.get(cle) is not None else defaut
        if valeur not in possibles:
            self.signaler(f"identite · {cle}", f"« {brut[cle]} » n'est pas prévu. Attendus : {', '.join(possibles)}.")
            return defaut
        return valeur

    def entier(self, brut: dict, cle: str, lieu: str, bas: int, haut: int, defaut: int) -> int:
        valeur = brut.get(cle, defaut)
        if not isinstance(valeur, int) or isinstance(valeur, bool) or not bas <= valeur <= haut:
            self.signaler(lieu, f"« {valeur} » n'est pas possible : un nombre entier de {bas} à {haut}.")
            return defaut
        return valeur

    def ecrans(self, brut: object, lieu: str) -> tuple[str, ...]:
        cites = tuple(e.lstrip("#") for e in pv.liste(brut))
        if inconnus := [e for e in cites if e not in self.maquette.ecrans]:
            self.signaler(lieu, f"{dire_ecrans(inconnus)} n'est pas un écran de la maquette.")
        return tuple(e for e in cites if e in self.maquette.ecrans)

    def lire(self) -> Systeme:
        pv.signaler_inconnues(self.donnees, CLES, self.fichier, self.problemes)
        identite = self.identite()
        motifs = {i: m for i, brut in self.section("motifs").items() if (m := self.motif(str(i), brut))}
        gestes = {n: g for n, brut in self.section("gestes").items() if (g := self.geste(str(n), brut, motifs))}
        if not gestes and not self.section("gestes"):
            self.signaler("gestes", "aucun geste : décris ce que la personne vient faire, avec son chemin dans la maquette.")
        return Systeme(identite, gestes, motifs, self.composants(), self.mots())

    def identite(self) -> Identite:
        brut, lieu = self.section("identite"), "identite"
        pv.signaler_inconnues(brut, CLES_IDENTITE, f"{self.fichier} · {lieu}", self.problemes)
        accent = str(brut.get("accent") or "").strip()
        if not HEXA.fullmatch(accent):
            self.signaler(f"{lieu} · accent", 'la seule couleur à choisir, entre guillemets, comme "#1f5fa8".')
            accent = IDENTITE_PAR_DEFAUT["accent"]
        imposees = []
        couleurs = brut.get("couleurs") or {}
        for nom, valeur in couleurs.items() if isinstance(couleurs, dict) else ():
            if nom not in ROLES or nom == "accent" or not HEXA.fullmatch(str(valeur)):
                self.signaler(f"{lieu} · couleurs", f"« {nom}: {valeur} » n'est pas compris. Attendus : "
                              f"{', '.join(n for n in ROLES if n != 'accent')}, avec une valeur comme \"#1f5fa8\".")
            else:
                imposees.append((nom, str(valeur)))
        if not isinstance(couleurs, dict):
            self.signaler(f"{lieu} · couleurs", 'écris « couleurs: {alerte: "#9b2c12"} ».')
        adresse = pv.sans_accents(brut.get("adresse", ""))
        if adresse not in ("tu", "vous"):
            self.signaler(f"{lieu} · adresse", "dis si le produit tutoie ou vouvoie : tu, ou vous.")
        lue = Identite(
            accent, self.choix(brut, "gris", tuple(GRIS), "neutre"), self.choix(brut, "contraste", ("normal", "fort"), "normal"),
            self.choix(brut, "barre", ("claire", "pleine"), "claire"), self.entier(brut, "texte", f"{lieu} · texte", 16, 20, 16),
            self.entier(brut, "rayon", f"{lieu} · rayon", 0, 28, 10), self.choix(brut, "densite", tuple(DENSITES), "normale"),
            self.police(brut, "police") or POLICE, self.police(brut, "police_titre"), tuple(imposees),
            self.texte(brut, "caractere", lieu, "le produit en une phrase : à quoi il doit faire penser"),
            self.texte(brut, "signe", lieu, "la seule chose qu'on doit reconnaître d'un coup d'œil"), adresse,
            self.texte(brut, "raison", lieu, "d'où vient cette couleur, dans le métier ou chez le fondateur"))
        for dessus, dessous, rapport, voulu in lue.illisibles:
            faible = f"contraste de {virgule(rapport)} pour {virgule(voulu)} demandés."
            if dessus == "sur-accent":
                _, vivacite, teinte = vers_oklch(accent)
                self.signaler(f"{lieu} · accent", f"ni le blanc ni l'encre ne se lisent sur cet accent : {faible} "
                              f'Prends "{foncer(teinte, vivacite, ["#ffffff"], 4.6)}", la même en plus foncé.')
            else:
                self.signaler(lieu, f"{dessus} ({lue.palette[dessus]}) se voit mal sur {dessous} ({lue.palette[dessous]}) : {faible}")
        return lue

    def police(self, brut: dict, cle: str) -> str:
        nom = " ".join(str(brut.get(cle) or "").split())
        if nom and not re.fullmatch(r"[\w\s,.'\"-]+", nom):
            self.signaler(f"identite · {cle}", "des noms de polices séparés par des virgules, la plus courante en dernier.")
            return ""
        return "" if pv.sans_accents(nom) in ("", "systeme") else nom

    def motif(self, ident: str, brut: object) -> Motif | None:
        lieu = f"motifs · {ident}"
        if not ID_MOTIF.fullmatch(ident) or not isinstance(brut, dict):
            self.signaler(lieu, "un motif s'écrit « M-01: {nom: …, quand: …, fait: …} ».")
            return None
        pv.signaler_inconnues(brut, CLES_MOTIF, f"{self.fichier} · {lieu}", self.problemes)
        return Motif(ident, self.texte(brut, "nom", lieu, "son nom, en quelques mots", 60),
                     self.texte(brut, "quand", lieu, "la situation qui l'appelle"),
                     self.texte(brut, "fait", lieu, "ce qui se passe alors, toujours pareil", 240), self.ecrans(brut.get("ecrans"), lieu))

    def geste(self, nom: str, brut: object, motifs: dict[str, Motif]) -> Geste | None:
        lieu = f"gestes · {nom}"
        if not NOM.fullmatch(nom):
            self.signaler(lieu, "le nom de la commande ou de la vue, comme NoterVelo : une majuscule, ni accent ni espace.")
            return None
        if not isinstance(brut, dict):
            self.signaler(lieu, f"décris-le avec {', '.join(CLES_GESTE)}.")
            return None
        pv.signaler_inconnues(brut, CLES_GESTE, f"{self.fichier} · {lieu}", self.problemes)
        fonctions = tuple(pv.liste(brut.get("fonction")))
        if not fonctions:
            self.signaler(f"{lieu} · fonction", "dis laquelle il réalise, comme F-01.")
        for ident in fonctions:
            if ident not in self.fonctions:
                self.signaler(f"{lieu} · fonction", f"« {ident} » n'est pas dans {pv.FONCTIONS}.")
            elif self.fonctions[ident].quand not in ("v1", "a la main"):
                self.signaler(f"{lieu} · fonction", f"{ident} est « {pv.QUAND[self.fonctions[ident].quand]} » : ce qui attend n'a pas de geste.")
        chemin = self.ecrans(brut.get("chemin"), f"{lieu} · chemin")
        if not pv.liste(brut.get("chemin")):
            self.signaler(f"{lieu} · chemin", "les écrans traversés, du premier au résultat, comme [atelier, noter, velo-note].")
        champs = brut.get("champs") or {}
        if not isinstance(champs, dict) or not all(isinstance(r, str) and r.strip() for r in champs.values()):
            self.signaler(f"{lieu} · champs", "chaque champ dit pourquoi on ne peut pas s'en passer, comme "
                          "« telephone: \"c'est là que partira le message\" ».")
            champs = {}
        if inconnus := [m for m in pv.liste(brut.get("motifs")) if m not in motifs]:
            self.signaler(f"{lieu} · motifs", f"{pv.enumerer(inconnus)} n'est pas dans les motifs.")
        if "clics" not in brut:
            self.signaler(f"{lieu} · clics", "le nombre de clics à ne pas dépasser, 0 pour ce qui se voit en ouvrant.")
        souvent, par_mois = self.texte(brut, "souvent", lieu), None
        if souvent and (lu := SOUVENT.match(souvent)):
            par_mois = int(lu[1]) * PERIODES[lu[2].lower()]
        elif souvent:
            self.signaler(f"{lieu} · souvent", "commence par un nombre et une période : « 6 par jour, d'après E-02 ». Périodes : "
                          + ", ".join(PERIODES) + ".")
        if inconnues := [i for i in pv.ID_PREUVE.findall(souvent) if i not in self.preuves]:
            self.signaler(f"{lieu} · souvent", f"{pv.enumerer(inconnues)} n'est ni dans {ENTRETIENS}/, ni dans {REGISTRE}.")
        mot = self.texte(brut, "mot", lieu, "ce que dit le bouton, ou l'écran pour une chose qu'on regarde", LONGUEUR_MOT)
        return Geste(nom, mot, fonctions, chemin, self.ecrans(brut.get("exception"), f"{lieu} · exception"), souvent, par_mois,
                     self.entier(brut, "clics", f"{lieu} · clics", 0, 30, 0), {str(c): " ".join(str(r).split()) for c, r in champs.items()},
                     tuple(m for m in pv.liste(brut.get("motifs")) if m in motifs))

    def composants(self) -> dict[str, str]:
        lus = {}
        for classe, role in self.section("composants").items():
            if str(classe) in COMPOSANTS or str(classe) in PARTIES:
                self.signaler(f"composants · {classe}", "il existe déjà dans la base : n'écris ici que ceux que tu ajoutes.")
            elif not re.fullmatch(r"[a-z][a-z0-9-]*", str(classe)) or not isinstance(role, str) or not role.strip():
                self.signaler(f"composants · {classe}", "écris « jauge: \"à quoi elle sert\" », avec le nom de sa classe.")
            else:
                lus[str(classe)] = " ".join(role.split())
        return lus

    def mots(self) -> dict[str, str]:
        lus = {}
        for mot, role in self.section("mots").items():
            if premier_mot(str(mot)) in CREUX:
                self.signaler(f"mots · {mot}", "ce bouton ne dit pas ce qui va se passer. Nomme l'action.")
            elif not isinstance(role, str) or not role.strip():
                self.signaler(f"mots · {mot}", "dis ce que fait ce bouton, partout où il apparaît.")
            else:
                lus[str(mot)] = " ".join(role.split())
        return lus


# ---------------------------------------------------------------------------
# La maquette
# ---------------------------------------------------------------------------

@dataclass(eq=False)
class Noeud:
    balise: str
    attributs: dict[str, str]
    ligne: int
    parent: "Noeud | None" = None
    enfants: "list[Noeud | str]" = field(default_factory=list)

    @cached_property
    def classes(self) -> list[str]:
        return self.attributs.get("class", "").split()

    def tous(self) -> "Iterator[Noeud]":
        for enfant in self.enfants:
            if isinstance(enfant, Noeud):
                yield enfant
                yield from enfant.tous()

    def brut(self) -> str:
        return "".join(e if isinstance(e, str) else e.brut() for e in self.enfants)

    @cached_property
    def texte(self) -> str:
        return " ".join(self.brut().split())

    def copie(self, prefixe: str) -> str:
        """Le même élément, pour une autre page : ses liens ouvrent la maquette, ses identifiants restent uniques, ses listes sont courtes."""
        attributs = {n: v for n, v in self.attributs.items() if not n.startswith("on")}
        for nom in ("id", "for", "name", "aria-describedby", "aria-labelledby"):
            if attributs.get(nom):
                attributs[nom] = prefixe + attributs[nom]
        if self.balise == "a" and attributs.get("href", "").startswith("#"):
            attributs["href"] = f"../{'/'.join(MAQUETTE.split('/')[1:])}{attributs['href']}"
        ouvrante = f"<{self.balise}" + "".join(f' {n}="{html.escape(v)}"' for n, v in attributs.items()) + ">"
        if self.balise in Arbre.VIDES:
            return ouvrante
        enfants, noeuds = [], 0
        for enfant in self.enfants:
            noeuds += isinstance(enfant, Noeud)
            if noeuds <= 3 or not {"liste", "fil"} & set(self.classes):
                enfants.append(html.escape(enfant) if isinstance(enfant, str) else enfant.copie(prefixe))
        return ouvrante + "".join(enfants) + f"</{self.balise}>"

    def montre(self, prefixe: str) -> str:
        """Sa copie, dans sa liste ou son tableau : posée sans eux, un navigateur la sortirait de son cadre."""
        cadre = next((p for p in remonter(self) if p.balise in CADRES.get(self.balise, ())), None)
        return (Noeud(cadre.balise, {n: v for n, v in cadre.attributs.items() if n == "class"}, 0, enfants=[self]) if cadre else self).copie(prefixe)

    def dans(self, *classes: str) -> "Noeud | None":
        """Le plus proche parent qui porte une de ces classes."""
        noeud = self.parent
        while noeud and not set(classes) & set(noeud.classes):
            noeud = noeud.parent
        return noeud


class Arbre(HTMLParser):
    VIDES = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
    FERMEES_PAR = {"li": ("li",), "option": ("option",), "p": ("p",), "dt": ("dt", "dd"), "dd": ("dt", "dd"), "tr": ("td", "th", "tr"),
                   "td": ("td", "th"), "th": ("td", "th")}  # HTML permet de ne pas les fermer : la suivante s'en charge

    def __init__(self, page: str) -> None:
        super().__init__(convert_charrefs=True)
        self.racine = Noeud("", {}, 0)
        self.courant = self.racine
        self.feed(page)
        self.close()

    def handle_starttag(self, balise: str, liste) -> None:
        while self.courant.parent and self.courant.balise in self.FERMEES_PAR.get(balise, ()):
            self.courant = self.courant.parent
        self.courant.enfants.append(noeud := Noeud(balise, {n: v or "" for n, v in liste}, self.getpos()[0], self.courant))
        if balise not in self.VIDES:
            self.courant = noeud

    def handle_startendtag(self, balise: str, liste) -> None:
        self.courant.enfants.append(Noeud(balise, {n: v or "" for n, v in liste}, self.getpos()[0], self.courant))

    def handle_endtag(self, balise: str) -> None:
        noeud = self.courant
        while noeud.parent and noeud.balise != balise:
            noeud = noeud.parent
        if noeud.parent:  # sinon, une balise fermante sans ouvrante : on l'ignore
            self.courant = noeud.parent

    def handle_data(self, texte: str) -> None:
        self.courant.enfants.append(texte)


@dataclass(frozen=True)
class Action:
    """Ce qu'on peut toucher : un lien de la maquette."""
    libelle: str
    cible: str
    genre: str     # plein, secondaire, discret, danger, message ou lien
    petit: bool
    place: str     # ligne, message, vide, action-bas ou page
    icone: str

    @property
    def est_un_bouton(self) -> bool:
        return self.genre != "lien"


@dataclass(frozen=True)
class Champ:
    ident: str
    libelle: str
    clavier: str
    a_choisir: bool
    a_remplir: bool


class Ecran:
    def __init__(self, noeud: Noeud) -> None:
        a = noeud.attributs
        self.noeud, self.ident, self.titre = noeud, a["id"], a.get("data-titre", "").strip()
        self.fonctions, self.qui = a.get("data-fonctions", "").split(), a.get("data-qui", "").strip()
        self.porte = "data-depart" in a or "data-tache" in a
        self.depart = "data-depart" in a

    @cached_property
    def actions(self) -> list[Action]:
        trouvees = []
        for n in self.noeud.tous():
            cible = n.attributs.get("href", "")
            if n.balise != "a" or not cible.startswith("#") or len(cible) < 2:
                continue
            if "bouton" in n.classes:
                genre = next((v for v in VARIANTES if v in n.classes), "plein")
            else:
                genre = "message" if n.parent and "message" in n.parent.classes else "lien"
            place = next((classe for classe in ("ligne", "message", "vide", "action-bas") if n.dans(classe)), "page")
            trouvees.append(Action(n.texte or n.attributs.get("aria-label", ""), cible[1:], genre, "petit" in n.classes, place, dessin(n)))
        return trouvees

    @cached_property
    def champs(self) -> list[Champ]:
        """Un champ par information : les réponses d'un même choix n'en font qu'une."""
        libelles = {n.attributs["for"]: n.texte for n in self.noeud.tous() if n.balise == "label" and n.attributs.get("for")}
        trouves, groupes = [], {}
        for n in self.noeud.tous():
            genre = n.attributs.get("type", "text" if n.balise == "input" else n.balise)
            if n.balise not in ("input", "select", "textarea") or genre in ("hidden", "checkbox", "submit", "button"):
                continue
            if genre == "radio":
                groupes.setdefault(n.attributs.get("name", ""), []).append(n)
                continue
            enveloppe = next((p for p in remonter(n) if p.balise == "label"), None)
            ident = n.attributs.get("id") or n.attributs.get("name") or f"ligne {n.ligne}"
            libelle = libelles.get(ident) or (enveloppe.texte if enveloppe else "") or n.attributs.get("aria-label", "")
            if n.balise == "select":
                options = [o for o in n.tous() if o.balise == "option"]
                choisie = next((o for o in options if "selected" in o.attributs), options[0] if options else None)
                rempli = bool(choisie and choisie.attributs.get("value", choisie.texte)
                              and not re.match(r"choisi|s[ée]lection", choisie.texte, re.IGNORECASE))
            else:  # en lecture seule, il n'est rempli que pour l'essai : dans le vrai produit, quelqu'un le tapera
                rempli = bool((n.attributs.get("value") if n.balise == "input" else n.texte) and "readonly" not in n.attributs)
            facultatif = genre == "search" or "data-facultatif" in n.attributs or FACULTATIF.search(libelle)
            trouves.append(Champ(ident, libelle, n.attributs.get("inputmode") or genre, False, not rempli and not facultatif))
        for nom, reponses in groupes.items():
            cadre = next((p for p in remonter(reponses[0]) if p.balise == "fieldset"), None)
            legende = next((x.texte for x in cadre.tous() if x.balise == "legend"), nom) if cadre else nom
            choisi = any("checked" in r.attributs for r in reponses)
            trouves.append(Champ(nom, legende, "choix", True, not choisi and not FACULTATIF.search(legende)))
        return trouves

    @cached_property
    def onglets(self) -> tuple[tuple[str, str], ...]:
        """La barre du bas, avec ses icônes."""
        barre = next((n for n in self.noeud.tous() if "onglets" in n.classes), None)
        return tuple((n.texte, dessin(n)) for n in barre.tous() if n.balise == "a") if barre else ()

    @cached_property
    def classes(self) -> Counter:
        return Counter(c for n in self.noeud.tous() for c in n.classes)

    @cached_property
    def paroles(self) -> str:
        """Le texte de l'interface, sans les messages échangés avec quelqu'un d'autre."""
        def dire(noeud: Noeud) -> str:
            return " ".join(e if isinstance(e, str) else "" if {"fil", "bulle", "courriel"} & set(e.classes) or e.balise == "textarea" else dire(e)
                            for e in noeud.enfants)
        return " ".join(dire(self.noeud).split())


def dessin(noeud: Noeud) -> str:
    """L'icône que porte un lien."""
    return next((n.attributs.get("href", "") for n in noeud.tous() if n.balise == "use"), "")


def remonter(noeud: Noeud) -> Iterator[Noeud]:
    while noeud.parent:
        noeud = noeud.parent
        yield noeud


class Maquette:
    def __init__(self, page: str) -> None:
        racine = Arbre(page).racine
        self.page = page
        self.styles = [n for n in racine.tous() if n.balise == "style"]
        self.ecrans = {n.attributs["id"]: Ecran(n) for n in racine.tous() if "ecran" in n.classes and n.attributs.get("id")}
        self.en_ligne = [(e.ident, n) for e in self.ecrans.values() for n in (e.noeud, *e.noeud.tous()) if n.attributs.get("style")]

    @cached_property
    def verbes(self) -> set[str]:
        """Le premier mot de chacun de ses boutons."""
        return {premier_mot(a.libelle) for e in self.ecrans.values() for a in e.actions if a.est_un_bouton}

    def mesurer(self, chemin: tuple[str, ...], laisses: Collection[str] = ()) -> "Cout":
        """Un clic par écran quitté et par choix sans réponse d'avance ; un champ par information à remplir."""
        clics, champs, trous = 0, [], []
        for rang, (ici, suite) in enumerate(pairwise(chemin)):
            if not any(a.cible == suite for a in self.ecrans[ici].actions):
                trous.append(f"#{ici} ne mène pas à #{suite}")
            a_remplir = [c for c in self.ecrans[ici].champs if c.a_remplir and c.ident not in laisses]
            clics += 1 + sum(c.a_choisir for c in a_remplir)
            champs += [(ici, c) for c in a_remplir if not c.a_choisir]
        return Cout(clics, tuple(champs), tuple(trous))

    def plus_courts(self, depart: str) -> dict[str, tuple[str, ...]]:
        """Le chemin le plus court vers chaque écran."""
        chemins, file = {depart: (depart,)}, [depart]
        for ici in file:
            if ici != depart and self.ecrans[ici].porte:
                continue  # on repart de cette autre porte, comptée à part
            for cible in dict.fromkeys(a.cible for a in self.ecrans[ici].actions if a.genre != "message"):
                if cible in self.ecrans and cible not in chemins:
                    chemins[cible] = (*chemins[ici], cible)
                    file.append(cible)
        return chemins


@dataclass(frozen=True)
class Cout:
    clics: int
    champs: tuple[tuple[str, Champ], ...]  # l'écran, et le champ à y remplir
    trous: tuple[str, ...]

    @property
    def total(self) -> tuple[int, int]:
        return self.clics, len(self.champs)


# ---------------------------------------------------------------------------
# Ce qui n'est pas d'accord
# ---------------------------------------------------------------------------

@dataclass
class Ecarts:
    corriger: list[str] = field(default_factory=list)
    regarder: list[str] = field(default_factory=list)
    boutons_signales: set[str] = field(default_factory=set)  # avec leur geste : inutile d'y revenir


@dataclass(frozen=True)
class Brique:
    """Une commande ou une vue de produit/domaine.yaml."""
    fonctions: tuple[str, ...]
    ecrans: tuple[str, ...]


def lire_les_briques(chemin: Path) -> dict[str, Brique]:
    """Rien si le modèle n'existe pas encore, ou s'il est à corriger : specifications.py s'en charge."""
    def table(brut: object) -> dict:
        return brut if isinstance(brut, dict) else {}

    domaine = pv.lire_yaml(chemin, []) if chemin.is_file() else {}
    briques = table(domaine.get("vues")).copy()
    for agregat in table(domaine.get("agregats")).values():
        briques |= table(table(agregat).get("commandes"))
    return {str(nom): Brique(tuple(pv.liste(table(brut).get("fonction"))), tuple(pv.liste(table(brut).get("ecrans"))))
            for nom, brut in briques.items()}


def comparer(systeme: Systeme, maquette: Maquette, briques: dict[str, Brique], plan: str, specs: dict[str, str]) -> Ecarts:
    e = Ecarts()
    comparer_les_gestes(systeme, maquette, briques, e)
    comparer_les_mots(systeme, maquette, e)
    comparer_l_allure(systeme, maquette, e)
    comparer_les_styles(systeme, maquette, e)
    if perdus := [i for i in dict.fromkeys(re.findall(r"#([a-z][a-z0-9-]*)", plan)) if i not in maquette.ecrans]:
        e.corriger.append(f"{Path(PLAN).name} cite {dire_ecrans(perdus)}, qui n'est plus dans la maquette : reprends ses tâches")
    for fichier, texte in specs.items():
        if inconnus := sorted(set(ID_MOTIF.findall(LIGNE_INTERFACE.sub("", texte))) - set(systeme.motifs)):
            e.corriger.append(f"{fichier} cite {pv.enumerer(inconnus)}, qui n'est pas dans les motifs de {Path(SYSTEME).name}")
    return e


def comparer_les_gestes(systeme: Systeme, maquette: Maquette, briques: dict[str, Brique], e: Ecarts) -> None:
    for g in systeme.gestes.values():
        cout = maquette.mesurer(g.chemin, g.laisses)
        e.corriger += [f"{g.nom} : {trou}. Corrige le chemin, ou la maquette" for trou in (*cout.trous, *maquette.mesurer(g.exception).trous)]
        if cout.clics > g.clics:
            e.corriger.append(f"{g.nom} demande {pv.pluriel(cout.clics, 'clic')}, {g.clics} au plus. Raccourcis-le ; relever la limite est un choix "
                              "à expliquer")
        for ecran, champ in cout.champs:
            if champ.ident not in g.champs:
                e.corriger.append(f"{g.nom} : #{ecran} fait taper « {champ.libelle or champ.ident} » (id « {champ.ident} »). Retire-le, "
                                  "remplis-le d'avance, ou justifie-le dans ses `champs`, avec « laissé vide » si ce geste n'y touche pas")
        demandes = {champ.ident for ecran in g.chemin[:-1] for champ in maquette.ecrans[ecran].champs if champ.a_remplir}
        if inutiles := [c for c in g.champs if c not in demandes]:
            e.regarder.append(f"{g.nom} justifie {pv.enumerer(inutiles)}, que la maquette ne demande pas. Un autre id, ou un champ déjà parti ?")
        depart = maquette.ecrans[g.chemin[0]]
        if not (depart.porte or depart.qui or depart.ident in {autre.chemin[-1] for autre in systeme.gestes.values()}):  # « Annuler » part d'un résultat
            e.regarder.append(f"{g.nom} part de #{g.chemin[0]}, où l'on n'arrive pas tout seul : compte depuis l'écran d'ouverture")
        actions = [a for ici, suite in pairwise(g.chemin) for a in maquette.ecrans[ici].actions if a.cible == suite]
        boutons = [a.libelle for a in actions if a.est_un_bouton]
        nomme = g.verbe in {premier_mot(a.libelle) for a in actions}
        if autres := [b for b in boutons if premier_mot(b) != g.verbe and (not nomme or premier_mot(b) in FINISSEURS)]:
            e.boutons_signales.update(autres)
            e.corriger.append(f"{g.nom} s'appelle « {g.mot} », et ses boutons disent {pv.enumerer([f'« {b} »' for b in dict.fromkeys(autres)])}. "
                              "Garde le même verbe du début à la fin")
        elif not actions and en_mots(g.mot) not in en_mots(maquette.ecrans[g.chemin[-1]].noeud.brut()):
            e.regarder.append(f"{g.nom} : #{g.chemin[-1]} ne montre pas « {g.mot} »")
    if briques:
        for g in systeme.gestes.values():
            if g.nom not in briques:
                proches = difflib.get_close_matches(g.nom, briques, 1)
                e.corriger.append(f"{g.nom} n'est ni une commande ni une vue de {Path(DOMAINE).name}"
                                  + (f" : {proches[0]} ?" if proches else ""))
            elif set(g.fonctions) != set(briques[g.nom].fonctions):
                e.corriger.append(f"{g.nom} réalise {pv.enumerer(list(g.fonctions))} ici, et {', '.join(briques[g.nom].fonctions) or 'rien'} dans "
                                  f"{Path(DOMAINE).name}")
        if oublies := [nom for nom, brique in briques.items() if brique.ecrans and nom not in systeme.gestes]:
            e.regarder.append(f"{pv.enumerer(oublies)} : dans le modèle et la maquette, mais sans geste ici")
    if muets := [g.nom for g in systeme.gestes.values() if not g.souvent]:
        e.regarder.append(f"{pv.enumerer(muets)} : combien de fois ? Sans `souvent`, on ne sait pas si le raccourcir vaut la peine")
    if gratuits := [g.nom for g in systeme.gestes.values() if g.souvent and not SOUVENT.match(g.souvent)[3]]:
        e.regarder.append(f"{pv.enumerer(gratuits)} : d'où vient ce nombre de fois ? Cite un entretien, ou écris « supposé »")
    if libres := [m for m in systeme.motifs if not any(m in g.motifs for g in systeme.gestes.values())]:
        e.regarder.append(f"{pv.enumerer(libres)} : aucun geste ne suit ce motif. Rattache-le, ou retire-le")
    if len(systeme.motifs) > MOTIFS_MAXIMUM:
        e.regarder.append(f"{len(systeme.motifs)} motifs, {MOTIFS_MAXIMUM} au plus : au-delà, personne ne s'en souvient")


def comparer_les_mots(systeme: Systeme, maquette: Maquette, e: Ecarts) -> None:
    """Un bouton commence par un mot connu, et le même bouton se présente partout pareil."""
    ou: dict[str, list[str]] = {}
    allures: dict[str, dict[tuple[str, str], list[str]]] = {}
    for ecran in maquette.ecrans.values():
        for a in ecran.actions:
            if a.est_un_bouton:
                ou.setdefault(a.libelle, []).append(ecran.ident)
                if a.place not in ("vide", "message") and not a.petit:  # sur une ligne ou dans un texte, il a le droit d'être discret
                    allures.setdefault(a.libelle, {}).setdefault((a.genre, a.icone), []).append(ecran.ident)
    creux = {libelle: ecrans for libelle, ecrans in ou.items() if premier_mot(libelle) in CREUX}
    inconnus = {libelle: ecrans for libelle, ecrans in ou.items()
                if libelle not in creux and libelle not in e.boutons_signales and premier_mot(libelle) not in systeme.verbes}
    for lot, probleme in ((creux, "ne dit pas ce qui va se passer. Nomme l'action"),
                          (inconnus, "commence par un mot que le système ne connaît pas. Reprends celui d'un geste, ou ajoute-le à `mots`")):
        if lot:
            e.corriger.append(" ; ".join(f"« {libelle} » ({dire_ecrans(ecrans, 3)})" for libelle, ecrans in lot.items()) + f" : {probleme}")
    if muets := [f"« {m} »" for m in systeme.mots if premier_mot(m) not in maquette.verbes]:
        e.regarder.append(f"{pv.enumerer(muets)} : aucun bouton de la maquette ne le dit")
    for libelle, vues in allures.items():
        if len(vues) > 1:
            cas = " ; ".join(f"{genre}{' avec icône' if icone else ''} sur {dire_ecrans(ecrans, 3)}" for (genre, icone), ecrans in vues.items())
            e.regarder.append(f"« {libelle} » change d'allure : {cas}")
    autre = TU if systeme.identite.adresse == "vous" else VOUS
    if melanges := [f"#{x.ident} (« {m[0]} »)" for x in maquette.ecrans.values() if not x.qui and (m := autre.search(x.paroles))]:
        e.regarder.append(f"le produit dit « {systeme.identite.adresse} », sauf ici : {', '.join(melanges[:5])}")
    if decores := [x.ident for x in maquette.ecrans.values() if EMOJI.search(x.paroles)]:
        e.regarder.append(f"{dire_ecrans(decores)} : des émojis en guise d'icônes, chaque téléphone les dessine autrement. Prends celles de la "
                          "maquette")


def comparer_l_allure(systeme: Systeme, maquette: Maquette, e: Ecarts) -> None:
    """Le même squelette d'un écran à l'autre."""
    places: dict[str, list[str]] = {"action-bas": [], "page": []}
    for ecran in maquette.ecrans.values():
        pleins = [a for a in ecran.actions if a.genre == "plein" and not a.petit]
        if len(pleins) > 1:
            e.corriger.append(f"#{ecran.ident} a {len(pleins)} boutons pleins ({', '.join(f'« {a.libelle} »' for a in pleins[:3])}) : garde "
                              "le plus utile, passe les autres en secondaire")
        for a in pleins:
            places.setdefault(a.place, []).append(ecran.ident)
        for champ in ecran.champs:
            if champ.a_choisir:
                continue
            for motif, il_faut, claviers in CLAVIERS:
                if motif.search(champ.libelle) and champ.clavier not in (*claviers, "textarea", "select"):
                    e.regarder.append(f"#{ecran.ident} : « {champ.libelle} » ouvre le mauvais clavier, ajoute {il_faut}")
                    break
            else:
                if champ.a_remplir and champ.clavier == "text" and DATE.search(champ.libelle):
                    e.regarder.append(f"#{ecran.ident} : « {champ.libelle} » se tape. Propose plutôt les jours les plus courants, avec un "
                                      "« Autre jour »")
    if places["page"] and len(places["action-bas"]) > len(places["page"]):
        e.regarder.append(f"{dire_ecrans(places['page'])} : le bouton principal est au milieu de la page, ailleurs il est en bas, sous le pouce")
    for qui in dict.fromkeys(x.qui for x in maquette.ecrans.values()):
        barres: dict[tuple, list[str]] = {}
        for ecran in maquette.ecrans.values():
            if ecran.qui == qui and ecran.onglets:
                barres.setdefault(ecran.onglets, []).append(ecran.ident)
        if len(barres) > 1:
            cas = " ; ".join(f"[{', '.join(nom for nom, _ in barre)}] sur {dire_ecrans(ecrans, 3)}" for barre, ecrans in barres.items())
            e.corriger.append(f"la barre du bas change d'un écran à l'autre : {cas}")
    if perdus := [nom for nom, _, combien in composants_vus(systeme, maquette) if nom in systeme.composants and not combien]:
        e.regarder.append(f"{pv.enumerer(perdus)} : dans `composants`, mais sur aucun écran")
    inconnues: dict[str, list[str]] = {}
    for ecran in maquette.ecrans.values():
        for classe in ecran.classes:
            ajoutee = any(classe == c or classe.startswith(f"{c}-") for c in systeme.composants)
            if classe not in COMPOSANTS and classe not in PARTIES and not ajoutee:
                inconnues.setdefault(classe, []).append(ecran.ident)
    for classe, ecrans in inconnues.items():
        e.corriger.append(f"« .{classe} » ({dire_ecrans(ecrans, 3)}) n'est ni un composant de la base, ni un des tiens : prends un composant "
                          "existant, ou ajoute-le à `composants` avec son rôle")


def comparer_les_styles(systeme: Systeme, maquette: Maquette, e: Ecarts) -> None:
    """Le style du projet ne puise que dans les jetons."""
    trouves: dict[str, list[str]] = {}
    morceaux = [("", n.brut()) for n in maquette.styles[1:]] + [(f"#{ident}", f"x{{{n.attributs['style']}}}") for ident, n in maquette.en_ligne]
    definis = {*systeme.identite.jetons, "mention", *re.findall(r"--([\w-]+)\s*:", " ".join(css for _, css in morceaux))}
    for lieu, css in morceaux:
        for regle in re.finditer(r"([^{}]*)\{([^{}]*)\}", re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)):
            selecteur = lieu or " ".join(regle[1].split())
            for propriete, valeur in DECLARATION.findall(regle[2]):
                absents = [f"--{nom}" for nom in re.findall(r"var\(\s*--([\w-]+)\s*\)", valeur) if nom not in definis]
                conseil = f"{pv.enumerer(absents)} n'existe pas" if absents else conseiller(propriete, valeur, systeme.identite)
                if conseil:
                    trouves.setdefault(f"« {propriete}: {valeur.strip()} » : {conseil}", []).append(selecteur)
    e.corriger += [f"style écrit à la main, {', '.join(dict.fromkeys(lieux))}, {quoi}" for quoi, lieux in trouves.items()]
    if min(distance(systeme.identite.accent, a) for a in ACCENTS_DE_LA_BASE) < .04:
        e.regarder.append(f"l'accent ({systeme.identite.accent}) se confond avec celui de la base, que tout projet a au départ : ce produit n'a pas "
                          "encore sa couleur")
    if systeme.identite.fait_peur:
        e.regarder.append("l'accent est du même rouge que les alertes : un bouton ordinaire aura l'air dangereux. Change de teinte, ou garde-la en "
                          "disant pourquoi dans design-system.md")


def conseiller(propriete: str, valeur: str, identite: Identite) -> str:
    """Le jeton à prendre à la place d'une valeur écrite à la main, ou rien si elle est permise."""
    if propriete.startswith("--") and propriete[2:] in identite.jetons:
        return f"une valeur du système se change dans {Path(SYSTEME).name}"
    if ecrite := COULEUR_ECRITE.search(valeur) or (COULEUR_NOMMEE.search(valeur) if PORTE_UNE_COULEUR.search(propriete) else None):
        possibles = next((noms for debut, noms in EMPLOIS.items() if propriete.startswith(debut)), ROLES)
        proche = min(possibles, key=lambda nom: distance(identite.palette[nom], ecrite[0])) if HEXA.fullmatch(ecrite[0]) else "accent"
        return f"prends var(--{proche}), ou la couleur dont c'est le rôle"
    pixels = [float(n) * {"px": 1, "%": identite.texte / 100}.get(unite, identite.texte)
              for n, unite in TAILLE_ECRITE.findall(re.sub(r"(?:var|calc)\([^)]*\)", "", valeur))]
    if propriete in ("font", "font-size") and pixels:
        return f"prends var(--{min(TAILLES, key=lambda nom: abs(identite.texte * TAILLES[nom] - pixels[0]))})"
    if propriete == "font-family" and not re.search(r"var\(|inherit", valeur):
        return "prends var(--police) ou var(--police-titre)"
    if re.match(r"border.*radius$", propriete) and not re.search(r"50%|999px", valeur) and any(pixels):
        return "prends var(--rayon), var(--rayon-petit) ou var(--rayon-grand)"
    if ESPACE.match(propriete) and "%" not in valeur and (hors := [n for n in pixels if n not in (0, 1, 2, *ESPACES)]):
        return f"prends var(--espace-{min(range(len(ESPACES)), key=lambda rang: abs(ESPACES[rang] - hors[0])) + 1})"
    if propriete == "box-shadow" and pixels and "inset" not in valeur:
        return "pas d'ombre, ce système sépare par des traits : border: 1px solid var(--trait)"
    return ""


# ---------------------------------------------------------------------------
# Les mesures, dans le temps
# ---------------------------------------------------------------------------

class Mesures:
    """produit/design/mesures.csv. La première ligne d'un geste est son point de départ ; ensuite, une par jour où il a changé."""
    ENTETE = ["date", "geste", "clics", "champs"]

    def __init__(self, texte: str) -> None:
        self.lignes = [ligne for ligne in csv.reader(io.StringIO(texte)) if ligne] or [self.ENTETE]

    def rangs(self, geste: str) -> list[int]:
        return [n for n, ligne in enumerate(self.lignes)
                if len(ligne) == 4 and ligne[1] == geste and ligne[2].isdecimal() and ligne[3].isdecimal()]

    def cout(self, rang: int) -> tuple[int, int]:
        return int(self.lignes[rang][2]), int(self.lignes[rang][3])

    def depart(self, geste: str) -> tuple[int, int] | None:
        rangs = self.rangs(geste)
        return self.cout(rangs[0]) if rangs else None

    def noter(self, geste: str, cout: Cout, jour: str) -> None:
        rangs, ligne = self.rangs(geste), [jour, geste, *map(str, cout.total)]
        if cout.trous or (rangs and self.cout(rangs[-1]) == cout.total):
            return
        if len(rangs) > 1 and self.lignes[rangs[-1]][0] == jour:
            self.lignes[rangs[-1]] = ligne
        else:
            self.lignes.append(ligne)

    def sans_suite(self, gestes: dict[str, Geste]) -> list[str]:
        """Ceux qu'on a mesurés, et que le système ne connaît plus sous ce nom."""
        return [nom for nom in dict.fromkeys(ligne[1] for ligne in self.lignes if len(ligne) == 4) if self.rangs(nom) and nom not in gestes]

    @property
    def jour(self) -> str:
        """Celui de la dernière mesure : la page ne change que si quelque chose a changé."""
        jours = [ligne[0] for ligne in self.lignes if re.fullmatch(r"\d{4}-\d{2}-\d{2}", ligne[0])]
        return f"mesuré le {max(jours)}" if jours else "pas encore mesuré"

    def ecrire(self) -> str:
        sortie = io.StringIO()
        csv.writer(sortie, lineterminator="\n").writerows(self.lignes)
        return sortie.getvalue()


@dataclass(frozen=True)
class Bilan:
    nom: str
    version: pv.Version
    systeme: Systeme
    maquette: Maquette
    mesures: Mesures
    specs: dict[str, str]      # le texte de chaque fichier de spécification
    document: str
    ecarts: Ecarts

    def cout(self, geste: Geste) -> Cout:
        return self.maquette.mesurer(geste.chemin, geste.laisses)

    @cached_property
    def tries(self) -> list[Geste]:
        """Ce qui pèse le plus sur un mois d'abord."""
        return sorted(self.systeme.gestes.values(), key=lambda g: sum(self.cout(g).total) * (g.par_mois or 0), reverse=True)

    def dire_le_mois(self) -> str:
        """Ce que demande un mois de travail, et ce qu'il demandait au départ."""
        suivis = [(g.par_mois, self.cout(g).total, self.mesures.depart(g.nom)) for g in self.tries if g.par_mois]
        clics, champs = (sum(fois * total[rang] for fois, total, _ in suivis) for rang in (0, 1))
        avant = tuple(sum(fois * (depart or total)[rang] for fois, total, depart in suivis) for rang in (0, 1))
        if not suivis:
            return ""
        return (f"Sur un mois de {PERIODES['par jour']} jours : {pv.pluriel(clics, 'clic')} et {pv.pluriel(champs, 'champ')} à remplir"
                + (f", au lieu de {avant[0]} et {avant[1]} au départ" if avant != (clics, champs) else "") + ".")

    def dire_depart(self, geste: Geste) -> str:
        depart = self.mesures.depart(geste.nom)
        return dire_cout(*depart) if depart and depart != self.cout(geste).total else ""

    def a_son_bouton(self, geste: Geste) -> bool:
        """Faux pour un onglet, ou pour ce qu'on vient lire sur une fiche."""
        return geste.clics > 0 and geste.verbe in self.maquette.verbes

    def interface(self, fonction: str) -> list[str]:
        """Ce que la spécification d'une fonction doit savoir de son interface."""
        return [f"  Interface : « {g.mot} », {dire_cout(g.clics, len(self.cout(g).champs))}" + (" au plus" if g.clics else "")
                + (f" ({', '.join(g.motifs)})" if g.motifs else "") for g in self.systeme.gestes_de(fonction)]


# ---------------------------------------------------------------------------
# Écriture
# ---------------------------------------------------------------------------

def ecrire_zone(bilan: Bilan) -> str:
    s, m = bilan.systeme, bilan.maquette
    parties = [bloc("Les gestes", pv.tableau(
        ["Geste", "Fonction", "Chemin", "Clics", "Champs à remplir", "Au départ", "Souvent", "Motifs"],
        [[f"« {g.mot} » (`{g.nom}`)", ", ".join(g.fonctions), " → ".join(f"#{e}" for e in g.chemin), dire_limite(bilan.cout(g).clics, g.clics),
          " ; ".join(f"{c} : {g.champs.get(c, 'à justifier')}" for c in dict.fromkeys(x.ident for _, x in bilan.cout(g).champs)) or "aucun",
          bilan.dire_depart(g), g.souvent, ", ".join(g.motifs)] for g in bilan.tries]), bilan.dire_le_mois() + "\n" if bilan.dire_le_mois() else "")]
    if exceptions := [g for g in bilan.tries if g.exception]:
        parties.append(bloc("Les cas plus rares", pv.tableau(["Geste", "Chemin", "Ce qu'il demande"], [
            [f"« {g.mot} »", " → ".join(f"#{e}" for e in g.exception), dire_cout(*m.mesurer(g.exception, g.laisses).total)] for g in exceptions])))
    if s.motifs:
        parties.append(bloc("Les motifs", pv.tableau(
            ["Motif", "Quand", "Ce qui se passe, partout pareil", "Où le voir", "Règles qui le citent"],
            [[f"{x.ident} · {x.nom}", x.quand, x.fait, dire_ecrans(x.ecrans), ", ".join(regles_qui_citent(x.ident, bilan.specs))]
             for x in s.motifs.values()])))
    parties.append(bloc("Par fonction", "Ce que le code de chaque fonction reprend d'ici.\n", pv.tableau(
        ["Fonction", "Gestes", "Écrans", "Composants", "Motifs"], [ligne for f in bilan.version.fonctions if (ligne := resumer(bilan, f))])))
    mots: dict[str, list[str]] = {}
    for mot, role in (*((g.mot, f"`{g.nom}`") for g in s.gestes.values() if bilan.a_son_bouton(g)), *s.mots.items()):
        mots.setdefault(mot, []).append(role)
    parties.append(bloc("Les mots", "Un bouton commence toujours par l'un d'eux.\n", pv.tableau(
        ["Sur un bouton", "Ce qu'il fait"], [[f"« {mot} »", " ; ".join(roles)] for mot, roles in mots.items()])))
    parties.append(bloc("Les composants", pv.tableau(["Composant", "À quoi il sert", "Écrans"], [
        [f"`{nom}`" + (" (ajouté)" if nom in s.composants else ""), role, str(combien)] for nom, role, combien in composants_vus(s, m)])))
    p = s.identite.palette
    parties.append(bloc("Les jetons", f"Dans [tokens.css]({Path(TOKENS).name}), que le code importera.\n", pv.tableau(
        ["Couleur", "Valeur", "Pour", "Contraste"], [[f"`--{nom}`", f"`{p[nom]}`", role, dire_contraste(nom, p)] for nom, role in ROLES.items()]),
        f"Textes : {', '.join(s.identite.jetons[t] for t in TAILLES)}. Espaces : {', '.join(f'{e}px' for e in ESPACES)}. "
        f"Arrondi : {s.identite.rayon}px. Un bouton fait {s.identite.jetons['touche']} de haut, une ligne {s.identite.jetons['ligne']}.\n"))
    return "\n".join(parties)


def bloc(titre: str, *corps: str) -> str:
    return f"### {titre}\n\n" + "\n".join(c for c in corps if c)


def dire_limite(clics: int, limite: int) -> str:
    return str(clics) if clics == limite else f"{clics} ({limite} au plus)"


def dire_contraste(nom: str, palette: dict[str, str]) -> str:
    sur = next((dessous for dessus, dessous, _ in PAIRES if dessus == nom), None)
    return f"{virgule(contraste(palette[nom], palette[sur]))} sur {sur}" if sur else ""


def composants_vus(systeme: Systeme, maquette: Maquette) -> list[tuple[str, str, int]]:
    """Ceux de la base que la maquette emploie, puis ceux du projet, avec leur nombre d'écrans."""
    def combien(nom: str) -> int:
        return sum(any(c == nom or (nom in systeme.composants and c.startswith(f"{nom}-")) for c in e.classes) for e in maquette.ecrans.values())
    base = [(nom, role, vus) for nom, role in COMPOSANTS.items() if (vus := combien(nom))]
    return base + [(nom, role, combien(nom)) for nom, role in systeme.composants.items()]


def regles_qui_citent(motif: str, specs: dict[str, str]) -> list[str]:
    trouvees = []
    for texte in specs.values():
        for morceau in re.split(r"(?m)^\s*(?=Règle\s*:)", texte)[1:]:
            d_apres = re.search(r"(?im)^\s*d['’]après\s*:(.*)$", morceau)
            ident = re.search(r"R-\d{2,}", morceau)
            if d_apres and ident and motif in d_apres[1]:
                trouvees.append(ident[0])
    return trouvees


def resumer(bilan: Bilan, fonction: pv.Fonction) -> list[str] | None:
    gestes = bilan.systeme.gestes_de(fonction.ident)
    traverses = {e for g in gestes for e in g.chemin[1:] or g.chemin}  # celui d'où l'on part appartient souvent à une autre
    ecrans = [e for e in bilan.maquette.ecrans.values() if fonction.ident in e.fonctions or e.ident in traverses]
    if fonction.quand not in ("v1", "a la main") or not (gestes or ecrans):
        return None
    vus = {c for e in ecrans for c in e.classes} - {"barre", "contenu", "action-bas"}  # ceux-là sont sur presque tous
    composants = [nom for nom in (*COMPOSANTS, *bilan.systeme.composants) if nom in vus]
    motifs = sorted({m for g in gestes for m in g.motifs})
    return [f"{fonction.ident} · {fonction.nom}", ", ".join(f"« {g.mot} »" for g in gestes), dire_ecrans([e.ident for e in ecrans], 8),
            ", ".join(composants), ", ".join(motifs)]


def ecrire_tokens(bilan: Bilan) -> str:
    return (f"/* {bilan.nom} · les jetons du design system, calculés par design.py d'après systeme.yaml.\n"
            "   Ne modifie pas ce fichier : change systeme.yaml, puis relance le script. */\n" + bilan.systeme.identite.ecrire() + "\n")


def habiller(page: str, identite: Identite) -> tuple[str, bool]:
    """La maquette avec l'identité du système et les composants de la base. Dit aussi si ces composants ont changé."""
    debut = re.search(r"<style>.*?</style>", page, re.DOTALL)
    neuf = re.search(r"<style>.*?</style>", BASE.read_text(encoding="utf-8"), re.DOTALL)[0]
    if not debut or "/* 1. Charte" not in debut[0] or not ROOT.search(debut[0]):  # un style qui n'est pas celui de la base ne se remplace pas
        return page, False
    mention = re.search(r"--mention:\s*([^;]+);", debut[0])
    habille = ROOT.sub(lambda _: identite.ecrire(mention[1] if mention else MENTION), neuf, count=1)
    return page[:debut.start()] + habille + page[debut.end():], ROOT.sub("", debut[0]) != ROOT.sub("", neuf)


def inscrire(texte: str, lignes: list[str]) -> str:
    """Les lignes « Interface : », à la fin de la présentation de la fonction."""
    sans = LIGNE_INTERFACE.sub("", texte).splitlines(keepends=True)
    titre = next((n for n, ligne in enumerate(sans) if ligne.lstrip().startswith("Fonctionnalité")), None)
    if titre is None or not lignes:
        return "".join(sans)
    fin = next((n for n in range(titre + 1, len(sans)) if MOT_CLE.match(sans[n])), len(sans))
    while fin > titre + 1 and not sans[fin - 1].strip():
        fin -= 1
    if not sans[fin - 1].endswith("\n"):
        sans[fin - 1] += "\n"
    return "".join(sans[:fin] + [f"{ligne}\n" for ligne in lignes] + sans[fin:])


def remplir(document: str, zone: str) -> str:
    """Le document avec ses tableaux à jour, ou un document neuf."""
    corps = f"{LIGNES_ZONE[0]}\n{zone}\n{LIGNES_ZONE[1]}"
    if ZONE.search(document):
        return ZONE.sub(lambda _: corps, document, count=1)
    document = REPERE.sub("", document)  # un repère resté seul ferait avaler, au passage suivant, le texte qui le suit
    return (document.rstrip("\n") or "# Design system") + f"\n\n## Le système\n{corps}\n"


def dessiner_la_page(bilan: Bilan) -> str:
    """Le système à regarder : ses gestes, et ses composants pris tels quels dans la maquette."""
    s, m, p, dit = bilan.systeme, bilan.maquette, bilan.systeme.identite.palette, html.escape
    base = BASE.read_text(encoding="utf-8")
    styles = re.search(r"<style>(.*?)</style>", habiller(base, s.identite)[0], re.DOTALL)[1]
    icones = re.compile(r'<svg width="0".*?</svg>', re.DOTALL)
    ouverture = next((e.ident for e in m.ecrans.values() if e.depart), next(iter(m.ecrans), ""))
    exemple = next((g.mot for g in bilan.tries if g.clics), bilan.nom)
    champs = {
        "titre": dit(bilan.nom), "jour": bilan.mesures.jour, "styles": styles[:styles.index("/* 5.")],
        "styles_du_projet": "\n".join(n.brut() for n in m.styles[1:]), "icones": (icones.search(m.page) or icones.search(base))[0],
        "caractere": dit(majuscule(s.identite.caractere)), "signe": dit(majuscule(s.identite.signe)), "raison": dit(majuscule(s.identite.raison)),
        "ouverture": dit(ouverture), "mois": dit(bilan.dire_le_mois()), "gestes": "".join(montrer_un_geste(bilan, g) for g in bilan.tries),
        "motifs": "".join(f"<li><h3>{dit(x.nom)} <code>{x.ident}</code></h3><p>{dit(majuscule(x.fait))}.</p>"
                          f"<small>{dit(majuscule(x.quand))}</small></li>" for x in s.motifs.values()) or "<li>Aucun pour l'instant.</li>",
        "composants": montrer_les_composants(s, m),
        "couleurs": "".join(f'<li><span style="background: {p[nom]}"></span><strong>{nom}</strong><code>{p[nom]}</code>'
                            f"<small>{dit(majuscule(role))}</small><small>{dire_contraste(nom, p)}</small></li>"
                            for nom, role in ROLES.items() if not nom.startswith("barre-")),
        "tailles": "".join(f'<li style="font-size: var(--{nom})"><span>{dit(exemple)}</span><small>{nom}, {s.identite.jetons[nom]}</small></li>'
                           for nom in reversed(TAILLES)),
        "espaces": "".join(f'<li><span style="width: {pas}px"></span><small>{pas}</small></li>' for pas in ESPACES),
        "mots": "".join(f"<li><strong>{dit(mot)}</strong><small>{dit(majuscule(role))}</small></li>" for mot, role in s.mots.items())
                or "<li>Aucun pour l'instant.</li>",
    }
    return re.sub(r"\{\{(\w+)\}\}", lambda trou: champs[trou[1]], MODELE_PAGE.read_text(encoding="utf-8"))


def montrer_un_geste(bilan: Bilan, g: Geste) -> str:
    """Un rond par clic, un cadre par champ : la différence avec le départ se voit avant de se lire."""
    def points(clics: int, champs: int, avant: str = "") -> str:
        dessin = "<i></i>" * clics + '<i class="ds-tape"></i>' * champs
        return (f'<div class="ds-points" aria-hidden="true">{dessin}</div>' if dessin else "") + f"<small>{avant}{dire_cout(clics, champs)}</small>"
    depart, maintenant = bilan.mesures.depart(g.nom), bilan.cout(g).total
    avant = f'<div class="ds-avant">{points(*depart, "au départ, ")}</div>' if depart and depart != maintenant else ""
    chemin = " → ".join(html.escape(bilan.maquette.ecrans[e].titre or e) for e in g.chemin)
    return (f'<li><p class="{"bouton" if bilan.a_son_bouton(g) else "ds-regarde"}">{html.escape(majuscule(g.mot))}</p><div>{points(*maintenant)}{avant}</div>'
            f"<div>{chemin}<small>{html.escape(g.souvent)}</small></div></li>")


def montrer_les_composants(systeme: Systeme, maquette: Maquette) -> str:
    """Un exemplaire de chaque variante, du premier écran où elle apparaît."""
    dessins = []
    for nom, role, _ in composants_vus(systeme, maquette):
        exemplaires = {}
        for ecran in maquette.ecrans.values() if nom not in CONTENANTS else ():
            for n in ecran.noeud.tous():
                if nom in n.classes and not n.dans(nom):
                    exemplaires.setdefault(tuple(sorted(n.classes)), n)
        if exemplaires:
            courts = " ds-courts" if nom in ("badge", "case") else ""
            dessins.append(f'<li><p><strong>{nom}</strong> {html.escape(role)}</p><div class="ds-montre{courts}">'
                           + "".join(n.montre(f"ds-{nom}-{rang}-") for rang, n in enumerate(list(exemplaires.values())[:6])) + "</div></li>")
    return "".join(dessins)


def majuscule(texte: str) -> str:
    texte = texte.rstrip(".")
    return texte[:1].upper() + texte[1:]


def ecrire(chemin: Path, contenu: str, racine: Path) -> str | None:
    """Écrit si quelque chose change, et rend le chemin écrit."""
    if chemin.is_file() and chemin.read_text(encoding="utf-8") == contenu:
        return None
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(contenu, encoding="utf-8")
    return str(chemin.relative_to(racine))


def tout_ecrire(bilan: Bilan, racine: Path) -> None:
    ecrits = [ecrire(racine / MESURES, bilan.mesures.ecrire(), racine), ecrire(racine / TOKENS, ecrire_tokens(bilan), racine),
              ecrire(racine / PAGE, dessiner_la_page(bilan), racine), ecrire(racine / DOCUMENT, remplir(bilan.document, ecrire_zone(bilan)), racine)]
    ecrits += [ecrire(racine / SPECIFICATIONS / nom, inscrire(texte, bilan.interface(pv.ID_FONCTION.match(nom)[0])), racine)
               for nom, texte in bilan.specs.items()]
    page, composants_changes = habiller(bilan.maquette.page, bilan.systeme.identite)
    maquette = ecrire(racine / MAQUETTE, page, racine)
    print("\nÉcrit : " + (", ".join(filter(None, ecrits)) or "rien, tout était à jour") + ".")
    if maquette:
        print(f"{MAQUETTE} a pris l'identité du système"
              + (", et les composants de la base dans leur version actuelle" if composants_changes else "") + ". Regarde-la avec maquette.py.")
    elif f"--accent: {bilan.systeme.identite.accent.lower()};" not in page:
        print(f"{MAQUETTE} ne vient pas de la page de base : l'identité n'a pas pu y être posée.")


# ---------------------------------------------------------------------------
# Restitution
# ---------------------------------------------------------------------------

def raconter(bilan: Bilan) -> None:
    s = bilan.systeme
    print(f"{bilan.nom} : {pv.pluriel(len(s.gestes), 'geste')}, {pv.pluriel(len(s.motifs), 'motif')}, "
          f"{pv.pluriel(len(composants_vus(s, bilan.maquette)), 'composant')}, accent {s.identite.accent}.")
    for g in bilan.tries:
        depart = bilan.dire_depart(g)
        print(f"- « {g.mot} » ({g.nom}) : {dire_cout(*bilan.cout(g).total)}" + (f" (au départ : {depart})" if depart else "")
              + (f" · {g.souvent}" if g.souvent else ""))
    if mois := bilan.dire_le_mois():
        print(mois)
    for titre, lignes in (("À corriger", bilan.ecarts.corriger), ("À regarder", bilan.ecarts.regarder)):
        if lignes:
            print(f"\n{titre} ({len(lignes)})\n" + "\n".join(f"- {ligne}" for ligne in lignes))
    if not bilan.ecarts.corriger:
        print("\nRien à corriger.")


def faire_l_inventaire(maquette: Maquette) -> None:
    """La maquette telle qu'elle est, pour partir de faits."""
    ecrans = list(maquette.ecrans.values())
    print(f"Inventaire : {pv.pluriel(len(ecrans), 'écran')}.")
    boutons: dict[str, dict[str, list[str]]] = {}
    for e in ecrans:
        for a in e.actions:
            if a.est_un_bouton:
                allure = a.genre + (" petit" if a.petit else "") + (", icône" if a.icone else "") + (", au milieu" if a.place == "page" else "")
                boutons.setdefault(a.libelle, {}).setdefault(allure, []).append(e.ident)
    print(f"\nBoutons ({len(boutons)} libellés)")
    for libelle, vues in sorted(boutons.items()):
        print(f"- « {libelle} » : " + " ; ".join(f"{allure} sur {dire_ecrans(ou)}" for allure, ou in vues.items()))
    print("\nCe qu'on remplit")
    for e in ecrans:
        if e.champs:
            dits = [f"{c.libelle or c.ident} (id « {c.ident} »" + ("" if c.a_remplir else ", déjà rempli ou facultatif") + ")" for c in e.champs]
            print(f"- #{e.ident} : " + " ; ".join(dits))
    if not any(e.champs for e in ecrans):
        print("- rien")
    compte = Counter(c for e in ecrans for c in e.classes if c in COMPOSANTS)
    ajoutees = sorted({c for e in ecrans for c in e.classes} - set(COMPOSANTS) - PARTIES)
    print("\nComposants : " + ", ".join(f"{nom} {compte[nom]}" for nom in COMPOSANTS if compte[nom])
          + (f". Ajoutés : {', '.join(ajoutees)}" if ajoutees else "") + ".")
    if barres := {e.onglets for e in ecrans if e.onglets}:
        print("Barres du bas : " + " ; ".join(f"[{', '.join(nom for nom, _ in b)}]" for b in barres) + ".")
    e = Ecarts()
    comparer_les_styles(Systeme(Identite(**IDENTITE_PAR_DEFAUT), {}, {}, {}, {}), Maquette(maquette.page), e)
    if e.corriger:
        print("Styles écrits à la main :\n" + "\n".join(f"- {ligne.removeprefix('style écrit à la main, ')}" for ligne in e.corriger))
    print("\nChemins les plus courts, et ce qu'ils coûtent")
    for porte in (x for x in ecrans if x.porte or (x.qui and not any(a.cible == x.ident for y in ecrans if y is not x for a in y.actions))):
        for arrivee, chemin in maquette.plus_courts(porte.ident).items():
            if arrivee != porte.ident:
                print(f"- {' → '.join('#' + c for c in chemin)} : {dire_cout(*maquette.mesurer(chemin).total)}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compte les clics, tient l'identité du produit, et accorde la maquette et les spécifications.")
    parser.add_argument("--dossier", default=".", help="dossier du projet (par défaut : le dossier courant)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--inventaire", action="store_true", help="décrit la maquette telle qu'elle est, sans rien écrire")
    mode.add_argument("--simulation", action="store_true", help="contrôle tout, sans rien écrire")
    args = parser.parse_args(argv)

    depart = Path(args.dossier).expanduser().resolve()
    racine = pv.trouver_projet(depart)
    if racine is None:
        print(f"Erreur : pas de projet.yaml dans {depart} ni au-dessus. Crée le projet avec /socle:nouveau-projet.")
        return 2
    for chemin, suite in ((pv.FONCTIONS, "Ce qu'on construit se décide d'abord, avec /produit:premiere-version."),
                          (MAQUETTE, "Un clic se compte sur un écran : dessine-les d'abord, avec /produit:prototype."),
                          (SYSTEME, "Regarde la maquette avec --inventaire, puis écris ce fichier.")):
        if not (racine / chemin).is_file() and not (args.inventaire and chemin == SYSTEME):
            print(f"Erreur : {chemin} n'existe pas encore. {suite}")
            return 2
    problemes: list[str] = []
    maquette = Maquette(lire_texte(racine / MAQUETTE, problemes))
    if args.inventaire and not problemes:
        faire_l_inventaire(maquette)
        return 0

    version = pv.lire_version(racine, problemes)
    donnees = pv.lire_yaml(racine / SYSTEME, problemes)
    specs = {c.name: lire_texte(c, problemes) for c in sorted((racine / SPECIFICATIONS).glob("F-*.feature")) if pv.ID_FONCTION.match(c.name)}
    plan, document, mesures = (lire_texte(racine / chemin, problemes) for chemin in (PLAN, DOCUMENT, MESURES))
    systeme = None if problemes else Lecteur(donnees, version, maquette, lire_les_preuves(racine), problemes).lire()
    if problemes:
        print(f"À corriger ({len(problemes)}), rien n'a été écrit :\n" + "\n".join(f"- {p}" for p in problemes))
        return 1

    mesures, briques = Mesures(mesures), lire_les_briques(racine / DOMAINE)
    for g in systeme.gestes.values():
        if not briques or g.nom in briques:  # sous un nom à corriger, le point de départ se perdrait
            mesures.noter(g.nom, maquette.mesurer(g.chemin, g.laisses), dt.date.today().isoformat())
    nom = str(pv.lire_yaml(racine / "projet.yaml", []).get("nom") or "Produit")
    ecarts = comparer(systeme, maquette, briques, plan, specs)
    ecarts.regarder += [f"{nom} : mesuré dans {Path(MESURES).name}, absent de {Path(SYSTEME).name}. S'il a changé de nom, change-le aussi là, et "
                        "son point de départ suivra. Sinon, retire ses lignes" for nom in mesures.sans_suite(systeme.gestes)]
    bilan = Bilan(nom, version, systeme, maquette, mesures, specs, document, ecarts)
    ecarts.regarder += relire_document(bilan)
    raconter(bilan)
    if args.simulation:
        print("Simulation : rien n'a été écrit.")
    else:
        tout_ecrire(bilan, racine)
    return 1 if ecarts.corriger else 0


def relire_document(bilan: Bilan) -> list[str]:
    """Ce qui cloche dans le texte écrit autour des tableaux."""
    autour = ZONE.sub("", bilan.document)
    connus = {*bilan.version.parcours, *(f.ident for f in bilan.version.fonctions), *bilan.systeme.motifs}
    remarques = []
    if inconnus := sorted(set(CITE.findall(autour)) - connus):
        remarques.append(f"{DOCUMENT} cite {pv.enumerer(inconnus)}, qui n'existe pas")
    if (mots := len(pv.MOT.findall(autour))) > MOTS_MAXIMUM:
        remarques.append(f"{DOCUMENT} compte {mots} mots hors tableaux, {MOTS_MAXIMUM} au plus : raccourcis-le")
    return remarques


if __name__ == "__main__":
    sys.exit(main())
