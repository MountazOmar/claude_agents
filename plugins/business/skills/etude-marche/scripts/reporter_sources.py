#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Reporte dans business/sources.md les sources définies dans des fichiers d'étude.

Une source est définie par une ligne de tableau dont la première cellule est son
identifiant (S-101…), comme dans la section « Sources » d'un volet d'étude.
Le script ajoute à la fin du tableau du registre les lignes dont l'identifiant
n'y figure pas encore. Il ne modifie ni ne retire aucune ligne existante.

Une source déjà présente sous le même identifiant (même titre ou même lien) garde la
version du registre, qui a pu être corrigée depuis. Si un identifiant est déjà pris par
une autre source, ou si une ligne n'a pas sept colonnes, le script n'écrit rien et liste
les problèmes à régler. Les espaces des liens sont encodés (%20) pour que les liens
restent cliquables.

Codes de sortie : 0 si tout va bien, 1 en cas de problème (rien n'est écrit),
2 si le dossier n'est pas un projet ou si le registre n'a pas de tableau.

Usage : uv run reporter_sources.py [--dossier <projet>] [--seulement S-101,S-104] [--simulation] <fichier> [<fichier>…]
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote

REGISTRE = "business/sources.md"
COLONNES = 7
ID_VALIDE = re.compile(r"S-\d{3,}")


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


def definitions(texte: str) -> list[tuple[int, str, list[str]]]:
    """Les lignes qui définissent une source : (numéro de ligne, identifiant, cellules)."""
    trouvees = []
    for numero, ligne in enumerate(texte.splitlines(), 1):
        cellules = cellules_de_tableau(ligne)
        if cellules and ID_VALIDE.fullmatch(cellules[0].strip("`* ")):
            trouvees.append((numero, cellules[0].strip("`* "), cellules))
    return trouvees


def normaliser(cellules: list[str]) -> list[str]:
    """Encode les espaces du lien (3e colonne), qui casseraient le lien en Markdown."""
    return [*cellules[:2], cellules[2].replace(" ", "%20"), *cellules[3:]]


def meme_source(a: list[str], b: list[str]) -> bool:
    """Deux lignes décrivent la même source si elles ont le même titre ou le même lien."""
    return a[1] == b[1] or (bool(a[2]) and unquote(a[2]) == unquote(b[2]))


def ligne_normalisee(ident: str, cellules: list[str]) -> str:
    return "| " + " | ".join([ident, *cellules[1:]]) + " |"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Reporte dans le registre du projet les sources définies dans des fichiers d'étude.")
    parser.add_argument("fichiers", nargs="+", help="fichiers d'étude dont reporter les sources")
    parser.add_argument("--dossier", default=".", help="dossier du projet, ou l'un de ses sous-dossiers (par défaut : le dossier courant)")
    parser.add_argument("--seulement", metavar="S-…,S-…", help="ne reporte que ces sources (par défaut : toutes)")
    parser.add_argument("--simulation", action="store_true", help="montre ce qui serait ajouté, sans rien écrire")
    args = parser.parse_args(argv)

    racine = trouver_projet(Path(args.dossier).expanduser().resolve())
    if racine is None:
        print("Erreur : pas de projet.yaml dans ce dossier ni au-dessus. Lance le script depuis un projet "
              "de la base agent-team, ou indique-le avec --dossier.")
        return 2
    registre = racine / REGISTRE
    if not registre.is_file():
        print(f"Erreur : {REGISTRE} est introuvable dans {racine}.")
        return 2
    texte_registre = registre.read_text(encoding="utf-8")
    lignes_registre = texte_registre.splitlines()
    derniere_ligne_de_tableau = max((i for i, l in enumerate(lignes_registre) if cellules_de_tableau(l)), default=None)
    if derniere_ligne_de_tableau is None:
        print(f"Erreur : {REGISTRE} n'a pas de tableau où ajouter les sources.")
        return 2

    connues = {ident: (cellules, numero) for numero, ident, cellules in definitions(texte_registre)}
    nouvelles: dict[str, tuple[list[str], str]] = {}
    deja_presentes: list[str] = []
    conservees: list[str] = []
    problemes: list[str] = []
    voulues = {ident.strip() for ident in args.seulement.split(",") if ident.strip()} if args.seulement else None
    trouvees: set[str] = set()
    for nom in args.fichiers:
        fichier = Path(nom).expanduser()
        if not fichier.is_absolute():
            fichier = (Path.cwd() / fichier) if fichier.exists() else (racine / fichier)
        if not fichier.is_file():
            problemes.append(f"{nom} : fichier introuvable.")
            continue
        lieu_fichier = fichier.resolve().relative_to(racine).as_posix() if fichier.resolve().is_relative_to(racine) else str(fichier)
        for numero, ident, cellules in definitions(fichier.read_text(encoding="utf-8")):
            if voulues is not None and ident not in voulues:
                continue
            trouvees.add(ident)
            lieu = f"{lieu_fichier}:{numero}"
            if len(cellules) != COLONNES:
                problemes.append(f"{lieu} · {ident} : {len(cellules)} colonnes au lieu de {COLONNES}.")
                continue
            cellules = normaliser(cellules)
            if ident in connues:
                cellules_registre, ligne_registre = connues[ident]
                if normaliser(cellules_registre)[1:] == cellules[1:]:
                    deja_presentes.append(ident)
                elif meme_source(cellules_registre, cellules):
                    conservees.append(ident)
                else:
                    problemes.append(f"{lieu} · {ident} désigne déjà une autre source dans le registre "
                                     f"(ligne {ligne_registre}) : renumérote cette source dans l'étude.")
                continue
            if ident in nouvelles:
                cellules_avant, lieu_avant = nouvelles[ident]
                if cellules_avant[1:] != cellules[1:] and not meme_source(cellules_avant, cellules):
                    problemes.append(f"{lieu} · {ident} désigne aussi une autre source en {lieu_avant} : "
                                     "renumérote l'une des deux.")
                continue
            nouvelles[ident] = (cellules, lieu)

    for ident in sorted((voulues or set()) - trouvees):
        problemes.append(f"{ident} n'est défini dans aucun de ces fichiers.")

    print(f"Registre : {registre}")
    if problemes:
        print(f"\nProblèmes ({len(problemes)}) : rien n'a été écrit.")
        for probleme in problemes:
            print(f"- {probleme}")
        return 1

    if nouvelles and not args.simulation:
        ajout = [ligne_normalisee(ident, cellules) for ident, (cellules, _) in nouvelles.items()]
        lignes = lignes_registre[: derniere_ligne_de_tableau + 1] + ajout + lignes_registre[derniere_ligne_de_tableau + 1:]
        registre.write_text("\n".join(lignes) + "\n", encoding="utf-8")

    titre = "Sources à ajouter" if args.simulation else "Sources ajoutées"
    print(f"{titre} : {len(nouvelles)}" + (f" ({', '.join(nouvelles)})" if nouvelles else ""))
    print(f"Déjà présentes à l'identique : {len(deja_presentes)}")
    if conservees:
        print(f"Déjà présentes, version du registre conservée : {len(conservees)} ({', '.join(conservees)})")
    if args.simulation:
        print("\nSimulation : rien n'a été écrit.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
