# Noter des idées et calculer ce qu'elles rapportent

## Le fichier `idees.yaml`

Il contient les moyens du fondateur, puis les chiffres et les notes de chaque idée. Le script le lit, et refuse ce qui manque ou ce qui n'a pas d'origine.

```yaml
devise: EUR                   # une autre devise demande « un_euro_vaut: {valeur: 10.8, statut: sourcé, source: …} »
fondateur:
  heures_par_semaine: {valeur: 6, source: "fondateur, 2026-12-28 : « le samedi »"}
  revenu_mensuel_vise: {valeur: 1000, statut: estimé, source: "à confirmer : le fondateur dit « un complément »"}
  delai_revenu_vise_mois: {valeur: 24, source: "fondateur, 2026-12-28 : « d'ici deux ans »"}
  connait: "le bâtiment, où il a travaillé trois ans ; son frère est plombier"
  sait_faire: "développement web"
  refuse: "démarcher au téléphone, emprunter"

idees:
  devis-artisans:             # donne son nom à la fiche : fiches/devis-artisans.md
    nom: "Relance des devis pour artisans"
    client: "artisans du bâtiment de 1 à 5 personnes, en Loire-Atlantique"
    offre: "relance automatiquement les devis restés sans réponse"
    vente: visite             # visite, distance ou libre-service
    chiffres:
      prix_mensuel: {valeur: 35, statut: estimé, source: "entre les prix publics [S-102] et [S-103], de 29 à 49 €"}
      taille_segment_depart: {valeur: 1800, statut: sourcé, source: "[S-101]"}
      heures_premiere_version: {valeur: 120, statut: estimé, source: "un import, un modèle de message, un envoi programmé"}
    notes:
      probleme: {note: 2, confiance: moyenne, raison: "devis perdus chaque mois, relances faites de mémoire [S-104]"}
      paiement: {note: 3, confiance: moyenne, raison: "paient déjà des logiciels de devis, de 29 à 49 € [S-102]"}
      acces: {note: 3, confiance: forte, raison: "fondateur : son frère est plombier et en connaît une dizaine"}
      place: {note: 1, confiance: moyenne, raison: "deux logiciels de devis ont déjà une relance [S-102] [S-103]"}
      realisation: {note: 2, confiance: moyenne, raison: "récupérer les devis des autres logiciels est la partie difficile"}
```

Pour le fondateur, un chiffre sans statut est « décidé ». Ce que tu proposes à sa place est « estimé », avec « à confirmer » dans la source.

## La façon de vendre

Choisis-la d'abord : elle décide du temps par client et de la taille du segment.
- **Un refus en écarte une.** Sans téléphone, `distance` ne tient plus : le courriel seul demande bien trop de destinataires (`reperes.md`).
- **Les horaires aussi.** Des visites demandent des clients joignables quand le fondateur est libre.
- **Un métier de quelques centaines d'entreprises** se vend en visite ou par recommandation. En libre-service, trop peu de gens verront le site.

Si deux façons restent possibles, prends la même pour les idées qui s'adressent au même genre de client. Si l'autre changeait l'ordre, dis-le dans la comparaison.

## Les chiffres d'une idée

| Nom | Contenu |
|---|---|
| `prix_mensuel` | Ce que paierait un client par mois, d'après les prix publics de produits qui rendent le même service. Un prix par utilisateur ou par an se ramène à un client et à un mois. Un outil qui ne fait qu'une partie d'un logiciel complet se vend moins cher que lui : retiens alors un prix plus bas, et dis-le |
| `taille_segment_depart` | Les clients que le fondateur peut vraiment contacter avec cette façon de vendre : ceux de sa région pour des visites, ceux de son pays et du segment visé à distance. Pas le marché entier |
| `heures_premiere_version` | Le travail avant qu'un client puisse s'en servir et payer. Environ 100 heures pour un outil simple (une liste, un formulaire, une relance), 200 à 300 avec plusieurs rôles ou des paiements, davantage avec une connexion à un autre logiciel |

`heures_par_nouveau_client`, `part_du_segment_par_an` et `churn_mensuel` sont facultatifs : sans eux, le script prend les repères de `reperes.md`. Ne les donne que si l'idée a une raison précise de s'en écarter.

## La grille

Chaque note va de 0 à 3. Les quatre premiers critères comptent double. Un 0 élimine l'idée.

| Critère | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| `probleme` (double) : fait-il mal, et souvent ? | Un confort, ou un besoin qui ne revient pas : personne ne s'abonne pour ça | Une gêne, ou un besoin de quelques fois par an | Il revient au moins chaque mois, et les gens le contournent à la main : tableur, papier, messages | Il revient chaque semaine et coûte un temps ou un argent qu'on peut chiffrer, ou une règle contrôlée l'impose à une date connue |
| `paiement` (double) : paient-ils déjà pour le régler ? | Rien, ni argent ni temps | Un outil gratuit ou généraliste leur suffit | Ils y passent un temps qu'on peut chiffrer, ou paient quelqu'un pour le faire | Ils paient des logiciels pour ça, à des prix publics |
| `acces` (double) : le fondateur peut-il leur parler ? | Aucun moyen qui respecte ses horaires et ses refus | Des inconnus, sans lieu ni liste pour les trouver | Un annuaire, un lieu ou une communauté où les joindre à ses heures | Il en connaît, ou quelqu'un le présente |
| `objectif` (double) : calculé par le script, par demi-points | Moins d'un quart du revenu visé | Un tiers | Deux tiers | Tout le revenu visé |
| `place` : en reste-t-il une ? | Un produit gratuit ou bien installé le fait déjà pour eux | Des concurrents solides, et une différence mince | Un métier, une taille d'entreprise, une langue ou un pays mal servi | Un manque constaté chez tous les produits regardés |
| `realisation` : peut-il le faire seul ? | Il faut un agrément, un accès ou un capital qu'il n'aura pas | Tout dépend d'un tiers ou d'une règle qui peut le bloquer | Faisable, avec une partie difficile | Rien ne bloque, et il sait déjà le faire |

**Une règle que personne ne contrôle ne vaut pas plus de 1** en `probleme` : elle ne fait mal à personne. Cherche qui contrôle et quelles sanctions sont tombées.

**Un 0 ou un 3 se prouve.** Il décide du classement : sa raison cite donc une source d'une fiche (S-…) ou ce qu'a dit le fondateur (« fondateur : … »). Une confiance forte aussi. Sans preuve, la note est 1 ou 2, et la confiance faible.

## Noter sans favoriser personne

1. **Lis toutes les fiches avant la première note.**
2. **Note critère par critère**, pas idée par idée : `probleme` pour toutes, puis `paiement` pour toutes. On compare mieux deux idées sur une seule question.
3. **L'enthousiasme n'est pas une preuve.** Ni celui du fondateur pour sa préférée, ni celui d'un proche qui trouve l'idée géniale. Ce que les gens paient ou font aujourd'hui en est une.
4. **Fixe les notes avant de lancer le script.** Si tu en changes une après avoir vu le classement, dis au fondateur laquelle, et le fait qui t'a fait changer d'avis.
5. **Deux idées vendues de la même façon gardent les mêmes repères**, sauf raison précise.
