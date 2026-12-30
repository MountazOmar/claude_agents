# Modéliser le métier

Le DDD (Domain-Driven Design) sert à une chose : que le code dise la même chose que les gens du métier, là où ils ont des règles. Ailleurs, il coûte sans rien rapporter [1]. Une première version a donc un cœur, petit. Le reste se prend tout fait, ou se réduit à une fiche.

L'exemple suivi ici est fictif : un outil pour des ateliers de réparation de vélos.

## 1. Raconter ce qui se passe

C'est un Event Storming à une personne [2]. Suis le parcours de `fonctions.yaml`, étape par étape, et note :

1. **L'événement** : ce qui vient de se passer, au passé, et dont le métier se soucie. « Vélo noté », « vélo prêt », « vélo rendu ». Pas « statut modifié » ni « fiche enregistrée » : personne ne dit cela dans un atelier.
2. **La commande** : ce que quelqu'un a voulu faire juste avant. Nomme l'intention, « changer la date promise », pas « modifier le vélo », qui ne dit ni ce qui est permis, ni pourquoi.
3. **La politique** : ce qui suit tout seul. « Dès qu'un vélo est prêt, le message au client est écrit. » Elle part d'un événement ou d'une heure.
4. **La vue** : ce que la personne regarde pour décider.
5. **La question** : là où tu hésites. Écris-la et avance. Ne l'arbitre pas en silence.

Relis ensuite ce récit avec quatre soupçons :

- **Le contraire** : le vélo noté par erreur, le client qui change d'avis.
- **Le silence** : ce qui n'arrive jamais. Que devient un vélo que personne ne vient chercher ?
- **Le premier jour** : qui entre les quarante vélos déjà là ? Une chose que rien ne crée est une fonction oubliée.
- **L'autre personne** : l'apprenti, le client. Que peuvent-ils faire, que doivent-ils voir ?

Un nombre qu'on promet mérite un cinquième regard : **refais le calcul avec ce que chacun a raconté**. Si deux ateliers sur trois comptent aussi les vélos en attente d'une pièce, « trois à rendre ce soir » sera faux chez eux, même bien codé.

## 2. Choisir les mots

Le langage commun (*ubiquitous language*) est la liste des mots du métier, chacun avec un seul sens. Les conversations, les écrans, les règles et le code l'emploient tel quel [3].

- **Prends ceux des entretiens**, pas ceux d'un logiciel. S'il y en a deux pour la même chose, garde le plus courant et range l'autre dans `pas`.
- **Un mot, deux sens ?** « Vélo » désigne l'objet, et le travail à faire dessus. Donne deux mots, « vélo » et « réparation ». Si les deux sens appartiennent à des gens différents, ce sont plutôt deux contextes [4].
- **Dix à quinze mots suffisent** : ceux qui portent une règle, ou qu'un nouveau venu comprendrait de travers.
- **Le code dit les mêmes.** Traduire oblige à tenir deux langages, et à se tromper entre les deux. Par défaut, les noms sont donc ceux du métier, sans accents : `Reparation`, `MarquerPret`. Les mots de la technique gardent les leurs. Si du code existe déjà, suis sa langue, et note l'équivalent dans `code`.
- **La maquette aussi.** Si elle dit autre chose, c'est elle, ou le langage, qu'il faut corriger.

## 3. Tracer les contextes

Un contexte délimité (*bounded context*) est l'endroit où un mot n'a qu'un sens, et où un seul modèle vaut.

| `type` | Ce que c'est | Ce qu'on en fait |
|---|---|---|
| `coeur` | Ce pour quoi les clients paient | Le modèle soigné, et ton temps |
| `soutien` | Nécessaire, sans te distinguer | Le plus simple possible |
| `generique` | Ce qu'ont tous les logiciels : connexion, paiement, envoi de SMS | Un service existant, dit dans `avec` [3] |

- **Un seul contexte à construire suffit presque toujours** à une première version ; deux au plus. Sépare quand un mot change de sens, ou quand d'autres gens décident des règles. Un écran de plus ou une fonction de plus n'est pas une raison.
- **Un contexte n'est pas un serveur.** Ce sont des dossiers dans la même application : un découpage raté s'y corrige sans rien déployer.
- **Entre deux contextes**, dis qui dépend de qui, et ce qui passe. L'amont impose ses mots, l'aval s'en arrange. Trois relations suffisent d'habitude :
  - `couche anticorruption` : on traduit le vocabulaire d'un service dans le nôtre, à un seul endroit. C'est le choix par défaut avec un service extérieur ;
  - `conformiste` : on prend ses mots tels quels ;
  - `client-fournisseur` : les deux sont à toi, et l'amont fait ce dont l'aval a besoin.

  Le script accepte aussi `partenariat`, `noyau partagé`, `service ouvert` et `langage publié` [5].

## 4. Trouver les agrégats

Un agrégat est ce qui doit changer d'un seul coup pour que ses règles restent vraies. Pars des règles, pas des tables ni des écrans.

- **« Qu'est-ce qui serait faux si l'un changeait sans l'autre ? »** Ce qui répond va ensemble. Le reste se sépare.
- **Petit.** Une réparation est un agrégat. « L'atelier et tous ses vélos » n'en est pas un : deux personnes qui notent un vélo au même moment se bloqueraient.
- **Une commande change un seul agrégat** [6]. Le format l'impose : chaque commande est rangée sous le sien.
- **Les autres se citent par leur identité**, dans `cite`, sans être contenus.
- **Une règle en touche deux ?** À qui revient-il de tout remettre d'accord ? À la personne qui fait le geste : c'est sans doute un seul agrégat. À quelqu'un d'autre, ou au logiciel : l'un réagit à l'autre par une politique, un peu plus tard [7].
- **Un total n'est pas un agrégat.** « Trois vélos à rendre ce soir » est une vue, recalculée.
- **Ce qui se répète se calcule.** Les créneaux d'ouverture se déduisent des horaires de l'atelier ; seul un écart s'enregistre, comme une fermeture. Un traitement qui crée chaque nuit ce qui viendra ajoute une panne possible, et personne dans le métier ne le raconte.
- **Aucune règle à garder ?** C'est une fiche : `simple: true`. On ajoute, on corrige, on retire, et c'est tout.
- **Unique parmi tous** (« un seul compte par adresse ») : aucun agrégat ne voit les autres. Écris la règle sur le contexte ; la base de données la garantira.

**Les états.** Donne la liste, puis dis pour chaque commande d'où elle part (`de`) et où elle mène (`vers`). Le script en tire les gestes refusés. Chacun est un cas d'erreur à prévoir : soit la personne lit quelque chose, soit le geste ne lui est pas proposé. Un état dont on ne sort plus mérite une question : est-ce vraiment fini ?

**Les objets-valeurs** (*value objects*) : un montant, un numéro, un créneau. Deux valeurs égales se remplacent l'une l'autre. Leur règle s'écrit là, une fois pour toutes : « un numéro qui reçoit des SMS ».

**Les données personnelles.** Pour chacune, dis dans `personnelles` pourquoi on la garde et jusqu'à quand. Si tu ne trouves pas pourquoi, ne la garde pas.

## 5. Ce qui n'a pas sa place ici

Ni langage de programmation, ni tables, ni routes d'API, ni arborescence : la vague technique en décidera. Dépôts (*repositories*) et cas d'utilisation ne se listent pas non plus, ils se déduisent du modèle : un dépôt par agrégat, un cas d'utilisation par commande. Ni microservices, ni *event sourcing*, ni bases séparées pour lire et pour écrire. Un événement du domaine est un fait du métier : il n'oblige pas à tout enregistrer sous forme d'événements. Si le fondateur y tient, demande-lui quelle règle ou quelle charge le justifie, et consigne sa réponse.

## 6. `produit/domaine.yaml`

```yaml
coeur: "Savoir à tout moment quels vélos sont prêts, et que leur client le sache aussi"
langue_du_code: fr             # fr | en

contextes:
  Atelier:
    type: coeur                # coeur | soutien | generique
    role: "Suit chaque vélo confié, de son arrivée à sa remise"
  Acces:
    type: generique
    role: "Reconnaît l'atelier qui se connecte"
    avec: "une connexion par lien envoyé par courriel"
    fonctions: [F-04]          # celles qui n'ont ni commande ni vue dans le modèle

relations:                     # inutile avec un seul contexte
  - {amont: Acces, aval: Atelier, type: couche anticorruption, passe: "l'identifiant de l'atelier, rien d'autre"}

langage:                       # contexte, puis mot : sens
  Atelier:
    réparation: {sens: "Un vélo confié à l'atelier, de son arrivée à sa remise", pas: [ticket, dossier]}
    prêt: {sens: "Le vélo peut repartir, que son client soit prévenu ou non", pas: [terminé]}
    promis: "Le jour où l'atelier a dit que le vélo serait prêt"

agregats:
  Reparation:
    contexte: Atelier
    est: "un vélo confié, de son arrivée à sa remise"
    donnees:
      velo: "sa marque et sa couleur, en quelques mots"
      telephone: "NumeroJoignable"
      promis_le: "une date"
    personnelles:              # parmi ses donnees : pourquoi, et jusqu'à quand
      telephone: "prévenir le client ; effacé 3 mois après la remise"
    etats: [en cours, prêt, rendu]
    commandes:
      NoterVelo: {fonction: F-01, qui: "l'atelier", vers: en cours, donne: VeloNote, ecrans: [noter, noter-erreur, premier-jour]}
      MarquerPret: {fonction: F-02, qui: "l'atelier", de: en cours, vers: prêt, donne: {VeloPret: "l'heure"}, ecrans: [velo]}
      RendreVelo: {fonction: F-02, qui: "l'atelier", de: [en cours, prêt], vers: rendu, donne: VeloRendu, ecrans: [velo]}

valeurs:
  NumeroJoignable: "un numéro qui reçoit des SMS, gardé au format international"

politiques:
  PreparerMessage: {fonction: F-03, quand: VeloPret, alors: "le message au client est écrit, l'atelier l'envoie de son téléphone"}

vues:
  VelosDuJour: {fonction: F-02, montre: "les vélos promis pour aujourd'hui ou en retard, le plus ancien d'abord", depuis: [Reparation], ecrans: [atelier]}

questions:
  Q-01: {demande: "Un client sans téléphone peut-il laisser son vélo ?", en_attendant: "non, le numéro est obligatoire", qui: fondateur, bloque: []}
```

- **Les noms** iront dans le code : une majuscule, ni accent ni espace. Chacun ne sert qu'une fois, même entre un contexte et un agrégat. Un texte tient en 160 caractères.
- **Chaque commande, politique et vue réalise une fonction** `v1`, ou faite à la main avec l'aide du logiciel. Le même geste, fait par deux personnes ou à deux endroits, reste une seule commande : `fonction: [F-01, F-02]`. Ce qui attend ne se modélise pas.
- **`de` absent** : la commande crée l'agrégat. **`vers` absent** : l'état ne change pas. Sans `etats`, ni l'un ni l'autre.
- **`donne`** : l'événement, ou `{Evenement: "ce qu'il porte"}` quand il transporte une donnée utile plus loin.
- **`quand`** cite un événement, ou une heure en toutes lettres (« chaque lundi à 18 h »). **`alors`** cite une commande, qui n'a alors pas besoin de `qui`, ou dit ce qui se passe.
- **`vient_de`** : d'où vient un agrégat qu'aucune commande ne crée, comme « la liste du client, entrée à la main (F-07) » ou « calculé d'après les horaires de l'atelier ». Il commence alors dans le premier de ses `etats`.
- **`cite: [Client]`** : les autres agrégats qu'il connaît par leur identité.
- **`ecrans`** : les identifiants de la maquette, si elle existe.
- **Une question** qui a sa réponse la garde, avec sa date : `reponse: "oui, avec une adresse"`, `le: 2027-01-08`. Un identifiant ne change jamais et ne ressert jamais.

## 7. `produit/domaine.md`

Six cents mots au plus, hors de ce que le script remplit. Ne recopie pas ses tableaux.

```markdown
# Le domaine · <projet>

> AAAA-MM-JJ · D'après : <ce que tu as lu> · Proposition, à valider par le fondateur

## En bref
<Ce que fait le logiciel, dit avec les mots du métier. Ce qu'on construit avec soin, ce qu'on prend tout fait. Ce qui peut se coder maintenant, et ce qui l'empêche ailleurs.>

## Le modèle
<!-- domaine : rempli par specifications.py -->
<!-- fin du domaine -->

## Les choix du modèle
<Trois à cinq : une frontière, un agrégat, un mot préféré à un autre. Pour chacun, l'autre possibilité, et le fait qui ferait changer d'avis.>

## Ce qu'on laisse
<Les cas vus et non traités, une ligne chacun, avec ce qui arrivera s'ils se présentent.>
```

## D'où vient cette méthode

1. Microsoft, [« Design a DDD-oriented microservice »](https://learn.microsoft.com/en-us/dotnet/architecture/microservices/microservice-ddd-cqrs-patterns/ddd-oriented-microservice) : le DDD là où les règles du métier comptent, plus simple ailleurs.
2. Alberto Brandolini, [« Introducing Event Storming »](https://ziobrando.blogspot.com/2013/11/introducing-event-storming.html), 2013, et le [glossaire de DDD Crew](https://github.com/ddd-crew/eventstorming-glossary-cheat-sheet). L'atelier d'origine réunit plusieurs personnes : seul, on y perd leurs désaccords, d'où l'importance des questions.
3. Eric Evans, [*Domain-Driven Design Reference*](https://www.domainlanguage.com/wp-content/uploads/2016/05/DDD_Reference_2015-03.pdf), 2015 : un langage commun jusque dans le code, un cœur petit et soigné, des solutions toutes faites pour le générique.
4. Martin Fowler, [« Bounded Context »](https://martinfowler.com/bliki/BoundedContext.html), 2014 : le même mot, « compteur », avec un sens différent d'un service à l'autre.
5. DDD Crew, [« Context Mapping »](https://github.com/ddd-crew/context-mapping).
6. Vaughn Vernon, [*Effective Aggregate Design*, partie I](https://www.dddcommunity.org/wp-content/uploads/files/pdf_articles/Vernon_2011_1.pdf), 2011 : des agrégats petits, un seul modifié à la fois.
7. Vaughn Vernon, [partie II](https://www.dddcommunity.org/wp-content/uploads/files/pdf_articles/Vernon_2011_2.pdf), 2011 : la question « à qui revient ce travail ? » lui vient d'Eric Evans.

Les nombres (deux contextes, quinze mots) sont des règles de prudence pour une personne seule, pas des mesures.
