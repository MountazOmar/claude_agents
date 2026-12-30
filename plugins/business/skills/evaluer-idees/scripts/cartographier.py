#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6"]
# ///
"""Dresse la carte des opportunités d'un domaine : qui a un problème, ce qui existe déjà, ce qui manque.

Lit dans le dossier d'une carte (cartes/<domaine>/) :
- demande*.md : les segments de clients et leurs problèmes, dans un bloc yaml, avec les sources ;
- offre*.md : les solutions qui existent, ce que chacune règle, problème par problème, et ce qui n'a pas pu être regardé ;
- notes.yaml : les notes de douleur, de paiement et d'accès données à chaque problème.

Le manque ne se note pas : il se déduit de ce que les solutions couvrent. Il n'est prouvé que si au moins
trois solutions ont été regardées, qu'aucune ne règle le problème et que l'analyste ne signale aucun angle
mort. Le script donne ensuite un verdict à chaque problème, et écrit la carte dans carte.md, entre les lignes
« <!-- carte … --> » et « <!-- fin de la carte --> », sans toucher au reste.

Il se lance après chaque étape : il contrôle ce qui existe déjà et dit ce qu'il reste à faire.

Codes de sortie : 0 si tout va bien, 1 s'il y a quelque chose à corriger (rien n'est écrit),
2 si le dossier n'a pas de fichier demande*.md.

Usage : uv run cartographier.py [--dossier <dossier de la carte>] [--simulation]
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparer_idees as ci  # noqa: E402  (notes, chiffres et mise en forme communs aux deux scripts)

mf, rs = ci.mf, ci.rs

NOTES = "notes.yaml"
CARTE = "carte.md"
LIGNES_CARTE = ("<!-- carte : remplie par cartographier.py -->", "<!-- fin de la carte -->")
ZONE_CARTE = re.compile(r"(<!--\s*carte\b[^>]*-->)(.*?)(<!--\s*fin de la carte\s*-->)", re.DOTALL)

SOLUTIONS_MINIMALES = 3  # en dessous, dire que rien n'existe serait une impression
LONGUEUR_PROBLEME = 120  # caractères : le texte tient dans une case de tableau

CLES_SEGMENT = ("id", "nom", "taille", "decide", "joindre")
CLES_DOULEUR = ("id", "segment", "douleur", "frequence", "cout", "aujourd_hui", "paient", "nature", "preuves")
CLES_SOLUTION = ("id", "nom", "type", "prix", "presence", "source")
CLES_COUVERTURE = ("douleur", "solution", "couvre", "manque", "pourquoi", "source")
CLES_ANGLE_MORT = ("douleur", "quoi")

NATURES = {"constatee": "constatée", "deduite": "déduite"}
TYPES = {"logiciel": "logiciel", "service": "service", "public": "public"}
PRESENCES = {"gratuite": "gratuite", "installee": "déjà installée", "vendue ici": "vendue ici",
             "pas vendue ici": "pas vendue ici", "inconnue": "présence inconnue"}
COUVERTURES = {"oui": "oui", "en partie": "en partie", "non": "non", "inconnu": "inconnu"}
MANQUES = {"prix": "prix", "metier": "métier", "langue": "langue", "pays": "pays", "fonction": "fonction",
           "qualite": "qualité"}

NOTEES = {"probleme": "Douleur", "paiement": "Paiement", "acces": "Accès"}
DU_MARCHE = ("probleme", "paiement")  # l'accès dépend aussi des contacts du fondateur, que la carte ne connaît pas encore
VERDICTS = {  # dans l'ordre du tableau
    "opportunité": "un problème constaté, des clients qui dépensent déjà pour lui, et un manque prouvé",
    "à vérifier": "il manque une preuve, celle qui est indiquée",
    "suspecte": "le manque est réel, mais rien ne montre que ces clients paieraient. Si personne ne vend rien, "
                "c'est souvent que personne n'achète",
    "disputée": "des produits règlent déjà le problème, il faudrait faire nettement mieux qu'eux",
    "écartée": "une note de 0 suffit",
}

ID_DOULEUR = re.compile(r"D-\d{2,}")
CODE_EN_LIGNE = re.compile(r"`[^`]*`")


@dataclass
class Segment:
    ident: str
    nom: str
    taille: str
    decide: str
    joindre: str


@dataclass
class Solution:
    ident: str
    nom: str
    presence: str


@dataclass
class Couverture:
    solution: Solution
    couvre: str
    manques: list[str]


@dataclass
class Douleur:
    ident: str
    segment: Segment
    texte: str
    constatee: bool
    couvertures: list[Couverture] = field(default_factory=list)
    angles_morts: list[str] = field(default_factory=list)
    notes: dict[str, ci.Note] = field(default_factory=dict)

    @property
    def regardees(self) -> list[Couverture]:
        return [c for c in self.couvertures if c.couvre != "inconnu"]

    def noms(self, couvre: str) -> list[str]:
        return [c.solution.nom for c in self.couvertures if c.couvre == couvre]

    @property
    def a_regarder(self) -> list[str]:
        """Ce qu'il reste à regarder avant de dire que rien ne règle le problème."""
        regardees = len(self.regardees)
        return ([f"{pluriel(regardees, 'solution regardée', 'solutions regardées')} sur les {SOLUTIONS_MINIMALES} qu'il faut"]
                if regardees < SOLUTIONS_MINIMALES else []) + [f"pas encore regardé : {quoi}" for quoi in self.angles_morts]

    @property
    def place(self) -> int | None:
        """La note du manque, de 0 (déjà réglé) à 3 (rien ne le règle), ou None s'il n'est pas prouvé."""
        reglent = [c for c in self.couvertures if c.couvre == "oui"]
        if reglent:
            return 0 if any(c.solution.presence in ("gratuite", "installee") for c in reglent) else 1
        if self.a_regarder:
            return None
        return 2 if self.noms("en partie") else 3

    @property
    def manques(self) -> str:
        """Ce qui manque aux solutions regardées, du plus fréquent au plus rare."""
        compte = Counter(manque for c in self.regardees for manque in c.manques)
        return ", ".join(f"{MANQUES[m]} ({n})" for m, n in sorted(compte.items(), key=lambda t: (-t[1], t[0])))

    @property
    def eliminatoires(self) -> list[str]:
        """Ce qui suffit à écarter le problème."""
        trouves = [f"{NOTEES[c].lower()} : {n.raison.rstrip('.')}" for c, n in self.notes.items() if n.note == 0]
        if self.place == 0:
            trouves.append(f"{self.deja_regle()}, gratuitement ou parce que ces clients l'ont déjà")
        return trouves

    @property
    def reserves(self) -> list[str]:
        """Ce qui empêche d'y voir une opportunité, du plus grave au moins grave."""
        notes, trouvees = self.notes, []
        if self.place == 1:
            trouvees.append(self.deja_regle())
        elif self.place is None:
            trouvees.append(f"manque non prouvé ({', '.join(self.a_regarder)})")
        if notes["paiement"].note == 1:
            trouvees.append("rien ne montre que ces clients dépensent de l'argent ou du temps pour régler ce problème")
        if not self.constatee:
            trouvees.append("problème déduit : aucun de ces clients ne le décrit encore")
        if notes["probleme"].note == 1:
            trouvees.append("la douleur est légère, ou rare")
        if notes["acces"].note == 1:
            trouvees.append("ni liste ni lieu connu pour joindre ces clients")
        trouvees += [f"la note « {NOTEES[critere]} » est peu sûre"
                     for critere in DU_MARCHE if notes[critere].confiance == "faible" and notes[critere].note > 1]
        return trouvees

    def deja_regle(self) -> str:
        noms = self.noms("oui")
        return f"{enumerer(noms)} {'règlent' if len(noms) > 1 else 'règle'} déjà le problème"

    @property
    def verdict(self) -> str:
        if self.eliminatoires:
            return "écartée"
        if self.place == 1:
            return "disputée"
        if self.place is not None and self.notes["paiement"].note == 1:
            return "suspecte"
        return "à vérifier" if self.reserves else "opportunité"

    @property
    def raisons(self) -> str:
        if trouvees := self.eliminatoires or self.reserves:
            return " ; ".join(trouvees)
        return (f"{len(self.regardees)} solutions regardées, aucune ne règle le problème. Ce qui leur manque : "
                f"{self.manques}")

    @property
    def rang(self) -> tuple:
        """Une opportunité vaut ce que vaut son maillon le plus faible. Le total ne sert qu'à départager."""
        maillons = [self.notes["probleme"].note, self.notes["paiement"].note, self.place or 0]
        return (list(VERDICTS).index(self.verdict), -min(maillons), -sum(maillons) - self.notes["acces"].note, self.ident)


# ---------------------------------------------------------------------------
# Lecture
# ---------------------------------------------------------------------------

def pluriel(nombre: int, un: str, plusieurs: str) -> str:
    return f"{nombre} {plusieurs if nombre > 1 else un}"


def enumerer(noms: list[str]) -> str:
    cites = [f"« {nom} »" for nom in noms]
    return cites[0] if len(cites) == 1 else f"{', '.join(cites[:-1])} et {cites[-1]}"


def lire_blocs(chemin: Path, cles: tuple[str, ...], problemes: list[str]) -> dict[str, list[dict]]:
    """Réunit les listes attendues, prises dans tous les blocs ```yaml du fichier."""
    texte = chemin.read_text(encoding="utf-8")
    listes: dict[str, list[dict]] = {cle: [] for cle in cles}
    for bloc in ci.BLOC_YAML.finditer(texte):
        try:
            donnees = yaml.safe_load(bloc.group(1)) or {}
        except yaml.YAMLError as erreur:
            marque = getattr(erreur, "problem_mark", None)
            ligne = texte[:bloc.start(1)].count("\n") + (marque.line if marque else 0) + 1
            problemes.append(f"{chemin.name}:{ligne} : yaml illisible, {getattr(erreur, 'problem', None) or erreur}. "
                             "Mets les textes entre guillemets droits.")
            continue
        for cle, valeur in (donnees.items() if isinstance(donnees, dict) else ()):
            if cle not in listes:
                problemes.append(f"{chemin.name} : liste inconnue « {cle} ». Attendues : {', '.join(cles)}.")
            elif not isinstance(valeur, list) or not all(isinstance(v, dict) for v in valeur):
                problemes.append(f"{chemin.name} · {cle} : écris une liste de fiches, chacune avec son « id » ou sa « douleur ».")
            else:
                listes[cle] += valeur
    return listes


def lire_champs(brut: dict, cles: tuple[str, ...], facultatives: tuple[str, ...], lieu: str,
                problemes: list[str]) -> dict[str, str] | None:
    """Les champs de texte d'une fiche, ou None s'il en manque un."""
    if inconnues := set(brut) - set(cles):
        problemes.append(f"{lieu} : clé inconnue « {', '.join(sorted(map(str, inconnues)))} ». Attendues : {', '.join(cles)}.")
    champs = {cle: str(brut[cle]).strip() if brut.get(cle) is not None else "" for cle in cles}
    vides = [cle for cle in cles if not champs[cle] and cle not in facultatives]
    if vides:
        problemes.append(f"{lieu} : il manque {', '.join(vides)}. Écris « inconnu » avec ce que tu as cherché, plutôt "
                         "que de laisser vide.")
        return None
    return champs


def choisir(texte: str, choix: dict[str, str], lieu: str, problemes: list[str]) -> str | None:
    cle = ci.sans_accents(texte)
    if cle not in choix:
        problemes.append(f"{lieu} : « {texte} » n'est pas prévu. Attendus : {', '.join(choix.values())}.")
        return None
    return cle


def citer(texte: str, lieu: str, problemes: list[str]) -> None:
    if not ci.ID_CITE.search(texte):
        problemes.append(f"{lieu} : cite une source (S-…).")


def lire_taille(brut: object, lieu: str, problemes: list[str]) -> str:
    """Une taille est un chiffre avec sa source. « inconnue » est accepté, avec ce qui a été cherché."""
    if isinstance(brut, dict) and ci.sans_accents(brut.get("valeur", "")).startswith("inconnu"):
        if not str(brut.get("source") or "").strip():
            problemes.append(f"{lieu} · taille : dis dans « source » ce que tu as cherché.")
        return "inconnu"
    chiffre = ci.lire_chiffre(brut, "taille", lieu, problemes)
    if chiffre is None:
        return ""
    return ("≈ " if chiffre.estime else "") + mf.nombre(chiffre.valeur)


def lire_demande(fichiers: list[Path], problemes: list[str]) -> list[Douleur]:
    segments: dict[str, Segment] = {}
    douleurs: dict[str, Douleur] = {}
    listes = [(chemin.name, lire_blocs(chemin, ("segments", "douleurs"), problemes)) for chemin in fichiers]
    for fichier, contenu in listes:
        for rang, brut in enumerate(contenu["segments"], 1):
            ident = str(brut.get("id") or "").strip()
            lieu = f"{fichier} · {ident or f'segment n° {rang}'}"
            if not ci.ID_IDEE.fullmatch(ident):
                problemes.append(f"{lieu} : l'identifiant s'écrit en minuscules sans accents, avec des tirets.")
            if ident in segments:
                problemes.append(f"{lieu} : ce segment figure deux fois.")
            taille = lire_taille(brut.get("taille"), lieu, problemes)
            if champs := lire_champs({**brut, "taille": taille or "à corriger"}, CLES_SEGMENT, (), lieu, problemes):
                segments[ident] = Segment(ident, champs["nom"], taille, champs["decide"], champs["joindre"])
    for fichier, contenu in listes:
        for rang, brut in enumerate(contenu["douleurs"], 1):
            ident = str(brut.get("id") or "").strip()
            lieu = f"{fichier} · {ident or f'problème n° {rang}'}"
            if not ID_DOULEUR.fullmatch(ident):
                problemes.append(f"{lieu} : l'identifiant s'écrit D-01.")
            if ident in douleurs:
                problemes.append(f"{lieu} : cet identifiant est déjà pris.")
            champs = lire_champs(brut, CLES_DOULEUR, (), lieu, problemes)
            if champs is None:
                continue
            nature = choisir(champs["nature"], NATURES, f"{lieu} · nature", problemes)
            citer(champs["preuves"], f"{lieu} · preuves", problemes)
            if len(champs["douleur"]) > LONGUEUR_PROBLEME:
                problemes.append(f"{lieu} · douleur : {len(champs['douleur'])} caractères, {LONGUEUR_PROBLEME} au plus. "
                                 "Le reste va dans frequence, cout et aujourd_hui.")
            if champs["segment"] not in segments:
                problemes.append(f"{lieu} · segment : « {champs['segment']} » n'est pas dans la liste des segments.")
                continue
            douleurs[ident] = Douleur(ident, segments[champs["segment"]], champs["douleur"], nature == "constatee")
    if not douleurs and not problemes:
        problemes.append(f"{fichiers[0].name} : aucun problème dans la liste « douleurs » du bloc yaml.")
    return list(douleurs.values())


def lire_offre(fichiers: list[Path], douleurs: list[Douleur], problemes: list[str]) -> None:
    """Range dans chaque problème ce que les solutions en couvrent."""
    solutions: dict[str, Solution] = {}
    par_ident = {douleur.ident: douleur for douleur in douleurs}
    vues: set[tuple[str, str]] = set()
    listes = [(chemin.name, lire_blocs(chemin, ("solutions", "couverture", "angles_morts"), problemes)) for chemin in fichiers]
    for fichier, contenu in listes:
        for rang, brut in enumerate(contenu["solutions"], 1):
            ident = str(brut.get("id") or "").strip()
            lieu = f"{fichier} · {ident or f'solution n° {rang}'}"
            if ident in solutions:
                problemes.append(f"{lieu} : cette solution figure deux fois.")
            champs = lire_champs(brut, CLES_SOLUTION, (), lieu, problemes)
            if champs is None:
                continue
            choisir(champs["type"], TYPES, f"{lieu} · type", problemes)
            citer(champs["source"], f"{lieu} · source", problemes)
            presence = choisir(champs["presence"], PRESENCES, f"{lieu} · presence", problemes)
            solutions[ident] = Solution(ident, champs["nom"], presence or "inconnue")
    for fichier, contenu in listes:
        for rang, brut in enumerate(contenu["couverture"], 1):
            couple = (str(brut.get("douleur") or "").strip(), str(brut.get("solution") or "").strip())
            lieu = f"{fichier} · couverture n° {rang} ({' / '.join(couple)})"
            champs = lire_champs({**brut, "manque": lister(brut.get("manque"))}, CLES_COUVERTURE,
                                 ("manque", "pourquoi", "source"), lieu, problemes)
            if champs is None:
                continue
            if couple in vues:
                problemes.append(f"{lieu} : ce couple figure deux fois.")
            vues.add(couple)
            if couple[0] not in par_ident:
                problemes.append(f"{lieu} : {couple[0]} n'est pas dans la demande.")
            if couple[1] not in solutions:
                problemes.append(f"{lieu} : « {couple[1]} » n'est pas dans la liste des solutions.")
            couvre = choisir(champs["couvre"], COUVERTURES, f"{lieu} · couvre", problemes)
            manques = [choisir(m, MANQUES, f"{lieu} · manque", problemes) for m in champs["manque"].split(",") if m.strip()]
            if couvre is None or couple[0] not in par_ident or couple[1] not in solutions:
                continue
            solution = solutions[couple[1]]
            if couvre != "inconnu":
                citer(champs["source"], f"{lieu} · source", problemes)
                if not champs["pourquoi"]:
                    problemes.append(f"{lieu} · pourquoi : dis ce que tu as lu qui le montre.")
            if couvre == "oui" and manques:
                problemes.append(f"{lieu} : s'il manque quelque chose, la solution couvre « en partie », pas « oui ».")
            if couvre == "oui" and solution.presence in ("pas vendue ici", "inconnue"):
                problemes.append(f"{lieu} : « oui » veut dire qu'un client de la zone peut l'avoir aujourd'hui, or sa "
                                 f"présence est « {PRESENCES[solution.presence]} ». C'est « en partie » avec le manque "
                                 "« pays », ou « inconnu ».")
            if couvre in ("en partie", "non") and not manques:
                problemes.append(f"{lieu} · manque : dis ce qui manque à ce client ({', '.join(MANQUES.values())}).")
            par_ident[couple[0]].couvertures.append(Couverture(solution, couvre, [m for m in manques if m]))
        for rang, brut in enumerate(contenu["angles_morts"], 1):
            lieu = f"{fichier} · angle mort n° {rang}"
            champs = lire_champs(brut, CLES_ANGLE_MORT, (), lieu, problemes)
            if champs is None:
                continue
            if champs["douleur"] not in par_ident:
                problemes.append(f"{lieu} : {champs['douleur']} n'est pas dans la demande.")
                continue
            par_ident[champs["douleur"]].angles_morts.append(champs["quoi"].rstrip("."))
    if not problemes:
        for douleur in douleurs:
            if not douleur.couvertures:
                problemes.append(f"{douleur.ident} : aucune solution n'a été regardée pour ce problème.")


def lister(brut: object) -> object:
    """« manque » s'écrit prix, ou [prix, langue]."""
    return ", ".join(map(str, brut)) if isinstance(brut, list) else brut


def lire_notes(chemin: Path, douleurs: list[Douleur], problemes: list[str]) -> None:
    try:
        donnees = yaml.safe_load(chemin.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as erreur:
        problemes.append(f"{NOTES} est illisible. {erreur}")
        return
    brutes = donnees.get("notes") if isinstance(donnees, dict) else None
    if not isinstance(brutes, dict):
        problemes.append(f"{NOTES} doit contenir « notes: », puis les notes de chaque problème (D-01…).")
        return
    for inconnu in [str(ident) for ident in brutes if str(ident) not in {d.ident for d in douleurs}]:
        problemes.append(f"{NOTES} · {inconnu} : ce problème n'est pas dans la demande.")
    for douleur in douleurs:
        siennes = brutes.get(douleur.ident)
        if not isinstance(siennes, dict):
            problemes.append(f"{NOTES} · {douleur.ident} : il manque ses notes ({', '.join(NOTEES)}).")
            continue
        for critere in NOTEES:
            if critere not in siennes:
                problemes.append(f"{NOTES} · {douleur.ident} · {critere} : cette note manque.")
            elif note := ci.lire_note(siennes[critere], f"{NOTES} · {douleur.ident} · {critere}", problemes):
                douleur.notes[critere] = note
        for critere in siennes:
            if critere in ("place", "manque"):
                problemes.append(f"{NOTES} · {douleur.ident} · {critere} : retire cette note, le script la déduit de l'offre.")
            elif critere not in NOTEES:
                problemes.append(f"{NOTES} · {douleur.ident} · {critere} : critère inconnu. Attendus : {', '.join(NOTEES)}.")
        if not douleur.constatee and "probleme" in douleur.notes and douleur.notes["probleme"].note == 3:
            problemes.append(f"{NOTES} · {douleur.ident} · probleme : un problème déduit ne vaut pas 3, personne ne l'a "
                             "encore décrit. Mets 2 au plus, ou trouve quelqu'un qui le constate.")


def controler_sources(fichiers: list[Path], notes: Path, problemes: list[str]) -> None:
    """Chaque S-… cité dans la carte est défini dans la demande ou dans l'offre, une seule fois."""
    connues: dict[str, tuple[list[str], str]] = {}
    for chemin in fichiers:
        for numero, source, cellules in rs.definitions(chemin.read_text(encoding="utf-8")):
            if len(cellules) != rs.COLONNES:
                problemes.append(f"{chemin.name}:{numero} · {source} : {len(cellules)} colonnes au lieu de {rs.COLONNES}.")
            if source in connues and not rs.meme_source(connues[source][0], cellules):
                problemes.append(f"{chemin.name}:{numero} · {source} désigne déjà une autre source, dans "
                                 f"{connues[source][1]} : renumérote l'une des deux.")
            connues.setdefault(source, (cellules, chemin.name))
    for chemin in [*fichiers, *([notes] if notes.is_file() else [])]:
        absentes: dict[str, int] = {}
        for numero, ligne in enumerate(chemin.read_text(encoding="utf-8").splitlines(), 1):
            for source in ci.ID_CITE.findall(CODE_EN_LIGNE.sub("", ligne)):
                if source not in connues:
                    absentes.setdefault(source, numero)
        for source, numero in absentes.items():
            problemes.append(f"{chemin.name}:{numero} · {source} n'est défini dans aucun tableau de sources de la carte.")


def sources_libres(dossier: Path) -> str:
    """La première centaine de sources que ni une carte ni une fiche n'utilise."""
    racine = dossier.parent.parent if dossier.parent.name == ci.CARTES else dossier
    numeros = [int(source[2:]) for chemin in racine.rglob("*.md")
               for _, source, _ in rs.definitions(chemin.read_text(encoding="utf-8"))]
    debut = (max([0, *numeros]) // 100 + 1) * 100
    return f"S-{debut} à S-{debut + 99}"


# ---------------------------------------------------------------------------
# Restitution
# ---------------------------------------------------------------------------

def intitule(douleur: Douleur) -> str:
    return ci.cellule(f"{douleur.ident} · {douleur.segment.nom}")


def tableau_problemes(douleurs: list[Douleur]) -> str:
    return mf.tableau(["Problème", "Segment", "Ce qui se passe", "Su comment"],
                      [[d.ident, ci.cellule(d.segment.nom), ci.cellule(d.texte), "constaté" if d.constatee else "déduit"]
                       for d in douleurs])


def tableau_offre(douleurs: list[Douleur]) -> str:
    def noms(douleur: Douleur, couvre: str) -> str:
        return ci.cellule(", ".join(
            c.solution.nom + (f" ({PRESENCES[c.solution.presence]})" if couvre == "oui" else "")
            for c in douleur.couvertures if c.couvre == couvre)) or "—"

    return mf.tableau(["Problème", "Le règlent", "En partie", "Ne le règlent pas", "Pas vérifié", "Ce qui manque"],
                      [[intitule(d), noms(d, "oui"), noms(d, "en partie"), noms(d, "non"), noms(d, "inconnu"),
                        d.manques or "—"] for d in douleurs])


def note_du_manque(douleur: Douleur) -> str:
    return "?" if douleur.place is None else str(douleur.place)


def ecrire_carte(douleurs: list[Douleur]) -> str:
    classees = sorted(douleurs, key=lambda d: d.rang)
    segments = list({d.segment.ident: d.segment for d in classees}.values())

    def note(douleur: Douleur, critere: str) -> str:
        n = douleur.notes[critere]
        return f"{n.note}{' ?' if n.confiance == 'faible' else ''}"

    presents = [v for v in VERDICTS if any(d.verdict == v for d in classees)]
    parties = [
        mf.tableau(["Rang", "Segment", "Combien ils sont", "Problème", "Douleur", "Paiement", "Manque", "Accès", "Verdict"],
                   [[str(rang), ci.cellule(d.segment.nom), d.segment.taille, ci.cellule(f"{d.ident} · {d.texte}"),
                     note(d, "probleme"), note(d, "paiement"), note_du_manque(d), note(d, "acces"), d.verdict]
                    for rang, d in enumerate(classees, 1)]),
        "Les notes vont de 0 à 3, et « ? » en signale une peu sûre. Le manque ne se note pas à la main : il se déduit "
        "du tableau de l'offre. Une opportunité vaut ce que vaut son maillon le plus faible.\n\n"
        + "".join(f"- **{verdict}** : {VERDICTS[verdict]}.\n" for verdict in presents),
        "**Pourquoi ces verdicts**\n\n"
        + "".join(f"- **{d.ident}**, {d.verdict} : {d.raisons}.\n" for d in classees),
        "**Ce qui existe déjà**\n\n" + tableau_offre(classees),
        "**Les segments**\n\n"
        + mf.tableau(["Segment", "Qui décide", "Où les joindre"],
                     [[ci.cellule(t) for t in (s.nom, s.decide, s.joindre)] for s in segments]),
    ]
    if "opportunité" not in presents:
        parties.insert(1, "**Aucune opportunité n'est prouvée pour l'instant.** Les verdicts disent ce qu'il manque.\n")
    return "\n".join(parties)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Dresse la carte des opportunités d'un domaine.")
    parser.add_argument("--dossier", default=".", help="dossier de la carte (par défaut : le dossier courant)")
    parser.add_argument("--simulation", action="store_true", help="montre la carte sans rien écrire")
    args = parser.parse_args(argv)

    dossier = Path(args.dossier).expanduser().resolve()
    demandes, offres = sorted(dossier.glob("demande*.md")), sorted(dossier.glob("offre*.md"))
    if not demandes:
        print(f"Erreur : aucun fichier demande*.md dans {dossier}. La carte commence par la recherche de la demande.")
        return 2

    problemes: list[str] = []
    douleurs = lire_demande(demandes, problemes)
    if offres:
        lire_offre(offres, douleurs, problemes)
    if (dossier / NOTES).is_file():
        lire_notes(dossier / NOTES, douleurs, problemes)
    controler_sources([*demandes, *offres], dossier / NOTES, problemes)
    if problemes:
        print(f"À corriger ({len(problemes)}), rien n'a été écrit :")
        for probleme in problemes:
            print(f"- {probleme}")
        return 1

    if not offres:
        print(tableau_problemes(douleurs))
        print(f"La demande est bien formée. Étape suivante : la recherche de l'offre, avec les sources {sources_libres(dossier)}.")
        return 0
    if not (dossier / NOTES).is_file():
        print(tableau_offre(douleurs))
        print("Le manque, déduit de ce tableau : " + ", ".join(f"{d.ident} = {note_du_manque(d)}" for d in douleurs) + ".")
        print(f"L'offre est bien formée. Étape suivante : {NOTES}, avec {', '.join(NOTEES)} pour chaque problème.")
        return 0

    carte = ecrire_carte(douleurs)
    print(carte)
    print(f"Sources libres pour les fiches : à partir de {sources_libres(dossier).split()[0]}.")
    if args.simulation:
        print("Simulation : rien n'a été écrit.")
        return 0
    document, deux_lignes = dossier / CARTE, "\n".join(LIGNES_CARTE)
    if not document.is_file():
        print(f"{CARTE} n'existe pas encore. Écris-le avec ces deux lignes à l'endroit de la carte, puis relance-moi :\n"
              f"{deux_lignes}")
        return 0
    avant = document.read_text(encoding="utf-8")
    if len(ZONE_CARTE.findall(avant)) != 1:
        print(f"{CARTE} n'a pas été modifié : il lui faut ces deux lignes, une seule fois, à l'endroit de la carte :\n"
              f"{deux_lignes}")
        return 1
    apres = ZONE_CARTE.sub(lambda m: f"{m.group(1)}\n\n{carte}\n{m.group(3)}", avant)
    if apres == avant:
        print(f"{CARTE} était déjà à jour.")
        return 0
    document.write_text(apres, encoding="utf-8")
    print(f"{CARTE} est à jour. Relis les phrases autour : elles citent peut-être d'anciens verdicts.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
