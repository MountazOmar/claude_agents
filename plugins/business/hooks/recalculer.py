#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6"]
# ///
"""Recalcul automatique, à la fin de chaque réponse de Claude dans un projet SaaS.

Si une hypothèse ou le modèle a changé, régénère etudes/finance/previsionnel.md et .csv, puis les livrables
assemblés depuis un gabarit. Ces fichiers sont toujours produits par un script : le hook ne crée aucun fichier
nouveau et ne remplace jamais un livrable modifié à la main. Il signale aussi ce qui empêche le calcul, et les
chiffres sans origine dans les livrables, quand ces problèmes sont apparus pendant la session.

Lancé par hooks.json : recalculer.py <debut|fin> <projet>, avec l'événement en JSON sur l'entrée standard.
« debut » ne recalcule rien : il retient les problèmes déjà présents.
"""

from __future__ import annotations

import contextlib
import datetime as dt
import io
import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/business-plan/scripts"))
import assembler as ass  # noqa: E402
from assembler import mf  # noqa: E402

NOM = "calculs"
MONTRES = 10
JOURS_GARDES = 30
SCENARIOS_MONTRES = 4
ESSENTIELS = ("Clients au mois", "Chiffre d'affaires du mois", "Résultat cumulé", "Équilibre mensuel", "Besoin de financement")


def lancer(commande, *arguments: str) -> None:
    """Exécute un script voisin sans rien afficher. Son échec remonte avec son message."""
    affichage = io.StringIO()
    with contextlib.redirect_stdout(affichage):
        code = commande(list(arguments))
    if code:
        raise mf.ErreurModele(affichage.getvalue().strip())


def indicateurs_cles(markdown: str) -> dict[str, dict[str, str]]:
    """Le tableau « Indicateurs clés » d'un prévisionnel, réduit à l'essentiel : scénario → indicateur → valeur."""
    section = markdown.partition("## Indicateurs clés")[2].partition("\n## ")[0]
    lignes = [[c.strip() for c in ligne.strip().strip("|").split("|")]
              for ligne in section.splitlines() if ligne.startswith("|")]
    if not lignes:
        return {}
    return {scenario: {ligne[0]: ligne[colonne] for ligne in lignes[1:] if ligne[0].startswith(ESSENTIELS)}
            for colonne, scenario in enumerate(lignes[0][1:], 1)}


def recalculer(racine: Path) -> list[str]:
    """Régénère le prévisionnel, et renvoie ce qui a changé, une ligne par scénario."""
    chemin = racine / mf.SORTIE_MD
    avant = indicateurs_cles(chemin.read_text(encoding="utf-8"))
    lancer(mf.main, "--dossier", str(racine))
    changements = []
    for scenario, valeurs in indicateurs_cles(chemin.read_text(encoding="utf-8")).items():
        anciennes = avant.get(scenario, {})
        ecarts = [f"{nom} : {anciennes.get(nom, 'absent')} → {v}" for nom, v in valeurs.items() if anciennes.get(nom) != v]
        if ecarts:
            changements.append(f"**{scenario}** · " + " ; ".join(ecarts))
    return changements


def controler_livrables(racine: Path, donnees: ass.Donnees) -> tuple[list[str], list[str]]:
    """Les gabarits dont le livrable est périmé, et les problèmes trouvés dans les livrables."""
    perimes, problemes = [], []
    gabarits = {g.name: g for g in sorted((racine / ass.GABARITS).glob("*.md"))}
    for livrable in sorted((racine / ass.LIVRABLES).glob("*.md")):
        relatif = f"{ass.LIVRABLES}/{livrable.name}"
        gabarit = gabarits.get(livrable.name)
        if gabarit is None:
            problemes += [f"{relatif}:{n} · chiffre sans origine : {quoi}"
                          for n, quoi in ass.chiffres_sans_origine(livrable.read_text(encoding="utf-8"))]
            continue
        texte, nom = gabarit.read_text(encoding="utf-8"), f"{ass.GABARITS}/{gabarit.name}"
        etat, actuel, jour = ass.lire_livrable(livrable)
        corps, erreurs = ass.assembler(texte, donnees, nom, racine, jour or dt.date.today())
        problemes += erreurs
        problemes += [f"{nom}:{n} · chiffre sans origine : {quoi}" for n, quoi in ass.chiffres_sans_origine(texte)]
        if etat == "modifié":
            problemes.append(f"{relatif} · modifié à la main, il ne sera plus mis à jour : reporte ces changements dans {nom}.")
        elif not erreurs and corps != actuel:
            perimes.append(gabarit.name)
    return perimes, problemes


def executer(racine: Path, entree: dict, debut: bool) -> None:
    if not (racine / mf.MODELE).is_file() and not any((racine / ass.LIVRABLES).glob("*.md")):
        return
    refaits: list[str] = []
    changements: list[str] = []
    try:
        donnees = ass.lire_donnees(racine)
        perimes, problemes = controler_livrables(racine, donnees)
        if not debut:
            if ass.previsionnel_perime(racine, donnees):
                changements = recalculer(racine)
                refaits.append(mf.SORTIE_MD)
            if perimes:
                lancer(ass.main, "--dossier", str(racine), *perimes)
                refaits += [f"{ass.LIVRABLES}/{nom}" for nom in perimes]
    except mf.ErreurModele as erreur:
        problemes = [f"calcul impossible · {erreur}"]
    apparus = nouveaux(str(entree.get("session_id", "")), problemes, debut)
    if debut or not (refaits or apparus):
        return

    claude, fondateur = [], []
    if refaits:
        chiffres = "\n".join(f"- {c}" for c in changements[:SCENARIOS_MONTRES])
        if len(changements) > SCENARIOS_MONTRES:
            chiffres += f"\n- et {len(changements) - SCENARIOS_MONTRES} autre(s) scénario(s), dans {mf.SORTIE_MD}"
        fait = f"Recalculé, car une hypothèse, le modèle ou un gabarit a changé : {', '.join(refaits)}."
        fondateur.append(fait + (f"\n{chiffres}" if chiffres else ""))
        claude.append(fondateur[-1] + "\nDis au fondateur en une ou deux phrases ce que ça change pour lui. Les textes écrits "
                      "à la main qui citent ces chiffres (etudes/finance/synthese.md, etudes/gtm/…) n'ont pas été "
                      "touchés : nomme ceux qui sont périmés, et propose de les mettre à jour.")
    if apparus:
        liste = en_liste(apparus)
        fondateur.append(f"À corriger dans les calculs ou les livrables :\n{liste}")
        claude.append(f"Contrôle automatique des calculs et des livrables, problèmes apparus depuis le dernier contrôle :\n{liste}\n"
                      "Corrige ce qui vient de tes modifications. N'invente jamais l'origine d'un chiffre. Si le problème "
                      "vient d'une modification du fondateur, explique-le et demande avant d'y toucher.")
    repondre(entree, "\n\n".join(claude), "\n\n".join(fondateur))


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
