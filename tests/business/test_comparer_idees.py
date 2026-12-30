"""Tests de la comparaison d'idées (skill evaluer-idees).

Le script déclare ses dépendances (PEP 723) : les tests le lancent avec uv run, comme le skill.
Lancement, depuis la racine de la base : uv run --with pytest pytest -q tests
"""

import re
import subprocess
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]
SKILL = RACINE / "plugins/business/skills/evaluer-idees"
SCRIPT = SKILL / "scripts/comparer_idees.py"

# 12 heures par semaine font 52 heures par mois, dont 26 pour la vente : les calculs se vérifient à la main.
MOYENS = """fondateur:
  heures_par_semaine: {valeur: 12, source: "fondateur : « douze heures »"}
  revenu_mensuel_vise: {valeur: 1000, source: "fondateur"}
  delai_revenu_vise_mois: {valeur: 11, source: "fondateur"}
  part_temps_vente: {valeur: 0.5, source: "fondateur"}
  connait: "sa sœur est fleuriste"
"""
DOCUMENT = """# Quelle idée étudier d'abord ?

Un texte écrit avant.

<!-- classement : rempli par comparer_idees.py -->
<!-- fin du classement -->

Un texte écrit après, avec 42 mots de fin.
"""
SANS_DEPART = "0.000001"  # écrit en toutes lettres : YAML lit 1e-06 comme un texte


def fiche(*sources):
    lignes = "".join(f"| {s} | Page {s} | https://exemple.org/{s} | 2026-10 | 2026-12-01 | forte | test |\n" for s in sources)
    return ("# Fiche\n\n## Sources\n\n| ID | Titre | Lien | Publiée le | Consultée le | Fiabilité | Utilisée pour |\n"
            "|---|---|---|---|---|---|---|\n" + lignes)


def idee(ident, source, *, prix=100, prospects=100000, vente="distance", notes=(2, 2, 2, 2, 2), confiance="moyenne",
         raison="constaté", **chiffres):
    """Une idée à deux signatures par mois, une première version en un mois, et presque aucun départ."""
    valeurs = {"prix_mensuel": prix, "taille_segment_depart": prospects, "heures_premiere_version": 52,
               "heures_par_nouveau_client": 13, "part_du_segment_par_an": 0.01, "churn_mensuel": SANS_DEPART, **chiffres}
    texte = f"  {ident}:\n    nom: \"Idée {ident}\"\n    vente: {vente}\n    chiffres:\n"
    for nom, valeur in valeurs.items():
        if valeur is not None:
            texte += f"      {nom}: {{valeur: {valeur}, statut: sourcé, source: \"[{source}]\"}}\n"
    texte += "    notes:\n"
    for critere, note in zip(("probleme", "paiement", "acces", "place", "realisation"), notes):
        preuve = f"{raison} [{source}]" if note in (0, 3) or confiance == "forte" else raison
        texte += f"      {critere}: {{note: {note}, confiance: {confiance}, raison: \"{preuve}\"}}\n"
    return texte


@pytest.fixture
def dossier(tmp_path):
    (tmp_path / "fiches").mkdir()
    return tmp_path


def ecrire(dossier, *idees, moyens=MOYENS, entete="devise: EUR\n"):
    (dossier / "idees.yaml").write_text(entete + moyens + "idees:\n" + "".join(idees), encoding="utf-8")
    for texte in idees:
        ident = texte.split(":", 1)[0].strip()
        sources = sorted(set(re.findall(r"S-\d{3,}", texte)))
        (dossier / "fiches" / f"{ident}.md").write_text(fiche(*sources), encoding="utf-8")


def lancer(dossier, *options):
    return subprocess.run(["uv", "run", "--quiet", str(SCRIPT), "--dossier", str(dossier), *options],
                          capture_output=True, text=True)


def ligne_de(sortie, idee, tableau):
    """Les cellules de la ligne d'une idée dans le n-ième tableau (0 : classement, 1 : calcul, 2 : notes)."""
    lignes = [l for l in sortie.splitlines() if l.startswith("|") and f"Idée {idee} " in l]
    return [c.strip() for c in lignes[tableau].strip("|").split("|")]


# ---------------------------------------------------------------------------
# Le calcul
# ---------------------------------------------------------------------------

def test_le_calcul_se_refait_a_la_main(dossier):
    """Un mois de développement, puis dix mois à deux signatures : vingt clients à 100 €."""
    ecrire(dossier, idee("a", "S-101"), idee("b", "S-201", prix=30))
    sortie = lancer(dossier).stdout
    assert ligne_de(sortie, "a", 1)[2:] == ["100 €", "mois 2", "20", "10", "2 000 €"]
    assert ligne_de(sortie, "a", 0)[3:] == ["200 %", "rien dans ce calcul"]
    assert ligne_de(sortie, "b", 1)[2:] == ["30 €", "mois 2", "20", "34", "600 €"]
    assert ligne_de(sortie, "b", 0)[3:] == ["60 %", "ton temps"]


def test_les_departs_reduisent_les_clients(dossier):
    """Avec 10 % de départs par mois, 2 × (1 − 0,9^10) / 0,1 = 13 clients au lieu de 20."""
    ecrire(dossier, idee("a", "S-101", churn_mensuel=0.1), idee("b", "S-201"))
    sortie = lancer(dossier).stdout
    assert ligne_de(sortie, "a", 1)[4] == "13"
    assert ligne_de(sortie, "b", 1)[4] == "20"


def test_les_prospects_bornent_le_rythme_des_ventes(dossier):
    """Six cents prospects à 1 % par an donnent un client tous les deux mois, quel que soit le temps."""
    ecrire(dossier, idee("a", "S-101", prospects=600), idee("b", "S-201"))
    sortie = lancer(dossier).stdout
    assert ligne_de(sortie, "a", 1)[4] == "5"
    assert ligne_de(sortie, "a", 0)[4] == "les prospects"


@pytest.mark.parametrize("prospects", [600, 100000])
def test_plus_de_temps_ne_donne_jamais_moins_de_clients(dossier, prospects):
    clients = []
    for heures in (6, 12, 24, 48):
        ecrire(dossier, idee("a", "S-101", prospects=prospects, churn_mensuel=0.06), idee("b", "S-201"),
               moyens=MOYENS.replace("valeur: 12,", f"valeur: {heures},"))
        clients.append(int(ligne_de(lancer(dossier).stdout, "a", 1)[4]))
    assert clients == sorted(clients)


def test_une_premiere_version_trop_longue_ne_laisse_rien_vendre(dossier):
    ecrire(dossier, idee("a", "S-101", heures_premiere_version=600), idee("b", "S-201"))
    sortie = lancer(dossier).stdout
    assert ligne_de(sortie, "a", 0)[0] == "éliminée"
    assert ligne_de(sortie, "a", 0)[4] == "la première version"
    assert ligne_de(sortie, "a", 1)[3:5] == ["aucun", "0,0"]


def test_les_reperes_remplacent_les_taux_absents(dossier):
    """À 20 € en libre-service, le repère de départ est de 6 % ; à 600 €, de 2,2 %."""
    sans_taux = dict(heures_par_nouveau_client=None, part_du_segment_par_an=None, churn_mensuel=None)
    ecrire(dossier, idee("a", "S-101", prix=20, vente="libre-service", **sans_taux),
           idee("b", "S-201", prix=600, vente="libre-service", **sans_taux))
    sortie = lancer(dossier).stdout
    signatures = 26 / 10
    for nom, depart in (("a", 0.06), ("b", 0.022)):
        attendu = signatures * (1 - (1 - depart) ** 10) / depart
        assert ligne_de(sortie, nom, 1)[4] == str(round(attendu))


def test_un_petit_metier_en_libre_service_reste_borne(dossier):
    """L'exemple de reperes.md : 600 cabinets en libre-service font 12 clients par an, donc 10 en dix mois de vente."""
    reperes = (SKILL / "references/reperes.md").read_text(encoding="utf-8")
    assert "600 cabinets en libre-service font 12 nouveaux clients par an" in reperes
    ecrire(dossier, idee("a", "S-101", vente="libre-service", prospects=600, heures_par_nouveau_client=1,
                         part_du_segment_par_an=None), idee("b", "S-201"))
    sortie = lancer(dossier).stdout
    assert ligne_de(sortie, "a", 1)[4] == "10"
    assert ligne_de(sortie, "a", 0)[4] == "les prospects"


def test_les_seuils_donnent_le_prix_qui_atteint_l_objectif(dossier):
    """Une idée vendue au prix annoncé par --seuils atteint l'objectif, à l'arrondi près."""
    ecrire(dossier)
    lignes = [l for l in lancer(dossier, "--seuils").stdout.splitlines() if "`" in l]
    assert len(lignes) == 3
    for ligne in lignes:
        cellules = [c.strip() for c in ligne.strip("|").split("|")]
        vente = re.search(r"`(.+)`", cellules[0]).group(1)
        prix = int(cellules[2].replace(" ", "").rstrip("€"))
        ecrire(dossier, idee("a", "S-101", prix=prix, vente=vente, heures_premiere_version=150, prospects=10**9,
                             heures_par_nouveau_client=None, part_du_segment_par_an=None, churn_mensuel=None))
        part = int(ligne_de(lancer(dossier).stdout, "a", 0)[3].rstrip(" %"))
        assert 90 <= part <= 110, vente


def test_les_seuils_marchent_sans_idee(dossier):
    (dossier / "idees.yaml").write_text("devise: EUR\n" + MOYENS, encoding="utf-8")
    resultat = lancer(dossier, "--seuils")
    assert resultat.returncode == 0
    assert "en visite" in resultat.stdout


def test_une_autre_devise_demande_son_cours(dossier):
    """200 dirhams valent moins de 25 € : c'est la bande de prix la plus basse qui s'applique."""
    ecrire(dossier, idee("a", "S-101", prix=200, churn_mensuel=None), entete="devise: MAD\n")
    resultat = lancer(dossier)
    assert resultat.returncode == 1
    assert "un_euro_vaut" in resultat.stdout
    ecrire(dossier, idee("a", "S-101", prix=200, churn_mensuel=None),
           entete='devise: MAD\nun_euro_vaut: {valeur: 10, statut: estimé, source: "test"}\n')
    sortie = lancer(dossier).stdout
    assert ligne_de(sortie, "a", 1)[2] == "200 MAD"
    assert ligne_de(sortie, "a", 1)[4] == str(round(2 * (1 - 0.94 ** 10) / 0.06))


# ---------------------------------------------------------------------------
# Le classement
# ---------------------------------------------------------------------------

def test_le_total_compte_double_les_quatre_premiers_criteres(dossier):
    ecrire(dossier, idee("a", "S-101", notes=(3, 1, 2, 3, 1)), idee("b", "S-201", notes=(1, 1, 1, 3, 3)))
    sortie = lancer(dossier).stdout
    assert ligne_de(sortie, "a", 0)[:3] == ["1", "Idée a", "22"]  # 2 × (3 + 1 + 2 + 3) + 3 + 1
    assert ligne_de(sortie, "b", 0)[:3] == ["2", "Idée b", "18"]  # 2 × (1 + 1 + 1 + 3) + 3 + 3
    assert ligne_de(sortie, "a", 2)[1:] == ["3", "1", "2", "3", "3", "1"]


@pytest.mark.parametrize("prix, note", [(12, "0"), (13, "0,5"), (17, "1"), (24, "1"), (26, "1,5"), (34, "2"),
                                        (49, "2,5"), (51, "3"), (500, "3")])
def test_la_note_objectif_suit_la_part_atteinte(dossier, prix, note):
    """Avec vingt clients, 50 € font tout l'objectif. La note suit la part, par demi-points, et tombe à 0 sous un quart."""
    ecrire(dossier, idee("a", "S-101", prix=prix), idee("b", "S-201"))
    assert ligne_de(lancer(dossier).stdout, "a", 2)[4] == note


def test_un_zero_elimine_quel_que_soit_le_total(dossier):
    ecrire(dossier, idee("a", "S-101", notes=(3, 3, 3, 3, 0), raison="certification obligatoire"),
           idee("b", "S-201", notes=(1, 1, 1, 1, 1)))
    sortie = lancer(dossier).stdout
    assert ligne_de(sortie, "b", 0)[0] == "1"
    assert ligne_de(sortie, "a", 0)[:3] == ["éliminée", "Idée a", "—"]
    assert "**Idée a** : Réalisation, certification obligatoire [S-101]." in sortie


def test_a_egalite_la_part_de_l_objectif_departage(dossier):
    ecrire(dossier, idee("a", "S-101", prix=60), idee("b", "S-201", prix=90))
    sortie = lancer(dossier).stdout
    assert ligne_de(sortie, "b", 0)[0] == "1"
    assert "se valent" in sortie


def test_aucune_idee_ne_tient(dossier):
    ecrire(dossier, idee("a", "S-101", prix=1), idee("b", "S-201", notes=(0, 1, 1, 1, 1)))
    resultat = lancer(dossier)
    assert resultat.returncode == 0
    assert "Aucune idée ne reste" in resultat.stdout


def test_une_note_fragile_qui_renverse_est_signalee(dossier):
    """Un point d'écart : un cran de moins sur un critère double suffit, sauf si la note est sûre."""
    premiere = idee("a", "S-101", notes=(2, 2, 2, 2, 2))
    seconde = idee("b", "S-201", notes=(2, 2, 2, 2, 1))
    ecrire(dossier, premiere, seconde)
    sortie = lancer(dossier).stdout
    assert "**Problème** de « Idée a » : si la note baissait de 2 à 1, « Idée b » passerait devant." in sortie
    ecrire(dossier, idee("a", "S-101", confiance="forte"), idee("b", "S-201", notes=(2, 2, 2, 2, 1), confiance="forte"))
    sortie = lancer(dossier).stdout
    assert "si la note" not in sortie


def test_sans_renversement_la_note_la_moins_sure_est_nommee(dossier):
    ecrire(dossier, idee("a", "S-101", notes=(3, 3, 3, 3, 3)), idee("b", "S-201", notes=(1, 1, 1, 1, 1)))
    sortie = lancer(dossier).stdout
    assert "Aucune note ne change à elle seule la première place" in sortie
    assert "Problème (3, confiance moyenne) : teste-la d'abord" in sortie


def test_une_note_de_un_peu_sure_menace_d_eliminer(dossier):
    ecrire(dossier, idee("a", "S-101", notes=(3, 3, 3, 3, 1)), idee("b", "S-201", notes=(1, 1, 1, 1, 1)))
    assert "**Réalisation** de « Idée a » : si la note tombait de 1 à 0, l'idée serait éliminée." in lancer(dossier).stdout


def test_le_prix_plancher_de_la_premiere_idee(dossier):
    """À 60 €, vingt clients passent l'objectif de 1 000 €. Sous 50 €, la première perd un point et se fait rattraper."""
    ecrire(dossier, idee("a", "S-101", prix=60, confiance="forte"),
           idee("b", "S-201", notes=(2, 2, 2, 2, 1), confiance="forte"))
    assert "en dessous de 50 € par mois au lieu de 60 €, elle ne serait plus seule en tête" in lancer(dossier).stdout


def test_a_egalite_de_points_une_baisse_de_prix_fait_passer_derriere(dossier):
    ecrire(dossier, idee("a", "S-101", prix=60, confiance="forte"), idee("b", "S-201", prix=55, confiance="forte"))
    assert "en dessous de 50 € par mois au lieu de 60 €, « Idée b » passerait devant" in lancer(dossier).stdout


def test_la_version_prudente_vaut_aussi_quand_les_prospects_limitent(dossier):
    """Six cents prospects font cinq clients, donc 500 €. Deux fois plus difficile : 250 €."""
    ecrire(dossier, idee("a", "S-101", prospects=600), idee("b", "S-201", prix=26, notes=(1, 1, 1, 1, 1)))
    assert "« Idée a » donnerait 250 € par mois" in lancer(dossier).stdout


def test_les_seuils_disent_l_effort_de_vente_par_mois(dossier):
    """26 heures de vente par mois : 2,6 clients en visite, à 25 visites chacun."""
    ecrire(dossier, idee("a", "S-101"))
    sortie = lancer(dossier, "--seuils").stdout
    assert "| 65 visites |" in sortie
    assert "| 150 conversations |" in sortie
    assert "| 650 visiteurs |" in sortie


def test_ce_qu_il_faudrait_pour_atteindre_l_objectif(dossier):
    """Vingt clients à 40 € font 80 % de l'objectif : 50 €, ou 14 mois au lieu de 11."""
    ecrire(dossier, idee("a", "S-101", prix=40), idee("b", "S-201", prix=20))
    sortie = lancer(dossier).stdout
    assert "un prix de 50 € par mois au lieu de 40 €" in sortie
    assert "14 mois au lieu de 11" in sortie
    assert re.search(r"\b15 heures par semaine au lieu de 12", sortie)


def test_la_version_prudente_double_l_effort(dossier):
    """Deux fois plus de contacts par client : dix clients au lieu de vingt."""
    ecrire(dossier, idee("a", "S-101"), idee("b", "S-201", prix=30))
    assert "donnerait 1 000 € par mois, soit 100 % de l'objectif" in lancer(dossier).stdout


# ---------------------------------------------------------------------------
# Les contrôles
# ---------------------------------------------------------------------------

def corriger(dossier, avant, apres):
    chemin = dossier / "idees.yaml"
    texte = chemin.read_text(encoding="utf-8")
    assert avant in texte
    chemin.write_text(texte.replace(avant, apres, 1), encoding="utf-8")
    return lancer(dossier)


@pytest.mark.parametrize("avant, apres, message", [
    ("probleme: {note: 2, confiance: moyenne, raison: \"constaté\"}",
     "probleme: {note: 3, confiance: moyenne, raison: \"tout le monde en rêve\"}", "a · probleme : une note de 3 se prouve"),
    ("probleme: {note: 2, confiance: moyenne, raison: \"constaté\"}",
     "probleme: {note: 2, confiance: forte, raison: \"évident\"}", "a · probleme : une confiance forte se prouve"),
    ("note: 2", "note: 4", "la note est 0, 1, 2 ou 3"),
    ("note: 2, confiance: moyenne", "note: 2, confiance: haute", "la confiance est faible, moyenne ou forte"),
    ("source: \"[S-101]\"", "source: \"au jugé\"", "un chiffre sourcé cite sa source"),
    ("source: \"[S-101]\"", "source: \"[S-199]\"", "S-199 n'est défini dans aucune fiche ni aucune carte"),
    ("prix_mensuel:", "prix:", "prix : ce chiffre n'est pas connu"),
    ("prix_mensuel:", "prix:", "prix_mensuel : ce chiffre manque"),
    ("valeur: 100,", "valeur: \"100 €\",", "la valeur doit être un nombre positif"),
    ("churn_mensuel: {valeur: 0.000001,", "churn_mensuel: {valeur: 5,", "écris une proportion entre 0 et 1"),
    ("vente: distance", "vente: internet", "choisis visite, distance, libre-service"),
    ("    nom:", "    titre:", "clé inconnue « titre »"),
    ("  heures_par_semaine:", "  heures:", "heures_par_semaine : ce chiffre manque"),
    ("      place:", "      objectif: {note: 3, confiance: forte, raison: \"fondateur\"}\n      place:",
     "retire cette note, le script la calcule"),
])
def test_ce_qui_est_faux_est_refuse(dossier, avant, apres, message):
    (dossier / "comparaison.md").write_text(DOCUMENT, encoding="utf-8")
    ecrire(dossier, idee("a", "S-101"), idee("b", "S-201"))
    resultat = corriger(dossier, avant, apres)
    assert resultat.returncode == 1
    assert message in resultat.stdout
    assert (dossier / "comparaison.md").read_text(encoding="utf-8") == DOCUMENT


def test_la_parole_du_fondateur_est_une_preuve(dossier):
    ecrire(dossier, idee("a", "S-101"), idee("b", "S-201"))
    resultat = corriger(dossier, "acces: {note: 2, confiance: moyenne, raison: \"constaté\"}",
                        "acces: {note: 3, confiance: forte, raison: \"fondatrice : sa sœur est fleuriste\"}")
    assert resultat.returncode == 0


def test_une_fiche_absente_ou_mal_formee(dossier):
    ecrire(dossier, idee("a", "S-101"), idee("b", "S-201"))
    (dossier / "fiches/a.md").unlink()
    (dossier / "fiches/b.md").write_text("| S-201 | Titre | https://exemple.org |\n", encoding="utf-8")
    sortie = lancer(dossier).stdout
    assert "fiches/a.md est introuvable" in sortie
    assert "S-201 : 3 colonnes au lieu de 7" in sortie


def test_un_identifiant_pour_deux_sources(dossier):
    ecrire(dossier, idee("a", "S-101"), idee("b", "S-201"))
    autre = fiche("S-201").replace("S-201", "S-101", 1).replace("Page S-201", "Autre page")
    (dossier / "fiches/b.md").write_text(fiche("S-201") + autre, encoding="utf-8")
    assert "S-101 désigne déjà une autre source, dans fiches/a.md" in lancer(dossier).stdout


def test_tous_les_problemes_sont_signales_ensemble(dossier):
    ecrire(dossier, idee("a", "S-101", notes=(2, 2)), idee("b", "S-201", vente="porte"))
    sortie = lancer(dossier).stdout
    assert "À corriger (4)" in sortie  # trois notes manquantes et une façon de vendre inconnue


def test_sans_fichier_d_idees(dossier):
    assert lancer(dossier).returncode == 2


# ---------------------------------------------------------------------------
# L'écriture dans comparaison.md
# ---------------------------------------------------------------------------

def test_seul_le_classement_change(dossier):
    ecrire(dossier, idee("a", "S-101"), idee("b", "S-201", prix=30))
    document = dossier / "comparaison.md"
    document.write_text(DOCUMENT, encoding="utf-8")
    assert "classement mis à jour" in lancer(dossier).stdout
    texte = document.read_text(encoding="utf-8")
    avant, apres = DOCUMENT.split("<!-- fin du classement -->")
    assert texte.startswith(avant)
    assert texte.endswith("<!-- fin du classement -->" + apres)
    assert "| 1 | Idée a | 26 | 200 % | rien dans ce calcul |" not in texte  # 2 × (2 + 2 + 2 + 3) + 2 + 2 = 22
    assert "| 1 | Idée a | 22 | 200 % | rien dans ce calcul |" in texte
    assert "était déjà à jour" in lancer(dossier).stdout
    assert document.read_text(encoding="utf-8") == texte


def test_un_nouveau_calcul_remplace_l_ancien(dossier):
    document = dossier / "comparaison.md"
    document.write_text(DOCUMENT, encoding="utf-8")
    ecrire(dossier, idee("a", "S-101"), idee("b", "S-201", prix=30))
    lancer(dossier)
    ecrire(dossier, idee("a", "S-101", prix=20), idee("b", "S-201", prix=30))
    lancer(dossier)
    texte = document.read_text(encoding="utf-8")
    assert texte.count("| Rang |") == 1
    assert "200 %" not in texte


@pytest.mark.parametrize("document", ["# Sans classement\n", DOCUMENT + DOCUMENT])
def test_un_document_sans_ses_deux_lignes_reste_intact(dossier, document):
    ecrire(dossier, idee("a", "S-101"), idee("b", "S-201"))
    (dossier / "comparaison.md").write_text(document, encoding="utf-8")
    resultat = lancer(dossier)
    assert resultat.returncode == 1
    assert "<!-- fin du classement -->" in resultat.stdout
    assert (dossier / "comparaison.md").read_text(encoding="utf-8") == document


def test_la_simulation_n_ecrit_rien(dossier):
    ecrire(dossier, idee("a", "S-101"), idee("b", "S-201"))
    (dossier / "comparaison.md").write_text(DOCUMENT, encoding="utf-8")
    assert "| 1 | Idée a |" in lancer(dossier, "--simulation").stdout
    assert (dossier / "comparaison.md").read_text(encoding="utf-8") == DOCUMENT


# ---------------------------------------------------------------------------
# Les références du skill
# ---------------------------------------------------------------------------

def test_les_reperes_citent_des_sources_definies():
    texte = (SKILL / "references/reperes.md").read_text(encoding="utf-8")
    definies = set(re.findall(r"^\| (S-\d{3}) \|", texte, re.MULTILINE))
    citees = set(re.findall(r"\[(S-\d{3})\]", texte))
    assert citees == definies


def test_l_exemple_de_la_grille_est_valide(dossier):
    """L'exemple donné au modèle passe les contrôles du script : les deux ne peuvent pas diverger."""
    texte = (SKILL / "references/noter-les-idees.md").read_text(encoding="utf-8")
    exemple = re.search(r"^```yaml\n(.*?)^```", texte, re.MULTILINE | re.DOTALL).group(1)
    (dossier / "idees.yaml").write_text(exemple, encoding="utf-8")
    (dossier / "fiches/devis-artisans.md").write_text(fiche("S-101", "S-102", "S-103", "S-104"), encoding="utf-8")
    resultat = lancer(dossier)
    assert resultat.returncode == 0, resultat.stdout
    assert "Relance des devis pour artisans" in resultat.stdout


def test_le_cas_d_essai_est_bien_forme():
    cas = SKILL / "evals/compare-des-idees-etudiees/files"
    assert lancer(cas, "--seuils").returncode == 0
    for chemin in (cas / "fiches").glob("*.md"):
        texte = chemin.read_text(encoding="utf-8")
        definies = set(re.findall(r"^\| (S-\d{3}) \|", texte, re.MULTILINE))
        assert set(re.findall(r"\[(S-\d{3})\]", texte)) <= definies, chemin.name
