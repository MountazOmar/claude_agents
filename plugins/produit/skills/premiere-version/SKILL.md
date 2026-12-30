---
name: premiere-version
description: Décide quoi construire d'abord dans un projet SaaS de la base agent-team, et quoi laisser de côté. Utilise ce skill dès que l'utilisateur veut commencer à coder ou à construire son produit, demande par quoi commencer (« je code ce week-end, je commence par quoi ? »), donne sa liste de fonctionnalités, parle de MVP, de première version, de backlog ou de priorités, demande combien de temps prendra le développement, veut ajouter une fonction (« et si j'ajoutais un chat ? ») ou vient d'en finir une. Utilise-le même si la réponse paraît évidente, avant de proposer toi-même un plan ou du code. Il part de ce que des clients ont fait et dit, écrit leur parcours du début à la fin, relie chaque fonction à sa preuve, coupe ce qui peut attendre ou se faire à la main, calcule si le reste tient dans le temps du fondateur, et fixe d'avance le test qui dira si ça marche.
argument-hint: "[ta liste de fonctions, ou une question comme « et si j'ajoutais un chat ? »]"
---

# Première version

Quand on code soi-même, chaque fonction paraît petite. La liste grossit, et le premier client arrive des mois plus tard. Ce skill fait l'inverse : il part de ce que des clients ont fait, ne garde que ce qui les emmène au bout, et le compare au temps réel du fondateur. Un script fait les comptes. Toi, tu choisis, tu coupes et tu expliques.

Les chemins ci-dessous partent du dossier de ce skill :
- la méthode et les formats : `references/methode-premiere-version.md` ;
- le calcul : `scripts/premiere_version.py`.

## 1. Lire le projet

Lis `projet.yaml`, `business/contexte.md`, `business/hypotheses.yaml` et `business/decisions.md`, puis ce qui existe parmi :
- `etudes/clients/synthese-entretiens.md` et les notes de `etudes/clients/entretiens/`, la matière principale. Au-delà de huit notes, lis la synthèse, puis celles qu'elle cite ;
- `etudes/gtm/strategie.md` et `etudes/gtm/plan-90-jours.md` : client de départ, promesse, engagements obtenus, points de décision ;
- `etudes/cadrage.md`, `etudes/marche/synthese.md`, `etudes/opportunites/` et `etudes/fiche-idee.md` ;
- `produit/`, s'il existe : passe alors à « Mettre à jour ».

Deux cas arrêtent le travail :
- sans `projet.yaml`, propose `/socle:nouveau-projet` ;
- sans client ni problème décrits nulle part, propose `/business:demarrer`. Une liste de fonctions sans personne en face serait inventée.

**Sans aucun entretien, continue.** Le résultat sera ce qu'on montre à des clients, pas encore ce qu'on construit, et le script le dira.

## 2. Écrire le parcours et la liste

Lis la méthode en entier. Écris ensuite `produit/fonctions.yaml` à son format : le client de départ, la promesse, ceux qui se sont engagés, le parcours, puis **toutes** les fonctions, y compris celles que le fondateur a citées et que tu proposes d'écarter. Aucune de ses idées ne disparaît sans explication.

Avant de citer un entretien comme preuve, relis sa note : un compliment ou une intention n'en est pas une.

Cherche sur le web dans un seul cas : savoir si un service existant fait le travail dans le pays du client, et à quel prix. Cinq pages au plus, avec `WebSearch` et `WebFetch` seulement. Inscris chaque page utilisée dans `business/sources.md`, avec l'identifiant libre suivant. Si la recherche est impossible, écris que c'est à vérifier.

## 3. Couper

Passe chaque fonction aux quatre questions de la méthode, puis relis la liste de ce qu'on oublie.

Relis ensuite ce qui reste en `v1` comme quelqu'un qui n'a rien écrit : pour chaque fonction, raconte la journée du client sans elle. S'il s'en sort, même moins bien, elle attend. C'est l'étape la plus utile du skill, et celle qu'on fait trop vite.

## 4. Calculer

Le script a besoin de trois hypothèses. Ajoute celles qui manquent à `business/hypotheses.yaml`, sans toucher aux autres :
- `heures_par_semaine` : seul le fondateur la connaît. Ne l'invente pas, demande-la dans ton compte rendu ;
- `part_temps_vente` : la part de son temps qui va aux clients. À défaut, 0.5, statut `estimé`, confiance `faible`, « à confirmer » ;
- `semaines_premiere_version` : la limite, statut `estimé` et « à confirmer » si c'est toi qui la proposes, `décidé` si c'est lui qui la donne.

Lance ensuite :

```bash
uv run <dossier de ce skill>/scripts/premiere_version.py --simulation
```

- **À corriger** : corrige le fichier et relance.
- **À montrer d'abord** : c'est une bonne réponse, pas un échec. Dis ce qu'il faut montrer, à qui, et quoi demander.
- **Trop grosse** : coupe encore, en commençant par les paris, puis par ce qui coûte le plus. Ne baisse pas une estimation, et ne repousse pas la limite à la place du fondateur. Si rien ne peut plus sortir, garde le verdict et présente le choix : moins de contenu, plus de temps par semaine, ou une limite plus longue.

Les deux derniers peuvent se cumuler. Montrer passe alors en premier : on ne construit rien de toute façon, et ce que diront les clients aidera à couper.

Si `etudes/fiche-idee.md` donnait des heures pour la première version, compare : un écart du simple au double change la rentabilité, et le fondateur doit le savoir.

## 5. Écrire le document

Écris `produit/premiere-version.md` au format de la méthode, puis lance le script sans `--simulation` : il remplit les tableaux, et signale un texte trop long ou une fonction citée qui n'existe pas.

Dans « Les choix qui se discutent », mets d'abord les idées du fondateur que tu écartes. Chiffre ce que coûterait l'inverse avec `--essai "F-07=v1"`, qui compare sans rien écrire. Pour en ajouter plusieurs à la fois : `--essai "F-07=v1; F-08=v1"`.

## 6. Vérifier

Relis ce que tu as écrit :
- chaque preuve citée dit bien ce que tu lui fais dire ;
- le test demande des actes, avec des seuils, et ne contredit pas ceux des autres plans ;
- une date promise à un client (démonstration, pilote) figure dans le document, et le calendrier la respecte ou dit qu'il ne peut pas ;
- ce qui se fait à la main tombe dans les créneaux du fondateur ;
- rien n'est présenté comme décidé.

Lance ensuite le skill `socle:verifier-projet` et corrige ce qu'il signale.

## 7. Rendre compte

En 250 mots environ, sans recopier les tableaux. Commence par ce qu'il doit faire maintenant, puis :
- ce que la première version permet, en une phrase, et le verdict ;
- ce qu'on construit, dans l'ordre, et ce que le fondateur pourra montrer après sa première séance ;
- ce qu'on laisse, surtout ses propres idées, une ligne chacune ;
- le temps : la durée la plus longue face à la limite, en rappelant que les heures sont tes estimations ;
- ce qu'il doit décider, deux ou trois questions au plus.

La suite dépend du verdict :
- **à montrer d'abord** : `/produit:prototype`, qui dessine la maquette du parcours et prépare de quoi la faire essayer. S'il n'y a pas encore d'entretien et que la vague business est active, propose aussi `/business:decouverte-client`, qui prépare les questions et dit où trouver ces gens ;
- **prête à construire** : `/produit:design` si la maquette existe et que `produit/design/` est vide, pour des gestes plus courts et une seule identité ; puis `/produit:specifications`, qui décrit les premières fonctions avec leurs règles et leurs cas d'erreur ; puis coder la première.

Quand il a tranché :
- consigne sa décision dans `produit/decisions.md`, au format des conventions, la plus récente en haut ;
- passe la limite qu'il a confirmée au statut `décidé` ;
- s'il commence à construire, passe `stade` à `mvp` dans `projet.yaml`.

## Mettre à jour

Garde les identifiants, et ne réécris que ce qui change.

- **« Et si j'ajoutais… ? »** Note l'idée dans `produit/fonctions.yaml` avec `quand: plus-tard`, sa preuve et son estimation, puis lance `--essai "F-NN=v1"`. Réponds avec les chiffres : combien de semaines en plus, et ce qu'il faudrait sortir en échange. Tant qu'il n'a pas choisi, elle reste en attente. Une personne qui la demande est un signal ; si elle en fait une condition pour s'engager, c'est une preuve.
- **De nouveaux entretiens** : revois les preuves, `attendue_par`, puis ce qu'ils font entrer ou sortir. Une fonction que plus rien ne soutient sort.
- **Une fonction livrée** : ajoute-lui `heures_reelles`, sans toucher à son estimation. Le script reporte un dépassement sur tout ce qui reste. Si la limite n'est plus tenue, dis ce qui peut sortir avant que le fondateur commence la suivante.

Relance ensuite le script, relis le texte autour des tableaux, et rends compte de ce qui a changé.
