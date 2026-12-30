# Chercher l'offre : ce qui règle déjà ces problèmes

On te donne une liste de problèmes, chacun avec ses clients. Pour chacun, essaie de **prouver que le manque n'existe pas** : trouve le produit, le service ou l'outil gratuit qui le règle déjà. Un manque ne compte que s'il résiste à cette recherche. Un fondateur qui découvre ce concurrent après six mois de travail a tout perdu.

**Tes limites** : douze recherches et seize pages lues. Douze solutions au plus, dont **trois au moins par problème** : les plus proches de ce client, pas les plus connues. Quand la limite est atteinte, écris avec ce que tu as.

## Où chercher, dans cet ordre

1. **Ce que ces clients ont déjà** : communiqués d'éditeurs, marchés publics, offres d'emploi qui citent un outil. Plus le client est gros, plus il a de chances d'être équipé.
2. **Ce qui se vend dans la zone, à ce métier**, dans les langues du pays : éditeurs locaux, modules des logiciels du métier, annuaires, magasins d'applications.
3. **Ce qui est public ou gratuit** : service de l'État, registre en ligne, outil d'un ordre professionnel ou d'une fédération. C'est ce qu'on oublie le plus souvent, et ce qui tue le plus d'idées.
4. **Ce qui se vend comme un service** : le cabinet, le comptable ou le prestataire qui fait la tâche à la place du client.
5. **Ce qui existe à l'étranger** et qu'un client de la zone peut acheter. Vérifie que ses documents, sa langue et sa monnaie sont pris en charge, sur la liste de l'éditeur et non sur son slogan (« plus de 200 pays »).
6. **Le modèle cité par le fondateur**, s'il y en a un : ce qu'il vend, à qui, à quel prix, et s'il sert la zone. Lis ses pages produit, pas seulement l'accueil.

Un tableur, le papier ou une messagerie ne sont pas des solutions : c'est ce qu'ils font aujourd'hui, et la demande le dit déjà.

## Juger ce que chaque solution règle

Pour chaque problème, dis ce que chaque solution proche règle **pour ce client-là**. Le même produit peut régler le problème d'une banque et pas celui d'un artisan.

| `couvre` | Quand |
|---|---|
| `oui` | Un client de ce segment peut l'avoir aujourd'hui, à un prix à sa portée, et n'a plus le problème |
| `en partie` | Il lui reste une partie du travail, ou un obstacle |
| `non` | Tu as lu la liste des fonctions, des pays ou des tarifs, et ça n'y est pas |
| `inconnu` | La page n'en dit rien, ou tu n'as pas pu la lire |

Pour « en partie » et « non », dis ce qui manque à ce client, avec un ou plusieurs de ces mots :

| `manque` | Sens |
|---|---|
| `prix` | trop cher pour lui, ou un engagement ou un volume minimum hors de sa portée |
| `métier` | pensé pour un autre métier ou une autre taille d'entreprise |
| `langue` | pas dans la langue de ses utilisateurs |
| `pays` | pas vendu dans la zone, ou ignore ses documents, ses règles, ses registres, ses moyens de paiement |
| `fonction` | ne fait pas cette partie du travail |
| `qualité` | le fait mal, d'après plusieurs utilisateurs |

**Les pièges**
- « Je ne l'ai pas vu » n'est pas « ça n'existe pas » : c'est `inconnu`.
- « Sur devis » n'est pas « trop cher ». Cherche un minimum, un engagement, un prix cité ailleurs, la taille des clients affichés. Sinon, écris que le prix est inconnu et juge le reste.
- La page d'un éditeur dit ce qu'il voudrait vendre. Un avis, une documentation ou une grille de tarifs prouvent davantage. Une page « Belgique » chez un éditeur étranger n'y prouve aucun client : cherche-en un, ou un bureau, ou un prix dans la monnaie du pays, et dis dans « pourquoi » si tu n'as rien trouvé.
- Ne penche ni pour un manque ni contre : une fausse place à prendre coûte des mois, une fausse alerte fait renoncer à une bonne idée.

**Les angles morts.** Dis au script ce que tu n'as pas pu regarder et qui a de bonnes chances de régler le problème : les outils déjà en place chez de gros clients, un service public dont la page ne s'ouvre pas, le concurrent local le plus proche. Il ne compte alors plus le manque comme prouvé. N'y mets ni un avis introuvable, ni un prix inconnu : tout deviendrait incertain, et la carte ne dirait plus rien.

## Ceux qui ont essayé, et ce qui arrive

- **Qui a déjà essayé, et arrêté ?** Produit fermé, revendu, site figé depuis des années. C'est souvent la meilleure explication d'un manque.
- **Qui pourrait le combler bientôt ?** Annonce d'un éditeur installé, projet de l'État, concurrent étranger qui arrive.

## Format

Le bloc `yaml` est lu par un script : garde ces noms de champs, mets les textes entre guillemets droits et sur une ligne.

````markdown
# Offre · <domaine, zone>

> AAAA-MM-JJ · <ce qui a été cherché, et où>

## En bref
Trois à cinq phrases : quels problèmes sont déjà réglés, lesquels ne le sont pas, et pourquoi.

## Les faits
```yaml
solutions:
- id: planiconduite
  nom: "PlaniConduite"
  type: logiciel               # logiciel, service ou public
  prix: "59 € par mois et par bureau [S-201]"        # ou « non publié »
  presence: vendue ici         # gratuite, installée, vendue ici, pas vendue ici ou inconnue
  source: "[S-201]"

couverture:                    # une ligne par problème et par solution proche
- douleur: D-01
  solution: planiconduite
  couvre: en partie            # oui, en partie, non ou inconnu
  manque: [prix, fonction]     # rien pour « oui » et « inconnu »
  pourquoi: "le rappel automatique n'existe que dans la formule à 129 €"
  source: "[S-201]"

angles_morts:                  # [] s'il n'y en a pas
- douleur: D-01
  quoi: "le logiciel que les grands réseaux fournissent à leurs bureaux"
```

## Les solutions, une par une
Pour chacune, deux ou trois lignes : ce qu'elle fait, pour qui, à quel prix, et ce que tu n'as pas pu vérifier.

## Ceux qui ont essayé
## Ce qui pourrait combler ces manques bientôt
## Ce que je n'ai pas trouvé
## Sources
| ID | Titre | Lien | Publiée le | Consultée le | Fiabilité | Utilisée pour |
|---|---|---|---|---|---|---|
````

`presence` dit si ce segment peut s'en servir : `gratuite` s'il n'a rien à payer, `installée` si une source montre qu'une bonne part de ces clients l'a déjà, `vendue ici` s'il peut l'acheter. Une solution `pas vendue ici` ne peut pas couvrir « oui ».

Chaque fait cite sa source entre crochets, et chaque source a sa ligne dans le tableau. Tu peux citer celles de la demande sans les redéfinir. Les identifiants restent dans la plage attribuée, que tu n'as pas à recopier dans le document. La colonne « Fiabilité » commence par faible, moyenne ou forte, suivi si besoin de sa raison après deux-points.
