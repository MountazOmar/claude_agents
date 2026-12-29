"""Tests du script qui reporte les sources des volets d'étude dans le registre du projet.

Lancement, depuis la racine de la base : uv run --with pytest pytest -q tests
"""

import subprocess
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]
SCRIPT = RACINE / "plugins/business/skills/etude-marche/scripts/reporter_sources.py"
VERIFIER = RACINE / "plugins/socle/skills/verifier-projet/scripts/verifier_projet.py"

REGISTRE = """# Registre des sources

Chaque chiffre cité dans le projet renvoie à une ligne de ce tableau, par son identifiant.

| ID | Titre | Lien | Publiée le | Consultée le | Fiabilité | Utilisée pour |
|---|---|---|---|---|---|---|
| S-001 | Source déjà connue | https://exemple.org/connue | 2025 | 2026-12-01 | forte | contexte |
"""

VOLET_A = """# Taille du marché

## En bref

- 1 200 salons [S-101], prix moyen [S-102].

## Sources

| ID | Titre | Lien | Publiée le | Consultée le | Fiabilité | Utilisée pour |
|---|---|---|---|---|---|---|
| S-101 | Statistiques officielles | https://exemple.org/stats | 2026-06 | 2026-12-14 | forte | nombre de salons |
| S-102 | Décret, texte officiel | https://exemple.org/textes/decret n° 12.pdf | 2026 | 2026-12-14 | moyenne : lu en entier | prix |
"""

VOLET_B = """# Concurrence

## Sources

| ID | Titre | Lien | Publiée le | Consultée le | Fiabilité | Utilisée pour |
|---|---|---|---|---|---|---|
| S-201 | Page de prix d'un concurrent | https://exemple.org/prix | non datée | 2026-12-14 | moyenne | prix [S-101] |
"""


@pytest.fixture
def projet(tmp_path):
    dossier = tmp_path / "projet"
    (dossier / "business").mkdir(parents=True)
    (dossier / "etudes/marche").mkdir(parents=True)
    (dossier / "projet.yaml").write_text(
        'nom: "Test"\ncree_le: 2026-12-01\nstade: idee\nmarche: "Belgique"\nambition: bootstrap\nvagues: [socle, business]\n')
    (dossier / "business/sources.md").write_text(REGISTRE, encoding="utf-8")
    (dossier / "business/hypotheses.yaml").write_text("# vide\n", encoding="utf-8")
    (dossier / "etudes/marche/a.md").write_text(VOLET_A, encoding="utf-8")
    (dossier / "etudes/marche/b.md").write_text(VOLET_B, encoding="utf-8")
    return dossier


def reporter(projet, *args):
    return subprocess.run([sys.executable, str(SCRIPT), "--dossier", str(projet), *args],
                          capture_output=True, text=True, cwd=projet)


def registre(projet):
    return (projet / "business/sources.md").read_text(encoding="utf-8")


def test_ajoute_les_sources_a_la_fin_du_tableau(projet):
    r = reporter(projet, "etudes/marche/a.md", "etudes/marche/b.md")
    assert r.returncode == 0, r.stdout
    assert "Sources ajoutées : 3 (S-101, S-102, S-201)" in r.stdout
    texte = registre(projet)
    assert texte.startswith(REGISTRE)
    lignes = texte.splitlines()
    assert [l.split("|")[1].strip() for l in lignes if l.startswith("| S-")] == ["S-001", "S-101", "S-102", "S-201"]


def test_les_espaces_des_liens_sont_encodes(projet):
    reporter(projet, "etudes/marche/a.md")
    assert "https://exemple.org/textes/decret%20n°%2012.pdf" in registre(projet)


def test_relancer_n_ajoute_rien(projet):
    reporter(projet, "etudes/marche/a.md", "etudes/marche/b.md")
    avant = registre(projet)
    r = reporter(projet, "etudes/marche/a.md", "etudes/marche/b.md")
    assert r.returncode == 0, r.stdout
    assert "Sources ajoutées : 0" in r.stdout
    assert "Déjà présentes à l'identique : 3" in r.stdout
    assert registre(projet) == avant


def test_une_source_corrigee_dans_le_registre_est_conservee(projet):
    reporter(projet, "etudes/marche/a.md")
    corrige = registre(projet).replace("| 2026-06 |", "| 2026-06-15 |")
    (projet / "business/sources.md").write_text(corrige, encoding="utf-8")
    r = reporter(projet, "etudes/marche/a.md")
    assert r.returncode == 0, r.stdout
    assert "version du registre conservée : 1 (S-101)" in r.stdout
    assert registre(projet) == corrige


def test_un_identifiant_deja_pris_par_une_autre_source_bloque_tout(projet):
    collision = VOLET_B.replace("| S-201 | Page de prix d'un concurrent | https://exemple.org/prix |",
                                "| S-001 | Autre chose | https://exemple.org/autre |")
    (projet / "etudes/marche/b.md").write_text(collision, encoding="utf-8")
    r = reporter(projet, "etudes/marche/a.md", "etudes/marche/b.md")
    assert r.returncode == 1
    assert "etudes/marche/b.md:7 · S-001 désigne déjà une autre source dans le registre (ligne 7)" in r.stdout
    assert registre(projet) == REGISTRE


def test_deux_volets_qui_utilisent_le_meme_identifiant_bloquent_tout(projet):
    collision = VOLET_B.replace("| S-201 | Page de prix d'un concurrent | https://exemple.org/prix |",
                                "| S-101 | Autre chose | https://exemple.org/autre |")
    (projet / "etudes/marche/b.md").write_text(collision, encoding="utf-8")
    r = reporter(projet, "etudes/marche/a.md", "etudes/marche/b.md")
    assert r.returncode == 1
    assert "S-101 désigne aussi une autre source en etudes/marche/a.md:11" in r.stdout
    assert registre(projet) == REGISTRE


def test_une_ligne_incomplete_bloque_tout(projet):
    (projet / "etudes/marche/b.md").write_text(VOLET_B.replace(" | prix [S-101] |", " |"), encoding="utf-8")
    r = reporter(projet, "etudes/marche/a.md", "etudes/marche/b.md")
    assert r.returncode == 1
    assert "S-201 : 6 colonnes au lieu de 7" in r.stdout
    assert registre(projet) == REGISTRE


def test_la_simulation_n_ecrit_rien(projet):
    r = reporter(projet, "--simulation", "etudes/marche/a.md")
    assert r.returncode == 0
    assert "Sources à ajouter : 2 (S-101, S-102)" in r.stdout
    assert registre(projet) == REGISTRE


def test_ne_reporte_que_les_sources_demandees(projet):
    r = reporter(projet, "--seulement", "S-102, S-201", "etudes/marche/a.md", "etudes/marche/b.md")
    assert r.returncode == 0, r.stdout
    assert "Sources ajoutées : 2 (S-102, S-201)" in r.stdout
    assert "| S-101 |" not in registre(projet)


def test_une_source_demandee_mais_introuvable_bloque_tout(projet):
    r = reporter(projet, "--seulement", "S-102,S-109", "etudes/marche/a.md")
    assert r.returncode == 1
    assert "S-109 n'est défini dans aucun de ces fichiers" in r.stdout
    assert registre(projet) == REGISTRE


def test_hors_projet(tmp_path):
    r = subprocess.run([sys.executable, str(SCRIPT), "--dossier", str(tmp_path), "a.md"],
                       capture_output=True, text=True)
    assert r.returncode == 2


def test_apres_report_le_projet_passe_la_verification(projet):
    avant = subprocess.run(["uv", "run", "--quiet", str(VERIFIER), "--dossier", str(projet)],
                           capture_output=True, text=True)
    assert avant.returncode == 1
    assert "S-101 figure dans le tableau des sources de ce fichier mais pas dans business/sources.md" in avant.stdout
    reporter(projet, "etudes/marche/a.md", "etudes/marche/b.md")
    apres = subprocess.run(["uv", "run", "--quiet", str(VERIFIER), "--dossier", str(projet)],
                           capture_output=True, text=True)
    assert apres.returncode == 0, apres.stdout
    assert "lien avec des espaces" not in apres.stdout
