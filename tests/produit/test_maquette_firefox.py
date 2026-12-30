"""Tests de la maquette dans Firefox : ce qui se mesure, ce qui se photographie, et ce qui se nettoie.

Sautés si Firefox n'est pas installé. Lancement, depuis la racine de la base : uv run --with pytest pytest -q tests
"""

import json
import shutil
import signal
import subprocess
import tempfile
import time
import zlib
from pathlib import Path

import pytest
from aides_maquette import CAPTURES, COMPOSANTS, ICI, MAQUETTE, SCRIPT, VELOS, ecrire, lancer, parties, projet  # noqa: F401

pytestmark = pytest.mark.skipif(not (shutil.which("firefox") or shutil.which("firefox-esr")), reason="Firefox n'est pas installé")

def restes_de_firefox(projet):
    """Les profils temporaires de ce projet : d'autres tests peuvent avoir le leur au même moment."""
    nom = f"maquette-{zlib.crc32(str(projet.resolve()).encode()):08x}-*"
    return [reste for dossier in (Path.home() / "snap/firefox/common", Path(tempfile.gettempdir())) for reste in dossier.glob(nom)]


def test_une_bonne_maquette_passe_et_donne_ses_images(projet):
    ecrire(projet, VELOS)
    captures = projet / CAPTURES
    captures.mkdir()
    for ancienne in ("planche-1.png", "planche-9.png", "note.txt"):
        (captures / ancienne).write_text("ancienne")
    resultat = lancer(projet)
    assert resultat.returncode == 0 and "Rien à corriger." in resultat.stdout, resultat.stdout + resultat.stderr
    assert "planche-1.png : #atelier, #noter, #noter-erreur, #velo" in resultat.stdout
    assert "planche-2.png : #prevenir, #recu, #premier-jour" in resultat.stdout
    assert sorted(f.name for f in captures.iterdir()) == [".gitignore", "note.txt", "planche-1.png", "planche-2.png"]
    assert (captures / "planche-1.png").read_bytes().startswith(b"\x89PNG") and (captures / ".gitignore").read_text() == "*\n"
    largeur = int.from_bytes((captures / "planche-1.png").read_bytes()[16:20], "big")
    assert 1400 < largeur <= 1568  # au-delà, l'image serait réduite avant d'être lue
    assert not restes_de_firefox(projet)

    resultat = lancer(projet, "--ecrans", "#velo, noter")
    assert "retouche-1.png : #noter, #velo" in resultat.stdout and (captures / "planche-2.png").exists()


def test_tous_les_composants_de_la_base_sont_lisibles_et_touchables(projet):
    ecrire(projet, COMPOSANTS)
    resultat = lancer(projet)
    corriger, regarder = parties(resultat.stdout)
    assert resultat.returncode == 0 and not corriger, resultat.stdout
    assert regarder.count("\n- ") == 0 and "#longue : il faut faire défiler pour voir le bouton principal" in regarder
    assert "planche-1.png : #longue, #courriel, #arabe\n" in resultat.stdout and "planche-2.png : #ordinateur" in resultat.stdout


RATES = """
<section class="ecran" id="un" data-titre="Un" data-etapes="P-1 P-2 P-3" data-fonctions="F-01 F-02" data-depart><div class="contenu">
  <p class="pale" style="color:#aaa">Texte trop pâle</p>
  <p class="pale" style="color:#999">Un autre</p>
  <p class="voile" style="opacity:.4">Texte voilé</p>
  <p class="grand" style="color:#888;font-size:26px">Grand texte gris</p>
  <p class="photo" style="color:#fff;background:linear-gradient(#000,#111)">Sur une image, à juger à l'œil</p>
  <p class="mini" style="font-size:10px">Texte minuscule</p>
  <p class="champ"><label for="a">Nom</label><input id="a" class="serre" style="font-size:13px" placeholder="Écrire ici"></p>
  <p class="champ"><label for="b">Ville</label><input id="b" class="rose" style="color:#f3a6c0" value="Gand"></p>
  <p><a class="court" style="display:inline-block" href="#deux">ok</a></p>
  <p>Un mot dans <a class="phrase" href="#deux">une phrase</a> peut rester petit.</p>
  <label class="coche"><input type="checkbox"> D'accord</label>
  <p class="large" style="width:520px;background:#eee">Bloc trop large</p>
  <div class="bande" style="overflow-x:auto;width:200px"><p style="width:900px">Lundi mardi mercredi</p></div>
  <p class="coupe" style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap;width:120px">Un nom bien trop long</p>
  <p class="cache" style="visibility:hidden;font-size:8px;color:#fff">Invisible</p>
  <div style="height:900px"></div>
  <a class="bouton" href="#deux">Continuer</a>
</div><a class="colle" style="position:fixed;bottom:0;padding:20px" href="#deux">Collé</a></section>
<section class="ecran" id="deux" data-titre="Deux" data-fin><div class="contenu"><p class="pale" style="color:#aaa">Encore pâle</p><div style="height:900px"></div></div>
  <div class="action-bas" style="bottom:0"><a class="bouton" href="#un">Payer</a></div><nav class="onglets"><a href="#un">Onglet</a></nav></section>
"""


def test_chaque_defaut_visible_est_trouve(projet):
    ecrire(projet, RATES, ("// Du confort seulement", "fonctionAbsente();\n// Du confort seulement"))
    resultat = lancer(projet)
    corriger, regarder = parties(resultat.stdout)
    assert resultat.returncode == 1
    for attendu in (
        "#un, #deux : texte trop pâle, contraste de 2,1 pour 4,5 demandés : p.pale « Texte trop pâle » et 2 autres",
        "pour 4,5 demandés : p.voile « Texte voilé »",
        "pour 4,5 demandés : input.rose « Gand »",
        "#un : texte de 10 px, minimum 12 : p.mini « Texte minuscule »",
        "#un : champ écrit en 13 px : sous 16, un iPhone grossit la page dès qu'on le touche : input.serre",
        "px pour 44 demandés : a.court « ok »",
        "px pour 44 demandés : label.coche « D'accord »",
        "px de large pour un écran de 390, à cause de p.large « Bloc trop large »",
        "#deux : caché par « Onglet » tant qu'on ne fait pas défiler jusqu'en bas : a.bouton « Payer »",
        "« position: fixed » sort du cadre sur un ordinateur, utilise « sticky » : a.colle « Collé »",
        "erreur de script : ReferenceError: fonctionAbsente is not defined",
    ):
        assert attendu in corriger, f"{attendu}\n---\n{resultat.stdout}"
    for attendu in ("#un : il faut faire défiler pour voir le bouton principal : a.bouton « Continuer »",
                    "#un : une zone défile de côté, est-ce que ça se voit ? div.bande", "coupé par des points de suspension : p.coupe"):
        assert attendu in regarder, f"{attendu}\n---\n{resultat.stdout}"
    assert "Lundi" not in corriger  # ce qui défile dans sa bande ne fait pas déborder la page
    for innocent in ("p.grand", "p.photo", "a.phrase", "p.cache", "a.bouton « Continuer » et"):
        assert innocent not in resultat.stdout, resultat.stdout


def test_un_style_du_projet_qui_casse_l_affichage_se_voit(projet):
    ecrire(projet, VELOS, ("/* 6. Propre à ce projet */", "#recu, #recu:target { display: flex; }"))
    resultat = lancer(projet)
    corriger, _ = parties(resultat.stdout)
    assert resultat.returncode == 1 and "à l'ouverture, on voit #atelier, #recu au lieu de #atelier" in corriger
    assert "#noter : en y allant, on voit #noter, #recu" in corriger


def test_une_commande_interrompue_ne_laisse_pas_de_firefox(projet):
    ecrire(projet, VELOS)
    processus = subprocess.Popen(["uv", "run", "--quiet", str(SCRIPT), "--dossier", str(projet)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    fin = time.monotonic() + 20
    while not restes_de_firefox(projet) and time.monotonic() < fin:
        time.sleep(0.05)
    assert restes_de_firefox(projet)
    time.sleep(0.5)
    processus.send_signal(signal.SIGTERM)
    processus.wait(30)
    assert not restes_de_firefox(projet)


def test_les_gestes_de_la_page_de_base(projet):
    """Ce qu'on tape réapparaît plus loin, Entrée vaut le bouton, #planche montre tout, et un vieux navigateur affiche le départ."""
    ecrire(projet, VELOS, ("<h2>Freins et chaîne</h2>", '<p id="typo">« Prêt » à 18 h 30 : 1 245 €, 3 hommes, 2 h, oui !</p>'
                           '<p id="typo-ar" lang="ar">45 € : 2</p>'))
    resultat = subprocess.run(["uv", "run", "--quiet", "--with", "pyyaml", "--with", "websockets", "python", str(ICI / "gestes_maquette.py"),
                               str(SCRIPT.parent), str(projet / MAQUETTE)], capture_output=True, text=True, timeout=60)
    assert resultat.returncode == 0, resultat.stderr
    assert json.loads(resultat.stdout) == {
        "au depart": ["atelier"], "tape": "Koga gris", "efface": "Gazelle bleu, Mme Peeters", "apres entree": "#noter-erreur",
        "planche": 7, "largeur prise par la barre": 0, "sans script": ["atelier"], "sans script, par lien": ["noter"], "navigateur ancien": ["atelier"],
        "typographie": "«_Prêt_» à 18_h_30_: 1_245_€, 3 hommes, 2_h, oui_!", "arabe": "45 € : 2",
    }
