"""Tests du moteur de calcul du prévisionnel financier (skill modele-financier).

Le script déclare ses dépendances (PEP 723) : les tests le lancent avec uv run, comme le skill.
Lancement, depuis la racine de la base : uv run --with pytest pytest -q tests
"""

import csv
import subprocess
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]
SCRIPT = RACINE / "plugins/business/skills/modele-financier/scripts/modele_financier.py"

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
    hypothese("churn_mensuel", 0),
    hypothese("cout_fixe_mensuel", 150),
    hypothese("budget_depart", 1000, "décidé", "forte"),
    hypothese("revenu_mensuel_vise", 500, "décidé", "forte"),
])

MODELE = """devise: EUR
horizon_mois: 12
tresorerie_depart: budget_depart
objectif_mensuel: revenu_mensuel_vise
clients:
  nouveaux_par_mois: nouveaux_clients_par_mois
  churn_mensuel: churn_mensuel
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
                     "etudes/finance/modele.yaml": MODELE})
    return dossier


def calculer(dossier, *options):
    return subprocess.run(["uv", "run", "--quiet", str(SCRIPT), "--dossier", str(dossier), *options],
                          capture_output=True, text=True)


def mois(dossier, scenario="central"):
    with open(dossier / "etudes/finance/previsionnel.csv", encoding="utf-8") as f:
        return [ligne for ligne in csv.DictReader(f) if ligne["scenario"] == scenario]


def test_un_modele_simple_donne_le_bon_previsionnel(projet):
    r = calculer(projet)
    assert r.returncode == 0, r.stdout + r.stderr
    lignes = mois(projet)
    assert len(lignes) == 12
    assert float(lignes[0]["clients"]) == 2
    assert float(lignes[0]["chiffre_affaires"]) == 200
    assert float(lignes[0]["resultat"]) == 50
    assert float(lignes[0]["tresorerie"]) == 1050
    assert float(lignes[11]["clients"]) == 24
    texte = (projet / "etudes/finance/previsionnel.md").read_text(encoding="utf-8")
    assert "## Indicateurs clés" in texte and "## Sensibilité" in texte and "## Hypothèses utilisées" in texte


def test_l_objectif_et_l_equilibre_sont_dates(projet):
    r = calculer(projet)
    assert r.returncode == 0, r.stdout
    # Central : résultat = 200 × mois − 150, donc ≥ 500 à partir du mois 4.
    assert "- central : 24 clients au mois 12, équilibre : mois 1" in r.stdout
    assert "résultat visé : mois 4" in r.stdout
    # Bas : résultat = 100 × mois − 150, négatif au mois 1 seulement.
    assert "- bas : 24 clients au mois 12, équilibre : mois 2" in r.stdout


def test_le_scenario_change_les_hypotheses_indiquees(projet):
    assert calculer(projet).returncode == 0
    assert float(mois(projet, "bas")[0]["chiffre_affaires"]) == 100


def test_le_previsionnel_donne_la_valeur_de_chaque_changement_de_scenario(projet):
    ecrire(projet, {"etudes/finance/modele.yaml":
                    MODELE + "  haut:\n    prix_mensuel: prix_mensuel * 1.2 + 0.5\n    churn_mensuel: 0.05\n"})
    assert calculer(projet).returncode == 0
    texte = (projet / "etudes/finance/previsionnel.md").read_text(encoding="utf-8")
    assert "- **bas** : `prix_mensuel` = prix_bas (50).\n" in texte
    # Une constante n'est pas répétée entre parenthèses.
    assert "- **haut** : `prix_mensuel` = prix_mensuel * 1.2 + 0.5 (120,5), `churn_mensuel` = 0.05.\n" in texte
    assert float(mois(projet, "haut")[0]["chiffre_affaires"]) == 241


def test_un_scenario_peut_partir_d_un_autre(projet):
    ecrire(projet, {"etudes/finance/modele.yaml": MODELE + "  bas_a_deux:\n    reprend: bas\n"
                    "    nouveaux_clients_par_mois: nouveaux_clients_par_mois * 3\n"
                    "  bas_plus_cher:\n    reprend: bas_a_deux\n    prix_mensuel: prix_mensuel + 10\n"})
    assert calculer(projet).returncode == 0
    # Le prix vient du scénario bas (50), pas du central (100) ; seul le rythme change.
    premier = mois(projet, "bas_a_deux")[0]
    assert (float(premier["clients"]), float(premier["chiffre_affaires"])) == (6, 300)
    # Un nom cité dans un changement vaut ce qu'il vaut dans le scénario repris : 50 + 10.
    assert float(mois(projet, "bas_plus_cher")[0]["chiffre_affaires"]) == 360
    texte = (projet / "etudes/finance/previsionnel.md").read_text(encoding="utf-8")
    assert "- **bas** : `prix_mensuel` = prix_bas (50).\n" in texte
    assert "- **bas_a_deux** (reprend **bas**) : `nouveaux_clients_par_mois` = nouveaux_clients_par_mois * 3 (6).\n" in texte


def test_un_essai_se_compare_a_son_depart_sans_rien_ecrire(projet):
    avant = {f: f.read_text(encoding="utf-8") for f in projet.rglob("*") if f.is_file()}
    r = calculer(projet, "--essai", "reprend = bas; nouveaux_clients_par_mois = nouveaux_clients_par_mois + 1",
                 "--essai", "reprend = essai 1; prix_mensuel = 80;")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "| Indicateur | bas | essai 1 | essai 2 |" in r.stdout
    assert "| Clients au mois 12 | 24 | 36 | 36 |" in r.stdout
    assert "| Chiffre d'affaires du mois 12 | 1 200 | 1 800 | 2 880 |" in r.stdout
    assert "- **essai 1** (reprend **bas**) : `nouveaux_clients_par_mois` = nouveaux_clients_par_mois + 1 (3).\n" in r.stdout
    assert "- **essai 2** (reprend **essai 1**) : `prix_mensuel` = 80.\n" in r.stdout
    assert {f: f.read_text(encoding="utf-8") for f in projet.rglob("*") if f.is_file()} == avant


def test_un_changement_se_repercute_dans_les_formules_du_scenario_de_depart(projet):
    # bas prend son prix dans prix_bas : changer prix_bas change donc le prix de bas, à tous les étages.
    r = calculer(projet, "--essai", "reprend = bas; prix_bas = 70",
                 "--essai", "reprend = essai 1; nouveaux_clients_par_mois = 1",
                 "--essai", "reprend = essai 2; prix_bas = prix_bas + 10")
    assert "| Chiffre d'affaires du mois 12 | 1 200 | 1 680 | 840 | 960 |" in r.stdout, r.stdout


def test_un_essai_sans_effet_est_signale(projet):
    r = calculer(projet, "--essai", "reprend = bas; prix_mensuel = 50", "--essai", "reprend = bas; prix_mensuel = 60")
    assert "« essai 1 » donne exactement les résultats de « bas »" in r.stdout
    assert "« essai 2 » donne exactement" not in r.stdout


@pytest.mark.parametrize("essai, message", [
    ("prix_mensuel 80", "« prix_mensuel 80 » est illisible"),
    ("prix = 80", "prix (scenarios · essai 1)"),
    ("reprend = gtm; prix_mensuel = 80", "« gtm » n'est pas un scénario du modèle"),
    ("reprend = bas", "donne les hypothèses qui changent"),
])
def test_un_essai_mal_ecrit_est_explique(projet, essai, message):
    r = calculer(projet, "--essai", essai)
    assert r.returncode == 1
    assert message in r.stdout, r.stdout


def test_le_besoin_de_financement_est_le_creux_de_tresorerie(projet):
    hypotheses = HYPOTHESES.replace("cout_fixe_mensuel:\n  valeur: 150", "cout_fixe_mensuel:\n  valeur: 1000") \
                           .replace("budget_depart:\n  valeur: 1000", "budget_depart:\n  valeur: 0")
    ecrire(projet, {"business/hypotheses.yaml": hypotheses})
    r = calculer(projet)
    assert r.returncode == 0, r.stdout
    # Résultats : −800, −600, −400, −200, 0, +200… : creux de −2 000 au mois 4, équilibre au mois 5.
    assert "équilibre : mois 5, trésorerie la plus basse −2 000 EUR (mois 4), besoin de financement 2 000 EUR" in r.stdout


def test_les_departs_de_clients_sont_retires_chaque_mois(projet):
    hypotheses = HYPOTHESES.replace("churn_mensuel:\n  valeur: 0", "churn_mensuel:\n  valeur: 0.5") \
                           .replace("nouveaux_clients_par_mois:\n  valeur: 2", "nouveaux_clients_par_mois:\n  valeur: 10")
    ecrire(projet, {"business/hypotheses.yaml": hypotheses})
    assert calculer(projet).returncode == 0
    clients = [float(l["clients"]) for l in mois(projet)[:3]]
    assert clients == [10, 15, 17.5]


def test_les_clients_signes_comptent_aussi_ceux_qui_sont_partis(projet):
    ecrire(projet, {"business/hypotheses.yaml": HYPOTHESES.replace("churn_mensuel:\n  valeur: 0", "churn_mensuel:\n  valeur: 0.5")})
    assert calculer(projet).returncode == 0
    texte = (projet / "etudes/finance/previsionnel.md").read_text(encoding="utf-8")
    # 2 par mois pendant 12 mois : 24 signés, dont il reste 4 quand la moitié part chaque mois.
    assert "| Clients signés en 12 mois | 24 | 24 |\n| Clients au mois 12 | 4 | 4 |\n" in texte


def test_les_types_de_lignes(projet):
    modele = MODELE.replace("""couts:
  - nom: Hébergement
    mensuel: cout_fixe_mensuel
""", """  - nom: Commission
    par_client_par_mois: 10
    a_partir_du_mois: 3
couts:
  - nom: Frais de paiement
    part_du_chiffre_affaires: 0.1
  - nom: Juriste
    ponctuel: 300
    au_mois: 2
  - nom: Acquisition
    par_nouveau_client: 5
""")
    ecrire(projet, {"etudes/finance/modele.yaml": modele})
    r = calculer(projet)
    assert r.returncode == 0, r.stdout
    m1, m2, m3 = mois(projet)[:3]
    assert float(m1["revenu_commission"]) == 0 and float(m3["revenu_commission"]) == 60
    assert float(m3["chiffre_affaires"]) == 660
    assert float(m3["cout_frais_de_paiement"]) == 66
    assert float(m1["cout_juriste"]) == 0 and float(m2["cout_juriste"]) == 300
    assert float(m1["cout_acquisition"]) == 10


def test_les_hypotheses_les_plus_influentes_viennent_en_premier(projet):
    assert calculer(projet).returncode == 0
    texte = (projet / "etudes/finance/previsionnel.md").read_text(encoding="utf-8")
    section = texte[texte.index("## Sensibilité"):texte.index("## Hypothèses utilisées")]
    assert section.index("`prix_mensuel`") < section.index("`cout_fixe_mensuel`")
    assert "`budget_depart`" not in section  # la trésorerie de départ ne change pas le résultat


def test_une_hypothese_inconnue_est_signalee_sans_rien_ecrire(projet):
    ecrire(projet, {"etudes/finance/modele.yaml": MODELE.replace("mensuel: cout_fixe_mensuel",
                                                                  "mensuel: cout_hebergement")})
    r = calculer(projet)
    assert r.returncode == 1
    assert "cout_hebergement" in r.stdout and "absentes de business/hypotheses.yaml" in r.stdout
    assert not (projet / "etudes/finance/previsionnel.md").exists()


@pytest.mark.parametrize("expression", [
    "__import__('os').system('touch {dossier}/intrus')",
    "prix_mensuel.real",
    "open('{dossier}/intrus', 'w')",
    "'texte'",
])
def test_une_expression_hors_calcul_simple_est_refusee(projet, expression):
    expression = expression.format(dossier=projet)
    ecrire(projet, {"etudes/finance/modele.yaml": MODELE.replace("par_client_par_mois: prix_mensuel",
                                                                  f'par_client_par_mois: "{expression}"')})
    r = calculer(projet)
    assert r.returncode == 1, r.stdout
    assert not (projet / "intrus").exists()


def test_min_max_et_le_mois_sont_permis(projet):
    ecrire(projet, {"etudes/finance/modele.yaml": MODELE.replace(
        "nouveaux_par_mois: nouveaux_clients_par_mois", "nouveaux_par_mois: min(mois, 3)")})
    assert calculer(projet).returncode == 0
    assert [float(l["nouveaux_clients"]) for l in mois(projet)[:4]] == [1, 2, 3, 3]


def test_ceil_arrondit_au_nombre_entier_superieur(projet):
    ecrire(projet, {"etudes/finance/modele.yaml": MODELE.replace(
        "nouveaux_par_mois: nouveaux_clients_par_mois", "nouveaux_par_mois: ceil(nouveaux_clients_par_mois / 3 * mois)")})
    assert calculer(projet).returncode == 0
    # 2/3, 4/3 puis 2 exactement : un entier ne passe pas au suivant à cause des arrondis de calcul.
    assert [float(l["nouveaux_clients"]) for l in mois(projet)[:3]] == [1, 2, 2]


@pytest.mark.parametrize("modele, message", [
    (MODELE.replace("devise: EUR\n", ""), "devise"),
    (MODELE.replace("  churn_mensuel: churn_mensuel\n", "  churn: churn_mensuel\n"), "clé inconnue"),
    (MODELE.replace("    par_client_par_mois: prix_mensuel\n", "    par_clients: prix_mensuel\n"), "clé inconnue"),
    (MODELE.replace("scenarios:\n  bas:", "scenarios:\n  central:"), "central"),
    (MODELE.replace("churn_mensuel: churn_mensuel", "churn_mensuel: 1.5"), "entre 0 et 1"),
    (MODELE + "  a_deux:\n    reprend: gmt\n    prix_mensuel: 80\n", "« gmt » n'est pas un scénario du modèle"),
    (MODELE + "  a_deux:\n    reprend: bas\n", "donne les hypothèses qui changent"),
    (MODELE + "  a:\n    reprend: b\n    prix_mensuel: 80\n  b:\n    reprend: a\n    prix_mensuel: 90\n", "en boucle"),
    (MODELE.replace("scenarios:\n  bas:\n    prix_mensuel: prix_bas", "scenarios: [bas]"), "scenarios doit donner un nom"),
])
def test_un_modele_mal_forme_est_explique(projet, modele, message):
    ecrire(projet, {"etudes/finance/modele.yaml": modele})
    r = calculer(projet)
    assert r.returncode == 1
    assert message in r.stdout, r.stdout


def test_une_hypothese_non_chiffree_est_refusee(projet):
    ecrire(projet, {"business/hypotheses.yaml": HYPOTHESES.replace("prix_mensuel:\n  valeur: 100",
                                                                    "prix_mensuel:\n  valeur: à définir")})
    r = calculer(projet)
    assert r.returncode == 1 and "prix_mensuel" in r.stdout


def test_la_simulation_n_ecrit_rien_et_un_nouveau_calcul_le_dit(projet):
    r = calculer(projet, "--simulation")
    assert r.returncode == 0 and "rien n'a été écrit" in r.stdout
    assert not (projet / "etudes/finance/previsionnel.md").exists()
    assert "créé : etudes/finance/previsionnel.md" in calculer(projet).stdout
    assert "remplacé : etudes/finance/previsionnel.md" in calculer(projet).stdout


def test_sans_modele_le_message_dit_quoi_faire(projet):
    (projet / "etudes/finance/modele.yaml").unlink()
    r = calculer(projet)
    assert r.returncode == 1 and "écris d'abord la structure du modèle" in r.stdout


def test_un_dossier_hors_projet_donne_le_code_2(tmp_path):
    assert calculer(tmp_path).returncode == 2
