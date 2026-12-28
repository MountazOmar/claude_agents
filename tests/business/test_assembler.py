"""Tests de l'assemblage des livrables à partir de leurs gabarits (skill business-plan).

Le script déclare ses dépendances (PEP 723) : les tests le lancent avec uv run, comme le skill.
Lancement, depuis la racine de la base : uv run --with pytest pytest -q tests
"""

import datetime as dt
import hashlib
import subprocess
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]
SCRIPT = RACINE / "plugins/business/skills/business-plan/scripts/assembler.py"
PREVISIONNEL = RACINE / "plugins/business/skills/modele-financier/scripts/modele_financier.py"

FICHE = """nom: "Agenda Pro"
cree_le: 2026-12-01
stade: idee
marche: "Belgique"
ambition: bootstrap
vagues: [socle, business]
"""


def hypothese(nom, valeur, statut="estimé", confiance="faible"):
    return (f"{nom}:\n  valeur: {valeur}\n  unite: test\n  statut: {statut}\n  confiance: {confiance}\n"
            f"  source: \"cas de test\"\n  mis_a_jour: 2026-12-01\n")


HYPOTHESES = "".join([
    hypothese("prix_mensuel", 100),
    hypothese("prix_bas", 50),
    hypothese("nouveaux_clients_par_mois", 2),
    hypothese("churn_mensuel", 0.025),
    hypothese("cout_fixe_mensuel", 150),
    hypothese("budget_depart", 1000, "décidé", "forte"),
    hypothese("revenu_mensuel_vise", 1500, "décidé", "forte"),
])

SOURCES = """# Registre des sources

| ID | Titre | Lien | Publiée le | Consultée le | Fiabilité | Utilisée pour |
|---|---|---|---|---|---|---|
| S-001 | Statistiques des salons | https://exemple.org/salons | 2026-03 | 2026-12-01 | forte | taille |
| S-002 | Prix d'un concurrent | https://exemple.org/prix | non datée | 2026-12-01 | moyenne | prix |
"""

MODELE = """devise: EUR
horizon_mois: 12
tresorerie_depart: budget_depart
objectif_mensuel: revenu_mensuel_vise
clients:
  nouveaux_par_mois: nouveaux_clients_par_mois
  churn_mensuel: 0
revenus:
  - nom: Abonnements
    par_client_par_mois: prix_mensuel
couts:
  - nom: Hébergement
    mensuel: cout_fixe_mensuel
scenarios:
  bas:
    prix_mensuel: prix_bas
"""


def ecrire(dossier: Path, fichiers: dict[str, str]) -> None:
    for chemin, contenu in fichiers.items():
        cible = dossier / chemin
        cible.parent.mkdir(parents=True, exist_ok=True)
        cible.write_text(contenu, encoding="utf-8")


@pytest.fixture
def projet(tmp_path):
    dossier = tmp_path / "agenda-pro"
    ecrire(dossier, {"projet.yaml": FICHE, "business/hypotheses.yaml": HYPOTHESES,
                     "business/sources.md": SOURCES, "etudes/finance/modele.yaml": MODELE})
    return dossier


def lancer(dossier, *options, script=SCRIPT):
    return subprocess.run(["uv", "run", "--quiet", str(script), "--dossier", str(dossier), *options],
                          capture_output=True, text=True)


def gabarit(dossier, texte, nom="business-plan"):
    ecrire(dossier, {f"livrables/gabarits/{nom}.md": texte})


def livrable(dossier, nom="business-plan"):
    """Le texte du livrable, sans son en-tête technique."""
    return (dossier / f"livrables/{nom}.md").read_text(encoding="utf-8").split("-->\n\n", 1)[1]


def en_lettres(jour):
    mois = ("janvier février mars avril mai juin juillet août septembre octobre novembre décembre").split()
    return f"{'1er' if jour.day == 1 else jour.day} {mois[jour.month - 1]} {jour.year}"


def test_chaque_nom_devient_sa_valeur(projet):
    gabarit(projet, "Prix : {{prix_mensuel}} € ({{prix_mensuel.statut}}, {{prix_mensuel.confiance}}).\n"
                    "Départs : {{churn_mensuel:%}}, ou {{churn_mensuel}}. Avec décimales : {{prix_mensuel:2}}.\n"
                    "Clients : {{central.clients_fin}}. Prix du scénario bas : {{bas.prix_mensuel}}.\n"
                    "Équilibre : {{central.mois_equilibre}} ; creux : {{bas.tresorerie_min}} {{devise}}.\n"
                    "Il faut {{ceil(revenu_mensuel_vise / prix_mensuel) + 1}} clients.\n")
    r = lancer(projet)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "créé : livrables/business-plan.md · 12 références" in r.stdout
    assert livrable(projet) == ("Prix : 100 € (estimé, faible).\n"
                                "Départs : 2,5 %, ou 0,025. Avec décimales : 100,00.\n"
                                "Clients : 24. Prix du scénario bas : 50.\n"
                                "Équilibre : mois 1 ; creux : 950 EUR.\n"
                                "Il faut 16 clients.\n")


def test_les_contacts_que_demandent_les_ventes_se_calculent(projet):
    r = lancer(projet, "--calculer", "bas.clients_signes / (0.15 * 0.25)")
    assert r.stdout.strip().endswith("= 640"), r.stdout


def test_un_scenario_qui_en_reprend_un_autre_donne_ses_valeurs(projet):
    ecrire(projet, {"etudes/finance/modele.yaml": MODELE + "  bas_a_deux:\n    reprend: bas\n"
                    "    nouveaux_clients_par_mois: nouveaux_clients_par_mois * 3\n"})
    gabarit(projet, "Seul : {{bas.clients_fin}} clients. À deux : {{bas_a_deux.clients_fin}}, au même prix, "
                    "{{bas_a_deux.prix_mensuel}} €.\n")
    r = lancer(projet)
    assert r.returncode == 0, r.stdout + r.stderr
    assert livrable(projet) == "Seul : 24 clients. À deux : 72, au même prix, 50 €.\n"


@pytest.mark.parametrize("annexe", ["## Annexe A. Hypothèses", "## Annexes", "## 12. Annexe : sources"])
def test_la_longueur_ne_compte_ni_les_traits_des_tableaux_ni_les_annexes(projet, annexe):
    gabarit(projet, "# Titre court\n\n| Prix | Clients |\n|---|---|\n| {{prix_mensuel}} € | douze |\n\n"
                    + annexe + "\n\nTrois mots ici.\n\n## Annexe B. Sources\n\nEncore trois mots.\n")
    assert "· 6 mots hors annexes\n" in lancer(projet).stdout


def test_un_document_plus_long_que_sa_limite_est_signale(projet):
    texte = "<!-- longueur : 5 mots au plus -->\n\n# Titre court\n\nUn deux trois {}\n\n## Annexe\n\nNe compte pas ici.\n"
    gabarit(projet, texte.format("quatre cinq."))
    r = lancer(projet)
    assert r.returncode == 0
    assert "Trop long : livrables/business-plan.md dépasse de 2 mots sa limite de 5." in r.stdout
    assert "0 passage(s) à compléter, 1 document(s) trop long(s)." in r.stdout
    assert livrable(projet).startswith("# Titre court\n"), "la limite ne se lit pas dans le livrable"

    gabarit(projet, texte.format(""))
    assert "trop long" not in lancer(projet).stdout.lower()


@pytest.mark.parametrize("limite", ["2500", "2 500", "2\u202f500 mots au plus"])
def test_la_limite_se_lit_avec_ou_sans_espace(projet, limite):
    for mots, attendu in ((2500, False), (2501, True)):
        gabarit(projet, f"<!-- longueur : {limite} -->\n" + "mot " * mots + "\n")
        assert ("sa limite de 2 500." in lancer(projet).stdout.replace("\u202f", " ").replace("\u00a0", " ")) is attendu


def test_changer_une_hypothese_met_le_livrable_a_jour(projet):
    gabarit(projet, "Prix : {{prix_mensuel}} €. Clients nécessaires : {{ceil(revenu_mensuel_vise / prix_mensuel)}}.\n")
    lancer(projet)
    assert livrable(projet) == "Prix : 100 €. Clients nécessaires : 15.\n"
    chemin = projet / "business/hypotheses.yaml"
    chemin.write_text(chemin.read_text(encoding="utf-8").replace("valeur: 100\n", "valeur: 120\n"), encoding="utf-8")
    r = lancer(projet)
    assert "remplacé : livrables/business-plan.md" in r.stdout
    assert livrable(projet) == "Prix : 120 €. Clients nécessaires : 13.\n"


def test_un_nom_inconnu_bloque_tout_et_propose_les_noms_proches(projet):
    gabarit(projet, "Prix : {{prix_mensuels}} €.\nÉquilibre : {{central.mois_equilibr}}.\n")
    gabarit(projet, "Prix : {{prix_mensuel}} €.\n", nom="pitch-deck")
    r = lancer(projet)
    assert r.returncode == 1
    assert "livrables/gabarits/business-plan.md:1 : « prix_mensuels » n'existe pas (proche de : prix_mensuel" in r.stdout
    assert "business-plan.md:2 : « central.mois_equilibr » n'existe pas (proche de : central.mois_equilibre" in r.stdout
    assert "Rien n'a été écrit." in r.stdout
    assert sorted(p.name for p in (projet / "livrables").iterdir()) == ["gabarits"]


@pytest.mark.parametrize("texte, message", [
    ("Prix : {{prix_mensuel:€}}.", "format « :€ » inconnu"),
    ("Prix : {{prix_mensuel} €.", "accolades mal fermées"),
    ("Prix : {{__import__('os')}}.", "seules min(…), max(…), round(…) et ceil(…) sont permises"),
    ("Objectif : {{central.mois_objectif + 1}}.", "central.mois_objectif n'a pas de valeur"),
    ("Le marché est grand [S-009].", "absente(s) de business/sources.md : S-009"),
    ("On prévoit 15 entretiens <!-- origine : etudes/absente.md -->.", "« etudes/absente.md » n'est pas un fichier du projet"),
])
def test_un_gabarit_fautif_est_explique_sans_rien_ecrire(projet, texte, message):
    modele = projet / "etudes/finance/modele.yaml"
    modele.write_text(MODELE.replace("objectif_mensuel: revenu_mensuel_vise", "objectif_mensuel: revenu_mensuel_vise * 10"),
                      encoding="utf-8")
    gabarit(projet, texte + "\n")
    r = lancer(projet)
    assert r.returncode == 1
    assert message in r.stdout
    assert not (projet / "livrables/business-plan.md").exists()


def test_un_objectif_jamais_atteint_se_lit(projet):
    modele = projet / "etudes/finance/modele.yaml"
    modele.write_text(MODELE.replace("objectif_mensuel: revenu_mensuel_vise", "objectif_mensuel: revenu_mensuel_vise * 10"),
                      encoding="utf-8")
    gabarit(projet, "Objectif : {{central.mois_objectif}}.\n")
    assert lancer(projet).returncode == 0
    assert livrable(projet) == "Objectif : pas en 12 mois.\n"


def test_un_livrable_modifie_a_la_main_n_est_pas_remplace(projet):
    gabarit(projet, "Prix : {{prix_mensuel}} €.\n")
    lancer(projet)
    chemin = projet / "livrables/business-plan.md"
    chemin.write_text(chemin.read_text(encoding="utf-8") + "\nAjout du fondateur.\n", encoding="utf-8")
    r = lancer(projet)
    assert r.returncode == 1
    assert "livrables/business-plan.md a été modifié à la main" in r.stdout
    assert "Ajout du fondateur." in livrable(projet)
    assert lancer(projet, "--forcer").returncode == 0
    assert livrable(projet) == "Prix : 100 €.\n"


def test_un_document_inchange_garde_sa_date(projet):
    gabarit(projet, "Fait le {{date}} : {{prix_mensuel}} €.\n")
    corps = "Fait le 1er décembre 2026 : 100 €.\n"
    ancien = (f"<!-- Assemblé le 2026-12-01 à partir de livrables/gabarits/business-plan.md, "
              f"empreinte {hashlib.sha256(corps.encode()).hexdigest()[:12]}. Ne pas modifier. -->\n\n{corps}")
    ecrire(projet, {"livrables/business-plan.md": ancien})
    r = lancer(projet)
    assert "à jour : livrables/business-plan.md" in r.stdout
    assert (projet / "livrables/business-plan.md").read_text(encoding="utf-8") == ancien

    gabarit(projet, "Fait le {{date}} : {{prix_mensuel}} € par mois.\n")
    assert "remplacé" in lancer(projet).stdout
    assert livrable(projet) == f"Fait le {en_lettres(dt.date.today())} : 100 € par mois.\n"


def test_la_simulation_n_ecrit_rien(projet):
    gabarit(projet, "Prix : {{prix_mensuel}} €.\n")
    r = lancer(projet, "--simulation")
    assert r.returncode == 0
    assert "serait créé : livrables/business-plan.md" in r.stdout
    assert not (projet / "livrables/business-plan.md").exists()


def test_le_tableau_des_sources_reprend_le_registre(projet):
    gabarit(projet, "Prix des concurrents [S-002]. Marché [S-001, S-002].\n\n{{sources}}\n")
    lancer(projet)
    assert livrable(projet).endswith(
        "| Réf. | Titre | Lien | Publiée le | Consultée le |\n|---|---|---|---|---|\n"
        "| S-001 | Statistiques des salons | https://exemple.org/salons | 2026-03 | 2026-12-01 |\n"
        "| S-002 | Prix d'un concurrent | https://exemple.org/prix | non datée | 2026-12-01 |\n")


@pytest.mark.parametrize("ligne, attendu", [
    ("On vise 40 salons.", "40 salons"),
    ("Les logiciels coûtent 30 à 60 € [S-002]. On vise 40 salons.", "40 salons"),
    ("Le marché compte 11 800 salons. [S-001] On vise 40 salons.", "40 salons"),
    ("Un forfait de 2000 € par an.", "2000 €"),
    ("| Pilotes | 5 salons |", "5 salons"),
])
def test_un_chiffre_sans_origine_est_signale(projet, ligne, attendu):
    gabarit(projet, ligne + "\n")
    r = lancer(projet)
    assert r.returncode == 0
    assert f"- ligne 1 : {attendu}\n" in r.stdout
    assert "Bilan : 1 ligne(s) avec un chiffre sans origine" in r.stdout


@pytest.mark.parametrize("ligne", [
    "Les logiciels coûtent 30 à 60 € par mois [S-002].",
    "Trois gérants sur 5 le disent (E-01, E-04).",
    "| Logiciel | 30 à 60 € | S-002 |",
    "## 3. Le marché",
    "| 1 | Départs | {{churn_mensuel:%}} |",
    "Le 28 décembre 2026, puis en 2027, au mois 12 et sur les 24 premiers mois.",
    "1. Un outil B2B, pour le 1er salon du quartier.",
    "Fondateur : [À compléter : 2 ou 3 lignes sur ton parcours].",
])
def test_ce_qui_a_une_origine_ou_n_est_pas_un_chiffre_passe(projet, ligne):
    gabarit(projet, ligne + "\n")
    r = lancer(projet)
    assert r.returncode == 0, r.stdout
    assert "Bilan : 0 ligne(s) avec un chiffre sans origine" in r.stdout


def test_l_origine_d_un_chiffre_ne_reste_pas_dans_le_livrable(projet):
    ecrire(projet, {"etudes/cadrage.md": "# Cadrage\n"})
    gabarit(projet, "On prévoit 15 entretiens <!-- origine : etudes/cadrage.md --> avant de construire.\n")
    r = lancer(projet)
    assert "Bilan : 0 ligne(s)" in r.stdout
    assert livrable(projet) == "On prévoit 15 entretiens avant de construire.\n"


def test_les_passages_a_completer_sont_listes(projet):
    gabarit(projet, "# Équipe\n\n[À compléter : ton parcours]\n")
    r = lancer(projet)
    assert "- ligne 3 : [À compléter : ton parcours]" in r.stdout
    assert "1 passage(s) à compléter" in r.stdout


def test_sans_modele_financier_les_hypotheses_restent_utilisables(projet):
    (projet / "etudes/finance/modele.yaml").unlink()
    gabarit(projet, "Prix : {{prix_mensuel}} €.\n")
    assert lancer(projet).returncode == 0
    gabarit(projet, "Équilibre : {{central.mois_equilibre}}.\n")
    r = lancer(projet)
    assert r.returncode == 1
    assert "aucun modèle financier dans etudes/finance/" in r.stdout


def test_un_previsionnel_perime_est_signale(projet):
    assert lancer(projet, script=PREVISIONNEL).returncode == 0
    gabarit(projet, "Prix : {{prix_mensuel}} €.\n")
    assert "n'est plus à jour" not in lancer(projet).stdout
    chemin = projet / "business/hypotheses.yaml"
    chemin.write_text(chemin.read_text(encoding="utf-8").replace("valeur: 100\n", "valeur: 120\n"), encoding="utf-8")
    assert "etudes/finance/previsionnel.md n'est plus à jour" in lancer(projet).stdout


def test_les_valeurs_et_les_calculs_s_affichent_sans_document(projet):
    r = lancer(projet, "--valeurs")
    assert r.returncode == 0
    assert "- prix_mensuel = 100 · test · estimé, faible" in r.stdout
    assert "| clients_fin | 24 | 24 |" in r.stdout
    assert "| prix_mensuel | 50 | 100 |" in r.stdout
    assert "budget_depart" not in lancer(projet, "--valeurs", "prix").stdout
    r = lancer(projet, "--calculer", "ceil(revenu_mensuel_vise / prix_mensuel)", "--calculer", "bas.depense_avant_creux")
    assert r.stdout == "ceil(revenu_mensuel_vise / prix_mensuel) = 15\nbas.depense_avant_creux = 50\n"


def test_sans_gabarit_le_message_dit_quoi_faire(projet):
    r = lancer(projet)
    assert r.returncode == 1
    assert "/business:business-plan" in r.stdout
    gabarit(projet, "Prix.\n")
    r = lancer(projet, "pitch-deck")
    assert r.returncode == 1
    assert "introuvable(s) dans livrables/gabarits/ : pitch-deck.md" in r.stdout


def test_un_dossier_hors_projet_donne_le_code_2(tmp_path):
    assert lancer(tmp_path).returncode == 2
