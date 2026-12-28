---
name: challenge
description: Fait la revue critique d'un document ou d'une décision business d'un projet SaaS de la base agent-team — business plan, pitch deck, étude de marché, modèle financier, stratégie de lancement, cadrage, prix. Un contradicteur refait les calculs, vérifie les sources, cherche les contradictions entre les études, teste les hypothèses qui décident, joue le lecteur visé et raconte pourquoi le projet échouerait. Rend un rapport d'objections classées, avec leur preuve et leur correction, sans modifier le document. Utilise ce skill dès que l'utilisateur demande un avis critique, une relecture, une contre-expertise, ce qui cloche, si ça tient la route, ce qu'un investisseur ou un banquier objecterait, ou pourquoi son projet pourrait échouer, même sans dire « challenge ».
argument-hint: "[document ou sujet, par exemple « le pitch deck » ou « mon prix »]"
---

# Revue critique

Celui qui a construit un projet voit mal ses failles, et une équipe qui a travaillé pour lui non plus. Un contradicteur (`business:avocat-du-diable`), qui n'a rien écrit et ne voit pas cette conversation, relit donc le document avec un seul but : trouver ce qui ne tient pas. Toi, tu prépares sa mission, tu vérifies ses objections et tu rends compte.

Les chemins ci-dessous partent du dossier de ce skill. Donne-les en entier à l'agent :
- la méthode : `references/methode-revue.md` ;
- le script d'assemblage, qui donne aussi les valeurs et refait les calculs : `../business-plan/scripts/assembler.py` ;
- le calcul du modèle financier : `../modele-financier/scripts/modele_financier.py`.

## 1. Choisir ce qu'on relit

Sans `projet.yaml`, arrête-toi et propose `/socle:nouveau-projet`.

- **La demande nomme un document ou un sujet** : relis-le. Un sujet se relit dans les fichiers qui en parlent. « Mon prix », par exemple : `etudes/gtm/strategie.md`, l'étude de la concurrence et `etudes/finance/`.
- **La demande ne nomme rien** : prends les documents de `livrables/`. S'il n'y en a pas, prends l'étude la plus avancée : `etudes/gtm/`, puis `etudes/finance/`, `etudes/marche/` et `etudes/cadrage.md`.
- **Il n'y a encore ni étude ni livrable** : il n'y a rien à vérifier. Dis-le, et propose `/business:demarrer`. Une critique d'opinion sur une simple idée n'apprendrait rien au fondateur.

Le **lecteur** est celui qu'indique l'en-tête du document ou la demande. Sinon, c'est le fondateur, et la décision à éclairer est : continuer ou non, et avec quoi.

S'il y a déjà un rapport sur ce document dans `etudes/revues/`, c'est une **seconde revue** : donne son chemin à l'agent.

## 2. Faire les contrôles mécaniques

Avant la revue, lance ce que les scripts vérifient mieux qu'un relecteur :
- le skill `socle:verifier-projet` ;
- `modele_financier.py --simulation`, si `etudes/finance/modele.yaml` existe ;
- `assembler.py --simulation`, si `livrables/gabarits/` existe : il dit si les livrables suivent toujours les hypothèses, et s'il reste des chiffres sans origine.

Note leurs résultats sans rien corriger : tu les donneras à l'agent.

## 3. Lancer l'avocat du diable

Lance un agent `business:avocat-du-diable`. Donne-lui :
- les chemins complets de la méthode et des deux scripts ;
- les documents à relire, leur lecteur et la décision attendue de lui ;
- les résultats des contrôles mécaniques ;
- la date du jour, et le rapport à écrire : `etudes/revues/AAAA-MM-JJ-<document>.md` ;
- ce que le fondateur veut voir attaqué, avec ses mots ;
- le rapport précédent, s'il y en a un.

Ne lui dis pas ce que tu penses du document : tu orienterais sa lecture.

## 4. Vérifier ses objections

Un relecteur peut se tromper, et le fondateur va agir sur ce qu'il lit. Pour chaque objection bloquante ou importante :
- ouvre le passage cité et la preuve, et refais le calcul s'il y en a un ;
- si elle est fausse, écarte-la dans « Suite donnée », avec la raison ;
- si sa gravité est exagérée ou trop faible, corrige-la dans le rapport, en le notant.

Vérifie aussi que le document relu n'a pas été modifié.

## 5. Rendre compte

En quelques lignes :
- le verdict pour ce lecteur : prêt, prêt avec réserves, ou pas prêt ;
- les objections qui comptent, de la plus grave à la moins grave, avec leur correction ;
- ce qui tient ;
- la cause d'échec la plus probable, et le premier signe à surveiller ;
- le chemin du rapport.

Propose ensuite la suite, sans l'exécuter, car le fondateur a demandé un avis et non une correction :
- un texte à corriger : `/business:business-plan` ;
- une étude à refaire : le skill concerné ;
- un choix à faire : ses options.

S'il demande de corriger, fais-le, puis complète la section « Suite donnée » du rapport. Une décision qu'il prend à cette occasion va dans `business/decisions.md`.
