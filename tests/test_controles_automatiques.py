"""Tests des contrôles automatiques de fin de réponse (hooks des plugins socle et business).

Ils passent par lancer.sh, comme dans Claude Code, avec l'événement en JSON sur l'entrée standard.
Lancement, depuis la racine de la base : uv run --with pytest pytest -q tests
"""

import json
import os
import re
import subprocess
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[1]
SCRIPTS = {"socle": "controler_sources.py", "business": "recalculer.py"}
SKILLS = RACINE / "plugins/business/skills"

FICHE = """nom: "Agenda Pro"
cree_le: 2026-12-01
stade: idee
marche: "Belgique"
ambition: bootstrap
vagues: [socle, business]
"""
SOURCES = """# Registre des sources

| ID | Titre | Lien | Publiée le | Consultée le | Fiabilité | Utilisée pour |
|---|---|---|---|---|---|---|
| S-001 | Statistiques | https://exemple.org/s | 2026-03 | 2026-12-01 | forte | prix |
"""
MODELE = """devise: EUR
horizon_mois: 12
tresorerie_depart: budget_depart
clients:
  nouveaux_par_mois: nouveaux
  churn_mensuel: 0
revenus:
  - nom: Abonnements
    par_client_par_mois: prix_mensuel
couts:
  - nom: Hébergement
    mensuel: cout_fixe
"""


def hypothese(nom, valeur, source="S-001"):
    return (f"{nom}:\n  valeur: {valeur}\n  unite: test\n  statut: sourcé\n  confiance: faible\n"
            f"  source: \"{source}\"\n  mis_a_jour: 2026-12-01\n")


HYPOTHESES = "".join(hypothese(n, v) for n, v in (
    ("prix_mensuel", 100), ("nouveaux", 2), ("cout_fixe", 150), ("budget_depart", 1000)))


@pytest.fixture
def projet(tmp_path):
    racine = tmp_path / "projet"
    for chemin, texte in {
        "projet.yaml": FICHE, "business/sources.md": SOURCES, "business/hypotheses.yaml": HYPOTHESES,
        "business/contexte.md": "# Contexte\n", "business/decisions.md": "# Décisions\n",
        "etudes/finance/modele.yaml": MODELE,
        "livrables/gabarits/plan.md": "# Plan\n\nUn abonnement à {{prix_mensuel}} € par mois.\n",
    }.items():
        (racine / chemin).parent.mkdir(parents=True, exist_ok=True)
        (racine / chemin).write_text(texte, encoding="utf-8")
    for script in ("modele-financier/scripts/modele_financier.py", "business-plan/scripts/assembler.py"):
        subprocess.run(["uv", "run", "--quiet", str(SKILLS / script), "--dossier", str(racine)], check=True, capture_output=True)
    return racine


def lancer(projet, plugin, moment, **entree):
    """La réponse du hook, ou None s'il se tait."""
    resultat = subprocess.run(
        ["bash", str(RACINE / f"plugins/{plugin}/hooks/lancer.sh"), SCRIPTS[plugin], moment],
        input=json.dumps({"session_id": "essai", **entree}), capture_output=True, text=True, cwd=projet,
        env={**os.environ, "CLAUDE_PROJECT_DIR": str(projet), "CLAUDE_PLUGIN_DATA": str(projet.parent / "donnees")})
    assert resultat.returncode == 0, resultat.stderr
    return json.loads(resultat.stdout) if resultat.stdout.strip() else None


def remplacer(chemin, avant, apres):
    texte = chemin.read_text(encoding="utf-8")
    assert avant in texte
    chemin.write_text(texte.replace(avant, apres, 1), encoding="utf-8")


def contenus(projet):
    return {p: p.read_bytes() for p in projet.rglob("*") if p.is_file()}


@pytest.mark.parametrize("plugin", SCRIPTS)
def test_silence_quand_rien_ne_change(projet, plugin):
    avant = contenus(projet)
    assert lancer(projet, plugin, "debut") is None
    assert lancer(projet, plugin, "fin") is None
    assert contenus(projet) == avant


@pytest.mark.parametrize("plugin", SCRIPTS)
def test_silence_hors_d_un_projet_ou_si_desactive(projet, plugin):
    lancer(projet, plugin, "debut")
    remplacer(projet / "business/hypotheses.yaml", "S-001", "S-999")
    remplacer(projet / "business/hypotheses.yaml", "valeur: 100", "valeur: 200")
    with (projet / "projet.yaml").open("a") as f:
        f.write("controles_automatiques: false\n")
    assert lancer(projet, plugin, "fin") is None
    (projet / "projet.yaml").unlink()
    assert lancer(projet, plugin, "fin") is None


def test_une_hypothese_changee_recalcule_tout(projet):
    lancer(projet, "business", "debut")
    remplacer(projet / "business/hypotheses.yaml", "valeur: 100", "valeur: 200")
    reponse = lancer(projet, "business", "fin")
    assert reponse["decision"] == "block"
    assert "etudes/finance/previsionnel.md, livrables/plan.md" in reponse["systemMessage"]
    # 24 clients à la fin : 200 € au lieu de 100 € doublent le chiffre d'affaires du dernier mois.
    assert "**central** · Chiffre d'affaires du mois 12 : 2 400 → 4 800" in reponse["systemMessage"].replace("\u202f", " ").replace("\u00a0", " ")
    assert "Clients au mois" not in reponse["systemMessage"]
    assert "synthese.md" in reponse["reason"]
    assert "200 € par mois" in (projet / "livrables/plan.md").read_text(encoding="utf-8")
    assert lancer(projet, "business", "fin") is None


def test_aucun_fichier_nouveau(projet):
    for chemin in ("etudes/finance/previsionnel.md", "etudes/finance/previsionnel.csv", "livrables/plan.md"):
        (projet / chemin).unlink()
    avant = contenus(projet)
    lancer(projet, "business", "debut")
    remplacer(projet / "business/hypotheses.yaml", "valeur: 100", "valeur: 200")
    assert lancer(projet, "business", "fin") is None
    assert contenus(projet).keys() == avant.keys()


def test_un_livrable_modifie_a_la_main_est_signale_et_garde(projet):
    lancer(projet, "business", "debut")
    remplacer(projet / "livrables/plan.md", "Un abonnement", "Notre abonnement")
    remplacer(projet / "business/hypotheses.yaml", "valeur: 100", "valeur: 200")
    reponse = lancer(projet, "business", "fin")
    assert "livrables/plan.md · modifié à la main" in reponse["reason"]
    assert "Notre abonnement à 100 €" in (projet / "livrables/plan.md").read_text(encoding="utf-8")


def test_un_calcul_impossible_est_signale_sans_rien_ecrire(projet):
    lancer(projet, "business", "debut")
    remplacer(projet / "etudes/finance/modele.yaml", "mensuel: cout_fixe", "mensuel: cout_inconnu")
    previsionnel = (projet / "etudes/finance/previsionnel.md").read_bytes()
    reponse = lancer(projet, "business", "fin")
    assert "calcul impossible" in reponse["reason"] and "cout_inconnu" in reponse["reason"]
    assert (projet / "etudes/finance/previsionnel.md").read_bytes() == previsionnel


@pytest.mark.parametrize("chemin", ["livrables/note.md", "livrables/gabarits/plan.md"])
def test_un_chiffre_sans_origine_dans_un_livrable(projet, chemin):
    lancer(projet, "business", "debut")
    with (projet / chemin).open("a", encoding="utf-8") as f:
        f.write("\nLe marché compte 4 500 salons.\n")
    assert re.search(r"chiffre sans origine : 4 500", lancer(projet, "business", "fin")["reason"])


def test_une_source_absente_est_signalee_une_seule_fois(projet):
    lancer(projet, "socle", "debut")
    remplacer(projet / "business/hypotheses.yaml", "S-001", "S-999")
    reponse = lancer(projet, "socle", "fin")
    assert reponse["decision"] == "block" and "S-999" in reponse["reason"]
    assert lancer(projet, "socle", "fin") is None


def test_les_erreurs_d_avant_la_session_restent_silencieuses(projet):
    etude = projet / "etudes/marche.md"
    etude.write_text("Un fait [S-777].\n", encoding="utf-8")
    lancer(projet, "socle", "debut")
    etude.write_text("Une ligne de plus.\n\nUn fait [S-777].\n", encoding="utf-8")
    assert lancer(projet, "socle", "fin") is None
    etude.write_text("Un fait [S-777]. Un autre [S-778].\n", encoding="utf-8")
    reponse = lancer(projet, "socle", "fin")
    assert "S-778" in reponse["reason"] and "S-777" not in reponse["reason"]


def test_un_compactage_n_efface_pas_les_erreurs_nouvelles(projet):
    lancer(projet, "socle", "debut")
    remplacer(projet / "business/hypotheses.yaml", "S-001", "S-999")
    lancer(projet, "socle", "debut")
    assert "S-999" in lancer(projet, "socle", "fin")["reason"]


def test_claude_ne_reprend_la_main_qu_une_fois(projet):
    lancer(projet, "socle", "debut")
    remplacer(projet / "business/hypotheses.yaml", "S-001", "S-999")
    reponse = lancer(projet, "socle", "fin", stop_hook_active=True)
    assert "decision" not in reponse and "S-999" in reponse["systemMessage"]


def test_attend_les_agents_en_arriere_plan(projet):
    lancer(projet, "socle", "debut")
    remplacer(projet / "business/hypotheses.yaml", "S-001", "S-999")
    assert lancer(projet, "socle", "fin", background_tasks=[{"id": "a"}]) is None
    assert "S-999" in lancer(projet, "socle", "fin", background_tasks=[])["reason"]


def test_les_deux_lanceurs_sont_identiques():
    """Chaque plugin est installé seul : le lanceur est copié, et les deux copies doivent le rester."""
    lanceurs = {(RACINE / f"plugins/{p}/hooks/lancer.sh").read_text(encoding="utf-8") for p in SCRIPTS}
    communs = {(RACINE / f"plugins/{p}/hooks/{s}").read_text(encoding="utf-8").partition("def fichier_memoire")[2]
               for p, s in SCRIPTS.items()}
    assert len(lanceurs) == len(communs) == 1
