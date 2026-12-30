#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Crée ou équipe un projet SaaS avec la structure commune de la base agent-team.

Le script copie le modèle de projet du plugin socle dans le dossier cible et y déclare
la base (.claude/settings.json). Il ne remplace jamais un fichier existant, à deux
exceptions près, toutes deux additives :
  - .claude/settings.json : il y ajoute la déclaration de la base et les plugins à activer ;
  - projet.yaml : il y ajoute les vagues nouvellement activées.

Dans le modèle, un fichier en « .tmpl » perd ce suffixe à la copie (CLAUDE.md.tmpl donne
CLAUDE.md : ainsi Claude Code ne charge pas le modèle comme des instructions dans la base).

Exemples :
  uv run init_projet.py --dossier ~/dev/mon-saas --nom "Mon SaaS" --simulation
  uv run init_projet.py --dossier ~/dev/mon-saas --nom "Mon SaaS"
  uv run init_projet.py --dossier ~/dev/mon-saas --vagues business   # ajouter une vague
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

CATALOGUE = "agent-team"
MANIFESTE = Path(".claude-plugin") / "marketplace.json"
BASE_PAR_DEFAUT = Path.home() / "dev" / "agent_team"
MODELE = Path(__file__).resolve().parents[3] / "templates" / "projet"
STADES = ("idee", "validation", "mvp", "lance", "croissance")
AMBITIONS = ("a-definir", "bootstrap", "levee")


class Erreur(Exception):
    """Problème expliqué à l'utilisateur, sans trace Python."""


def lire_arguments(argv: list[str] | None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Crée ou équipe un projet SaaS pour la base agent-team.")
    p.add_argument("--dossier", required=True, help="dossier du projet (créé s'il n'existe pas)")
    p.add_argument("--nom", help="nom du projet (par défaut : nom du dossier)")
    p.add_argument("--stade", choices=STADES, default="idee")
    p.add_argument("--marche", default="à définir", help="pays ou zone visée")
    p.add_argument("--ambition", choices=AMBITIONS, default="a-definir")
    p.add_argument("--vagues", default="socle,business,produit",
                   help="plugins à activer, séparés par des virgules ; socle est toujours inclus")
    source = p.add_mutually_exclusive_group()
    source.add_argument("--base", help="dossier local de la base agent-team (détecté sinon)")
    source.add_argument("--github", metavar="PROPRIETAIRE/DEPOT",
                        help="déclarer la base par son dépôt GitHub plutôt que par un dossier local")
    p.add_argument("--simulation", action="store_true", help="affiche ce qui serait fait, sans rien écrire")
    return p.parse_args(argv)


def lire_catalogue(base: Path) -> dict:
    try:
        return json.loads((base / MANIFESTE).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        raise Erreur(f"catalogue illisible : {base / MANIFESTE} ({e}).") from e


def est_la_base(dossier: Path) -> bool:
    """Vrai si le dossier contient le catalogue agent-team (et n'est pas une copie en cache)."""
    if not (dossier / MANIFESTE).is_file():
        return False
    if Path.home() / ".claude" in (dossier, *dossier.parents):
        return False
    try:
        return lire_catalogue(dossier).get("name") == CATALOGUE
    except Erreur:
        return False


def trouver_base(explicite: str | None) -> Path:
    if explicite:
        base = Path(explicite).expanduser().resolve()
        if not est_la_base(base):
            raise Erreur(f"{base} ne contient pas le catalogue « {CATALOGUE} » ({MANIFESTE}).")
        return base
    for candidat in (*Path(__file__).resolve().parents, BASE_PAR_DEFAUT):
        if est_la_base(candidat):
            return candidat.resolve()
    raise Erreur(
        f"base agent-team introuvable (cherchée au-dessus de ce script et dans {BASE_PAR_DEFAUT}). "
        "Indique-la avec --base <dossier> ou --github <propriétaire/dépôt>."
    )


def verifier_dossier(dossier: Path, base: Path | None) -> None:
    interdits = {Path("/"), Path.home().resolve()}
    if base is not None:
        interdits |= {base, base.parent}
    if dossier in interdits:
        raise Erreur(f"Refusé : {dossier} ne peut pas accueillir un projet "
                     "(racine, dossier personnel, base, ou dossier qui contient la base).")
    if base is not None and base in dossier.parents:
        raise Erreur(f"Refusé : {dossier} est à l'intérieur de la base. Un projet vit à côté de la base, jamais dedans.")
    if dossier.exists() and not dossier.is_dir():
        raise Erreur(f"{dossier} existe et n'est pas un dossier.")


def remplir(texte: str, table: dict[str, str]) -> str:
    return re.sub(r"\{\{(\w+)\}\}", lambda m: table.get(m.group(1), m.group(0)), texte)


def maj_vagues(texte: str, vagues: list[str]) -> tuple[str, str | None]:
    """Ajoute à projet.yaml les vagues qui n'y sont pas encore : (verbe, nouveau texte ou None)."""
    m = re.search(r"^vagues:[ \t]*\[([^\]\n]*)\](.*)$", texte, flags=re.M)
    if m is None:
        if re.search(r"^vagues:", texte, flags=re.M):
            return "à vérifier", None
        return "complété", texte.rstrip("\n") + f"\nvagues: [{', '.join(vagues)}]\n"
    actuelles = [v.strip() for v in m.group(1).split(",") if v.strip()]
    manquantes = [v for v in vagues if v not in actuelles]
    if not manquantes:
        return "conservé", None
    ligne = f"vagues: [{', '.join(actuelles + manquantes)}]{m.group(2)}"
    return "complété", texte[: m.start()] + ligne + texte[m.end():]


def maj_reglages(chemin: Path, source: dict, vagues: list[str], remarques: list[str]) -> tuple[str, str | None]:
    """Déclare la base et active les plugins dans .claude/settings.json : (verbe, contenu ou None)."""
    if chemin.exists():
        try:
            reglages = json.loads(chemin.read_text(encoding="utf-8") or "{}")
        except json.JSONDecodeError as e:
            raise Erreur(f"{chemin} n'est pas un JSON valide ({e}). Corrige-le puis relance : "
                         "rien n'a été écrit.") from e
        if not isinstance(reglages, dict):
            raise Erreur(f"{chemin} ne contient pas un objet JSON : rien n'a été écrit.")
    else:
        reglages = {}
    avant = json.dumps(reglages, sort_keys=True)

    catalogues = reglages.setdefault("extraKnownMarketplaces", {})
    if CATALOGUE not in catalogues:
        catalogues[CATALOGUE] = {"source": source, "autoUpdate": True}
    elif catalogues[CATALOGUE].get("source") != source:
        actuelle = json.dumps(catalogues[CATALOGUE].get("source"), ensure_ascii=False)
        remarques.append(f"la base est déjà déclarée avec une autre source ({actuelle}) : laissée telle quelle.")

    plugins = reglages.setdefault("enabledPlugins", {})
    for vague in vagues:
        cle = f"{vague}@{CATALOGUE}"
        if cle not in plugins:
            plugins[cle] = True
        elif plugins[cle] is not True:
            remarques.append(f"{cle} est désactivé dans ce projet : laissé tel quel.")

    if json.dumps(reglages, sort_keys=True) == avant:
        return "conservé", None
    return ("complété" if chemin.exists() else "créé"), json.dumps(reglages, ensure_ascii=False, indent=2) + "\n"


def planifier(dossier: Path, tables: dict[str, dict[str, str]], source: dict,
              vagues: list[str], remarques: list[str]) -> list[tuple[str, Path, str | None]]:
    """Liste des actions (verbe, chemin relatif, contenu à écrire ou None), sans rien écrire."""
    actions: list[tuple[str, Path, str | None]] = []
    for fichier in sorted(p for p in MODELE.rglob("*") if p.is_file()):
        relatif = fichier.relative_to(MODELE)
        if relatif.suffix == ".tmpl":
            relatif = relatif.with_suffix("")
        cible = dossier / relatif
        if relatif == Path("projet.yaml") and cible.exists():
            verbe, contenu = maj_vagues(cible.read_text(encoding="utf-8"), vagues)
            if verbe == "à vérifier":
                remarques.append("projet.yaml : la ligne « vagues » a un format inattendu, à mettre à jour à la main.")
            actions.append((verbe, relatif, contenu))
        elif cible.exists():
            actions.append(("conservé", relatif, None))
        else:
            table = tables["yaml"] if relatif.suffix in (".yaml", ".yml") else tables["brut"]
            actions.append(("créé", relatif, remplir(fichier.read_text(encoding="utf-8"), table)))
    reglages = Path(".claude") / "settings.json"
    verbe, contenu = maj_reglages(dossier / reglages, source, vagues, remarques)
    actions.append((verbe, reglages, contenu))
    return actions


def ecrire(dossier: Path, actions: list[tuple[str, Path, str | None]]) -> None:
    for verbe, relatif, contenu in actions:
        if contenu is None:
            continue
        cible = dossier / relatif
        cible.parent.mkdir(parents=True, exist_ok=True)
        # « x » : une création échoue plutôt que d'écraser un fichier apparu entre-temps.
        with cible.open("x" if verbe == "créé" else "w", encoding="utf-8") as f:
            f.write(contenu)


def executer(args: argparse.Namespace) -> int:
    dossier = Path(args.dossier).expanduser().resolve()
    if args.github:
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", args.github):
            raise Erreur("--github attend la forme propriétaire/dépôt.")
        base, source, disponibles = None, {"source": "github", "repo": args.github}, None
        description_base = f"dépôt GitHub {args.github}"
    else:
        base = trouver_base(args.base)
        source = {"source": "directory", "path": str(base)}
        disponibles = [p.get("name") for p in lire_catalogue(base).get("plugins", [])]
        description_base = f"dossier {base}"
    verifier_dossier(dossier, base)

    demandees = list(dict.fromkeys(["socle", *(v.strip() for v in args.vagues.split(",") if v.strip())]))
    vagues = demandees if disponibles is None else [v for v in demandees if v in disponibles]
    absentes = [] if disponibles is None else [v for v in demandees if v not in disponibles]

    nom = args.nom or dossier.name
    brut = {"nom": nom, "date": dt.date.today().isoformat(), "stade": args.stade,
            "marche": args.marche, "ambition": args.ambition, "vagues": ", ".join(vagues)}
    tables = {"brut": brut, "yaml": {**brut, "nom": json.dumps(nom, ensure_ascii=False),
                                     "marche": json.dumps(args.marche, ensure_ascii=False)}}

    remarques: list[str] = []
    existait = dossier.exists()
    actions = planifier(dossier, tables, source, vagues, remarques)

    print(f"Projet : {dossier} ({'dossier existant' if existait else 'nouveau dossier'})")
    print(f"Base   : {CATALOGUE}, {description_base}")
    print(f"Vagues activées : {', '.join(vagues)}")
    if absentes:
        print(f"Pas encore disponibles dans la base : {', '.join(absentes)} "
              "(relancer avec --vagues quand elles existeront)")
    print()
    for verbe, relatif, _ in actions:
        print(f"  {verbe:<10} {relatif}")
    if remarques:
        print("\nRemarques :")
        for remarque in remarques:
            print(f"  - {remarque}")

    if args.simulation:
        print("\nSimulation : rien n'a été écrit.")
    else:
        ecrire(dossier, actions)
    return 0


def main(argv: list[str] | None = None) -> int:
    args = lire_arguments(argv)
    try:
        return executer(args)
    except Erreur as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
