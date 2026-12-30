# Écrire les règles et leurs exemples

Une fonction se décrit par ses règles : ce qui est toujours vrai, ou toujours refusé. Chaque règle se montre par des exemples, et ce qu'on ne sait pas devient une question. C'est l'Example Mapping [1], et les quantités y parlent : beaucoup de questions, le sujet est encore mal connu ; beaucoup de règles, la fonction en cache deux ; beaucoup d'exemples pour une règle, c'est la règle qui en cache deux.

L'exemple suivi ici est fictif : un outil pour des ateliers de réparation de vélos.

## 1. D'où vient une règle

Il est facile d'écrire des règles plausibles que personne n'a dites. C'est le principal danger de ce travail : une supposition bien rédigée se code sans que personne la remarque. Chaque règle dit donc d'où elle vient.

| `D'après :` | Quand | Elle compte comme |
|---|---|---|
| `E-02` | quelqu'un l'a racontée, ou montrée en faisant | racontée |
| `S-014` | une loi, une documentation, un tarif | lue |
| `fondateur, 2026-11-29` | il l'a tranchée, et la date figure dans un journal du projet | décidée |
| `Q-03` | personne ne l'a dite : tu la supposes, et la question est posée | supposée, puis décidée quand la question a sa réponse |
| `M-02` | un motif de `produit/design/systeme.yaml` : tout le produit fait ainsi (défaire, relire avant d'envoyer, liste vide) | commune |
| `bon sens` | personne ne la discuterait : un montant est plus grand que zéro | de bon sens |

- **Relis la note avant de citer un entretien.** E-02 doit avoir dit cela, pas quelque chose d'approchant.
- **La maquette n'est pas une preuve.** Le « avant 18 h » d'un écran est une supposition de la personne qui l'a dessiné.
- **« Bon sens » se mérite.** Si un seul atelier pouvait faire autrement, c'est une question. « On ne promet pas un vélo pour hier » passe. « On ne rend pas un vélo impayé », non.
- **Un motif ne remplace pas une question.** Il dit comment on annule, pas jusqu'à quand ni qui en a le droit.
- **Les origines se cumulent.** `E-02, Q-03` : quelqu'un l'a racontée, et un point reste ouvert. Elle compte alors comme supposée. N'y cite donc que la question dont la réponse changerait cette règle-ci.

## 2. Trouver les règles

Prends les briques du modèle une par une :
- **une commande** : qui a le droit, ce qu'il faut avant, ce qui la refuse et ce que la personne lit alors, ce qui a changé après ;
- **une vue** : ce qui y entre et ce qui n'y entre pas, dans quel ordre, ce qu'on voit quand il n'y a rien ;
- **une politique** : sous quel délai, et ce qui se passe si elle échoue ou se déclenche deux fois.

Passe ensuite cette liste, là où se cachent les cas d'erreur :

| | Par exemple |
|---|---|
| La limite | le jour même, zéro, le dernier de la liste |
| Deux fois | le même geste répété, deux personnes au même moment |
| Trop tard | sur une chose déjà finie, après l'heure |
| En arrière | corriger, annuler : jusqu'à quand, et qui |
| À moitié | payé en partie, deux sur trois |
| Pas le droit | l'apprenti, un autre atelier, un vieux lien |
| En panne | sans réseau, le service d'envoi ne répond pas |
| Le temps | fin de mois, jour férié, changement d'heure |
| Déjà là | ce qui existait avant l'outil |
| Les noms | très longs, accentués, dans un autre alphabet, deux fois le même |

Tout n'y passe pas. Garde ce qui arrivera pendant le test, et ce qui coûterait cher : de l'argent, un message parti à tort, une donnée perdue ou vue par un autre. Le reste tient en une ligne sous « Ce qu'on laisse », dans `domaine.md`.

**De trois à sept règles par fonction.** Au-delà, découpe-la et revois son estimation.

## 3. Écrire un exemple

- **De vraies valeurs** : « Gazelle bleu », 45 €, mercredi 6 janvier. « Un vélo valide » ne montre rien. Reprends celles de la maquette : mêmes noms, mêmes nombres.
- **Les deux côtés de la limite** : le cas qui passe, et celui d'à côté qui ne passe plus. 17 h 59, puis 18 h.
- **Un seul `Quand`**, et de trois à cinq lignes en tout [2].
- **Un `Alors` qui se constate** : ce que la personne voit ou reçoit, pas ce qui est rangé dans une base [2].
- **Ce que la personne fait, pas où elle appuie** [3]. « L'atelier note le vélo », et non « il clique sur Enregistrer » : l'écran changera, pas la règle.
- **L'heure est une donnée** : « Étant donné qu'on est mercredi 6 janvier 2027, à 17 h 59 ». Sans elle, « ce soir » ne se vérifie pas.
- **Les textes exacts**, entre guillemets. Une erreur dit quoi faire. Ce sont les textes de la maquette, ou bien elle est à corriger.
- **Un refus dit aussi ce qui n'a pas changé** : « Alors aucun vélo n'est noté ».
- **Ce qu'un test ne sait pas juger** (quinze secondes au comptoir, lisible en plein soleil) porte `@a-la-main` au-dessus de l'exemple.

Lis-les à voix haute : une personne du métier doit pouvoir dire « chez nous, ce n'est pas comme ça ».

## 4. Poser une question

Une question se pose telle quelle à quelqu'un, et dit ce qu'on fait en attendant.

- **`bloque`** : les fonctions qu'on ne code pas avant la réponse. Réserve-le à ce qui prendrait plus d'une demi-journée à refaire, ou qui se verrait chez un client : ce qu'on enregistre, l'argent, un message qui part, un nombre promis, la loi. Le reste se code avec `en_attendant`, et se corrige.
- **`qui`** : `fondateur` pour un choix, `clients` pour un usage, à poser au prochain rendez-vous, `professionnel` pour le droit, les impôts et les données personnelles.
- **Dix ouvertes au plus** : celles qui changeraient le code.

## 5. Les fonctions sans métier

Se connecter, sauvegarder, mettre en ligne : deux ou trois règles suffisent, rattachées au contexte (`S'applique à : Acces`). Ce sont celles qu'on regrette de ne pas avoir écrites : un atelier ne voit que ses vélos, un lien de connexion ne sert qu'une fois, une sauvegarde a été restaurée pour de vrai.

## 6. `produit/specifications/F-01-noter-un-velo.feature`

Un fichier par fonction, en Gherkin français : une personne le lit, et un outil de test aussi. L'identifiant de la fonction ouvre le nom du fichier et son titre.

```gherkin
# language: fr
Fonctionnalité: F-01 · Noter un vélo en quinze secondes, sur un téléphone
  L'atelier note le vélo pendant que le client le lui tend : ce qui n'est pas indispensable attend.

  Contexte:
    Étant donné qu'on est mercredi 6 janvier 2027, à 9 h

  Règle: R-01 · Un vélo noté a toujours un numéro où prévenir son client
    S'applique à : NoterVelo
    D'après : E-02, Q-01

    Exemple: le numéro est donné
      Quand l'atelier note « Gazelle bleu », au 0470 11 22 56, pour ce soir
      Alors « Gazelle bleu » est en cours, promis pour ce soir

    Exemple: le numéro manque
      Quand l'atelier note « Gazelle bleu » sans numéro
      Alors aucun vélo n'est noté
      Et l'atelier lit « Ajoute un numéro : c'est là que partira le message. »

  Règle: R-02 · Un vélo ne se promet pas pour un jour passé
    S'applique à : NoterVelo
    D'après : bon sens

    Plan du scénario: selon le jour promis
      Quand l'atelier note « Gazelle bleu » pour le <jour>
      Alors le vélo est <résultat>

      Exemples:
        | jour      | résultat |
        | 5 janvier | refusé   |
        | 6 janvier | noté     |

    @a-la-main
    Exemple: au comptoir
      Quand l'atelier note un vélo pendant que le client attend
      Alors il a fini en moins de quinze secondes
```

- **Les mots-clés** collent leurs deux-points, contrairement au français : `Règle:`, `Exemple:`. Sinon, Gherkin y voit un simple texte.
- **`S'applique à`** cite des noms de `domaine.yaml` : une commande, une vue, une politique, un objet-valeur ; un agrégat quand la règle vaut pour toutes ses commandes ; un contexte pour les fonctions sans métier.
- **`Contexte:`** est ici un mot de Gherkin, ce qui est vrai avant chaque exemple. Il n'a rien à voir avec les contextes du modèle.
- **Les règles** se numérotent à la suite dans tout le projet, quelle que soit la fonction. Le script donne le prochain numéro libre.
- **`Plan du scénario:`** quand seules les valeurs changent. Deux exemples écrits valent mieux qu'un tableau de six colonnes.

`Règle` existe dans Gherkin depuis sa version 6 [2]. La plupart des outils de test la lisent, parfois après un réglage : la vague technique vérifiera le sien.

## 7. « Et si… ? »

Le fondateur demande ce qui se passe dans un cas. Un cas, c'est un exemple, pas une réécriture.

1. Une règle le couvre et un exemple le montre : réponds en les citant.
2. Une règle le couvre, sans exemple : ajoute l'exemple.
3. Deux règles se contredisent : dis-le, et propose laquelle l'emporte.
4. Rien ne le dit : propose la règle la plus simple, avec sa question. Dis ce que tu supposes, et ce que coûterait l'inverse.

## D'où vient cette méthode

1. Matt Wynne, [« Introducing Example Mapping »](https://cucumber.io/blog/bdd/example-mapping-introduction/), 2015. Il se pratique à plusieurs, vingt-cinq minutes par sujet, juste avant de développer.
2. Cucumber, [« Gherkin Reference »](https://cucumber.io/docs/gherkin/reference/), et ses [mots-clés en français](https://cucumber.io/docs/gherkin/languages/).
3. Cucumber, [« Writing better Gherkin »](https://cucumber.io/docs/bdd/better-gherkin/) : décrire ce qui se passe, pas l'écran.

Les nombres (sept règles, dix questions, une demi-journée) sont des règles de prudence, pas des mesures.
