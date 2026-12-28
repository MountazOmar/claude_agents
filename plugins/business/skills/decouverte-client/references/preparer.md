# Préparer les entretiens : le kit

Quatre fichiers dans `etudes/clients/`. Dans les modèles, écris l'identifiant d'entretien `E-NN` : un vrai identifiant (E-01) serait pris pour la citation d'un entretien qui n'existe pas encore.

## plan-entretiens.md

````markdown
# Plan d'entretiens · <nom du projet>

> <AAAA-MM-JJ> · Décision à éclairer : <aller plus loin, choisir une cible, fixer un prix…>

## Hypothèses testées

| # | Hypothèse (nom dans hypotheses.yaml) | Confirmée si… | Infirmée si… | Questions du guide |
|---|---|---|---|---|
| H1 | … (`nom_hypothese`) | seuil chiffré, fixé avant les entretiens | … | Q3, Q4 |

Pour chaque seuil, dire s'il vient de l'étude de marché ou s'il est proposé ici.

## Qui interroger

| Profil | Pourquoi lui | Nombre visé | Où le trouver |
|---|---|---|---|

Critères d'inclusion et d'exclusion : par exemple, la personne qui décide de l'achat, une structure en activité.

## Calendrier

Trois semaines en général :
- **Semaine 1** : recrutement et trois premiers entretiens, puis ajustement du guide.
- **Semaines 2 et 3** : la suite des entretiens.
- **Point d'étape après cinq entretiens.**

## Prise de contact

Messages prêts à envoyer, courts et honnêtes, qui ne vendent rien :
- un message écrit (courriel, messagerie, réseau professionnel) ;
- un script d'appel ou de visite ;
- une relance.

Écris-les dans les langues de la cible. Marque « à relire par un locuteur natif » ceux qui sont écrits dans une langue que tu maîtrises moins bien.

## Règles de conduite

Consentement, pseudonymisation, coordonnées dans `contacts.prive.md`, jamais de faux prétexte (voir la méthode).

## Après chaque entretien

Copier `fiche-entretien.md` dans `entretiens/E-NN.md`, la remplir dans les 24 heures, puis relancer la découverte client une fois les entretiens faits.
````

## guide-entretien.md

Le script de l'entretien, minuté sur 20 à 30 minutes :

1. **Introduction**, mot à mot : qui l'on est, pourquoi l'on fait ces entretiens, la durée, le fait qu'on ne vend rien et que les réponses restent anonymes, la demande d'accord pour les notes.
2. **Mise en contexte** : deux ou trois questions sur l'activité de la personne.
3. **Questions numérotées (Q1, Q2…)**, groupées par thème (problème, solutions actuelles, argent, décision d'achat), chacune reliée à une ou plusieurs hypothèses (H1…), avec ses relances.
4. **Clôture** : recommandations d'autres personnes à interroger, accord pour revenir vers elle, et, selon la douleur exprimée, une demande d'engagement concrète.
5. **Un encadré « À ne pas faire »** : présenter l'idée avant la fin, demander « utiliseriez-vous… », demander « combien paieriez-vous… », poser des questions orientées.

## fiche-entretien.md

Le modèle de notes, sans aucun champ de nom ni de coordonnées :

````markdown
# E-NN · <profil en quelques mots, sans nom>

- **Date** : AAAA-MM-JJ · **Durée** : … · **Mode** : visite, appel ou visio · **Mené par** : …
- **Profil** : rôle, type et taille de la structure, ville, ancienneté
- **Canal de recrutement** : …

## Faits marquants

## Citations, mot pour mot

## Problèmes évoqués

| Problème | Fréquence | Coût (temps, argent) | Intensité, de 1 à 5 |
|---|---|---|---|

## Outils et dépenses actuels

## Signaux d'achat et engagement obtenu

Aucun, recommandation d'un contact, rendez-vous de démonstration, pilote, lettre d'intention ou préachat.

## Hypothèses

| # | Confirme, infirme ou ne tranche pas | Preuve : fait ou citation |
|---|---|---|

## Surprises
````

## recrutement.md (écrit par l'agent `chercheur-client`)

````markdown
# Recrutement · <nom du projet>

> <AAAA-MM-JJ> · Profils recherchés : … · Zone : …

## Canaux

| Canal | Ce qu'il apporte | Comment l'aborder | Lien | Consulté le |
|---|---|---|---|---|

## Par où commencer

Les trois canaux les plus prometteurs, dans l'ordre, et pourquoi.

## Conseils pratiques

Moments où joindre la cible, taux de réponse à prévoir, comment obtenir des recommandations en chaîne.
````

Les liens figurent directement dans le tableau, avec leur date de consultation : ce fichier sert à agir, et ses chiffres, comme la taille d'un groupe, n'entrent dans aucun calcul. Il ne nomme aucune personne : des organisations, des annuaires et des groupes, pas des particuliers.
