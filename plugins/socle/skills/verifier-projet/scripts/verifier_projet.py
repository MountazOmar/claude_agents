#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6"]
# ///
"""Vérifie la cohérence d'un projet SaaS de la base agent-team.

Contrôle la carte d'identité (projet.yaml), les hypothèses (business/hypotheses.yaml),
le registre des sources (business/sources.md), les identifiants de sources (S-…) et
d'entretiens (E-…) cités dans business/, etudes/, produit/ et livrables/. Ne modifie aucun fichier.

Codes de sortie : 0 sans erreur (il peut rester des avertissements),
1 s'il y a au moins une erreur, 2 si le dossier n'est pas un projet.

Usage : uv run verifier_projet.py [--dossier <dossier du projet>]
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
import unicodedata
from pathlib import Path

import yaml

CHAMPS_PROJET = ("nom", "cree_le", "stade", "marche", "ambition", "vagues")
STADES = ("idee", "validation", "mvp", "lance", "croissance")
AMBITIONS = ("bootstrap", "levee", "a-definir")
CHAMPS_HYPOTHESE = ("valeur", "statut", "confiance", "source", "mis_a_jour")
STATUTS = {"source": "sourcé", "estime": "estimé", "valide": "validé", "decide": "décidé"}
NIVEAUX = ("faible", "moyenne", "forte")
COLONNES_REGISTRE = 7
REGISTRE = "business/sources.md"
HYPOTHESES = "business/hypotheses.yaml"
DOSSIERS_LUS = ("business", "etudes", "produit", "livrables")
EXTENSIONS_LUES = (".md", ".feature")
ENTRETIENS = "etudes/clients/entretiens"

ID_CITE = re.compile(r"\bS-\d{3,}\b")
ENTRETIEN_CITE = re.compile(r"\bE-\d{2,3}\b")
CODE_EN_LIGNE = re.compile(r"`[^`]*`")
ID_VALIDE = re.compile(r"S-\d{3,}")
DATE = re.compile(r"\d{4}(-\d{2}){0,2}")
SEPARATEUR = re.compile(r":?-{3,}:?")
NIVEAU_EN_TETE = re.compile(r"(faible|moyenne|forte)\b")
VIDE = ("", "-", "—", "–")


class Rapport:
    def __init__(self) -> None:
        self.erreurs: list[str] = []
        self.avertissements: list[str] = []

    def erreur(self, lieu: str, message: str) -> None:
        self.erreurs.append(f"{lieu} · {message}")

    def avertissement(self, lieu: str, message: str) -> None:
        self.avertissements.append(f"{lieu} · {message}")


class ChargeurStrict(yaml.SafeLoader):
    """Chargeur YAML qui relève les clés en double, que PyYAML écraserait sans rien dire."""

    def __init__(self, flux: str) -> None:
        super().__init__(flux)
        self.doublons: list[tuple[str, int]] = []

    def construct_mapping(self, node, deep=False):
        vues: set[str] = set()
        for noeud_cle, _ in node.value:
            if isinstance(noeud_cle, yaml.ScalarNode):
                if noeud_cle.value in vues:
                    self.doublons.append((noeud_cle.value, noeud_cle.start_mark.line + 1))
                vues.add(noeud_cle.value)
        return super().construct_mapping(node, deep=deep)


def charger_yaml(texte: str):
    chargeur = ChargeurStrict(texte)
    try:
        return chargeur.get_single_data(), chargeur.doublons
    finally:
        chargeur.dispose()


def decrire_erreur_yaml(erreur: yaml.YAMLError) -> str:
    marque = getattr(erreur, "problem_mark", None)
    probleme = getattr(erreur, "problem", None) or str(erreur)
    return f"ligne {marque.line + 1} : {probleme}" if marque else probleme


def normaliser(texte: object) -> str:
    """Minuscules, sans accents ni espaces autour : « Sourcé » devient « source »."""
    decompose = unicodedata.normalize("NFD", str(texte))
    return "".join(c for c in decompose if unicodedata.category(c) != "Mn").strip().lower()


def vide(valeur: object) -> bool:
    return valeur is None or (isinstance(valeur, str) and valeur.strip() in VIDE)


def compter(nombre: int, mot: str) -> str:
    return f"{nombre} {mot}{'s' if nombre > 1 else ''}"


def lire(chemin: Path) -> str:
    return chemin.read_text(encoding="utf-8", errors="replace")


def trouver_projet(depart: Path) -> Path | None:
    for dossier in (depart, *depart.parents):
        if (dossier / "projet.yaml").is_file():
            return dossier
    return None


def cellules_de_tableau(ligne: str) -> list[str] | None:
    """Les cellules d'une ligne de tableau Markdown, ou None si ce n'en est pas une."""
    brut = ligne.strip()
    if not brut.startswith("|"):
        return None
    brut = brut[1:]
    if brut.endswith("|") and not brut.endswith("\\|"):
        brut = brut[:-1]
    return [c.strip() for c in re.split(r"(?<!\\)\|", brut)]


def est_entete_ou_separateur(cellules: list[str]) -> bool:
    if normaliser(cellules[0]) == "id":
        return True
    return all(not c or SEPARATEUR.fullmatch(c) for c in cellules)


def identifiant(cellule: str) -> str:
    return cellule.strip("`* ")


def verifier_fiche(racine: Path, rapport: Rapport) -> dict:
    lieu = "projet.yaml"
    try:
        fiche, doublons = charger_yaml(lire(racine / lieu))
    except yaml.YAMLError as erreur:
        rapport.erreur(lieu, f"illisible, {decrire_erreur_yaml(erreur)}.")
        return {}
    if not isinstance(fiche, dict):
        rapport.erreur(lieu, "doit contenir des champs « clé: valeur » (nom, stade, marche…).")
        return {}
    for cle, ligne in doublons:
        rapport.erreur(f"{lieu}:{ligne}", f"champ « {cle} » en double.")
    manquants = [champ for champ in CHAMPS_PROJET if vide(fiche.get(champ))]
    if manquants:
        rapport.erreur(lieu, f"champ(s) manquant(s) : {', '.join(manquants)}.")
    for champ, permis in (("stade", STADES), ("ambition", AMBITIONS)):
        valeur = fiche.get(champ)
        if not vide(valeur) and normaliser(valeur) not in permis:
            rapport.avertissement(lieu, f"{champ} « {valeur} » inattendu (attendu : {' | '.join(permis)}).")
    if not vide(fiche.get("vagues")) and not isinstance(fiche["vagues"], list):
        rapport.erreur(lieu, "« vagues » doit être une liste, par exemple [socle, business].")
    return fiche


def lire_registre(racine: Path, rapport: Rapport) -> dict[str, int]:
    """Les identifiants du registre des sources, avec leur numéro de ligne."""
    chemin = racine / REGISTRE
    if not chemin.is_file():
        rapport.erreur(REGISTRE, "fichier manquant : c'est le registre de toutes les sources du projet.")
        return {}
    ids: dict[str, int] = {}
    for numero, ligne in enumerate(lire(chemin).splitlines(), 1):
        cellules = cellules_de_tableau(ligne)
        if cellules is None or est_entete_ou_separateur(cellules):
            continue
        ici = f"{REGISTRE}:{numero}"
        ident = identifiant(cellules[0])
        if not ID_VALIDE.fullmatch(ident):
            rapport.erreur(ici, f"identifiant « {cellules[0]} » mal formé (attendu : S- suivi d'au moins trois chiffres, comme S-001).")
            continue
        if ident in ids:
            rapport.erreur(ici, f"{ident} est déjà l'identifiant de la ligne {ids[ident]} : chaque source a le sien.")
            continue
        ids[ident] = numero
        if len(cellules) != COLONNES_REGISTRE:
            rapport.avertissement(ici, f"{ident} : {len(cellules)} colonnes au lieu de {COLONNES_REGISTRE}.")
            continue
        _, titre, lien, _, consultee, fiabilite, _ = cellules
        if titre in VIDE:
            rapport.avertissement(ici, f"{ident} : pas de titre.")
        if lien in VIDE:
            rapport.avertissement(ici, f"{ident} : pas de lien.")
        elif " " in lien:
            rapport.avertissement(ici, f"{ident} : lien avec des espaces, qui ne sera pas cliquable : remplace-les par %20.")
        if not DATE.fullmatch(consultee):
            rapport.avertissement(ici, f"{ident} : date de consultation « {consultee} » inattendue (AAAA-MM-JJ).")
        if not NIVEAU_EN_TETE.match(normaliser(fiabilite)):
            rapport.avertissement(ici, f"{ident} : fiabilité « {fiabilite} » inattendue (faible, moyenne ou forte).")
    return ids


def verifier_hypotheses(racine: Path, registre: dict[str, int], citations: dict[str, int], rapport: Rapport) -> int:
    """Contrôle chaque hypothèse et note les sources qu'elle cite. Renvoie le nombre d'hypothèses."""
    chemin = racine / HYPOTHESES
    if not chemin.is_file():
        rapport.erreur(HYPOTHESES, "fichier manquant : c'est la source de vérité de tous les calculs.")
        return 0
    try:
        donnees, doublons = charger_yaml(lire(chemin))
    except yaml.YAMLError as erreur:
        rapport.erreur(HYPOTHESES, f"illisible, {decrire_erreur_yaml(erreur)}.")
        return 0
    for cle, ligne in doublons:
        rapport.erreur(f"{HYPOTHESES}:{ligne}", f"« {cle} » en double : la seconde entrée écrase la première.")
    if donnees is None:
        return 0
    if not isinstance(donnees, dict):
        rapport.erreur(HYPOTHESES, "doit contenir une entrée « nom_de_l_hypothese: » par hypothèse.")
        return 0
    for nom, hypothese in donnees.items():
        ici = f"{HYPOTHESES} · {nom}"
        if not isinstance(hypothese, dict):
            rapport.erreur(ici, f"doit contenir les champs {', '.join(CHAMPS_HYPOTHESE)}.")
            continue
        manquants = [champ for champ in CHAMPS_HYPOTHESE if vide(hypothese.get(champ))]
        if manquants:
            rapport.erreur(ici, f"champ(s) manquant(s) : {', '.join(manquants)}.")
        statut = hypothese.get("statut")
        if not vide(statut) and normaliser(statut) not in STATUTS:
            rapport.erreur(ici, f"statut « {statut} » inconnu (sourcé, estimé, validé ou décidé).")
        confiance = hypothese.get("confiance")
        if not vide(confiance) and normaliser(confiance) not in NIVEAUX:
            rapport.erreur(ici, f"confiance « {confiance} » inconnue (faible, moyenne ou forte).")
        source = hypothese.get("source")
        if not vide(statut) and normaliser(statut) == "source" and not vide(source) and not ID_CITE.search(str(source)):
            rapport.erreur(ici, "statut « sourcé » mais aucun identifiant S-… dans « source » : cite la source du registre, ou passe le statut à « estimé ».")
        date = hypothese.get("mis_a_jour")
        if not vide(date) and not isinstance(date, dt.date) and not DATE.fullmatch(str(date).strip()):
            rapport.avertissement(ici, f"date « {date} » inattendue (AAAA-MM-JJ).")
        valeur = hypothese.get("valeur")
        if not vide(valeur) and (isinstance(valeur, bool) or not isinstance(valeur, (int, float))):
            rapport.avertissement(ici, f"valeur « {valeur} » non numérique : un calcul ne pourra pas la reprendre telle quelle.")
        if vide(hypothese.get("unite")):
            rapport.avertissement(ici, "pas d'unité.")
        if (not vide(statut) and normaliser(statut) == "valide"
                and not ID_CITE.search(str(source)) and not ENTRETIEN_CITE.search(str(source))):
            rapport.avertissement(ici, "statut « validé » sans entretien (E-…) ni source (S-…) cité dans « source ».")
        texte = " ".join(str(v) for v in hypothese.values() if v is not None)
        verifier_entretiens(racine, ici, texte, rapport)
        for ident in dict.fromkeys(ID_CITE.findall(texte)):
            citations[ident] = citations.get(ident, 0) + 1
            if ident not in registre:
                rapport.erreur(ici, f"{ident} est citée mais absente de {REGISTRE}.")
    return len(donnees)


def entretien_existe(racine: Path, ident: str) -> bool:
    return any((racine / ENTRETIENS).glob(f"{ident}*.md"))


def message_entretien(ident: str) -> str:
    return f"l'entretien {ident} est cité mais {ENTRETIENS}/ n'a pas de fichier {ident}*.md."


def verifier_entretiens(racine: Path, lieu: str, texte: str, rapport: Rapport) -> None:
    """Chaque entretien cité (E-07) doit avoir son fichier de notes (etudes/clients/entretiens/E-07*.md)."""
    for ident in dict.fromkeys(ENTRETIEN_CITE.findall(texte)):
        if not entretien_existe(racine, ident):
            rapport.erreur(lieu, message_entretien(ident))


def fichiers_a_lire(racine: Path) -> list[Path]:
    registre = racine / REGISTRE
    fichiers: list[Path] = []
    for nom in DOSSIERS_LUS:
        dossier = racine / nom
        if dossier.is_dir():
            fichiers += sorted(p for p in dossier.rglob("*") if p.suffix in EXTENSIONS_LUES and p.is_file() and p != registre)
    return fichiers


def verifier_citations(racine: Path, registre: dict[str, int], citations: dict[str, int], rapport: Rapport) -> int:
    """Contrôle les identifiants cités dans les documents et les règles. Renvoie le nombre de fichiers lus."""
    fichiers = fichiers_a_lire(racine)
    for fichier in fichiers:
        relatif = fichier.relative_to(racine).as_posix()
        absentes: dict[str, list[int]] = {}
        definitions_absentes: dict[str, int] = {}
        entretiens_absents: dict[str, int] = {}
        for numero, ligne in enumerate(lire(fichier).splitlines(), 1):
            # Un identifiant entre accents graves est un exemple de nommage (`E-01.md`), ou l'objet
            # d'une remarque (« `S-999` n'est pas au registre »), pas une citation.
            for ident in ENTRETIEN_CITE.findall(CODE_EN_LIGNE.sub("", ligne)):
                if not entretien_existe(racine, ident):
                    entretiens_absents.setdefault(ident, numero)
            cellules = cellules_de_tableau(ligne)
            if cellules and ID_VALIDE.fullmatch(identifiant(cellules[0])):
                # Ligne d'un tableau de sources : elle définit la source, sans la citer.
                ident = identifiant(cellules[0])
                if ident not in registre:
                    definitions_absentes.setdefault(ident, numero)
                texte = " ".join(cellules[1:])
            else:
                texte = ligne
            for ident in ID_CITE.findall(CODE_EN_LIGNE.sub("", texte)):
                citations[ident] = citations.get(ident, 0) + 1
                if ident not in registre:
                    absentes.setdefault(ident, []).append(numero)
        for ident, numero in entretiens_absents.items():
            rapport.erreur(f"{relatif}:{numero}", message_entretien(ident))
        for ident, numero in definitions_absentes.items():
            rapport.erreur(f"{relatif}:{numero}", f"{ident} figure dans le tableau des sources de ce fichier mais pas dans {REGISTRE} : recopie sa ligne dans le registre.")
        for ident, numeros in absentes.items():
            if ident in definitions_absentes:
                continue
            fois = f" ({len(numeros)} fois)" if len(numeros) > 1 else ""
            rapport.erreur(f"{relatif}:{numeros[0]}", f"{ident} est citée{fois} mais absente de {REGISTRE}.")
    return len(fichiers)


def signaler_sources_non_citees(registre: dict[str, int], citations: dict[str, int], rapport: Rapport) -> None:
    jamais = [ident for ident in registre if ident not in citations]
    if jamais:
        rapport.avertissement(
            REGISTRE,
            f"{compter(len(jamais), 'source')} citée(s) nulle part (hypothèses, études, produit, livrables) : {', '.join(jamais)}.",
        )


def controler(racine: Path) -> tuple[Rapport, dict, tuple[int, int, int]]:
    """Tous les contrôles : le rapport, la carte d'identité, et le nombre d'hypothèses, de sources et de fichiers."""
    rapport = Rapport()
    fiche = verifier_fiche(racine, rapport)
    for annexe in ("business/contexte.md", "business/decisions.md"):
        if not (racine / annexe).is_file():
            rapport.avertissement(annexe, "fichier manquant.")
    registre = lire_registre(racine, rapport)
    citations: dict[str, int] = {}
    nb_hypotheses = verifier_hypotheses(racine, registre, citations, rapport)
    nb_fichiers = verifier_citations(racine, registre, citations, rapport)
    signaler_sources_non_citees(registre, citations, rapport)
    return rapport, fiche, (nb_hypotheses, len(registre), nb_fichiers)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Vérifie la cohérence d'un projet SaaS de la base agent-team.")
    parser.add_argument("--dossier", default=".", help="dossier du projet, ou l'un de ses sous-dossiers (par défaut : le dossier courant)")
    args = parser.parse_args(argv)

    depart = Path(args.dossier).expanduser().resolve()
    racine = trouver_projet(depart)
    if racine is None:
        print(f"Erreur : pas de projet.yaml dans {depart} ni au-dessus. Ce dossier n'est pas un projet "
              "de la base agent-team : crée-le ou équipe-le avec /socle:nouveau-projet.")
        return 2

    rapport, fiche, (nb_hypotheses, nb_sources, nb_fichiers) = controler(racine)

    print(f"Projet : {fiche.get('nom', '?')} ({racine})")
    print(f"Lu : {compter(nb_hypotheses, 'hypothèse')}, {compter(nb_sources, 'source')}, "
          f"{compter(nb_fichiers, 'document')}.")
    for titre, lignes in (("Erreurs", rapport.erreurs), ("Avertissements", rapport.avertissements)):
        if lignes:
            print(f"\n{titre} ({len(lignes)})")
            for ligne in lignes:
                print(f"- {ligne}")
    print(f"\nBilan : {compter(len(rapport.erreurs), 'erreur')}, "
          f"{compter(len(rapport.avertissements), 'avertissement')}.")
    return 1 if rapport.erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
