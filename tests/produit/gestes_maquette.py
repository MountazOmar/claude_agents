"""Joue quelques gestes dans une maquette et rend ce qu'on y voit. Lancé par test_maquette.py.

Usage : python gestes_maquette.py <dossier de maquette.py> <maquette.html>
"""

import json
import re
import sys
import threading
from pathlib import Path

sys.path.insert(0, sys.argv[1])
import maquette  # noqa: E402

page = Path(sys.argv[2]).read_text(encoding="utf-8")
pages = {"/": page.encode(), "/sans-script": re.sub(r"<script>.*?</script>", "", page, flags=re.DOTALL).encode(),
         "/ancien": page.replace("body:not(:has(.ecran:target)) .ecran[data-depart] { display: flex; }", "")
         .replace("CSS.supports('selector(:has(a))')", "false").encode()}
VISIBLES = "[...document.querySelectorAll('.ecran')].filter((e) => getComputedStyle(e).display !== 'none').map((e) => e.id)"

serveur = maquette.ouvrir_serveur("127.0.0.1", 0, pages.get)
threading.Thread(target=serveur.serve_forever, daemon=True).start()
racine = f"http://127.0.0.1:{serveur.server_address[1]}/"
vu = {}
with maquette.ouvrir_firefox(maquette.trouver_firefox(), "maquette-gestes-") as session:
    session.aller(racine)
    vu["au depart"] = session.demander(f"() => JSON.stringify({VISIBLES})")
    vu |= session.demander("""async () => {
      const champ = document.getElementById('velo-nom'), titre = document.querySelector('[data-montre="velo"]'), vu = {};
      const taper = (texte) => { champ.value = texte; champ.dispatchEvent(new Event('input', { bubbles: true })); return titre.textContent; };
      vu.tape = taper('Koga gris');
      vu.efface = taper('  ');
      champ.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true }));
      await new Promise((fin) => setTimeout(fin, 50));
      vu['apres entree'] = location.hash;
      location.hash = '#planche';
      await new Promise((fin) => setTimeout(fin, 50));
      vu['largeur prise par la barre'] = innerWidth - document.documentElement.clientWidth;
      vu.planche = [...document.querySelectorAll('.ecran')].filter((e) => getComputedStyle(e).display !== 'none').length;
      return JSON.stringify(vu);
    }""")
    vu["typographie"] = session.demander("() => JSON.stringify(document.querySelector('#typo').textContent.replace(/\\u00a0/g, '_'))")
    vu["arabe"] = session.demander("() => JSON.stringify(document.querySelector('#typo-ar').textContent.replace(/\\u00a0/g, '_'))")
    session.aller(racine + "sans-script")
    vu["sans script"] = session.demander(f"() => JSON.stringify({VISIBLES})")
    vu["sans script, par lien"] = session.demander(
        f"async () => {{ document.querySelector('#atelier .action-bas a').click(); await new Promise((f) => setTimeout(f, 50)); return JSON.stringify({VISIBLES}); }}")
    session.aller(racine + "ancien")
    vu["navigateur ancien"] = session.demander(f"() => JSON.stringify({VISIBLES})")
serveur.shutdown()
print(json.dumps(vu, ensure_ascii=False))
