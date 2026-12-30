"""Tests du contrôle du design (skill design de la vague produit).

La base est l'exemple de la méthode, avec des écrans qui le respectent : s'il cesse d'être valide, tout échoue. Chaque test y change
ce qui l'intéresse.

Lancement, depuis la racine de la base : uv run --with pytest pytest -q tests
"""

import re
import subprocess
from collections import Counter
from pathlib import Path

import pytest

from aides_maquette import BASE, ICI, MAQUETTE, VELOS, parties
from aides_maquette import SCRIPT as SCRIPT_MAQUETTE
from aides_maquette import ecrire as ecrire_maquette
from test_specifications import DOCUMENT, DOMAINE, F01, F02, FONCTIONS, TEMPS, changer
from test_specifications import SCRIPT as SCRIPT_SPECIFICATIONS

SKILL = Path(__file__).resolve().parents[2] / "plugins/produit/skills/design"
SCRIPT = SKILL / "scripts/design.py"
SYSTEME = re.findall(r"```yaml\n(.*?)```", (SKILL / "references/systeme.md").read_text(encoding="utf-8"), re.DOTALL)[0]
ECRANS = (ICI / "ecrans_velos_design.html").read_text(encoding="utf-8")
F01_FICHIER, F02_FICHIER = "produit/specifications/F-01-noter-un-velo.feature", "produit/specifications/F-02-marquer-pret.feature"
STYLE = "/* 6. Propre à ce projet */"


@pytest.fixture
def projet(tmp_path):
    for chemin, contenu in {
        "projet.yaml": 'nom: "Vélo Prêt"\n', "produit/fonctions.yaml": FONCTIONS, "business/hypotheses.yaml": TEMPS,
        "business/sources.md": "| S-014 | Une loi |\n", "etudes/clients/entretiens/E-02-atelier.md": "# E-02\n",
        "produit/domaine.yaml": DOMAINE, "produit/domaine.md": DOCUMENT, F01_FICHIER: F01, F02_FICHIER: F02,
        "produit/design/systeme.yaml": SYSTEME,
    }.items():
        (tmp_path / chemin).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / chemin).write_text(contenu, encoding="utf-8")
    ecrire_maquette(tmp_path, ECRANS)
    return tmp_path


def lancer(projet, *options, script=SCRIPT):
    return subprocess.run(["uv", "run", "--quiet", str(script), "--dossier", str(projet), *options], capture_output=True, text=True)


def reussir(projet, *options, script=SCRIPT):
    r = lancer(projet, *options, script=script)
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout


def choisir(projet, *remplacements):
    (projet / "produit/design/systeme.yaml").write_text(changer(SYSTEME, remplacements), encoding="utf-8")


def redessiner(projet, *remplacements):
    ecrire_maquette(projet, ECRANS, *remplacements)


def lire(projet, chemin):
    return (projet / chemin).read_text(encoding="utf-8")


def fichiers(projet):
    return {str(c.relative_to(projet)): c.read_bytes() for c in projet.rglob("*") if c.is_file()}


def jetons(texte):
    return dict(re.findall(r"--([\w-]+):\s*([^;]+);", re.search(r":root\s*\{([^}]*)\}", texte)[1]))


# --- L'exemple de la méthode --------------------------------------------------------------------------------------------------------

def test_l_exemple_de_la_methode_est_valide(projet):
    sortie = reussir(projet)
    assert "Rien à corriger." in sortie
    assert "« Noter le vélo » (NoterVelo) : 2 clics, 2 champs · 6 par jour, d'après E-02" in sortie
    assert "« à rendre ce soir » (VelosDuJour) : visible sans rien toucher" in sortie
    assert "Sur un mois de 20 jours : 360 clics et 240 champs à remplir." in sortie


def test_l_exemple_passe_aussi_les_deux_autres_controles(projet):
    reussir(projet)
    assert "Rien à corriger dans le fichier." in reussir(projet, "--sans-navigateur", script=SCRIPT_MAQUETTE)
    assert "parle de l'écran" not in reussir(projet, script=SCRIPT_SPECIFICATIONS)


def test_un_second_passage_ne_change_rien(projet):
    reussir(projet)
    avant = fichiers(projet)
    assert "Écrit : rien, tout était à jour." in reussir(projet)
    assert fichiers(projet) == avant


def test_la_simulation_dit_tout_et_n_ecrit_rien(projet):
    avant = fichiers(projet)
    assert "Simulation : rien n'a été écrit." in reussir(projet, "--simulation")
    assert fichiers(projet) == avant


# --- Ce qui manque ------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("fichier, conseil", [
    ("projet.yaml", "/socle:nouveau-projet"),
    ("produit/fonctions.yaml", "/produit:premiere-version"),
    (MAQUETTE, "/produit:prototype"),
    ("produit/design/systeme.yaml", "--inventaire"),
])
def test_ce_qui_manque_dit_par_ou_commencer(projet, fichier, conseil):
    (projet / fichier).unlink()
    r = lancer(projet)
    assert r.returncode == 2 and conseil in r.stdout


@pytest.mark.parametrize("fichier", [MAQUETTE, F01_FICHIER, "produit/design/systeme.yaml", "produit/design/design-system.md"])
def test_un_fichier_mal_encode_se_signale_au_lieu_de_s_abimer(projet, fichier):
    (projet / "produit/design/design-system.md").write_text("# Déjà là\n", encoding="utf-8")
    (projet / fichier).write_bytes(lire(projet, fichier).replace("’", "'").encode("cp1252", errors="replace"))
    avant = fichiers(projet)
    r = lancer(projet)
    assert r.returncode == 1 and f"{Path(fichier).name} : enregistré dans un autre encodage" in r.stdout
    assert fichiers(projet) == avant


# --- systeme.yaml : rien ne s'écrit tant qu'il est à corriger ---------------------------------------------------------------------------

@pytest.mark.parametrize("avant, apres, attendu", [
    ("mots:", "vocabulaire:", "clé inconnue « vocabulaire »"),
    ("  adresse: tu", "  langue: fr\n  adresse: tu", "identite : clé inconnue « langue »"),
    ('  accent: "#1f5fa8"', "  accent: bleu", "identite · accent : la seule couleur à choisir"),
    ('  accent: "#1f5fa8"', '  accent: "#e0601f"', "ni le blanc ni l'encre ne se lisent sur cet accent : contraste de 4,2 pour 4,5"),
    ('  accent: "#1f5fa8"', '  accent: "#ffffff"', "accent (#ffffff) se voit mal sur surface"),
    ("  adresse: tu", "  adresse: on", "identite · adresse : dis si le produit tutoie ou vouvoie"),
    ("  gris: froid", "  gris: bleu", "identite · gris : « bleu » n'est pas prévu. Attendus : chaud, froid, neutre"),
    ("  gris: froid", "  contraste: maximal", "identite · contraste : « maximal » n'est pas prévu"),
    ("  gris: froid", "  barre: foncée", "identite · barre"),
    ("  gris: froid", "  densite: large", "identite · densite"),
    ("  gris: froid", "  texte: 14", "identite · texte : « 14 » n'est pas possible : un nombre entier de 16 à 20"),
    ("  gris: froid", "  texte: grand", "identite · texte : « grand » n'est pas possible"),
    ("  gris: froid", "  rayon: 40", "identite · rayon : « 40 » n'est pas possible"),
    ("  gris: froid", "  police: 'Georgia; color: red'", "identite · police : des noms de polices"),
    ("  gris: froid", '  couleurs: {bouton: "#123456"}', "« bouton: #123456 » n'est pas compris"),
    ("  gris: froid", '  couleurs: {accent: "#123456"}', "« accent: #123456 » n'est pas compris"),
    ("  gris: froid", '  couleurs: {encre: "#999999"}', "encre (#999999) se voit mal sur fond"),
    ("  gris: froid", "  couleurs: vert", "identite · couleurs : écris"),
    ('  signe: "le nombre', '  # signe: "le nombre', "identite · signe : il manque"),
    ('  raison: "le bleu', '  # raison: "le bleu', "identite · raison : il manque d'où vient cette couleur"),
    ("Un établi bien rangé", "Un établi " + "très " * 40 + "rangé", "160 au plus"),
])
def test_une_identite_mal_ecrite(projet, avant, apres, attendu):
    refuser(projet, avant, apres, attendu)


@pytest.mark.parametrize("avant, apres, attendu", [
    ("  NoterVelo:", "  noter-velo:", "gestes · noter-velo : le nom de la commande ou de la vue"),
    ("    fonction: F-01", "    # fonction: F-01", "gestes · NoterVelo · fonction : dis laquelle"),
    ("    fonction: F-01", "    fonction: F-19", "« F-19 » n'est pas dans produit/fonctions.yaml"),
    ("    fonction: F-01", "    fonction: F-05", "F-05 est « plus tard » : ce qui attend n'a pas de geste"),
    ("    chemin: [atelier, noter, velo-note]", "    chemin: [atelier, saisie, velo-note]", "chemin : #saisie n'est pas un écran"),
    ("    chemin: [atelier, noter, velo-note]", "    # chemin", "NoterVelo · chemin : les écrans traversés"),
    ("    exception: [atelier, velo, velo-pret]", "    exception: [atelier, fiche]", "exception : #fiche n'est pas un écran"),
    ("    clics: 2 ", "    # clics: 2 ", "NoterVelo · clics : le nombre de clics à ne pas dépasser"),
    ("    clics: 2 ", "    clics: -1 ", "NoterVelo · clics : « -1 » n'est pas possible"),
    ("    clics: 2 ", "    etapes: 2 ", "gestes · NoterVelo : clé inconnue « etapes »"),
    ("    motifs: [M-01, M-02]", "    motifs: [M-01, M-07]", "NoterVelo · motifs : M-07 n'est pas dans les motifs"),
    ('"c\'est à lui qu\'on reconnaît la réparation"', "", "NoterVelo · champs : chaque champ dit pourquoi"),
    ("6 par jour, d'après E-02\"\n    clics: 2", "souvent\"\n    clics: 2", "NoterVelo · souvent : commence par un nombre et une période"),
    ("6 par jour, d'après E-02\"\n    clics: 2", "6 par jour, d'après E-09 et S-014\"\n    clics: 2", "souvent : E-09 n'est ni dans"),
    ('    mot: "Noter le vélo"', "    # mot", "NoterVelo · mot : il manque ce que dit le bouton"),
    ("Noter le vélo", "Noter le vélo que le client vient de déposer", "NoterVelo · mot : 44 caractères, 40 au plus"),
    ("  M-01: {nom", "  M1: {nom", "motifs · M1 : un motif s'écrit"),
    ('quand: "un geste qui peut se défaire", ', "", "motifs · M-01 · quand : il manque"),
    ("ecrans: [velo-note, velo-pret]", "ecrans: [velo-fini]", "motifs · M-01 : #velo-fini n'est pas un écran"),
    ("mots: ", "composants: {badge: x}\nmots: ", "composants · badge : il existe déjà dans la base"),
    ("mots: ", "composants: {Jauge: x}\nmots: ", "composants · Jauge : écris"),
    ("mots: ", "composants: {jauge: }\nmots: ", "composants · jauge : écris"),
    ("  Annuler:", "  OK:", "mots · OK : ce bouton ne dit pas ce qui va se passer"),
    ("\"défait le geste qu'on vient de faire\"", "", "mots · Annuler : dis ce que fait ce bouton"),
])
def test_un_geste_un_motif_ou_un_mot_mal_ecrit(projet, avant, apres, attendu):
    refuser(projet, avant, apres, attendu)


def refuser(projet, avant, apres, attendu):
    choisir(projet, (avant, apres))
    fige = fichiers(projet)
    r = lancer(projet)
    assert r.returncode == 1 and "rien n'a été écrit" in r.stdout, r.stdout + r.stderr
    assert attendu in r.stdout, r.stdout
    assert fichiers(projet) == fige


@pytest.mark.parametrize("contenu, attendu", [
    ("", "gestes : aucun geste"),
    ("gestes: [NoterVelo]", "gestes : écris une entrée par ligne"),
    ("gestes: {NoterVelo: deux clics}", "gestes · NoterVelo : décris-le avec mot, fonction, chemin"),
    ("- a", "systeme.yaml doit contenir des champs"),
    ('identite: {caractere: "a" b}', "systeme.yaml:1 : illisible"),
])
def test_un_systeme_vide_ou_illisible(projet, contenu, attendu):
    (projet / "produit/design/systeme.yaml").write_text(contenu, encoding="utf-8")
    r = lancer(projet)
    assert r.returncode == 1 and attendu in r.stdout, r.stdout + r.stderr


def test_une_couleur_ou_rien_ne_se_lit_recoit_sa_nuance_la_plus_proche(projet):
    choisir(projet, ("#1f5fa8", "#e0601f"))
    proposee = re.search(r'Prends "(#[0-9a-f]{6})", la même en plus foncé', lancer(projet).stdout)[1]
    choisir(projet, ("#1f5fa8", proposee))
    reussir(projet)


# --- Ce que coûte un geste --------------------------------------------------------------------------------------------------------------

CHAMP_NOM = '<input id="velo-nom" data-garde="velo" placeholder="Gazelle bleu, Mme Peeters">'


@pytest.mark.parametrize("champ, cout", [
    ('<input id="velo-nom">', "2 clics, 2 champs"),
    ('<input id="velo-nom" value="Gazelle bleu">', "2 clics, 1 champ "),
    ('<input id="velo-nom" value="Gazelle bleu" readonly>', "2 clics, 2 champs"),
    ('<input id="velo-nom" data-facultatif>', "2 clics, 1 champ "),
    ('<input id="velo-nom" type="search">', "2 clics, 1 champ "),
    ('<input id="velo-nom" type="hidden">', "2 clics, 1 champ "),
    ('<input id="velo-nom" type="checkbox">', "2 clics, 1 champ "),
    ('<textarea id="velo-nom"></textarea>', "2 clics, 2 champs"),
    ('<textarea id="velo-nom">Gazelle bleu</textarea>', "2 clics, 1 champ "),
    ('<select id="velo-nom"><option>Gazelle<option>Cargo</select>', "2 clics, 1 champ "),
    ('<select id="velo-nom"><option value="">Lequel ?<option>Cargo</select>', "2 clics, 2 champs"),
    ('<select id="velo-nom"><option value="">Lequel ?<option selected>Cargo</select>', "2 clics, 1 champ "),
    ('<select id="velo-nom"><option>Choisir un vélo<option>Cargo</select>', "2 clics, 2 champs"),
])
def test_un_champ_ne_compte_que_s_il_faut_le_remplir(projet, champ, cout):
    redessiner(projet, (CHAMP_NOM, champ))
    assert f"(NoterVelo) : {cout}" in lancer(projet).stdout.replace(" ·", "  ·")


def test_une_liste_de_choix_n_ouvre_pas_de_clavier(projet):
    redessiner(projet, (CHAMP_NOM, '<select id="velo-nom"><option value="">Choisir…<option>1<option>2</select>'), ("Quel vélo ?</label>", "Nombre de vélos</label>"))
    assert "clavier" not in lancer(projet).stdout


def test_un_champ_marque_facultatif_ne_compte_pas(projet):
    redessiner(projet, ("Quel vélo ?</label>", "Quel vélo ? (facultatif)</label>"))
    assert "(NoterVelo) : 2 clics, 1 champ ·" in lancer(projet).stdout


def test_un_champ_qu_on_ne_fait_que_traverser_ne_compte_pas(projet):
    recherche = ("vélos à rendre ce soir</p>", 'vélos à rendre ce soir</p>\n<p class="champ"><label for="q">Chercher</label><input id="q"></p>')
    redessiner(projet, recherche)
    r = lancer(projet)
    assert r.returncode == 1 and "(MarquerPret) : 1 clic, 1 champ" in r.stdout
    assert "MarquerPret : #atelier fait taper « Chercher » (id « q »)" in r.stdout and "« laissé vide » si ce geste n'y touche pas" in r.stdout
    (projet / "produit/design/mesures.csv").unlink()
    choisir(projet, ("      velo-nom:", '      q: "laissé vide : c\'est la recherche"\n      velo-nom:'),
            ("    clics: 1\n", '    clics: 1\n    champs: {q: "Laissé vide"}\n'))
    sortie = reussir(projet)
    assert "(MarquerPret) : 1 clic · 6 par jour" in sortie and "(NoterVelo) : 2 clics, 2 champs · 6 par jour" in sortie
    assert "que la maquette ne demande pas" not in sortie
    assert mesures(projet) == [["VelosDuJour", "0", "0"], ["NoterVelo", "2", "2"], ["MarquerPret", "1", "0"]]
    assert "« Prêt », 1 clic au plus" in lire(projet, "produit/specifications/F-02-marquer-pret.feature")


def test_un_champ_laisse_vide_qui_n_existe_plus_est_dit(projet):
    choisir(projet, ("      velo-nom:", '      q: "laissé vide"\n      velo-nom:'))
    assert "NoterVelo justifie q, que la maquette ne demande pas" in reussir(projet)


def test_un_choix_sans_reponse_d_avance_coute_un_clic(projet):
    redessiner(projet, ('name="rendre" checked>', 'name="rendre">'))
    r = lancer(projet)
    assert r.returncode == 1 and "NoterVelo demande 3 clics, 2 au plus" in r.stdout


def test_un_ecran_de_plus_coute_un_clic(projet):
    choisir(projet, ("chemin: [atelier, velo-pret]", "chemin: [atelier, velo, velo-pret]"))
    assert "MarquerPret demande 2 clics, 1 au plus" in lancer(projet).stdout


def test_un_chemin_que_la_maquette_ne_permet_pas(projet):
    redessiner(projet, ('<a class="bouton" href="#velo-note">Noter le vélo</a>', '<a class="bouton" href="#atelier">Noter le vélo</a>'))
    r = lancer(projet)
    assert r.returncode == 1 and "NoterVelo : #noter ne mène pas à #velo-note" in r.stdout
    assert "NoterVelo" not in lire(projet, "produit/design/mesures.csv")  # un chemin troué ne se mesure pas


def test_un_champ_sans_raison_se_retire_ou_se_justifie(projet):
    choisir(projet, ('      velo-tel: "c\'est là que partira le message (R-01)"\n', ""))
    r = lancer(projet)
    assert r.returncode == 1 and "#noter fait taper « Téléphone du client » (id « velo-tel »)" in r.stdout


def test_les_gestes_se_rangent_par_poids_sur_un_mois(projet):
    choisir(projet, ("6 par jour, d'après E-02\"\n    clics: 2", "2 par semaine, supposé\"\n    clics: 2"))
    sortie = reussir(projet)
    assert sortie.index("(MarquerPret)") < sortie.index("(NoterVelo)")
    assert "Sur un mois de 20 jours : 136 clics et 16 champs à remplir." in sortie


# --- Ce qui n'est pas pareil partout ----------------------------------------------------------------------------------------------------

ONGLETS = '<nav class="onglets"><a href="#atelier" aria-current="page">Atelier</a><a href="#velo">{}</a></nav>\n</section>\n\n<section class="ecran" id="{}"'
FERMETURE = '</section>\n\n<section class="ecran" id="{}"'


@pytest.mark.parametrize("remplacements, attendu", [
    ([('href="#velo-note">Noter le vélo</a>', 'href="#velo-note">Enregistrer</a>')],
     "NoterVelo s'appelle « Noter le vélo », et ses boutons disent « Enregistrer »"),
    ([(">Envoyer le message</a>", ">Faire partir</a>")], "« Faire partir » (#prevenir) : commence par un mot que le système ne connaît pas"),
    ([(">Envoyer le message</a>", ">Valider</a>")], "« Valider » (#prevenir) : ne dit pas ce qui va se passer"),
    ([('<a class="bouton" href="#recu">Envoyer le message</a>', '<a class="bouton" href="#recu">Envoyer le message</a>'
       '<a class="bouton" href="#atelier">Annuler</a>')], "#prevenir a 2 boutons pleins (« Envoyer le message », « Annuler »)"),
    ([(FERMETURE.format("noter"), ONGLETS.format("Vélos", "noter")), (FERMETURE.format("velo-pret"), ONGLETS.format("Fiches", "velo-pret"))],
     "la barre du bas change d'un écran à l'autre : [Atelier, Vélos] sur #atelier ; [Atelier, Fiches] sur #velo-note"),
    ([('<span class="badge attente">', '<span class="pastille">')], "« .pastille » (#velo) n'est ni un composant de la base, ni un des tiens"),
    ([("<h2>Freins", '<h2 style="color: #c00">Freins')], "style écrit à la main, #velo, « color: #c00 » : prends var(--alerte)"),
])
def test_ce_qui_change_d_un_ecran_a_l_autre_est_a_corriger(projet, remplacements, attendu):
    redessiner(projet, *remplacements)
    r = lancer(projet)
    assert r.returncode == 1 and attendu in parties(r.stdout)[0], r.stdout


@pytest.mark.parametrize("style, conseil", [
    ("color: #1f5fa9", "prends var(--accent-texte)"),
    ("background: #3a7ad9", "prends var(--accent)"),
    ("background-color: #f4f5f6", "prends var(--fond)"),
    ("border: 2px solid #888", "prends var(--trait-champ)"),
    ("outline: 1px solid #1f5fa8", "prends var(--accent)"),
    ("color: rgb(10, 20, 30)", "la couleur dont c'est le rôle"),
    ("background: white", "la couleur dont c'est le rôle"),
    ("--jauge: #123456", "la couleur dont c'est le rôle"),
    ("--accent: #123456", "une valeur du système se change dans systeme.yaml"),
    ("color: var(--bleu)", "--bleu n'existe pas"),
    ("font-size: 20px", "prends var(--texte-fort)"),
    ("font-size: 1.5rem", "prends var(--texte-titre)"),
    ("font: 700 48px/1 serif", "prends var(--texte-geant)"),
    ("font-family: Arial", "prends var(--police)"),
    ("padding: 15px", "prends var(--espace-4)"),
    ("gap: .5rem .7rem", "prends var(--espace-3)"),
    ("border-radius: 7px", "prends var(--rayon)"),
    ("box-shadow: 0 2px 8px var(--trait)", "pas d'ombre"),
])
def test_un_style_ecrit_a_la_main_recoit_le_bon_jeton(projet, style, conseil):
    redessiner(projet, (STYLE, f"{STYLE}\n@media (min-width: 0) {{ .badge {{ {style}; }} }}"))
    r = lancer(projet)
    assert r.returncode == 1 and re.search(rf"style écrit à la main, \.badge, « {re.escape(style)} » : .*{re.escape(conseil)}", r.stdout), r.stdout


@pytest.mark.parametrize("style", [
    "color: var(--accent-texte)", "padding: 0 var(--espace-3)", "border: 1px solid var(--trait)", "border-radius: 50%", "gap: 8px", "width: 62%",
    "margin: 0 auto", "width: calc(100% - 20px)", "box-shadow: inset 0 0 0 1px var(--trait)", "background: none", "color: currentColor",
    "font: 700 var(--texte-geant)/1 var(--police-titre)", "--part: 62%", "color: var(--teinte, var(--encre))", "font-family: inherit",
])
def test_un_style_fait_de_jetons_passe(projet, style):
    redessiner(projet, (STYLE, f"{STYLE}\n/* color: #123456 */ .badge {{ {style}; }}"))
    reussir(projet)


@pytest.mark.parametrize("remplacements, attendu", [
    ([('id="velo-tel" type="tel" inputmode="tel"', 'id="velo-tel"')], "« Téléphone du client » ouvre le mauvais clavier, ajoute type=\"tel\""),
    ([("Quel vélo ?</label>", "Son courriel</label>")], "« Son courriel » ouvre le mauvais clavier, ajoute type=\"email\""),
    ([("Quel vélo ?</label>", "Montant reçu</label>")], "« Montant reçu » ouvre le mauvais clavier, ajoute inputmode=\"decimal\""),
    ([("Quel vélo ?</label>", "Pour quel jour ?</label>")], "« Pour quel jour ? » se tape"),
    ([("Révision</small>", "Révision, chez vous</small>")], "le produit dit « tu », sauf ici : #atelier (« vous »)"),
    ([("Révision</small>", "Révision 🔧</small>")], "#atelier : des émojis en guise d'icônes"),
    ([('<svg class="icone" aria-hidden="true"><use href="#i-plus"/></svg>Noter un vélo', "Noter un vélo")],
     "« Noter un vélo » change d'allure : plein sur #atelier ; plein avec icône sur #velo-note"),
    ([('<div class="action-bas"><a class="bouton" href="#velo-pret">Prêt</a></div>', '<p><a class="bouton" href="#velo-pret">Prêt</a></p>')],
     "#velo : le bouton principal est au milieu de la page, ailleurs il est en bas"),
    ([("vélos à rendre ce soir</p>\n    <ul", "vélos pour ce soir</p>\n    <ul")], "VelosDuJour : #atelier ne montre pas « à rendre ce soir »"),
])
def test_ce_qui_merite_un_regard_dans_la_maquette(projet, remplacements, attendu):
    redessiner(projet, *remplacements)
    r = lancer(projet)
    assert r.returncode == 0 and attendu in parties(r.stdout)[1], r.stdout


@pytest.mark.parametrize("avant, apres, attendu", [
    ("#1f5fa8", "#2B4A6F", "l'accent (#2B4A6F) se confond avec celui de la base"),
    ("#1f5fa8", "#334e68", "l'accent (#334e68) se confond avec celui de la base"),
    ("#1f5fa8", "#b3261e", "l'accent est du même rouge que les alertes"),
    ("      velo-nom:", "      couleur: \"pour le reconnaître\"\n      velo-nom:", "NoterVelo justifie couleur, que la maquette ne demande pas"),
    ("chemin: [atelier, noter, velo-note]", "chemin: [noter, velo-note]", "NoterVelo part de #noter, où l'on n'arrive pas tout seul"),
    ('    souvent: "8 par jour, supposé"\n', "", "VelosDuJour : combien de fois ?"),
    ("8 par jour, supposé", "8 par jour", "VelosDuJour : d'où vient ce nombre de fois ?"),
    ("motifs: [M-01, M-03]", "motifs: [M-01]", "M-03 : aucun geste ne suit ce motif"),
    ("mots: ", "composants: {jauge: \"la part déjà faite\"}\nmots: ", "jauge : dans `composants`, mais sur aucun écran"),
    ("  Annuler:", "  Appeler: \"compose le numéro\"\n  Annuler:", "« Appeler » : aucun bouton de la maquette ne le dit"),
])
def test_ce_qui_merite_un_regard_dans_le_systeme(projet, avant, apres, attendu):
    choisir(projet, (avant, apres))
    r = lancer(projet)
    assert r.returncode == 0 and attendu in parties(r.stdout)[1], r.stdout


@pytest.mark.parametrize("combien, signale", [(8, False), (9, True)])
def test_trop_de_motifs_ne_se_retiennent_pas(projet, combien, signale):
    en_plus = "".join(f'  M-{n:02}: {{nom: "Motif {n}", quand: "x", fait: "y"}}\n' for n in range(4, combien + 1))
    choisir(projet, ("\nmots: ", f"{en_plus}\nmots: "))
    assert (f"{combien} motifs, 8 au plus" in reussir(projet)) == signale


def test_la_meme_barre_du_bas_partout_ne_se_signale_pas(projet):
    redessiner(projet, *((FERMETURE.format(suivant), ONGLETS.format("Vélos", suivant)) for suivant in ("noter", "velo-pret")))
    assert "la barre du bas change" not in reussir(projet)


def test_un_petit_bouton_de_ligne_peut_etre_plus_discret(projet):
    assert "change d'allure" not in reussir(projet)  # « Prêt » est secondaire sur la ligne et plein sur la fiche


def test_les_ecrans_de_quelqu_un_d_autre_gardent_leur_ton(projet):
    assert "sauf ici" not in reussir(projet)  # le message envoyé vouvoie la cliente, le produit tutoie l'atelier


# --- Le modèle, les règles et le plan de test ---------------------------------------------------------------------------------------------

def test_un_geste_porte_le_nom_de_sa_commande(projet):
    choisir(projet, ("  MarquerPret:", "  MarquerPrete:"))
    r = lancer(projet)
    assert r.returncode == 1 and "MarquerPrete n'est ni une commande ni une vue de domaine.yaml : MarquerPret ?" in r.stdout
    assert "\n- MarquerPret et RendreVelo : dans le modèle et la maquette, mais sans geste ici" in r.stdout


def test_une_commande_sans_ecran_n_attend_pas_de_geste(projet):
    assert "- RendreVelo : dans le modèle et la maquette" in reussir(projet)
    modele = (projet / "produit/domaine.yaml").read_text(encoding="utf-8")
    ligne = re.search(r"RendreVelo: \{.*\}", modele)[0]
    (projet / "produit/domaine.yaml").write_text(modele.replace(ligne, re.sub(r", ecrans: \[[^]]*\]", "", ligne)), encoding="utf-8")
    assert "sans geste ici" not in reussir(projet)


def test_un_geste_realise_la_meme_fonction_que_sa_commande(projet):
    choisir(projet, ("    fonction: F-01", "    fonction: F-02"))
    r = lancer(projet)
    assert r.returncode == 1 and "NoterVelo réalise F-02 ici, et F-01 dans domaine.yaml" in r.stdout


def test_un_geste_peut_partir_du_resultat_d_un_autre(projet):
    rendre = '  RendreVelo: {mot: "Prévenir la cliente", fonction: F-02, chemin: [velo-pret, prevenir], souvent: "6 par jour, supposé", clics: 1}\n'
    choisir(projet, ("  MarquerPret:", rendre + "  MarquerPret:"))
    assert "n'arrive pas tout seul" not in reussir(projet)


def test_sans_modele_le_nom_d_un_geste_est_libre(projet):
    (projet / "produit/domaine.yaml").unlink()
    choisir(projet, ("  MarquerPret:", "  MarquerPrete:"))
    reussir(projet)


def test_un_modele_illisible_n_empeche_pas_de_compter(projet):
    (projet / "produit/domaine.yaml").write_text("agregats: [a, b]\nvues: 3\n", encoding="utf-8")
    reussir(projet)


def test_une_regle_ne_cite_que_des_motifs_connus(projet):
    (projet / F01_FICHIER).write_text(F01.replace("D'après : bon sens", "D'après : M-08"), encoding="utf-8")
    r = lancer(projet)
    assert r.returncode == 1 and "F-01-noter-un-velo.feature cite M-08" in r.stdout


def test_le_plan_de_test_suit_les_ecrans(projet):
    plan = projet / "produit/maquette/plan-de-test.md"
    plan.write_text("# Essai\n\n| T-1 | #atelier | #saisie |\n", encoding="utf-8")
    r = lancer(projet)
    assert r.returncode == 1 and "plan-de-test.md cite #saisie, qui n'est plus dans la maquette" in r.stdout


def test_le_document_reste_court_et_ne_cite_que_ce_qui_existe(projet):
    document = projet / "produit/design/design-system.md"
    document.write_text("# Design system\n\nVoir F-31 et M-09.\n", encoding="utf-8")
    assert "cite F-31 et M-09, qui n'existe pas" in reussir(projet)
    for combien, signale in [(500, False), (501, True)]:
        document.write_text("mot " * combien, encoding="utf-8")
        assert (f"compte {combien} mots hors tableaux, 500 au plus" in reussir(projet, "--simulation")) == signale


# --- Les couleurs -------------------------------------------------------------------------------------------------------------------------

def contraste(une, autre):
    """La formule des WCAG 2.2, réécrite ici pour ne pas croire le script sur parole."""
    def clarte(hexa):
        v = [int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        r, g, b = (c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in v)
        return .2126 * r + .7152 * g + .0722 * b
    haute, basse = sorted((clarte(une), clarte(autre)), reverse=True)
    return (haute + .05) / (basse + .05)


@pytest.mark.parametrize("accent", ["#1f5fa8", "#7a1f4b", "#ffd400", "#111111", "#0a7d5a", "#6b3fa0", "#a34a00", "#00695c"])
@pytest.mark.parametrize("reglages", ["gris: froid", "gris: chaud\n  barre: pleine", "gris: neutre\n  contraste: fort"])
def test_tout_se_lit_quel_que_soit_l_accent(projet, accent, reglages):
    choisir(projet, ("#1f5fa8", accent), ("gris: froid", reglages))
    reussir(projet)
    j = jetons(lire(projet, "produit/design/tokens.css"))
    assert j["accent"] == accent
    textes = [("encre", "fond"), ("encre", "surface"), ("encre-douce", "fond"), ("encre-douce", "surface"), ("sur-accent", "accent"),
              ("accent-texte", "fond"), ("accent-texte", "surface"), ("accent-texte", "accent-doux"), ("alerte", "alerte-douce"),
              ("attente", "attente-douce"), ("ok", "ok-doux"), ("barre-encre", "barre-fond")]
    faibles = {paire: round(contraste(j[paire[0]], j[paire[1]]), 2) for paire in textes if contraste(j[paire[0]], j[paire[1]]) < 4.5}
    assert not faibles and contraste(j["trait-champ"], j["fond"]) >= 3
    assert (j["barre-fond"] == accent) == ("pleine" in reglages)


def test_la_page_de_base_porte_l_identite_calculee_par_defaut(projet):
    """Les composants de la base et le calcul des jetons ne doivent pas se séparer."""
    choisir(projet, ("#1f5fa8", "#2b4a6f"))
    reussir(projet)
    base = jetons(BASE.read_text(encoding="utf-8"))
    assert base.pop("mention") == '"Maquette · données inventées"'
    assert base == jetons(lire(projet, "produit/design/tokens.css"))


def test_chaque_jeton_se_regle(projet):
    choisir(projet, ("  gris: froid", '  gris: froid\n  texte: 18\n  rayon: 0\n  densite: aérée\n  police: Georgia, serif\n  couleurs: {ok: "#205f39"}'))
    reussir(projet)
    j = jetons(lire(projet, "produit/design/tokens.css"))
    assert (j["texte"], j["texte-aide"], j["texte-geant"]) == ("18px", "16px", "58px")
    assert (j["rayon"], j["rayon-petit"], j["touche"], j["ligne"], j["police"], j["ok"]) == ("0px", "0px", "56px", "72px", "Georgia, serif", "#205f39")


def test_la_base_n_emploie_que_des_jetons_definis():
    page = BASE.read_text(encoding="utf-8")
    assert set(re.findall(r"var\(--([\w-]+)\)", page)) <= set(jetons(page))


# --- Ce qu'il écrit : la maquette ---------------------------------------------------------------------------------------------------------

def test_la_maquette_prend_l_identite_et_garde_le_reste(projet):
    redessiner(projet, (STYLE, f"{STYLE}\n.badge {{ margin: 0; }}"), ('"Maquette · données inventées"', '"Essai du mardi"'))
    avant = lire(projet, MAQUETTE)
    assert "a pris l'identité du système. Regarde-la" in reussir(projet)
    apres = lire(projet, MAQUETTE)
    j = jetons(apres)
    assert j.pop("mention") == '"Essai du mardi"' and j == jetons(lire(projet, "produit/design/tokens.css"))
    assert apres[apres.index("}"):] == avant[avant.index("}"):]  # après :root, rien n'a bougé


def test_des_composants_anciens_se_mettent_a_jour(projet):
    page = lire(projet, MAQUETTE)
    ancienne = re.sub(r"\.chiffre.*\n", "", page)
    (projet / MAQUETTE).write_text(ancienne, encoding="utf-8")
    assert "les composants de la base dans leur version actuelle" in reussir(projet)
    assert ".chiffre strong" in lire(projet, MAQUETTE)


def test_une_page_faite_autrement_ne_perd_pas_son_style(projet):
    page = lire(projet, MAQUETTE).replace("/* 1. Charte", "/* À nous")
    (projet / MAQUETTE).write_text(page, encoding="utf-8")
    assert "ne vient pas de la page de base" in reussir(projet)
    assert lire(projet, MAQUETTE) == page


# --- Ce qu'il écrit : les spécifications ----------------------------------------------------------------------------------------------------

def test_chaque_specification_porte_les_limites_de_ses_gestes(projet):
    reussir(projet)
    assert F01.replace("pas indispensable attend.\n", "pas indispensable attend.\n  Interface : « Noter le vélo », 2 clics, 2 champs au plus "
                       "(M-01, M-02)\n") == lire(projet, F01_FICHIER)
    assert F02.replace("comme prêt\n", "comme prêt\n  Interface : « à rendre ce soir », visible sans rien toucher\n"
                       "  Interface : « Prêt », 1 clic au plus (M-01, M-03)\n", 1) == lire(projet, F02_FICHIER)


def test_une_limite_qui_change_remplace_l_ancienne(projet):
    reussir(projet)
    choisir(projet, ("    clics: 2 ", "    clics: 4 "))
    reussir(projet)
    assert re.findall(r"Interface : .*", lire(projet, F01_FICHIER)) == ["Interface : « Noter le vélo », 4 clics, 2 champs au plus (M-01, M-02)"]


def test_un_geste_retire_quitte_sa_specification(projet):
    reussir(projet)
    choisir(projet, (SYSTEME[SYSTEME.index("  MarquerPret:"):SYSTEME.index("\nmotifs:")], ""), ("motifs: [M-01, M-02]", "motifs: [M-01, M-02, M-03]"))
    lancer(projet)
    assert "« Prêt »" not in lire(projet, F02_FICHIER)


def test_les_autres_fichiers_du_dossier_ne_changent_pas(projet):
    autre = projet / "produit/specifications/notes.feature"
    autre.write_text("Fonctionnalité: F-01 · Brouillon\n", encoding="utf-8")
    reussir(projet)
    assert autre.read_text(encoding="utf-8") == "Fonctionnalité: F-01 · Brouillon\n"


# --- Ce qu'il écrit : les mesures et le document --------------------------------------------------------------------------------------------

def mesures(projet):
    return [ligne.split(",")[1:] for ligne in lire(projet, "produit/design/mesures.csv").splitlines()[1:]]


def test_le_depart_se_garde_et_se_compare(projet):
    ecrire_maquette(projet, VELOS)
    choisir(projet, ("chemin: [atelier]", "chemin: [atelier]\n    # au départ"), ("chemin: [atelier, noter, velo-note]", "chemin: [atelier, noter, noter-erreur]"),
            ("chemin: [atelier, velo-pret]", "chemin: [atelier, velo, prevenir]"), ("    exception: [atelier, velo, velo-pret]", "    #"),
            (", ecrans: [velo-note, velo-pret]", ""))
    assert lancer(projet).returncode == 1
    assert mesures(projet) == [["VelosDuJour", "0", "0"], ["NoterVelo", "2", "3"], ["MarquerPret", "2", "0"]]
    choisir(projet)
    redessiner(projet)
    sortie = reussir(projet)
    assert "(NoterVelo) : 2 clics, 2 champs (au départ : 2 clics, 3 champs)" in sortie
    assert "(MarquerPret) : 1 clic (au départ : 2 clics)" in sortie
    assert "360 clics et 240 champs à remplir, au lieu de 480 et 360 au départ." in sortie
    assert "| 2 clics, 3 champs | 6 par jour" in lire(projet, "produit/design/design-system.md")
    assert "au départ, 2 clics, 3 champs" in lire(projet, "produit/design/design-system.html")


def test_un_geste_mal_nomme_attend_son_nom_pour_etre_mesure(projet):
    choisir(projet, ("  MarquerPret:", "  MarquerPrete:"))
    assert lancer(projet).returncode == 1
    assert [m[0] for m in mesures(projet)] == ["VelosDuJour", "NoterVelo"]
    (projet / "produit/domaine.yaml").unlink()  # sans modèle, le nom est libre
    reussir(projet)
    assert mesures(projet)[-1] == ["MarquerPrete", "1", "0"]


def test_un_geste_renomme_dit_ou_est_reste_son_depart(projet):
    chemin = projet / "produit/design/mesures.csv"
    chemin.write_text("date,geste,clics,champs\n2026-01-05,Prendre,5,9\n2026-01-05,NoterVelo,4,2\n2026-01-05,Note à moi,,\n", encoding="utf-8")
    sortie = reussir(projet)
    assert "- Prendre : mesuré dans mesures.csv, absent de systeme.yaml. S'il a changé de nom" in sortie and "Note à moi" not in sortie
    chemin.write_text("date,geste,clics,champs\n2026-01-05,NoterVelo,5,9\n", encoding="utf-8")
    assert "absent de systeme.yaml" not in reussir(projet)


def test_les_essais_d_un_meme_jour_ne_laissent_qu_une_ligne(projet):
    reussir(projet)
    for remplacement in [("Quel vélo ?</label>", "Quel vélo ? (facultatif)</label>"), ("Téléphone du client</label>", "Téléphone (facultatif)</label>")]:
        redessiner(projet, remplacement, ('name="rendre" checked', 'name="rendre"'))
        lancer(projet)
    redessiner(projet, ("Quel vélo ?</label>", "Quel vélo ? (facultatif)</label>"))
    reussir(projet)
    assert [m[1:] for m in mesures(projet) if m[0] == "NoterVelo"] == [["2", "2"], ["2", "1"]]


def test_une_ligne_ecrite_a_la_main_dans_les_mesures_reste(projet):
    (projet / "produit/design/mesures.csv").write_text("date,geste,clics,champs\n2026-01-05,NoterVelo,5,9\n2026-02-01,NoterVelo,beaucoup,?\n",
                                                       encoding="utf-8")
    assert "(au départ : 5 clics, 9 champs)" in reussir(projet)
    assert ["NoterVelo", "beaucoup", "?"] in mesures(projet) and mesures(projet)[0] == ["NoterVelo", "5", "9"]


def test_le_document_garde_ce_qui_est_ecrit_autour(projet):
    chemin = projet / "produit/design/design-system.md"
    chemin.write_text("# Design system\n\nMon texte.\n\n<!-- design : rempli par design.py -->\nvieux\n<!-- fin du design -->\n\nLa fin.\n", encoding="utf-8")
    reussir(projet)
    contenu = chemin.read_text(encoding="utf-8")
    assert contenu.startswith("# Design system\n\nMon texte.\n\n<!-- design") and contenu.endswith("<!-- fin du design -->\n\nLa fin.\n")
    assert "vieux" not in contenu
    for attendu in ["| « Noter le vélo » (`NoterVelo`) | F-01 | #atelier → #noter → #velo-note | 2 | velo-nom : c'est à lui",
                    "| « Prêt » | #atelier → #velo → #velo-pret | 2 clics |", "| M-01 · Défaire plutôt que confirmer |",
                    "| F-01 · Noter un vélo en quinze secondes, sur un téléphone | « Noter le vélo » | #atelier, #noter,",
                    "| F-03 · Prévenir le client | — | #prevenir, #recu |",
                    "| « Envoyer » | fait partir le message", "| `chiffre` | le seul nombre qu'on vient chercher, en très grand | 3 |",
                    "| `--accent` | `#1f5fa8` | le bouton principal |"]:
        assert attendu in contenu, attendu


@pytest.mark.parametrize("reste", ["<!-- design : rempli par design.py -->", "<!-- fin du design -->"])
def test_un_repere_reste_seul_ne_fait_rien_perdre(projet, reste):
    chemin = projet / "produit/design/design-system.md"
    chemin.write_text(f"# Design system\n\n{reste}\nMon texte.\n", encoding="utf-8")
    reussir(projet)
    contenu = chemin.read_text(encoding="utf-8")
    assert contenu.startswith("# Design system\n\nMon texte.\n\n## Le système\n<!-- design")
    assert "tout était à jour" in reussir(projet) and chemin.read_text(encoding="utf-8") == contenu


def test_un_document_sans_reperes_recoit_les_tableaux_a_la_fin(projet):
    chemin = projet / "produit/design/design-system.md"
    chemin.write_text("# Design system\n\nMon texte.\n", encoding="utf-8")
    reussir(projet)
    assert chemin.read_text(encoding="utf-8").startswith("# Design system\n\nMon texte.\n\n## Le système\n<!-- design")


def test_un_mot_n_a_qu_une_ligne(projet):
    choisir(projet, ('  Annuler: "', '  Prêt: "le vélo peut repartir"\n  Annuler: "'))
    reussir(projet)
    mots = lire(projet, "produit/design/design-system.md").split("### Les mots")[1].split("###")[0]
    assert mots.count("« Prêt »") == 1 and "| « Prêt » | `MarquerPret` ; le vélo peut repartir |" in mots


def test_ce_qui_se_lit_n_est_pas_un_bouton(projet):
    choisir(projet, ('    mot: "à rendre ce soir"', '    mot: "Gazelle bleu"'), ("    chemin: [atelier]\n", "    chemin: [atelier, velo]\n"),
            ("    clics: 0", "    clics: 1"))  # on y va par le lien de la ligne, qui commence par le même mot
    assert "Rien à corriger." in reussir(projet)
    assert "« Gazelle bleu »" not in lire(projet, "produit/design/design-system.md").split("### Les mots")[1].split("###")[0]
    page = lire(projet, "produit/design/design-system.html")
    assert '<p class="ds-regarde">Gazelle bleu</p>' in page and '<p class="bouton">Prêt</p>' in page


def test_une_fonction_reprend_les_ecrans_que_traversent_ses_gestes(projet):
    (projet / MAQUETTE).write_text(re.sub(r'data-fonctions="[^"]*"', "", lire(projet, MAQUETTE)), encoding="utf-8")
    lancer(projet)
    contenu = lire(projet, "produit/design/design-system.md")
    assert re.search(r"\| F-01 · [^|]*\| « Noter le vélo » \| #noter, #velo-note \| chiffre, liste,", contenu)
    assert re.search(r"\| F-02 · [^|]*\| « à rendre ce soir », « Prêt » \| #atelier, #velo-pret \| chiffre, liste,", contenu)


def test_les_motifs_montrent_les_regles_qui_les_suivent(projet):
    (projet / F01_FICHIER).write_text(F01.replace("D'après : bon sens", "D'après : M-01"), encoding="utf-8")
    reussir(projet)
    assert re.search(r"\| M-01 · .* \| #velo-note, #velo-pret \| R-02 \|", lire(projet, "produit/design/design-system.md"))


# --- La page à regarder ---------------------------------------------------------------------------------------------------------------------

def test_la_page_montre_les_gestes_et_les_vrais_composants(projet):
    choisir(projet, ("mots: ", "composants: {jauge: \"la part déjà faite\"}\nmots: "), ("  gris: froid", "  barre: pleine"))
    redessiner(projet, ('<span class="badge attente">Ce soir</span>', '<span class="badge attente">Ce soir</span><span class="jauge"><b class="jauge-part"></b></span>'),
               (STYLE, f"{STYLE}\n.jauge {{ height: 6px; }}"))
    reussir(projet)
    page = lire(projet, "produit/design/design-system.html")
    assert "{{" not in page and "<strong>jauge</strong> la part déjà faite" in page and ".jauge { height: 6px; }" in page
    assert page.count('<i></i>') == 3 and page.count('<i class="ds-tape"></i>') == 2  # deux clics et deux champs, un clic
    for composant in ("barre", "chiffre", "liste", "badge", "message", "champ", "choix", "bouton", "vide", "bulle"):
        assert f"<strong>{composant}</strong>" in page, composant
    assert "<strong>contenu</strong>" not in page
    assert '../maquette/maquette.html#atelier' in page and 'href="#' not in re.sub(r'<use href="#i-', "", page)


@pytest.mark.parametrize("ajout, attendu", [
    ('<li class="ligne presse"><a class="texte" href="#velo">Gazelle</a></li>',
     '<ul class="liste"><li class="ligne presse"><a class="texte" href="../maquette/maquette.html#velo">Gazelle</a></li></ul>'),
    ('</ul><table class="tableau"><tr class="presse"><td>Gazelle</td></tr></table><ul class="liste">',
     '<table class="tableau"><tr class="presse"><td>Gazelle</td></tr></table>'),
    ('</ul><p class="presse">Gazelle</p><ul class="liste">', '<p class="presse">Gazelle</p>'),
])
def test_une_ligne_se_montre_dans_sa_liste_ou_son_tableau(projet, ajout, attendu):
    """Sans eux, le navigateur la sort de son cadre, et le cadre reste vide."""
    choisir(projet, ("mots: ", 'composants: {presse: "ce qui part en premier"}\nmots: '))
    ligne = '<li class="ligne"><a class="texte" href="#velo"><strong>Vélo pliant, M. Claes</strong>'
    redessiner(projet, (ligne, ajout + ligne), (STYLE, f"{STYLE}\n.presse {{ font-weight: 700; }}"))
    lancer(projet)
    assert f'<div class="ds-montre">{attendu}</div>' in lire(projet, "produit/design/design-system.html")


def test_la_page_reste_valide_avec_des_composants_repetes(projet):
    reussir(projet)
    page = lire(projet, "produit/design/design-system.html")
    doubles = [i for i, combien in Counter(re.findall(r'\bid="([^"]+)"', page)).items() if combien > 1]
    assert not doubles
    assert set(re.findall(r'\bfor="([^"]+)"', page)) <= set(re.findall(r'\bid="([^"]+)"', page))


def test_la_page_ne_prend_pas_un_texte_pour_du_html(projet):
    choisir(projet, ("Un établi bien rangé", "Un <b>établi</b> & {{gestes}}"))
    redessiner(projet, ("Révision</small>", "Révision &lt;complète&gt;</small>"))
    reussir(projet)
    page = lire(projet, "produit/design/design-system.html")
    assert "Un &lt;b&gt;établi&lt;/b&gt; &amp; {{gestes}}" in page and "Révision &lt;complète&gt;" in page


# --- L'inventaire ---------------------------------------------------------------------------------------------------------------------------

def test_l_inventaire_decrit_une_maquette_sans_systeme(projet):
    (projet / "produit/design/systeme.yaml").unlink()
    ecrire_maquette(projet, VELOS, (STYLE, f"{STYLE}\n.badge {{ color: #245a4c; }}"))
    avant = fichiers(projet)
    sortie = reussir(projet, "--inventaire")
    for attendu in ["Inventaire : 7 écrans.", "- « Enregistrer » : plein sur #noter, #noter-erreur", "- « Corriger » : secondaire petit, au milieu sur #velo",
                    "Téléphone du client (id « velo-tel »)", "À rendre (id « rendre », déjà rempli ou facultatif)", "Composants : barre 7,",
                    ".badge, « color: #245a4c »", "- #atelier → #noter → #noter-erreur : 2 clics, 3 champs"]:
        assert attendu in sortie, attendu
    assert fichiers(projet) == avant


def test_l_inventaire_compte_chaque_porte_a_part(projet):
    sortie = reussir(projet, "--inventaire")
    assert "- #premier-jour → #noter → #velo-note : 2 clics, 2 champs" in sortie
    assert "- #premier-jour → #noter → #atelier : 2 clics, 2 champs" in sortie   # le retour mène à l'écran d'ouverture
    assert "- #premier-jour → #noter → #atelier →" not in sortie                 # qui a son propre compte


def test_une_maquette_sans_formulaire(projet):
    (projet / MAQUETTE).write_text('<main><section class="ecran" id="a" data-depart><p>Rien<p>ici</section></main>', encoding="utf-8")
    assert "Ce qu'on remplit\n- rien" in reussir(projet, "--inventaire")
