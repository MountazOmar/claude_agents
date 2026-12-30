#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6"]
# ///
"""Contrôle automatique des sources, à la fin de chaque réponse de Claude dans un projet SaaS.

Refait les contrôles de /socle:verifier-projet et ne signale que les erreurs apparues pendant la session :
une hypothèse sans source, une source citée mais absente du registre… Ne modifie aucun fichier du projet.

Lancé par hooks.json : controler_sources.py <debut|fin> <projet>, avec l'événement en JSON sur l'entrée standard.
« debut » retient les erreurs déjà présentes, pour ne pas les reprocher à la session.
"""

from __future__ import annotations

import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/verifier-projet/scripts"))
import verifier_projet as vp  # noqa: E402

NOM = "sources"
MONTRES = 10
JOURS_GARDES = 30


def executer(racine: Path, entree: dict, debut: bool) -> None:
    rapport, _, _ = vp.controler(racine)
    apparus = nouveaux(str(entree.get("session_id", "")), rapport.erreurs, debut)
    if not apparus:
        return
    liste = en_liste(apparus)
    repondre(entree,
             f"Contrôle automatique des sources : {vp.compter(len(apparus), 'erreur')} depuis le dernier contrôle.\n{liste}\n"
             "Corrige ce qui vient de tes modifications. N'invente jamais une source : si tu n'en as pas, le chiffre "
             "devient « estimé », avec sa justification. Si l'erreur vient d'une modification du fondateur, explique-la "
             "et demande avant d'y toucher.",
             f"Sources à corriger :\n{liste}")


def fichier_memoire(session: str) -> Path:
    base = os.environ.get("CLAUDE_PLUGIN_DATA") or Path(tempfile.gettempdir()) / f"agent-team-{os.getuid()}"
    return Path(base) / "controles" / f"{NOM}-{re.sub(r'[^A-Za-z0-9-]', '', session) or 'sans-session'}.json"


def cle(message: str) -> str:
    """Le problème sans ses numéros de ligne : une ligne ajoutée au-dessus n'en fait pas un nouveau."""
    return re.sub(r":\d+(?= [·:])", "", message)


def nouveaux(session: str, problemes: list[str], debut: bool) -> list[str]:
    """Les problèmes apparus depuis le dernier contrôle. Ceux qui étaient là avant la session restent silencieux."""
    memoire = fichier_memoire(session)
    connus = set(json.loads(memoire.read_text(encoding="utf-8"))) if memoire.is_file() else None
    if debut and connus is not None:  # reprise ou compactage : la session a déjà son point de départ
        return []
    memoire.parent.mkdir(parents=True, exist_ok=True)
    memoire.write_text(json.dumps(sorted({cle(p) for p in problemes}), ensure_ascii=False), encoding="utf-8")
    for ancien in memoire.parent.glob(f"{NOM}-*.json"):
        if time.time() - ancien.stat().st_mtime > JOURS_GARDES * 86400:
            ancien.unlink(missing_ok=True)
    return [] if connus is None else [p for p in problemes if cle(p) not in connus]


def en_liste(problemes: list[str]) -> str:
    reste = len(problemes) - MONTRES
    return "\n".join(f"- {p}" for p in problemes[:MONTRES]) + (f"\n- et {reste} autre(s)" if reste > 0 else "")


def repondre(entree: dict, pour_claude: str, pour_le_fondateur: str) -> None:
    """Claude reprend la main une seule fois par tour ; ensuite, le message va seulement au fondateur."""
    sortie = {"systemMessage": pour_le_fondateur}
    if not entree.get("stop_hook_active"):
        sortie |= {"decision": "block", "reason": pour_claude}
    print(json.dumps(sortie, ensure_ascii=False))


def main() -> int:
    debut, racine = sys.argv[1] == "debut", Path(sys.argv[2])
    try:
        entree = json.load(sys.stdin)
    except json.JSONDecodeError:
        entree = {}
    if not debut and entree.get("background_tasks"):
        return 0  # un agent écrit peut-être encore : le contrôle attend la fin du tour suivant
    try:
        executer(racine, entree, debut)
    except Exception as erreur:  # un contrôle en panne ne doit jamais bloquer une session
        if not debut:
            print(json.dumps({"systemMessage": f"Contrôle automatique « {NOM} » impossible : {erreur}"}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
