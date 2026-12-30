# Le domaine · Panier Juste

> 2026-12-30 · D'après : la première version, les entretiens E-01 à E-07, la maquette et ses essais · Proposition, à valider par le fondateur

## En bref

Le logiciel suit le panier de chaque abonné à chaque distribution : attendu, sauté ou retiré. Le nombre à préparer en est le total. C'est le seul endroit à soigner. La connexion se prend toute faite. F-06 peut se coder tout de suite. F-01 attend la décision sur les reports (Q-01), F-04 la réponse sur le réseau (Q-05).

## Le modèle
<!-- domaine : rempli par specifications.py -->

Le cœur : **Savoir la veille combien de paniers préparer, et lesquels sont partis.**

### Où en est chaque fonction

| Fonction | Règles | D'où elles viennent | Exemples | Heures prévues | État |
|---|---|---|---|---|---|
| [F-01 · Voir combien de paniers préparer, et qui saute cette semaine](specifications/F-01-voir-combien-preparer.feature) | 4 | 1 supposée, 3 de bon sens | 8 | 6 à 12 | à trancher : Q-01 |
| F-02 · Dire « pas cette semaine » depuis un lien reçu par SMS, sans rien installer | — | — | — | 8 à 14 | à détailler |
| F-03 · Noter soi-même une absence dite au marché | — | — | — | 2 à 4 | à détailler |
| [F-04 · Cocher un panier retiré, sur un téléphone](specifications/F-04-cocher-un-retrait.feature) | 4 | 2 supposées, 2 de bon sens | 10 | 4 à 8 | à trancher : Q-05 |
| F-05 · Prévenir celui qui a oublié son panier | — | — | — | — | à détailler |
| [F-06 · Se connecter](specifications/F-06-se-connecter.feature) | 3 | 2 supposées, 1 de bon sens | 10 | 2 à 4 | prête à coder |
| F-11 · Ajouter un abonné à sa ferme | — | — | — | 2 à 4 | à détailler |

### Questions ouvertes

| Question | En attendant | Qui répond | Bloque |
|---|---|---|---|
| Q-01 · Un panier sauté est-il repris la semaine suivante chez vous, et le nombre doit-il le compter ? | non compté (F-08 attend) : chez E-01 et E-06 le nombre sera trop bas | fondateur | F-01 |
| Q-05 · Votre point de retrait capte-t-il le réseau mobile ? | oui : cocher demande du réseau | clients | F-04 |
| Q-07 · Jusqu'à quand un abonné peut-il dire qu'il ne prend pas son panier ? | la veille à 18 h | clients | F-02 |
| Q-08 · Le SMS de la semaine part-il d'un service d'envoi (payant) ou du téléphone du maraîcher ? | rien n'est choisi | fondateur | F-02 |
| Q-02 · Pendant l'essai, l'outil suit-il tous les abonnés de la ferme, ou seulement les vingt ? | tous sont entrés ; seuls vingt reçoivent le lien | fondateur | — |
| Q-03 · Un abonné peut-il prendre des paniers de tailles différentes ? | une seule taille, et un nombre par abonné | clients | — |
| Q-04 · Qui d'autre que vous coche les retraits, et avec quel téléphone ? | plusieurs adresses par ferme, avec les mêmes droits | clients | — |
| Q-06 · Au retrait : un absent vient quand même, ou un panier est repris le lendemain. Que faites-vous ? | rien à cocher pour un absent, ni après le jour même | clients | — |
| Q-09 · Combien de temps garder le nom et le numéro d'un abonné parti ? | effacés 3 mois après son départ | professionnel | — |
| Q-10 · Combien de temps vaut le lien de connexion, et combien de temps reste-t-on connecté ? | lien 15 minutes, à usage unique ; connecté 90 jours | fondateur | — |

### À surveiller

- F-01 : la maquette ne montre pas « Aucun absent pour l'instant. » ; « Aujourd'hui, jeudi, préparez 43 paniers ». Reprends ses mots, ou dis que ces textes restent à y dessiner
- F-04 : la maquette ne montre pas « Pas de réseau : ce panier n'est pas coché. Réessayez. » ; « Pas de retrait aujourd'hui. Prochain : jeudi 7 janvier. ». Reprends ses mots, ou dis que ces textes restent à y dessiner
- F-06 : la maquette ne montre pas « Ce lien ne marche plus. Demandez-en un nouveau. » ; « Si cette adresse est connue, un lien vient de partir. ». Reprends ses mots, ou dis que ces textes restent à y dessiner

### Les contextes

| Contexte | Type | Rôle | Comment |
|---|---|---|---|
| Distribution | cœur | Suit chaque panier d'un abonné, d'attendu à retiré ou sauté | à construire |
| Acces | générique | Reconnaît la personne qui se connecte et sa ferme | avec une connexion par lien envoyé par courriel |

| Amont | Aval | Relation | Ce qui passe |
|---|---|---|---|
| Acces | Distribution | couche anticorruption | l'identifiant de la ferme, rien d'autre |

### Le langage

Les noms du code sont en français.

| Mot | Sens | Contexte | On ne dit pas |
|---|---|---|---|
| abonné | Un foyer qui prend des paniers à une ferme | Distribution | client, utilisateur |
| panier | Ce qui revient à un abonné à une date de distribution | Distribution | commande |
| distribution | Le jour où les paniers sont remis à un point de retrait | Distribution | — |
| sauté | L'abonné a dit qu'il ne le prendrait pas : on ne le prépare pas | Distribution | annulé |
| retiré | Le panier est parti avec l'abonné | Distribution | — |
| à préparer | Les paniers d'une distribution qui ne sont pas sautés | Distribution | — |

### Ce qui se passe

```mermaid
flowchart LR
  subgraph Panier_groupe[Panier]
    SauterPanier[SauterPanier]:::commande --> PanierSaute([PanierSaute]):::evenement
    RetablirPanier[RetablirPanier]:::commande --> PanierRetabli([PanierRetabli]):::evenement
    CocherRetrait[CocherRetrait]:::commande --> PanierRetire([PanierRetire]):::evenement
    DecocherRetrait[DecocherRetrait]:::commande --> RetraitDefait([RetraitDefait]):::evenement
  end
  style Panier_groupe fill:#fff6c9,stroke:#b7a13a,color:#3d3500
  subgraph Abonne_groupe[Abonne]
    AjouterAbonne[AjouterAbonne]:::commande --> AbonneAjoute([AbonneAjoute]):::evenement
  end
  style Abonne_groupe fill:#fff6c9,stroke:#b7a13a,color:#3d3500
  EnvoyerLesLiens_quand(["trois jours avant la distribution, à 18 h"]) --> EnvoyerLesLiens{{EnvoyerLesLiens}}:::politique --> EnvoyerLesLiens_alors["chaque abonné attendu reçoit par SMS le lien de sa semaine"]
  Panier_groupe -.-> APreparer[/APreparer/]:::vue
  Abonne_groupe -.-> APreparer[/APreparer/]:::vue
  Panier_groupe -.-> PageAbonne[/PageAbonne/]:::vue
  Panier_groupe -.-> Retraits[/Retraits/]:::vue
  Abonne_groupe -.-> Retraits[/Retraits/]:::vue
  Panier_groupe -.-> SmsDOubli[/SmsDOubli/]:::vue
  Abonne_groupe -.-> SmsDOubli[/SmsDOubli/]:::vue
  classDef commande fill:#a9d6f5,stroke:#2d7ab3,color:#0b2a42
  classDef evenement fill:#ffc078,stroke:#b8690a,color:#3d2300
  classDef politique fill:#dcc2f2,stroke:#7d4fab,color:#2c1447
  classDef vue fill:#bfe5b8,stroke:#4c8f41,color:#14330e
```

| Étape | Qui | Commande | Agrégat | Événement | Écrans |
|---|---|---|---|---|---|
| P-1, P-2 | l'abonné par son lien, ou le maraîcher | SauterPanier (F-02, F-03) | Panier | PanierSaute : par qui | #ma-semaine, #cest-note, #noter, #semaine-notee, #absence, #semaine-notee-14 |
| P-1, P-2 | l'abonné par son lien, ou le maraîcher | RetablirPanier (F-02, F-03) | Panier | PanierRetabli | #cest-note, #semaine-notee, #semaine-notee-14 |
| P-3 | la personne au point de retrait | CocherRetrait (F-04) | Panier | PanierRetire | #retrait |
| P-3 | la personne au point de retrait | DecocherRetrait (F-04) | Panier | RetraitDefait | #retrait-coche |
| — | le maraîcher | AjouterAbonne (F-11) | Abonne | AbonneAjoute | #abonne-1, #abonne-2, #abonne-3, #abonne-merci |

### Les politiques

| Politique | Quand | Alors | Fonction |
|---|---|---|---|
| EnvoyerLesLiens | trois jours avant la distribution, à 18 h | chaque abonné attendu reçoit par SMS le lien de sa semaine | F-02 |

### Les vues

| Vue | Ce qu'elle montre | Depuis | Écrans | Fonction |
|---|---|---|---|---|
| APreparer | le nombre à préparer à la prochaine distribution, et qui saute | Panier, Abonne, PointDeRetrait | #semaine, #semaine-notee, #semaine-notee-14 | F-01, F-03 |
| PageAbonne | le prochain panier de l'abonné | Panier | #sms-abonne, #ma-semaine | F-02 |
| Retraits | les paniers du jour, ceux qui sont partis et les absents prévus | Panier, Abonne | #retrait, #retrait-coche | F-04 |
| SmsDOubli | le SMS tout prêt pour un panier oublié, envoyé depuis le téléphone | Panier, Abonne | #sms-ouvert, #retrait-ecrit | F-05 |

### Les agrégats

#### Panier

Ce qui revient à un abonné à une date de distribution. D'où il vient : calculé d'après l'abonnement et le jour de distribution ; rien n'est créé d'avance. Il garantit R-05, R-06, R-07, R-08.

- `date` : le jour de la distribution
- `nombre` : combien de paniers, d'après la fiche de l'abonné
- `saute_par` : l'abonné par son lien, ou la ferme, et quand
- cite par leur identité : Abonne

| Commande | si attendu | si sauté | si retiré |
|---|---|---|---|
| SauterPanier | → sauté | refusée | refusée |
| RetablirPanier | refusée | → attendu | refusée |
| CocherRetrait | → retiré | refusée | refusée |
| DecocherRetrait | refusée | refusée | → attendu |

#### Abonne

Un foyer inscrit à un point de retrait. Une simple fiche, sans règle à protéger.

- `nom` : comme le maraîcher l'appelle
- `telephone` : un numéro qui reçoit des SMS
- `nombre_habituel` : paniers par distribution, 1 par défaut
- cite par leur identité : PointDeRetrait

#### PointDeRetrait

Un lieu et son jour de distribution dans la semaine. Une simple fiche, sans règle à protéger. D'où il vient : la ferme, entré par le fondateur (F-11).

- `lieu` : son nom
- `jour` : le jour de la semaine

### Les règles

| Règle | S'applique à | D'après | Exemples |
|---|---|---|---|
| R-01 · À préparer compte les paniers de la distribution qui ne sont pas sautés | APreparer | E-02, Q-01 (supposée) | 2 |
| R-02 · La prochaine distribution est en tête, la suivante de la semaine en dessous | APreparer | bon sens | 2 |
| R-03 · Chaque absence dit qui l'a donnée, la plus récente en haut | APreparer | bon sens | 2 |
| R-04 · La distribution du jour reste en tête jusqu'à minuit | APreparer | bon sens | 2 |
| R-05 · Seuls les paniers à préparer se cochent, les absents sont listés à part | Retraits, CocherRetrait | E-02, Q-06 (supposée) | 2 |
| R-06 · Cocher un panier le retire de ce qui reste, une seule fois | CocherRetrait | E-02, Q-05 (supposée) | 4 |
| R-07 · Une coche se défait tant qu'on est le jour de la distribution | DecocherRetrait | bon sens | 2 |
| R-08 · Les retraits ne s'ouvrent que le jour d'une distribution | Retraits, CocherRetrait | bon sens | 2 |
| R-09 · Une personne ne voit et ne change que les abonnés de sa ferme | Acces | bon sens | 2 |
| R-10 · Un lien de connexion sert une fois, pendant 15 minutes | Acces | Q-10 (supposée) | 5 |
| R-11 · Seule une adresse inscrite pour la ferme reçoit un lien | Acces | Q-04 (supposée) | 3 |

### Les données personnelles

| Donnée | Pourquoi, et jusqu'à quand |
|---|---|
| Abonne · nom | le reconnaître au retrait ; durée à fixer (Q-09) |
| Abonne · telephone | lui écrire ; durée à fixer (Q-09) |

À faire valider par un professionnel.

<!-- fin du domaine -->

## Les choix du modèle

- **Un panier par abonné et par date**, plutôt qu'une absence d'un côté et un retrait de l'autre : un panier ne peut pas être à la fois sauté et retiré. Rien n'est créé d'avance : tant que rien ne lui est arrivé, il se déduit de l'abonnement.
- **La distribution n'est pas un agrégat** : son total est une vue.
- **« Sauté » plutôt qu'« absent » pour le panier** : c'est le panier qu'on ne prépare pas. Les écrans peuvent continuer à dire « absents » pour les foyers.
- **Abonnés et points de retrait sont de simples fiches**, entrées par le fondateur (F-11).

## Ce qu'on laisse

- Abonné une semaine sur deux : compté chaque semaine, à noter absent une fois sur deux.
- Retrait tenu sans réseau : rien n'est coché, la feuille papier sert (Q-05).
- Maquette à compléter : liste « Partis », quantité sur la ligne de retrait, « Noté par la ferme », messages de refus, de liste vide et de connexion.
