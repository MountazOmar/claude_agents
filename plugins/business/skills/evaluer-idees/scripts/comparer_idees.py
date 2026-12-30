#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6"]
# ///
"""Compare des idées de SaaS : ce qu'elles peuvent rapporter avec les moyens du fondateur, et leur note.

Lit dans le dossier des idées :
- idees.yaml : les moyens du fondateur, puis les chiffres et les notes de chaque idée ;
- fiches/<idée>.md : les sources (S-…) citées dans idees.yaml, définies dans le tableau de chaque fiche ;
- cartes/<domaine>/ : les sources de la demande et de l'offre, quand une idée vient d'une carte.
Quand une idée ne donne pas un taux de vente, le script prend le repère de references/reperes.md.

Il calcule mois par mois les clients et le revenu que le temps du fondateur permet, en déduit la note
« objectif », additionne les notes et classe les idées. Il écrit le résultat dans comparaison.md, entre
les deux lignes « <!-- classement … --> » et « <!-- fin du classement --> », sans toucher au reste.

Codes de sortie : 0 si tout va bien, 1 s'il y a quelque chose à corriger (rien n'est écrit),
2 si le dossier n'a pas d'idees.yaml.

Usage : uv run comparer_idees.py [--dossier <dossier des idées>] [--simulation]
        uv run comparer_idees.py [--dossier <dossier des idées>] --seuils
"""

from __future__ import annotations

import argparse
import math
import re
import sys
import unicodedata
from dataclasses import dataclass, replace
from pathlib import Path

import yaml

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL.parent / "modele-financier/scripts"))
sys.path.insert(0, str(SKILL.parent / "etude-marche/scripts"))
import modele_financier as mf  # noqa: E402  (mise en forme des nombres et des tableaux)
import reporter_sources as rs  # noqa: E402  (lecture des tableaux de sources)

IDEES = "idees.yaml"
FICHES = "fiches"
CARTES = "cartes"
COMPARAISON = "comparaison.md"
REPERES = SKILL / "references/reperes.md"

SEMAINES_PAR_MOIS = 52 / 12
CRITERES = {  # nom dans idees.yaml : (titre, poids)
    "probleme": ("Problème", 2),
    "paiement": ("Paiement", 2),
    "acces": ("Accès", 2),
    "objectif": ("Objectif", 2),  # calculé par le script
    "place": ("Place", 1),
    "realisation": ("Réalisation", 1),
}
MAXIMUM = 3 * sum(poids for _, poids in CRITERES.values())
IMPRECISION = 2  # les repères sont justes à un facteur deux près
# Sous un quart de l'objectif, une idée n'en atteindrait pas la moitié, même si tout allait deux fois mieux que prévu.
PART_MINIMALE = 0.5 / IMPRECISION
DEMI_POINTS = 6  # la note « objectif » va de 0 à 3 par demi-points

MOYENS_REQUIS = ("heures_par_semaine", "revenu_mensuel_vise", "delai_revenu_vise_mois")
CHIFFRES_REQUIS = ("prix_mensuel", "taille_segment_depart", "heures_premiere_version")
CHIFFRES_REPERES = ("heures_par_nouveau_client", "part_du_segment_par_an", "churn_mensuel")
PROPORTIONS = ("part_temps_vente", "part_du_segment_par_an", "churn_mensuel")
CLES_IDEE = ("nom", "client", "offre", "vente", "chiffres", "notes")
DEVISES_PROCHES_DE_L_EURO = ("EUR", "USD", "GBP", "CHF")
SYMBOLES = {"EUR": "€", "USD": "$", "GBP": "£"}
RENVERSEMENTS_MONTRES = 4
DUREE_MAXIMALE = 120  # mois
HEURES_MAXIMALES = 60  # par semaine

ID_IDEE = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
ID_CITE = re.compile(r"\bS-\d{3,}\b")
FONDATEUR = re.compile(r"\bfondat(eur|rice)s?\b", re.IGNORECASE)
BLOC_YAML = re.compile(r"^```yaml\n(.*?)^```", re.MULTILINE | re.DOTALL)
CLASSEMENT = re.compile(r"(<!--\s*classement\b[^>]*-->)(.*?)(<!--\s*fin du classement\s*-->)", re.DOTALL)
LIGNES_CLASSEMENT = ("<!-- classement : rempli par comparer_idees.py -->", "<!-- fin du classement -->")


# ---------------------------------------------------------------------------
# Lecture
# ---------------------------------------------------------------------------

@dataclass
class Chiffre:
    valeur: float
    estime: bool


@dataclass
class Note:
    note: int
    confiance: str
    raison: str


@dataclass
class Moyens:
    heures: float
    objectif: float
    mois: int
    part_vente: float
    devise: str
    un_euro: float


@dataclass
class Vente:
    nom: str
    contacts: str
    contacts_par_client: float
    heures: float  # par nouveau client
    part_par_an: float  # part des prospects du segment qu'on peut signer en un an


@dataclass
class Reperes:
    part_vente: float
    heures_version: float
    ventes: dict[str, Vente]
    churn: list[tuple[float, float]]  # (prix maximal en euros, part des clients perdus par mois)

    def churn_pour(self, prix_en_euros: float) -> float:
        return next(churn for prix_maximal, churn in self.churn if prix_en_euros <= prix_maximal)


@dataclass
class Idee:
    ident: str
    nom: str
    vente: Vente
    prix: Chiffre
    prospects: float
    heures_version: float
    heures_client: float
    part_par_an: float
    churn: float
    notes: dict[str, Note]


def sans_accents(texte: object) -> str:
    return unicodedata.normalize("NFKD", str(texte)).encode("ascii", "ignore").decode().strip().lower()


def est_nombre(valeur: object) -> bool:
    return isinstance(valeur, (int, float)) and not isinstance(valeur, bool) and math.isfinite(valeur)


def lire_chiffre(brut: object, nom: str, lieu: str, problemes: list[str]) -> Chiffre | None:
    """Un chiffre s'écrit {valeur, statut, source}. Son statut est « décidé » par défaut pour les moyens."""
    lieu = f"{lieu} · {nom}"
    if not isinstance(brut, dict) or "valeur" not in brut:
        problemes.append(f"{lieu} : écris {{valeur: …, statut: …, source: …}}.")
        return None
    if inconnues := set(brut) - {"valeur", "statut", "source"}:
        problemes.append(f"{lieu} : clé inconnue « {', '.join(sorted(map(str, inconnues)))} ».")
    valeur = brut["valeur"]
    if not est_nombre(valeur) or valeur <= 0:
        problemes.append(f"{lieu} : la valeur doit être un nombre positif, sans unité ni guillemets.")
        return None
    if nom in PROPORTIONS and valeur > 1:
        problemes.append(f"{lieu} : écris une proportion entre 0 et 1, par exemple 0.05 pour 5 %.")
        return None
    source = str(brut.get("source") or "").strip()
    statut = sans_accents(brut.get("statut", ""))
    if statut not in ("source", "estime", "decide"):
        problemes.append(f"{lieu} : le statut est sourcé, estimé ou décidé.")
    if not source:
        problemes.append(f"{lieu} : dis d'où vient ce chiffre dans « source ».")
    elif statut == "source" and not ID_CITE.search(source):
        problemes.append(f"{lieu} : un chiffre sourcé cite sa source (S-…). Sinon, il est estimé.")
    return Chiffre(float(valeur), statut == "estime")


def lire_note(brut: object, lieu: str, problemes: list[str]) -> Note | None:
    if not isinstance(brut, dict) or not {"note", "confiance", "raison"} <= set(brut):
        problemes.append(f"{lieu} : écris {{note: …, confiance: …, raison: …}}.")
        return None
    note, confiance, raison = brut["note"], sans_accents(brut["confiance"]), str(brut["raison"] or "").strip()
    if isinstance(note, bool) or note not in (0, 1, 2, 3):
        problemes.append(f"{lieu} : la note est 0, 1, 2 ou 3.")
        return None
    if confiance not in ("faible", "moyenne", "forte"):
        problemes.append(f"{lieu} : la confiance est faible, moyenne ou forte.")
    if not raison:
        problemes.append(f"{lieu} : donne la raison de la note.")
    elif (note in (0, 3) or confiance == "forte") and not (ID_CITE.search(raison) or FONDATEUR.search(raison)):
        ce_qui_se_prouve = f"une note de {note}" if note in (0, 3) else "une confiance forte"
        problemes.append(f"{lieu} : {ce_qui_se_prouve} se prouve. Cite dans la raison une source (S-…) ou ce "
                         "qu'a dit le fondateur (« fondateur : … »). Sans preuve, c'est une note de 1 ou de 2, "
                         "avec une confiance faible ou moyenne.")
    return Note(note, confiance, raison)


def lire_reperes() -> Reperes:
    donnees = yaml.safe_load(BLOC_YAML.search(REPERES.read_text(encoding="utf-8")).group(1))
    moyens = donnees["moyens"]
    return Reperes(
        part_vente=moyens["part_temps_vente"]["valeur"],
        heures_version=moyens["heures_premiere_version"]["valeur"],
        ventes={ident: Vente(v["nom"], v["contacts"], v["contacts_par_client"]["valeur"],
                             v["heures_par_nouveau_client"]["valeur"], v["part_du_segment_par_an"]["valeur"])
                for ident, v in donnees["vente"].items()},
        churn=[(bande.get("jusqu_a", math.inf), bande["valeur"]) for bande in donnees["churn_mensuel"]],
    )


def lire_moyens(donnees: dict, reperes: Reperes, problemes: list[str]) -> Moyens | None:
    fondateur = donnees.get("fondateur")
    if not isinstance(fondateur, dict):
        problemes.append("fondateur : cette section manque. Elle donne au moins " + ", ".join(MOYENS_REQUIS) + ".")
        return None
    chiffres: dict[str, Chiffre | None] = {}
    for nom, brut in fondateur.items():
        if nom in (*MOYENS_REQUIS, "part_temps_vente", "budget_depart"):
            if isinstance(brut, dict):
                brut = {"statut": "décidé", **brut}
            chiffres[nom] = lire_chiffre(brut, nom, "fondateur", problemes)
        elif isinstance(brut, dict) and "valeur" in brut:
            problemes.append(f"fondateur · {nom} : ce chiffre n'est pas connu. Attendus : {', '.join(MOYENS_REQUIS)}, "
                             "part_temps_vente et budget_depart. Le reste s'écrit en texte.")
    for nom in MOYENS_REQUIS:
        if nom not in fondateur:
            problemes.append(f"fondateur · {nom} : ce chiffre manque.")
    mois = chiffres.get("delai_revenu_vise_mois")
    if mois and not (mois.valeur == int(mois.valeur) and mois.valeur <= DUREE_MAXIMALE):
        problemes.append(f"fondateur · delai_revenu_vise_mois : un nombre entier de mois, {DUREE_MAXIMALE} au plus.")
    devise = str(donnees.get("devise") or "EUR").strip().upper()
    un_euro = 1.0
    if devise not in DEVISES_PROCHES_DE_L_EURO:
        taux = lire_chiffre(donnees.get("un_euro_vaut"), "un_euro_vaut", "idees.yaml", problemes)
        un_euro = taux.valeur if taux else 1.0
    if any(chiffres.get(nom) is None for nom in MOYENS_REQUIS):
        return None
    part = chiffres.get("part_temps_vente")
    return Moyens(chiffres["heures_par_semaine"].valeur, chiffres["revenu_mensuel_vise"].valeur, int(mois.valeur),
                  part.valeur if part else reperes.part_vente, devise, un_euro)


def lire_idee(ident: str, brut: object, moyens: Moyens | None, reperes: Reperes, problemes: list[str]) -> Idee | None:
    avant = len(problemes)
    if not ID_IDEE.fullmatch(ident):
        problemes.append(f"idees · {ident} : l'identifiant s'écrit en minuscules sans accents, avec des tirets. "
                         "Il donne son nom à la fiche.")
    if not isinstance(brut, dict):
        problemes.append(f"idees · {ident} : décris l'idée avec les clés {', '.join(CLES_IDEE)}.")
        return None
    if inconnues := set(brut) - set(CLES_IDEE):
        problemes.append(f"{ident} : clé inconnue « {', '.join(sorted(map(str, inconnues)))} ». "
                         f"Attendues : {', '.join(CLES_IDEE)}.")
    nom = str(brut.get("nom") or "").strip()
    if not nom:
        problemes.append(f"{ident} : il manque son « nom ».")
    vente = reperes.ventes.get(str(brut.get("vente")))
    if vente is None:
        problemes.append(f"{ident} · vente : choisis {', '.join(reperes.ventes)}.")

    bruts = brut.get("chiffres") if isinstance(brut.get("chiffres"), dict) else {}
    chiffres: dict[str, Chiffre | None] = {}
    for cle, valeur in bruts.items():
        if cle in (*CHIFFRES_REQUIS, *CHIFFRES_REPERES):
            chiffres[cle] = lire_chiffre(valeur, cle, ident, problemes)
        else:
            problemes.append(f"{ident} · {cle} : ce chiffre n'est pas connu. "
                             f"Attendus : {', '.join((*CHIFFRES_REQUIS, *CHIFFRES_REPERES))}.")
    for cle in CHIFFRES_REQUIS:
        if cle not in bruts:
            problemes.append(f"{ident} · {cle} : ce chiffre manque.")

    brutes = brut.get("notes") if isinstance(brut.get("notes"), dict) else {}
    notes: dict[str, Note] = {}
    for critere in CRITERES:
        if critere == "objectif":
            continue
        if critere not in brutes:
            problemes.append(f"{ident} · {critere} : cette note manque.")
        elif note := lire_note(brutes[critere], f"{ident} · {critere}", problemes):
            notes[critere] = note
    for critere in brutes:
        if critere == "objectif":
            problemes.append(f"{ident} · objectif : retire cette note, le script la calcule.")
        elif critere not in CRITERES:
            problemes.append(f"{ident} · {critere} : critère inconnu. Attendus : "
                             f"{', '.join(c for c in CRITERES if c != 'objectif')}.")
    if len(problemes) > avant or moyens is None:
        return None

    def ou_repere(cle: str, repere: float) -> float:
        return chiffres[cle].valeur if cle in chiffres else repere

    prix = chiffres["prix_mensuel"]
    return Idee(ident, nom, vente, prix, chiffres["taille_segment_depart"].valeur,
                chiffres["heures_premiere_version"].valeur,
                ou_repere("heures_par_nouveau_client", vente.heures), ou_repere("part_du_segment_par_an", vente.part_par_an),
                ou_repere("churn_mensuel", reperes.churn_pour(prix.valeur / moyens.un_euro)), notes)


def controler_sources(dossier: Path, texte: str, idents: list[str], problemes: list[str]) -> None:
    """Chaque S-… cité dans idees.yaml est défini dans une fiche, une carte ou les repères, une seule fois."""
    connues = {ident: (cellules, REPERES.name)
               for _, ident, cellules in rs.definitions(REPERES.read_text(encoding="utf-8"))}
    for chemin in sorted([*dossier.glob(f"{CARTES}/*/demande*.md"), *dossier.glob(f"{CARTES}/*/offre*.md")]):
        for _, source, cellules in rs.definitions(chemin.read_text(encoding="utf-8")):
            connues.setdefault(source, (cellules, chemin.relative_to(dossier).as_posix()))
    for ident in idents:
        fiche = dossier / FICHES / f"{ident}.md"
        lieu = f"{FICHES}/{ident}.md"
        if not fiche.is_file():
            problemes.append(f"{lieu} est introuvable : chaque idée comparée a sa fiche.")
            continue
        for numero, source, cellules in rs.definitions(fiche.read_text(encoding="utf-8")):
            if len(cellules) != rs.COLONNES:
                problemes.append(f"{lieu}:{numero} · {source} : {len(cellules)} colonnes au lieu de {rs.COLONNES}.")
            elif source in connues and not rs.meme_source(connues[source][0], cellules):
                problemes.append(f"{lieu}:{numero} · {source} désigne déjà une autre source, dans "
                                 f"{connues[source][1]} : renumérote l'une des deux.")
            else:
                connues.setdefault(source, (cellules, lieu))
    for numero, ligne in enumerate(texte.splitlines(), 1):
        for source in ID_CITE.findall(ligne.split(" #", 1)[0]):
            if source not in connues:
                problemes.append(f"{IDEES}:{numero} · {source} n'est défini dans aucune fiche ni aucune carte.")


# ---------------------------------------------------------------------------
# Calcul
# ---------------------------------------------------------------------------

@dataclass
class Projection:
    clients: float
    part: float  # part de l'objectif atteinte à l'échéance
    premier_client: int | None
    limite: str

    @property
    def note(self) -> float:
        if self.part < PART_MINIMALE - 1e-9:
            return 0
        return min(3.0, math.floor(self.part * DEMI_POINTS + 1e-9) / 2)


def projeter(moyens: Moyens, prix: float, prospects: float, heures_version: float, heures_client: float,
             part_par_an: float, churn: float) -> Projection:
    """Tout le temps va d'abord à la première version, puis une part à la vente. Le rythme des ventes est borné
    par ce temps et par ce que le segment peut donner en un an."""
    heures_par_mois = moyens.heures * SEMAINES_PAR_MOIS
    debut = heures_version / heures_par_mois
    ventes_du_temps = heures_par_mois * moyens.part_vente / heures_client
    ventes_du_segment = prospects * part_par_an / 12
    clients = signes = 0.0
    premier_client = None
    for mois in range(1, moyens.mois + 1):
        nouveaux = min(ventes_du_temps, ventes_du_segment) * min(1.0, max(0.0, mois - debut))
        signes += nouveaux
        clients = clients * (1 - churn) + nouveaux
        if premier_client is None and signes >= 1 - 1e-9:
            premier_client = mois
    if debut >= moyens.mois:
        limite = "la première version"
    elif ventes_du_segment < ventes_du_temps:
        limite = "les prospects"
    else:
        limite = "ton temps"
    return Projection(clients, clients * prix / moyens.objectif, premier_client, limite)


def projeter_idee(moyens: Moyens, idee: Idee) -> Projection:
    return projeter(moyens, idee.prix.valeur, idee.prospects, idee.heures_version, idee.heures_client,
                    idee.part_par_an, idee.churn)


def projeter_prudemment(moyens: Moyens, idee: Idee) -> Projection:
    """La même idée, si chaque client demande deux fois plus de contacts que prévu."""
    return projeter_idee(moyens, replace(idee, heures_client=idee.heures_client * IMPRECISION,
                                         part_par_an=idee.part_par_an / IMPRECISION))


@dataclass
class Resultat:
    idee: Idee
    projection: Projection

    def note(self, critere: str) -> float:
        return self.projection.note if critere == "objectif" else self.idee.notes[critere].note

    def fragile(self, critere: str) -> bool:
        return critere != "objectif" and self.idee.notes[critere].confiance != "forte"

    @property
    def total(self) -> int:
        return round(sum(poids * self.note(critere) for critere, (_, poids) in CRITERES.items()))

    @property
    def zeros(self) -> list[str]:
        return [critere for critere in CRITERES if self.note(critere) == 0]


def classer(moyens: Moyens, idees: list[Idee]) -> tuple[list[Resultat], list[Resultat]]:
    resultats = sorted((Resultat(idee, projeter_idee(moyens, idee)) for idee in idees),
                       key=lambda r: (-r.total, -r.projection.part, r.idee.nom))
    return [r for r in resultats if not r.zeros], [r for r in resultats if r.zeros]


def leviers(moyens: Moyens, resultat: Resultat) -> list[str]:
    """Ce qu'il faudrait changer, une chose à la fois, pour que l'idée atteigne l'objectif."""
    idee, projection = resultat.idee, resultat.projection
    if projection.part >= 1 or projection.clients <= 0:
        return []
    trouves = [f"un prix de {argent_arrondi(moyens.objectif / projection.clients, moyens.devise)} par mois au lieu "
               f"de {argent(idee.prix.valeur, moyens.devise)}"]

    def atteint(essai: Moyens) -> bool:
        return projeter_idee(essai, idee).part >= 1

    heures = next((h for h in range(math.floor(moyens.heures) + 1, HEURES_MAXIMALES + 1)
                   if atteint(replace(moyens, heures=float(h)))), None)
    if heures:
        trouves.append(f"{heures} heures par semaine au lieu de {mf.valeur_courte(moyens.heures)}")
    mois = next((m for m in range(moyens.mois + 1, DUREE_MAXIMALE + 1) if atteint(replace(moyens, mois=m))), None)
    if mois:
        trouves.append(f"{mois} mois au lieu de {moyens.mois}")
    if projection.limite == "les prospects":
        facteur = next((f / 10 for f in range(11, 1001)
                        if projeter_idee(moyens, replace(idee, prospects=idee.prospects * f / 10)).part >= 1), None)
        if facteur:
            trouves.append(f"{ordre(idee.prospects * facteur)} prospects joignables au lieu de {ordre(idee.prospects)}")
    return trouves


def renversements(moyens: Moyens, actives: list[Resultat], eliminees: list[Resultat]) -> list[str]:
    """Ce qui, à soi seul, changerait la première place : une note fragile d'un cran, ou le prix."""
    premiere = actives[0]
    seconde = actives[1] if len(actives) > 1 else None
    ecart = premiere.total - seconde.total if seconde else math.inf
    trouves: list[tuple[tuple, str]] = []  # (ordre d'importance, phrase)

    def ajouter(resultat: Resultat, critere: str, phrase: str) -> None:
        faible = resultat.idee.notes[critere].confiance == "faible"
        trouves.append(((not faible, -CRITERES[critere][1]), f"**{CRITERES[critere][0]}** de « {resultat.idee.nom} » : {phrase}"))

    for critere, (_, poids) in CRITERES.items():
        note = premiere.note(critere)
        if premiere.fragile(critere) and note == 1:
            ajouter(premiere, critere, "si la note tombait de 1 à 0, l'idée serait éliminée.")
        elif premiere.fragile(critere) and poids >= ecart:
            ajouter(premiere, critere, f"si la note baissait de {note} à {note - 1}, « {seconde.idee.nom} » "
                                       f"{'passerait devant' if poids > ecart else 'serait à égalité'}.")
        if seconde and seconde.fragile(critere) and seconde.note(critere) < 3 and poids >= ecart:
            note = seconde.note(critere)
            ajouter(seconde, critere, f"si la note montait de {note} à {note + 1}, elle "
                                      f"{'passerait devant' if poids > ecart else 'serait à égalité'}.")
    for resultat in eliminees:
        critere = resultat.zeros[0]
        if len(resultat.zeros) == 1 and resultat.fragile(critere) and resultat.total + CRITERES[critere][1] >= premiere.total:
            ajouter(resultat, critere, "cette seule note l'élimine. Avec 1, elle aurait "
                                       f"{resultat.total + CRITERES[critere][1]} points sur {MAXIMUM}.")
    lignes = [phrase for _, phrase in sorted(trouves, key=lambda t: t[0])[:RENVERSEMENTS_MONTRES]]

    # Demi-point par demi-point, la première part de l'objectif sous laquelle elle perd sa place ou s'élimine.
    note = premiere.projection.note
    while note > PART_MINIMALE * 3 and CRITERES["objectif"][1] * (premiere.projection.note - note + 0.5) < ecart:
        note -= 0.5
    part = max(note / 3, PART_MINIMALE)
    prix = part * moyens.objectif / premiere.projection.clients
    if prix >= premiere.idee.prix.valeur / IMPRECISION:  # un prix plus éloigné sort de l'imprécision du calcul
        suite = ("l'idée serait éliminée" if part == PART_MINIMALE
                 else f"« {seconde.idee.nom} » passerait devant" if ecart == 0 else "elle ne serait plus seule en tête")
        lignes.append(f"**Prix** de « {premiere.idee.nom} » : en dessous de {argent_arrondi(prix, moyens.devise)} "
                      f"par mois au lieu de {argent(premiere.idee.prix.valeur, moyens.devise)}, {suite}.")
    return lignes


def a_tester_d_abord(premiere: Resultat) -> str:
    """Quand rien ne renverse le classement à soi seul : la note la moins sûre de la première idée."""
    fragiles = sorted((c for c in CRITERES if premiere.fragile(c)),
                      key=lambda c: (premiere.idee.notes[c].confiance != "faible", -CRITERES[c][1]))
    if not fragiles:
        return "Ses notes ont toutes une preuve solide : teste d'abord son prix."
    note = premiere.idee.notes[fragiles[0]]
    return (f"Sa note la moins sûre est {CRITERES[fragiles[0]][0]} ({note.note}, confiance {note.confiance}) : "
            "teste-la d'abord.")


def prix_necessaire(moyens: Moyens, vente: Vente, reperes: Reperes, part: float) -> tuple[float, Projection] | None:
    """Le plus petit prix qui atteint cette part de l'objectif. Les départs dépendent du prix, donc on avance par bande."""
    minimum = 0.0
    for prix_maximal, churn in reperes.churn:
        projection = projeter(moyens, 1.0, math.inf, reperes.heures_version, vente.heures, vente.part_par_an, churn)
        if projection.clients <= 0:
            return None
        prix = max(part * moyens.objectif / projection.clients, minimum)
        if prix <= prix_maximal * moyens.un_euro:
            return prix, projection
        minimum = prix_maximal * moyens.un_euro
    return None


# ---------------------------------------------------------------------------
# Restitution
# ---------------------------------------------------------------------------

def ordre(valeur: float) -> str:
    """Un ordre de grandeur, à deux chiffres : 1 234 devient 1 200, et 87,3 devient 87."""
    if valeur < 1:
        return mf.nombre(valeur, 1)
    return mf.nombre(round(valeur, min(0, 1 - math.floor(math.log10(valeur)))))


def argent(valeur: float, devise: str) -> str:
    return f"{mf.valeur_courte(valeur)} {SYMBOLES.get(devise, devise)}"


def argent_arrondi(valeur: float, devise: str) -> str:
    return f"{ordre(valeur)} {SYMBOLES.get(devise, devise)}"


def pourcent(part: float) -> str:
    return "moins de 1 %" if 0 < part < 0.01 else f"{ordre(part * 100) if part > 0 else 0} %"


def cellule(texte: str) -> str:
    return texte.replace("|", "\\|")


def ecrire_classement(moyens: Moyens, actives: list[Resultat], eliminees: list[Resultat]) -> str:
    tous = [*actives, *eliminees]
    rangs = [*(str(rang) for rang in range(1, len(actives) + 1)), *("éliminée" for _ in eliminees)]
    objectif = argent(moyens.objectif, moyens.devise)
    parties = [
        mf.tableau(["Rang", "Idée", f"Note sur {MAXIMUM}", "Part de l'objectif", "Ce qui limite"],
                   [[rang, cellule(r.idee.nom), str(r.total) if not r.zeros else "—", pourcent(r.projection.part),
                     "rien dans ce calcul" if r.projection.part >= 1 else r.projection.limite]
                    for rang, r in zip(rangs, tous)])]
    if eliminees:
        parties.append("Une note de 0 élimine une idée :\n\n" + "".join(
            f"- **{r.idee.nom}** : " + " ".join(
                f"{CRITERES[c][0]}, " + (f"elle donnerait {pourcent(r.projection.part)} de l'objectif."
                                         if c == "objectif" else r.idee.notes[c].raison.rstrip(".") + ".")
                for c in r.zeros) + "\n" for r in eliminees))
    parties.append(
        f"**Le calcul** part de {mf.valeur_courte(moyens.heures)} heures par semaine, pour {objectif} par mois dans "
        f"{moyens.mois} mois. Ces résultats sont des ordres de grandeur, justes à un facteur deux près, avant coûts, "
        "cotisations et impôts. « ≈ » signale un prix estimé.\n\n"
        + mf.tableau(["Idée", "Vente", "Prix par mois", "Premier client", f"Clients au mois {moyens.mois}",
                      "Clients qu'il faudrait", f"Revenu au mois {moyens.mois}"],
                     [[cellule(r.idee.nom), r.idee.vente.nom,
                       ("≈ " if r.idee.prix.estime else "") + argent(r.idee.prix.valeur, moyens.devise),
                       f"mois {r.projection.premier_client}" if r.projection.premier_client else "aucun",
                       ordre(r.projection.clients), mf.nombre(math.ceil(moyens.objectif / r.idee.prix.valeur)),
                       argent_arrondi(r.projection.clients * r.idee.prix.valeur, moyens.devise)] for r in tous]))
    parties.append(
        "**Les notes** vont de 0 à 3. Les quatre premières comptent double. « Objectif » se calcule : 3 pour tout le "
        "revenu visé, moins en proportion, et 0 sous un quart. « ? » signale une note fragile.\n\n"
        + mf.tableau(["Idée", *(titre for titre, _ in CRITERES.values())],
                     [[cellule(r.idee.nom), *(
                         f"{mf.valeur_courte(r.note(c))}{' ?' if c != 'objectif' and r.idee.notes[c].confiance == 'faible' else ''}"
                         for c in CRITERES)] for r in tous]))
    if not actives:
        parties.append("**Aucune idée ne reste.** Change une idée (client, prix, façon de vendre) ou tes moyens, "
                       "ou cherches-en d'autres.")
        return "\n".join(parties)
    premiere = actives[0]
    nom = f"« {premiere.idee.nom} »"
    if len(actives) > 1 and premiere.total - actives[1].total <= CRITERES["probleme"][1]:
        parties.append(f"**{nom} et « {actives[1].idee.nom} » se valent** : un cran sur une seule note les départage.\n")
    if lignes := renversements(moyens, actives, eliminees):
        parties.append("**Ce qui changerait la première place**, à vérifier d'abord :\n\n"
                       + "".join(f"- {ligne}\n" for ligne in lignes))
    else:
        parties.append(f"**Aucune note ne change à elle seule la première place** de {nom}. "
                       f"{a_tester_d_abord(premiere)}\n")
    prudente = projeter_prudemment(moyens, premiere.idee)
    parties.append(f"**Si les ventes sont deux fois plus difficiles que ces repères**, {nom} donnerait "
                   f"{argent_arrondi(prudente.clients * premiere.idee.prix.valeur, moyens.devise)} par mois, soit "
                   f"{pourcent(prudente.part)} de l'objectif.\n")
    trouves = leviers(moyens, premiere)
    if len(trouves) == 1:
        parties.append(f"**Pour atteindre {objectif} avec {nom}**, il faudrait {trouves[0]}. Plus d'heures ou plus de "
                       "mois n'y suffiraient pas.\n")
    elif trouves:
        parties.append(f"**Pour atteindre {objectif} avec {nom}**, il faudrait l'un de ces changements :\n\n"
                       + "".join(f"- {levier}\n" for levier in trouves))
    return "\n".join(parties)


def ecrire_seuils(moyens: Moyens, reperes: Reperes) -> str:
    lignes = []
    for ident, vente in reperes.ventes.items():
        entier = prix_necessaire(moyens, vente, reperes, 1.0)
        moitie = prix_necessaire(moyens, vente, reperes, 0.5)
        contacts = moyens.heures * SEMAINES_PAR_MOIS * moyens.part_vente / vente.heures * vente.contacts_par_client
        lignes.append([f"{vente.nom} (`{ident}`)", *(
            [ordre(entier[1].clients), argent_arrondi(entier[0], moyens.devise),
             argent_arrondi(moitie[0], moyens.devise)] if entier and moitie else ["aucun", "—", "—"]),
            f"{ordre(contacts)} {vente.contacts}"])
    return (f"Avec {mf.valeur_courte(moyens.heures)} heures par semaine, pour {argent(moyens.objectif, moyens.devise)} "
            f"par mois dans {moyens.mois} mois, et {mf.valeur_courte(reperes.heures_version)} heures pour la première "
            "version :\n\n"
            + mf.tableau(["Façon de vendre", f"Clients au mois {moyens.mois}", "Prix par mois et par client",
                          "Pour la moitié de l'objectif", "Ce que la vente demande par mois"], lignes)
            + "\nOrdres de grandeur, justes à un facteur deux près. Une idée vendue bien moins cher demande plus de "
              "clients que ce temps n'en donne.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Compare des idées de SaaS avec les moyens du fondateur.")
    parser.add_argument("--dossier", default=".", help="dossier des idées (par défaut : le dossier courant)")
    parser.add_argument("--simulation", action="store_true", help="montre le classement sans rien écrire")
    parser.add_argument("--seuils", action="store_true",
                        help="montre seulement le prix qu'exigent les moyens du fondateur, avant d'avoir des idées")
    args = parser.parse_args(argv)

    dossier = Path(args.dossier).expanduser().resolve()
    chemin = dossier / IDEES
    if not chemin.is_file():
        print(f"Erreur : {IDEES} est introuvable dans {dossier}.")
        return 2
    texte = chemin.read_text(encoding="utf-8")
    try:
        donnees = yaml.safe_load(texte) or {}
    except yaml.YAMLError as erreur:
        print(f"Erreur : {IDEES} est illisible. {erreur}")
        return 1
    problemes: list[str] = []
    if not isinstance(donnees, dict):
        donnees = {}
        problemes.append(f"{IDEES} doit donner les moyens du fondateur (« fondateur ») puis les idées (« idees »).")
    reperes = lire_reperes()
    moyens = lire_moyens(donnees, reperes, problemes)

    if args.seuils and not problemes:
        print(ecrire_seuils(moyens, reperes))
        return 0

    idees: list[Idee | None] = []
    if not args.seuils:
        brutes = donnees.get("idees")
        if not isinstance(brutes, dict) or not brutes:
            problemes.append("idees : donne au moins une idée, sous son identifiant.")
            brutes = {}
        idees = [lire_idee(str(ident), brut, moyens, reperes, problemes) for ident, brut in brutes.items()]
        controler_sources(dossier, texte, [str(ident) for ident in brutes], problemes)
    if problemes:
        print(f"À corriger ({len(problemes)}), rien n'a été écrit :")
        for probleme in problemes:
            print(f"- {probleme}")
        return 1

    classement = ecrire_classement(moyens, *classer(moyens, idees))
    print(classement)
    if len(idees) == 1:
        print("Une seule idée : compare-la à une variante, sinon sa note ne dit pas grand-chose.\n")
    if args.simulation:
        print("Simulation : rien n'a été écrit.")
        return 0

    document = dossier / COMPARAISON
    deux_lignes = "\n".join(LIGNES_CLASSEMENT)
    if not document.is_file():
        print(f"{COMPARAISON} n'existe pas encore. Écris-le avec ces deux lignes à l'endroit du classement, puis "
              f"relance-moi :\n{deux_lignes}")
        return 0
    avant = document.read_text(encoding="utf-8")
    if len(CLASSEMENT.findall(avant)) != 1:
        print(f"{COMPARAISON} n'a pas été modifié : il lui faut ces deux lignes, une seule fois, à l'endroit du "
              f"classement :\n{deux_lignes}")
        return 1
    apres = CLASSEMENT.sub(lambda m: f"{m.group(1)}\n\n{classement}\n{m.group(3)}", avant)
    if apres == avant:
        print(f"{COMPARAISON} : le classement était déjà à jour.")
        return 0
    document.write_text(apres, encoding="utf-8")
    print(f"{COMPARAISON} : classement mis à jour. Relis les phrases autour, elles citent peut-être d'anciens chiffres.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
