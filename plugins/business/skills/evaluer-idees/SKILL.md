---
name: evaluer-idees
description: Trouve où lancer un SaaS et aide à choisir une idée avant d'y passer des semaines. À partir d'un domaine ou d'un métier, dresse la carte des opportunités — les segments de clients, leurs problèmes prouvés, ce qu'ils paient déjà, ce qui existe et ce qui manque. À partir de plusieurs idées, les compare avec les mêmes critères et calcule ce que chacune peut rapporter avec le temps du fondateur. Utilise ce skill dès que l'utilisateur cherche un segment, un besoin mal servi, un manque ou une opportunité dans un marché, nomme un domaine où il voudrait lancer quelque chose ou un produit à adapter à son pays, veut trouver une idée rentable, hésite entre plusieurs idées, demande si une idée vaut le coup, ou ne sait pas quoi lancer. Pour approfondir l'idée d'un projet déjà créé, c'est /business:etude-marche.
argument-hint: "[un domaine, tes idées en quelques mots, ou « trouve-moi une idée »]"
---

# Trouver et évaluer des idées

Une étude de marché et un modèle financier prennent des semaines. Ce skill sert avant, à ne les faire que pour une idée qui le mérite. Il cherche d'abord où des clients ont un problème mal réglé, puis compare de trois à cinq idées sur des faits et sur un calcul, avec les moyens du fondateur. Une idée excellente pour une équipe financée peut être mauvaise pour quelqu'un de seul le soir.

Des analystes (`business:analyste-marche`) réunissent les faits. Des scripts contrôlent, calculent et classent. Toi, tu notes, tu relis et tu recommandes. Le fondateur choisit.

Les chemins `references/…` et `scripts/…` partent du dossier de ce skill. Donne-les en entier aux analystes, qui ne voient pas ta conversation.

## 1. Choisir le dossier

Les idées ne vont ni dans la base agent-team, qui est publique, ni dans un projet, qui n'en porte qu'une. Prends, dans cet ordre :
1. le dossier que le fondateur désigne ;
2. le dossier courant, s'il contient `idees.yaml` ou `cartes/` ;
3. `~/dev/idees`, à créer s'il n'existe pas.

| Fichier | Contenu |
|---|---|
| `cartes/<domaine>/` | la carte des opportunités d'un domaine : `carte.md`, que le fondateur lit, et ses preuves (`demande.md`, `offre.md`, `notes.yaml`) |
| `idees.yaml` | les moyens du fondateur, les chiffres et les notes de chaque idée |
| `fiches/<idée>.md` | les faits sur une idée, avec leurs sources |
| `comparaison.md` | le classement et la recommandation : c'est ce que le fondateur lit |

Si ces fichiers existent, c'est une suite : lis ce qu'il y a, puis ajoute ou corrige. Ne refais ni une carte ni une fiche encore valables, et n'efface aucune idée.

## 2. Partir de ce qu'il a

| Il arrive avec | Commence par |
|---|---|
| un domaine, un métier, un segment à trouver, ou un produit à adapter à son pays | la carte des opportunités (§ 4), sans attendre ses moyens |
| une ou plusieurs idées | ses moyens (§ 3), puis la comparaison (§ 5) |
| rien de tout ça | ses moyens (§ 3), puis la carte d'un métier qu'il connaît |

« Le domaine X, comme Y » est un domaine avec un modèle, pas une idée : le bon client et le bon manque restent à trouver.

## 3. Connaître les moyens du fondateur

Le classement des idées en dépend. Il faut savoir :
- combien d'heures par semaine il a, et quand ;
- quel revenu par mois il vise, et pour quand ;
- quels métiers et quelles personnes il connaît, par son travail ou ses proches ;
- ce qu'il sait faire, et ce qu'il refuse : démarcher, emprunter, quitter son emploi.

Pars de ce que sa demande contient. **S'il manque les heures ou le revenu visé pour comparer des idées, ou les métiers qu'il connaît quand il n'a ni idée ni domaine, pose tes questions en un seul message, et attends sa réponse.** Pour le reste, avance : sans échéance, prends 24 mois ; sans précision sur la vente, garde les trois façons. Marque ces valeurs « à confirmer ».

Écris ces moyens dans `idees.yaml`, au format de `references/noter-les-idees.md`. Fais-le avant de lancer un analyste : Claude Code demande alors au fondateur l'accès à ce dossier, dont les analystes auront besoin.

Calcule ensuite le prix que ses moyens exigent :

```bash
uv run <dossier de ce skill>/scripts/comparer_idees.py --dossier <dossier des idées> --seuils
```

Donne-lui ce résultat en une phrase, par exemple : « avec 8 heures par semaine, il te faut des clients à 70 € par mois si tu les visites, 120 € si tu vends à distance ». C'est souvent ce qui écarte le plus d'idées.

## 4. Dresser la carte des opportunités

Suis `references/carte-opportunites.md`, du cadrage au compte rendu. En résumé :
1. un analyste cherche **la demande** : les segments, leurs problèmes, la preuve qu'ils existent et ce que ces clients paient déjà ;
2. tu relis cette demande : tu cherches toi-même le client évident qu'elle oublie, et tu gardes six problèmes au plus, que le domaine peut régler ;
3. un autre analyste cherche **l'offre**, et essaie de prouver que chaque problème est déjà réglé ;
4. le script en déduit le manque et donne un verdict à chaque problème ;
5. tu vérifies les premières lignes, tu écris `carte.md`, et le fondateur choisit ce qu'il veut creuser.

S'il n'a pas de domaine, prends un métier qu'il connaît, ou deux : une seule carte, avec un fichier de demande par métier. La meilleure piste est celle où il peut poser la question à quelqu'un dès cette semaine.

## 5. Réunir trois à cinq idées

Trois ou quatre suffisent le plus souvent. Chaque idée demande une recherche, qui consomme du quota : préviens le fondateur avant d'en lancer plusieurs.

- **Il a choisi des opportunités sur une carte** : tires-en trois à cinq idées, comme le dit la fin de `references/carte-opportunites.md`, et écarte celles que les seuils de prix condamnent.
- **Il a plusieurs idées** : prends les siennes. Au-delà de cinq, demande-lui lesquelles garder, ou écarte d'abord celles que les seuils condamnent, en le disant.
- **Il n'en a qu'une** : une note seule ne dit rien. Compare-la à deux variantes proches, la même solution pour un autre client et un autre problème du même client. Si c'est un domaine plus qu'une idée, propose la carte.

## 6. Faire établir les fiches

Attribue à chaque idée un identifiant court (`devis-artisans`) et une centaine de sources libre : S-100 à S-199 pour la première dans un dossier neuf, S-200 à S-299 pour la suivante. Les numéros sous S-100 sont ceux des repères, et ceux des cartes sont déjà pris.

Lance en parallèle, dans un seul message, un `business:analyste-marche` par idée sans fiche. Chaque consigne contient :
- le chemin complet de la méthode, `references/fiche-idee.md`, qui contient aussi le format ;
- le chemin complet du fichier à écrire, `fiches/<idée>.md` ;
- la plage de sources et la date du jour ;
- l'idée : le client, le problème supposé, l'offre, la zone ;
- si elle vient d'une carte, les chemins complets de sa demande et de son offre, à lire d'abord ;
- les moyens du fondateur qui comptent pour cette idée : ses contacts, ses horaires, ses refus.

Ne leur dis pas laquelle le fondateur préfère : une fiche doit trouver ce qui tuerait l'idée.

**S'il ne manque qu'une fiche**, tu peux l'établir toi-même, avec la même méthode et les mêmes limites. Ne lis alors le web qu'avec `WebSearch` et `WebFetch`, ou l'agent `web-fetch` si tu n'as pas ce dernier : ni `curl`, ni script, même vers un registre public.

## 7. Noter, puis calculer

Lis toutes les fiches, puis `references/noter-les-idees.md`, qui donne les critères et le format. Vérifie au passage ce qui porte le classement : une façon de vendre que le fondateur accepte, le prix d'un produit qui rend le même service, une taille de segment qu'il peut vraiment joindre.

Remplis les chiffres et les notes de `idees.yaml`, puis lance :

```bash
uv run <dossier de ce skill>/scripts/comparer_idees.py --dossier <dossier des idées>
```

Le script refuse un chiffre sans origine, une source inconnue, et une note de 0 ou de 3 sans preuve. Corrige ce qu'il signale en cherchant la preuve ou en baissant la note, jamais en citant une source qui ne dit pas ça.

## 8. Écrire la comparaison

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

## 9. Relire

1. Relance le script : il doit dire que le classement est à jour.
2. Chaque chiffre du texte vient du classement ou d'une fiche.
3. Une taille, un prix ou une règle dit d'où elle vient (S-…), et une phrase rapportée est dans la fiche.
4. La recommandation suit le classement. Si elle s'en écarte, le texte dit pourquoi.
5. Aucun nom de personne : « un gérant de Nantes » suffit.

## 10. Rendre compte

En dix lignes au plus : l'idée à étudier d'abord et sa raison principale, ce que vaut sa préférée, ce qui reste fragile, le test avec ses heures et son seuil, le chemin de `comparaison.md`. Dis que les revenus sont des ordres de grandeur. Termine en lui demandant laquelle il retient. Ne crée aucun projet avant sa réponse, et ne contacte personne à sa place.

## 11. Quand il a choisi

1. Note son choix et la date dans une section « Décision » de `comparaison.md`.
2. Crée le projet avec `/socle:nouveau-projet`.
3. Copie la fiche dans `etudes/fiche-idee.md` du projet. Si l'idée vient d'une carte, copie aussi le dossier de cette carte dans `etudes/opportunites/`. Reporte ensuite leurs sources (sans la seconde ligne s'il n'y a pas de carte) :

   ```bash
   uv run <dossier de ce skill>/../etude-marche/scripts/reporter_sources.py --dossier <projet> <projet>/etudes/fiche-idee.md \
     <projet>/etudes/opportunites/demande*.md <projet>/etudes/opportunites/offre*.md
   ```
4. Écris dans `business/hypotheses.yaml` les chiffres de l'idée et les moyens du fondateur, sous les mêmes noms, au format des conventions du projet. Si tu y reprends un repère, reporte aussi ses sources, et seulement celles-là : même commande, avec `<dossier de ce skill>/references/reperes.md` comme fichier et `--seulement S-003,S-004`.
5. Consigne dans `business/decisions.md` le choix, et les idées écartées avec leur raison.
6. Propose la suite, dans le dossier du projet : `/business:demarrer`, puis le test, puis `/business:etude-marche` si le test est concluant.
