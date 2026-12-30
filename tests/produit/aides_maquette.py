"""Ce que partagent les tests de la maquette : un projet, une page et de quoi lancer le script."""

import json
import os
import re
import subprocess
from pathlib import Path

import pytest

ICI = Path(__file__).resolve().parent
SKILL = ICI.parents[1] / "plugins/produit/skills/prototype"
SCRIPT, BASE = SKILL / "scripts/maquette.py", SKILL / "assets/base.html"
MARQUE = "<!-- Les écrans vont ici, dans l'ordre du parcours. -->"
VELOS = (ICI / "ecrans_velos.html").read_text(encoding="utf-8")
COMPOSANTS = (ICI / "ecrans_composants.html").read_text(encoding="utf-8")
MAQUETTE, CAPTURES = "produit/maquette/maquette.html", "produit/maquette/captures"

FONCTIONS = {
    "client": "Ateliers de vélos",
    "promesse": "Vos clients savent quand leur vélo est prêt",
    "parcours": {"P-1": "L'atelier note le vélo", "P-2": "Il le marque comme prêt", "P-3": "Le client est prévenu"},
    "fonctions": {
        "F-01": {"nom": "Noter un vélo", "quand": "v1", "etapes": ["P-1"]},
        "F-02": {"nom": "Marquer un vélo comme prêt", "quand": "v1", "etapes": ["P-2"]},
        "F-03": {"nom": "Prévenir le client", "quand": "a-la-main", "etapes": ["P-3"]},
        "F-04": {"nom": "Application mobile", "quand": "plus-tard"},
        "F-05": {"nom": "Se connecter", "quand": "v1", "preuve": "indispensable"},
        "F-06": {"nom": "Pièces détachées", "quand": "jamais"},
    },
}


def lancer(projet, *options, firefox=None):
    environnement = os.environ | ({"FIREFOX": firefox} if firefox else {})
    return subprocess.run(["uv", "run", "--quiet", str(SCRIPT), "--dossier", str(projet), *options],
                          capture_output=True, text=True, env=environnement, timeout=120)


def ecrire(projet, ecrans, *remplacements):
    page = BASE.read_text(encoding="utf-8").replace("<title>Maquette</title>", "<title>Vélo Prêt</title>")
    assert page.count(MARQUE) == 1
    page = page.replace(MARQUE, ecrans)
    for avant, apres in remplacements:
        assert avant in page, avant
        page = page.replace(avant, apres, 1)
    chemin = projet / MAQUETTE
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text(page, encoding="utf-8")


def controler(projet, *remplacements, ecrans=VELOS):
    ecrire(projet, ecrans, *remplacements)
    return lancer(projet, "--sans-navigateur")


def parties(sortie):
    """Les lignes « À corriger » et celles « À regarder »."""
    blocs = {titre: re.search(rf"^{titre} \(\d+\)\n((?:- .*\n)+)", sortie, re.MULTILINE) for titre in ("À corriger", "À regarder")}
    return [bloc[1] if bloc else "" for bloc in blocs.values()]


@pytest.fixture
def projet(tmp_path):
    (tmp_path / "produit").mkdir()
    (tmp_path / "projet.yaml").write_text('nom: "Vélo Prêt"\n', encoding="utf-8")
    (tmp_path / "produit/fonctions.yaml").write_text(json.dumps(FONCTIONS, ensure_ascii=False), encoding="utf-8")
    return tmp_path
