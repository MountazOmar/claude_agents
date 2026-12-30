#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6"]
# ///
"""Dit si la première version d'un produit tient dans le temps du fondateur, et sur quelles preuves elle repose.

Lit dans le projet :
- produit/fonctions.yaml : le parcours du client, les fonctions avec leur preuve et leur estimation, et le test ;
- business/hypotheses.yaml : heures_par_semaine, part_temps_vente, semaines_premiere_version et, s'il existe,
  delai_produit_mois, le délai que suppose le modèle financier.

Donne un verdict et ses raisons, puis écrit les tableaux dans produit/premiere-version.md, entre les lignes
« <!-- version … --> » et « <!-- fin de la version --> », sans toucher au reste.

Une fonction livrée porte ses heures réelles. Si les livrées ont dépassé le haut de leur estimation, le reste est
compté avec le même dépassement.

Avec --essai "F-07=v1; F-03=plus-tard", montre ce que changeraient ces déplacements, sans rien écrire.

Codes de sortie : 0 si les fichiers sont bien formés, quel que soit le verdict ; 1 s'il y a quelque chose à corriger
(rien n'est écrit) ; 2 si le dossier n'est pas un projet, ou n'a pas encore de produit/fonctions.yaml.

Usage : uv run premiere_version.py [--dossier <projet>] [--simulation] [--essai "F-07=v1"]
"""

from __future__ import annotations

import argparse
import datetime as dt
import math
import re
import sys
import unicodedata
from dataclasses import dataclass, replace
from pathlib import Path

import yaml

FONCTIONS = "produit/fonctions.yaml"
DOCUMENT = "produit/premiere-version.md"
HYPOTHESES = "business/hypotheses.yaml"
LIGNES_ZONE = ("<!-- version : remplie par premiere_version.py -->", "<!-- fin de la version -->")
ZONE = re.compile(r"(<!--\s*version\b[^>]*-->)(.*?)(<!--\s*fin de la version\s*-->)", re.DOTALL)

ENGAGES_MINIMUM = 3      # avec un ou deux clients, un seul départ et le test n'apprend plus rien
FONCTIONS_MAXIMUM = 8
ETAPES_MAXIMUM = 8
HEURES_A_DECOUPER = 16   # deux journées : au-delà, une estimation ne vaut plus grand-chose
PART_INVISIBLE = 0.5
ECART_MINIMUM, HEURES_NEGLIGEABLES = 1.5, 8  # une fourchette de 14 à 16 h promet une précision que personne n'a
SEMAINES_PAR_MOIS = 52 / 12
LONGUEUR_NOM, LONGUEUR_RAISON = 80, 160  # caractères : le texte tient dans une case de tableau
MOTS_MAXIMUM = 700       # hors tableaux du script

QUAND = {"v1": "v1", "a la main": "à la main", "plus tard": "plus tard", "jamais": "jamais"}
PARI, INDISPENSABLE = "pari", "indispensable"
CLES = ("client", "promesse", "attendue_par", "debut", "parcours", "fonctions", "test")
CLES_FONCTION = ("nom", "quand", "etapes", "preuve", "raison", "heures", "heures_reelles", "avec", "comment", "revient_si")
CLES_TEST = ("avec", "reussi_si", "sinon", "semaines")
TEMPS_REQUIS = ("heures_par_semaine", "part_temps_vente", "semaines_premiere_version")

VERDICTS = {
    "incomplète": "Le client ne peut plus aller au bout.",  # seulement dans un essai : ailleurs, c'est une erreur à corriger
    "à montrer d'abord": "Une maquette ou un service rendu à la main lève ces doutes pour bien moins cher que du code.",
    "trop grosse": "Il reste à couper, ou à choisir une autre limite.",
    "à chiffrer": "Les preuves y sont, mais rien ne dit encore si elle tient dans ton temps.",
    "prête à construire": "Des clients l'attendent, chaque fonction a sa preuve et l'ensemble tient dans ton temps.",
    "construite": "Tout est livré : c'est au test de répondre.",
}

ID_ETAPE = re.compile(r"P-\d+")
ID_FONCTION = re.compile(r"F-\d{2,}")
ID_ENTRETIEN = re.compile(r"E-\d{2,3}")
ID_PREUVE = re.compile(r"E-\d{2,3}|S-\d{3,}")
CITE = re.compile(r"\b(?:F-\d{2,}|P-\d+)\b")
MOT = re.compile(r"\w+(?:['’.,-]\w+)*")  # « l'atelier » et « 3,6 » comptent pour un mot
MOIS = ("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre",
        "décembre")


@dataclass(frozen=True)
class Fonction:
    ident: str
    nom: str
    quand: str
    etapes: tuple[str, ...]
    preuve: tuple[str, ...]  # identifiants E-… et S-…, ou (« pari »,), ou (« indispensable »,)
    raison: str
    heures: tuple[float, float] | None
    reelles: float | None    # connues une fois la fonction livrée
    avec: str
    comment: str
    revient_si: str

    @property
    def entendue(self) -> bool:
        return any(ID_ENTRETIEN.fullmatch(p) for p in self.preuve)


@dataclass(frozen=True)
class Test:
    avec: str
    reussi_si: str
    sinon: str
    semaines: float


@dataclass(frozen=True)
class Version:
    client: str
    promesse: str
    attendue_par: tuple[str, ...]
    debut: dt.date | None
    parcours: dict[str, str]
    fonctions: tuple[Fonction, ...]
    test: Test

    def prises(self, quand: str) -> list[Fonction]:
        return [f for f in self.fonctions if f.quand == quand]

    def couvrent(self, etape: str) -> list[Fonction]:
        return [f for f in self.fonctions if f.quand in ("v1", "a la main") and etape in f.etapes]

    @property
    def etapes_vides(self) -> list[str]:
        return [etape for etape in self.parcours if not self.couvrent(etape)]


@dataclass(frozen=True)
class Temps:
    """Ce que les hypothèses du projet disent du temps. Une valeur absente vaut None."""
    par_semaine: float | None
    part_vente: float | None
    limite: float | None
    delai_modele: float | None
    limite_decidee: bool

    @property
    def dire_limite(self) -> str:
        """« proposée » tant que le fondateur n'a pas choisi : un dépassement se discute alors autrement."""
        return f"limite {'' if self.limite_decidee else 'proposée '}de {nombre(self.limite)}"

    @property
    def construction(self) -> float | None:
        if self.par_semaine is None or self.part_vente is None:
            return None
        return self.par_semaine * (1 - self.part_vente)

    @property
    def manquantes(self) -> list[str]:
        return [nom for nom, valeur in zip(TEMPS_REQUIS, (self.par_semaine, self.part_vente, self.limite)) if valeur is None]


# ---------------------------------------------------------------------------
# Lecture
# ---------------------------------------------------------------------------

class CleEnDouble(yaml.constructor.ConstructorError):
    pass


class ChargeurStrict(yaml.SafeLoader):
    """Refuse une clé en double : PyYAML garderait la seconde fonction F-03 et perdrait la première sans rien dire."""

    def construct_mapping(self, node, deep=False):
        vues = set()
        for cle, _ in node.value:
            if isinstance(cle, yaml.ScalarNode):
                if cle.value in vues:
                    raise CleEnDouble(None, None, f"« {cle.value} » figure deux fois", cle.start_mark)
                vues.add(cle.value)
        return super().construct_mapping(node, deep=deep)


def sans_accents(texte: object) -> str:
    """Minuscules, sans accents ni tirets : « à-la-main » et « à la main » se valent."""
    decompose = unicodedata.normalize("NFD", str(texte))
    return " ".join("".join(c for c in decompose if unicodedata.category(c) != "Mn").lower().replace("-", " ").split())


def lire_yaml(chemin: Path, problemes: list[str]) -> dict:
    try:
        donnees = yaml.load(chemin.read_text(encoding="utf-8"), Loader=ChargeurStrict) or {}
    except UnicodeDecodeError:
        problemes.append(f"{chemin.name} : enregistré dans un autre encodage. Enregistre-le en UTF-8.")
        return {}
    except yaml.YAMLError as erreur:
        marque = getattr(erreur, "problem_mark", None)
        lieu = f"{chemin.name}{f':{marque.line + 1}' if marque else ''}"
        if isinstance(erreur, CleEnDouble):
            problemes.append(f"{lieu} : {erreur.problem}, la seconde effacerait la première.")
        else:
            problemes.append(f"{lieu} : illisible, {getattr(erreur, 'problem', None) or erreur}. "
                             "Mets les textes entre guillemets droits.")
        return {}
    if not isinstance(donnees, dict):
        problemes.append(f"{chemin.name} doit contenir des champs « clé: valeur ».")
        return {}
    return donnees


def est_nombre(valeur: object) -> bool:
    return isinstance(valeur, (int, float)) and not isinstance(valeur, bool) and math.isfinite(valeur)


def lire_temps(racine: Path, problemes: list[str]) -> Temps:
    chemin = racine / HYPOTHESES
    hypotheses = lire_yaml(chemin, problemes) if chemin.is_file() else {}

    def valeur(nom: str, minimum: float = 0, maximum: float = math.inf) -> float | None:
        brut = hypotheses.get(nom)
        if brut is None:
            return None
        trouvee = brut.get("valeur") if isinstance(brut, dict) else None
        if not est_nombre(trouvee) or not minimum <= trouvee < maximum:
            problemes.append(f"{chemin.name} · {nom} : « {trouvee} » n'est pas un nombre possible ici.")
            return None
        return float(trouvee)

    limite = hypotheses.get("semaines_premiere_version")
    return Temps(valeur("heures_par_semaine", 0.5, 100), valeur("part_temps_vente", 0, 1),
                 valeur("semaines_premiere_version", 1, 200), valeur("delai_produit_mois"),
                 isinstance(limite, dict) and sans_accents(limite.get("statut")) == "decide")


def texte(brut: dict, cle: str, lieu: str, problemes: list[str], pourquoi: str = "", maximum: int = 0) -> str:
    """Un champ de texte. « pourquoi » dit ce qu'on attend d'un champ obligatoire ; vide, le champ est facultatif."""
    trouve = " ".join(str(brut.get(cle) if brut.get(cle) is not None else "").split())
    if pourquoi and not trouve:
        problemes.append(f"{lieu} · {cle} : il manque {pourquoi}.")
    if maximum and len(trouve) > maximum:
        problemes.append(f"{lieu} · {cle} : {len(trouve)} caractères, {maximum} au plus.")
    return trouve


def liste(brut: object) -> list[str]:
    return [str(v).strip() for v in (brut if isinstance(brut, list) else [] if brut is None else [brut])]


def signaler_inconnues(brut: dict, attendues: tuple[str, ...], lieu: str, problemes: list[str]) -> None:
    if inconnues := [str(cle) for cle in brut if cle not in attendues]:
        problemes.append(f"{lieu} : clé inconnue « {', '.join(inconnues)} ». Attendues : {', '.join(attendues)}.")


def lire_preuve(brut: object, lieu: str, problemes: list[str]) -> tuple[str, ...]:
    preuves = liste(brut)
    if len(preuves) == 1 and sans_accents(preuves[0]) in (PARI, INDISPENSABLE):
        return (sans_accents(preuves[0]),)
    if not preuves or not all(ID_PREUVE.fullmatch(p) for p in preuves):
        problemes.append(f"{lieu} · preuve : cite des entretiens et des sources, par exemple [E-02, S-014], ou écris "
                         f"« {PARI} » si personne n'en a parlé, ou « {INDISPENSABLE} » si rien ne marche sans elle.")
        return ()
    return tuple(dict.fromkeys(preuves))


def lire_heures(brut: object, lieu: str, problemes: list[str]) -> tuple[float, float] | None:
    if isinstance(brut, list) and len(brut) == 2 and all(est_nombre(h) and h > 0 for h in brut) and brut[0] <= brut[1]:
        return float(brut[0]), float(brut[1])
    problemes.append(f"{lieu} · heures : donne une fourchette, de la plus basse à la plus haute, comme [4, 9].")
    return None


def lire_heures_reelles(brut: dict, quand: str, lieu: str, problemes: list[str]) -> float | None:
    reelles = brut.get("heures_reelles")
    if reelles is None:
        return None
    if not est_nombre(reelles) or reelles <= 0:
        problemes.append(f"{lieu} · heures_reelles : donne le temps passé, en heures, comme 12.")
        return None
    if quand != "v1":
        problemes.append(f"{lieu} · heures_reelles : seule une fonction « quand: v1 » peut être livrée.")
    return float(reelles)


def lire_fonction(ident: str, brut: object, parcours: dict[str, str], problemes: list[str]) -> Fonction | None:
    lieu = f"{Path(FONCTIONS).name} · {ident}"
    if not ID_FONCTION.fullmatch(ident):
        problemes.append(f"{lieu} : l'identifiant s'écrit F-01.")
    if not isinstance(brut, dict):
        problemes.append(f"{lieu} : décris la fonction avec {', '.join(CLES_FONCTION[:5])}.")
        return None
    signaler_inconnues(brut, CLES_FONCTION, lieu, problemes)
    quand = sans_accents(brut.get("quand", ""))
    if quand not in QUAND:
        problemes.append(f"{lieu} · quand : « {brut.get('quand')} » n'est pas prévu. Attendus : v1, a-la-main, plus-tard, jamais.")
        return None
    active = quand in ("v1", "a la main")
    etapes = tuple(liste(brut.get("etapes")))
    if inconnues := [e for e in etapes if e not in parcours]:
        problemes.append(f"{lieu} · etapes : {', '.join(inconnues)} n'est pas dans le parcours.")
    preuve = lire_preuve(brut.get("preuve"), lieu, problemes) if active or brut.get("preuve") else ()
    if active and not etapes and preuve != (INDISPENSABLE,):
        problemes.append(f"{lieu} · etapes : dis quelle étape du parcours elle fait passer. Si aucune, elle peut attendre.")
    if etapes and preuve == (INDISPENSABLE,):
        problemes.append(f"{lieu} · preuve : « {INDISPENSABLE} » ne vaut que pour ce que le client ne vient pas chercher, comme se "
                         f"connecter ou sauvegarder. Retire ses étapes, ou cite qui a raconté cette étape, ou écris « {PARI} ».")
    return Fonction(
        ident,
        texte(brut, "nom", lieu, problemes, "ce qu'elle permet de faire", LONGUEUR_NOM),
        quand,
        etapes,
        preuve,
        texte(brut, "raison", lieu, problemes, "ce qui la met là", LONGUEUR_RAISON),
        lire_heures(brut.get("heures"), lieu, problemes) if quand == "v1" or brut.get("heures") is not None else None,
        lire_heures_reelles(brut, quand, lieu, problemes),
        texte(brut, "avec", lieu, problemes),
        texte(brut, "comment", lieu, problemes, "qui le fait, avec quoi et quand" if quand == "a la main" else ""),
        texte(brut, "revient_si", lieu, problemes, "le fait qui la ferait revenir" if quand == "plus tard" else ""),
    )


def lire_test(brut: object, problemes: list[str]) -> Test:
    lieu = f"{Path(FONCTIONS).name} · test"
    if not isinstance(brut, dict):
        problemes.append(f"{lieu} : il manque le test qui décide, avec {', '.join(CLES_TEST)}.")
        return Test("", "", "", 0)
    signaler_inconnues(brut, CLES_TEST, lieu, problemes)
    reussi_si = texte(brut, "reussi_si", lieu, problemes, "ce que les clients devront avoir fait")
    if reussi_si and not re.search(r"\d", reussi_si):
        problemes.append(f"{lieu} · reussi_si : fixe un seuil en chiffres, comme « 2 ateliers sur 3 ».")
    semaines = brut.get("semaines")
    if not est_nombre(semaines) or semaines <= 0:
        problemes.append(f"{lieu} · semaines : donne la durée du test, en semaines.")
        semaines = 0
    return Test(texte(brut, "avec", lieu, problemes, "les clients qui l'essaieront"), reussi_si,
                texte(brut, "sinon", lieu, problemes, "ce que tu feras si le seuil n'est pas atteint"), float(semaines))


def lire_version(racine: Path, problemes: list[str]) -> Version:
    chemin = racine / FONCTIONS
    donnees = lire_yaml(chemin, problemes)
    if problemes:
        return Version("", "", (), None, {}, (), Test("", "", "", 0))
    signaler_inconnues(donnees, CLES, chemin.name, problemes)

    brut = donnees.get("parcours")
    parcours = {str(cle): " ".join(str(v or "").split()) for cle, v in brut.items()} if isinstance(brut, dict) else {}
    if not 2 <= len(parcours) <= ETAPES_MAXIMUM:
        problemes.append(f"{chemin.name} · parcours : {len(parcours)} étape(s). Il en faut de 2 à {ETAPES_MAXIMUM}, "
                         "écrites « P-1: \"…\" ».")
    for cle, etape in parcours.items():
        if not ID_ETAPE.fullmatch(cle) or not etape:
            problemes.append(f"{chemin.name} · parcours · {cle} : une étape s'écrit « P-1: \"ce que fait la personne\" ».")

    brut = donnees.get("fonctions")
    lues = [lire_fonction(str(cle), v, parcours, problemes) for cle, v in brut.items()] if isinstance(brut, dict) else []
    engages = tuple(dict.fromkeys(liste(donnees.get("attendue_par"))))
    if any(not ID_ENTRETIEN.fullmatch(e) for e in engages):
        problemes.append(f"{chemin.name} · attendue_par : cite les entretiens où la personne s'est engagée, comme "
                         "[E-05, E-06], ou laisse [].")
    debut = donnees.get("debut")
    if debut is not None and not isinstance(debut, dt.date):
        problemes.append(f"{chemin.name} · debut : écris une date, comme 2027-03-20.")
        debut = None
    version = Version(texte(donnees, "client", chemin.name, problemes, "le client de départ"),
                      texte(donnees, "promesse", chemin.name, problemes, "ce qu'il obtient, en une phrase"),
                      engages, debut, parcours, tuple(f for f in lues if f), lire_test(donnees.get("test"), problemes))
    if not version.prises("v1") and not problemes:
        problemes.append(f"{chemin.name} : aucune fonction n'a « quand: v1 ». Si tout se fait à la main, il n'y a rien à construire.")
    if not problemes:
        for etape in version.etapes_vides:
            problemes.append(f"{chemin.name} · {etape} : rien ne fait passer cette étape, le client s'arrête là. Ajoute une "
                             "fonction, même à la main.")
    return version


def lire_essai(brut: str, version: Version, problemes: list[str]) -> Version:
    """La version après les déplacements demandés, comme « F-07=v1; F-03=plus-tard »."""
    fonctions = {f.ident: f for f in version.fonctions}
    for morceau in filter(None, (m.strip() for m in re.split(r"[;,]", brut))):
        ident, _, quand = (m.strip() for m in morceau.partition("="))
        if ident not in fonctions:
            problemes.append(f"essai : {ident} n'est pas dans {FONCTIONS}. Ajoute-la d'abord, avec quand: plus-tard et son estimation.")
        elif sans_accents(quand) not in QUAND:
            problemes.append(f"essai : « {morceau} » ne se comprend pas. Écris par exemple F-07=v1 ou F-03=plus-tard.")
        elif fonctions[ident].reelles is not None:
            problemes.append(f"essai : {ident} est déjà livrée, ses heures sont passées.")
        elif sans_accents(quand) == "v1" and fonctions[ident].heures is None:
            problemes.append(f"essai : {ident} n'a pas d'estimation. Ajoute-lui « heures: [bas, haut] ».")
        else:
            fonctions[ident] = replace(fonctions[ident], quand=sans_accents(quand))
    return replace(version, fonctions=tuple(fonctions.values()))


# ---------------------------------------------------------------------------
# Calcul
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Bilan:
    version: Version
    temps: Temps

    @property
    def construites(self) -> list[Fonction]:
        return self.version.prises("v1")

    @property
    def livrees(self) -> list[Fonction]:
        return [f for f in self.construites if f.reelles is not None]

    @property
    def restantes(self) -> list[Fonction]:
        return [f for f in self.construites if f.reelles is None]

    @property
    def passees(self) -> float:
        return sum(f.reelles for f in self.livrees)

    @property
    def derive(self) -> float:
        """De combien les fonctions livrées ont dépassé le haut de leur estimation. Aller vite ne réduit pas le reste :
        une bonne surprise ne se répète pas forcément."""
        return max(1.0, self.passees / sum(f.heures[1] for f in self.livrees)) if self.livrees else 1.0

    @property
    def heures(self) -> tuple[float, float]:
        return tuple(self.passees + self.derive * sum(f.heures[borne] for f in self.restantes) for borne in (0, 1))

    @property
    def prevues_au_depart(self) -> tuple[float, float]:
        return tuple(sum(f.heures[borne] for f in self.construites) for borne in (0, 1))

    @property
    def semaines(self) -> tuple[int, int] | None:
        if not self.temps.construction:
            return None
        return tuple(math.ceil(h / self.temps.construction - 1e-9) for h in self.heures)

    @property
    def incomplete(self) -> list[str]:
        return [f"plus rien ne fait passer {etape}, le client s'arrête là" for etape in self.version.etapes_vides]

    @property
    def trop_grosse(self) -> list[str]:
        raisons = []
        if self.semaines and self.temps.limite and self.semaines[1] > self.temps.limite:
            a_retirer = math.ceil(self.heures[1] - self.temps.limite * self.temps.construction - 1e-9)
            raisons.append(f"en comptant large, elle prend {pluriel(self.semaines[1], 'semaine')} pour une "
                           f"{self.temps.dire_limite} : retire au moins {a_retirer} h")
        if len(self.construites) > FONCTIONS_MAXIMUM:
            raisons.append(f"{len(self.construites)} fonctions à construire, {FONCTIONS_MAXIMUM} au plus")
        return raisons

    @property
    def a_montrer(self) -> list[str]:
        """Ce qui n'est pas prouvé auprès de clients."""
        raisons = []
        engages = len(self.version.attendue_par)
        if engages < ENGAGES_MINIMUM:
            qui = ("aucun client ne s'est engagé", "1 client s'est engagé")[engages] if engages < 2 else \
                f"{engages} clients se sont engagés"
            raisons.append(f"{qui} à s'en servir, il en faut {ENGAGES_MINIMUM}")
        utiles = [f for f in self.construites if f.preuve != (INDISPENSABLE,)]
        paris = [f.ident for f in utiles if f.preuve in ((PARI,), ())]  # sans preuve : une idée qu'un essai fait entrer
        lues = [f.ident for f in utiles if f.ident not in paris and not f.entendue]
        if paris:
            raisons.append(f"{enumerer(paris)} : {'des paris' if len(paris) > 1 else 'un pari'}, personne n'en a parlé")
        if lues:
            raisons.append(f"{enumerer(lues)} : lu sur le web, aucun client ne l'a confirmé")
        return raisons

    @property
    def a_chiffrer(self) -> list[str]:
        if not self.temps.manquantes:
            return []
        return [f"il manque {enumerer([f'`{nom}`' for nom in self.temps.manquantes])} dans {HYPOTHESES} pour dire si elle tient"]

    @property
    def raisons(self) -> list[str]:
        return [] if self.verdicts == ["construite"] else self.incomplete + self.a_montrer + self.trop_grosse + self.a_chiffrer

    @property
    def verdicts(self) -> list[str]:
        """La preuve et la taille sont deux questions : une version peut échouer aux deux."""
        if self.incomplete:
            return ["incomplète"]
        if not self.restantes:
            return ["construite"]
        refus = [nom for nom, raisons in (("à montrer d'abord", self.a_montrer), ("trop grosse", self.trop_grosse)) if raisons]
        return refus or ["à chiffrer" if self.a_chiffrer else "prête à construire"]

    @property
    def verdict(self) -> str:
        return ", et ".join(self.verdicts)

    @property
    def signaux(self) -> list[str]:
        """Ce qui ne bloque pas, mais mérite un regard."""
        trouves = []
        prevues = sum(f.heures[1] for f in self.restantes)
        invisibles = sum(f.heures[1] for f in self.restantes if f.preuve == (INDISPENSABLE,))
        if invisibles > PART_INVISIBLE * prevues:
            trouves.append(f"{nombre(invisibles)} h sur {nombre(prevues)} vont à ce que le client ne voit pas : un "
                           "service existant peut-il en faire une partie ?")
        if gros := [f.ident for f in self.restantes if f.heures[1] > HEURES_A_DECOUPER]:
            trouves.append(f"{enumerer(gros)} : plus de {HEURES_A_DECOUPER} h, à découper pour l'estimer mieux et la montrer plus tôt")
        if etroites := [f.ident for f in self.restantes
                        if f.heures[1] > HEURES_NEGLIGEABLES and f.heures[1] < ECART_MINIMUM * f.heures[0]]:
            trouves.append(f"{enumerer(etroites)} : une fourchette bien étroite pour ce qui n'a jamais été fait")
        if len(self.construites) == len(self.version.fonctions):
            trouves.append("rien n'est laissé de côté : qu'as-tu coupé ?")
        delai = self.temps.delai_modele
        if self.semaines and delai is not None and self.semaines[1] > delai * SEMAINES_PAR_MOIS:
            trouves.append(f"le modèle financier compte {nombre(delai)} mois avant le premier client payant "
                           f"(`delai_produit_mois`), et la construction seule peut en prendre "
                           f"{nombre(self.semaines[1] / SEMAINES_PAR_MOIS)} : mets-le à jour")
        return trouves


# ---------------------------------------------------------------------------
# Restitution
# ---------------------------------------------------------------------------

def nombre(valeur: float) -> str:
    return f"{valeur:.1f}".removesuffix(".0").replace(".", ",")


def pluriel(combien: int, mot: str) -> str:
    return f"{combien} {mot}{'s' if combien > 1 else ''}"


def enumerer(noms: list[str]) -> str:
    return noms[0] if len(noms) == 1 else f"{', '.join(noms[:-1])} et {noms[-1]}"


def fourchette(bornes: tuple[float, float]) -> str:
    bas, haut = (nombre(b) for b in bornes)
    return bas if bas == haut else f"{bas} à {haut}"


def date(jour: dt.date) -> str:
    return f"{'1er' if jour.day == 1 else jour.day} {MOIS[jour.month - 1]} {jour.year}"


def tableau(entetes: list[str], lignes: list[list[str]]) -> str:
    def rangee(cellules: list[str]) -> str:
        return "| " + " | ".join(c.replace("|", "\\|") or "—" for c in cellules) + " |\n"

    return rangee(entetes) + "|" + "---|" * len(entetes) + "\n" + "".join(rangee(ligne) for ligne in lignes)


def intitule(fonction: Fonction) -> str:
    return f"{fonction.ident} · {fonction.nom}" + (f" (avec {fonction.avec})" if fonction.avec else "")


def dire_les_heures(fonction: Fonction) -> str:
    prevues = fourchette(fonction.heures)
    return prevues if fonction.reelles is None else f"livrée en {nombre(fonction.reelles)} (prévu : {prevues})"


def dire_le_temps(bilan: Bilan) -> str:
    temps, test = bilan.temps, bilan.version.test
    if not bilan.restantes:
        return f"Total : **{nombre(bilan.passees)} h** passées, pour {fourchette(bilan.prevues_au_depart)} prévues.\n"
    if bilan.livrees:
        total = bilan.heures if bilan.derive == 1 else tuple(math.ceil(h - 1e-9) for h in bilan.heures)
        phrases = [f"Total : **{fourchette(total)} h**, dont {nombre(bilan.passees)} déjà passées."]
        if bilan.derive > 1:
            phrases.append(f"Ce qui est livré a pris {nombre(bilan.derive)} fois le haut de son estimation : le reste est "
                           "compté avec le même dépassement.")
    else:
        phrases = [f"Total : **{fourchette(bilan.heures)} h**, une estimation à corriger dès la première fonction livrée."]
    if bilan.semaines:
        vente = f", moins {nombre(temps.part_vente * 100)} % pour les clients" if temps.part_vente else ""
        limite = f", pour une {temps.dire_limite}" if temps.limite else ""
        phrases.append(f"Avec {nombre(temps.par_semaine)} h par semaine{vente}, il reste {nombre(temps.construction)} h pour "
                       f"construire : **{fourchette(bilan.semaines)} semaines**{limite}. Compte sur la plus longue.")
        if debut := bilan.version.debut:
            fins = [date(debut + dt.timedelta(weeks=s)) for s in bilan.semaines]
            phrases.append(f"En commençant le {date(debut)}, un client l'a entre les mains "
                           + (f"le {fins[0]}." if fins[0] == fins[1] else f"entre le {fins[0]} et le {fins[1]}."))
        reponse = tuple(s + test.semaines for s in bilan.semaines)
        phrases.append(f"Avec le test, tu as ta réponse au bout de {fourchette(reponse)} semaines.")
    return " ".join(phrases) + "\n"


def ecrire_zone(bilan: Bilan) -> str:
    version = bilan.version
    engages = ", ".join(version.attendue_par) or "personne pour l'instant"
    parties = [f"- **Pour** : {version.client}\n- **Promesse** : « {version.promesse} »\n"
               f"- **Engagés à s'en servir** : {engages}\n",
               f"**Verdict : {bilan.verdict}.** {' '.join(VERDICTS[v] for v in bilan.verdicts)}\n"
               + ("\n" + "".join(f"- {raison}.\n" for raison in bilan.raisons) if bilan.raisons else "")]
    parties.append("**Ce que le client doit pouvoir faire du début à la fin**\n\n" + tableau(
        ["Étape", "Ce qui la fait passer"],
        [[f"{etape} · {quoi}", ", ".join(f.ident + (" (à la main)" if f.quand == "a la main" else "")
                                         for f in version.couvrent(etape))] for etape, quoi in version.parcours.items()]))
    parties.append("**Ce qu'on construit, dans cet ordre**\n\n" + tableau(
        ["Fonction", "Étapes", "Preuve", "Pourquoi", "Heures"],
        [[intitule(f), ", ".join(f.etapes), ", ".join(f.preuve), f.raison, dire_les_heures(f)] for f in bilan.construites]))
    parties.append(dire_le_temps(bilan))
    if bilan.signaux:
        parties.append("À surveiller :\n\n" + "".join(f"- {signal}\n" for signal in bilan.signaux))
    if a_la_main := version.prises("a la main"):
        parties.append("**Ce qui se fait à la main au début**\n\n" + tableau(
            ["Fonction", "Comment", "Preuve", "Pourquoi"],
            [[intitule(f), f.comment, ", ".join(f.preuve), f.raison] for f in a_la_main]))
    if plus_tard := version.prises("plus tard"):
        parties.append("**Ce qui attend**\n\n" + tableau(
            ["Fonction", "Pourquoi", "Elle revient si…", "Heures"],
            [[intitule(f), f.raison, f.revient_si, fourchette(f.heures) if f.heures else ""] for f in plus_tard]))
    if jamais := version.prises("jamais"):
        parties.append("**Ce qu'on ne fera pas**\n\n" + tableau(
            ["Fonction", "Pourquoi"], [[intitule(f), f.raison] for f in jamais]))
    parties.append(f"**Le test qui décide** ({nombre(version.test.semaines)} semaines, avec {version.test.avec})\n\n"
                   f"- Réussi si {version.test.reussi_si.rstrip(' .')}.\n- Sinon : {version.test.sinon.rstrip(' .')}.\n")
    return "\n".join(parties)


def comparer(avant: Bilan, apres: Bilan) -> str:
    def colonne(bilan: Bilan) -> list[str]:
        return [str(len(bilan.construites)), fourchette(bilan.heures) if bilan.construites else "0",
                fourchette(bilan.semaines) if bilan.semaines else "inconnu", bilan.verdict,
                " ; ".join(bilan.raisons)]

    titres = ["Fonctions à construire", "Heures", "Semaines", "Verdict", "Raisons"]
    return tableau(["", "Aujourd'hui", "Essai"], [list(ligne) for ligne in zip(titres, colonne(avant), colonne(apres))])


def relire_document(contenu: str, version: Version) -> list[str]:
    """Ce qui cloche dans le texte écrit autour des tableaux."""
    autour = ZONE.sub("", contenu)
    remarques = []
    connus = {*version.parcours, *(f.ident for f in version.fonctions)}
    if inconnus := sorted(set(CITE.findall(autour)) - connus):
        remarques.append(f"{DOCUMENT} cite {enumerer(inconnus)}, qui n'existe pas dans {FONCTIONS}.")
    mots = len(MOT.findall(autour))
    if mots > MOTS_MAXIMUM:
        remarques.append(f"{DOCUMENT} compte {mots} mots hors tableaux, {MOTS_MAXIMUM} au plus : raccourcis-le.")
    return remarques


def trouver_projet(depart: Path) -> Path | None:
    return next((d for d in (depart, *depart.parents) if (d / "projet.yaml").is_file()), None)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Dit si la première version tient dans le temps et sur quelles preuves elle repose.")
    parser.add_argument("--dossier", default=".", help="dossier du projet (par défaut : le dossier courant)")
    parser.add_argument("--simulation", action="store_true", help="montre les tableaux sans rien écrire")
    parser.add_argument("--essai", metavar="F-07=v1", action="append", help="montre l'effet d'un ou de plusieurs déplacements, sans rien écrire")
    args = parser.parse_args(argv)

    depart = Path(args.dossier).expanduser().resolve()
    racine = trouver_projet(depart)
    if racine is None:
        print(f"Erreur : pas de projet.yaml dans {depart} ni au-dessus. Crée le projet avec /socle:nouveau-projet.")
        return 2
    if not (racine / FONCTIONS).is_file():
        print(f"Erreur : {FONCTIONS} n'existe pas encore. C'est la liste des fonctions, à écrire d'abord.")
        return 2

    problemes: list[str] = []
    version = lire_version(racine, problemes)
    temps = lire_temps(racine, problemes)
    essayee = lire_essai("; ".join(args.essai), version, problemes) if args.essai and not problemes else version
    if problemes:
        print(f"À corriger ({len(problemes)}), rien n'a été écrit :")
        for probleme in problemes:
            print(f"- {probleme}")
        return 1

    bilan = Bilan(version, temps)
    if args.essai:
        print(comparer(bilan, Bilan(essayee, temps)))
        print("Essai : rien n'a été écrit.")
        return 0

    zone = ecrire_zone(bilan)
    print(zone)
    document = racine / DOCUMENT
    avant = document.read_text(encoding="utf-8") if document.is_file() else ""
    for remarque in relire_document(avant, version):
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
    apres = ZONE.sub(lambda m: f"{m.group(1)}\n\n{zone}\n{m.group(3)}", avant)
    if apres == avant:
        print(f"{DOCUMENT} était déjà à jour.")
        return 0
    document.write_text(apres, encoding="utf-8")
    print(f"{DOCUMENT} est à jour. Relis les phrases autour : elles citent peut-être d'anciens chiffres.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
