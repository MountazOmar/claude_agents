---
name: specifications
description: Décrit les fonctions d'un produit SaaS de la base agent-team pour qu'on puisse les coder et vérifier qu'elles sont faites, avec la méthode DDD (Domain-Driven Design). Utilise ce skill dès que l'utilisateur parle de spécifications, de specs, de cahier des charges, de user stories, de critères d'acceptation, de règles métier, de cas d'erreur, de DDD, de bounded context, d'agrégat, d'event storming, de modèle de données, de Gherkin ou de BDD, veut coder une fonction (« je code F-02 samedi, il me faut quoi ? »), demande ce qui se passe dans un cas (« et si le client paie deux fois ? », « il se passe quoi quand… ? »), ou vient de trancher une règle. Utilise-le même si la question paraît simple, avant d'y répondre toi-même ou d'écrire une user story, un schéma de base ou du code, car il garde chaque réponse avec son origine. Il fixe les mots du métier, les contextes et les agrégats, écrit chaque règle avec des exemples en Gherkin, et dit ce qui est prêt à coder. Pas pour l'architecture ni pour le code.
argument-hint: "[rien pour les prochaines fonctions, F-02 pour une seule, ou une question comme « et si… ? »]"
---

# Spécifications

Entre un écran et du code, il reste mille petites décisions. Un développeur pressé, ou un agent, les prend sans le dire. Ce skill les sort une par une : ce que le métier a raconté, ce que le fondateur a choisi, ce qu'on suppose. Un script tient les comptes. Toi, tu modélises, tu écris les règles et tu poses les questions.

Les chemins ci-dessous partent du dossier de ce skill :
- le modèle, avec son format : `references/modeliser.md` ;
- les règles, avec le leur : `references/regles-et-exemples.md` ;
- le contrôle et les tableaux : `scripts/specifications.py`.

Trois situations :
- des fonctions à décrire : suis les étapes 1 à 8. Si le modèle existe déjà, complète-le sans le refaire ;
- « et si… ? » : « Répondre à un cas » ;
- une décision, ou une règle qui change : « Quand une règle change ».

## 1. Lire le projet

Lis `projet.yaml`, `produit/fonctions.yaml` et `produit/premiere-version.md`. Puis, s'ils existent : les notes d'entretien citées en preuve et la synthèse (les mots des gens, leurs exceptions, leurs nombres), `produit/maquette/maquette.html` et `resultats.md`, `produit/design/systeme.yaml` (les noms des gestes, les motifs communs, les clics à ne pas dépasser), `produit/decisions.md`, `etudes/gtm/strategie.md` pour la promesse et l'offre. Si le dépôt contient déjà du code, relève les noms qu'il emploie.

- **Sans `produit/fonctions.yaml`**, utilise d'abord le skill `produit:premiere-version`, puis reviens ici.
- **Sans maquette**, continue, et dis dans ton compte rendu que les écrans restent à dessiner.
- **N'ouvre pas les fichiers `*.prive.md`.**

## 2. Choisir ce qu'on détaille

Le modèle couvre toute la première version, parce qu'une frontière se juge sur l'ensemble. Les règles, elles, s'écrivent juste avant de coder, au moment où l'on en sait le plus.

- Par défaut, détaille **les trois premières fonctions `v1` qui peuvent commencer** : ni livrées, ni retenues par une tâche manquée ou jamais essayée dans `resultats.md`.
- Si la première version est encore « à montrer d'abord », **une seule**, celle qui porte la promesse. Ses questions iront dans les prochains entretiens.
- S'il nomme une fonction, celle-là. S'il les veut toutes, toutes.

Une fonction faite à la main ne se détaille que si le logiciel y prend part, par exemple en écrivant le message.

## 3. Modéliser

Lis `references/modeliser.md` en entier. Raconte ce qui se passe, choisis les mots, trace les contextes et les agrégats, puis écris `produit/domaine.yaml` à son format.

Le récit fait souvent apparaître un trou : une chose que rien ne crée, un nombre faux chez un client engagé, un geste que personne ne fait. C'est ce que ce travail apporte de plus utile. N'y remédie pas en silence :
- **une fonction oubliée** : ajoute-la à `produit/fonctions.yaml`, avec le numéro suivant, faite à la main si c'est possible les premières semaines. S'il faut la construire, laisse-la en `plus-tard`, chiffre-la avec `uv run <dossier de ce skill>/../premiere-version/scripts/premiere_version.py --essai "F-NN=v1"`, et pose la question ;
- **une fonction qui attend, mais dont une autre dépend** : pose la question, avec le même calcul. La première version est la décision du fondateur.

Après un changement dans `fonctions.yaml`, relance ce même script sans option : il met `premiere-version.md` à jour.

## 4. Écrire les règles

Lis `references/regles-et-exemples.md` en entier. Écris ensuite un fichier par fonction, `produit/specifications/F-NN-<nom>.feature`.

Chaque règle dit d'où elle vient. Une situation qu'un motif du design system couvre déjà le suit et le cite (`D'après : M-01`), pour que deux fonctions n'annulent pas chacune à leur façon. Celle que personne n'a dite devient une question dans `domaine.yaml`, avec ce qu'on suppose en attendant. Ne cherche rien sur le web, sauf une règle de droit ou le fonctionnement d'un service dont la réponse change le modèle : trois pages au plus, avec `WebSearch` et `WebFetch`, inscrites dans `business/sources.md`.

## 5. Contrôler

```bash
uv run <dossier de ce skill>/scripts/specifications.py --simulation
```

- **À corriger** : corrige tout, puis relance.
- **À surveiller** : corrige, ou garde ton choix et dis pourquoi sous « Les choix du modèle ».
- **… refuse** : les gestes qu'un état interdit. Pour chacun d'une fonction détaillée, un exemple dit ce que la personne lit, ou une règle dit que le geste n'est pas proposé.
- **À compléter** : une commande, une vue ou une politique qu'aucune règle ne décrit.

## 6. Faire relire

Lance l'agent `produit:relecteur-specifications`. Cette étape fait partie du skill, et ta propre relecture ne la remplace pas : tu sais ce que tu as voulu dire. Lui n'a que tes fichiers, comme le développeur qui les codera. Donne-lui les fonctions à relire et le chemin des fichiers, sans lui expliquer tes choix.

Vérifie chaque remarque avant d'agir. Corrige ce qui ferait coder autre chose, ajoute la question qui manque, change l'origine d'une règle que l'entretien ne dit pas, puis relance le script. Un seul tour suffit. Si l'agent n'existe pas dans la session ou échoue, relis toi-même les entretiens cités en face de chaque règle, et dis-le.

## 7. Écrire le document

Écris `produit/domaine.md` au format de `references/modeliser.md`, puis lance le script sans `--simulation` : il remplit les tableaux et le schéma. Si `produit/design/systeme.yaml` existe, lance aussi `uv run <dossier de ce skill>/../design/scripts/design.py` : il inscrit dans chaque fichier `.feature` les clics et les champs à ne pas dépasser. Sinon, propose `/produit:design` dans ton compte rendu. Lance enfin le skill `socle:verifier-projet` et corrige ce qu'il signale.

## 8. Rendre compte

En 250 mots environ, sans recopier les tableaux. Commence par ce qu'il peut coder maintenant, et le fichier à ouvrir. Puis :
- **ce que le modèle a révélé** et qui change ses plans : fonction oubliée, nombre faux chez un client, estimation à revoir ;
- **les questions qui bloquent**, telles quelles, chacune avec ta recommandation ; trois au plus, les autres sont dans `domaine.md` ;
- **le modèle en deux phrases** : le cœur, ses agrégats, ce qui se prend tout fait ;
- **combien de règles sont supposées**, et à qui les faire lire ;
- **la langue des noms du code**, si personne ne l'a encore choisie : c'est le choix le plus cher à changer ensuite ;
- ce que tu n'as pas pu vérifier.

La suite : coder la première fonction prête, puis donner ses heures réelles à `/produit:premiere-version`. Les fonctions suivantes se détaillent quand leur tour arrive.

## Répondre à un cas

Lis la partie 7 de `references/regles-et-exemples.md`, `produit/domaine.yaml` et les règles concernées. Ajoute l'exemple, ou la règle avec sa question et ce qu'elle bloque, et rien d'autre, puis lance le script sans `--simulation`. Réponds ensuite en 150 mots au plus : ce qui se passe aujourd'hui, avec le numéro de la règle ; ce que tu proposes ; ce qu'il doit demander, et à qui. Si aucune spécification n'existe encore, réponds avec ce que disent les entretiens, et propose les étapes 1 à 8.

## Quand une règle change

1. **Une question a sa réponse** : ajoute `reponse` et `le`, et garde la question. Si la réponse contredit ce qu'on supposait, corrige la règle et ses exemples.
2. **Une règle change** : garde son numéro, corrige son texte, ses exemples et son origine. Une règle abandonnée s'efface du fichier ; la décision cite son numéro, qui ne ressert pas.
3. **Suis ce qu'elle touche** : les autres règles de la même commande, un état, une politique, un mot du langage, un écran ou un message de la maquette. Corrige les fichiers de spécification. Pour la maquette, dis ce qui ne correspond plus, et propose `/produit:prototype`.
4. **La fonction est déjà livrée** : dis que son code et ses tests sont à reprendre, et combien d'heures tu estimes.
5. Consigne une décision qui engage dans `produit/decisions.md`, la plus récente en haut.

Relance le script sans `--simulation`, relis le texte autour des tableaux, et rends compte de ce qui a changé et de ce que ça débloque.
