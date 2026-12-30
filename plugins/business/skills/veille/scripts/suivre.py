#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6"]
# ///
"""Prépare et contrôle une passe de veille d'un projet de la base agent-team.

La liste des points suivis est dans etudes/veille/suivi.yaml. Le script la lit sans jamais
la modifier : l'état d'un point est son constat de départ, complété par les relevés datés
du même dossier (AAAA-MM-JJ-releve.md).

  preparer          choisit les points à revérifier et crée le relevé du jour, à remplir
  bilan <relevé>    contrôle un relevé rempli, le compare à l'état d'avant, et cherche les
                    hypothèses et les documents qui s'appuient sur ce qui a changé

Codes de sortie : 0 si tout va bien (y compris s'il n'y a rien à revérifier), 1 si le suivi
ou le relevé est à corriger, 2 si le projet ou un fichier manque.

Usage : uv run suivre.py preparer [--date AAAA-MM-JJ] [--max 10] [--tout | --points V-01,V-03] [--simulation]
        uv run suivre.py bilan etudes/veille/AAAA-MM-JJ-releve.md
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

import yaml

DOSSIER = "etudes/veille"
SUIVI = f"{DOSSIER}/suivi.yaml"
REGISTRE = "business/sources.md"
HYPOTHESES = "business/hypotheses.yaml"
# Nombre de jours entre deux vérifications, selon le type de point.
DELAIS = {"prix": 30, "concurrent": 30, "reglementation": 60, "marche": 180}
A_REMPLIR = "à remplir"
VERIFIES = ("inchange", "change", "corrige")
STATUTS = (*VERIFIES, "non verifie")
LECTURES = ("page", "extrait")

ID_POINT = re.compile(r"V-\d{2,}")
ID_SOURCE = re.compile(r"\bS-(\d{3,})\b")
NOM_RELEVE = re.compile(r"(\d{4}-\d{2}-\d{2})-releve(?:-(\d+))?\.md")
BLOC_YAML = re.compile(r"^```yaml[ \t]*\n(.*?)^```", re.M | re.S)


class Probleme(Exception):
    """Un fichier à corriger : une ligne par problème."""

    def __init__(self, titre: str, lignes: list[str]) -> None:
        super().__init__(titre)
        self.titre, self.lignes = titre, lignes


class Introuvable(Exception):
    pass


@dataclass
class Point:
    id: str
    sujet: str
    type: str
    question: str
    constat: str
    vu_le: dt.date
    sources: list[str]
    page: str = ""
    hypotheses: list[str] = field(default_factory=list)
    priorite: int = 2
    tous_les: int = 30
    actif: bool = True
    echecs: int = 0  # vérifications manquées d'affilée

    def echeance(self) -> dt.date:
        return self.vu_le + dt.timedelta(days=self.tous_les)


def normaliser(texte: object) -> str:
    decompose = unicodedata.normalize("NFD", str(texte))
    return " ".join("".join(c for c in decompose if unicodedata.category(c) != "Mn").lower().split())


def vide(valeur: object) -> bool:
    return valeur is None or not str(valeur).strip() or normaliser(valeur) == normaliser(A_REMPLIR)


def en_date(valeur: object) -> dt.date | None:
    if isinstance(valeur, dt.datetime):
        return valeur.date()
    if isinstance(valeur, dt.date):
        return valeur
    try:
        return dt.date.fromisoformat(str(valeur).strip())
    except ValueError:
        return None


def pluriel(nombre: int, mot: str) -> str:
    return f"{nombre} " + " ".join(m + ("s" if nombre > 1 else "") for m in mot.split())


def trouver_projet(depart: Path) -> Path:
    for dossier in (depart, *depart.parents):
        if (dossier / "projet.yaml").is_file():
            return dossier
    raise Introuvable(f"pas de projet.yaml dans {depart} ni au-dessus.")


def charger(texte: str, lieu: str):
    try:
        return yaml.safe_load(texte)
    except yaml.YAMLError as erreur:
        marque = getattr(erreur, "problem_mark", None)
        ou = f"ligne {marque.line + 1} : " if marque else ""
        raise Probleme(f"{lieu} est illisible", [f"{ou}{getattr(erreur, 'problem', None) or erreur}"]) from None


def sources_definies(texte: str) -> set[str]:
    """Les sources définies par une ligne de tableau (première cellule S-…)."""
    return {f"S-{m}" for m in re.findall(r"^\s*\|\s*[`*]*S-(\d{3,})[`*]*\s*\|", texte, re.M)}


def lire_hypotheses(racine: Path) -> dict[str, dict]:
    chemin = racine / HYPOTHESES
    if not chemin.is_file():
        return {}
    donnees = charger(chemin.read_text(encoding="utf-8"), HYPOTHESES)
    return {n: h for n, h in (donnees or {}).items() if isinstance(h, dict)}


def lire_suivi(racine: Path) -> dict[str, Point]:
    """La liste de départ, sans les relevés."""
    chemin = racine / SUIVI
    if not chemin.is_file():
        raise Introuvable(f"{SUIVI} n'existe pas encore : crée-le à partir des études du projet.")
    donnees = charger(chemin.read_text(encoding="utf-8"), SUIVI)
    entrees = donnees.get("points") if isinstance(donnees, dict) else None
    if not isinstance(entrees, list) or not entrees:
        raise Probleme(f"{SUIVI} est à corriger", ["il doit contenir une liste « points: » non vide."])
    registre = racine / REGISTRE
    connues = sources_definies(registre.read_text(encoding="utf-8")) if registre.is_file() else set()
    hypotheses = lire_hypotheses(racine)
    points: dict[str, Point] = {}
    erreurs: list[str] = []
    for rang, entree in enumerate(entrees, 1):
        if not isinstance(entree, dict):
            erreurs.append(f"point n° {rang} : ce n'est pas une fiche « clé: valeur ».")
            continue
        ident = str(entree.get("id", "")).strip()
        lieu = ident or f"point n° {rang}"
        if not ID_POINT.fullmatch(ident):
            erreurs.append(f"{lieu} : identifiant attendu sous la forme V-01.")
        elif ident in points:
            erreurs.append(f"{lieu} : identifiant déjà pris.")
        manquants = [c for c in ("sujet", "type", "question", "constat", "vu_le", "source") if vide(entree.get(c))]
        if manquants:
            erreurs.append(f"{lieu} : champ(s) manquant(s) : {', '.join(manquants)}.")
            continue
        genre = normaliser(entree["type"])
        if genre not in DELAIS:
            erreurs.append(f"{lieu} : type « {entree['type']} » inconnu ({', '.join(DELAIS)}).")
            continue
        vu_le = en_date(entree["vu_le"])
        if vu_le is None:
            erreurs.append(f"{lieu} : date « {entree['vu_le']} » illisible (AAAA-MM-JJ).")
            continue
        sources = [f"S-{m}" for m in ID_SOURCE.findall(str(entree["source"]))]
        if not sources:
            erreurs.append(f"{lieu} : « source » doit citer une source du registre (S-…).")
        erreurs += [f"{lieu} : {s} est absente de {REGISTRE}." for s in sources if s not in connues]
        liees = entree.get("hypotheses") or []
        if not isinstance(liees, list):
            erreurs.append(f"{lieu} : « hypotheses » doit être une liste.")
            liees = []
        erreurs += [f"{lieu} : l'hypothèse {h} n'existe pas dans {HYPOTHESES}." for h in liees if h not in hypotheses]
        priorite, tous_les = entree.get("priorite", 2), entree.get("tous_les", DELAIS[genre])
        if priorite not in (1, 2, 3):
            erreurs.append(f"{lieu} : priorité « {priorite} » inattendue (1, 2 ou 3).")
            continue
        if isinstance(tous_les, bool) or not isinstance(tous_les, int) or tous_les < 1:
            erreurs.append(f"{lieu} : « tous_les » est un nombre de jours.")
            continue
        points[ident] = Point(ident, str(entree["sujet"]), genre, str(entree["question"]), str(entree["constat"]), vu_le,
                              sources, str(entree.get("page") or ""), list(liees), priorite, tous_les,
                              entree.get("actif", True) is not False)
    if erreurs:
        raise Probleme(f"{SUIVI} est à corriger", erreurs)
    return points


def cle_releve(chemin: Path) -> tuple[str, int]:
    trouve = NOM_RELEVE.fullmatch(chemin.name)
    return (trouve[1], int(trouve[2] or 1)) if trouve else ("", 0)


def releves(racine: Path) -> list[Path]:
    dossier = racine / DOSSIER
    return sorted((p for p in dossier.glob("*.md") if NOM_RELEVE.fullmatch(p.name)), key=cle_releve)


def lire_releve(chemin: Path) -> tuple[list[dict], list[dict]]:
    bloc = BLOC_YAML.search(chemin.read_text(encoding="utf-8"))
    if not bloc:
        raise Probleme(f"{chemin.name} est à corriger", ["il n'a pas de bloc ```yaml avec les points vérifiés."])
    donnees = charger(bloc[1], f"le bloc yaml de {chemin.name}") or {}
    points, nouveautes = donnees.get("points") or [], donnees.get("nouveautes") or []
    if not all(isinstance(liste, list) and all(isinstance(e, dict) for e in liste) for liste in (points, nouveautes)):
        raise Probleme(f"{chemin.name} est à corriger", ["« points » et « nouveautes » doivent être des listes de fiches."])
    return points, nouveautes


def etat(racine: Path, avant: Path | None = None) -> dict[str, Point]:
    """L'état connu de chaque point, avec les relevés antérieurs à `avant` (tous par défaut)."""
    points = lire_suivi(racine)
    for chemin in releves(racine):
        if avant is not None and cle_releve(chemin) >= cle_releve(avant):
            break
        date = dt.date.fromisoformat(cle_releve(chemin)[0])
        for entree in lire_releve(chemin)[0]:
            point, statut = points.get(str(entree.get("id"))), normaliser(entree.get("statut"))
            if point is None or date < point.vu_le:
                continue
            if statut == "non verifie":
                point.echecs += 1
            if statut not in VERIFIES:
                continue
            point.vu_le, point.echecs = date, 0
            if statut != "inchange":
                point.constat = str(entree.get("constat"))
                point.sources += [s for s in (f"S-{m}" for m in ID_SOURCE.findall(str(entree.get("source")))) if s not in point.sources]
            if not vide(entree.get("page")):
                point.page = str(entree["page"])
    return points


def prochaine_centaine(racine: Path) -> tuple[int, int]:
    textes = [racine / REGISTRE, *(racine / DOSSIER).glob("*.md")]
    # Seules les lignes de tableau comptent : l'en-tête d'un relevé nomme sa plage entière.
    numeros = [int(s[2:]) for p in textes if p.is_file() for s in sources_definies(p.read_text(encoding="utf-8"))]
    debut = (max(numeros, default=0) // 100 + 1) * 100
    return debut, debut + 99


def nom_libre(racine: Path, date: dt.date) -> Path:
    numero = 1
    while True:
        suffixe = "" if numero == 1 else f"-{numero}"
        chemin = racine / DOSSIER / f"{date}-releve{suffixe}.md"
        if not chemin.exists():
            return chemin
        numero += 1


def squelette(nom: str, date: dt.date, choisis: list[Point], plage: tuple[int, int]) -> str:
    fiches = [{
        "id": p.id, "sujet": p.sujet, "question": p.question, "constat_connu": p.constat, "connu_le": str(p.vu_le),
        "statut": A_REMPLIR, "constat": "", "extrait": "", "page": p.page, "lecture": "", "source": "", "raison": "",
    } for p in choisis]
    corps = yaml.safe_dump({"points": fiches, "nouveautes": []}, allow_unicode=True, sort_keys=False, width=1000)
    corps = corps.replace("\n- id:", "\n\n- id:")
    return (f"# Relevé de veille · {nom}\n\n> Relevé du {date} · Sources nouvelles : `S-{plage[0]}` à `S-{plage[1]}`\n\n"
            f"```yaml\n{corps}```\n\n## Sources\n\n"
            "| ID | Titre | Lien | Publiée le | Consultée le | Fiabilité | Utilisée pour |\n|---|---|---|---|---|---|---|\n")


def preparer(racine: Path, args: argparse.Namespace) -> int:
    date = en_date(args.date) if args.date else dt.date.today()
    if date is None:
        raise Probleme("Date illisible", [f"« {args.date} » : écris-la AAAA-MM-JJ."])
    points = etat(racine)
    actifs = [p for p in points.values() if p.actif]
    if args.points:
        voulus = [i.strip() for i in args.points.split(",") if i.strip()]
        inconnus = [i for i in voulus if i not in points]
        if inconnus:
            raise Probleme("Points inconnus", [f"{i} n'est pas dans {SUIVI}." for i in inconnus])
        dus = [points[i] for i in dict.fromkeys(voulus)]
    else:
        dus = [p for p in actifs if args.tout or p.echeance() <= date]
        dus.sort(key=lambda p: (p.priorite, p.echeance(), p.id))
    print(f"{pluriel(len(actifs), 'point')} suivi{'s' if len(actifs) > 1 else ''}, {len(dus)} à revérifier le {date}.")
    if not dus:
        if actifs:
            prochain = min(actifs, key=lambda p: p.echeance())
            print(f"Rien à faire : le prochain est {prochain.id} ({prochain.sujet}), à partir du {prochain.echeance()}.")
        return 0
    choisis, reste = dus[: args.max], dus[args.max:]
    print("\n| Point | Sujet | Vérifié le | Priorité |\n|---|---|---|---|")
    for p in choisis:
        rate = f" ({pluriel(p.echecs, 'échec')} depuis)" if p.echecs else ""
        print(f"| {p.id} | {p.sujet} | {p.vu_le}{rate} | {p.priorite} |")
    if reste:
        print(f"\nLaissés pour la prochaine passe ({len(reste)}) : {', '.join(p.id for p in reste)}.")
    chemin, plage = nom_libre(racine, date), prochaine_centaine(racine)
    if args.simulation:
        print("\nSimulation : rien n'a été écrit.")
        return 0
    fiche = charger((racine / "projet.yaml").read_text(encoding="utf-8"), "projet.yaml") or {}
    chemin.write_text(squelette(str(fiche.get("nom", racine.name)), date, choisis, plage), encoding="utf-8")
    print(f"\nRelevé à remplir : {chemin}")
    print(f"Rapport à écrire ensuite : {chemin.with_name(chemin.name.replace('-releve', ''))}")
    print(f"Identifiants pour les nouvelles sources : S-{plage[0]} à S-{plage[1]}")
    return 0


def controler_releve(entrees: list[dict], nouveautes: list[dict], avant: dict[str, Point], connues: set[str]) -> list[str]:
    erreurs: list[str] = []
    vus: set[str] = set()

    def source_valable(lieu: str, entree: dict, anciennes: list[str]) -> None:
        citees = [f"S-{m}" for m in ID_SOURCE.findall(str(entree.get("source") or ""))]
        if not citees:
            erreurs.append(f"{lieu} : il faut une source (S-…).")
        for ident in citees:
            if ident not in connues:
                erreurs.append(f"{lieu} : {ident} n'est définie ni dans les sources du relevé ni dans {REGISTRE}.")
        if citees and all(ident in anciennes for ident in citees):
            erreurs.append(f"{lieu} : {citees[0]} est l'ancienne source, qui disait autre chose : "
                           "donne un nouvel identifiant à ce qui vient d'être lu.")

    for entree in entrees:
        ident = str(entree.get("id"))
        if ident not in avant:
            erreurs.append(f"{ident} : ce point n'est pas dans {SUIVI}.")
            continue
        if ident in vus:
            erreurs.append(f"{ident} : figure deux fois.")
            continue
        vus.add(ident)
        statut = normaliser(entree.get("statut"))
        if statut not in STATUTS:
            erreurs.append(f"{ident} : statut « {entree.get('statut')} » (attendu : inchangé, changé, corrigé ou non vérifié).")
            continue
        if statut == "non verifie":
            if vide(entree.get("raison")):
                erreurs.append(f"{ident} : dis dans « raison » pourquoi le point n'a pas pu être vérifié.")
            continue
        manquants = [c for c in ("page", "extrait") if vide(entree.get(c))]
        if manquants:
            erreurs.append(f"{ident} : « {statut_lisible(statut)} » sans preuve, il manque : {', '.join(manquants)}. "
                           "Sinon, le statut est « non vérifié ».")
        if normaliser(entree.get("lecture")) not in LECTURES:
            erreurs.append(f"{ident} : « lecture » vaut « page » (page lue) ou « extrait » (résultat de recherche seulement).")
        if statut == "inchange":
            continue
        if vide(entree.get("constat")):
            erreurs.append(f"{ident} : il manque le nouveau constat.")
        elif normaliser(entree["constat"]) == normaliser(avant[ident].constat):
            erreurs.append(f"{ident} : le constat est le même qu'avant, le statut est donc « inchangé ».")
        source_valable(ident, entree, avant[ident].sources)
        if statut == "corrige" and vide(entree.get("raison")):
            erreurs.append(f"{ident} : dis dans « raison » en quoi l'ancien constat était faux.")
    for rang, entree in enumerate(nouveautes, 1):
        lieu = f"nouveauté n° {rang}"
        manquants = [c for c in ("sujet", "type", "constat", "page", "extrait") if vide(entree.get(c))]
        if manquants:
            erreurs.append(f"{lieu} : champ(s) manquant(s) : {', '.join(manquants)}.")
        if not vide(entree.get("type")) and normaliser(entree["type"]) not in DELAIS:
            erreurs.append(f"{lieu} : type « {entree['type']} » inconnu ({', '.join(DELAIS)}).")
        if normaliser(entree.get("lecture")) not in LECTURES:
            erreurs.append(f"{lieu} : « lecture » vaut « page » ou « extrait ».")
        source_valable(lieu, entree, [])
    return erreurs


def statut_lisible(statut: str) -> str:
    return {"inchange": "inchangé", "change": "changé", "corrige": "corrigé"}.get(statut, "non vérifié")


def documents_touches(racine: Path, sources: list[str]) -> list[str]:
    """Les lignes qui citent ces sources, hors registre, veille et revues (qui sont datées)."""
    if not sources:
        return []
    motif = re.compile(r"\b(" + "|".join(map(re.escape, sources)) + r")\b")
    lieux = []
    for nom in ("business", "etudes", "livrables"):
        for fichier in sorted((racine / nom).rglob("*.md")):
            relatif = fichier.relative_to(racine).as_posix()
            if relatif == REGISTRE or relatif.startswith((f"{DOSSIER}/", "etudes/revues/")):
                continue
            lignes = [str(n) for n, ligne in enumerate(fichier.read_text(encoding="utf-8").splitlines(), 1)
                      if motif.search(ligne) and not re.match(r"\s*\|\s*[`*]*S-\d{3,}[`*]*\s*\|", ligne)]
            if lignes:
                suite = f" et {len(lignes) - 5} autres" if len(lignes) > 5 else ""
                lieux.append(f"{relatif} (ligne{'s' if len(lignes) > 1 else ''} {', '.join(lignes[:5])}{suite})")
    return lieux


def hypotheses_touchees(point: Point, hypotheses: dict[str, dict]) -> list[str]:
    lignes = []
    for nom, hypothese in hypotheses.items():
        cite = any(f"S-{m}" in point.sources for m in ID_SOURCE.findall(str(hypothese.get("source"))))
        if nom in point.hypotheses or cite:
            decide = ", choix du fondateur" if normaliser(hypothese.get("statut")) == "decide" else ""
            lignes.append(f"`{nom}` = {hypothese.get('valeur')} ({hypothese.get('statut')}{decide})")
    return lignes


def bilan(racine: Path, args: argparse.Namespace) -> int:
    chemin = Path(args.releve).expanduser()
    if not chemin.is_absolute():
        chemin = chemin if chemin.is_file() else racine / chemin
    if not chemin.is_file():
        raise Introuvable(f"{args.releve} est introuvable.")
    chemin = chemin.resolve()
    if chemin.parent != racine / DOSSIER or not NOM_RELEVE.fullmatch(chemin.name):
        raise Probleme("Ce fichier n'est pas un relevé", [f"attendu : {DOSSIER}/AAAA-MM-JJ-releve.md."])
    avant = etat(racine, chemin)
    entrees, nouveautes = lire_releve(chemin)
    registre = racine / REGISTRE
    connues = sources_definies(chemin.read_text(encoding="utf-8"))
    connues |= sources_definies(registre.read_text(encoding="utf-8")) if registre.is_file() else set()
    erreurs = controler_releve(entrees, nouveautes, avant, connues)
    if erreurs:
        raise Probleme(f"{chemin.name} est à corriger", erreurs)

    date = dt.date.fromisoformat(cle_releve(chemin)[0])
    par_statut: dict[str, list[dict]] = {s: [] for s in STATUTS}
    for entree in entrees:
        par_statut[normaliser(entree["statut"])].append(entree)
    hypotheses = lire_hypotheses(racine)
    verifies = len(entrees) - len(par_statut["non verifie"])
    print(f"Relevé du {date} : {verifies} sur {pluriel(len(entrees), 'point')} vérifiés · {len(par_statut['change'])} changé(s), "
          f"{len(par_statut['corrige'])} corrigé(s), {len(par_statut['inchange'])} inchangé(s), "
          f"{len(par_statut['non verifie'])} non vérifié(s) · {len(nouveautes)} nouveauté(s)")
    for statut, titre in (("change", "Changé"), ("corrige", "Corrigé : l'étude se trompait, rien n'a bougé sur le marché")):
        if par_statut[statut]:
            print(f"\n## {titre}")
        for entree in par_statut[statut]:
            point = avant[str(entree["id"])]
            print(f"\n### {point.id} · {point.sujet}")
            print(f"- Avant ({point.vu_le}, {', '.join(point.sources)}) : {point.constat}")
            print(f"- Maintenant ({entree['source']}) : {entree['constat']}")
            print(f"- Preuve : « {entree['extrait']} » ({entree['page']})")
            if statut == "corrige":
                print(f"- Raison : {entree['raison']}")
            if normaliser(entree["lecture"]) == "extrait":
                print("- À confirmer : la page n'a pas été lue, seulement un extrait de recherche.")
            touchees, lieux = hypotheses_touchees(point, hypotheses), documents_touches(racine, point.sources)
            print(f"- Hypothèses concernées : {', '.join(touchees) or 'aucune'}")
            print(f"- Documents qui citent l'ancienne source : {' ; '.join(lieux) or 'aucun'}")
    if nouveautes:
        print("\n## Nouveautés")
        for entree in nouveautes:
            doute = " À confirmer : extrait de recherche seulement." if normaliser(entree["lecture"]) == "extrait" else ""
            print(f"- {entree['sujet']} ({entree['type']}, {entree['source']}) : {entree['constat']}{doute}")
    if par_statut["non verifie"]:
        print("\n## Non vérifié : on ne sait pas si ça a changé")
        for entree in par_statut["non verifie"]:
            point = avant[str(entree["id"])]
            total = f", {point.echecs + 1} échecs d'affilée" if point.echecs else ""
            print(f"- {point.id} · {point.sujet} : {entree['raison']} (dernière vérification : {point.vu_le}{total})")
    if par_statut["inchange"]:
        print("\n## Inchangé")
        for entree in par_statut["inchange"]:
            doute = " (vu dans un extrait de recherche seulement)" if normaliser(entree["lecture"]) == "extrait" else ""
            reserve = "" if vide(entree.get("raison")) else f" · réserve : {entree['raison']}"
            print(f"- {entree['id']} · {avant[str(entree['id'])].sujet}{doute}{reserve}")
    traites = {str(e["id"]) for e in entrees}
    retard = [p.id for p in avant.values() if p.actif and p.id not in traites and p.echeance() <= date]
    if retard:
        print(f"\nPas regardés cette fois, alors qu'ils sont à revérifier : {', '.join(retard)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Prépare et contrôle une passe de veille.")
    parser.add_argument("--dossier", default=".", help="dossier du projet, ou l'un de ses sous-dossiers (par défaut : le dossier courant)")
    actions = parser.add_subparsers(dest="action", required=True)
    p = actions.add_parser("preparer", help="choisit les points à revérifier et crée le relevé du jour")
    p.add_argument("--date", help="date de la passe (par défaut : aujourd'hui)")
    p.add_argument("--max", type=int, default=10, help="nombre de points par passe (par défaut : 10)")
    choix = p.add_mutually_exclusive_group()
    choix.add_argument("--tout", action="store_true", help="revérifie aussi les points vus récemment")
    choix.add_argument("--points", help="seulement ces points, par exemple V-01,V-03")
    p.add_argument("--simulation", action="store_true", help="montre le choix sans créer le relevé")
    b = actions.add_parser("bilan", help="contrôle un relevé rempli et cherche ce que les changements touchent")
    b.add_argument("releve")
    args = parser.parse_args(argv)
    try:
        racine = trouver_projet(Path(args.dossier).expanduser().resolve())
        return preparer(racine, args) if args.action == "preparer" else bilan(racine, args)
    except Introuvable as erreur:
        print(f"Erreur : {erreur}")
        return 2
    except Probleme as erreur:
        print(f"{erreur.titre} ({pluriel(len(erreur.lignes), 'problème')}) :")
        for ligne in erreur.lignes:
            print(f"- {ligne}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
