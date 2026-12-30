"""Tests du contrôle des spécifications (skill specifications de la vague produit).

La base est l'exemple de la méthode : s'il cesse d'être valide, tout échoue. Chaque test y change ce qui l'intéresse.

Lancement, depuis la racine de la base : uv run --with pytest pytest -q tests
"""

import re
import subprocess
from pathlib import Path

import pytest

from aides_maquette import SKILL as PROTOTYPE
from aides_maquette import VELOS, ecrire as ecrire_maquette

RACINE = Path(__file__).resolve().parents[2]
SKILL = RACINE / "plugins/produit/skills/specifications"
SCRIPT = SKILL / "scripts/specifications.py"


def exemple_de(reference, langue):
    return re.findall(rf"```{langue}\n(.*?)```", (SKILL / "references" / reference).read_text(encoding="utf-8"), re.DOTALL)[0]


DOMAINE, F01 = exemple_de("modeliser.md", "yaml"), exemple_de("regles-et-exemples.md", "gherkin")
DOCUMENT = "# Le domaine\n\nUn texte écrit avant.\n\n<!-- domaine : rempli par specifications.py -->\n<!-- fin du domaine -->\n\nEt après.\n"
FONCTIONS = """client: "Ateliers de vélos"
promesse: "Vos clients savent quand leur vélo est prêt"
attendue_par: [E-01, E-02, E-05]
parcours: {P-1: "L'atelier note le vélo", P-2: "Il le marque comme prêt", P-3: "Le client est prévenu"}
fonctions:
  F-01: {nom: "Noter un vélo en quinze secondes, sur un téléphone", quand: v1, etapes: [P-1], preuve: [E-02], raison: "x", heures: [5, 10]}
  F-02: {nom: "Marquer un vélo comme prêt", quand: v1, etapes: [P-2], preuve: [E-02], raison: "x", heures: [2, 4]}
  F-03: {nom: "Prévenir le client", quand: a-la-main, etapes: [P-3], preuve: [E-01], raison: "x", comment: "le réparateur l'envoie"}
  F-04: {nom: "Se connecter", quand: v1, preuve: indispensable, raison: "x", heures: [2, 5]}
  F-05: {nom: "Application mobile", quand: plus-tard, preuve: pari, raison: "x", revient_si: "2 ateliers la demandent"}
test: {avec: "trois ateliers", reussi_si: "2 ateliers sur 3 y notent tout", sinon: "je retourne en voir cinq", semaines: 4}
"""
TEMPS = "".join(f"{nom}: {{valeur: {v}, statut: décidé}}\n" for nom, v in
                {"heures_par_semaine": 10, "part_temps_vente": 0.5, "semaines_premiere_version": 10}.items())
F02 = """# language: fr
Fonctionnalité: F-02 · Marquer un vélo comme prêt

  Règle: R-03 · Seul un vélo en cours se marque comme prêt
    S'applique à : MarquerPret
    D'après : E-02

    Exemple: il est en cours
      Étant donné « Gazelle bleu » en cours
      Quand l'atelier le marque comme prêt
      Alors « Gazelle bleu » est prêt

    Exemple: il est déjà rendu
      Étant donné « Gazelle bleu » rendu
      Quand l'atelier le marque comme prêt
      Alors « Gazelle bleu » reste rendu
"""


@pytest.fixture
def projet(tmp_path):
    for chemin, contenu in {
        "projet.yaml": 'nom: "Vélo Prêt"\n', "produit/fonctions.yaml": FONCTIONS, "business/hypotheses.yaml": TEMPS,
        "business/sources.md": "| S-014 | Une loi |\n", "etudes/clients/entretiens/E-02-atelier.md": "# E-02\n",
        "produit/decisions.md": "## 2026-12-20 · Un vélo rendu reste rendu\n", "produit/domaine.md": DOCUMENT,
    }.items():
        (tmp_path / chemin).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / chemin).write_text(contenu, encoding="utf-8")
    ecrire_maquette(tmp_path, VELOS)
    modeliser(tmp_path)
    decrire(tmp_path)
    return tmp_path


def changer(texte, remplacements):
    for avant, apres in remplacements:
        assert avant in texte, avant
        texte = texte.replace(avant, apres, 1)
    return texte


def modeliser(projet, *remplacements):
    (projet / "produit/domaine.yaml").write_text(changer(DOMAINE, remplacements), encoding="utf-8")


def decrire(projet, *remplacements, texte=F01, nom="F-01-noter-un-velo.feature"):
    chemin = projet / "produit/specifications" / nom
    chemin.parent.mkdir(exist_ok=True)
    chemin.write_text(changer(texte, remplacements), encoding="utf-8")


def fonctions(projet, *remplacements):
    (projet / "produit/fonctions.yaml").write_text(changer(FONCTIONS, remplacements), encoding="utf-8")


def motifs(projet, contenu):
    (projet / "produit/design").mkdir(exist_ok=True)
    (projet / "produit/design/systeme.yaml").write_text(f"motifs: {contenu}\n", encoding="utf-8")


def sans_maquette(projet):
    (projet / "produit/maquette/maquette.html").unlink()
    modele = projet / "produit/domaine.yaml"
    modele.write_text(re.sub(r", ecrans: \[[^]]*\]", "", modele.read_text(encoding="utf-8")), encoding="utf-8")


def lancer(projet, *options):
    return subprocess.run(["uv", "run", "--quiet", str(SCRIPT), "--dossier", str(projet), *options], capture_output=True, text=True)


def reussir(projet, *options):
    r = lancer(projet, *options)
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout


def a_corriger(projet):
    """Les remarques, une par ligne."""
    r = lancer(projet)
    assert r.returncode == 1, r.stdout + r.stderr
    assert "rien n'a été écrit" in r.stdout
    assert (projet / "produit/domaine.md").read_text(encoding="utf-8") == DOCUMENT
    return [ligne[2:] for ligne in r.stdout.splitlines() if ligne.startswith("- ")]


def une_seule(projet, attendu):
    remarques = a_corriger(projet)
    assert len(remarques) == 1 and attendu in remarques[0], remarques


def etat(sortie, fonction):
    return re.search(rf"^- {fonction} · .*? : (.+)$", sortie, re.MULTILINE)[1]


def signaux(sortie):
    return re.search(r"^À surveiller \(\d+\)\n((?:- .*\n)+)", sortie, re.MULTILINE)[1] if "À surveiller" in sortie else ""


def zone(projet):
    reussir(projet)
    return (projet / "produit/domaine.md").read_text(encoding="utf-8")


# --- L'exemple de la méthode, et le document -------------------------------

def test_l_exemple_de_la_methode_est_valide_et_sans_signal(projet):
    sortie = reussir(projet)
    assert etat(sortie, "F-01") == "prête à coder"
    assert [etat(sortie, f) for f in ("F-02", "F-03", "F-04")] == ["à détailler"] * 3
    assert "Règles : 2, dont 1 supposée, 1 de bon sens." in sortie
    assert signaux(sortie) == ""


def test_le_document_garde_ce_qui_entoure_les_tableaux(projet):
    contenu = zone(projet)
    assert contenu.startswith("# Le domaine\n\nUn texte écrit avant.\n") and contenu.endswith("\nEt après.\n")
    assert "était déjà à jour" in reussir(projet)
    assert (projet / "produit/domaine.md").read_text(encoding="utf-8") == contenu


def test_le_document_montre_le_modele(projet):
    contenu = zone(projet)
    assert "[F-01 · Noter un vélo en quinze secondes, sur un téléphone](specifications/F-01-noter-un-velo.feature) | 2 |" in contenu
    assert "| 1 supposée, 1 de bon sens | 5 | 5 à 10 | prête à coder |" in contenu
    assert "NoterVelo[NoterVelo]:::commande --> VeloNote([VeloNote]):::evenement" in contenu
    assert "VeloPret --> PreparerMessage{{PreparerMessage}}:::politique" in contenu
    assert "Reparation_groupe -.-> VelosDuJour[/VelosDuJour/]:::vue" in contenu
    assert "| P-2 | l'atelier | MarquerPret (F-02) | Reparation | VeloPret : l'heure | #velo |" in contenu
    assert "Les noms du code sont en français." in contenu


def test_un_meme_geste_peut_servir_deux_fonctions(projet):
    modeliser(projet, ("NoterVelo: {fonction: F-01", "NoterVelo: {fonction: [F-02, F-01]"))
    assert "| P-1, P-2 | l'atelier | NoterVelo (F-02, F-01) | Reparation |" in zone(projet)
    decrire(projet, texte=F02, nom="F-02-marquer.feature")
    assert etat(reussir(projet), "F-02") == "à compléter, aucune règle pour RendreVelo et VelosDuJour"  # R-01 décrit déjà NoterVelo


def test_les_gestes_refuses_selon_l_etat(projet):
    contenu = zone(projet)
    assert "Créé par NoterVelo (en cours). Il garantit R-01, R-02." in contenu
    assert "| Commande | si en cours | si prêt | si rendu |" in contenu
    assert "| MarquerPret | → prêt | refusée | refusée |" in contenu
    assert "| RendreVelo | → rendu | → rendu | refusée |" in contenu
    assert "On n'en sort plus : rendu." in contenu
    assert "Reparation refuse : MarquerPret si prêt ou rendu ; RendreVelo si rendu" in reussir(projet, "--simulation")


def test_le_document_montre_aussi_les_vues_les_relations_et_ce_qui_est_a_surveiller(projet):
    modeliser(projet, ("pas: [terminé]}", "pas: [terminé], code: Ready}"), ("noter-erreur, premier-jour", "velo"), ('"une date"', ""))
    contenu = zone(projet)
    assert "| VelosDuJour | les vélos promis pour aujourd'hui ou en retard, le plus ancien d'abord | Reparation | #atelier | F-02 |" in contenu
    assert "| Acces | Atelier | couche anticorruption | l'identifiant de l'atelier, rien d'autre |" in contenu
    assert "| prêt (`Ready`) |" in contenu and "| promis |" in contenu
    assert "### À surveiller\n\n- F-01 : la maquette la montre dans" in contenu
    assert "- `promis_le` : —\n" in contenu


def test_un_seul_contexte_se_passe_de_relations(projet):
    modeliser(projet, (re.search(r"relations:.*?\n\n", DOMAINE, re.DOTALL)[0], ""))
    contenu = zone(projet)
    assert "### Les contextes" in contenu and "| Amont |" not in contenu


def test_les_donnees_personnelles_sont_a_faire_valider(projet):
    contenu = zone(projet)
    assert "| Reparation · telephone | prévenir le client ; effacé 3 mois après la remise |" in contenu
    assert "À faire valider par un professionnel." in contenu


def test_un_exemple_a_la_main_se_compte_a_part(projet):
    assert "| NoterVelo | bon sens | 3, dont 1 à la main |" in zone(projet)


def test_une_version_a_montrer_d_abord_se_dit_dans_le_document(projet):
    fonctions(projet, ("attendue_par: [E-01, E-02, E-05]\n", ""))
    assert "La première version est encore « à montrer d'abord »" in zone(projet)


def test_la_simulation_n_ecrit_rien(projet):
    assert "Simulation : rien n'a été écrit." in reussir(projet, "--simulation")
    assert (projet / "produit/domaine.md").read_text(encoding="utf-8") == DOCUMENT


def test_sans_document_il_dit_quoi_y_mettre(projet):
    (projet / "produit/domaine.md").unlink()
    assert "<!-- domaine : rempli par specifications.py -->\n<!-- fin du domaine -->" in reussir(projet)
    assert not (projet / "produit/domaine.md").exists()


def test_un_document_sans_les_deux_lignes_n_est_pas_touche(projet):
    (projet / "produit/domaine.md").write_text("# À moi\n", encoding="utf-8")
    r = lancer(projet)
    assert r.returncode == 1 and "une seule fois" in r.stdout
    assert (projet / "produit/domaine.md").read_text(encoding="utf-8") == "# À moi\n"


def test_le_texte_autour_ne_cite_que_ce_qui_existe_et_reste_court(projet):
    (projet / "produit/domaine.md").write_text(DOCUMENT + "R-01, R-44 et Q-09. " + "mot " * 600, encoding="utf-8")
    sortie = reussir(projet)
    assert "cite Q-09 et R-44, qui n'existe pas" in sortie
    assert re.search(r"compte 6\d\d mots hors tableaux, 600 au plus", sortie)


@pytest.mark.parametrize("fichier, attendu", [
    ("projet.yaml", "/socle:nouveau-projet"), ("produit/fonctions.yaml", "/produit:premiere-version"),
    ("produit/domaine.yaml", "à écrire d'abord")])
def test_ce_qui_manque_avant_de_commencer(projet, fichier, attendu):
    (projet / fichier).unlink()
    r = lancer(projet)
    assert r.returncode == 2 and attendu in r.stdout


# --- Où en est chaque fonction ---------------------------------------------

def test_une_commande_sans_regle_reste_a_completer(projet):
    decrire(projet, texte=F02, nom="F-02-marquer.feature")
    assert etat(reussir(projet), "F-02") == "à compléter, aucune règle pour RendreVelo et VelosDuJour"


def test_une_regle_de_l_agregat_vaut_pour_ses_commandes(projet):
    decrire(projet, ("S'applique à : MarquerPret", "S'applique à : Reparation, VelosDuJour"), texte=F02, nom="F-02-marquer.feature")
    assert etat(reussir(projet), "F-02") == "prête à coder"


def test_une_fonction_sans_metier_se_decrit_sur_son_contexte(projet):
    decrire(projet, ("F-02 · Marquer un vélo comme prêt", "F-04 · Se connecter"), ("S'applique à : MarquerPret", "S'applique à : Acces"),
            texte=F02, nom="F-04-se-connecter.feature")
    assert etat(reussir(projet), "F-04") == "prête à coder"


def test_une_question_bloque_jusqu_a_sa_reponse(projet):
    modeliser(projet, ("bloque: []", "bloque: [F-01]"))
    sortie = reussir(projet)
    assert etat(sortie, "F-01") == "à trancher : Q-01"
    assert "répond : fondateur ; bloque F-01" in sortie
    modeliser(projet, ("bloque: []", 'bloque: [F-01], reponse: "oui, avec une adresse", le: 2027-01-08'))
    sortie = reussir(projet)
    assert etat(sortie, "F-01") == "prête à coder"
    assert "1 racontée" in sortie and "supposée" not in sortie and "Q-01 ·" not in sortie
    assert "→ oui, avec une adresse (2027-01-08)" in (projet / "produit/domaine.md").read_text(encoding="utf-8")


def test_une_fonction_qui_a_ses_heures_reelles_est_livree(projet):
    fonctions(projet, ("heures: [5, 10]}", "heures: [5, 10], heures_reelles: 7}"))
    assert etat(reussir(projet), "F-01") == "livrée"


def test_une_fonction_a_la_main_n_apparait_que_si_le_logiciel_y_prend_part(projet):
    assert "F-03 ·" in reussir(projet)
    politique = re.search(r"politiques:\n.*?\n\n", DOMAINE, re.DOTALL)[0]
    modeliser(projet, (politique, ""))
    assert "F-03 ·" not in reussir(projet)


def test_les_prochains_numeros_sautent_ceux_qu_on_a_abandonnes(projet):
    assert "libres : R-03 et Q-02." in reussir(projet)
    (projet / "produit/decisions.md").write_text("## 2026-12-21 · R-07 abandonnée, réponse à Q-04\n", encoding="utf-8")
    assert "libres : R-08 et Q-05." in reussir(projet)


# --- D'où vient une règle --------------------------------------------------

@pytest.mark.parametrize("d_apres, compte", [
    ("E-02", "1 racontée"), ("E-02, Q-01", "1 supposée"), ("Q-01", "1 supposée"), ("Q-02", "1 décidée"), ("E-02, Q-02", "1 racontée"),
    ("S-014", "1 lue"), ("fondateur, 2026-12-20", "1 décidée"), ("Bon sens", "1 de bon sens"),
    ("M-01", "1 commune"), ("E-02, M-01", "1 racontée"), ("M-01, Q-01", "1 supposée")])
def test_ce_que_vaut_chaque_origine(projet, d_apres, compte):
    motifs(projet, "{M-01: {nom: Défaire}}")
    modeliser(projet, ("questions:\n", 'questions:\n  Q-02: {demande: "x ?", en_attendant: "y", qui: clients, reponse: "z", le: 2027-01-08}\n'))
    decrire(projet, ("D'après : E-02, Q-01", "D'après : S-014"), texte=F01[:F01.index("  Règle: R-02")])
    decrire(projet, ("D'après : E-02", f"D'après : {d_apres}"), texte=F02, nom="F-02-marquer.feature")
    contenu = zone(projet)
    assert re.search(rf"F-02 · Marquer un vélo comme prêt\]\(\S+\) \| 1 \| {compte} \|", contenu), contenu


@pytest.mark.parametrize("d_apres, attendu", [
    ("", "dis d'où vient cette règle"), ("l'usage", "dis d'où vient cette règle"), ("E-09", "E-09 n'a pas de notes"),
    ("S-999", "S-999 n'est pas dans business/sources.md"), ("Q-77", "Q-77 n'est pas dans les questions"),
    ("fondateur, 2026-12-24", "aucune décision du 2026-12-24"), ("M-07", "M-07 n'est pas dans les motifs de produit/design/systeme.yaml")])
def test_une_origine_se_retrouve_dans_le_projet(projet, d_apres, attendu):
    motifs(projet, "{M-01: {nom: Défaire}}")
    decrire(projet, ("D'après : E-02, Q-01", f"D'après : {d_apres}"))
    une_seule(projet, attendu)


@pytest.mark.parametrize("contenu", [None, "", "[M-01]", "3", '"M-01'])
def test_un_motif_cite_sans_design_system_lisible_est_signale(projet, contenu):
    if contenu is not None:
        motifs(projet, contenu)
    decrire(projet, ("D'après : E-02, Q-01", "D'après : M-01"))
    une_seule(projet, "M-01 n'est pas dans les motifs")


# --- Un modèle mal formé ---------------------------------------------------

NOTER = "NoterVelo: {fonction: F-01, qui: \"l'atelier\", vers: en cours, donne: VeloNote, ecrans: [noter, noter-erreur, premier-jour]}"
POLITIQUE = "{fonction: F-03, quand: VeloPret, alors:"


@pytest.mark.parametrize("avant, apres, attendu", [
    ("langue_du_code: fr", "langue: fr", "clé inconnue « langue »"),
    ("langue_du_code: fr", "langue_du_code: nl", "langue_du_code : dis dans quelle langue"),
    ("type: coeur ", "type: principal ", "type « principal » inconnu"),
    ("    contexte: Atelier\n", "    contexte: Garage\n", "contexte « Garage » inconnu"),
    ("vers: en cours", "vers: reçu", "reçu n'est pas dans les etats de Reparation"),
    ("de: en cours", "de: posé", "posé n'est pas dans les etats de Reparation"),
    ("vers: en cours, ", "", "dis où elle mène"),
    ("donne: VeloNote, ", "", "quel événement donne-t-elle"),
    ("donne: VeloNote", "donne: vélo noté", "comme « VeloNote »"),
    ("donne: VeloNote", "donne: NoterVelo", "ce nom désigne deux choses"),
    ("fonction: F-01, qui: \"l'atelier\"", "fonction: F-01", "personne ne la lance"),
    ("fonction: F-01", "fonction: F-77", "« F-77 » n'est pas dans produit/fonctions.yaml"),
    ("fonction: F-01", "fonction: [F-01, F-77]", "« F-77 » n'est pas dans produit/fonctions.yaml"),
    ("fonction: F-01, ", "", "NoterVelo : fonction : dis laquelle elle réalise"),
    ("fonction: F-01", "fonction: F-05", "F-05 est « plus tard » : ce qui attend ne se modélise pas"),
    (NOTER, "", "« Noter un vélo en quinze secondes, sur un téléphone » n'est nulle part dans le modèle"),
    (NOTER, "NoterVelo:", "attendu « NoterVelo: {…} »"),
    ("NoterVelo:", "NoterVélo:", "comme « NoterVelo »"),
    (POLITIQUE, POLITIQUE.replace("VeloPret", "VeloVendu"), "aucune commande ne donne cet événement"),
    ("alors: \"le message au client est écrit, l'atelier l'envoie de son téléphone\"", "alors: EcrireMessage", "n'est pas une commande"),
    ("depuis: [Reparation]", "depuis: [Velo]", "depuis : cite les agrégats"),
    ("  NumeroJoignable:", "  Reparation:", "ce nom désigne deux choses"),
    ("ecrans: [noter, ", "ecrans: [accueil, ", "#accueil n'est pas un écran de la maquette"),
    ("      telephone: \"prévenir le client ; effacé 3 mois après la remise\"", "      courriel: \"x\"", "« courriel » n'est pas dans ses donnees"),
    ("      telephone: \"prévenir le client ; effacé 3 mois après la remise\"", "      telephone:", "dis pourquoi on la garde"),
    ("type: couche anticorruption", "type: copinage", "type « copinage » inconnu"),
    ("aval: Atelier", "aval: Vente", "aval « Vente » n'est pas un contexte"),
    ("qui: fondateur", "qui: le voisin", "qui peut répondre"),
    ("bloque: []", "bloque: [F-77]", "« F-77 » n'est pas dans"),
    ("bloque: []", "bloque: [], reponse: oui", "une réponse porte sa date"),
    ("bloque: []", "bloque: [], reponse: oui, le: hier", "une réponse porte sa date"),
    ("  Q-01:", "  Question1:", "écris « Q-01: {"),
    ("langage:                       # contexte, puis mot : sens\n  Atelier:", "langage:\n  Garage:", "range chaque mot sous un contexte"),
    ("promis_le: \"une date\"\n", "promis_le: \"une date\"\n    cite: [Client]\n", "cite Client, qui n'est pas un agrégat"),
    ("donnees:\n      velo: \"sa marque et sa couleur, en quelques mots\"\n      telephone: \"NumeroJoignable\"\n      promis_le: \"une date\"",
     "donnees: [velo]", "donnees : écris « nom:"),
    ("    etats: [en cours, prêt, rendu]\n", "", "en cours n'est pas dans les etats de Reparation, qui n'en a pas"),
    ("    etats: [en cours, prêt, rendu]\n", "    etats: [en cours, rendu]\n", "prêt n'est pas dans les etats de Reparation (en cours, rendu)"),
    ("role: \"Suit chaque vélo confié, de son arrivée à sa remise\"", f"role: \"{'x' * 161}\"", "161 caractères, 160 au plus"),
    ("  Acces:\n    type: generique", "  Atelier:\n    type: generique", "« Atelier » figure deux fois"),
])
def test_un_modele_mal_forme_se_corrige(projet, avant, apres, attendu):
    modeliser(projet, (avant, apres))
    remarques = a_corriger(projet)
    assert any(attendu in r for r in remarques), remarques


def test_tout_ce_qui_est_a_corriger_se_dit_en_une_fois(projet):
    modeliser(projet, ("type: coeur ", "type: principal "), ("vers: en cours", "vers: reçu"), ("qui: fondateur", "qui: le voisin"))
    decrire(projet, ("D'après : bon sens", "D'après : E-09"))
    assert len(a_corriger(projet)) == 4


def test_citer_des_ecrans_demande_une_maquette(projet):
    (projet / "produit/maquette/maquette.html").unlink()
    assert "cite des écrans, mais produit/maquette/maquette.html n'existe pas" in a_corriger(projet)[0]


def test_sans_maquette_ni_ecrans_le_modele_se_lit_quand_meme(projet):
    sans_maquette(projet)
    assert etat(reussir(projet), "F-01") == "prête à coder"


# --- Des règles mal écrites ------------------------------------------------

@pytest.mark.parametrize("avant, apres, attendu", [
    ("# language: fr\n", "", "la première ligne doit être « # language: fr »"),
    ("Fonctionnalité: F-01", "Fonctionnalité: F-02", "le titre s'écrit « Fonctionnalité: F-01 · <son nom> »"),
    ("Règle: R-01 ·", "Règle: Un", "une règle s'écrit « Règle: R-01 ·"),
    ("    S'applique à : NoterVelo\n", "", "il manque la ligne « S'applique à : »"),
    ("S'applique à : NoterVelo", "S'applique à : PeserVelo", "PeserVelo n'est pas dans domaine.yaml"),
    ("    D'après : E-02, Q-01\n", "", "il manque la ligne « D'après : »"),
    ("      Quand l'atelier note « Gazelle bleu » sans numéro\n", "", "n'a pas de « Quand »"),
    ("      Alors « Gazelle bleu » est en cours, promis pour ce soir\n", "", "n'a pas de « Alors »"),
    ("        | 5 janvier | refusé   |", "        | 5 janvier |", "n'a pas autant de cases"),
    ("      Et l'atelier lit", "      Puis l'atelier lit", "Gherkin ne comprend pas « Puis l'atelier lit"),
    ("# language: fr\n", "# language: fr-CA\n", "la première ligne doit être « # language: fr »"),
    ("  Règle: R-02", "  Règle: R-01", "R-01 existe déjà"),
    ("Un vélo ne se promet pas pour un jour passé", "x" * 161, "161 caractères, 160 au plus"),
])
def test_une_regle_mal_ecrite_se_corrige(projet, avant, apres, attendu):
    decrire(projet, (avant, apres))
    une_seule(projet, attendu)


def test_un_mot_cle_suivi_d_une_espace_se_dit(projet):
    decrire(projet, ("  Règle: R-02", "  Règle : R-02"))
    assert any("s'écrit sans espace avant les deux-points" in r for r in a_corriger(projet))


def test_un_exemple_hors_d_une_regle_se_dit(projet):
    decrire(projet, ("  Règle: R-01", "  Exemple: perdu\n    Quand on part\n    Alors on est loin\n\n  Règle: R-01"))
    une_seule(projet, "« perdu » n'illustre aucune règle")


def test_une_regle_sans_exemple_se_dit(projet):
    decrire(projet, texte=F02[:F02.index("    Exemple:")], nom="F-02-marquer.feature")
    une_seule(projet, "Sans exemple, personne ne saura si elle est respectée")


def test_un_fichier_sans_regle_se_dit(projet):
    decrire(projet, texte=F02[:F02.index("  Règle:")], nom="F-02-marquer.feature")
    une_seule(projet, "aucune « Règle: »")


def test_un_fichier_coupe_trop_tot_se_dit(projet):
    decrire(projet, texte=F02 + "\n    @a-la-main\n", nom="F-02-marquer.feature")
    une_seule(projet, "F-02-marquer.feature:fin : le fichier s'arrête trop tôt")


def test_un_plan_sans_tableau_se_dit(projet):
    decrire(projet, texte=F01[:F01.index("      Exemples:")])
    une_seule(projet, "ce plan n'a pas de tableau")


@pytest.mark.parametrize("nom, titre, attendu", [
    ("noter.feature", "F-02", "le nom du fichier commence par l'identifiant"),
    ("F-01-bis.feature", "F-01", "F-01 est déjà décrite dans F-01-bis.feature"),
    ("F-05-mobile.feature", "F-05", "F-05 ne fait pas partie de la première version"),
    ("F-77-inconnue.feature", "F-77", "F-77 ne fait pas partie de la première version")])
def test_un_fichier_par_fonction_de_la_premiere_version(projet, nom, titre, attendu):
    decrire(projet, ("F-02 ·", f"{titre} ·"), texte=F02, nom=nom)
    une_seule(projet, attendu)


# --- À surveiller ----------------------------------------------------------

FICHE = """  Client:
    contexte: Atelier
    est: "une personne qui confie des vélos"
    simple: true
    donnees: {nom: "son nom"}
"""


def ajouter_agregat(projet, fiche, *remplacements):
    modeliser(projet, ("\nvaleurs:", f"\n{fiche}\nvaleurs:"), *remplacements)


def test_une_fiche_que_rien_ne_cree_et_une_donnee_personnelle_oubliee(projet):
    ajouter_agregat(projet, FICHE)
    vus = signaux(reussir(projet))
    assert "Client : rien ne le crée. D'où viennent les premiers ?" in vus
    assert "Client · nom : une donnée personnelle ?" in vus


def test_dire_d_ou_vient_un_agregat_repond_a_la_question(projet):
    ajouter_agregat(projet, FICHE.replace("    simple: true\n", "    simple: true\n    vient_de: \"la liste de l'atelier, entrée à la main\"\n"))
    assert "rien ne le crée" not in reussir(projet)
    assert "D'où il vient : la liste de l'atelier, entrée à la main." in (projet / "produit/domaine.md").read_text(encoding="utf-8")
    calcule = ("    etats: [en cours, prêt, rendu]", "    vient_de: \"le contrat d'entretien : calculé\"\n    etats: [en cours, prêt, rendu]")
    modeliser(projet, calcule, ("vers: en cours, donne: VeloNote", "de: en cours, donne: VeloNote"))
    assert signaux(reussir(projet)) == ""  # le premier état est celui de départ
    modeliser(projet, calcule, ("vers: rendu", "vers: prêt"))
    assert "aucune commande ne mène à « rendu »" in signaux(reussir(projet))


@pytest.mark.parametrize("remplacements, attendu", [
    ([("type: coeur ", "type: soutien ")], "aucun contexte n'est le cœur"),
    ([("type: generique", "type: coeur")], "Atelier et Acces : 2 cœurs"),
    ([("etats: [en cours, prêt, rendu]", "etats: [en cours, prêt, rendu, perdu]")], "aucune commande ne mène à « perdu »"),
    ([("vers: en cours", "de: prêt, vers: en cours")], "Reparation : rien ne le crée"),
    ([("noter-erreur, premier-jour", "velo")], "F-01 : la maquette la montre dans #noter-erreur et #premier-jour"),
    ([("type: coeur ", "type: generique "), ("    contexte: Atelier\n", "    contexte: Acces\n")], "Acces est générique et tu y modélises Reparation"),
    ([("NoterVelo:", "NoterTicket:")], "« ticket » se dit « réparation » : les noms de domaine.yaml"),
])
def test_un_modele_valide_peut_meriter_un_regard(projet, remplacements, attendu):
    modeliser(projet, *remplacements)
    if remplacements[0][0] == "NoterVelo:":
        decrire(projet, ("NoterVelo", "NoterTicket"), ("NoterVelo", "NoterTicket"))
    assert attendu in signaux(reussir(projet))


def test_trois_contextes_a_construire_c_est_trop(projet):
    contexte = '  {}:\n    type: soutien\n    role: "x"\n'
    modeliser(projet, ("contextes:\n", "contextes:\n" + contexte.format("Stock") + contexte.format("Vente")))
    assert "3 contextes à construire (Stock, Vente, Atelier), 2 au plus" in signaux(reussir(projet))


def test_un_agregat_decrit_que_rien_ne_protege_est_une_fiche(projet):
    commande = '    commandes:\n      AjouterClient: {fonction: F-01, qui: "l\'atelier", donne: ClientAjoute}\n'
    ajouter_agregat(projet, FICHE.replace("    simple: true\n", "") + commande)
    decrire(projet, ("S'applique à : NoterVelo", "S'applique à : NoterVelo, Atelier"))
    assert "Client : aucune règle ne le protège. Une simple fiche suffit" in signaux(reussir(projet))
    decrire(projet, ("S'applique à : NoterVelo", "S'applique à : NoterVelo, AjouterClient"))
    vus = signaux(reussir(projet))
    assert "aucune règle ne le protège" not in vus
    assert "R-01 dépend de Client et Reparation" in vus


def test_onze_questions_c_est_trop(projet):
    question = '  Q-{:02}: {{demande: "x ?", en_attendant: "y", qui: clients, bloque: []}}\n'
    modeliser(projet, ("questions:\n", "questions:\n" + "".join(question.format(n) for n in range(2, 12))))
    assert "11 questions ouvertes" in signaux(reussir(projet))


@pytest.mark.parametrize("avant, apres, attendu", [
    ("      Alors « Gazelle bleu » est en cours, promis pour ce soir\n", "      Alors tout va bien\n      Quand il revient\n      Alors il repart\n",
     "deux « Quand » dans un exemple"),
    ("      Alors aucun vélo n'est noté\n", "      Alors aucun vélo n'est noté\n" + "      Et rien ne change\n" * 5, "8 lignes dans un exemple"),
    ("    Étant donné qu'on est mercredi 6 janvier 2027, à 9 h", "    Étant donné un atelier ouvert", "« ce soir », mais quel jour est-on ?"),
    ("Quand l'atelier note « Gazelle bleu » sans numéro", "Quand l'atelier clique sur le bouton sans numéro",
     "parle de l'écran ou de la technique (clique, bouton)"),
    ("aucun vélo n'est noté", "aucun ticket n'est noté", "« ticket » se dit « réparation » : F-01-noter-un-velo.feature"),
    ("Ajoute un numéro : c'est là que partira le message.", "Il manque le numéro du client.",
     "F-01 : la maquette ne montre pas « Il manque le numéro du client. »"),
    ("F-01 · Noter un vélo en quinze secondes, sur un téléphone", "F-01 · Prendre un vélo", "F-01 s'appelle « Noter un vélo en quinze secondes"),
])
def test_une_regle_valide_peut_meriter_un_regard(projet, avant, apres, attendu):
    decrire(projet, (avant, apres))
    assert attendu in signaux(reussir(projet))


def test_la_ligne_ecrite_par_le_design_ne_compte_pas_comme_un_mot_d_ecran(projet):
    titre = "Fonctionnalité: F-01 · Noter un vélo en quinze secondes, sur un téléphone\n"
    decrire(projet, (titre, titre + "  Interface : « Noter le vélo », 2 clics sur le bouton, 2 champs au plus (M-01)\n"))
    assert signaux(reussir(projet)) == ""


def test_un_seul_exemple_ne_montre_pas_ou_la_regle_dit_non(projet):
    decrire(projet, texte=F02[:F02.index("    Exemple: il est déjà rendu")], nom="F-02-marquer.feature")
    assert "R-03 : un seul exemple" in signaux(reussir(projet))


def test_huit_regles_en_cachent_deux_et_trop_de_suppositions_se_disent(projet):
    regle = F02[F02.index("  Règle:"):].replace("D'après : E-02", "D'après : Q-01")
    decrire(projet, texte=F02 + "".join("\n" + regle.replace("R-03", f"R-{n:02}") for n in range(4, 11)), nom="F-02-marquer.feature")
    vus = signaux(reussir(projet))
    assert "F-02 : 8 règles, elle en cache sans doute deux" in vus
    assert "8 règles sur 10 sont supposées" in vus


def test_seules_les_phrases_absentes_de_la_maquette_se_disent(projet):
    attendue = "Ajoute un numéro : c'est là que partira le message."
    decrire(projet, (attendue, "Numéro du client."))
    assert "la maquette ne montre pas" not in reussir(projet)
    decrire(projet, (attendue, "Il manque un numéro."))
    assert "la maquette ne montre pas « Il manque un numéro. »" in signaux(reussir(projet))
    lignes = "".join(f"\n      Et il lit « Une phrase de plus, la {n} »" for n in "abcde")
    decrire(projet, (f"« {attendue} »", f"« {attendue} »{lignes}"))
    assert "la c » ; " not in (vus := signaux(reussir(projet))) and "« Une phrase de plus, la c », ni 2 autres" in vus


def test_un_mot_a_ne_pas_dire_se_cherche_aussi_dans_la_maquette_mais_pas_dans_son_code(projet):
    page = projet / "produit/maquette/maquette.html"
    modeliser(projet, ("pas: [ticket, dossier]", "pas: [cliente, addEventListener]"))
    assert "addEventListener" in page.read_text(encoding="utf-8")
    vus = signaux(reussir(projet))
    assert "« cliente » se dit « réparation » : maquette, #velo" in vus
    assert "addEventListener" not in vus


def test_la_maquette_de_la_base_a_bien_une_planche_que_le_script_reconnait():
    assert '<main id="planche">' in (PROTOTYPE / "assets/base.html").read_text(encoding="utf-8")
