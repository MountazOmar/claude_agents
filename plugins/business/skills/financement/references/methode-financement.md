# Méthode du financement

## Sommaire

1. Ce que l'étude doit dire au fondateur
2. Lire le projet
3. Le besoin
4. Réduire ou décaler le besoin
5. Les sources d'argent
6. La recherche sur le web
7. Le plan de financement
8. La dilution, pour une levée de fonds
9. Les hypothèses
10. Le format

## 1. Ce que l'étude doit dire au fondateur

1. **Combien d'argent manque-t-il ?** Ce que le projet consomme avant de s'équilibrer, plus un coussin, moins ce que le fondateur a déjà.
2. **Peut-il en falloir moins, ou plus tard ?** L'argent le moins cher est celui dont on n'a pas besoin.
3. **Où le trouver ?** Les sources accessibles à ce fondateur, dans son pays, à ce stade.
4. **Que coûte chaque source ?** Des intérêts, une part du capital, une garantie personnelle, des heures de dossier.
5. **Que faire, dans quel ordre ?** Et quel signal déclenche l'étape suivante.

**La longueur suit l'enjeu.** Quand le fondateur peut couvrir lui-même ce qui manque, l'étude tient en deux pages, environ 1 200 mots : le calcul du besoin, ce qui le réduit, un tableau des sources avec une ligne par famille, et la recommandation. Elle ne s'allonge que pour un prêt, une aide ou une levée à préparer vraiment.

## 2. Lire le projet

| Fichier | Ce que tu y prends |
|---|---|
| `projet.yaml` | l'ambition (`bootstrap`, `levee`), le stade, le marché |
| `business/contexte.md`, `business/decisions.md` | ce que le fondateur a décidé sur l'argent, son pays de résidence, sa situation |
| `business/hypotheses.yaml` | `budget_depart`, `heures_par_semaine`, les coûts et leur confiance |
| `etudes/finance/synthese.md` et `previsionnel.md` | la trésorerie par scénario, les limites du modèle |
| `etudes/gtm/` | l'offre de lancement, les acomptes prévus, les dépenses du plan |
| `etudes/cadrage.md` | ce qui tient dans le budget, le point d'arrêt |

## 3. Le besoin

**Le calculateur** est le script d'assemblage. Lance-le en une seule commande, sans `cd` :
- `uv run <script> --dossier <projet> --valeurs` liste les hypothèses et les indicateurs de chaque scénario ;
- `uv run <script> --dossier <projet> --calculer "<expression>"` fait un calcul, avec ces noms.

Ne calcule rien de tête. Dans l'étude, donne chaque résultat avec sa formule.

Fais ce calcul pour le scénario de référence (`gtm` s'il existe, sinon `central`) et pour sa version prudente (`gtm_bas` s'il existe, sinon `bas`) :

| Étape | Formule, ici pour le scénario bas |
|---|---|
| 1. Ce que le projet consomme avant le creux | `bas.depense_avant_creux` (trésorerie de départ moins trésorerie la plus basse) |
| 2. Le coussin | `coussin_securite_mois * bas.couts_au_creux` : quelques mois de dépenses en réserve, au pire moment |
| 3. Ce que le modèle ne compte pas | une hypothèse par dépense certaine : voir la partie « Limites » de la synthèse financière |
| 4. Le besoin total | la somme des trois |
| 5. Ce qui manque | `max(0, besoin total - bas.tresorerie_depart)` |

- **Retiens le plus élevé des deux besoins.** Un financement qui ne suffit que si tout se passe comme prévu ne finance pas le projet.
- **Éprouve la version prudente** en deux ou trois cas plus durs, sur ce qui n'a jamais été mesuré : moins de réponses, une première vente plus tard. Le script du modèle financier les calcule sans rien écrire, inutile de copier le projet :

  ```bash
  uv run <script du modèle> --dossier <projet> --essai "reprend = gtm_bas; taux_rdv_telephone = 0.10"
  ```

  `--essai` peut se répéter, et un essai peut en reprendre un autre (`reprend = essai 1`). L'étude donne le changement et le résultat. Ces valeurs d'épreuve n'entrent pas dans les hypothèses.
- **Le coussin** : trois mois quand le fondateur garde un autre revenu, six quand il vit du projet. C'est une hypothèse (`coussin_securite_mois`), à dire comme telle.
- **Une dépense qui dépend d'un choix** (payer un développeur, se verser un salaire) ne s'ajoute pas en silence : présente-la à part, avec le besoin « avec » et « sans ».
- **Le temps du fondateur** ne se finance pas s'il a un autre revenu. S'il compte vivre du projet, demande-toi combien de mois il tient, et propose à `/business:modele-financier` d'ajouter sa rémunération.
- Prends `<scénario>.tresorerie_depart`, déjà dans la devise du modèle, et non `budget_depart`, qui peut être dans une autre.

## 4. Réduire ou décaler le besoin

Avant de chercher de l'argent, regarde ce qui peut attendre ou disparaître. Pour chaque piste, donne le montant et ce qu'elle change :
- **attendre un signal** : le statut, l'expert-comptable, un outil payant, une fois les premiers engagements obtenus ;
- **faire payer plus tôt** : précommande, acompte, abonnement annuel payé d'avance, frais de mise en service ;
- **vendre une prestation à côté** : installation, formation, reprise de données ;
- **réduire la première version** du produit ;
- **remplacer un coût fixe par un coût qui suit les clients.**

## 5. Les sources d'argent

Parcours ces familles, de la moins chère à la plus chère pour le fondateur.

| Famille | Convient quand | Ce qu'elle coûte | À vérifier |
|---|---|---|---|
| Argent des clients : précommandes, acomptes, abonnements annuels | à essayer d'abord : elle prouve aussi l'intérêt | un prix réduit, une promesse à tenir | remboursement si le produit n'est pas livré, statut pour encaisser, TVA |
| Apport du fondateur et de ses proches | le besoin est petit et court | de l'argent qu'il faut pouvoir perdre, des relations | un écrit avec chaque proche : prêt, don ou part |
| Concours, subventions, aides à la création | le projet remplit déjà les critères | des heures de dossier, des mois d'attente, un versement souvent après la dépense | dates, critères, cumul, pays où l'aide s'applique |
| Prêt d'honneur, microcrédit | quelques milliers d'euros, peu d'apport | un remboursement, un engagement personnel | montant, taux, conditions, accompagnement exigé |
| Banque | il y a des revenus ou un apport | des intérêts, une garantie, souvent une caution personnelle | part d'apport demandée, durée |
| Financement participatif | le produit se raconte et une communauté existe | une commission, des semaines de campagne | don, prévente, prêt ou capital |
| Investisseurs : business angels, fonds, accélérateurs | le projet peut devenir grand et le fondateur veut ce rythme | une part du capital, un droit de regard, des mois de recherche | stade, montants habituels, secteur, pays |

Pour chaque famille, donne un verdict :
- **maintenant** ;
- **plus tard**, avec le signal qui la rend utile ;
- **écartée**, avec la raison.

Trois règles pour juger :
- **La proportion.** Compare les heures d'un dossier à `heures_par_semaine` et au montant obtenu. Quarante heures pour quelques centaines d'euros coûtent plus qu'elles ne rapportent.
- **L'ambition.** Avec `ambition: bootstrap`, le fondateur a choisi de se financer lui-même puis par ses revenus. Écarte les investisseurs en une phrase, sans plaider pour une levée. Si le besoin ne tient pas dans ce choix, dis-le : c'est à lui de le rouvrir.
- **Le risque personnel.** Le budget « décidé » est ce que le fondateur accepte de risquer. Ne propose jamais de le dépasser, ni une caution personnelle, sans dire clairement ce qu'il peut perdre.

## 6. La recherche sur le web

Les aides, les prêts et leurs conditions changent chaque année. Une condition citée de mémoire peut faire perdre des semaines au fondateur.

- **Cherche les dispositifs du pays où il réside et où l'entreprise serait créée**, pas seulement du marché visé. Si l'un des deux n'est pas connu, dis-le et traite le plus probable.
- **Dix sources au plus**, les sites officiels d'abord, avec les identifiants de ta plage.
- **Pour chaque dispositif retenu** : l'organisme, le montant, les conditions, la date limite s'il y en a une, et la date de la page. Une page non datée, ou de plus d'un an, est « à vérifier auprès de l'organisme ».
- **Sans source, pas de détail.** Tu peux nommer une famille d'aide ou un organisme connu, mais jamais son montant, son taux ni ses conditions. Si les outils de recherche manquent ou sont refusés, liste les recherches à faire dans « Questions ouvertes ».

## 7. Le plan de financement

Un tableau des besoins et des ressources, par période. C'est ce qu'un banquier lit en premier, et ce qui montre au fondateur s'il manque de l'argent à un moment donné :

| Période | Besoins | Ressources | Solde |
|---|---|---|---|
| Avant le premier client payant | dépenses du modèle, démarches, tests du plan commercial | apport, précommandes | |
| Du premier client à l'équilibre | dépenses non couvertes, coussin | revenus, aide ou prêt | |
| Après l'équilibre | | | |

- Une ressource compte quand elle est acquise ou décidée. Une aide espérée s'écrit à part : le plan doit tenir sans elle.
- Chaque montant est une hypothèse, un indicateur ou une source.

## 8. La dilution, pour une levée de fonds

Seulement si `ambition: levee`, ou si le fondateur le demande.

- **Part vendue** à chaque tour : `montant_leve_1 / (valorisation_avant_1 + montant_leve_1)`.
- **Réserve pour les salariés** (`part_reserve_options`) : créée avant le tour, elle réduit la part des fondateurs seuls.
- **Ce qu'il reste aux fondateurs** après plusieurs tours : le produit des parts conservées à chaque tour.
- Un tableau par tour : fondateurs, réserve, investisseurs. Calcule-le avec le calculateur.
- **Une valorisation se négocie, elle ne se calcule pas.** Présente deux ou trois niveaux, avec leur effet sur la part des fondateurs, sans dire que « le projet vaut » tel montant.
- Les instruments (actions, obligations convertibles, bons de souscription…), le pacte et la fiscalité portent « À faire valider par un professionnel ».

## 9. Les hypothèses

Reprends les noms qui existent. Pour ce qui manque, utilise de préférence ces noms :

| Grandeur | Nom |
|---|---|
| Mois de dépenses en réserve | `coussin_securite_mois` |
| Dépense que le modèle ne compte pas | `cout_<poste>` |
| Montant, taux et durée d'une source | `montant_<source>`, `taux_<source>`, `duree_<source>_mois` |
| Heures de dossier | `heures_dossier_<source>` |
| Tour de table | `montant_leve_1`, `valorisation_avant_1`, `part_reserve_options` |

- N'ajoute que les hypothèses qui changent le montant ou la recommandation.
- Écris chacune avec `statut: estimé`, `confiance: faible`, une justification dans `source`, et `utilise_par: [financement]`. Un montant lu sur une page est `sourcé`, avec son identifiant S-….
- Les hypothèses existantes ne changent pas : tu peux seulement ajouter `financement` à leur `utilise_par`. Une valeur « décidé » est un choix du fondateur.
- Ne touche pas au modèle financier. Si le fondateur retient un prêt ou une aide, `/business:modele-financier` l'y ajoutera, avec ses remboursements.

## 10. Le format

Fichier : `etudes/financement/strategie.md`.

```markdown
# Financement · <nom du projet>

> AAAA-MM-JJ · D'après : <fichiers lus> · Confiance globale : faible | moyenne | forte

## En bref
Cinq lignes au plus : ce qui manque, dans quel scénario, comment le réduire, la source recommandée, la prochaine étape.

## Le besoin
### Ce que le projet consomme
Un tableau par scénario : trésorerie de départ, trésorerie la plus basse, mois, argent consommé.
### Le coussin, et ce que le modèle ne compte pas
### Ce qui manque
Le calcul, avec sa formule, pour le scénario de référence et le scénario prudent.

## Réduire ou décaler le besoin
Un tableau : piste, montant, ce que ça change.

## Les sources d'argent
Un tableau : famille, ce que ça donnerait ici, coût, délai, heures, verdict. Puis le détail des sources retenues.

## Recommandation, à décider par le fondateur

## Plan de financement
Le tableau des besoins et des ressources par période.

## Étapes et signaux
Ce qui déclenche chaque étape, et le montant au-delà duquel s'arrêter.

## Dilution
Seulement pour une levée de fonds.

## Décisions pour le fondateur
Chaque choix, avec ses options et leurs conséquences.

## Questions ouvertes

## Sources
Seulement si tu as ajouté des sources : le tableau à sept colonnes du registre.
```

En mise à jour, modifie le fichier en place et ajoute sous son en-tête une ligne « Mis à jour le AAAA-MM-JJ : … ».
