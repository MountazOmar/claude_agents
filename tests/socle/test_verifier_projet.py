"""Tests du script de vérification de projet du plugin socle.

Le script déclare ses dépendances (PEP 723) : les tests le lancent avec uv run, comme les skills.
Lancement, depuis la racine de la base : uv run --with pytest pytest -q tests
"""

import subprocess
import sys
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]
SCRIPT = RACINE / "plugins/socle/skills/verifier-projet/scripts/verifier_projet.py"
INIT = RACINE / "plugins/socle/skills/nouveau-projet/scripts/init_projet.py"
MODELE_HYPOTHESES = RACINE / "plugins/socle/templates/projet/business/hypotheses.yaml"

FICHE = """nom: "Agenda Pro"
cree_le: 2026-12-01
stade: idee
marche: "Belgique"
ambition: bootstrap
vagues: [socle, business]
"""

ENTETE_REGISTRE = """# Registre des sources

| ID | Titre | Lien | Publiée le | Consultée le | Fiabilité | Utilisée pour |
|---|---|---|---|---|---|---|
"""

REGISTRE = ENTETE_REGISTRE + """| S-001 | Annuaire des entreprises | https://exemple.org/annuaire | 2026-03 | 2026-12-01 | forte | taille du marché |
| S-002 | Page de prix d'un concurrent | https://exemple.org/prix | non datée | 2026-12-01 | moyenne | prix |
"""

HYPOTHESES = """# Hypothèses
nombre_clients_potentiels:
  valeur: 1200
  unite: entreprises
  statut: sourcé
  confiance: forte
  source: S-001
  mis_a_jour: 2026-12-01
  utilise_par: [etude-marche]
prix_mensuel:
  valeur: 39
  unite: EUR par mois
  statut: estimé
  confiance: faible
  source: "milieu de fourchette des concurrents (S-002)"
  mis_a_jour: 2026-12-01
"""

SYNTHESE = """# Étude de marché

- 1 200 entreprises cibles [S-001].
- Prix des concurrents relevés en décembre [S-002].

## Sources

| ID | Titre | Lien | Publiée le | Consultée le | Fiabilité | Utilisée pour |
|---|---|---|---|---|---|---|
| S-001 | Annuaire des entreprises | https://exemple.org/annuaire | 2026-03 | 2026-12-01 | forte | taille du marché |
"""


def ecrire(dossier: Path, fichiers: dict[str, str]) -> None:
    for chemin, contenu in fichiers.items():
        cible = dossier / chemin
        cible.parent.mkdir(parents=True, exist_ok=True)
        cible.write_text(contenu, encoding="utf-8")


@pytest.fixture
def projet(tmp_path):
    """Un petit projet cohérent : une étude, deux sources, deux hypothèses."""
    dossier = tmp_path / "agenda-pro"
    ecrire(dossier, {
        "projet.yaml": FICHE,
        "business/contexte.md": "# Contexte\n",
        "business/decisions.md": "# Journal des décisions\n",
        "business/sources.md": REGISTRE,
        "business/hypotheses.yaml": HYPOTHESES,
        "etudes/marche/synthese.md": SYNTHESE,
    })
    return dossier


def verifier(dossier):
    return subprocess.run(["uv", "run", "--quiet", str(SCRIPT), "--dossier", str(dossier)],
                          capture_output=True, text=True)


def test_un_projet_coherent_passe(projet):
    r = verifier(projet)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "Lu : 2 hypothèses, 2 sources, 3 documents." in r.stdout
    assert "Bilan : 0 erreur, 0 avertissement." in r.stdout


def test_un_projet_tout_juste_cree_passe(tmp_path):
    projet = tmp_path / "neuf"
    creation = subprocess.run([sys.executable, str(INIT), "--dossier", str(projet), "--nom", "Neuf",
                               "--base", str(RACINE)], capture_output=True, text=True)
    assert creation.returncode == 0, creation.stdout + creation.stderr
    r = verifier(projet)
    assert r.returncode == 0, r.stdout
    assert "0 erreur" in r.stdout


def test_un_dossier_hors_projet_donne_le_code_2(tmp_path):
    r = verifier(tmp_path)
    assert r.returncode == 2
    assert "/socle:nouveau-projet" in r.stdout


def test_le_projet_est_trouve_depuis_un_sous_dossier(projet):
    r = verifier(projet / "etudes/marche")
    assert r.returncode == 0, r.stdout
    assert f"({projet})" in r.stdout


def test_les_regles_d_une_fonction_se_lisent_aussi(projet):
    ecrire(projet, {"produit/specifications/F-01-agenda.feature": "    D'après : E-09, S-999\n", "produit/domaine.yaml": "S-998\n"})
    r = verifier(projet)
    assert r.returncode == 1
    assert "produit/specifications/F-01-agenda.feature:1 · S-999 est citée" in r.stdout
    assert "l'entretien E-09 est cité" in r.stdout
    assert "4 documents" in r.stdout and "S-998" not in r.stdout


def test_une_source_citee_absente_du_registre_est_une_erreur(projet):
    ecrire(projet, {"etudes/marche/synthese.md": SYNTHESE + "\nLe marché croît de 8 % par an [S-999].\n"})
    r = verifier(projet)
    assert r.returncode == 1
    assert "etudes/marche/synthese.md:" in r.stdout
    assert "S-999 est citée mais absente de business/sources.md" in r.stdout


def test_les_preuves_citees_dans_produit_sont_controlees(projet):
    ecrire(projet, {"produit/premiere-version.md": "Demandée par E-07, prix relevé [S-998].\n"})
    r = verifier(projet)
    assert r.returncode == 1
    assert "produit/premiere-version.md:1 · S-998 est citée mais absente de business/sources.md" in r.stdout
    assert "produit/premiere-version.md:1 · l'entretien E-07 est cité" in r.stdout


def test_une_source_du_tableau_d_une_etude_doit_etre_reportee_au_registre(projet):
    ligne = "| S-150 | Rapport sectoriel | https://exemple.org/rapport | 2025 | 2026-12-01 | moyenne | tendances |\n"
    ecrire(projet, {"etudes/marche/synthese.md": SYNTHESE + ligne})
    r = verifier(projet)
    assert r.returncode == 1
    assert "S-150 figure dans le tableau des sources de ce fichier mais pas dans business/sources.md" in r.stdout


def test_une_hypothese_sourcee_sans_identifiant_est_une_erreur(projet):
    ecrire(projet, {"business/hypotheses.yaml": HYPOTHESES.replace("source: S-001", "source: rapport du ministère")})
    r = verifier(projet)
    assert r.returncode == 1
    assert "nombre_clients_potentiels · statut « sourcé » mais aucun identifiant" in r.stdout


def test_champs_manquants_et_valeurs_inconnues(projet):
    texte = HYPOTHESES.replace("  confiance: forte\n", "").replace("statut: estimé", "statut: deviné")
    ecrire(projet, {"business/hypotheses.yaml": texte})
    r = verifier(projet)
    assert r.returncode == 1
    assert "nombre_clients_potentiels · champ(s) manquant(s) : confiance." in r.stdout
    assert "prix_mensuel · statut « deviné » inconnu" in r.stdout


def test_les_statuts_sans_accents_sont_acceptes(projet):
    texte = HYPOTHESES.replace("statut: sourcé", "statut: source").replace("statut: estimé", "statut: Estime")
    ecrire(projet, {"business/hypotheses.yaml": texte})
    r = verifier(projet)
    assert r.returncode == 0, r.stdout


def test_une_hypothese_en_double_est_une_erreur(projet):
    doublon = "prix_mensuel:\n  valeur: 49\n  unite: EUR\n  statut: estimé\n  confiance: faible\n  source: S-002\n  mis_a_jour: 2026-12-02\n"
    ecrire(projet, {"business/hypotheses.yaml": HYPOTHESES + doublon})
    r = verifier(projet)
    assert r.returncode == 1
    assert "« prix_mensuel » en double" in r.stdout


def test_un_yaml_illisible_est_une_erreur(projet):
    ecrire(projet, {"business/hypotheses.yaml": "prix:\n  valeur: [1, 2\n"})
    r = verifier(projet)
    assert r.returncode == 1
    assert "business/hypotheses.yaml · illisible" in r.stdout


def test_le_modele_d_hypotheses_vide_est_accepte(projet):
    ecrire(projet, {"business/hypotheses.yaml": MODELE_HYPOTHESES.read_text(encoding="utf-8"),
                    "business/sources.md": ENTETE_REGISTRE,
                    "etudes/marche/synthese.md": "# Étude à venir\n"})
    r = verifier(projet)
    assert r.returncode == 0, r.stdout
    assert "Lu : 0 hypothèse, 0 source" in r.stdout


def test_identifiants_du_registre_en_double_ou_mal_formes(projet):
    lignes = ("| S-001 | Doublon | https://exemple.org/autre | 2026 | 2026-12-01 | faible | rien |\n"
              "| S1 | Mal formé | https://exemple.org/s1 | 2026 | 2026-12-01 | faible | rien |\n")
    ecrire(projet, {"business/sources.md": REGISTRE + lignes})
    r = verifier(projet)
    assert r.returncode == 1
    assert "S-001 est déjà l'identifiant de la ligne 5" in r.stdout
    assert "identifiant « S1 » mal formé" in r.stdout


def test_les_defauts_mineurs_sont_des_avertissements(projet):
    ligne = "| S-003 | Source oubliée |  | 2026 | hier | correcte | rien |\n"
    ecrire(projet, {"business/sources.md": REGISTRE + ligne})
    r = verifier(projet)
    assert r.returncode == 0, r.stdout
    assert "S-003 : pas de lien." in r.stdout
    assert "S-003 : date de consultation « hier » inattendue" in r.stdout
    assert "S-003 : fiabilité « correcte » inattendue" in r.stdout
    assert "1 source citée(s) nulle part (hypothèses, études, produit, livrables) : S-003." in r.stdout


def test_un_champ_manquant_dans_projet_yaml_est_une_erreur(projet):
    ecrire(projet, {"projet.yaml": FICHE.replace('marche: "Belgique"\n', "")})
    r = verifier(projet)
    assert r.returncode == 1
    assert "projet.yaml · champ(s) manquant(s) : marche." in r.stdout


def test_un_lien_avec_des_espaces_est_un_avertissement(projet):
    ligne = "| S-003 | Texte officiel | https://exemple.org/textes/decret n° 12.pdf | 2026 | 2026-12-01 | forte | cadre |\n"
    ecrire(projet, {"business/sources.md": REGISTRE + ligne,
                    "etudes/marche/synthese.md": SYNTHESE + "\nLe décret s'applique en 2026 [S-003].\n"})
    r = verifier(projet)
    assert r.returncode == 0, r.stdout
    assert "S-003 : lien avec des espaces, qui ne sera pas cliquable" in r.stdout


def test_un_entretien_cite_doit_avoir_ses_notes(projet):
    hypotheses = HYPOTHESES.replace(
        'statut: estimé\n  confiance: faible\n  source: "milieu de fourchette des concurrents (S-002)"',
        'statut: validé\n  confiance: moyenne\n  source: "entretiens E-01 et E-02"')
    ecrire(projet, {"business/hypotheses.yaml": hypotheses,
                    "etudes/clients/entretiens/E-01.md": "# E-01\n\nGérante, salon de 4 personnes.\n",
                    "etudes/clients/synthese-entretiens.md": "# Synthèse\n\nPrix accepté par E-01 et E-03.\n"})
    r = verifier(projet)
    assert r.returncode == 1
    assert "prix_mensuel · l'entretien E-02 est cité mais etudes/clients/entretiens/ n'a pas de fichier E-02*.md." in r.stdout
    assert "etudes/clients/synthese-entretiens.md:3 · l'entretien E-03 est cité" in r.stdout
    assert "E-01 est cité" not in r.stdout


def test_un_exemple_de_nommage_entre_accents_graves_n_est_pas_une_citation(projet):
    ecrire(projet, {"etudes/clients/plan-entretiens.md": "Nomme les fichiers `E-01.md`, `E-02.md`, etc.\n"})
    r = verifier(projet)
    assert r.returncode == 0, r.stdout


def test_une_source_nommee_entre_accents_graves_n_est_pas_une_citation(projet):
    ecrire(projet, {"etudes/revues/2026-12-20-business-plan.md":
                    "| # | Problème |\n|---|---|\n| 1 | Le document cite `S-999`, absente du registre |\n"})
    r = verifier(projet)
    assert r.returncode == 0, r.stdout
    assert "S-999" not in r.stdout


def test_une_hypothese_validee_sans_preuve_est_un_avertissement(projet):
    hypotheses = HYPOTHESES.replace(
        'statut: estimé\n  confiance: faible\n  source: "milieu de fourchette des concurrents (S-002)"',
        'statut: validé\n  confiance: moyenne\n  source: "confirmé par les clients"')
    ecrire(projet, {"business/hypotheses.yaml": hypotheses})
    r = verifier(projet)
    assert r.returncode == 0, r.stdout
    assert "prix_mensuel · statut « validé » sans entretien (E-…) ni source (S-…) cité" in r.stdout


def test_un_choix_du_fondateur_est_accepte_sans_avertissement(projet):
    hypotheses = HYPOTHESES + '''budget_depart:
  valeur: 800
  unite: EUR
  statut: décidé
  confiance: forte
  source: "fondateur, 2026-12-01 : « 800 euros pour démarrer »"
  mis_a_jour: 2026-12-01
heures_par_semaine:
  valeur: 6
  unite: heures par semaine
  statut: Decide
  confiance: forte
  source: "fondateur, 2026-12-01 : « le samedi »"
  mis_a_jour: 2026-12-01
'''
    ecrire(projet, {"business/hypotheses.yaml": hypotheses})
    r = verifier(projet)
    assert r.returncode == 0, r.stdout
    assert "budget_depart" not in r.stdout and "heures_par_semaine" not in r.stdout, r.stdout
