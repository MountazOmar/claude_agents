"""Tests du calcul de la première version (skill premiere-version de la vague produit).

Lancement, depuis la racine de la base : uv run --with pytest pytest -q tests
"""

import json
import re
import subprocess
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]
SKILL = RACINE / "plugins/produit/skills/premiere-version"
SCRIPT = SKILL / "scripts/premiere_version.py"

DOCUMENT = """# Première version

Un texte écrit avant.

<!-- version : remplie par premiere_version.py -->
<!-- fin de la version -->

Un texte écrit après.
"""
TEMPS = {"heures_par_semaine": 10, "part_temps_vente": 0.5, "semaines_premiere_version": 10}


def fonction(quand="v1", **autres):
    champs = {"nom": "Noter un vélo", "quand": quand, "etapes": ["P-1"], "preuve": ["E-01"], "raison": "rien à suivre sans elle"}
    champs |= {"v1": {"heures": [4, 10]}, "a-la-main": {"comment": "au comptoir"},
               "plus-tard": {"revient_si": "2 ateliers la demandent"}}.get(quand, {})
    return {cle: valeur for cle, valeur in (champs | autres).items() if valeur is not None}


BASE = {
    "client": "Ateliers de vélos",
    "promesse": "Vos clients savent quand leur vélo est prêt",
    "attendue_par": ["E-01", "E-02", "E-03"],
    "parcours": {"P-1": "L'atelier note le vélo", "P-2": "Le client est prévenu"},
    "fonctions": {"F-01": fonction(), "F-02": fonction(nom="Prévenir le client", etapes=["P-2"], heures=[6, 20]),
                  "F-03": fonction("plus-tard", nom="Application mobile", preuve="pari", heures=[60, 120])},
    "test": {"avec": "les ateliers E-01 à E-03", "reussi_si": "2 ateliers sur 3 y notent tout pendant 4 semaines",
             "sinon": "je retourne en voir cinq", "semaines": 4},
}


@pytest.fixture
def projet(tmp_path):
    for dossier in ("produit", "business"):
        (tmp_path / dossier).mkdir()
    (tmp_path / "projet.yaml").write_text('nom: "Vélo Prêt"\n', encoding="utf-8")
    (tmp_path / "produit/premiere-version.md").write_text(DOCUMENT, encoding="utf-8")
    ecrire_temps(tmp_path)
    return tmp_path


def en_yaml(valeur):
    return json.dumps(valeur, ensure_ascii=False)  # une valeur JSON est aussi du YAML


def ecrire_temps(projet, statut="décidé", **valeurs):
    (projet / "business/hypotheses.yaml").write_text(
        "".join(f"{nom}: {{valeur: {v}, statut: {statut}}}\n" for nom, v in (TEMPS | valeurs).items() if v is not None),
        encoding="utf-8")


def ecrire(projet, fonctions=None, debut="", **champs):
    """La version de base, avec ses fonctions modifiées (None retire) et ses autres champs remplacés."""
    donnees = {cle: valeur for cle, valeur in (BASE | champs).items() if valeur is not None}
    lignes = [f"{cle}: {en_yaml(valeur)}" for cle, valeur in donnees.items() if cle != "fonctions"] + ["fonctions:"]
    lignes += [f"  {ident}: {en_yaml(f)}" for ident, f in (donnees["fonctions"] | (fonctions or {})).items() if f]
    if debut:
        lignes.append(f"debut: {debut}")
    (projet / "produit/fonctions.yaml").write_text("\n".join(lignes) + "\n", encoding="utf-8")


def lancer(projet, *options):
    return subprocess.run(["uv", "run", "--quiet", str(SCRIPT), "--dossier", str(projet), *options],
                          capture_output=True, text=True)


def reussir(projet, *options):
    r = lancer(projet, *options)
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout


def a_corriger(projet, *options):
    avant = (projet / "produit/premiere-version.md").read_text(encoding="utf-8")
    r = lancer(projet, *options)
    assert r.returncode == 1, r.stdout + r.stderr
    assert "rien n'a été écrit" in r.stdout
    assert (projet / "produit/premiere-version.md").read_text(encoding="utf-8") == avant
    return r.stdout


def verdict(sortie):
    return re.search(r"\*\*Verdict : (.+?)\.\*\*", sortie).group(1)


# --- Verdict ---------------------------------------------------------------

def test_prouvee_attendue_et_dans_le_temps_elle_est_prete(projet):
    ecrire(projet)
    sortie = reussir(projet)
    assert verdict(sortie) == "prête à construire"
    assert "Engagés à s'en servir** : E-01, E-02, E-03" in sortie


def test_au_dela_de_la_limite_elle_est_trop_grosse_et_dit_combien_retirer(projet):
    ecrire(projet, {"F-02": fonction(etapes=["P-2"], heures=[20, 49])})
    sortie = reussir(projet)
    assert verdict(sortie) == "trop grosse"
    assert "elle prend 12 semaines pour une limite de 10 : retire au moins 9 h" in sortie


def test_une_limite_que_le_fondateur_n_a_pas_choisie_se_dit(projet):
    ecrire(projet, {"F-02": fonction(etapes=["P-2"], heures=[20, 49])})
    ecrire_temps(projet, statut="estimé")
    sortie = reussir(projet)
    assert "elle prend 12 semaines pour une limite proposée de 10 : retire" in sortie
    assert "**5 à 12 semaines**, pour une limite proposée de 10." in sortie


def test_a_la_limite_exacte_elle_tient(projet):
    ecrire(projet, {"F-02": fonction(etapes=["P-2"], heures=[20, 40])})
    assert verdict(reussir(projet)) == "prête à construire"


def test_trop_de_fonctions_c_est_trop_gros_meme_si_les_heures_tiennent(projet):
    ecrire(projet, {f"F-{n}": fonction(heures=[1, 2]) for n in range(10, 17)})
    sortie = reussir(projet)
    assert verdict(sortie) == "trop grosse"
    assert "9 fonctions à construire, 8 au plus" in sortie


def test_huit_fonctions_passent(projet):
    ecrire(projet, {f"F-{n}": fonction(heures=[1, 2]) for n in range(10, 16)})
    assert verdict(reussir(projet)) == "prête à construire"


@pytest.mark.parametrize("engages, message", [
    ([], "aucun client ne s'est engagé à s'en servir, il en faut 3"),
    (["E-01"], "1 client s'est engagé à s'en servir, il en faut 3"),
    (["E-01", "E-02"], "2 clients se sont engagés à s'en servir, il en faut 3"),
    (["E-01", "E-02", "E-02"], "2 clients se sont engagés à s'en servir, il en faut 3"),
])
def test_trop_peu_de_clients_l_attendent(projet, engages, message):
    ecrire(projet, attendue_par=engages)
    sortie = reussir(projet)
    assert verdict(sortie) == "à montrer d'abord"
    assert message in sortie


def test_personne_ne_l_attend_se_dit(projet):
    ecrire(projet, attendue_par=None)
    assert "Engagés à s'en servir** : personne pour l'instant" in reussir(projet)


def test_un_pari_se_montre_avant_de_se_construire(projet):
    ecrire(projet, {"F-01": fonction(preuve="pari")})
    sortie = reussir(projet)
    assert verdict(sortie) == "à montrer d'abord"
    assert "F-01 : un pari, personne n'en a parlé" in sortie


def test_une_preuve_lue_sur_le_web_ne_suffit_pas(projet):
    ecrire(projet, {"F-01": fonction(preuve=["S-014"]), "F-02": fonction(etapes=["P-2"], preuve=["S-014", "E-02"])})
    sortie = reussir(projet)
    assert verdict(sortie) == "à montrer d'abord"
    assert "- F-01 : lu sur le web, aucun client ne l'a confirmé." in sortie


def test_une_fonction_indispensable_n_a_pas_besoin_de_preuve_ni_d_etape(projet):
    ecrire(projet, {"F-04": fonction(nom="Se connecter", preuve="indispensable", etapes=None, heures=[2, 5])})
    assert verdict(reussir(projet)) == "prête à construire"


def test_indispensable_ne_cache_pas_un_pari_sur_le_parcours(projet):
    ecrire(projet, {"F-01": fonction(preuve="indispensable")})
    assert "F-01 · preuve : « indispensable » ne vaut que pour ce que le client ne vient pas chercher" in a_corriger(projet)


def test_sans_preuve_et_trop_grosse_les_deux_sont_dits(projet):
    ecrire(projet, {"F-02": fonction(etapes=["P-2"], heures=[20, 49], preuve="pari")}, attendue_par=[])
    sortie = reussir(projet)
    assert verdict(sortie) == "à montrer d'abord, et trop grosse"
    ordre = [sortie.index(morceau) for morceau in ("Une maquette", "à choisir une autre limite", "aucun client ne s'est engagé",
                                                   "F-02 : un pari", "retire au moins 9 h")]
    assert ordre == sorted(ordre)


# --- Temps -----------------------------------------------------------------

def test_le_temps_de_vente_ne_sert_pas_a_construire(projet):
    ecrire(projet)
    sortie = reussir(projet)
    assert "Total : **10 à 30 h**" in sortie
    assert "Avec 10 h par semaine, moins 50 % pour les clients, il reste 5 h pour construire : **2 à 6 semaines**, " \
           "pour une limite de 10." in sortie
    assert "ta réponse au bout de 6 à 10 semaines" in sortie


@pytest.mark.parametrize("nom", TEMPS)
def test_sans_le_temps_du_fondateur_elle_reste_a_chiffrer(projet, nom):
    ecrire(projet)
    ecrire_temps(projet, **{nom: None})
    sortie = reussir(projet)
    assert verdict(sortie) == "à chiffrer"
    assert f"il manque `{nom}` dans business/hypotheses.yaml" in sortie


def test_le_calendrier_part_de_la_date_de_debut(projet):
    ecrire(projet, debut="2027-03-18")
    assert "En commençant le 18 mars 2027, un client l'a entre les mains entre le 1er avril 2027 et le 29 avril 2027." in reussir(projet)


def test_une_valeur_impossible_est_refusee(projet):
    ecrire(projet)
    ecrire_temps(projet, part_temps_vente=1.5)
    assert "part_temps_vente : « 1.5 » n'est pas un nombre possible ici" in a_corriger(projet)


def test_le_modele_financier_trop_optimiste_est_signale(projet):
    ecrire(projet)
    ecrire_temps(projet, delai_produit_mois=1)
    assert "le modèle financier compte 1 mois avant le premier client payant" in reussir(projet)
    ecrire_temps(projet, delai_produit_mois=2)
    assert "modèle financier" not in reussir(projet)


# --- Fonctions livrées -----------------------------------------------------

def test_un_depassement_se_reporte_sur_le_reste(projet):
    ecrire(projet, {"F-01": fonction(heures=[4, 10], heures_reelles=15)})
    sortie = reussir(projet)
    assert "livrée en 15 (prévu : 4 à 10)" in sortie
    assert "Total : **24 à 45 h**, dont 15 déjà passées. Ce qui est livré a pris 1,5 fois le haut de son estimation" in sortie
    assert "**5 à 9 semaines**" in sortie


def test_un_total_corrige_n_a_pas_de_decimales(projet):
    ecrire(projet, {"F-01": fonction(heures=[4, 9], heures_reelles=20)})
    assert "Total : **34 à 65 h**, dont 20 déjà passées. Ce qui est livré a pris 2,2 fois" in reussir(projet)


@pytest.mark.parametrize("reelles", [10, 7, 1])
def test_livrer_dans_les_temps_ou_plus_vite_ne_change_pas_le_reste(projet, reelles):
    ecrire(projet, {"F-01": fonction(heures=[4, 10], heures_reelles=reelles)})
    sortie = reussir(projet)
    assert f"Total : **{6 + reelles} à {20 + reelles} h**, dont {reelles} déjà passées. Avec 10 h" in sortie


def test_un_depassement_peut_la_rendre_trop_grosse(projet):
    ecrire(projet, {"F-01": fonction(heures=[4, 10], heures_reelles=20)})
    sortie = reussir(projet)
    assert verdict(sortie) == "trop grosse"
    assert "elle prend 12 semaines pour une limite de 10 : retire au moins 10 h" in sortie


def test_les_signaux_ne_portent_que_sur_ce_qui_reste(projet):
    ecrire(projet, {"F-01": fonction(heures=[30, 32], heures_reelles=20), "F-02": fonction(etapes=["P-2"], heures=[2, 6])})
    assert "À surveiller" not in reussir(projet)


def test_tout_livre_c_est_au_test_de_repondre(projet):
    ecrire(projet, {"F-01": fonction(heures_reelles=15), "F-02": fonction(etapes=["P-2"], heures=[6, 20], heures_reelles=22.5)},
           attendue_par=[])
    sortie = reussir(projet)
    assert verdict(sortie) == "construite"
    assert "Total : **37,5 h** passées, pour 10 à 30 prévues." in sortie
    assert "il en faut 3" not in sortie


@pytest.mark.parametrize("fonctions, message", [
    ({"F-01": fonction(heures_reelles=0)}, "F-01 · heures_reelles : donne le temps passé"),
    ({"F-01": fonction(heures_reelles="beaucoup")}, "F-01 · heures_reelles : donne le temps passé"),
    ({"F-03": fonction("plus-tard", heures_reelles=4)}, "F-03 · heures_reelles : seule une fonction « quand: v1 »"),
])
def test_des_heures_reelles_impossibles_sont_refusees(projet, fonctions, message):
    ecrire(projet, fonctions)
    assert message in a_corriger(projet)


def test_une_fonction_livree_ne_se_deplace_plus(projet):
    ecrire(projet, {"F-01": fonction(heures_reelles=15)})
    assert "F-01 est déjà livrée, ses heures sont passées" in a_corriger(projet, "--essai", "F-01=plus-tard")


# --- Ce qui se lit ---------------------------------------------------------

def test_chaque_fonction_est_rangee_dans_son_tableau(projet):
    ecrire(projet, {"F-05": fonction("a-la-main", nom="Encaisser", etapes=["P-2"]),
                    "F-06": fonction("jamais", nom="Gérer le stock", etapes=None, preuve=None)})
    sortie = reussir(projet)
    parties = {titre: sortie.index(titre) for titre in ("Ce qu'on construit", "Ce qui se fait à la main", "Ce qui attend",
                                                         "Ce qu'on ne fera pas", "Le test qui décide")}
    assert list(parties.values()) == sorted(parties.values())
    assert parties["Ce qu'on construit"] < sortie.index("F-01 · Noter") < sortie.index("F-02 · Prévenir") < parties["Ce qui se fait à la main"]
    assert parties["Ce qui se fait à la main"] < sortie.index("F-05 · Encaisser") < parties["Ce qui attend"]
    assert parties["Ce qui attend"] < sortie.index("F-03 · Application mobile") < parties["Ce qu'on ne fera pas"]
    assert parties["Ce qu'on ne fera pas"] < sortie.index("F-06 · Gérer le stock") < parties["Le test qui décide"]
    assert "| P-2 · Le client est prévenu | F-02, F-05 (à la main) |" in sortie


def test_a_la_main_s_ecrit_avec_ou_sans_accents(projet):
    ecrire(projet, {"F-05": fonction("a-la-main", nom="Encaisser") | {"quand": "à la main"}})
    assert "F-05 · Encaisser" in reussir(projet)


def test_une_barre_verticale_ne_casse_pas_le_tableau(projet):
    ecrire(projet, {"F-01": fonction(nom="Noter | corriger")})
    assert "Noter \\| corriger" in reussir(projet)


def test_un_point_final_ne_se_double_pas(projet):
    ecrire(projet, test=BASE["test"] | {"reussi_si": "2 ateliers sur 3 paient.", "sinon": "j'arrête."})
    assert "- Réussi si 2 ateliers sur 3 paient.\n- Sinon : j'arrête.\n" in reussir(projet)


def test_le_service_utilise_est_dit(projet):
    ecrire(projet, {"F-02": fonction(nom="Prévenir le client", etapes=["P-2"], avec="un envoi de SMS")})
    assert "F-02 · Prévenir le client (avec un envoi de SMS)" in reussir(projet)


# --- Ce qui se refuse ------------------------------------------------------

@pytest.mark.parametrize("fonctions, message", [
    ({"F-01": fonction(quand="bientôt")}, "F-01 · quand : « bientôt » n'est pas prévu"),
    ({"F-01": fonction(etapes=["P-9"])}, "F-01 · etapes : P-9 n'est pas dans le parcours"),
    ({"F-01": fonction(etapes=None)}, "F-01 · etapes : dis quelle étape du parcours elle fait passer"),
    ({"F-01": fonction(preuve=None)}, "F-01 · preuve : cite des entretiens et des sources"),
    ({"F-01": fonction(preuve=["le fondateur"])}, "F-01 · preuve : cite des entretiens et des sources"),
    ({"F-01": fonction(raison=None)}, "F-01 · raison : il manque ce qui la met là"),
    ({"F-01": fonction(nom="x" * 81)}, "F-01 · nom : 81 caractères, 80 au plus"),
    ({"F-01": fonction(raison="x" * 161)}, "F-01 · raison : 161 caractères, 160 au plus"),
    ({"F-01": fonction(heures=None)}, "F-01 · heures : donne une fourchette"),
    ({"F-01": fonction(heures=[9, 4])}, "F-01 · heures : donne une fourchette"),
    ({"F-01": fonction(heures=6)}, "F-01 · heures : donne une fourchette"),
    ({"F-01": fonction(effort=3)}, "F-01 : clé inconnue « effort »"),
    ({"F-05": fonction("a-la-main", comment=None)}, "F-05 · comment : il manque qui le fait"),
    ({"F-03": fonction("plus-tard", revient_si=None)}, "F-03 · revient_si : il manque le fait qui la ferait revenir"),
    ({"F1": fonction()}, "F1 : l'identifiant s'écrit F-01"),
    ({"F-01": "Noter un vélo"}, "F-01 : décris la fonction avec nom, quand"),
])
def test_une_fonction_mal_decrite_est_refusee(projet, fonctions, message):
    ecrire(projet, fonctions)
    assert message in a_corriger(projet)


@pytest.mark.parametrize("champs, message", [
    ({"client": None}, "client : il manque le client de départ"),
    ({"promesse": None}, "promesse : il manque ce qu'il obtient"),
    ({"parcours": {"P-1": "tout"}}, "parcours : 1 étape(s). Il en faut de 2 à 8"),
    ({"parcours": {f"P-{n}": "étape" for n in range(1, 10)}}, "parcours : 9 étape(s). Il en faut de 2 à 8"),
    ({"parcours": {"P-1": "L'atelier note", "P-2": "Le client est prévenu", "3": "Il vient"}}, "parcours · 3 : une étape s'écrit"),
    ({"attendue_par": ["le gérant"]}, "attendue_par : cite les entretiens"),
    ({"debut": "bientôt"}, "debut : écris une date"),
    ({"test": None}, "test : il manque le test qui décide"),
    ({"test": BASE["test"] | {"reussi_si": "les ateliers sont contents"}}, "reussi_si : fixe un seuil en chiffres"),
    ({"test": BASE["test"] | {"semaines": 0}}, "semaines : donne la durée du test"),
    ({"test": BASE["test"] | {"sinon": ""}}, "sinon : il manque ce que tu feras"),
    ({"equipe": "moi"}, "clé inconnue « equipe »"),
])
def test_une_version_incomplete_est_refusee(projet, champs, message):
    ecrire(projet, **champs)
    assert message in a_corriger(projet)


def test_une_etape_que_rien_ne_fait_passer_est_refusee(projet):
    ecrire(projet, {"F-02": fonction("plus-tard", etapes=["P-2"], heures=[6, 20])})
    assert "P-2 : rien ne fait passer cette étape" in a_corriger(projet)


def test_une_etape_faite_a_la_main_est_couverte(projet):
    ecrire(projet, {"F-02": fonction("a-la-main", etapes=["P-2"])})
    assert "| P-2 · Le client est prévenu | F-02 (à la main) |" in reussir(projet)


def test_tout_a_la_main_il_n_y_a_rien_a_construire(projet):
    ecrire(projet, {"F-01": fonction("a-la-main"), "F-02": fonction("a-la-main", etapes=["P-2"])})
    assert "aucune fonction n'a « quand: v1 »" in a_corriger(projet)


def test_deux_fonctions_du_meme_nom_sont_refusees(projet):
    ecrire(projet)
    chemin = projet / "produit/fonctions.yaml"
    chemin.write_text(chemin.read_text(encoding="utf-8").replace("  F-02:", "  F-01:"), encoding="utf-8")
    assert "« F-01 » figure deux fois, la seconde effacerait la première" in a_corriger(projet)


def test_un_yaml_illisible_dit_ou_regarder(projet):
    (projet / "produit/fonctions.yaml").write_text('client: "Ateliers\npromesse: x\n', encoding="utf-8")
    sortie = a_corriger(projet)
    assert re.search(r"fonctions\.yaml:\d+ : illisible", sortie) and "guillemets droits" in sortie


def test_un_fichier_dans_un_autre_encodage_est_dit(projet):
    ecrire(projet)
    chemin = projet / "produit/fonctions.yaml"
    chemin.write_text(chemin.read_text(encoding="utf-8"), encoding="cp1252")
    assert "Enregistre-le en UTF-8" in a_corriger(projet)


# --- Signaux ---------------------------------------------------------------

def test_les_signaux_ne_bloquent_pas(projet):
    ecrire(projet, {"F-04": fonction(preuve="indispensable", etapes=None, heures=[8, 17]), "F-02": fonction(etapes=["P-2"], heures=[2, 6]),
                    "F-03": None})
    sortie = reussir(projet)
    assert verdict(sortie) == "prête à construire"
    assert "17 h sur 33 vont à ce que le client ne voit pas" in sortie
    assert "F-04 : plus de 16 h, à découper" in sortie
    assert "rien n'est laissé de côté" in sortie


def test_pas_de_signal_sans_raison(projet):
    ecrire(projet, {"F-02": fonction(etapes=["P-2"], heures=[6, 16])})
    assert "À surveiller" not in reussir(projet)


@pytest.mark.parametrize("heures, signalee", [([14, 16], True), ([10, 16], False), ([8, 12], False), ([7, 8], False), ([9, 9], True)])
def test_une_fourchette_trop_etroite_est_signalee(projet, heures, signalee):
    ecrire(projet, {"F-02": fonction(etapes=["P-2"], heures=heures)})
    assert ("F-02 : une fourchette bien étroite" in reussir(projet)) == signalee


# --- Essais ----------------------------------------------------------------

def test_un_essai_compare_sans_rien_ecrire(projet):
    ecrire(projet)
    avant = {f: f.read_bytes() for f in projet.rglob("*") if f.is_file()}
    sortie = reussir(projet, "--essai", "F-03=v1; F-01=a-la-main")
    assert "| Heures | 10 à 30 | 66 à 140 |" in sortie
    assert "| Semaines | 2 à 6 | 14 à 28 |" in sortie
    assert "| Verdict | prête à construire | à montrer d'abord, et trop grosse |" in sortie
    assert {f: f.read_bytes() for f in projet.rglob("*") if f.is_file()} == avant


def test_plusieurs_essais_s_ajoutent(projet):
    """Répétée, l'option ne garderait que sa dernière valeur : un « tout ajouter » paraîtrait petit."""
    ecrire(projet, {"F-04": fonction("plus-tard", heures=[1, 2])})
    ensemble = reussir(projet, "--essai", "F-03=v1; F-04=v1")
    assert "| Heures | 10 à 30 | 71 à 152 |" in ensemble
    assert reussir(projet, "--essai", "F-03=v1", "--essai", "F-04=v1") == ensemble


def test_un_essai_sur_une_idee_sans_preuve_la_compte_comme_un_pari(projet):
    ecrire(projet, {"F-03": fonction("plus-tard", preuve=None, heures=[1, 2])})
    assert "F-03 : un pari, personne n'en a parlé" in reussir(projet, "--essai", "F-03=v1")


def test_un_essai_dit_l_etape_qu_il_casse(projet):
    ecrire(projet)
    sortie = reussir(projet, "--essai", "F-02=plus-tard")
    assert "plus rien ne fait passer P-2, le client s'arrête là" in sortie
    assert "| Verdict | prête à construire | incomplète |" in sortie


@pytest.mark.parametrize("essai, message", [
    ("F-42=v1", "F-42 n'est pas dans produit/fonctions.yaml"),
    ("F-01=demain", "« F-01=demain » ne se comprend pas"),
    ("F-05=v1", "F-05 n'a pas d'estimation"),
])
def test_un_essai_impossible_est_explique(projet, essai, message):
    ecrire(projet, {"F-05": fonction("a-la-main", nom="Encaisser")})
    assert message in a_corriger(projet, "--essai", essai)


# --- Document --------------------------------------------------------------

def test_le_texte_autour_des_tableaux_est_garde(projet):
    ecrire(projet)
    assert "est à jour" in reussir(projet)
    texte = (projet / "produit/premiere-version.md").read_text(encoding="utf-8")
    assert texte.startswith("# Première version\n\nUn texte écrit avant.\n") and texte.endswith("Un texte écrit après.\n")
    assert "F-01 · Noter un vélo" in texte
    assert "était déjà à jour" in reussir(projet)
    assert (projet / "produit/premiere-version.md").read_text(encoding="utf-8") == texte


def test_la_simulation_n_ecrit_rien(projet):
    ecrire(projet)
    assert "Simulation" in reussir(projet, "--simulation")
    assert (projet / "produit/premiere-version.md").read_text(encoding="utf-8") == DOCUMENT


def test_sans_document_le_script_dit_quoi_ecrire(projet):
    ecrire(projet)
    (projet / "produit/premiere-version.md").unlink()
    sortie = reussir(projet)
    assert "n'existe pas encore" in sortie and "<!-- fin de la version -->" in sortie
    assert not (projet / "produit/premiere-version.md").exists()


@pytest.mark.parametrize("contenu", ["# Sans repères\n", DOCUMENT + DOCUMENT])
def test_sans_ses_deux_reperes_le_document_n_est_pas_touche(projet, contenu):
    ecrire(projet)
    (projet / "produit/premiere-version.md").write_text(contenu, encoding="utf-8")
    r = lancer(projet)
    assert r.returncode == 1 and "n'a pas été modifié" in r.stdout
    assert (projet / "produit/premiere-version.md").read_text(encoding="utf-8") == contenu


def test_un_identifiant_disparu_du_texte_est_signale(projet):
    ecrire(projet)
    (projet / "produit/premiere-version.md").write_text(DOCUMENT.replace("Un texte écrit avant.", "Voir F-01, F-42 et P-7."), encoding="utf-8")
    sortie = reussir(projet)
    assert "cite F-42 et P-7, qui n'existe pas" in sortie
    assert "F-42" not in reussir(projet).split("À revoir")[0]


def test_un_document_trop_long_est_signale(projet):
    ecrire(projet)
    chemin = projet / "produit/premiere-version.md"
    chemin.write_text(DOCUMENT + "mot " * 680, encoding="utf-8")
    assert "hors tableaux" not in reussir(projet)
    chemin.write_text(DOCUMENT + "mot " * 700, encoding="utf-8")
    assert "710 mots hors tableaux, 700 au plus" in reussir(projet)


def test_hors_d_un_projet_ou_sans_fonctions_le_code_est_2(tmp_path, projet):
    assert lancer(projet).returncode == 2
    ailleurs = tmp_path.parent / "ailleurs"
    ailleurs.mkdir(exist_ok=True)
    r = lancer(ailleurs)
    assert r.returncode == 2 and "/socle:nouveau-projet" in r.stdout


# --- Méthode ---------------------------------------------------------------

def test_l_exemple_de_la_methode_est_valide(projet):
    """Claude recopie cette forme : si elle ne passe plus, chaque projet commence par une erreur."""
    methode = (SKILL / "references/methode-premiere-version.md").read_text(encoding="utf-8")
    exemple = re.search(r"^```yaml\n(client:.*?)^```", methode, re.MULTILINE | re.DOTALL).group(1)
    (projet / "produit/fonctions.yaml").write_text(exemple, encoding="utf-8")
    assert verdict(reussir(projet)) == "à montrer d'abord"
    document = re.search(r"^```markdown\n(# Première version.*?)^```", methode, re.MULTILINE | re.DOTALL).group(1)
    (projet / "produit/premiere-version.md").write_text(document, encoding="utf-8")
    assert "est à jour" in reussir(projet)
