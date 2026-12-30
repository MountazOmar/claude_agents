"""Tests de la carte des opportunités (skill evaluer-idees).

Lancement, depuis la racine de la base : uv run --with pytest pytest -q tests
"""

import re
import shutil
import subprocess
from pathlib import Path

import pytest

RACINE = Path(__file__).resolve().parents[2]
SKILL = RACINE / "plugins/business/skills/evaluer-idees"
SCRIPT = SKILL / "scripts/cartographier.py"
COMPARER = SKILL / "scripts/comparer_idees.py"
REPORTER = RACINE / "plugins/business/skills/etude-marche/scripts/reporter_sources.py"
VERIFIER = RACINE / "plugins/socle/skills/verifier-projet/scripts/verifier_projet.py"

ENTETE = "| ID | Titre | Lien | Publiée le | Consultée le | Fiabilité | Utilisée pour |\n|---|---|---|---|---|---|---|\n"
DOCUMENT = """# Où sont les opportunités ?

Un texte écrit avant.

<!-- carte : remplie par cartographier.py -->
<!-- fin de la carte -->

Un texte écrit après.
"""


def sources(*idents):
    return "\n## Sources\n\n" + ENTETE + "".join(
        f"| {s} | Page {s} | https://exemple.org/{s} | 2026-10 | 2026-12-01 | forte | test |\n" for s in idents)


def segment(ident, taille='{valeur: 2100, statut: sourcé, source: "[S-101]"}'):
    return f'- {{id: {ident}, nom: "Clients {ident}", taille: {taille}, decide: "le gérant", joindre: "annuaire [S-101]"}}\n'


def douleur(ident, seg="a", nature="constatée", **autres):
    champs = {"id": ident, "segment": seg, "douleur": f'"problème {ident}"', "frequence": '"chaque semaine"',
              "cout": '"45 €"', "aujourd_hui": '"à la main"', "paient": '"rien trouvé"', "nature": nature,
              "preuves": '"un forum [S-101]"', **autres}
    return "- {" + ", ".join(f"{c}: {v}" for c, v in champs.items() if v is not None) + "}\n"


def solution(ident, presence="vendue ici", **autres):
    champs = {"id": ident, "nom": f'"Outil {ident}"', "type": "logiciel", "prix": '"59 €"', "presence": presence,
              "source": '"[S-201]"', **autres}
    return "- {" + ", ".join(f"{c}: {v}" for c, v in champs.items() if v is not None) + "}\n"


def couvre(douleur, solution, quoi, manque=None, **autres):
    if manque is None and quoi in ("en partie", "non"):
        manque = "prix"
    champs = {"douleur": douleur, "solution": solution, "couvre": quoi, "manque": manque, "pourquoi": '"lu"',
              "source": '"[S-201]"', **autres}
    return "- {" + ", ".join(f"{c}: {v}" for c, v in champs.items() if v is not None) + "}\n"


def notes(ident, probleme=2, paiement=2, acces=2, confiance="moyenne"):
    lignes = "".join(f'    {c}: {{note: {n}, confiance: {confiance}, raison: "constaté [S-101]"}}\n'
                     for c, n in (("probleme", probleme), ("paiement", paiement), ("acces", acces)))
    return f"  {ident}:\n{lignes}"


@pytest.fixture
def carte(tmp_path):
    dossier = tmp_path / "idees/cartes/essai"
    dossier.mkdir(parents=True)
    return dossier


def demande(carte, segments, douleurs, nom="demande.md", idents=("S-101",), prose=""):
    (carte / nom).write_text(f"# Demande\n{prose}\n```yaml\nsegments:\n{segments}\ndouleurs:\n{douleurs}```\n" + sources(*idents),
                             encoding="utf-8")


def offre(carte, solutions, couvertures, nom="offre.md", idents=("S-201",)):
    (carte / nom).write_text(f"# Offre\n\n```yaml\nsolutions:\n{solutions}\ncouverture:\n{couvertures}```\n" + sources(*idents),
                             encoding="utf-8")


def noter(carte, *blocs):
    (carte / "notes.yaml").write_text("notes:\n" + "".join(blocs), encoding="utf-8")


def une_carte(carte, couvertures, *, nature="constatée", presences=None, **valeurs):
    """Une carte d'un seul problème, D-01, avec trois solutions x, y et z."""
    demande(carte, segment("a"), douleur("D-01", nature=nature))
    presences = presences or {}
    offre(carte, "".join(solution(s, presences.get(s, "vendue ici")) for s in "xyz"), couvertures)
    noter(carte, notes("D-01", **valeurs))


def angles_morts(carte, *lignes):
    """Ajoute à l'offre ce que l'analyste n'a pas pu regarder."""
    chemin = carte / "offre.md"
    texte = chemin.read_text(encoding="utf-8")
    chemin.write_text(texte.replace("couverture:\n", "angles_morts:\n" + "".join(lignes) + "couverture:\n", 1), encoding="utf-8")


def angle_mort(ident="D-01", quoi='"logiciels déjà en place."'):
    return f"- {{douleur: {ident}, quoi: {quoi}}}\n"


TROIS_PARTIELLES = "".join(couvre("D-01", s, "en partie") for s in "xyz")


def lancer(dossier, *options, script=SCRIPT):
    r = subprocess.run(["uv", "run", "--quiet", str(script), "--dossier", str(dossier), *options], capture_output=True, text=True)
    assert "Traceback" not in r.stderr, r.stderr
    return r.returncode, r.stdout


def rangee(sortie, ident):
    """La ligne d'un problème dans la carte, sous la forme colonne : cellule."""
    lignes = sortie.splitlines()
    entete = next(l for l in lignes if l.startswith("| Rang |"))
    ligne = next(l for l in lignes if re.match(rf"\| \d+ \|.*\b{ident} · ", l))
    noms, cellules = ([c.strip() for c in l.strip("|").split("|")] for l in (entete, ligne))
    assert len(noms) == len(cellules)
    return dict(zip(noms, cellules))


# ---------------------------------------------------------------------------
# Étape par étape
# ---------------------------------------------------------------------------

def test_sans_demande_il_n_y_a_pas_de_carte(carte):
    assert lancer(carte)[0] == 2


def test_la_demande_seule_est_controlee_et_annonce_la_suite(carte):
    demande(carte, segment("a"), douleur("D-01") + douleur("D-02", nature="déduite"))
    code, sortie = lancer(carte)
    assert code == 0
    assert "| D-01 | Clients a | problème D-01 | constaté |" in sortie and "déduit" in sortie
    assert "la recherche de l'offre, avec les sources S-200 à S-299" in sortie


def test_l_offre_sans_notes_montre_le_manque_deduit(carte):
    une_carte(carte, TROIS_PARTIELLES)
    (carte / "notes.yaml").unlink()
    code, sortie = lancer(carte)
    assert code == 0
    assert "D-01 = 2" in sortie and "Étape suivante : notes.yaml" in sortie


def test_les_sources_libres_tiennent_compte_des_fiches_et_des_autres_cartes(carte):
    demande(carte, segment("a"), douleur("D-01"))
    fiches = carte.parents[1] / "fiches"
    fiches.mkdir()
    (fiches / "autre.md").write_text(sources("S-512"), encoding="utf-8")
    assert "S-600 à S-699" in lancer(carte)[1]


def test_deux_demandes_dans_la_meme_carte(carte):
    demande(carte, segment("a"), douleur("D-01"), nom="demande-un.md")
    demande(carte, segment("b").replace("S-101", "S-201"), douleur("D-11", seg="b", preuves='"[S-201]"'),
            nom="demande-deux.md", idents=("S-201",))
    code, sortie = lancer(carte)
    assert code == 0 and "D-01" in sortie and "D-11" in sortie


# ---------------------------------------------------------------------------
# Le manque, déduit de l'offre
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("quoi, presences, attendu", [
    ({"x": "oui", "y": "non", "z": "non"}, {"x": "gratuite"}, "0"),
    ({"x": "oui", "y": "non", "z": "non"}, {"x": "installée"}, "0"),
    ({"x": "oui", "y": "non", "z": "non"}, {}, "1"),
    ({"x": "oui"}, {}, "1"),  # une seule solution suffit à prouver que le problème est réglé
    ({"x": "en partie", "y": "non", "z": "non"}, {}, "2"),
    ({"x": "non", "y": "non", "z": "non"}, {}, "3"),
    ({"x": "non", "y": "non", "z": "inconnu"}, {}, "?"),  # deux seulement ont vraiment été regardées
    ({"x": "en partie", "y": "en partie"}, {}, "?"),
    ({"x": "inconnu", "y": "inconnu", "z": "inconnu"}, {}, "?"),
])
def test_le_manque_se_deduit_de_la_couverture(carte, quoi, presences, attendu):
    une_carte(carte, "".join(couvre("D-01", s, q) for s, q in quoi.items()), presences=presences)
    code, sortie = lancer(carte)
    assert code == 0, sortie
    assert rangee(sortie, "D-01")["Manque"] == attendu


def test_ce_qui_manque_est_compte_du_plus_frequent_au_plus_rare(carte):
    une_carte(carte, couvre("D-01", "x", "en partie", "[langue, prix]") + couvre("D-01", "y", "non", "prix")
              + couvre("D-01", "z", "en partie", "métier"))
    sortie = lancer(carte)[1]
    assert "Ce qui leur manque : prix (2), langue (1), métier (1)" in sortie


@pytest.mark.parametrize("couvertures, options, place, verdict, raison", [
    (TROIS_PARTIELLES, {}, "?", "à vérifier", "manque non prouvé (pas encore regardé : logiciels déjà en place)."),
    (TROIS_PARTIELLES, {"paiement": 1}, "?", "à vérifier", "manque non prouvé (pas encore regardé : logiciels déjà en place) ;"),
    (couvre("D-01", "x", "non"), {}, "?", "à vérifier",
     "(1 solution regardée sur les 3 qu'il faut, pas encore regardé : logiciels déjà en place)"),
    (couvre("D-01", "x", "oui"), {}, "1", "disputée", "« Outil x » règle déjà le problème."),  # rien d'autre à regarder
])
def test_un_angle_mort_empeche_de_dire_le_manque_prouve(carte, couvertures, options, place, verdict, raison):
    une_carte(carte, couvertures, **options)
    angles_morts(carte, angle_mort())
    code, sortie = lancer(carte)
    assert code == 0, sortie
    ligne = rangee(sortie, "D-01")
    assert (ligne["Manque"], ligne["Verdict"]) == (place, verdict)
    assert raison in next(l for l in sortie.splitlines() if l.startswith("- **D-01**"))


def test_un_angle_mort_ne_touche_que_son_probleme(carte):
    plusieurs(carte, ("D-01", {}), ("D-02", {}))
    angles_morts(carte, angle_mort("D-01"))
    sortie = lancer(carte)[1]
    assert rangee(sortie, "D-01")["Verdict"] == "à vérifier" and rangee(sortie, "D-02")["Verdict"] == "opportunité"


@pytest.mark.parametrize("ligne, message", [
    (angle_mort("D-09"), "angle mort n° 1 : D-09 n'est pas dans la demande"),
    (angle_mort(quoi='""'), "angle mort n° 1 : il manque quoi"),
])
def test_un_angle_mort_mal_ecrit_est_refuse(carte, ligne, message):
    une_carte(carte, TROIS_PARTIELLES)
    angles_morts(carte, ligne)
    code, sortie = lancer(carte)
    assert code == 1 and message in sortie


# ---------------------------------------------------------------------------
# Les verdicts
# ---------------------------------------------------------------------------

REGLE = couvre("D-01", "x", "oui") + couvre("D-01", "y", "non") + couvre("D-01", "z", "non")


@pytest.mark.parametrize("couvertures, options, verdict, raison", [
    (TROIS_PARTIELLES, {}, "opportunité", "3 solutions regardées, aucune ne règle le problème"),
    (TROIS_PARTIELLES, {"nature": "déduite"}, "à vérifier", "aucun de ces clients ne le décrit"),
    (TROIS_PARTIELLES, {"probleme": 1}, "à vérifier", "la douleur est légère"),
    (TROIS_PARTIELLES, {"acces": 1}, "à vérifier", "pour joindre ces clients"),
    (TROIS_PARTIELLES, {"confiance": "faible"}, "à vérifier", "la note « Douleur » est peu sûre"),
    (couvre("D-01", "x", "en partie"), {}, "à vérifier", "1 solution regardée sur les 3"),
    (couvre("D-01", "x", "en partie"), {"paiement": 1}, "à vérifier", "rien ne montre que ces clients dépensent"),
    (TROIS_PARTIELLES, {"paiement": 1}, "suspecte", "rien ne montre que ces clients dépensent"),
    (REGLE, {}, "disputée", "« Outil x » règle déjà le problème"),
    (REGLE, {"paiement": 1}, "disputée", "« Outil x » règle déjà le problème"),
    (REGLE, {"presences": {"x": "gratuite"}}, "écartée", "« Outil x » règle déjà le problème, gratuitement"),
    (TROIS_PARTIELLES, {"probleme": 0}, "écartée", "douleur : constaté [S-101]"),
    (TROIS_PARTIELLES, {"paiement": 0}, "écartée", "paiement : constaté [S-101]"),
    (TROIS_PARTIELLES, {"acces": 0}, "écartée", "accès : constaté [S-101]"),
])
def test_verdict_et_raison(carte, couvertures, options, verdict, raison):
    une_carte(carte, couvertures, **options)
    code, sortie = lancer(carte)
    assert code == 0, sortie
    assert rangee(sortie, "D-01")["Verdict"] == verdict
    assert raison in next(l for l in sortie.splitlines() if l.startswith("- **D-01**"))
    assert ("Aucune opportunité n'est prouvée" in sortie) == (verdict != "opportunité")


@pytest.mark.parametrize("critere, colonne, verdict", [
    ("probleme", "Douleur", "à vérifier"), ("paiement", "Paiement", "à vérifier"),
    ("acces", "Accès", "opportunité"),  # il dépend des contacts du fondateur : incertain, il ne cache pas une opportunité
])
def test_une_note_peu_sure_ne_compte_que_si_elle_decrit_le_marche(carte, critere, colonne, verdict):
    une_carte(carte, TROIS_PARTIELLES)
    chemin = carte / "notes.yaml"
    texte = chemin.read_text(encoding="utf-8")
    chemin.write_text(texte.replace(f"{critere}: {{note: 2, confiance: moyenne", f"{critere}: {{note: 2, confiance: faible"),
                      encoding="utf-8")
    ligne = rangee(lancer(carte)[1], "D-01")
    assert ligne[colonne] == "2 ?" and ligne["Verdict"] == verdict


def test_le_tableau_de_l_offre_reste_etroit(carte):
    une_carte(carte, TROIS_PARTIELLES)
    assert "| D-01 · Clients a | — | Outil x, Outil y, Outil z |" in lancer(carte)[1]


def test_un_probleme_ecarte_ne_donne_que_ce_qui_l_elimine(carte):
    une_carte(carte, TROIS_PARTIELLES, nature="déduite", paiement=0, acces=1)
    raison = next(l for l in lancer(carte)[1].splitlines() if l.startswith("- **D-01**"))
    assert "déduit" not in raison and "joindre" not in raison


def plusieurs(carte, *lignes):
    """Une carte de plusieurs problèmes : (identifiant, notes) avec trois solutions partielles chacun."""
    demande(carte, segment("a"), "".join(douleur(i) for i, _ in lignes))
    offre(carte, "".join(solution(s) for s in "xyz"), "".join(couvre(i, s, "en partie") for i, _ in lignes for s in "xyz"))
    noter(carte, *(notes(i, **valeurs) for i, valeurs in lignes))


def test_le_maillon_le_plus_faible_passe_avant_le_total(carte):
    """D-01 a le plus gros total, mais une douleur légère le fait passer derrière D-02, équilibré."""
    plusieurs(carte, ("D-01", dict(probleme=1, paiement=3, acces=3)), ("D-02", dict(probleme=2, paiement=2, acces=1)))
    sortie = lancer(carte)[1]
    assert [rangee(sortie, d)["Rang"] for d in ("D-02", "D-01")] == ["1", "2"]


def test_les_verdicts_ordonnent_puis_le_total_departage(carte):
    plusieurs(carte, ("D-01", dict(paiement=1, probleme=3)), ("D-02", {}), ("D-03", dict(paiement=3)))
    sortie = lancer(carte)[1]
    assert [rangee(sortie, d)["Rang"] for d in ("D-03", "D-02", "D-01")] == ["1", "2", "3"]


def test_a_egalite_l_acces_departage(carte):
    plusieurs(carte, ("D-01", dict(acces=2)), ("D-02", dict(acces=3)))
    sortie = lancer(carte)[1]
    assert [rangee(sortie, d)["Rang"] for d in ("D-02", "D-01")] == ["1", "2"]


def test_une_note_basse_et_peu_sure_n_est_signalee_qu_une_fois(carte):
    une_carte(carte, TROIS_PARTIELLES, paiement=1, confiance="faible")
    raison = next(l for l in lancer(carte)[1].splitlines() if l.startswith("- **D-01**"))
    assert "« Douleur » est peu sûre" in raison and "« Paiement » est peu sûre" not in raison


def test_seuls_les_verdicts_presents_sont_expliques(carte):
    une_carte(carte, TROIS_PARTIELLES)
    sortie = lancer(carte)[1]
    assert "- **opportunité** :" in sortie and "- **suspecte** :" not in sortie


def test_une_taille_estimee_ou_inconnue_se_voit(carte):
    demande(carte, segment("a", '{valeur: 1200, statut: estimé, source: "calcul"}')
            + segment("b", '{valeur: inconnue, source: "cherché au registre"}'), douleur("D-01") + douleur("D-02", seg="b"))
    offre(carte, "".join(solution(s) for s in "xyz"), "".join(couvre(d, s, "non") for d in ("D-01", "D-02") for s in "xyz"))
    noter(carte, notes("D-01"), notes("D-02"))
    sortie = lancer(carte)[1]
    tailles = [rangee(sortie, d)["Combien ils sont"] for d in ("D-01", "D-02")]
    assert re.fullmatch("≈ 1.200", tailles[0]) and tailles[1] == "inconnu"


# ---------------------------------------------------------------------------
# Les contrôles
# ---------------------------------------------------------------------------

def refuse(carte, fichier, avant, apres):
    chemin = carte / fichier
    texte = chemin.read_text(encoding="utf-8")
    assert avant in texte, avant
    chemin.write_text(texte.replace(avant, apres, 1), encoding="utf-8")
    code, sortie = lancer(carte)
    assert code == 1, sortie
    return sortie


@pytest.mark.parametrize("fichier, avant, apres, message", [
    ("demande.md", "nature: constatée", "nature: évidente", "« évidente » n'est pas prévu"),
    ("demande.md", '"un forum [S-101]"', '"tout le monde le dit"', "preuves : cite une source"),
    ("demande.md", 'cout: "45 €"', 'cout: ""', "il manque cout"),
    ("demande.md", "segment: a", "segment: b", "« b » n'est pas dans la liste des segments"),
    ("demande.md", "id: D-01", "id: P1", "l'identifiant s'écrit D-01"),
    ("demande.md", '"problème D-01"', '"' + "x" * 121 + '"', "121 caractères, 120 au plus"),
    ("demande.md", "statut: sourcé, source: \"[S-101]\"", "statut: sourcé, source: \"au jugé\"", "un chiffre sourcé cite sa source"),
    ("demande.md", "{valeur: 2100, statut: sourcé, source: \"[S-101]\"}", "{valeur: inconnue}", "ce que tu as cherché"),
    ("demande.md", "aujourd_hui", "actuellement", "clé inconnue « actuellement »"),
    ("demande.md", "douleurs:", "problemes:", "liste inconnue « problemes »"),
    ("offre.md", "couvre: en partie", "couvre: oui", "la solution couvre « en partie », pas « oui »"),
    ("offre.md", "couvre: en partie, manque: prix", "couvre: en partie", "dis ce qui manque à ce client"),
    ("offre.md", "manque: prix", "manque: envie", "« envie » n'est pas prévu"),
    ("offre.md", 'pourquoi: "lu"', 'pourquoi: ""', "dis ce que tu as lu"),
    ("offre.md", "solution: x", "solution: w", "« w » n'est pas dans la liste des solutions"),
    ("offre.md", "douleur: D-01", "douleur: D-09", "D-09 n'est pas dans la demande"),
    ("offre.md", "solution: y", "solution: x", "ce couple figure deux fois"),
    ("offre.md", "presence: vendue ici", "presence: partout", "« partout » n'est pas prévu"),
    ("offre.md", "type: logiciel", "type: magie", "« magie » n'est pas prévu"),
    ("offre.md", '"[S-201]"', '"[S-299]"', "S-299 n'est défini dans aucun tableau"),
    ("notes.yaml", "note: 2, confiance: moyenne, raison: \"constaté [S-101]\"", "note: 3, confiance: moyenne, raison: \"évident\"",
     "une note de 3 se prouve"),
    ("notes.yaml", "acces:", "place:", "le script la déduit de l'offre"),
    ("notes.yaml", "acces:", "envie:", "critère inconnu"),
    ("notes.yaml", "D-01", "D-07", "D-07 : ce problème n'est pas dans la demande"),
    ("notes.yaml", "D-01", "D-07", "D-01 : il manque ses notes"),
])
def test_ce_qui_est_faux_est_refuse(carte, fichier, avant, apres, message):
    une_carte(carte, TROIS_PARTIELLES)
    (carte / "carte.md").write_text(DOCUMENT, encoding="utf-8")
    assert message in refuse(carte, fichier, avant, apres)
    assert (carte / "carte.md").read_text(encoding="utf-8") == DOCUMENT


@pytest.mark.parametrize("presence", ["pas vendue ici", "inconnue"])
def test_une_solution_introuvable_dans_la_zone_ne_regle_rien(carte, presence):
    une_carte(carte, REGLE, presences={"x": presence})
    code, sortie = lancer(carte)
    assert code == 1 and "un client de la zone peut l'avoir aujourd'hui" in sortie


def test_un_probleme_deduit_ne_vaut_pas_trois(carte):
    une_carte(carte, TROIS_PARTIELLES, nature="déduite", probleme=3)
    code, sortie = lancer(carte)
    assert code == 1 and "un problème déduit ne vaut pas 3" in sortie


def test_un_probleme_que_l_offre_ignore(carte):
    demande(carte, segment("a"), douleur("D-01") + douleur("D-02"))
    offre(carte, "".join(solution(s) for s in "xyz"), TROIS_PARTIELLES)
    code, sortie = lancer(carte)
    assert code == 1 and "D-02 : aucune solution n'a été regardée" in sortie


def test_doublons_de_segment_de_probleme_et_de_solution(carte):
    demande(carte, segment("a") * 2, douleur("D-01") * 2)
    offre(carte, solution("x") * 2, couvre("D-01", "x", "non"))
    sortie = lancer(carte)[1]
    assert "ce segment figure deux fois" in sortie and "cet identifiant est déjà pris" in sortie
    assert "cette solution figure deux fois" in sortie


def test_un_identifiant_pour_deux_sources(carte):
    une_carte(carte, TROIS_PARTIELLES)
    chemin = carte / "offre.md"
    chemin.write_text(chemin.read_text(encoding="utf-8") + "| S-101 | Autre page | https://exemple.org/autre | 2026 | 2026-12-01 | forte | test |\n",
                      encoding="utf-8")
    code, sortie = lancer(carte)
    assert code == 1 and "S-101 désigne déjà une autre source, dans demande.md" in sortie


def test_une_ligne_de_source_incomplete(carte):
    demande(carte, segment("a"), douleur("D-01"))
    chemin = carte / "demande.md"
    chemin.write_text(chemin.read_text(encoding="utf-8") + "| S-102 | Titre | https://exemple.org |\n", encoding="utf-8")
    code, sortie = lancer(carte)
    assert code == 1 and "S-102 : 3 colonnes au lieu de 7" in sortie


def test_une_source_citee_dans_le_texte_doit_etre_definie(carte):
    demande(carte, segment("a"), douleur("D-01"), prose="Un fait [S-150], et une plage `S-100` à `S-199`.\n")
    code, sortie = lancer(carte)
    assert code == 1 and "S-150 n'est défini" in sortie and "S-199" not in sortie


def test_un_yaml_casse_donne_sa_ligne(carte):
    demande(carte, segment("a"), "- {id: D-01, douleur: [}\n")
    code, sortie = lancer(carte)
    lignes = (carte / "demande.md").read_text(encoding="utf-8").splitlines()
    numero = int(re.search(r"demande\.md:(\d+) : yaml illisible", sortie).group(1))
    assert code == 1 and "D-01" in lignes[numero - 1]


# ---------------------------------------------------------------------------
# L'écriture dans carte.md
# ---------------------------------------------------------------------------

def test_seule_la_carte_change(carte):
    une_carte(carte, TROIS_PARTIELLES)
    document = carte / "carte.md"
    document.write_text(DOCUMENT, encoding="utf-8")
    assert "carte.md est à jour" in lancer(carte)[1]
    texte = document.read_text(encoding="utf-8")
    avant, apres = DOCUMENT.split("<!-- fin de la carte -->")
    assert texte.startswith(avant) and texte.endswith("<!-- fin de la carte -->" + apres)
    assert "était déjà à jour" in lancer(carte)[1]
    noter(carte, notes("D-01", paiement=1))
    lancer(carte)
    texte = document.read_text(encoding="utf-8")
    assert texte.count("| Rang |") == 1 and "suspecte" in texte


@pytest.mark.parametrize("document", ["# Sans carte\n", DOCUMENT + DOCUMENT])
def test_un_document_sans_ses_deux_lignes_reste_intact(carte, document):
    une_carte(carte, TROIS_PARTIELLES)
    (carte / "carte.md").write_text(document, encoding="utf-8")
    code, sortie = lancer(carte)
    assert code == 1 and "<!-- fin de la carte -->" in sortie
    assert (carte / "carte.md").read_text(encoding="utf-8") == document


def test_la_simulation_n_ecrit_rien(carte):
    une_carte(carte, TROIS_PARTIELLES)
    (carte / "carte.md").write_text(DOCUMENT, encoding="utf-8")
    assert "opportunité" in lancer(carte, "--simulation")[1]
    assert (carte / "carte.md").read_text(encoding="utf-8") == DOCUMENT


# ---------------------------------------------------------------------------
# Avec le reste de la base
# ---------------------------------------------------------------------------

def bloc_de(nom):
    texte = (SKILL / "references" / nom).read_text(encoding="utf-8")
    return re.search(r"^```yaml\n(.*?)^```", texte, re.MULTILINE | re.DOTALL).group(1)


def test_les_exemples_donnes_aux_modeles_sont_valides(carte):
    """Les exemples des méthodes passent les contrôles du script : les deux ne peuvent pas diverger."""
    (carte / "demande.md").write_text(f"```yaml\n{bloc_de('chercher-la-demande.md')}```\n"
                                      + sources("S-101", "S-102", "S-103", "S-104"), encoding="utf-8")
    code, sortie = lancer(carte)
    assert code == 0, sortie
    (carte / "offre.md").write_text(f"```yaml\n{bloc_de('chercher-l-offre.md')}```\n" + sources("S-201"), encoding="utf-8")
    (carte / "notes.yaml").write_text(bloc_de("carte-opportunites.md"), encoding="utf-8")
    code, sortie = lancer(carte)
    assert code == 0, sortie
    assert "1 solution regardée sur les 3" in sortie


def test_une_idee_peut_citer_les_sources_de_sa_carte(carte):
    une_carte(carte, TROIS_PARTIELLES)
    idees = carte.parents[1]
    (idees / "fiches").mkdir()
    (idees / "fiches/a.md").write_text(sources("S-301"), encoding="utf-8")
    note = '{note: 2, confiance: moyenne, raison: "carte [S-101] [S-201]"}'
    (idees / "idees.yaml").write_text(
        "fondateur:\n  heures_par_semaine: {valeur: 12, source: \"fondateur\"}\n"
        "  revenu_mensuel_vise: {valeur: 1000, source: \"fondateur\"}\n  delai_revenu_vise_mois: {valeur: 12, source: \"fondateur\"}\n"
        "idees:\n  a:\n    nom: \"Idée\"\n    vente: distance\n    chiffres:\n"
        "      prix_mensuel: {valeur: 50, statut: sourcé, source: \"[S-201]\"}\n"
        "      taille_segment_depart: {valeur: 900, statut: sourcé, source: \"[S-101]\"}\n"
        "      heures_premiere_version: {valeur: 100, statut: estimé, source: \"simple\"}\n    notes:\n"
        + "".join(f"      {c}: {note}\n" for c in ("probleme", "paiement", "acces", "place", "realisation")), encoding="utf-8")
    code, sortie = lancer(idees, script=COMPARER)
    assert code == 0, sortie
    (carte / "offre.md").unlink()
    code, sortie = lancer(idees, script=COMPARER)
    assert code == 1 and "S-201 n'est défini dans aucune fiche ni aucune carte" in sortie


def test_une_carte_copiee_dans_un_projet_y_reste_coherente(carte, tmp_path):
    une_carte(carte, TROIS_PARTIELLES)
    (carte / "carte.md").write_text(DOCUMENT, encoding="utf-8")
    lancer(carte)
    projet = tmp_path / "projet"
    for nom, texte in {"projet.yaml": "nom: x\ncree_le: 2026-11-02\nstade: idee\nmarche: Belgique\nambition: bootstrap\nvagues: [business]\n",
                       "business/contexte.md": "# Vide\n", "business/decisions.md": "# Vide\n", "business/hypotheses.yaml": "",
                       "business/sources.md": "# Registre\n\n" + ENTETE}.items():
        (projet / nom).parent.mkdir(parents=True, exist_ok=True)
        (projet / nom).write_text(texte, encoding="utf-8")
    shutil.copytree(carte, projet / "etudes/opportunites")
    copie = projet / "etudes/opportunites"
    code, sortie = lancer(projet, str(copie / "demande.md"), str(copie / "offre.md"), script=REPORTER)
    assert code == 0 and "Sources ajoutées : 2" in sortie, sortie
    code, sortie = lancer(projet, script=VERIFIER)
    assert code == 0 and "0 erreur" in sortie, sortie


def test_le_cas_d_essai_est_bien_forme(tmp_path):
    copie = tmp_path / "essai"
    shutil.copytree(SKILL / "evals/dresse-la-carte/files", copie)
    code, sortie = lancer(copie / "cartes/hygiene")
    assert code == 0 and "D-01 = 0, D-02 = 2, D-03 = 2, D-04 = 2, D-05 = ?" in sortie, sortie
