"""Tests du script de création de projet du plugin socle.

Lancement, depuis la racine de la base : uv run --with pytest pytest -q tests
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]
SCRIPT = RACINE / "plugins/socle/skills/nouveau-projet/scripts/init_projet.py"
FICHIERS_DU_MODELE = [
    "projet.yaml", "CLAUDE.md", "business/contexte.md", "business/hypotheses.yaml",
    "business/sources.md", "business/decisions.md", "etudes/.gitkeep", "livrables/.gitkeep",
    ".gitignore",
]


@pytest.fixture
def base(tmp_path):
    """Une fausse base agent-team, qui ne propose que le plugin socle."""
    base = tmp_path / "base"
    (base / ".claude-plugin").mkdir(parents=True)
    catalogue = {"name": "agent-team", "owner": {"name": "test"},
                 "plugins": [{"name": "socle", "source": "./plugins/socle"}]}
    (base / ".claude-plugin/marketplace.json").write_text(json.dumps(catalogue))
    return base


def lancer(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True)


def lire_json(chemin):
    return json.loads(Path(chemin).read_text())


def test_cree_un_projet_complet(tmp_path, base):
    projet = tmp_path / "compta-facile"
    r = lancer("--dossier", projet, "--nom", "Compta Facile", "--marche", "France",
               "--ambition", "bootstrap", "--base", base)
    assert r.returncode == 0, r.stderr
    for chemin in FICHIERS_DU_MODELE:
        assert (projet / chemin).is_file(), chemin
    fiche = (projet / "projet.yaml").read_text()
    assert 'nom: "Compta Facile"' in fiche
    assert 'marche: "France"' in fiche
    assert "ambition: bootstrap" in fiche
    assert "vagues: [socle]" in fiche
    reglages = lire_json(projet / ".claude/settings.json")
    assert reglages["extraKnownMarketplaces"]["agent-team"]["source"] == {
        "source": "directory", "path": str(base.resolve())}
    assert reglages["enabledPlugins"] == {"socle@agent-team": True}
    assert "Pas encore disponibles dans la base : business, produit" in r.stdout
    rendus = "".join((projet / f).read_text() for f in FICHIERS_DU_MODELE)
    assert "{{" not in rendus


def test_relancer_ne_change_rien(tmp_path, base):
    projet = tmp_path / "p"
    assert lancer("--dossier", projet, "--base", base).returncode == 0
    avant = {f: f.read_bytes() for f in projet.rglob("*") if f.is_file()}
    r = lancer("--dossier", projet, "--base", base)
    assert r.returncode == 0, r.stderr
    assert {f: f.read_bytes() for f in projet.rglob("*") if f.is_file()} == avant
    assert "  créé" not in r.stdout


def test_equipe_un_projet_existant_sans_ecraser(tmp_path, base):
    projet = tmp_path / "mon-api"
    (projet / ".claude").mkdir(parents=True)
    (projet / "CLAUDE.md").write_text("Règle maison\n")
    (projet / ".claude/settings.json").write_text(json.dumps({"permissions": {"allow": ["Bash(uv run pytest:*)"]}}))
    r = lancer("--dossier", projet, "--base", base)
    assert r.returncode == 0, r.stderr
    assert (projet / "CLAUDE.md").read_text() == "Règle maison\n"
    reglages = lire_json(projet / ".claude/settings.json")
    assert reglages["permissions"] == {"allow": ["Bash(uv run pytest:*)"]}
    assert reglages["enabledPlugins"]["socle@agent-team"] is True
    assert (projet / "projet.yaml").is_file()


def test_ajoute_une_vague_sans_toucher_au_reste(tmp_path, base):
    projet = tmp_path / "p"
    assert lancer("--dossier", projet, "--base", base).returncode == 0
    contexte_avant = (projet / "business/contexte.md").read_text()
    manifeste = base / ".claude-plugin/marketplace.json"
    catalogue = lire_json(manifeste)
    catalogue["plugins"].append({"name": "business", "source": "./plugins/business"})
    manifeste.write_text(json.dumps(catalogue))
    r = lancer("--dossier", projet, "--vagues", "business", "--base", base)
    assert r.returncode == 0, r.stderr
    assert "vagues: [socle, business]  # plugins" in (projet / "projet.yaml").read_text()
    assert lire_json(projet / ".claude/settings.json")["enabledPlugins"] == {
        "socle@agent-team": True, "business@agent-team": True}
    assert (projet / "business/contexte.md").read_text() == contexte_avant


def test_active_par_defaut_ce_qu_il_faut_pour_choisir_et_decrire_un_produit(tmp_path):
    projet = tmp_path / "p"
    r = lancer("--dossier", projet, "--base", RACINE)
    assert r.returncode == 0, r.stderr
    assert "vagues: [socle, business, produit]" in (projet / "projet.yaml").read_text()
    assert set(lire_json(projet / ".claude/settings.json")["enabledPlugins"]) == {
        "socle@agent-team", "business@agent-team", "produit@agent-team"}


def test_respecte_un_plugin_desactive(tmp_path, base):
    projet = tmp_path / "p"
    (projet / ".claude").mkdir(parents=True)
    (projet / ".claude/settings.json").write_text(json.dumps({"enabledPlugins": {"socle@agent-team": False}}))
    r = lancer("--dossier", projet, "--base", base)
    assert r.returncode == 0, r.stderr
    assert lire_json(projet / ".claude/settings.json")["enabledPlugins"]["socle@agent-team"] is False
    assert "désactivé" in r.stdout


def test_simulation_n_ecrit_rien(tmp_path, base):
    projet = tmp_path / "p"
    r = lancer("--dossier", projet, "--base", base, "--simulation")
    assert r.returncode == 0, r.stderr
    assert "créé" in r.stdout
    assert not projet.exists()


def test_reglages_invalides_laisses_intacts(tmp_path, base):
    projet = tmp_path / "p"
    (projet / ".claude").mkdir(parents=True)
    (projet / ".claude/settings.json").write_text("{ pas du json")
    r = lancer("--dossier", projet, "--base", base)
    assert r.returncode == 2
    assert (projet / ".claude/settings.json").read_text() == "{ pas du json"
    assert not (projet / "projet.yaml").exists()


@pytest.mark.parametrize("cas", ["dans-la-base", "la-base", "dossier-parent"])
def test_refuse_les_dossiers_interdits(base, cas):
    dossier = {"dans-la-base": base / "plugins/mon-saas", "la-base": base, "dossier-parent": base.parent}[cas]
    r = lancer("--dossier", dossier, "--base", base)
    assert r.returncode == 2
    assert "Refusé" in r.stderr


def test_github_comme_source(tmp_path):
    projet = tmp_path / "p"
    r = lancer("--dossier", projet, "--github", "proprietaire/depot", "--vagues", "socle,business")
    assert r.returncode == 0, r.stderr
    reglages = lire_json(projet / ".claude/settings.json")
    assert reglages["extraKnownMarketplaces"]["agent-team"]["source"] == {"source": "github", "repo": "proprietaire/depot"}
    assert reglages["enabledPlugins"] == {"socle@agent-team": True, "business@agent-team": True}
