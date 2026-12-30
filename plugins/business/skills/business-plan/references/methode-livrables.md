# Méthode du business plan et du pitch deck

## Sommaire

1. Ce qu'un livrable doit faire
2. Le lecteur
3. Ce que le projet te donne
4. Un seul scénario de référence
5. Les chiffres : écrire un gabarit
6. Ce qui n'est pas prouvé
7. Le style
8. Le business plan
9. Le pitch deck
10. Le résumé d'une page

## 1. Ce qu'un livrable doit faire

Un business plan ou un pitch deck sert à obtenir une décision de quelqu'un : un prêt, un investissement, une association, ou la décision du fondateur de continuer. Il y arrive si le lecteur comprend vite, croit ce qu'il lit et sait ce qu'on attend de lui.

Le lecteur va chercher la faille. Un chiffre inexplicable, une affirmation sans preuve ou deux pages qui se contredisent suffisent à lui faire douter du reste. Un document qui dit lui-même ce qui reste à prouver, et comment ce sera vérifié, résiste mieux qu'un document qui le cache.

## 2. Le lecteur

Tout le document est écrit pour lui : l'ordre, le vocabulaire, la longueur, la demande finale.

| Lecteur | Sa question | Ce qui passe devant | Ce que le document lui demande |
|---|---|---|---|
| Banque | Serai-je remboursée, même si ça va moins bien ? | l'apport du fondateur, la trésorerie, le scénario prudent, les garanties possibles | un montant, une durée, un usage |
| Investisseur | Combien cela peut-il valoir, et pourquoi cette équipe ? | la taille du marché, les preuves d'intérêt, la croissance, l'usage des fonds | un montant, contre une part |
| Organisme public, prêt d'honneur | Le projet remplit-il nos critères, et tiendra-t-il ? | les critères du dispositif, un par un, puis la viabilité | l'aide prévue par le dispositif |
| Futur associé | Qu'est-ce que je ferai, et qu'est-ce que j'aurai ? | le travail réel, ce qui est décidé et ce qui ne l'est pas, les risques | son temps, contre une part à négocier |
| Le fondateur | Est-ce que je continue ? | le verdict, ce qui le ferait changer, le point d'arrêt | une décision |

Une demande que le projet ne chiffre pas ne s'invente pas. Un montant que le fondateur doit fixer devient « [À compléter : …] » ; une part ou une rémunération à négocier s'écrit « à décider ensemble » (partie 6).

## 3. Ce que le projet te donne

| Fichier | Ce que tu y prends |
|---|---|
| `projet.yaml`, `business/contexte.md` | le stade, le marché, l'ambition, le problème, les contraintes du fondateur |
| `business/decisions.md` | ce qui est décidé ; tout le reste est une proposition |
| `business/hypotheses.yaml` | les valeurs, avec leur statut et leur confiance |
| `etudes/cadrage.md` | l'objectif du fondateur face à ses moyens, le point d'arrêt |
| `etudes/marche/` | la taille du marché, les concurrents et leurs prix, les règles |
| `etudes/clients/synthese-entretiens.md` | les preuves : ce que des clients ont dit ou fait |
| `etudes/finance/synthese.md`, `previsionnel.md` | les résultats par scénario, ce qui les décide, les limites du modèle |
| `etudes/gtm/` | le client de départ, le positionnement, le prix proposé, les canaux, le plan des 90 jours |
| `etudes/financement/strategie.md` | le besoin d'argent, son calcul, les sources d'argent retenues |
| `produit/premiere-version.md`, s'il existe | ce que contient la première version, ce qui attend, et en combien de temps |

Ce que ces fichiers ne disent pas, tu ne l'inventes pas. L'équipe est le cas le plus fréquent : le parcours du fondateur est rarement écrit dans le projet.

## 4. Un seul scénario de référence

Le document raconte une seule histoire chiffrée. Prends le scénario `gtm` du modèle financier s'il existe, car il chiffre ce que le plan commercial prévoit vraiment. Sinon, prends `central`.

- **Tous les chiffres viennent de ce scénario** : prix, clients, chiffre d'affaires, équilibre, trésorerie. Écris `{{gtm.prix_mensuel}}`, pas `{{prix_mensuel}}`, qui est la valeur du scénario central.
- **Sa version prudente** (`gtm_bas`, ou `bas` quand la référence est le central) dit ce qui se passe si ça va moins bien. Elle a sa place dans le tableau des scénarios de la partie « Prévisionnel », et une phrase dans le résumé.
- **L'apport du lecteur se montre à côté**, quand la session t'a donné un scénario pour lui (à deux, avec un prêt). Le résumé et le prévisionnel donnent les deux chiffres ensemble : « Seul, je prévois 19 salons au bout de trois ans. Avec vous, 52. » Ne montrer que le second lui cacherait ce que son arrivée change, et ce que vaut le projet sans lui. Dis aussi ce que cet écart suppose, et montre la version prudente des deux cas.
- **Quatre scénarios au plus** dans le résumé et dans le deck : prévu et prudent, sans et avec l'apport du lecteur. Un autre cas, comme une société au lieu d'un statut individuel, tient en une phrase, ou dans le tableau du prévisionnel. À six colonnes, le lecteur ne sait plus laquelle croire.
- **Donne-leur un nom pour le lecteur** : « prévu », « prudent », « favorable »… Il ne sait pas ce qu'est « le scénario gtm ». Si le central et le plan commercial diffèrent, dis en une phrase ce qui les sépare.
- **Les études citent parfois un autre scénario.** Vérifie d'où vient un chiffre avant de le reprendre.

## 5. Les chiffres : écrire un gabarit

Tu écris un **gabarit** dans `livrables/gabarits/`. Le script remplace chaque nom par sa valeur et écrit le document final dans `livrables/`. Le jour où une hypothèse change, il suffit de le relancer. Un chiffre tapé à la main, lui, resterait faux sans que personne ne le voie.

| Tu écris | Le lecteur lit |
|---|---|
| `{{gtm.prix_mensuel}} €` | 45 € |
| `{{churn_mensuel:%}}`, `{{prix_mensuel:2}}` | 4 %, 39,00 |
| `{{gtm.clients_annee_1}}`, `{{gtm.ca_annee_2}}` | un indicateur du scénario |
| `{{ceil(revenu_mensuel_vise / gtm.prix_mensuel)}}` | un calcul : `+ - * /`, `min`, `max`, `round`, `ceil` |
| `environ {{round(gtm.ca_annee_3, -2)}} €` | un montant arrondi à la centaine |
| `{{churn_mensuel.statut}}`, `{{churn_mensuel.confiance}}` | estimé, faible |
| `{{date}}` | la date du dernier changement du document |
| `{{sources}}`, seul sur sa ligne | le tableau des sources citées dans le document |

**Les commandes**, chacune en un seul appel, sans `cd` ni enchaînement :
- `uv run <script> --dossier <projet> --valeurs` liste les noms utilisables et leurs valeurs, scénario par scénario. Commence par là ;
- `uv run <script> --dossier <projet> --calculer "<expression>"` essaie un calcul ;
- `uv run <script> --dossier <projet>` assemble les documents. S'il signale une erreur, corrige le gabarit et relance.

**Chaque nombre a une origine.** Trois écritures sont permises :
1. un nom entre accolades ;
2. un fait sourcé, avec son identifiant dans la même phrase : « Les logiciels du marché coûtent 30 à 60 € par mois [S-201] » ;
3. un chiffre d'une étude qui n'a pas de nom, avec son fichier dans un commentaire que le document final ne garde pas : `15 entretiens <!-- origine : etudes/gtm/plan-90-jours.md -->`.

Le script liste les nombres qui n'ont aucune des trois. Amène cette liste à zéro, sans contourner le contrôle en écrivant un chiffre en toutes lettres.

**Les pièges** :
- **Un chiffre du projet dans une phrase sourcée.** Le script ne le voit pas, car la phrase a une source. Mets-le entre accolades quand même.
- **Un mois.** `{{gtm.mois_equilibre}}` donne « mois 8 », ou « pas en 36 mois » si ce n'est jamais atteint. Place-le après deux-points ou dans un tableau, pour que les deux se lisent bien.
- **Un jugement qui dépend d'un chiffre** : « le budget suffit », « dès la première année ». Il devient faux si le chiffre change, et le script ne le verra pas. Mets à côté les chiffres qu'il compare, pour que le lecteur puisse en juger.

## 6. Ce qui n'est pas prouvé

La façon d'écrire dit au lecteur ce que vaut chaque affirmation.

| Statut dans le projet | Comment l'écrire |
|---|---|
| sourcé | affirme, avec la source : « Le pays compte 11 800 salons indépendants [S-101] » |
| validé | affirme, avec la preuve : « Neuf gérants interrogés sur 15 perdent au moins deux rendez-vous par semaine », avec les identifiants des entretiens |
| décidé | « j'ai fixé », « le projet démarre avec » |
| estimé | « j'estime », « je fais l'hypothèse », puis comment et quand ce sera vérifié |
| proposé, pas encore décidé | « le prix proposé », jamais « le prix est » |

- **Pas encore de client, pas encore d'entretien** : dis-le en une phrase, puis dis ce qui est prévu pour obtenir la preuve, avec le seuil et la date.
- **Un objectif non atteint** dans le scénario de référence se dit dans le résumé, pas seulement dans un tableau.
- **Une réserve se dit une fois**, là où elle compte, avec ce qui la lèvera et quand. Le résumé dit ce qui n'est pas prouvé, la partie concernée le détaille, et ailleurs « j'estime » suffit. Répétée à chaque partie, elle n'informe plus : elle donne l'impression que l'auteur ne croit pas à son projet.
- **Ce que le fondateur sait, et pas le projet**, devient « [À compléter : <ce qui est attendu, précisément>] ». Jamais de parcours, de partenaire, de témoignage ni de chiffre plausible à la place. Il doit remplir ces passages avant de montrer le document : n'en mets que là où il a la réponse.
- **Ce qui se négocie avec le lecteur** (sa part, sa rémunération, ses heures, un taux) s'écrit « à décider ensemble », sans marqueur. Personne ne peut le remplir avant la rencontre.
- **Juridique, fiscal, comptable** : chaque affirmation porte « À faire valider par un professionnel ».

## 7. Le style

- Une phrase, une idée. Chaque partie commence par sa conclusion.
- « Je » pour un fondateur seul, « nous » pour une équipe.
- Les mots du lecteur : « les clients qui partent chaque mois », pas « le churn », sauf pour un investisseur.
- Rien d'interne au projet dans le texte : ni nom d'hypothèse, ni nom de fichier, ni nom de scénario, ni nom d'agent ou de skill.
- Aucun superlatif : ni « révolutionnaire », ni « leader », ni « marché gigantesque ». Un fait précis convainc mieux.
- Un tableau quand on compare, du texte quand on explique.
- La langue du lecteur : le français par défaut.

## 8. Le business plan

Fichier : `livrables/gabarits/business-plan.md`. Compte 1 500 à 2 500 mots hors annexes, 3 500 au plus pour une banque ou un investisseur. Écris cette limite sur la première ligne du gabarit : le script dit de combien de mots le document la dépasse. Garde ce plan. L'ordre des parties 2 à 10 peut changer selon le lecteur ; une partie sans matière se réduit à une phrase qui le dit.

```markdown
<!-- longueur : 2500 -->
# Business plan · <nom du projet>

> {{date}} · Pour <lecteur> · Stade : <idée, validation, prototype, lancé>

## 1. Résumé
Une page au plus, qui se lit seule : le problème, la solution et pour qui, le marché, comment le projet gagne de l'argent, où il en est, trois chiffres du prévisionnel, ce qui reste à prouver, ce que le document demande au lecteur.

## 2. Le problème et la solution
Qui a ce problème, ce qu'il lui coûte, ce qu'il fait aujourd'hui. Ce que fait le produit, limité au premier prototype ; la suite en une phrase.

## 3. Le marché
Le client de départ, sa taille, et les clients qu'il peut donner face à ceux que compte le prévisionnel. S'il n'en donne pas assez, dis d'où viendraient les autres. Le marché plus large ensuite. Un marché se compte en clients joignables avant de se compter en millions.

## 4. La concurrence
Un tableau des alternatives, y compris « ne rien changer » : prix avec leur source, forces, faiblesses. Puis la différence du projet, en une phrase.

## 5. Le modèle économique
Le prix et ce qu'il comprend, l'offre de lancement. Ce qu'un client rapporte et coûte par mois, ce que coûte son acquisition, le temps pour la rembourser.

## 6. Trouver des clients
Les canaux à tester et leurs seuils, le plan des prochains mois, le temps que ça demande.

## 7. Le produit et les opérations
Ce qui existe, ce qui reste à construire et quand. L'hébergement, le support, les obligations (données personnelles, contrats), avec la mention de validation professionnelle.

## 8. L'équipe
Qui fait quoi, avec combien de temps. Ce qui manque à l'équipe.

## 9. Le prévisionnel
Un tableau par année du scénario de référence : clients, chiffre d'affaires, résultat, trésorerie. Un tableau des scénarios : clients à la fin, équilibre, trésorerie la plus basse, objectif ; il montre aussi l'apport du lecteur, prévu et prudent. Puis les trois hypothèses qui décident du résultat.

## 10. Les risques
Les cinq principaux au plus : ce qui peut arriver, ce que ça changerait, comment on le verra tôt, ce qu'on fera. Le point d'arrêt.

## 11. Le financement
Ce que le projet consomme avant de s'équilibrer, l'apport du fondateur, ce qui manque, d'où ça viendrait et à quoi ça servirait. Sans demande d'argent : dis comment le projet se finance.

## Annexe A. Hypothèses principales
Un tableau de 8 à 12 lignes : l'hypothèse en français, sa valeur, son statut et sa confiance, comment elle sera vérifiée.

## Annexe B. Sources
{{sources}}
```

## 9. Le pitch deck

Fichier : `livrables/gabarits/pitch-deck.md`. Dix à douze diapositives, qui se présentent en dix minutes. Le deck raconte la même histoire que le business plan, avec les mêmes chiffres et le même scénario.

- **Le titre de chaque diapositive est son message**, en une phrase : « Un salon perd trois rendez-vous par semaine », pas « Le problème ». En lisant seulement les titres, on comprend le projet.
- **Ce qui n'est pas prouvé a sa diapositive**, la huitième. Les autres titres disent ce que le projet fait, ce qu'il propose et ce qu'on y gagne ; leurs réserves vont dans la note.
- **Une idée par diapositive** : trois points courts au plus, ou un tableau de quatre lignes, ou un chiffre.
- **Ce que le fondateur dit** va dans la note, pas sur la diapositive. Trois phrases au plus : il a dix minutes en tout, et le détail est dans le business plan.
- **Les diapositives sont séparées par `---`.**

```markdown
# <Nom du projet>

<Ce que c'est, pour qui, en une phrase>

> À dire : <trois phrases au plus>

---

## <Le message de la diapositive>

- <point>

> À dire : …
```

L'ordre habituel, à adapter au lecteur :
1. le nom et la phrase qui dit tout ;
2. le problème, et ce qu'il coûte ;
3. la solution, limitée au premier prototype ;
4. le client de départ et le marché ;
5. les alternatives et la différence ;
6. le modèle économique : prix, marge par client ;
7. comment trouver les clients ;
8. où en est le projet : ce qui est prouvé, ce qui ne l'est pas encore ;
9. le prévisionnel, avec la fourchette des scénarios et ce que le lecteur y change ;
10. l'équipe ;
11. ce que le document demande, et la prochaine étape datée ;
12. en annexe, les sources : `{{sources}}`.

## 10. Le résumé d'une page

Seulement s'il est demandé. Fichier : `livrables/gabarits/une-page.md`. C'est la partie 1 du business plan, sur une page (`<!-- longueur : 400 -->`) : le problème, la solution, le client de départ, la différence, le modèle, où en est le projet, trois chiffres, la demande, et comment joindre le fondateur : `[À compléter : contact]`.
