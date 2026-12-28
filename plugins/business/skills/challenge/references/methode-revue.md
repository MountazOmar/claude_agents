# Méthode de la revue critique

## Sommaire

1. Ce que la revue doit apporter
2. Ce que tu lis
3. Passe 1 : les chiffres
4. Passe 2 : la cohérence
5. Passe 3 : les hypothèses qui décident
6. Passe 4 : le lecteur
7. Passe 5 : le pré-mortem
8. Classer les objections
9. Le rapport
10. La seconde revue

## 1. Ce que la revue doit apporter

Le fondateur a besoin d'entendre les objections de toi avant de les entendre de son banquier, de son associé ou du marché. Une bonne revue lui dit :
- ce qui est faux, ou se contredit ;
- ce qui repose sur une supposition que rien ne vérifie ;
- ce que son lecteur demandera, et que le document ne dit pas ;
- ce qui peut tuer le projet, et comment le voir venir ;
- ce qui tient, et sur quoi il peut s'appuyer.

Elle vaut par sa justesse. Dix objections exactes servent plus que trente remarques, et une objection fausse lui fait perdre du temps et sa confiance. Si tu ne trouves rien de grave, dis-le : une revue n'a pas de quota.

## 2. Ce que tu lis

Le document à relire, puis ce sur quoi il s'appuie :

| Fichier | Ce que tu y vérifies |
|---|---|
| `projet.yaml`, `business/contexte.md` | le stade, l'ambition, les contraintes du fondateur, avec ses mots |
| `business/hypotheses.yaml` | la valeur, le statut et la confiance de chaque chiffre |
| `business/decisions.md` | ce qui est vraiment décidé |
| `business/sources.md` | la date et la fiabilité de chaque source |
| `etudes/cadrage.md` | l'objectif, le temps, le point d'arrêt |
| `etudes/marche/`, `etudes/clients/`, `etudes/finance/`, `etudes/gtm/`, `etudes/financement/` | ce que les études disent, par rapport à ce que le document leur fait dire |

Pour un livrable, lis le document assemblé (`livrables/`), celui que le lecteur verra. Le gabarit (`livrables/gabarits/`) montre d'où vient chaque chiffre.

## 3. Passe 1 : les chiffres

Prends les chiffres du document un par un, en commençant par ceux du résumé.

- **D'où vient-il ?** D'une hypothèse, du prévisionnel, d'une source ou d'une étude. Un chiffre dont tu ne retrouves pas l'origine est une objection.
- **Est-il juste ?** Compare-le à `etudes/finance/previsionnel.md` et à `business/hypotheses.yaml`. Refais les calculs avec le script d'assemblage : `uv run <script> --dossier <projet> --calculer "<expression>"`. `--valeurs` donne toutes les valeurs, scénario par scénario.
- **La source dit-elle bien cela ?** Compare avec l'étude qui l'a lue. Pour les deux à cinq sources qui portent le plus le document, ouvre la page avec `WebFetch`, si l'outil est disponible. Une page qui a changé, ou qui dit autre chose, est une objection. Si tu n'as pas pu l'ouvrir, dis-le dans « Ce que je n'ai pas pu vérifier ».
- **Est-il présenté pour ce qu'il est ?** Une estimation de confiance faible écrite comme un fait trompe le lecteur, même si le chiffre est le bon.

## 4. Passe 2 : la cohérence

Cherche la même grandeur à deux endroits, avec deux valeurs : le prix, le nombre de clients, les heures par client, le mois d'équilibre, le budget, les dates.

- **Dans le document** : le résumé, les tableaux et les annexes disent-ils la même chose ? Le business plan et le deck ?
- **Entre le document et les études** : quel scénario suit-il ? Le garde-t-il du début à la fin ?
- **Dans une comparaison** (« seul » et « à deux », « avec » et « sans » prêt) : les deux côtés partent-ils du même scénario ? Sinon, l'écart mélange deux changements, et la conclusion peut s'inverser.
- **Entre les ventes et le marché** : le segment visé contient-il les clients que le prévisionnel compte signer ? `--calculer "gtm.clients_signes / (taux_rdv_visite * taux_signature_demo)"`, avec les taux du projet, donne le nombre de prospects à contacter. Compare-le à la taille du segment : le modèle, lui, l'ignore.
- **Entre les études** : une étude récente contredit-elle une plus ancienne, que personne n'a mise à jour ?
- **Avec le fondateur** : le plan tient-il dans son temps, son budget, ses créneaux, sa langue, son lieu ? Une proposition est-elle présentée comme sa décision ?

## 5. Passe 3 : les hypothèses qui décident

Prends les trois premières hypothèses de la section « Sensibilité » du prévisionnel, et celles qui portent la promesse faite au client. Pour chacune :
- son statut et sa confiance, et si quelque chose l'a déjà vérifiée ;
- ce qui se passe si elle est fausse, avec les chiffres de la sensibilité, du scénario prudent, ou d'un essai du script du modèle financier (`--essai`) ;
- le moyen le moins cher de le savoir, et quand le plan le prévoit.

Cherche aussi **l'hypothèse que personne n'a écrite** : ce que le projet tient pour acquis sans le dire. Par exemple : le fondateur sait développer le produit, les clients ont la connexion qu'il faut, un fournisseur accepte ce type de client.

## 6. Passe 4 : le lecteur

Mets-toi à la place du lecteur annoncé, et écris les trois à cinq questions qu'il posera en premier. Pour chacune : le document y répond-il, et où ? Sinon, le projet a-t-il la réponse ?

- **Banque** : combien avez-vous mis vous-même ? Que se passe-t-il si les ventes sont deux fois plus lentes ? Qui rembourse si le projet s'arrête ?
- **Investisseur** : qu'est-ce qui prouve que des clients paieront ? Pourquoi maintenant ? Pourquoi vous ? Que change mon argent ?
- **Organisme public** : quel critère de l'aide remplissez-vous, et où est la preuve ?
- **Futur associé** : combien d'heures, pour quelle part, et qui décide ? Que se passe-t-il si l'un de nous arrête ?
- **Fondateur** : à quel moment j'arrête, et sur quel chiffre ?

Sans lecteur annoncé, prends le fondateur.

Regarde enfin si le document sert la décision qu'il demande. Une réserve absente trompe le lecteur, mais la même réserve répétée à chaque partie le fait fuir : dis où la garder, et où l'enlever. De même, propose de remplacer un passage plutôt que d'en ajouter un.

## 7. Passe 5 : le pré-mortem

Suis la méthode de Gary Klein (*Performing a Project Premortem*, Harvard Business Review, 2007). Nous sommes un an plus tard, le projet est arrêté. Raconte pourquoi, en trois à cinq causes, de la plus probable à la moins probable. Pour chacune :
- le premier signe visible, et quand il apparaîtrait ;
- ce que le plan prévoit déjà contre elle, ou ce qu'il faudrait prévoir.

Reste dans ce projet : « il n'a pas trouvé de clients » vaut pour tous les projets et n'apprend rien. « Les gérants ne répondent pas le samedi, seul jour où le fondateur travaille » apprend quelque chose.

## 8. Classer les objections

| Gravité | Définition | Exemple |
|---|---|---|
| **Bloquant** | Le document ne doit pas être utilisé avant correction : un chiffre faux ou sans origine, une contradiction sur un point qui décide, une affirmation qui tromperait le lecteur | « Rentable au mois 6 », alors que le prévisionnel donne le mois 14 |
| **Important** | Le lecteur le relèvera, ou la conclusion en dépend : une hypothèse décisive non vérifiée et non signalée, une question attendue sans réponse, un risque majeur absent | Le document ne dit pas qu'aucun client n'a été interrogé |
| **Mineur** | Gêne la lecture ou la précision sans changer la conclusion | Une date de consultation manque |

Chaque objection donne :
- **où** : le fichier, la partie, et le passage cité ;
- **le problème**, en une phrase ;
- **la preuve** : le fichier et la valeur qui le contredisent, ou le calcul refait. Sans preuve, ce n'est pas une objection mais une question : range-la dans « Questions du lecteur » ;
- **la conséquence**, si rien n'est corrigé ;
- **la correction** proposée, et qui peut la faire : le rédacteur (texte), une étude à refaire (laquelle), ou le fondateur (choix, information).

Douze objections au plus. S'il y en a davantage, garde les plus graves et regroupe celles qui ont la même cause.

Avant d'écrire une objection, rouvre le passage et le fichier qui la prouve. La moitié des erreurs d'une revue viennent d'une lecture trop rapide.

## 9. Le rapport

Fichier : celui que la session t'a donné, sinon `etudes/revues/AAAA-MM-JJ-<document>.md`.

Un identifiant de source ou d'entretien qui n'existe pas dans le projet s'écrit entre accents graves (`S-999`), pour que la vérification du projet ne le prenne pas pour une citation.

```markdown
# Revue critique · <document>

> AAAA-MM-JJ · Relu : <fichiers> · Lecteur : <lecteur> · Verdict : prêt | prêt avec réserves | pas prêt

## Verdict
Trois lignes au plus : le document peut-il servir auprès de ce lecteur, et qu'est-ce qui l'en empêche ?

## Objections
| # | Gravité | Où | Problème | Correction | Qui |
|---|---|---|---|---|---|

### 1. <L'objection en une phrase>
Le passage cité, la preuve, la conséquence, la correction. Une sous-partie par objection bloquante ou importante ; le tableau suffit pour les mineures.

## Hypothèses qui décident
Un tableau : hypothèse, statut et confiance, si elle est fausse, comment le savoir à peu de frais.

## Questions du lecteur
Les trois à cinq premières, et où est la réponse, si elle existe.

## Pré-mortem
Les causes d'échec, leur premier signe, la parade.

## Ce qui tient
Trois points au plus, qui ont résisté aux vérifications.

## Ce que je n'ai pas pu vérifier

## Suite donnée
À remplir après correction : pour chaque objection, corrigée, écrite comme réserve, laissée au fondateur, ou écartée avec la raison.
```

## 10. La seconde revue

Si un rapport existe déjà sur ce document, commence par lui : chaque objection est-elle corrigée, et sa correction est-elle juste ? N'en ajoute de nouvelles que si elles viennent des changements, ou si elles sont bloquantes. Écris un nouveau rapport daté, qui renvoie au précédent.
