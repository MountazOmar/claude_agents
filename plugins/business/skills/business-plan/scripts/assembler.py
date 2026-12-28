#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6"]
# ///
"""Assemble les livrables d'un projet de la base agent-team à partir de leurs gabarits.

Un gabarit (livrables/gabarits/business-plan.md) est un document Markdown où chaque chiffre
du projet est un nom entre doubles accolades. Le script calcule sa valeur à partir des
hypothèses et du modèle financier, puis écrit le livrable (livrables/business-plan.md).
Changer une hypothèse et relancer le script met donc tout le document à jour.

    {{prix_mensuel}}                        une hypothèse
    {{churn_mensuel:%}} {{prix_mensuel:2}}  en pourcentage, ou avec deux décimales
    {{gtm.clients_fin}}                     un indicateur du scénario gtm
    {{gtm.prix_mensuel}}                    une hypothèse, à sa valeur dans ce scénario
    {{ceil(revenu_vise / prix_mensuel)}}    un calcul simple
    {{prix_mensuel.statut}}                 statut, confiance ou unité d'une hypothèse
    {{date}}                                la date du dernier changement du document
    {{sources}}                             le tableau des sources S-… citées dans le document

Un chiffre repris d'une étude, qui n'a pas de nom, dit d'où il vient dans un commentaire que
le livrable ne garde pas : 15 entretiens <!-- origine : etudes/gtm/plan-90-jours.md -->
Une ligne <!-- longueur : 2500 --> fixe le nombre de mots à ne pas dépasser, hors annexes.

Si une référence est inconnue, le script n'écrit rien. Il ne remplace pas non plus un
livrable modifié à la main, sauf avec --forcer. Il signale les chiffres sans origine (ni nom,
ni source, ni commentaire dans leur phrase), les passages « [À compléter : …] » et les
documents trop longs.

Codes de sortie : 0 si tout va bien, 1 en cas de problème (rien n'est écrit),
2 si le dossier n'est pas un projet.

Usage : uv run assembler.py [--dossier <projet>] [--simulation] [--forcer] [<gabarit>…]
        uv run assembler.py --valeurs [<filtre>]      les noms utilisables et leurs valeurs
        uv run assembler.py --calculer "<expression>"  un calcul, sans document
"""

from __future__ import annotations

import argparse
import datetime as dt
import difflib
import hashlib
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "modele-financier/scripts"))
import modele_financier as mf  # noqa: E402  (le moteur de calcul du skill voisin)

GABARITS = "livrables/gabarits"
LIVRABLES = "livrables"
REGISTRE = "business/sources.md"
CHAMPS_TEXTE = ("statut", "confiance", "unite")

REFERENCE = re.compile(r"\{\{(.*?)\}\}")
POINTE = re.compile(r"\b([A-Za-z_]\w*)\.([A-Za-z_]\w*)")
NOM_SEUL = re.compile(r"[A-Za-z_]\w*")
ID_SOURCE = re.compile(r"\bS-\d{3,}\b")
CITATION = re.compile(r"\b(?:S-\d{3,}|E-\d{2,3})\b")
A_COMPLETER = re.compile(r"\[À compléter[^\]]*\]", re.I)
ORIGINE = re.compile(r"[ \t]*<!--\s*origine\s*:\s*(.*?)\s*-->", re.I)
LONGUEUR = re.compile(r"^[ \t]*<!--\s*longueur\s*:\s*(\d[\d \u00a0\u202f]*).*?-->[ \t]*$", re.I | re.M)
ANNEXE = re.compile(r"^#+\s+(?:\d+[.)]\s+)?Annexes?\b", re.I | re.M)
ENTETE = re.compile(r"\A<!-- Assemblé le (\d{4}-\d{2}-\d{2}) .*?empreinte ([0-9a-f]{12})\..*?-->\n\n")

MOIS_FR = ("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre",
           "octobre", "novembre", "décembre")
DEVISES = "€|$|£|EUR|USD|GBP|CHF|CAD|MAD|TND|DZD|XOF"
UNITE = "|".join(re.escape(d) for d in DEVISES.split("|"))
# Les numéros de titre, de liste et de première colonne ne sont pas des chiffres du projet.
NUMEROTATION = [re.compile(motif) for motif in (
    r"^\s*(?:[>*-]\s+)*(?:#+\s+)?\d+(?:\.\d+)*[.)]\s", r"^\s*#+\s+\d+(?:\.\d+)*\s", r"^\s*\|\s*\d+\s*(?=\|)",
)]
# Le reste de ce qui contient un nombre sans en être un : dates, rangs, durées du modèle, liens.
NEUTRES = [re.compile(motif, re.I) for motif in (
    r"`[^`]*`", r"\]\([^)]*\)", r"https?://\S+", r"<!--.*?-->", A_COMPLETER.pattern,
    r"\b\d{4}-\d{2}(?:-\d{2})?\b", rf"\b\d{{1,2}}(?:er)?\s+(?:{'|'.join(MOIS_FR)})\b",
    rf"\b(?:19|20)\d{{2}}\b(?!\s*(?:%|{UNITE}))", r"\b\d+(?:er|re|e|ère|ème)\b", r"\b[A-Za-zÀ-ÿ]+-\d+\b",
    r"\b(?:mois|semaines?|années?|an|étapes?|phases?|diapo(?:sitive)?s?|annexes?|sections?|points?|chapitres?)"
    r"\s+\d+(?:\s*(?:à|et|,|-|–)\s*\d+)*",
    r"\b(?:12|24|36|90)\s+(?:premiers\s+|prochains\s+)?(?:mois|jours)\b",
)]
NOMBRE_TAPE = re.compile(r"(?<![\w.,])\d[\d\u00a0\u202f .,]*\s?(?:%|€|\$|£|[A-Za-zÀ-ÿ]+)?")
# Une citation placée après le point appartient encore à la phrase.
FIN_DE_PHRASE = re.compile(r"(?<=[.!?;])\s+(?!\[|<!--)|(?<=[\]>])\s+(?=[A-ZÀ-Ý])")


@dataclass
class Valeur:
    nombre: float | None
    decimales: int | None = None   # None : valeur exacte
    mois: bool = False             # un numéro de mois, ou jamais atteint


@dataclass
class Donnees:
    valeurs: dict[str, Valeur]
    textes: dict[str, str]
    scenarios: list[str]
    registre: dict[str, list[str]]
    unites: dict[str, str] = field(default_factory=dict)
    horizon: int = 0
    calcul: mf.Resultat | None = None


# ---------------------------------------------------------------------------
# Les valeurs du projet
# ---------------------------------------------------------------------------

def indicateurs_du_scenario(calcul: mf.Resultat, nom: str) -> dict[str, Valeur]:
    """Les indicateurs d'un scénario, arrondis comme dans previsionnel.md, puis ses hypothèses."""
    sim, r = calcul.simulations[nom], calcul.resume[nom]
    entrees = calcul.centrales if nom == "central" else mf.valeurs_scenario(calcul.modele, calcul.centrales, nom)
    u = mf.economie_unitaire(calcul.modele, entrees)
    v = {
        "clients_signes": Valeur(r.clients_signes, 0),
        "clients_fin": Valeur(r.clients_fin, 0),
        "ca_dernier_mois": Valeur(r.ca_dernier_mois, 0),
        "resultat_dernier_mois": Valeur(sim.mois[-1].resultat, 0),
        "resultat_cumule": Valeur(r.resultat_cumule, 0),
        "mois_equilibre": Valeur(r.mois_equilibre, 0, mois=True),
        "tresorerie_depart": Valeur(sim.tresorerie_depart, 0),
        "tresorerie_min": Valeur(r.tresorerie_min, 0),
        "mois_tresorerie_min": Valeur(r.mois_tresorerie_min, 0, mois=True),
        "depense_avant_creux": Valeur(sim.tresorerie_depart - r.tresorerie_min, 0),
        "couts_au_creux": Valeur(sim.mois[max(r.mois_tresorerie_min, 1) - 1].total_couts, 0),
        "tresorerie_fin": Valeur(r.tresorerie_fin, 0),
        "besoin": Valeur(r.besoin, 0),
        "revenu_client": Valeur(u["revenu"], 2),
        "cout_variable_client": Valeur(u["variable"], 2),
        "marge_client": Valeur(u["marge"], 2),
        "cout_acquisition_net": Valeur(u["acquisition"], 2),
        "duree_client_mois": Valeur(u["duree"], 1),
        "valeur_client": Valeur(u["valeur_client"], 0),
        "rapport_valeur_acquisition": Valeur(u["rapport"], 1),
        "remboursement_mois": Valeur(u["remboursement"], 1),
    }
    if r.objectif is not None:
        v["objectif"] = Valeur(r.objectif, 0)
        v["mois_objectif"] = Valeur(r.mois_objectif, 0, mois=True)
    for a, (ca, resultat) in enumerate(zip(r.ca_par_an, r.resultat_par_an), 1):
        v[f"ca_annee_{a}"] = Valeur(ca, 0)
        v[f"resultat_annee_{a}"] = Valeur(resultat, 0)
        v[f"clients_annee_{a}"] = Valeur(sim.mois[min(12 * a, len(sim.mois)) - 1].clients, 0)
    for m in sim.mois:
        for cle, x in (("clients", m.clients), ("ca", m.chiffre_affaires), ("couts", m.total_couts),
                       ("resultat", m.resultat), ("tresorerie", m.tresorerie)):
            v[f"{cle}_mois_{m.mois}"] = Valeur(x, 0)
    for hypothese, x in entrees.items():
        v.setdefault(hypothese, Valeur(x))
    return v


def lire_registre(racine: Path) -> dict[str, list[str]]:
    chemin = racine / REGISTRE
    registre: dict[str, list[str]] = {}
    if chemin.is_file():
        for ligne in chemin.read_text(encoding="utf-8").splitlines():
            cellules = [c.strip() for c in re.split(r"(?<!\\)\|", ligne.strip().strip("|"))]
            ident = cellules[0].strip("`* ")
            if ID_SOURCE.fullmatch(ident):
                registre[ident] = cellules
    return registre


def lire_donnees(racine: Path) -> Donnees:
    hypotheses = mf.lire_hypotheses(racine)
    donnees = Donnees({}, {}, [], lire_registre(racine))
    for nom, h in hypotheses.items():
        if not isinstance(h, dict):
            continue
        for champ in CHAMPS_TEXTE:
            if h.get(champ) is not None:
                donnees.textes[f"{nom}__{champ}"] = str(h[champ])
        donnees.unites[nom] = str(h.get("unite") or "")
        if isinstance(h.get("valeur"), (int, float)) and not isinstance(h["valeur"], bool):
            donnees.valeurs[nom] = Valeur(float(h["valeur"]))
        elif h.get("valeur") is not None:
            donnees.textes[nom] = str(h["valeur"])
    if (racine / mf.MODELE).is_file():
        donnees.calcul = mf.calculer(racine)
        donnees.horizon = donnees.calcul.modele.horizon
        donnees.valeurs.setdefault("horizon_mois", Valeur(float(donnees.horizon)))
        donnees.textes.setdefault("devise", donnees.calcul.modele.devise)
        for scenario in donnees.calcul.simulations:
            prefixe = mf.colonne(scenario)
            donnees.scenarios.append(prefixe)
            for nom, v in indicateurs_du_scenario(donnees.calcul, scenario).items():
                donnees.valeurs[f"{prefixe}__{nom}"] = v
    return donnees


def previsionnel_perime(racine: Path, donnees: Donnees) -> bool:
    """Vrai si etudes/finance/previsionnel.md ne correspond plus aux hypothèses et au modèle."""
    chemin = racine / mf.SORTIE_MD
    if donnees.calcul is None or not chemin.is_file():
        return False
    sans_date = lambda t: re.sub(r"^> Généré par .*$", "", t, flags=re.M)  # noqa: E731
    return sans_date(chemin.read_text(encoding="utf-8")) != sans_date(donnees.calcul.markdown("-"))


# ---------------------------------------------------------------------------
# Les références
# ---------------------------------------------------------------------------

def exact(x: float) -> str:
    """Sans arrondi visible ni zéro inutile : 39, 0,07, 0,0035."""
    for decimales in range(7):
        if abs(x - round(x, decimales)) < 1e-9:
            return mf.nombre(x, decimales)
    return mf.nombre(x, 2 if abs(x) >= 1 else 4)


def arrondi(x: float) -> str:
    """Le résultat d'un calcul : entier à partir de 100, sinon deux décimales au plus."""
    return mf.nombre(x, 0) if abs(x) >= 100 else exact(round(x, 2) if abs(x) >= 0.1 else x)


def afficher(v: Valeur, horizon: int, forme: str) -> str:
    if v.nombre is None:
        return f"pas en {horizon} mois" if v.mois else "sans objet"
    if forme == "%":
        return exact(round(v.nombre * 100, 1)) + " %"
    if forme:
        return mf.nombre(v.nombre, int(forme))
    if v.mois:
        return "au départ" if v.nombre == 0 else f"mois {v.nombre:.0f}"
    return exact(v.nombre) if v.decimales is None else mf.nombre(v.nombre, v.decimales)


def lisible(nom: str) -> str:
    return nom.replace("__", ".")


def proposer(nom: str, donnees: Donnees) -> str:
    if "__" in nom and not donnees.scenarios:
        return " (aucun modèle financier dans etudes/finance/ : pas de scénario à citer)"
    connus = [*donnees.valeurs, *donnees.textes]
    proches = difflib.get_close_matches(nom, connus, n=3, cutoff=0.6)
    return f" (proche de : {', '.join(lisible(p) for p in proches)})" if proches else ""


def resoudre(brut: str, donnees: Donnees, lieu: str) -> str:
    """Le texte qui remplace une référence. Lève ErreurModele si elle ne se calcule pas."""
    corps, forme = brut.strip(), ""
    if ":" in corps:
        corps, _, forme = (morceau.strip() for morceau in corps.rpartition(":"))
        if forme != "%" and not re.fullmatch(r"[0-6]", forme):
            raise mf.ErreurModele(f"{lieu} : format « :{forme} » inconnu. Utilise :% ou un nombre de décimales, comme :1.")
    a_plat = POINTE.sub(r"\1__\2", corps)
    if NOM_SEUL.fullmatch(a_plat):
        if a_plat in donnees.valeurs:
            return afficher(donnees.valeurs[a_plat], donnees.horizon, forme)
        if a_plat in donnees.textes and not forme:
            return donnees.textes[a_plat]
    expression = mf.compiler(a_plat, lieu)
    inconnus = sorted(n for n in expression.noms if n not in donnees.valeurs)
    if inconnus:
        raise mf.ErreurModele(f"{lieu} : " + " ; ".join(
            f"« {lisible(n)} » n'existe pas{proposer(n, donnees)}" for n in inconnus) + ".")
    vides = sorted(n for n in expression.noms if donnees.valeurs[n].nombre is None)
    if vides:
        raise mf.ErreurModele(f"{lieu} : {', '.join(lisible(n) for n in vides)} n'a pas de valeur (jamais atteint), "
                              "donc « " + corps + " » ne se calcule pas.")
    resultat = mf.evaluer(expression, {n: donnees.valeurs[n].nombre for n in expression.noms})
    return afficher(Valeur(resultat), donnees.horizon, forme) if forme else arrondi(resultat)


# ---------------------------------------------------------------------------
# Un gabarit
# ---------------------------------------------------------------------------

def tableau_des_sources(texte: str, donnees: Donnees) -> str:
    cites = sorted(set(ID_SOURCE.findall(texte)), key=lambda s: int(s[2:]))
    lignes = []
    for ident in cites:
        cellules = (donnees.registre.get(ident, [ident]) + [""] * 7)[:7]
        lignes.append([ident, *cellules[1:5]])
    if not lignes:
        return "Aucune source citée."
    return mf.tableau(["Réf.", "Titre", "Lien", "Publiée le", "Consultée le"], lignes).rstrip("\n")


def en_lettres(jour: dt.date) -> str:
    return f"{'1er' if jour.day == 1 else jour.day} {MOIS_FR[jour.month - 1]} {jour.year}"


def assembler(texte: str, donnees: Donnees, nom: str, racine: Path, jour: dt.date) -> tuple[str, list[str]]:
    """Le document rempli, et les erreurs rencontrées."""
    erreurs: list[str] = []
    absentes = sorted(set(ID_SOURCE.findall(texte)) - set(donnees.registre))
    if absentes:
        erreurs.append(f"{nom} : source(s) citée(s) mais absente(s) de {REGISTRE} : {', '.join(absentes)}.")
    lignes = []
    for numero, ligne in enumerate(texte.splitlines(), 1):
        if LONGUEUR.match(ligne):
            continue
        for origine in ORIGINE.findall(ligne):
            for fichier in filter(None, (f.strip("` ") for f in origine.split(","))):
                if not (racine / fichier).is_file():
                    erreurs.append(f"{nom}:{numero} : l'origine « {fichier} » n'est pas un fichier du projet.")
        ligne = ORIGINE.sub("", ligne)

        def remplacer(m: re.Match) -> str:
            if m[1].strip() == "sources":
                return tableau_des_sources(texte, donnees)
            if m[1].strip() == "date":
                return en_lettres(jour)
            try:
                return resoudre(m[1], donnees, f"{nom}:{numero}")
            except mf.ErreurModele as erreur:
                erreurs.append(str(erreur))
                return m[0]
        remplie = REFERENCE.sub(remplacer, ligne)
        if "{{" in REFERENCE.sub("", ligne) or "}}" in REFERENCE.sub("", ligne):
            erreurs.append(f"{nom}:{numero} : accolades mal fermées.")
        lignes.append(remplie)
    return "\n".join(lignes).strip("\n") + "\n", erreurs


def chiffres_sans_origine(texte: str) -> list[tuple[int, str]]:
    """Les nombres écrits en clair dans une phrase (ou une ligne de tableau) qui ne dit pas d'où ils viennent."""
    trouves = []
    for numero, ligne in enumerate(texte.splitlines(), 1):
        for motif in NUMEROTATION:
            ligne = motif.sub(" ", ligne, count=1)
        nombres: list[str] = []
        for phrase in [ligne] if ligne.lstrip().startswith("|") else FIN_DE_PHRASE.split(ligne):
            if CITATION.search(phrase) or ORIGINE.search(phrase):
                continue
            reste = REFERENCE.sub(" ", phrase)
            for motif in NEUTRES:
                reste = motif.sub(" ", reste)
            nombres += [n.strip(" .,\u00a0\u202f") for n in NOMBRE_TAPE.findall(reste)]
        if nombres:
            trouves.append((numero, ", ".join(nombres)))
    return trouves


def compter_mots(texte: str) -> int:
    """Les mots d'un document avant ses annexes, sans compter les barres et les traits des tableaux."""
    return sum(any(c.isalnum() for c in mot) for mot in ANNEXE.split(texte, maxsplit=1)[0].split())


def limite_de_mots(gabarit: str) -> int | None:
    """La limite écrite dans le gabarit, « 2500 » ou « 2 500 »."""
    trouvee = LONGUEUR.search(gabarit)
    return int(re.sub(r"\D", "", trouvee[1])) if trouvee else None


def empreinte(corps: str) -> str:
    return hashlib.sha256(corps.encode("utf-8")).hexdigest()[:12]


def lire_livrable(cible: Path) -> tuple[str, str, dt.date | None]:
    """Son état (« nouveau », « assemblé » ou « modifié » à la main), son texte et la date de son assemblage."""
    if not cible.is_file():
        return "nouveau", "", None
    texte = cible.read_text(encoding="utf-8")
    entete = ENTETE.match(texte)
    if entete is None or empreinte(texte[entete.end():]) != entete[2]:
        return "modifié", texte, None
    return "assemblé", texte[entete.end():], dt.date.fromisoformat(entete[1])


# ---------------------------------------------------------------------------
# Commandes
# ---------------------------------------------------------------------------

def montrer_valeurs(donnees: Donnees, filtre: str) -> None:
    filtre = filtre.lower()
    print("Hypothèses : {{nom}}")
    for nom in donnees.unites:
        if filtre in nom.lower():
            v = donnees.valeurs.get(nom)
            valeur = exact(v.nombre) if v else donnees.textes.get(nom, "—")
            print(f"- {nom} = {valeur} · {donnees.unites[nom] or 'sans unité'} · "
                  f"{donnees.textes.get(nom + '__statut', '?')}, {donnees.textes.get(nom + '__confiance', '?')}")
    if not donnees.scenarios:
        print("\nPas de modèle financier : aucun indicateur de scénario.")
        return
    premier = donnees.scenarios[0] + "__"
    hypotheses = set(donnees.unites)
    noms = [n[len(premier):] for n in donnees.valeurs if n.startswith(premier)]
    indicateurs = [n for n in noms if n not in hypotheses
                   and not re.search(r"^(clients|ca|couts|resultat|tresorerie)_mois_\d+$", n)]
    changees = [n for n in noms if n in hypotheses
                and len({donnees.valeurs[f"{s}__{n}"].nombre for s in donnees.scenarios}) > 1]

    def comparer(lignes: list[str]) -> str:
        return mf.tableau(["nom", *donnees.scenarios], [
            [n, *(afficher(donnees.valeurs[f"{s}__{n}"], donnees.horizon, "") for s in donnees.scenarios)]
            for n in lignes if filtre in n.lower()])

    print(f"\nIndicateurs : {{{{scénario.nom}}}}, en {donnees.calcul.modele.devise}. Pour un mois précis (1 à {donnees.horizon}) : "
          "clients_mois_12, ca_mois_12, couts_mois_12, resultat_mois_12, tresorerie_mois_12.\n")
    print(comparer(indicateurs), end="")
    if changees:
        print("\nHypothèses qui changent selon le scénario : {{scénario.nom}} donne la valeur dans ce scénario.\n")
        print(comparer(changees), end="")


def lister(titre: str, lignes: list[str]) -> None:
    if lignes:
        print(f"\n{titre} ({len(lignes)})")
        for ligne in lignes:
            print(f"- {ligne}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Assemble les livrables d'un projet à partir de leurs gabarits.")
    parser.add_argument("gabarits", nargs="*", help=f"gabarits à assembler (par défaut : tous ceux de {GABARITS}/)")
    parser.add_argument("--dossier", default=".", help="dossier du projet, ou l'un de ses sous-dossiers")
    parser.add_argument("--simulation", action="store_true", help="contrôle et dit ce qui changerait, sans rien écrire")
    parser.add_argument("--forcer", action="store_true", help="remplace aussi un livrable modifié à la main")
    parser.add_argument("--valeurs", nargs="?", const="", metavar="FILTRE", help="liste les noms utilisables et leurs valeurs")
    parser.add_argument("--calculer", action="append", metavar="EXPRESSION", help="affiche le résultat d'un calcul (répétable)")
    args = parser.parse_args(argv)

    depart = Path(args.dossier).expanduser().resolve()
    racine = mf.trouver_projet(depart)
    if racine is None:
        print(f"Erreur : pas de projet.yaml dans {depart} ni au-dessus. Ce dossier n'est pas un projet "
              "de la base agent-team : crée-le ou équipe-le avec /socle:nouveau-projet.")
        return 2
    try:
        donnees = lire_donnees(racine)
        if args.valeurs is not None:
            montrer_valeurs(donnees, args.valeurs)
            return 0
        if args.calculer:
            for expression in args.calculer:
                print(f"{expression} = {resoudre(expression, donnees, 'calcul')}")
            return 0
    except mf.ErreurModele as erreur:
        print(f"Erreur : {erreur}")
        return 1

    dossier = racine / GABARITS
    if args.gabarits:
        gabarits = [dossier / (Path(g).stem + ".md") for g in args.gabarits]
        manquants = [g.name for g in gabarits if not g.is_file()]
        if manquants:
            print(f"Erreur : introuvable(s) dans {GABARITS}/ : {', '.join(manquants)}.")
            return 1
    else:
        gabarits = sorted(dossier.glob("*.md"))
    if not gabarits:
        print(f"Erreur : aucun gabarit dans {GABARITS}/. /business:business-plan les écrit.")
        return 1

    aujourd_hui = dt.date.today()
    resultats, erreurs = [], []
    for gabarit in gabarits:
        texte = gabarit.read_text(encoding="utf-8")
        nom = f"{GABARITS}/{gabarit.name}"
        cible = racine / LIVRABLES / gabarit.name
        etat, actuel, assemble_le = lire_livrable(cible)
        # Un document qui n'a pas changé depuis son assemblage garde sa date.
        corps, problemes = assembler(texte, donnees, nom, racine, assemble_le or aujourd_hui)
        if etat == "assemblé" and not problemes:
            etat = "identique" if corps == actuel else "périmé"
            if etat == "périmé":
                corps, problemes = assembler(texte, donnees, nom, racine, aujourd_hui)
        erreurs += problemes
        if etat == "modifié" and not args.forcer:
            erreurs.append(f"{LIVRABLES}/{gabarit.name} a été modifié à la main : reporte ces changements dans {nom}, "
                           "puis relance avec --forcer pour le remplacer.")
        resultats.append((nom, cible, texte, corps, etat))
    if erreurs:
        lister("Erreurs", erreurs)
        print("\nRien n'a été écrit.")
        return 1

    a_justifier = a_completer = trop_longs = 0
    for nom, cible, texte, corps, etat in resultats:
        relatif = f"{LIVRABLES}/{cible.name}"
        mots, limite = compter_mots(corps), limite_de_mots(texte)
        bilan = f"{relatif} · {len(REFERENCE.findall(texte))} références · {mf.nombre(mots)} mots hors annexes"
        if etat == "identique":
            print(f"à jour : {bilan}")
        elif args.simulation:
            print(f"{'serait créé' if etat == 'nouveau' else 'serait remplacé'} : {bilan}")
        else:
            cible.write_text(
                f"<!-- Assemblé le {aujourd_hui.isoformat()} à partir de {nom}, empreinte {empreinte(corps)}. "
                "Pour changer ce document, modifie son gabarit ou une hypothèse, puis relance assembler.py. -->\n\n" + corps,
                encoding="utf-8")
            print(f"{'créé' if etat == 'nouveau' else 'remplacé'} : {bilan}")
        sans_origine = chiffres_sans_origine(texte)
        manques = [f"ligne {n} : {m}" for n, l in enumerate(texte.splitlines(), 1) for m in A_COMPLETER.findall(l)]
        a_justifier, a_completer = a_justifier + len(sans_origine), a_completer + len(manques)
        lister(f"{nom} · chiffres sans origine : mets un nom {{{{…}}}}, cite une source S-… ou un entretien E-…, "
               "ou ajoute <!-- origine : fichier --> dans la phrase",
               [f"ligne {n} : {quoi}" for n, quoi in sans_origine])
        lister(f"{nom} · passages à compléter par le fondateur", manques)
        if limite is not None and mots > limite:
            trop_longs += 1
            print(f"\nTrop long : {relatif} dépasse de {mf.nombre(mots - limite)} mots sa limite de {mf.nombre(limite)}. "
                  "Coupe ce qui se répète, sans relever la limite.")
    if previsionnel_perime(racine, donnees):
        print(f"\nAttention : {mf.SORTIE_MD} n'est plus à jour. Les livrables, eux, sont calculés avec les valeurs "
              "actuelles. Relance modele_financier.py.")
    print(f"\nBilan : {a_justifier} ligne(s) avec un chiffre sans origine, {a_completer} passage(s) à compléter"
          + (f", {trop_longs} document(s) trop long(s)." if trop_longs else ".")
          + (" Simulation : rien n'a été écrit." if args.simulation else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
