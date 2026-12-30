# Dresser la carte des opportunités d'un domaine

Une opportunité réunit quatre choses : un groupe de clients précis, un problème qui leur coûte, de l'argent ou du temps qu'ils y mettent déjà, et un manque dans ce qui existe. La carte montre où les quatre se rencontrent. Ailleurs, elle dit laquelle fait défaut, et c'est souvent ce qui évite de construire un produit que personne n'attend.

Deux analystes travaillent **l'un après l'autre** : le premier établit qui a un problème, le second essaie de prouver qu'il est déjà réglé. Un script en déduit le manque et un verdict. Toi, tu cadres, tu notes, tu vérifies et tu écris.

## 1. Cadrer

La carte va dans `cartes/<domaine>/`, dans le dossier des idées. Choisis un nom court, comme `cartes/auto-ecoles/`.

- **Domaine et zone.** Si la zone manque et que rien ne la laisse deviner, demande-la : sans elle, la recherche n'a pas d'objet. Pour le reste, avance. Les moyens du fondateur servent à comparer des idées, pas à décrire un marché : tu les demanderas à la fin.
- **Un modèle cité** (« comme X ») montre ce que des clients paient ailleurs. Lis deux ou trois de ses pages produit, pas seulement l'accueil, et note dans le cadrage quels problèmes il règle, et pour qui. Cette liste part avec la consigne de la demande. Ce n'est pas une idée à copier : son marché est peut-être déjà servi ici, ou ses clients n'y existent pas.
- **Crée `carte.md` tout de suite**, avec son titre, son en-tête et le cadrage en trois lignes. Claude Code demande alors au fondateur l'accès à ce dossier, dont les analystes auront besoin.
- **Préviens le fondateur** en une phrase : deux recherches se suivent, elles consomment son quota.

## 2. Chercher la demande

Lance un `business:analyste-marche` avec cette consigne :
- le chemin complet de la méthode, `references/chercher-la-demande.md`, qui contient aussi le format ;
- le chemin complet du fichier à écrire, `demande.md` ;
- la date du jour et sa plage de sources : la première centaine libre (S-100 à S-199 dans un dossier neuf) ;
- le domaine, la zone, ses langues, ce que le modèle cité règle ailleurs et pour qui, et ce que le fondateur a exclu.

Un domaine large réunit des clients qui n'ont rien à voir, par exemple des commerces et des hôpitaux. Lance alors deux analystes en parallèle, chacun avec ses clients, son fichier (`demande-<famille>.md`), sa centaine de sources et ses numéros de problèmes (D-01 et suivants, D-11 et suivants). N'en lance pas plus de deux.

**Partage les clients, jamais les raisons d'acheter.** Un même client peut agir parce qu'une règle l'oblige et parce qu'il perd de l'argent. Si un analyste cherche les obligations et l'autre les pertes, ce client tombe entre les deux, et c'est souvent le meilleur.

Ne dis pas ce que tu t'attends à trouver. Quand ils ont fini, contrôle leur travail :

```bash
uv run <dossier du skill>/scripts/cartographier.py --dossier <dossier de la carte>
```

Lis ensuite la demande en entier, avec trois questions :
- **Que manque-t-il ?** Un client évident du domaine, ou un problème que le modèle règle ailleurs et que personne n'a cherché ici. Fais alors ces deux ou trois recherches toi-même, et complète la demande.
- **Le domaine règle-t-il chaque problème ?** Sinon, passe-le dans « Écartés ».
- **Y a-t-il plus de six problèmes ?** Garde ceux où quelqu'un paie ou perd de l'argent, preuve à l'appui, et passe les autres dans « Écartés ». Il faut regarder trois solutions par problème : au-delà de six, l'analyste suivant survole, et aucun manque n'est prouvé.

## 3. Chercher l'offre

Lance **un autre** `business:analyste-marche`, jamais le même : celui qui a trouvé un problème croit facilement que rien ne le règle. Donne-lui :
- le chemin complet de `references/chercher-l-offre.md` et du fichier à écrire, `offre.md` ;
- le chemin complet de la demande, qu'il doit lire d'abord ;
- la date du jour et la plage de sources que le script vient d'indiquer ;
- la zone, ses langues et le modèle cité.

Relance le script : il contrôle l'offre et montre le manque de chaque problème, déduit de ce que les solutions couvrent. Un manque n'est prouvé que si trois solutions au moins ont été regardées, et si l'analyste ne signale aucun angle mort. S'il en signale un sur un problème qui compte, deux recherches suffisent souvent à le lever : fais-les avant de noter.

## 4. Noter

Écris `notes.yaml`, avec trois notes par problème. Prends la grille de `noter-les-idees.md`, pour que ces notes resservent aux idées :

```yaml
notes:
  D-01:
    probleme: {note: 3, confiance: moyenne, raison: "deux ou trois fois par semaine, 45 € à chaque fois [S-103] [S-104]"}
    paiement: {note: 2, confiance: moyenne, raison: "paient déjà un logiciel de planning, de 39 à 89 € [S-104]"}
    acces: {note: 2, confiance: moyenne, raison: "annuaire de la fédération [S-102]"}
```

- **Note critère par critère**, pas problème par problème, et avant de voir le verdict.
- **`probleme`** : un problème déduit vaut 2 au plus. Une règle que personne ne contrôle vaut 1.
- **`paiement`** : ce qui compte est ce que **ces clients** paient. Le prix qu'une banque accepte ne dit rien de ce que paierait un artisan. Un prix affiché par un vendeur montre une offre, pas un achat.
- **`acces`** : sans contact connu du fondateur, 2 au plus. Peu sûre, cette note n'empêche pas une opportunité : elle dépend de lui, pas du marché.

Le manque ne se note pas. S'il te semble faux, c'est une ligne de l'offre qui l'est : vérifie-la.

## 5. Vérifier ce qui porte la carte

Relance le script, puis prends les deux ou trois premières lignes. Pour chacune, ouvre toi-même la preuve du problème, et la page de la solution la plus proche, avec `WebFetch` ou l'agent `web-fetch`. Demande-toi si un vendeur est cité comme s'il était un client, et si le manque vient d'une page lue trop vite. C'est sur ces lignes que le fondateur va engager des mois.

Une preuve qui ne tient pas se corrige dans la demande ou l'offre, puis dans les notes, et le script se relance. Si une page ne s'ouvre pas, dis-le dans la carte.

## 6. Écrire la carte

Complète `carte.md`, laisse les deux lignes de la carte, puis relance le script, qui les remplit.

```markdown
# Où sont les opportunités ? · <domaine, zone>

> AAAA-MM-JJ · Faits : `demande.md` et `offre.md` · Notes : `notes.yaml`

## En bref
Les segments à regarder d'abord, combien ils sont et pourquoi, en trois ou quatre phrases. Ce qui est déjà pris. Ce qui reste fragile.

## La carte
<!-- carte : remplie par cartographier.py -->
<!-- fin de la carte -->

## Les meilleures opportunités
### 1. <Segment> : <le problème en quelques mots>
- **Le problème** : ce qui se passe, combien de fois, ce qu'il coûte, et comment on le sait
- **Ce qu'ils paient aujourd'hui** : …
- **Le manque** : ce que les solutions les plus proches laissent de côté
- **Pourquoi maintenant** : ce qui vient de changer pour eux, ou « rien »
- **Pourquoi personne ne l'a comblé** : …
- **Ce qui peut bloquer** : …
- **Ce qu'on pourrait leur proposer** : une ou deux idées, en une phrase chacune
- **Comment le vérifier** : à qui parler, quoi observer, en deux semaines au plus

## Ce qu'il vaut mieux laisser
Les pistes suspectes, disputées ou écartées qui paraissaient évidentes, et pourquoi.

## Ce que cette carte ne dit pas
```

- **Trois opportunités au plus**, prises dans l'ordre du script. Deux problèmes du même segment qu'un seul produit réglerait n'en font qu'une.
- **Dis combien de clients chacune compte.** Dix grands comptes et cinq mille artisans ne se vendent ni de la même façon, ni par la même personne. Si les premières lignes n'ont que quelques dizaines de clients, montre aussi la meilleure de celles qui en ont des milliers, avec son verdict, même s'il est moins bon.
- **Aucune n'est prouvée ?** Dis-le dès « En bref ». Montre alors les meilleures « à vérifier », avec la preuve qui manque et la façon de l'obtenir.
- **« Pourquoi personne ne l'a comblé » a toujours une réponse** : marché trop petit, clients difficiles à joindre, règle récente, barrière à l'entrée, ou personne pour payer. Si tu n'en trouves pas, écris-le : c'est le doute principal.
- **Un point de droit** porte « À faire valider par un professionnel ».
- **900 mots au plus** hors tableaux. Les détails sont dans la demande et l'offre.

Relis : chaque chiffre a sa source (S-…), une estimation est dite comme telle, et rien n'affirme que « personne ne fait » quelque chose au-delà des solutions regardées.

## 7. Rendre compte

En quinze lignes au plus, en le tutoyant :
- les segments à regarder d'abord : qui, combien, quel problème, quel manque, et la solidité de la preuve ;
- ce qui est déjà pris ou suspect, surtout si c'était l'idée de départ du fondateur ;
- la limite : la carte vient du web, aucun client n'a encore parlé ;
- le chemin de `carte.md`.

Termine en lui demandant quelle opportunité il veut creuser et, si tu ne les as pas, ses moyens : heures par semaine, revenu visé et pour quand, contacts dans ces métiers, ce qu'il refuse. S'il t'a demandé de choisir seul, prends les premières et continue.

## 8. Passer des opportunités aux idées

Une opportunité dit qui a un problème. Une idée dit ce qu'on lui vend. Pour chaque opportunité retenue, propose une ou deux idées, trois à cinq en tout, en commençant par la plus petite chose qui règle le problème : un outil, une vérification à l'unité, un service assisté par un logiciel, un module pour un logiciel que ces clients ont déjà.

Reprends ensuite le skill à « Réunir trois à cinq idées ». Les notes `probleme`, `paiement` et `acces` de la carte passent dans `idees.yaml` avec leur raison. Pour `place`, pars du manque calculé, et baisse-le si l'idée ne comble qu'une partie du manque.
