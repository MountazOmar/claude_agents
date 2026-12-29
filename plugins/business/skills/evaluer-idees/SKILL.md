---
name: evaluer-idees
description: Aide à choisir une idée de SaaS avant d'y passer des semaines. Compare plusieurs idées avec les mêmes critères (problème, ce que les clients paient déjà, accès aux clients, concurrence, faisabilité seul) et calcule ce que chacune peut rapporter avec le temps du fondateur. Sans idée de départ, en cherche à partir de problèmes réels et sourcés. Écrit une fiche par idée et une comparaison classée, puis propose un test court de la première. Utilise ce skill dès que l'utilisateur hésite entre plusieurs idées, demande laquelle choisir ou si une idée vaut le coup, veut trouver une idée de SaaS rentable, ou dit qu'il ne sait pas quoi lancer, même sans parler d'évaluer. Pour approfondir l'idée d'un projet déjà créé, c'est /business:etude-marche.
argument-hint: "[tes idées en quelques mots, ou « trouve-moi une idée »]"
---

# Évaluer des idées

Une étude de marché et un modèle financier prennent des semaines. Ce skill sert avant, à ne les faire que pour une idée qui le mérite. Il compare de trois à cinq idées sur des faits et sur un calcul, avec les moyens du fondateur. Une idée excellente pour une équipe financée peut être mauvaise pour quelqu'un de seul le soir.

Des analystes (`business:analyste-marche`) réunissent les faits, une fiche par idée. Un script calcule et classe. Toi, tu notes, tu relis et tu recommandes. Le fondateur choisit.

Les chemins `references/…` et `scripts/…` partent du dossier de ce skill. Donne-les en entier aux analystes, qui ne voient pas ta conversation.

## 1. Choisir le dossier

Les idées ne vont ni dans la base agent-team, qui est publique, ni dans un projet, qui n'en porte qu'une. Prends, dans cet ordre :
1. le dossier que le fondateur désigne ;
2. le dossier courant, s'il contient `idees.yaml` ;
3. `~/dev/idees`, à créer s'il n'existe pas.

| Fichier | Contenu |
|---|---|
| `idees.yaml` | les moyens du fondateur, les chiffres et les notes |
| `pistes.md`, `pistes/` | les problèmes trouvés, quand il fallait chercher une idée |
| `fiches/<idée>.md` | les faits sur une idée, avec leurs sources |
| `comparaison.md` | le classement et la recommandation : c'est ce que le fondateur lit |

Si `idees.yaml` existe, c'est une suite : lis ce qu'il y a, puis ajoute ou corrige. Ne refais pas une fiche encore valable, et n'efface aucune idée.

## 2. Connaître les moyens du fondateur

Le classement en dépend. Il faut savoir :
- combien d'heures par semaine il a, et quand ;
- quel revenu par mois il vise, et pour quand ;
- quels métiers et quelles personnes il connaît, par son travail ou ses proches ;
- ce qu'il sait faire, et ce qu'il refuse : démarcher, emprunter, quitter son emploi.

Pars de ce que sa demande contient. **S'il manque les heures, le revenu visé ou, pour chercher une idée, les métiers qu'il connaît, pose tes questions en un seul message, et attends sa réponse.** Pour le reste, avance : sans échéance, prends 24 mois ; sans précision sur la vente, garde les trois façons. Marque ces valeurs « à confirmer ».

Écris ces moyens dans `idees.yaml`, au format de `references/noter-les-idees.md`. Fais-le avant de lancer un analyste : Claude Code demande alors au fondateur l'accès à ce dossier, dont les analystes auront besoin.

Calcule ensuite le prix que ses moyens exigent :

```bash
uv run <dossier de ce skill>/scripts/comparer_idees.py --dossier <dossier des idées> --seuils
```

Donne-lui ce résultat en une phrase, par exemple : « avec 8 heures par semaine, il te faut des clients à 70 € par mois si tu les visites, 120 € si tu vends à distance ». C'est souvent ce qui écarte le plus d'idées.

## 3. Réunir trois à cinq idées

Trois ou quatre suffisent le plus souvent. Chaque idée demande une recherche complète, qui consomme du quota : préviens le fondateur avant d'en lancer plusieurs.

**Il a plusieurs idées** : prends les siennes. Au-delà de cinq, demande-lui lesquelles garder, ou écarte d'abord celles que les seuils condamnent, en le disant.

**Il n'en a qu'une** : une note seule ne dit rien. Compare-la à deux variantes proches : la même solution pour un autre client, et un autre problème du même client.

**Il n'en a pas** : cherche des problèmes, pas des produits.
1. Choisis un à trois terrains de recherche, d'abord parmi les métiers qu'il connaît.
2. Lance en parallèle un `business:analyste-marche` par terrain. Donne-lui le chemin de `references/trouver-des-problemes.md`, son fichier `pistes/<terrain>.md`, les moyens du fondateur, les seuils de prix et la date du jour.
3. Réunis dans `pistes.md` les pistes qui tiennent, huit au plus, numérotées, chacune avec le lien de sa preuve. Ouvre toi-même la preuve des trois premières si tu as un outil de lecture du web.
4. Montre-les au fondateur en un tableau (problème, client, preuve, prix plausible, accès), avec les trois à cinq que tu garderais. **Attends son choix** : il va vivre des années avec l'une d'elles. S'il t'a demandé de décider seul, garde les tiennes et continue.

## 4. Faire établir les fiches

Attribue à chaque idée un identifiant court (`devis-artisans`) et une centaine de sources : S-100 à S-199 pour la première, S-200 à S-299 pour la suivante. Les numéros sous S-100 sont ceux des repères. Une idée ajoutée plus tard prend la centaine libre suivante.

Lance en parallèle, dans un seul message, un `business:analyste-marche` par idée sans fiche. Chaque consigne contient :
- le chemin complet de la méthode, `references/fiche-idee.md`, qui contient aussi le format ;
- le chemin complet du fichier à écrire, `fiches/<idée>.md` ;
- la plage de sources et la date du jour ;
- l'idée : le client, le problème supposé, l'offre, la zone ;
- les moyens du fondateur qui comptent pour cette idée : ses contacts, ses horaires, ses refus.

Ne leur dis pas laquelle le fondateur préfère : une fiche doit trouver ce qui tuerait l'idée.

**S'il ne manque qu'une fiche**, tu peux l'établir toi-même, avec la même méthode et les mêmes limites. Ne lis alors le web qu'avec `WebSearch` et `WebFetch`, ou l'agent `web-fetch` si tu n'as pas ce dernier : ni `curl`, ni script, même vers un registre public.

## 5. Noter, puis calculer

Lis toutes les fiches, puis `references/noter-les-idees.md`, qui donne les critères et le format. Vérifie au passage ce qui porte le classement : une façon de vendre que le fondateur accepte, le prix d'un produit qui rend le même service, une taille de segment qu'il peut vraiment joindre.

Remplis les chiffres et les notes de `idees.yaml`, puis lance :

```bash
uv run <dossier de ce skill>/scripts/comparer_idees.py --dossier <dossier des idées>
```

Le script refuse un chiffre sans origine, une source inconnue, et une note de 0 ou de 3 sans preuve. Corrige ce qu'il signale en cherchant la preuve ou en baissant la note, jamais en citant une source qui ne dit pas ça.

## 6. Écrire la comparaison

Écris `comparaison.md` à partir du résultat, sans recopier les tableaux : laisse les deux lignes du classement, puis relance le script, qui les remplit.

```markdown
# Quelle idée étudier d'abord ?

> AAAA-MM-JJ · Notes et chiffres : `idees.yaml` · Preuves : `fiches/`

## En bref
L'idée à étudier d'abord, ou aucune, et pourquoi, en trois phrases. Ce qui reste fragile. Ce que le fondateur fait cette semaine.

## Le classement
<!-- classement : rempli par comparer_idees.py -->
<!-- fin du classement -->

## Idée par idée
### 1. <Nom>
- **Qui paie, et quoi aujourd'hui** : …
- **Pour** : …
- **Contre** : …
- **Ce qui la tuerait** : …

## Le test avant d'aller plus loin
Ce qu'on fait, avec qui, en combien d'heures. Le seuil fixé d'avance. Quoi faire s'il est atteint, et sinon.

## Ce que cette comparaison ne dit pas
```

- **Aucune idée ne tient ?** Dis-le. C'est un bon résultat : il coûte quelques jours, pas deux ans. Propose ce qui changerait la donne : un autre métier où chercher, un prix plus élevé, plus d'heures, un objectif plus modeste.
- **La préférée du fondateur n'est pas première ?** Dis-le dès « En bref », avec le fait ou le calcul qui la fait descendre, et ce qu'il faudrait pour qu'elle remonte.
- **Deux idées se valent ?** Ne les départage pas au hasard : le test porte sur la note qui les sépare.
- **Le test** vise ce qui changerait la première place, d'après le script. Il tient en une ou deux semaines dans ses heures, et observe des actes : un rendez-vous accordé, une facture montrée, un acompte. « Bonne idée » n'en est pas un. Si le test contacte des inconnus, rappelle que la prospection a des règles : « À faire valider par un professionnel ».
- **Longueur** : 900 mots au plus hors tableaux. Les détails sont dans les fiches.

## 7. Relire

1. Relance le script : il doit dire que le classement est à jour.
2. Chaque chiffre du texte vient du classement ou d'une fiche.
3. Une taille, un prix ou une règle dit d'où elle vient (S-…), et une phrase rapportée est dans la fiche.
4. La recommandation suit le classement. Si elle s'en écarte, le texte dit pourquoi.
5. Aucun nom de personne : « un gérant de Nantes » suffit.

## 8. Rendre compte

En dix lignes au plus : l'idée à étudier d'abord et sa raison principale, ce que vaut sa préférée, ce qui reste fragile, le test avec ses heures et son seuil, le chemin de `comparaison.md`. Dis que les revenus sont des ordres de grandeur. Termine en lui demandant laquelle il retient. Ne crée aucun projet avant sa réponse, et ne contacte personne à sa place.

## 9. Quand il a choisi

1. Note son choix et la date dans une section « Décision » de `comparaison.md`.
2. Crée le projet avec `/socle:nouveau-projet`.
3. Copie la fiche dans `etudes/fiche-idee.md` du projet, puis reporte ses sources :

   ```bash
   uv run <dossier de ce skill>/../etude-marche/scripts/reporter_sources.py --dossier <projet> <projet>/etudes/fiche-idee.md
   ```
4. Écris dans `business/hypotheses.yaml` les chiffres de l'idée et les moyens du fondateur, sous les mêmes noms, au format des conventions du projet. Si tu y reprends un repère, reporte aussi ses sources, et seulement celles-là : même commande, avec `<dossier de ce skill>/references/reperes.md` comme fichier et `--seulement S-003,S-004`.
5. Consigne dans `business/decisions.md` le choix, et les idées écartées avec leur raison.
6. Propose la suite, dans le dossier du projet : `/business:demarrer`, puis le test, puis `/business:etude-marche` si le test est concluant.
