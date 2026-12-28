#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6"]
# ///
"""Calcule le prévisionnel financier d'un projet SaaS de la base agent-team.

Lit la structure du modèle (etudes/finance/modele.yaml) et les hypothèses du projet
(business/hypotheses.yaml). Calcule mois par mois, pour chaque scénario, les clients,
le chiffre d'affaires, les coûts, le résultat et la trésorerie, puis écrit :
- etudes/finance/previsionnel.md : indicateurs clés, économie unitaire, années, mois,
  sensibilité et hypothèses utilisées ;
- etudes/finance/previsionnel.csv : les mois de tous les scénarios, pour un tableur.

Ces deux fichiers sont régénérés à chaque calcul : on ne les modifie pas à la main.
Pour changer un résultat, on change une hypothèse ou le modèle, puis on relance.

Codes de sortie : 0 calcul fait, 1 erreur dans le modèle ou les hypothèses,
2 si le dossier n'est pas un projet.

Usage : uv run modele_financier.py [--dossier <dossier du projet>] [--simulation]
        uv run modele_financier.py --essai "reprend = gtm; prix_mensuel = 39"
--essai compare une variante au scénario dont elle part, sans rien écrire. Il peut se répéter.
"""

from __future__ import annotations

import argparse
import ast
import csv
import datetime as dt
import io
import math
import re
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path

import yaml

MODELE = "etudes/finance/modele.yaml"
HYPOTHESES = "business/hypotheses.yaml"
SORTIE_MD = "etudes/finance/previsionnel.md"
SORTIE_CSV = "etudes/finance/previsionnel.csv"

TYPES_REVENU = ("par_client_par_mois", "par_nouveau_client", "mensuel", "ponctuel")
TYPES_COUT = TYPES_REVENU + ("part_du_chiffre_affaires",)
CLES_LIGNE = {"nom", "note", "a_partir_du_mois", "jusqu_au_mois", "au_mois"}
CLES_MODELE = {"devise", "horizon_mois", "tresorerie_depart", "objectif_mensuel", "clients",
               "revenus", "couts", "impot_sur_resultat", "scenarios", "sensibilite"}
FONCTIONS = {"min": min, "max": max, "round": round, "ceil": math.ceil}
NOEUDS_PERMIS = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Name, ast.Load,
                 ast.Call, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.USub, ast.UAdd)


class ErreurModele(Exception):
    """Une erreur dans le modèle ou les hypothèses, à corriger avant de relancer."""


# ---------------------------------------------------------------------------
# Expressions : un nombre, un nom d'hypothèse, ou un calcul simple entre eux
# ---------------------------------------------------------------------------

@dataclass
class Expression:
    texte: str
    arbre: ast.Expression
    noms: set[str]
    lieu: str


def compiler(brut: object, lieu: str) -> Expression:
    if isinstance(brut, bool) or brut is None:
        raise ErreurModele(f"{lieu} : valeur manquante ou non numérique.")
    if isinstance(brut, (int, float)):
        texte = repr(brut)
    elif isinstance(brut, str) and brut.strip():
        texte = brut.strip()
    else:
        raise ErreurModele(f"{lieu} : valeur manquante ou non numérique.")
    try:
        arbre = ast.parse(texte, mode="eval")
    except SyntaxError:
        raise ErreurModele(f"{lieu} : expression illisible « {texte} ».") from None
    fonctions: set[str] = set()
    for noeud in ast.walk(arbre):
        if not isinstance(noeud, NOEUDS_PERMIS):
            raise ErreurModele(
                f"{lieu} : « {texte} » contient une opération non permise. Seuls les nombres, "
                "les noms d'hypothèses, + - * /, les parenthèses, min, max, round et ceil sont permis.")
        if isinstance(noeud, ast.Constant) and (isinstance(noeud.value, bool)
                                                 or not isinstance(noeud.value, (int, float))):
            raise ErreurModele(f"{lieu} : « {texte} » contient autre chose que des nombres.")
        if isinstance(noeud, ast.Call):
            if (not isinstance(noeud.func, ast.Name) or noeud.func.id not in FONCTIONS
                    or noeud.keywords or not noeud.args):
                raise ErreurModele(f"{lieu} : dans « {texte} », seules min(…), max(…), round(…) et ceil(…) sont permises.")
            fonctions.add(noeud.func.id)
    noms = {n.id for n in ast.walk(arbre) if isinstance(n, ast.Name)} - fonctions
    return Expression(texte, arbre, noms, lieu)


def evaluer(expr: Expression, valeurs: dict[str, float]) -> float:
    def calcul(noeud: ast.AST) -> float:
        if isinstance(noeud, ast.Expression):
            return calcul(noeud.body)
        if isinstance(noeud, ast.Constant):
            return float(noeud.value)
        if isinstance(noeud, ast.Name):
            return valeurs[noeud.id]
        if isinstance(noeud, ast.UnaryOp):
            valeur = calcul(noeud.operand)
            return -valeur if isinstance(noeud.op, ast.USub) else valeur
        if isinstance(noeud, ast.BinOp):
            gauche, droite = calcul(noeud.left), calcul(noeud.right)
            if isinstance(noeud.op, ast.Add):
                return gauche + droite
            if isinstance(noeud.op, ast.Sub):
                return gauche - droite
            if isinstance(noeud.op, ast.Mult):
                return gauche * droite
            if droite == 0:
                raise ErreurModele(f"{expr.lieu} : division par zéro dans « {expr.texte} ».")
            return gauche / droite
        if isinstance(noeud, ast.Call):
            arguments = [calcul(a) for a in noeud.args]
            if noeud.func.id == "round":
                return float(round(arguments[0], int(arguments[1]) if len(arguments) > 1 else 0))
            if noeud.func.id == "ceil":  # 3,0000000001 donne 3, pas 4
                return float(math.ceil(round(arguments[0], 9)))
            return float(FONCTIONS[noeud.func.id](arguments))
        raise ErreurModele(f"{expr.lieu} : « {expr.texte} » ne se calcule pas.")

    return calcul(expr.arbre)


# ---------------------------------------------------------------------------
# Lecture du projet
# ---------------------------------------------------------------------------

def trouver_projet(depart: Path) -> Path | None:
    for dossier in (depart, *depart.parents):
        if (dossier / "projet.yaml").is_file():
            return dossier
    return None


def lire_yaml(chemin: Path, nom: str) -> object:
    try:
        return yaml.safe_load(chemin.read_text(encoding="utf-8"))
    except yaml.YAMLError as erreur:
        raise ErreurModele(f"{nom} est illisible : {erreur}") from None


def lire_hypotheses(racine: Path) -> dict[str, dict]:
    chemin = racine / HYPOTHESES
    if not chemin.is_file():
        raise ErreurModele(f"{HYPOTHESES} est introuvable.")
    donnees = lire_yaml(chemin, HYPOTHESES) or {}
    if not isinstance(donnees, dict):
        raise ErreurModele(f"{HYPOTHESES} doit contenir une hypothèse par clé.")
    return {str(nom): h for nom, h in donnees.items() if isinstance(h, dict)}


@dataclass
class Ligne:
    nom: str
    type: str
    montant: Expression
    debut: int
    fin: int
    au_mois: int

    def active(self, mois: int) -> bool:
        return self.debut <= mois <= self.fin


@dataclass
class Modele:
    devise: str
    horizon: int
    tresorerie_depart: Expression
    objectif: Expression | None
    clients_depart: Expression
    nouveaux: Expression
    churn: Expression
    revenus: list[Ligne]
    couts: list[Ligne]
    impot: Expression | None
    scenarios: dict[str, dict[str, Expression]]
    reprend: dict[str, str]  # le scénario dont chaque scénario part, « central » par défaut
    variation: float

    def expressions(self) -> list[Expression]:
        liste = [self.clients_depart, self.nouveaux, self.churn]
        liste += [ligne.montant for ligne in self.revenus + self.couts]
        if self.impot:
            liste.append(self.impot)
        return liste


def entier(brut: object, lieu: str, minimum: int, maximum: int) -> int:
    if isinstance(brut, bool) or not isinstance(brut, int) or not minimum <= brut <= maximum:
        raise ErreurModele(f"{lieu} doit être un nombre entier de mois entre {minimum} et {maximum}.")
    return brut


def lire_lignes(brutes: object, types: tuple[str, ...], section: str, horizon: int) -> list[Ligne]:
    if brutes is None:
        return []
    if not isinstance(brutes, list):
        raise ErreurModele(f"{section} doit être une liste de lignes.")
    lignes: list[Ligne] = []
    for index, brut in enumerate(brutes, start=1):
        if not isinstance(brut, dict) or not str(brut.get("nom") or "").strip():
            raise ErreurModele(f"{section}, ligne {index} : il manque son « nom ».")
        nom = str(brut["nom"]).strip()
        lieu = f"{section} · {nom}"
        inconnues = set(brut) - CLES_LIGNE - set(types)
        if inconnues:
            raise ErreurModele(f"{lieu} : clé inconnue « {', '.join(sorted(inconnues))} ».")
        presents = [t for t in types if t in brut]
        if len(presents) != 1:
            raise ErreurModele(f"{lieu} : indique exactement un type de montant parmi {', '.join(types)}.")
        genre = presents[0]
        debut = entier(brut.get("a_partir_du_mois", 1), f"{lieu} · a_partir_du_mois", 1, horizon)
        fin = entier(brut.get("jusqu_au_mois", horizon), f"{lieu} · jusqu_au_mois", debut, horizon)
        au_mois = entier(brut.get("au_mois", debut), f"{lieu} · au_mois", 1, horizon)
        if any(ligne.nom == nom for ligne in lignes):
            raise ErreurModele(f"{lieu} : deux lignes portent ce nom.")
        lignes.append(Ligne(nom, genre, compiler(brut[genre], lieu), debut, fin, au_mois))
    return lignes


def lire_essai(brut: str, nom: str) -> dict[str, str]:
    """« reprend = gtm; prix_mensuel = 39 » : les changements d'un scénario qu'on essaie sans l'écrire."""
    changements: dict[str, str] = {}
    for morceau in filter(None, (m.strip() for m in brut.split(";"))):
        hypothese, _, valeur = (m.strip() for m in morceau.partition("="))
        if not hypothese or not valeur:
            raise ErreurModele(f"{nom} : « {morceau} » est illisible. Écris « hypothèse = valeur », et sépare "
                               "les changements par des points-virgules.")
        changements[hypothese] = valeur
    return changements


def nom_essai(numero: int) -> str:
    return f"essai {numero}"


def lire_scenarios(brut: object, essais: list[str]) -> tuple[dict[str, dict[str, Expression]], dict[str, str]]:
    """Les changements de chaque scénario, et le scénario dont il part (« reprend: », central par défaut)."""
    if brut is not None and not isinstance(brut, dict):
        raise ErreurModele("scenarios doit donner un nom à chaque scénario, puis les hypothèses qu'il change.")
    brut = dict(brut or {})
    for numero, essai in enumerate(essais, start=1):
        brut[nom_essai(numero)] = lire_essai(essai, nom_essai(numero))
    scenarios: dict[str, dict[str, Expression]] = {}
    reprend: dict[str, str] = {}
    for nom, changements in brut.items():
        nom = str(nom)
        if nom == "central":
            raise ErreurModele("scenarios : « central » est le modèle lui-même, sans changement ; donne un autre nom.")
        changements = dict(changements) if isinstance(changements, dict) else {}
        reprend[nom] = str(changements.pop("reprend", "central"))
        if not changements:
            raise ErreurModele(f"scenarios · {nom} : donne les hypothèses qui changent, avec leur nouvelle valeur.")
        scenarios[nom] = {str(h): compiler(v, f"scenarios · {nom} · {h}") for h, v in changements.items()}
    for nom, depart in reprend.items():
        if depart != "central" and depart not in scenarios:
            raise ErreurModele(f"scenarios · {nom} · reprend : « {depart} » n'est pas un scénario du modèle "
                               f"(connus : {', '.join(['central', *scenarios])}).")
    for nom in reprend:
        suivis = [nom]
        while (depart := reprend[suivis[-1]]) != "central":
            if depart in suivis:
                raise ErreurModele(f"scenarios · {nom} · reprend : ces scénarios se reprennent en boucle "
                                   f"({' → '.join([*suivis, depart])}).")
            suivis.append(depart)
    return scenarios, reprend


def lire_modele(racine: Path, essais: list[str] | None = None) -> Modele:
    chemin = racine / MODELE
    if not chemin.is_file():
        raise ErreurModele(f"{MODELE} est introuvable : écris d'abord la structure du modèle.")
    donnees = lire_yaml(chemin, MODELE)
    if not isinstance(donnees, dict):
        raise ErreurModele(f"{MODELE} doit décrire le modèle par des clés (devise, clients, revenus…).")
    inconnues = set(donnees) - CLES_MODELE
    if inconnues:
        raise ErreurModele(f"{MODELE} : clé inconnue « {', '.join(sorted(inconnues))} ».")
    devise = str(donnees.get("devise") or "").strip()
    if not devise:
        raise ErreurModele(f"{MODELE} : indique la devise du modèle (« devise: EUR » par exemple).")
    horizon = entier(donnees.get("horizon_mois", 36), "horizon_mois", 1, 120)
    clients = donnees.get("clients")
    if not isinstance(clients, dict) or "nouveaux_par_mois" not in clients:
        raise ErreurModele(f"{MODELE} : la section « clients » doit donner au moins « nouveaux_par_mois ».")
    inconnues = set(clients) - {"depart", "nouveaux_par_mois", "churn_mensuel"}
    if inconnues:
        raise ErreurModele(f"clients : clé inconnue « {', '.join(sorted(inconnues))} » "
                           "(permises : depart, nouveaux_par_mois, churn_mensuel).")
    revenus = lire_lignes(donnees.get("revenus"), TYPES_REVENU, "revenus", horizon)
    if not revenus:
        raise ErreurModele(f"{MODELE} : il faut au moins une ligne dans « revenus ».")
    scenarios, reprend = lire_scenarios(donnees.get("scenarios"), essais or [])
    variation = (donnees.get("sensibilite") or {}).get("variation", 0.2)
    if isinstance(variation, bool) or not isinstance(variation, (int, float)) or not 0 < variation < 1:
        raise ErreurModele("sensibilite · variation doit être un nombre entre 0 et 1 (0.2 pour ±20 %).")
    objectif = donnees.get("objectif_mensuel")
    impot = donnees.get("impot_sur_resultat")
    return Modele(
        devise=devise,
        horizon=horizon,
        tresorerie_depart=compiler(donnees.get("tresorerie_depart", 0), "tresorerie_depart"),
        objectif=compiler(objectif, "objectif_mensuel") if objectif is not None else None,
        clients_depart=compiler(clients.get("depart", 0), "clients · depart"),
        nouveaux=compiler(clients["nouveaux_par_mois"], "clients · nouveaux_par_mois"),
        churn=compiler(clients.get("churn_mensuel", 0), "clients · churn_mensuel"),
        revenus=revenus,
        couts=lire_lignes(donnees.get("couts"), TYPES_COUT, "couts", horizon),
        impot=compiler(impot, "impot_sur_resultat") if impot is not None else None,
        scenarios=scenarios,
        reprend=reprend,
        variation=float(variation),
    )


def valeurs_numeriques(modele: Modele, hypotheses: dict[str, dict]) -> dict[str, float]:
    """Contrôle que chaque nom cité est une hypothèse chiffrée, et renvoie leurs valeurs."""
    cites: dict[str, list[str]] = {}
    toutes = modele.expressions() + [modele.tresorerie_depart]
    if modele.objectif:
        toutes.append(modele.objectif)
    for changements in modele.scenarios.values():
        toutes += list(changements.values())
    for expr in toutes:
        for nom in expr.noms - {"mois"}:
            cites.setdefault(nom, []).append(expr.lieu)
    for nom_scenario, changements in modele.scenarios.items():
        for nom in changements:
            cites.setdefault(nom, []).append(f"scenarios · {nom_scenario}")
    inconnues = sorted(n for n in cites if n not in hypotheses)
    if inconnues:
        detail = "; ".join(f"{n} ({cites[n][0]})" for n in inconnues)
        raise ErreurModele(f"hypothèses absentes de {HYPOTHESES} : {detail}. Ajoute-les, ou corrige leur nom.")
    valeurs: dict[str, float] = {}
    for nom in cites:
        valeur = hypotheses[nom].get("valeur")
        if isinstance(valeur, bool) or not isinstance(valeur, (int, float)):
            raise ErreurModele(f"{HYPOTHESES} · {nom} : « valeur » doit être un nombre pour servir au modèle.")
        valeurs[nom] = float(valeur)
    return valeurs


# ---------------------------------------------------------------------------
# Calcul
# ---------------------------------------------------------------------------

@dataclass
class Mois:
    mois: int
    nouveaux: float
    perdus: float
    clients: float
    revenus: dict[str, float]
    couts: dict[str, float]
    chiffre_affaires: float
    total_couts: float
    impot: float
    resultat: float
    tresorerie: float


@dataclass
class Simulation:
    tresorerie_depart: float
    objectif: float | None
    mois: list[Mois]

    @property
    def resultat_cumule(self) -> float:
        return sum(m.resultat for m in self.mois)


def montant(ligne: Ligne, mois: int, env: dict[str, float], clients: float, nouveaux: float,
            chiffre_affaires: float) -> float:
    if not ligne.active(mois) or (ligne.type == "ponctuel" and mois != ligne.au_mois):
        return 0.0
    valeur = evaluer(ligne.montant, env)
    if ligne.type == "par_client_par_mois":
        return valeur * clients
    if ligne.type == "par_nouveau_client":
        return valeur * nouveaux
    if ligne.type == "part_du_chiffre_affaires":
        return valeur * chiffre_affaires
    return valeur


def simuler(modele: Modele, valeurs: dict[str, float]) -> Simulation:
    env = dict(valeurs, mois=0.0)
    tresorerie = depart = evaluer(modele.tresorerie_depart, env)
    objectif = evaluer(modele.objectif, env) if modele.objectif else None
    clients = max(0.0, evaluer(modele.clients_depart, env))
    resultats: list[Mois] = []
    for numero in range(1, modele.horizon + 1):
        env["mois"] = float(numero)
        nouveaux = max(0.0, evaluer(modele.nouveaux, env))
        churn = evaluer(modele.churn, env)
        if not 0 <= churn <= 1:
            raise ErreurModele(f"clients · churn_mensuel vaut {churn:g} au mois {numero} : il doit être entre 0 et 1.")
        perdus = clients * churn
        clients = clients + nouveaux - perdus
        revenus = {l.nom: montant(l, numero, env, clients, nouveaux, 0.0) for l in modele.revenus}
        chiffre_affaires = sum(revenus.values())
        couts = {l.nom: montant(l, numero, env, clients, nouveaux, chiffre_affaires) for l in modele.couts}
        total_couts = sum(couts.values())
        avant_impot = chiffre_affaires - total_couts
        taux = evaluer(modele.impot, env) if modele.impot else 0.0
        impot = max(0.0, avant_impot) * taux
        resultat = avant_impot - impot
        tresorerie += resultat
        resultats.append(Mois(numero, nouveaux, perdus, clients, revenus, couts, chiffre_affaires,
                              total_couts, impot, resultat, tresorerie))
    return Simulation(depart, objectif, resultats)


def premier_mois_durable(mois: list[Mois], seuil: float) -> int | None:
    """Premier mois à partir duquel le résultat reste au-dessus du seuil jusqu'à la fin."""
    dernier_sous = 0
    for m in mois:
        if m.resultat < seuil:
            dernier_sous = m.mois
    return None if dernier_sous == len(mois) else dernier_sous + 1


@dataclass
class Indicateurs:
    clients_signes: float
    clients_fin: float
    ca_dernier_mois: float
    ca_par_an: list[float]
    resultat_par_an: list[float]
    resultat_cumule: float
    mois_equilibre: int | None
    tresorerie_min: float
    mois_tresorerie_min: int
    besoin: float
    objectif: float | None
    mois_objectif: int | None
    tresorerie_fin: float


def indicateurs(sim: Simulation) -> Indicateurs:
    annees = math.ceil(len(sim.mois) / 12)
    par_an = [sim.mois[12 * a:12 * (a + 1)] for a in range(annees)]
    tresorerie_min, mois_min = sim.tresorerie_depart, 0
    for m in sim.mois:
        if m.tresorerie < tresorerie_min:
            tresorerie_min, mois_min = m.tresorerie, m.mois
    return Indicateurs(
        clients_signes=sum(m.nouveaux for m in sim.mois),
        clients_fin=sim.mois[-1].clients,
        ca_dernier_mois=sim.mois[-1].chiffre_affaires,
        ca_par_an=[sum(m.chiffre_affaires for m in bloc) for bloc in par_an],
        resultat_par_an=[sum(m.resultat for m in bloc) for bloc in par_an],
        resultat_cumule=sim.resultat_cumule,
        mois_equilibre=premier_mois_durable(sim.mois, 0.0),
        tresorerie_min=tresorerie_min,
        mois_tresorerie_min=mois_min,
        besoin=max(0.0, -tresorerie_min),
        objectif=sim.objectif,
        mois_objectif=premier_mois_durable(sim.mois, sim.objectif) if sim.objectif is not None else None,
        tresorerie_fin=sim.mois[-1].tresorerie,
    )


def economie_unitaire(modele: Modele, valeurs: dict[str, float]) -> dict[str, float | None]:
    """Revenu, marge et acquisition d'un client, aux valeurs du dernier mois du scénario central."""
    env = dict(valeurs, mois=float(modele.horizon))

    def actives(lignes: list[Ligne], genre: str) -> list[Ligne]:
        return [l for l in lignes if l.type == genre and l.active(modele.horizon)]

    revenu = sum(evaluer(l.montant, env) for l in actives(modele.revenus, "par_client_par_mois"))
    frais_entree = sum(evaluer(l.montant, env) for l in actives(modele.revenus, "par_nouveau_client"))
    part_ca = sum(evaluer(l.montant, env) for l in actives(modele.couts, "part_du_chiffre_affaires"))
    variable = sum(evaluer(l.montant, env) for l in actives(modele.couts, "par_client_par_mois")) + part_ca * revenu
    acquisition = sum(evaluer(l.montant, env) for l in actives(modele.couts, "par_nouveau_client"))
    acquisition_nette = acquisition - frais_entree * (1 - part_ca)
    marge = revenu - variable
    churn = evaluer(modele.churn, env)
    duree = 1 / churn if churn > 0 else None
    valeur_client = marge * duree if duree is not None else None
    return {
        "revenu": revenu,
        "variable": variable,
        "marge": marge,
        "acquisition": acquisition_nette,
        "duree": duree,
        "valeur_client": valeur_client,
        "rapport": (valeur_client / acquisition_nette
                    if valeur_client is not None and acquisition_nette > 0 else None),
        "remboursement": acquisition_nette / marge if acquisition_nette > 0 and marge > 0 else None,
    }


def valeurs_scenario(modele: Modele, centrales: dict[str, float], nom: str,
                     imposees: dict[str, float] | None = None) -> dict[str, float]:
    """Les valeurs du scénario dont il part, puis ses changements, calculés avec ces valeurs.

    Un changement s'impose dans toutes les formules dont il part : si gtm calcule ses heures par client avec
    taux_rdv, un scénario qui reprend gtm et change taux_rdv les recalcule.
    """
    imposees = imposees or {}
    if nom == "central":
        return centrales | imposees
    depart = modele.reprend[nom]
    env = dict(valeurs_scenario(modele, centrales, depart, imposees), mois=0.0)
    changements = {hypothese: evaluer(expr, env) for hypothese, expr in modele.scenarios[nom].items()
                   if hypothese not in imposees}
    return valeurs_scenario(modele, centrales, depart, imposees | changements)


def sensibilite(modele: Modele, centrales: dict[str, float]) -> list[tuple[str, float, float, float, float]]:
    """Effet d'une variation de chaque hypothèse sur le résultat cumulé, de la plus forte à la plus faible."""
    base = simuler(modele, centrales).resultat_cumule
    noms = set().union(*(expr.noms for expr in modele.expressions())) - {"mois"}
    lignes = []
    for nom in sorted(noms):
        valeur = centrales[nom]
        if valeur == 0:
            continue
        resultats = []
        for facteur in (1 - modele.variation, 1 + modele.variation):
            try:
                resultats.append(simuler(modele, dict(centrales, **{nom: valeur * facteur})).resultat_cumule)
            except ErreurModele:
                resultats.append(math.nan)
        ecarts = [abs(r - base) for r in resultats if not math.isnan(r)]
        effet = max(ecarts, default=0.0)
        if effet > 1e-6:
            lignes.append((nom, valeur, resultats[0], resultats[1], effet))
    return sorted(lignes, key=lambda ligne: -ligne[4])


# ---------------------------------------------------------------------------
# Écriture
# ---------------------------------------------------------------------------

def nombre(valeur: float | None, decimales: int = 0) -> str:
    if valeur is None or (isinstance(valeur, float) and math.isnan(valeur)):
        return "—"
    arrondi = round(valeur, decimales)
    if arrondi == 0:
        arrondi = 0.0  # évite d'afficher « −0 »
    return f"{arrondi:,.{decimales}f}".replace(",", " ").replace(".", ",").replace("-", "−")


def valeur_courte(valeur: float) -> str:
    """Une valeur d'hypothèse sans zéro inutile : 31, 0,07, 7,5."""
    for decimales in range(4):
        if abs(valeur - round(valeur, decimales)) < 1e-9:
            return nombre(valeur, decimales)
    return nombre(valeur, 3)


def constante(expr: Expression) -> bool:
    try:
        float(expr.texte)
    except ValueError:
        return False
    return True


def mois_ou_jamais(mois: int | None, horizon: int) -> str:
    return f"mois {mois}" if mois is not None else f"pas en {horizon} mois"


def colonne(nom: str) -> str:
    sans_accents = unicodedata.normalize("NFKD", nom).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", sans_accents.lower()).strip("_")


def tableau(entetes: list[str], lignes: list[list[str]]) -> str:
    texte = "| " + " | ".join(entetes) + " |\n|" + "---|" * len(entetes) + "\n"
    return texte + "".join("| " + " | ".join(ligne) + " |\n" for ligne in lignes)


def tableau_des_indicateurs(modele: Modele, simulations: dict[str, Simulation], resume: dict[str, Indicateurs],
                            noms: list[str]) -> str:
    """Les indicateurs clés, une colonne par scénario."""
    d, h = modele.devise, modele.horizon
    lignes = [
        [f"Clients signés en {h} mois"] + [nombre(resume[n].clients_signes) for n in noms],
        [f"Clients au mois {h}"] + [nombre(resume[n].clients_fin) for n in noms],
        [f"Chiffre d'affaires du mois {h}"] + [nombre(resume[n].ca_dernier_mois) for n in noms],
    ]
    for annee in range(len(resume[noms[0]].ca_par_an)):
        lignes.append([f"Chiffre d'affaires, année {annee + 1}"] + [nombre(resume[n].ca_par_an[annee]) for n in noms])
    for annee in range(len(resume[noms[0]].resultat_par_an)):
        lignes.append([f"Résultat, année {annee + 1}"] + [nombre(resume[n].resultat_par_an[annee]) for n in noms])
    for numero in sorted({min(12 * (a + 1), h) for a in range(math.ceil(h / 12))}):
        lignes.append([f"Résultat du mois {numero}"] + [nombre(simulations[n].mois[numero - 1].resultat) for n in noms])
    lignes += [
        [f"Résultat cumulé sur {h} mois"] + [nombre(resume[n].resultat_cumule) for n in noms],
        ["Équilibre mensuel durable à partir du"] + [mois_ou_jamais(resume[n].mois_equilibre, h) for n in noms],
        ["Trésorerie de départ"] + [nombre(simulations[n].tresorerie_depart) for n in noms],
        ["Trésorerie la plus basse"] + [f"{nombre(resume[n].tresorerie_min)} (mois {resume[n].mois_tresorerie_min})"
                                         for n in noms],
        ["Besoin de financement au-delà de la trésorerie de départ"] + [nombre(resume[n].besoin) for n in noms],
        [f"Trésorerie au mois {h}"] + [nombre(resume[n].tresorerie_fin) for n in noms],
    ]
    if modele.objectif:
        lignes.append([f"Résultat mensuel visé ({nombre(resume['central'].objectif)} {d}) atteint durablement à partir du"]
                      + [mois_ou_jamais(resume[n].mois_objectif, h) for n in noms])
    return tableau(["Indicateur"] + noms, lignes)


def detail_des_changements(modele: Modele, centrales: dict[str, float], noms: list[str]) -> str:
    """Une ligne par scénario : celui dont il part, puis ses changements et leur valeur calculée."""
    texte = ""
    for nom in noms:
        valeurs = valeurs_scenario(modele, centrales, nom)
        detail = ", ".join(f"`{hyp}` = {expr.texte}" + ("" if constante(expr) else f" ({valeur_courte(valeurs[hyp])})")
                           for hyp, expr in modele.scenarios[nom].items())
        depart = modele.reprend[nom]
        origine = "" if depart == "central" else f" (reprend **{depart}**)"
        texte += f"- **{nom}**{origine} : {detail}.\n"
    return texte


def ecrire_markdown(modele: Modele, hypotheses: dict[str, dict], centrales: dict[str, float],
                    simulations: dict[str, Simulation], resume: dict[str, Indicateurs],
                    unitaire: dict[str, float | None], sensible: list, aujourd_hui: str) -> str:
    d, h = modele.devise, modele.horizon
    noms = list(simulations)
    morceaux = [
        "# Prévisionnel financier\n\n",
        f"> Généré par `modele_financier.py` le {aujourd_hui}, à partir de `{MODELE}` et `{HYPOTHESES}`. "
        "Ne le modifie pas à la main : change une hypothèse ou le modèle, puis relance le calcul.\n>\n",
        f"> Montants en {d}, sur {h} mois. Les impôts et les charges sont des approximations : "
        "À faire valider par un professionnel.\n\n",
        "## Indicateurs clés\n\n",
    ]
    morceaux.append(tableau_des_indicateurs(modele, simulations, resume, noms))
    if modele.scenarios:
        morceaux.append("\nCe qui change dans chaque scénario, avec la valeur calculée entre parenthèses :\n")
        morceaux.append(detail_des_changements(modele, centrales, list(modele.scenarios)))

    u = unitaire
    sans_cout = "sans objet : aucun coût d'acquisition dans le modèle"
    morceaux += [
        f"\n## Économie unitaire (scénario central, valeurs du mois {h})\n\n",
        tableau(["Indicateur", "Valeur"], [
            ["Revenu par client et par mois", nombre(u["revenu"], 2)],
            ["Coûts variables par client et par mois", nombre(u["variable"], 2)],
            ["Marge par client et par mois", nombre(u["marge"], 2)],
            ["Coût d'acquisition d'un client, net des frais d'entrée", nombre(u["acquisition"], 2)],
            ["Durée de vie moyenne d'un client", f"{nombre(u['duree'], 1)} mois" if u["duree"] else "infinie (aucun départ)"],
            ["Valeur d'un client sur sa durée de vie", nombre(u["valeur_client"])],
            ["Rapport valeur / coût d'acquisition", nombre(u["rapport"], 1) if u["acquisition"] > 0 else sans_cout],
            ["Mois de marge pour rembourser l'acquisition",
             nombre(u["remboursement"], 1) if u["acquisition"] > 0 else sans_cout],
        ]),
        "\nLe temps passé par le fondateur n'y figure que si le modèle le compte comme un coût.\n",
    ]

    central = simulations["central"].mois
    morceaux.append("\n## Par année (scénario central)\n\n")
    annees = []
    for a in range(math.ceil(h / 12)):
        bloc = central[12 * a:12 * (a + 1)]
        annees.append([f"{a + 1} (mois {bloc[0].mois} à {bloc[-1].mois})",
                       nombre(sum(m.nouveaux for m in bloc)), nombre(bloc[-1].clients),
                       nombre(sum(m.chiffre_affaires for m in bloc)), nombre(sum(m.total_couts for m in bloc)),
                       nombre(sum(m.impot for m in bloc)), nombre(sum(m.resultat for m in bloc)),
                       nombre(bloc[-1].tresorerie)])
    morceaux.append(tableau(["Année", "Nouveaux clients", "Clients en fin d'année", "Chiffre d'affaires",
                             "Coûts", "Impôt", "Résultat", "Trésorerie en fin d'année"], annees))

    morceaux.append("\n## Mois par mois (scénario central)\n\n")
    morceaux.append(tableau(["Mois", "Nouveaux", "Perdus", "Clients", "Chiffre d'affaires", "Coûts", "Résultat",
                             "Trésorerie"],
                            [[str(m.mois), nombre(m.nouveaux, 1), nombre(m.perdus, 1), nombre(m.clients, 1),
                              nombre(m.chiffre_affaires), nombre(m.total_couts + m.impot), nombre(m.resultat),
                              nombre(m.tresorerie)] for m in central]))
    morceaux.append("\nDétail des revenus et des coûts, ligne par ligne : `" + SORTIE_CSV + "`.\n")

    pct = round(modele.variation * 100)
    morceaux += [
        "\n## Sensibilité (scénario central)\n\n",
        f"Effet d'une variation de ±{pct} % de chaque hypothèse sur le résultat cumulé à {h} mois "
        f"({nombre(simulations['central'].resultat_cumule)} {d}), de la plus influente à la moins influente.\n\n",
    ]
    if sensible:
        morceaux.append(tableau(
            ["Hypothèse", "Statut, confiance", "Valeur", f"Résultat à −{pct} %", f"Résultat à +{pct} %"],
            [[f"`{nom}`", f"{hypotheses[nom].get('statut', '?')}, {hypotheses[nom].get('confiance', '?')}",
              nombre(valeur, 2), nombre(bas), nombre(haut)] for nom, valeur, bas, haut, _ in sensible]))
    else:
        morceaux.append("Aucune hypothèse ne fait varier le résultat.\n")

    utilisees = sorted(set(centrales))
    morceaux += [
        "\n## Hypothèses utilisées\n\n",
        tableau(["Hypothèse", "Valeur", "Unité", "Statut", "Confiance"],
                [[f"`{nom}`", nombre(centrales[nom], 4).rstrip("0").rstrip(","), str(hypotheses[nom].get("unite", "")),
                  str(hypotheses[nom].get("statut", "")), str(hypotheses[nom].get("confiance", ""))]
                 for nom in utilisees]),
    ]
    return "".join(morceaux)


def ecrire_csv(modele: Modele, simulations: dict[str, Simulation]) -> str:
    sortie = io.StringIO()
    ecrivain = csv.writer(sortie, lineterminator="\n")
    revenus = [l.nom for l in modele.revenus]
    couts = [l.nom for l in modele.couts]
    ecrivain.writerow(["scenario", "mois", "nouveaux_clients", "clients_perdus", "clients"]
                      + [f"revenu_{colonne(n)}" for n in revenus] + ["chiffre_affaires"]
                      + [f"cout_{colonne(n)}" for n in couts] + ["couts", "impot", "resultat", "tresorerie"])
    for nom, sim in simulations.items():
        for m in sim.mois:
            ecrivain.writerow([nom, m.mois, round(m.nouveaux, 2), round(m.perdus, 2), round(m.clients, 2)]
                              + [round(m.revenus[n], 2) for n in revenus] + [round(m.chiffre_affaires, 2)]
                              + [round(m.couts[n], 2) for n in couts]
                              + [round(m.total_couts, 2), round(m.impot, 2), round(m.resultat, 2),
                                 round(m.tresorerie, 2)])
    return sortie.getvalue()


@dataclass
class Resultat:
    """Tout ce que donne le calcul d'un projet, sans rien écrire. Sert aussi au script d'assemblage des livrables."""
    modele: Modele
    hypotheses: dict[str, dict]
    centrales: dict[str, float]
    simulations: dict[str, Simulation]
    resume: dict[str, Indicateurs]
    unitaire: dict[str, float | None]
    sensible: list[tuple[str, float, float, float, float]]

    def markdown(self, date: str) -> str:
        return ecrire_markdown(self.modele, self.hypotheses, self.centrales, self.simulations, self.resume,
                               self.unitaire, self.sensible, date)


def calculer(racine: Path, essais: list[str] | None = None) -> Resultat:
    hypotheses = lire_hypotheses(racine)
    modele = lire_modele(racine, essais)
    centrales = valeurs_numeriques(modele, hypotheses)
    simulations = {"central": simuler(modele, centrales)}
    for nom in modele.scenarios:
        simulations[nom] = simuler(modele, valeurs_scenario(modele, centrales, nom))
    ordre = sorted(simulations, key=lambda n: (n != "bas", n != "central", n != "haut", n))
    simulations = {n: simulations[n] for n in ordre}
    return Resultat(modele, hypotheses, centrales, simulations,
                    {nom: indicateurs(sim) for nom, sim in simulations.items()},
                    economie_unitaire(modele, centrales), sensibilite(modele, centrales))


def comparer(calcul: Resultat, nombre_essais: int) -> str:
    """Les essais, à droite des scénarios dont ils partent."""
    modele = calcul.modele
    essais = [nom_essai(numero) for numero in range(1, nombre_essais + 1)]
    departs = [d for d in dict.fromkeys(modele.reprend[e] for e in essais) if d not in essais]
    texte = (tableau_des_indicateurs(modele, calcul.simulations, calcul.resume, departs + essais) + "\n"
             + detail_des_changements(modele, calcul.centrales, essais))
    for nom in essais:
        if calcul.simulations[nom] == calcul.simulations[modele.reprend[nom]]:
            texte += (f"\nAttention : « {nom} » donne exactement les résultats de « {modele.reprend[nom]} ». Soit le modèle "
                      "n'utilise pas ce qui change, soit une autre limite l'emporte, par exemple un plafond.\n")
    return texte


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Calcule le prévisionnel financier d'un projet de la base agent-team.")
    parser.add_argument("--dossier", default=".", help="dossier du projet, ou l'un de ses sous-dossiers")
    parser.add_argument("--simulation", action="store_true", help="calcule et affiche le résumé sans rien écrire")
    parser.add_argument("--essai", action="append", default=[], metavar="CHANGEMENTS",
                        help="compare une variante sans rien écrire, par exemple « reprend = gtm; prix_mensuel = 39 » ; "
                             "peut se répéter")
    args = parser.parse_args(argv)

    depart = Path(args.dossier).expanduser().resolve()
    racine = trouver_projet(depart)
    if racine is None:
        print(f"Erreur : pas de projet.yaml dans {depart} ni au-dessus. Ce dossier n'est pas un projet "
              "de la base agent-team : crée-le ou équipe-le avec /socle:nouveau-projet.")
        return 2

    try:
        calcul = calculer(racine, args.essai)
    except ErreurModele as erreur:
        print(f"Erreur : {erreur}")
        return 1
    if args.essai:
        print(comparer(calcul, len(args.essai)) + "\nEssai : rien n'a été écrit.")
        return 0

    h, d = calcul.modele.horizon, calcul.modele.devise
    print(f"Modèle : {MODELE} · {h} mois · {d} · scénarios : {', '.join(calcul.simulations)}")
    for nom, r in calcul.resume.items():
        ligne = (f"- {nom} : {nombre(r.clients_fin)} clients au mois {h}, équilibre : "
                 f"{mois_ou_jamais(r.mois_equilibre, h)}, trésorerie la plus basse {nombre(r.tresorerie_min)} {d} "
                 f"(mois {r.mois_tresorerie_min}), besoin de financement {nombre(r.besoin)} {d}")
        if r.objectif is not None:
            ligne += f", résultat visé : {mois_ou_jamais(r.mois_objectif, h)}"
        print(ligne + ".")
    if calcul.sensible:
        print("Hypothèses les plus influentes : " + ", ".join(nom for nom, *_ in calcul.sensible[:3]) + ".")

    if args.simulation:
        print("\nSimulation : rien n'a été écrit.")
        return 0
    aujourd_hui = dt.date.today().isoformat()
    fichiers = {
        SORTIE_MD: calcul.markdown(aujourd_hui),
        SORTIE_CSV: ecrire_csv(calcul.modele, calcul.simulations),
    }
    for chemin, contenu in fichiers.items():
        cible = racine / chemin
        etat = "remplacé" if cible.exists() else "créé"
        cible.parent.mkdir(parents=True, exist_ok=True)
        cible.write_text(contenu, encoding="utf-8")
        print(f"{etat} : {chemin}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
