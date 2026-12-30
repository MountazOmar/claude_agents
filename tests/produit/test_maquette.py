"""Tests du contrôle d'une maquette, sans navigateur (skill prototype de la vague produit).

Lancement, depuis la racine de la base : uv run --with pytest pytest -q tests
"""

import re
import signal
import subprocess
import urllib.error
import urllib.request

import pytest
from aides_maquette import BASE, CAPTURES, MAQUETTE, SCRIPT, SKILL, VELOS, controler, ecrire, lancer, parties, projet  # noqa: F401

# --- Créer

def test_nouvelle_part_de_la_base_et_porte_le_nom_du_produit(projet):
    (projet / "projet.yaml").write_text('nom: "Pont & Fils"\n', encoding="utf-8")
    resultat = lancer(projet, "--nouvelle")
    assert resultat.returncode == 0, resultat.stderr
    page = (projet / MAQUETTE).read_text(encoding="utf-8")
    assert "<title>Pont &amp; Fils</title>" in page
    assert page.replace("Pont &amp; Fils", "Maquette", 1) == BASE.read_text(encoding="utf-8")


def test_nouvelle_ne_remplace_jamais_une_maquette(projet):
    ecrire(projet, VELOS)
    avant = (projet / MAQUETTE).read_bytes()
    resultat = lancer(projet, "--nouvelle")
    assert resultat.returncode == 1 and "existe déjà" in resultat.stderr
    assert (projet / MAQUETTE).read_bytes() == avant


def test_une_maquette_neuve_demande_ses_ecrans(projet):
    lancer(projet, "--nouvelle")
    resultat = lancer(projet)
    assert resultat.returncode == 1 and "aucun écran" in resultat.stdout


@pytest.mark.parametrize("absent, attendu", [
    ("projet.yaml", "n'est pas un projet"),
    ("produit/fonctions.yaml", "/produit:premiere-version"),
])
def test_sans_projet_ou_sans_parcours_rien_n_est_cree(projet, absent, attendu):
    (projet / absent).unlink()
    resultat = lancer(projet, "--nouvelle")
    assert resultat.returncode == 2 and attendu in resultat.stderr
    assert not (projet / MAQUETTE).exists()


def test_sans_maquette_le_script_dit_comment_la_creer(projet):
    resultat = lancer(projet)
    assert resultat.returncode == 2 and "--nouvelle" in resultat.stderr


@pytest.mark.parametrize("contenu", ["parcours: [", "parcours: rien\nfonctions: {}", "parcours: {P-1: a}\nfonctions: {F-01: texte}"])
def test_un_fichier_de_fonctions_illisible_arrete_sans_trace_python(projet, contenu):
    ecrire(projet, VELOS)
    (projet / "produit/fonctions.yaml").write_text(contenu, encoding="utf-8")
    resultat = lancer(projet, "--sans-navigateur")
    assert resultat.returncode == 2 and "fonctions.yaml" in resultat.stderr and "Traceback" not in resultat.stderr


# --- Le fichier

def test_une_maquette_complete_n_a_rien_a_corriger(projet):
    resultat = controler(projet)
    assert resultat.returncode == 0, resultat.stdout
    assert "7 écrans, 3 étapes sur 3, langue « fr »" in resultat.stdout
    assert "Rien à corriger dans le fichier." in resultat.stdout and "À regarder" not in resultat.stdout
    assert "Pas d'image : aucun écran n'a été ouvert. Rien n'est vérifié sur ce qui dépasse" in resultat.stdout  # et le script le dit


LIEN = '<a class="bouton" href="#prevenir">Le vélo est prêt</a>'
CONTENU = "<h2>Freins et chaîne</h2>"
RECU = 'data-qui="la cliente" data-etapes="P-3" data-fonctions="F-03" data-fin'


@pytest.mark.parametrize("avant, apres, attendu", [
    ('<html lang="fr">', "<html>", "n'a pas de langue"),
    ("<title>Vélo Prêt</title>", "<title>Maquette</title>", "le nom du produit"),
    ("width=device-width, initial-scale=1", "width=980", "minuscule sur un téléphone"),
    (" data-depart>", ">", "un seul écran de départ, marqué data-depart"),
    ('id="recu"', 'id="recu" data-depart', "(ici #atelier, #recu)"),
    ('id="velo-tel-2"', 'id="velo-tel"', "l'identifiant « velo-tel » sert 2 fois"),
    ('id="recu"', 'id="Reçu"', "« Ce que reçoit la cliente » a besoin d'un id en minuscules"),
    ('data-titre="Un vélo"', "", "#velo : sans data-titre"),
    (LIEN, LIEN.replace("#prevenir", "#preuve"), "#velo : un lien mène à #preuve, qui n'existe pas"),
    (LIEN, LIEN.replace("#prevenir", "#"), "#velo : un lien sans destination"),
    (LIEN, LIEN.replace('href="#prevenir"', ""), "#velo : un lien sans destination"),
    (LIEN, LIEN.replace("#prevenir", "tel:+32470"), "« tel:+32470 » sort de la maquette"),
    (LIEN, LIEN.replace("#prevenir", "https://exemple.be"), "« https://exemple.be » sort de la maquette"),
    (RECU, RECU.replace(" data-fin", ""), "#recu : on reste coincé"),
    (CONTENU, "<button>Payer</button>", "#velo : un <button> qui ne fait rien"),
    (CONTENU, "<form></form>", "#velo : un <form> recharge la page"),
    (CONTENU, '<img src="data:image/png;base64,AA==">', "#velo : une image sans alt"),
    (CONTENU, '<a href="#recu"><svg></svg></a>', "#velo : <a> sans texte"),
    (CONTENU, "<input>", "#velo : un champ sans <label>"),
    (CONTENU, '<label for="autre">Nom</label><select id="ici"></select>', "#velo : un champ sans <label>"),
    (CONTENU, '<img alt="" src="https://exemple.be/v.png">', "<img> va chercher « https://exemple.be/v.png »"),
    (CONTENU, '<p style="background:url(fond.png)">x</p>', "le style va chercher « fond.png »"),
    ("/* 6. Propre à ce projet */", "@import 'https://exemple.be/p.css';", "le style va chercher"),
    ("</head>", '<link rel="stylesheet" href="p.css"></head>', "<link> va chercher « p.css »"),
    ("</head>", '<script src="p.js"></script></head>', "<script> va chercher « p.js »"),
    ('data-etapes="P-3" data-fonctions="F-03" data-fin', 'data-etapes="P-9" data-fin', "#recu : l'étape « P-9 » n'existe pas dans fonctions.yaml"),
    ('data-fonctions="F-02">', 'data-fonctions="F-02,F-01">', "#velo : la fonction « F-02,F-01 » s'écrit mal"),
    ('<main id="planche">', '<main id="planche" data-hors-ecran="P-7">', "data-hors-ecran : l'étape « P-7 » n'existe pas"),
    (CONTENU, "<p>Lorem ipsum dolor</p>", "#velo : il reste « Lorem »"),
    (CONTENU, "<p>Montant : {{prix}}</p>", "#velo : il reste « {{ »"),
    (CONTENU, "<p>[prix à compléter]</p>", "#velo : il reste « [prix à compléter] »"),
    (CONTENU, '<div class="ecran" id="autre" data-titre="Autre" data-fin></div>', "un écran commence avant la fin du précédent"),
])
def test_chaque_defaut_du_fichier_est_a_corriger(projet, avant, apres, attendu):
    resultat = controler(projet, (avant, apres))
    corriger, _ = parties(resultat.stdout)
    assert resultat.returncode == 1 and attendu in corriger, resultat.stdout


@pytest.mark.parametrize("apres", [
    '<button data-ouvre="menu">Menu</button>',
    '<button onclick="history.back()">Retour</button>',
    '<label>Nom <input></label>',
    '<input aria-label="Nom">',
    '<input type="hidden">',
    '<label for="n">Nom</label><input id="n">',
    '<input id="m"><label for="m">Nom</label>',
    '<a href="#recu" aria-label="Voir"><svg></svg></a>',
    '<a href="#recu"><img alt="Voir" src="data:image/png;base64,AA=="></a>',
    '<p style="background:url(data:image/png;base64,AA==)">x</p>',
    "<section><section>imbriqué</section></section>",
    "<p>2 clients attendent, 3 enfants, salle 2, le 12 mars, 2 490 000 €, 0470 •• •• 56</p>",
])
def test_ce_qui_est_correct_n_est_pas_signale(projet, apres):
    resultat = controler(projet, (CONTENU, apres))
    assert resultat.returncode == 0 and "À regarder" not in resultat.stdout, resultat.stdout


def test_un_ecran_sans_chemin_est_perdu_sauf_si_une_tache_y_commence(projet):
    lien = ('<a href="#premier-jour" aria-label="Chercher un vélo">', '<a href="#velo" aria-label="Chercher un vélo">')
    resultat = controler(projet, lien)
    assert resultat.returncode == 1 and "aucun lien ne mène à #premier-jour" in resultat.stdout
    resultat = controler(projet, lien, ('id="premier-jour"', 'id="premier-jour" data-tache="T-3"'))
    assert resultat.returncode == 0, resultat.stdout


def test_un_ecran_qui_ne_mene_qu_a_lui_meme_est_une_impasse(projet):
    resultat = controler(projet, (RECU, RECU.replace(" data-fin", "")), ("Merci, je passe", '<a href="#recu">Relire</a> Merci, je passe'))
    assert "#recu : on reste coincé" in resultat.stdout


def test_chaque_etape_a_son_ecran_ou_dit_qu_elle_se_passe_ailleurs(projet):
    sans = [(' data-etapes="P-3"', ""), (' data-etapes="P-3"', "")]
    resultat = controler(projet, *sans)
    assert resultat.returncode == 1 and "P-3 n'est sur aucun écran : « Le client est prévenu »" in resultat.stdout
    assert "2 étapes sur 3" in resultat.stdout
    resultat = controler(projet, *sans, ('<main id="planche">', '<main id="planche" data-hors-ecran="P-3">'))
    assert resultat.returncode == 0, resultat.stdout


@pytest.mark.parametrize("fonction, attendu", [
    ("F-04", "F-04 « Application mobile » est montrée alors qu'elle est « plus tard »"),
    ("F-06", "F-06 « Pièces détachées » est montrée alors qu'elle est « jamais »"),
])
def test_montrer_ce_qui_attend_se_signale_sans_bloquer(projet, fonction, attendu):
    resultat = controler(projet, (RECU, RECU.replace("F-03", f"F-03 {fonction}")))
    corriger, regarder = parties(resultat.stdout)
    assert resultat.returncode == 0 and not corriger and attendu in regarder


def test_une_fonction_du_parcours_jamais_montree_se_signale(projet):
    page = [(' data-fonctions="F-01 F-02"', ' data-fonctions="F-01"'), (' data-fonctions="F-02"', "")]
    resultat = controler(projet, *page)
    _, regarder = parties(resultat.stdout)
    assert resultat.returncode == 0 and "F-02 « Marquer un vélo comme prêt » fait partie de la première version" in regarder
    assert "F-05" not in resultat.stdout  # se connecter n'est pas une étape du parcours


@pytest.mark.parametrize("texte, attendu", [
    ("Client 1 et Client B", "« Client 1, Client B » sonne faux"),
    ("Appelle le 0470 12 34 56", "un numéro complet appartient peut-être à quelqu'un, masque des chiffres : 0470 12 34 56"),
    ("Appelle le +32 470 12 34 56", "masque des chiffres : +32 470 12 34 56"),
])
def test_des_donnees_peu_credibles_ou_trop_vraies_se_signalent(projet, texte, attendu):
    resultat = controler(projet, (CONTENU, f"<p>{texte}</p>"))
    corriger, regarder = parties(resultat.stdout)
    assert resultat.returncode == 0 and not corriger and attendu in regarder


@pytest.mark.parametrize("texte", ["Le client a payé la moitié", "L'enfant y est", "Rendez-vous le 06.01.2027 18 h 30", "0470 •• •• 56"])
def test_une_phrase_ou_une_date_ordinaire_ne_se_signale_pas(projet, texte):
    resultat = controler(projet, (CONTENU, f"<p>{texte}</p>"))
    assert resultat.returncode == 0 and parties(resultat.stdout) == ["", ""], resultat.stdout


def test_le_style_ou_est_le_probleme_donne_sa_ligne(projet):
    ecrire(projet, VELOS, ("/* 6. Propre à ce projet */", "/* 6 */\n.a { color: red; }\n.b { background: url(fond.png); }"))
    lignes = (projet / MAQUETTE).read_text(encoding="utf-8").splitlines()
    attendue = next(n for n, ligne in enumerate(lignes, start=1) if "fond.png" in ligne)
    assert f"ligne {attendue} : le style va chercher « fond.png »" in lancer(projet, "--sans-navigateur").stdout


def test_sans_firefox_le_script_le_dit_et_controle_quand_meme(projet):
    ecrire(projet, VELOS)
    resultat = lancer(projet, firefox="/absent/firefox")
    assert resultat.returncode == 0 and "Firefox est introuvable" in resultat.stdout
    assert "Rien n'est vérifié sur ce qui dépasse" in resultat.stdout and not (projet / CAPTURES).exists()


def test_un_firefox_qui_ne_demarre_pas_ne_fait_pas_tout_echouer(projet, tmp_path_factory):
    faux = tmp_path_factory.mktemp("faux") / "firefox"
    faux.write_text("#!/bin/sh\nexit 1\n")
    faux.chmod(0o755)
    ecrire(projet, VELOS)
    resultat = lancer(projet, firefox=str(faux))
    assert resultat.returncode == 0 and "Firefox n'a pas pu servir (Firefox s'est arrêté en démarrant)" in resultat.stdout


def test_un_ecran_demande_doit_exister(projet):
    ecrire(projet, VELOS)
    resultat = lancer(projet, "--ecrans", "noter ailleurs")
    assert resultat.returncode == 1 and "Écran inconnu : #ailleurs" in resultat.stderr


# --- La montrer

def test_servir_ne_donne_que_la_maquette(projet):
    ecrire(projet, VELOS)
    processus = subprocess.Popen(["uv", "run", "--quiet", str(SCRIPT), "--dossier", str(projet), "--servir", "--port", "0"],
                                 stdout=subprocess.PIPE, text=True)
    try:
        racine = processus.stdout.readline().split(" : ")[1].strip()
        lire = lambda chemin: urllib.request.urlopen(racine + chemin, timeout=5).read().decode()
        assert lire("") == (projet / MAQUETTE).read_text(encoding="utf-8")
        (projet / MAQUETTE).write_text("corrigée", encoding="utf-8")
        assert lire("?essai=2") == "corrigée"  # recharger montre la dernière version
        for ailleurs in ("projet.yaml", "../../projet.yaml", "produit/maquette/maquette.html", "planche"):
            with pytest.raises(urllib.error.HTTPError, match="404"):
                lire(ailleurs)
    finally:
        processus.send_signal(signal.SIGTERM)
        processus.wait(10)


# --- La méthode et la base se correspondent

def test_les_extraits_de_la_methode_n_utilisent_que_ce_que_la_base_contient():
    methode = (SKILL / "references/dessiner.md").read_text(encoding="utf-8")
    base = BASE.read_text(encoding="utf-8")
    extraits = "\n".join(re.findall(r"```html\n(.*?)```", methode, re.DOTALL))
    classes = {c for groupe in re.findall(r'class="([^"]+)"', extraits) for c in groupe.split()}
    composants = methode[methode.index("### Les composants"):]
    classes |= {c for c in re.findall(r"`\.?([a-z-]+)`", composants) if not c.startswith(("i-", "aria-"))}
    absentes = {c for c in classes if not re.search(rf"\.{re.escape(c)}\b", base)}
    assert classes and not absentes - {"lang"}, absentes
    icones = set(re.findall(r"\bi-[a-z]+\b", methode))
    assert icones and icones == set(re.findall(r'<symbol id="(i-[a-z]+)"', base))
