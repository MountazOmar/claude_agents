"""Tests du script de veille : choix des points, contrôle du relevé, effets sur le projet.

Lancement, depuis la racine de la base : uv run --with pytest pytest -q tests
"""

import re
import subprocess
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]
SCRIPT = RACINE / "plugins/business/skills/veille/scripts/suivre.py"
REPORTER = RACINE / "plugins/business/skills/etude-marche/scripts/reporter_sources.py"
VERIFIER = RACINE / "plugins/socle/skills/verifier-projet/scripts/verifier_projet.py"

ENTETE = "| ID | Titre | Lien | Publiée le | Consultée le | Fiabilité | Utilisée pour |\n|---|---|---|---|---|---|---|\n"
REGISTRE = "# Registre\n\n" + ENTETE + "".join(
    f"| S-{n} | Page {n} | https://exemple.org/{n} | non datée | 2026-11-01 | moyenne | veille |\n" for n in (201, 202, 203, 204))
SUIVI = """# Commentaire du fondateur, à garder
points:
  - id: V-01
    sujet: "Agendix : prix"
    type: prix
    question: "Quel tarif mensuel ?"
    page: https://exemple.org/201
    constat: "39 € par mois"
    vu_le: 2026-11-01
    source: S-201
    hypotheses: [prix_mensuel]
    priorite: 2
  - id: V-02
    sujet: "Planicoiff : acompte"
    type: concurrent
    question: "Propose-t-il l'acompte ?"
    constat: "pas d'acompte"
    vu_le: 2026-11-10
    source: S-202
    priorite: 1
  - id: V-03
    sujet: "Règle TVA"
    type: reglementation
    question: "Quel seuil ?"
    constat: "25 000 €"
    vu_le: 2026-11-01
    source: S-203
  - id: V-04
    sujet: "Nombre de salons"
    type: marche
    question: "Combien ?"
    constat: "11 800"
    vu_le: 2026-11-01
    source: S-204
    actif: false
"""
HYPOTHESES = """prix_mensuel:
  valeur: 39
  unite: EUR
  statut: décidé
  confiance: forte
  source: "fondateur, 2026-11-02 : « 39 € »"
  mis_a_jour: 2026-11-02
prix_bas:
  valeur: 31
  unite: EUR
  statut: estimé
  confiance: faible
  source: "bas de la fourchette [S-201]"
  mis_a_jour: 2026-11-02
sans_rapport:
  valeur: 1
  unite: EUR
  statut: estimé
  confiance: faible
  source: "autre chose [S-2010]"
  mis_a_jour: 2026-11-02
"""


@pytest.fixture
def projet(tmp_path):
    for nom, texte in {
        "projet.yaml": 'nom: "Salon Pro"\n',
        "business/sources.md": REGISTRE,
        "business/hypotheses.yaml": HYPOTHESES,
        "etudes/marche/b-concurrence.md": f"# Concurrence\n\nAgendix coûte 39 € [S-201].\n\n{ENTETE}| S-201 | Page 201 | https://exemple.org/201 | | | | |\n",
        "etudes/revues/2026-12-01-plan.md": "Vieille revue [S-201]\n",
        "etudes/veille/suivi.yaml": SUIVI,
    }.items():
        chemin = tmp_path / nom
        chemin.parent.mkdir(parents=True, exist_ok=True)
        chemin.write_text(texte, encoding="utf-8")
    return tmp_path


def lancer(projet, *args, script=SCRIPT):
    r = subprocess.run(["uv", "run", "--quiet", str(script), *args], cwd=projet, capture_output=True, text=True)
    assert "Traceback" not in r.stderr, r.stderr
    return r.returncode, r.stdout


def ecrire(projet, points, date="2026-12-15", nouveautes="[]", sources=("S-301",)):
    chemin = projet / f"etudes/veille/{date}-releve.md"
    lignes = "".join(f"| {s} | Page {s} | https://exemple.org/{s} | non datée | {date} | moyenne | veille |\n" for s in sources)
    chemin.write_text(f"# Relevé\n\n```yaml\npoints:\n{points}\nnouveautes: {nouveautes}\n```\n\n## Sources\n\n{ENTETE}{lignes}", encoding="utf-8")
    return f"etudes/veille/{date}-releve.md"


CHANGE = ('- {id: V-01, statut: changé, constat: "29 € par mois", extrait: "29 €/mois", '
          'page: "https://exemple.org/201", lecture: page, source: S-301}')
INCHANGE = '- {id: V-02, statut: inchangé, extrait: "pas d\'acompte", page: "https://exemple.org/202", lecture: page}'
RATE = '- {id: V-02, statut: non vérifié, raison: "page refusée"}'


# --- preparer ---

def test_choisit_les_points_dus_par_priorite(projet):
    code, sortie = lancer(projet, "preparer", "--date", "2026-12-15")
    assert code == 0
    assert "3 points suivis, 2 à revérifier" in sortie
    assert sortie.index("| V-02 |") < sortie.index("| V-01 |")
    assert "| V-03 |" not in sortie and "| V-04 |" not in sortie
    releve = (projet / "etudes/veille/2026-12-15-releve.md").read_text()
    assert "`S-300` à `S-399`" in releve and "constat_connu: 39 € par mois" in releve


def test_rien_a_faire_n_ecrit_rien(projet):
    code, sortie = lancer(projet, "preparer", "--date", "2026-11-12")
    assert code == 0
    assert "le prochain est V-01" in sortie and "2026-12-01" in sortie
    assert not list((projet / "etudes/veille").glob("*.md"))


def test_echeances_par_type_au_jour_pres(projet):
    chemin = projet / "etudes/veille/suivi.yaml"
    chemin.write_text(chemin.read_text().replace("    actif: false\n", ""))
    for date, dus in (("2026-11-30", ""), ("2026-12-01", "V-01"), ("2026-12-31", "V-03"), ("2027-04-29", "V-03"), ("2027-04-30", "V-04")):
        _, sortie = lancer(projet, "preparer", "--date", date, "--simulation")
        lignes = re.findall(r"^\| (V-\d+) \|", sortie, re.M)
        assert (max(lignes) if lignes else "") == dus, date


def test_une_verification_reussie_efface_les_echecs(projet):
    ecrire(projet, RATE)
    ecrire(projet, INCHANGE, "2026-12-20")
    _, sortie = lancer(projet, "preparer", "--date", "2027-02-01", "--simulation")
    assert "| V-02 | Planicoiff : acompte | 2026-12-20 |" in sortie


def test_max_reporte_le_reste(projet):
    _, sortie = lancer(projet, "preparer", "--date", "2026-12-15", "--max", "1")
    assert "Laissés pour la prochaine passe (1) : V-01" in sortie


def test_tout_ignore_l_echeance_mais_pas_les_points_arretes(projet):
    _, sortie = lancer(projet, "preparer", "--date", "2026-11-12", "--tout", "--simulation")
    assert "| V-03 |" in sortie and "| V-04 |" not in sortie
    assert not list((projet / "etudes/veille").glob("*.md"))


def test_points_choisis_et_inconnus(projet):
    _, sortie = lancer(projet, "preparer", "--date", "2026-11-12", "--points", "V-03", "--simulation")
    assert "| V-03 |" in sortie and "| V-01 |" not in sortie
    code, sortie = lancer(projet, "preparer", "--points", "V-99")
    assert code == 1 and "V-99" in sortie


def test_deux_passes_le_meme_jour_n_ecrasent_rien(projet):
    lancer(projet, "preparer", "--date", "2026-12-15")
    premier = projet / "etudes/veille/2026-12-15-releve.md"
    premier.write_text(premier.read_text() + "\nnote\n")
    _, sortie = lancer(projet, "preparer", "--date", "2026-12-15")
    assert "2026-12-15-releve-2.md" in sortie and "2026-12-15-2.md" in sortie
    assert premier.read_text().endswith("note\n")


def test_un_releve_non_rempli_ne_compte_pas(projet):
    lancer(projet, "preparer", "--date", "2026-12-15")
    _, sortie = lancer(projet, "preparer", "--date", "2026-12-16", "--simulation")
    assert "2 à revérifier" in sortie


def test_l_etat_suit_les_releves_sans_toucher_au_suivi(projet):
    ecrire(projet, f"{CHANGE}\n{RATE}")
    _, sortie = lancer(projet, "preparer", "--date", "2026-12-20")
    assert "1 à revérifier" in sortie and "(1 échec depuis)" in sortie
    lancer(projet, "preparer", "--date", "2027-01-20")
    releve = (projet / "etudes/veille/2027-01-20-releve.md").read_text()
    assert "constat_connu: 29 € par mois" in releve and "`S-400` à `S-499`" in releve
    assert (projet / "etudes/veille/suivi.yaml").read_text() == SUIVI


@pytest.mark.parametrize("avant, apres, attendu", [
    ("source: S-202", "source: S-999", "S-999 est absente"),
    ("[prix_mensuel]", "[prix_oublie]", "prix_oublie n'existe pas"),
    ("id: V-02", "id: V-01", "déjà pris"),
    ("type: marche", "type: meteo", "type « meteo » inconnu"),
    ("vu_le: 2026-11-10", "vu_le: novembre", "illisible"),
    ('constat: "25 000 €"', 'constat: ""', "manquant(s) : constat"),
])
def test_suivi_mal_forme(projet, avant, apres, attendu):
    chemin = projet / "etudes/veille/suivi.yaml"
    chemin.write_text(chemin.read_text().replace(avant, apres))
    code, sortie = lancer(projet, "preparer", "--date", "2026-12-15")
    assert code == 1 and attendu in sortie


def test_sans_suivi_ou_sans_projet(projet, tmp_path_factory):
    (projet / "etudes/veille/suivi.yaml").unlink()
    assert lancer(projet, "preparer")[0] == 2
    assert lancer(tmp_path_factory.mktemp("vide"), "preparer")[0] == 2


# --- bilan ---

def test_bilan_relie_le_changement_au_projet(projet):
    code, sortie = lancer(projet, "bilan", ecrire(projet, f"{CHANGE}\n{RATE}"))
    assert code == 0, sortie
    assert "1 sur 2 points vérifiés" in sortie
    assert "Avant (2026-11-01, S-201) : 39 € par mois" in sortie and "Maintenant (S-301) : 29 € par mois" in sortie
    assert "`prix_mensuel` = 39 (décidé, choix du fondateur)" in sortie and "`prix_bas`" in sortie
    assert "sans_rapport" not in sortie
    assert "etudes/marche/b-concurrence.md (ligne 3)" in sortie
    assert "etudes/revues" not in sortie and "business/sources.md (" not in sortie
    assert "Non vérifié : on ne sait pas si ça a changé" in sortie and "page refusée" in sortie


def test_bilan_signale_les_points_oublies(projet):
    _, sortie = lancer(projet, "bilan", ecrire(projet, CHANGE))
    assert re.search(r"à revérifier : V-02$", sortie, re.M)


def test_bilan_compare_a_l_etat_d_avant_ce_releve(projet):
    premier = ecrire(projet, f"{CHANGE}\n{INCHANGE}")
    ecrire(projet, CHANGE.replace("29 €", "25 €").replace("S-301", "S-401"), "2027-01-20", sources=("S-401",))
    _, sortie = lancer(projet, "bilan", premier)
    assert "S-201) : 39 € par mois" in sortie
    code, sortie = lancer(projet, "bilan", "etudes/veille/2027-01-20-releve.md")
    assert code == 0 and "Avant (2026-12-15, S-201, S-301) : 29 € par mois" in sortie


@pytest.mark.parametrize("fiche, attendu", [
    ("- {id: V-02, statut: inchangé, lecture: page}", "sans preuve"),
    ("- {id: V-02, statut: à remplir}", "statut « à remplir »"),
    ("- {id: V-02, statut: non vérifié}", "raison"),
    ("- {id: V-42, statut: inchangé}", "n'est pas dans"),
    (f"{INCHANGE}\n{INCHANGE}", "deux fois"),
    (INCHANGE.replace("lecture: page", "lecture: vite"), "« lecture » vaut"),
    (CHANGE.replace("29 € par mois", "39 €  PAR mois"), "le même qu'avant"),
    (CHANGE.replace("S-301", "S-201"), "ancienne source"),
    (CHANGE.replace("S-301", "S-777"), "S-777 n'est définie"),
    (CHANGE.replace("changé", "corrigé"), "en quoi l'ancien constat était faux"),
])
def test_bilan_refuse_un_statut_sans_preuve(projet, fiche, attendu):
    code, sortie = lancer(projet, "bilan", ecrire(projet, fiche))
    assert code == 1 and attendu in sortie


def test_extrait_seulement_et_correction_sont_distingues(projet):
    fiches = CHANGE.replace("lecture: page", "lecture: extrait") + "\n" + (
        '- {id: V-02, statut: corrigé, constat: "acompte proposé", extrait: "acompte depuis 2024", page: "https://exemple.org/x", '
        'lecture: page, source: S-302, raison: "page non lue"}')
    code, sortie = lancer(projet, "bilan", ecrire(projet, fiches, sources=("S-301", "S-302")))
    assert code == 0, sortie
    assert "À confirmer" in sortie and "l'étude se trompait" in sortie and "Raison : page non lue" in sortie


def test_un_point_inchange_garde_sa_reserve(projet):
    fiche = INCHANGE.replace("lecture: page}", 'lecture: page, raison: "prix mensuel non lu"}')
    _, sortie = lancer(projet, "bilan", ecrire(projet, fiche))
    assert "V-02 · Planicoiff : acompte · réserve : prix mensuel non lu" in sortie


def test_nouveautes(projet):
    bonne = '[{sujet: Coiffeo, type: concurrent, constat: "25 €", extrait: "25 €", page: "https://exemple.org/c", lecture: page, source: S-301}]'
    code, sortie = lancer(projet, "bilan", ecrire(projet, INCHANGE, nouveautes=bonne))
    assert code == 0 and "Coiffeo (concurrent, S-301) : 25 €" in sortie
    code, sortie = lancer(projet, "bilan", ecrire(projet, INCHANGE, nouveautes=bonne.replace('extrait: "25 €", ', "")))
    assert code == 1 and "manquant(s) : extrait" in sortie


def test_yaml_casse_donne_la_ligne(projet):
    code, sortie = lancer(projet, "bilan", ecrire(projet, "- {id: V-01, statut: [}"))
    assert code == 1 and "illisible" in sortie and "ligne" in sortie


def test_la_chaine_complete_reste_coherente(projet):
    for nom in ("contexte", "decisions"):
        (projet / f"business/{nom}.md").write_text("# Vide\n")
    (projet / "projet.yaml").write_text("nom: x\ncree_le: 2026-11-02\nstade: idee\nmarche: Belgique\nambition: bootstrap\nvagues: [business]\n")
    hypotheses = projet / "business/hypotheses.yaml"
    hypotheses.write_text(hypotheses.read_text().replace("S-2010", "S-204"))
    releve = ecrire(projet, f"{CHANGE}\n{RATE}")
    code, sortie = lancer(projet, releve, script=REPORTER)
    assert code == 0 and "S-301" in sortie
    lancer(projet, "preparer", "--date", "2027-02-01")  # un relevé encore vide ne doit pas non plus gêner
    code, sortie = lancer(projet, script=VERIFIER)
    assert "0 erreur" in sortie, sortie
