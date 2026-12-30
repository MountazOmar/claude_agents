---
name: prototype
description: Dessine la maquette cliquable d'un produit SaaS de la base agent-team, puis aide à la faire essayer par de vrais clients et à décider de la suite. Utilise ce skill dès que l'utilisateur parle de maquette, de prototype, de wireframe, d'écrans, d'interface, d'UX ou de Figma, veut voir à quoi ressemblera son produit (« ça donnerait quoi sur un téléphone ? »), veut montrer quelque chose à des clients avant de coder, veut changer ou ajouter un écran, demande comment tester ses écrans, ou revient de ses essais (« j'ai montré la maquette à trois gérantes »). Utilise-le même pour un seul écran, avant d'écrire toi-même du HTML. Il part du parcours fixé par /produit:premiere-version, écrit un fichier qui s'ouvre sur un téléphone avec de fausses données, le mesure et le regarde dans un navigateur, le fait relire, prépare les tâches et les seuils de l'essai, puis tire les leçons des séances. Pas pour coder l'application elle-même.
argument-hint: "[rien pour la dessiner, un changement à y faire, ou « j'ai fini mes essais »]"
---

# Maquette

Du code écrit trop tôt répond à la mauvaise question. Une maquette coûte une soirée, se corrige en dix minutes, et dit si les gens arrivent au bout et s'ils s'engagent. Un script vérifie ce que l'œil ne voit pas. Toi, tu dessines, tu regardes, et tu prépares l'essai.

Les chemins ci-dessous partent du dossier de ce skill :
- dessiner, avec les composants : `references/dessiner.md` ;
- faire essayer, noter, analyser : `references/essayer.md` ;
- la vérification et les images : `scripts/maquette.py`.

Trois situations :
- pas encore de maquette : suis les étapes 1 à 7 ;
- un changement sur une maquette existante : « Modifier » ;
- des séances ont eu lieu : « Après les séances ».

## 1. Lire le projet

Lis `projet.yaml`, `produit/fonctions.yaml` et `produit/premiere-version.md`. Puis, s'ils existent : la synthèse des entretiens et les notes qu'elle cite (les mots des gens, leur langue, leurs outils), `etudes/gtm/strategie.md` et `plan-90-jours.md` (la promesse, l'offre, les rendez-vous déjà fixés, les seuils), `etudes/clients/recrutement.md`, et `produit/design/systeme.yaml`, dont chaque écran reprend les mots, les motifs et les composants.

- **Sans `produit/fonctions.yaml`**, utilise d'abord le skill `produit:premiere-version`, puis reviens ici sans attendre de réponse : la maquette sert justement à trancher. S'il s'arrête faute de client ou de problème décrit, arrête-toi aussi.
- **N'ouvre pas les fichiers `*.prive.md`.** Aucun vrai nom n'a sa place dans une maquette qu'on montre à d'autres.

## 2. Décider ce qu'elle doit apprendre

Lis `references/dessiner.md` en entier. Écris ensuite, pour toi :
- ce que l'essai doit trancher : les paris et les risques de la première version, pas « est-ce que ça plaît » ;
- les deux ou trois tâches, puis la liste des écrans qu'elles demandent, chacun avec ses étapes et ses fonctions ;
- la langue des écrans, et l'aspect en une phrase, justifié par le lieu où l'on s'en sert.

Ne montre que ce qui est `v1` ou fait à la main. Le reste attend, dans la maquette comme dans le code.

## 3. Dessiner

```bash
uv run <dossier de ce skill>/scripts/maquette.py --nouvelle
```

Le fichier est créé avec ses styles et ses icônes. Écris les écrans dans `<main>`, règle la charte, et n'ajoute de style que pour ce que les composants ne savent pas faire. Si `produit/design/systeme.yaml` existe, `uv run <dossier de ce skill>/../design/scripts/design.py` pose la charte à ta place et compare les écrans au système.

## 4. Vérifier et regarder

```bash
uv run <dossier de ce skill>/scripts/maquette.py
```

- **À corriger** : corrige tout, puis relance. `--ecrans "noter velo"` ne rouvre que les écrans changés.
- **À regarder** : corrige, ou garde le choix en connaissance de cause.
- **Images** : ouvre chaque planche avec `Read`, et regarde-la comme un client. Le script mesure des tailles. Il ne voit ni un écran vide, ni un titre mal coupé, ni une liste qu'on ne comprend pas. **Une maquette que tu n'as pas regardée n'est pas finie.**

Sans Firefox, le script ne contrôle que le fichier. Dis-le au fondateur : il devra parcourir les écrans lui-même.

## 5. Faire relire

Lance l'agent `produit:relecteur-ecrans`. Cette étape fait partie du skill, et ta propre relecture ne la remplace pas : tu as dessiné ces écrans, tu sais où appuyer et qui écrit le message. Lui découvre tout, comme le client. Donne-lui le chemin de la maquette et de ses images, qui s'en sert, où et avec quoi en main, et les tâches telles qu'elles seront lues.

Vérifie chaque problème sur l'image avant d'agir : un relecteur peut se tromper. Corrige ce qui bloque et ce qui gêne, relance le script, regarde les écrans changés. Un seul tour suffit : les clients diront le reste. Si l'agent n'existe pas dans la session ou échoue, déroule toi-même les tâches avec les quatre questions de la méthode, et dis-le.

## 6. Préparer l'essai

Lis `references/essayer.md` et écris `produit/maquette/plan-de-test.md` à son format. Chaque tâche se joue en entier dans la maquette : refais le chemin, lien par lien. Les seuils et la demande finale reprennent ceux du plan de lancement quand ils existent. Un rendez-vous déjà fixé y figure avec sa date.

Lance enfin le skill `socle:verifier-projet` et corrige ce qu'il signale.

## 7. Rendre compte

En 200 mots environ. Commence par ce qu'il doit faire : ouvrir la maquette et dérouler lui-même les tâches. Puis :
- le fichier, et `#planche` au bout de son adresse pour voir tous les écrans ;
- ce qu'elle montre et ce qu'elle laisse, en une phrase chacun ;
- à qui la montrer d'abord, et ce qu'on leur demandera à la fin ;
- ce que la relecture a trouvé et que tu n'as pas corrigé, ou ce que tu n'as pas pu vérifier ;
- une ou deux questions au plus, sur ce que toi seul as supposé ;
- la suite avant de la montrer, si le projet n'a pas encore de design system : `/produit:design`, qui compte et retire les clics et les champs de trop, puis fixe l'identité du produit.

Pour un téléphone, donne la commande `--servir` sans la lancer : elle ouvre la maquette à tout le réseau tant qu'elle tourne. **La mettre en ligne ou l'envoyer attend son accord**, même avec de fausses données.

## Modifier

Change ce qui est demandé, garde les `id`, puis reprends les étapes 4 et 7. Relance le relecteur seulement si le chemin d'une tâche a changé.

- **Un parcours à raccourcir, une couleur, des écrans à rendre cohérents** : c'est le travail de `/produit:design`, qui mesure et reporte le changement partout.
- **Un design system existe** : le nouvel écran en suit les mots et les motifs. Relance `design.py`, qui dit ce qui s'en écarte.
- **Un écran pour une fonction qui attend** (« ajoute l'acompte, pour voir si ça leur plaît ») : plaire ne prouve rien, et cet écran prendra la place des autres dans la conversation. Dis-le en une phrase et propose mieux : la question à poser sur la dernière fois. S'il y tient, place l'écran à part, après les tâches.
- **Un changement après le début des essais** : note dans le plan la date et ce qui change. Les séances d'avant et d'après ne se comptent pas ensemble pour les tâches touchées.

## Après les séances

Lis `references/essayer.md`, partie 5, puis toutes les fiches qui ont une section « Essai de la maquette ». Si le fondateur raconte ses séances au lieu de les avoir notées, écris d'abord les fiches avec lui, sans rien combler : ce qu'il ne dit pas reste vide.

1. Écris `produit/maquette/resultats.md` : les comptes face aux seuils fixés, ce qui a bloqué, ce qu'on a appris, les engagements, la décision proposée.
2. Mets à jour `produit/fonctions.yaml` : `preuve` avec ce qui a été raconté ou exigé, `attendue_par` avec ceux qui se sont engagés. Réussir une tâche n'est pas une preuve du besoin.
3. Recalcule la première version avec `uv run <dossier de ce skill>/../premiere-version/scripts/premiere_version.py --simulation`. Son verdict a peut-être changé, mais il ne lit pas les tâches : une tâche manquée ou jamais essayée retient sa fonction, même s'il dit « prête à construire ».
4. Corrige la maquette si c'est la suite logique, et reprends les étapes 4 et 7. Sinon, dis pourquoi la redessiner ne servirait à rien.
5. Rends compte : la décision d'abord, puis les chiffres (« 3 sur 5 ont fini seules »), ce qui change, et ce que le fondateur doit trancher. Si des fonctions peuvent commencer, propose `/produit:specifications`, qui les décrit avant qu'il les code.

Quand il a tranché, consigne sa décision dans `produit/decisions.md`, la plus récente en haut.
