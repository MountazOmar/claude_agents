---
name: gtm
description: Prépare le lancement commercial (go-to-market) d'un projet SaaS de la base agent-team. Choisit le client de départ, construit le positionnement et le message, propose le prix et l'offre de lancement, et retient les canaux d'acquisition à tester avec leurs seuils. Écrit un plan d'action sur 90 jours qui tient dans le temps du fondateur, et chiffre son effet dans le modèle financier. Utilise ce skill dès que l'utilisateur demande comment trouver ses premiers clients, comment se présenter ou se différencier, à quel prix vendre, par quels canaux prospecter, comment lancer son produit ou quoi faire ces prochains mois pour vendre, même sans dire « go-to-market ».
argument-hint: "[question précise, par exemple « quel prix ? » ou « et si je passais par des revendeurs ? »]"
---

# Go-to-market

Le marché est étudié et le modèle chiffré. Il reste à décider à qui vendre d'abord, comment se présenter, à quel prix, par où trouver les clients, et quoi faire chaque semaine. Ces choix se tiennent :
- le client de départ dit quels canaux l'atteignent ;
- les canaux et le prix décident du modèle financier ;
- le temps du fondateur borne le tout.

Un seul stratège (`business:strategiste-gtm`) les traite donc ensemble. Toi, tu prépares sa mission, tu relis la cohérence de son travail, tu consolides et tu rends compte.

Les chemins ci-dessous partent du dossier de ce skill. Donne-les en entier au stratège, qui ne voit pas ta conversation :
- la méthode : `references/methode-gtm.md` ;
- le calcul du modèle financier : `../modele-financier/scripts/modele_financier.py` ;
- le report des sources dans le registre : `../etude-marche/scripts/reporter_sources.py`.

## 1. Lire le projet

Lis :
- `projet.yaml`, puis `business/contexte.md`, `business/hypotheses.yaml`, `business/decisions.md` et `business/sources.md` ;
- `etudes/cadrage.md` et les dossiers `etudes/marche/`, `etudes/clients/` et `etudes/finance/`, s'ils existent ;
- `etudes/gtm/` et `produit/premiere-version.md`, s'ils existent.

Sans `projet.yaml`, arrête-toi et propose `/socle:nouveau-projet`.

**Il faut connaître la cible, ses alternatives et leurs prix.** Une étude de marché (`etudes/marche/`) ou des entretiens analysés (`etudes/clients/synthese-entretiens.md`) les donnent. Sinon, arrête-toi : explique ce qui manque, et propose `/business:etude-marche`, ou `/business:decouverte-client` pour interroger des clients. Un positionnement face à des concurrents imaginés, ou un prix sans référence, donnerait au fondateur une fausse assurance.

Dans les autres cas, continue, mais préviens :
- **sans modèle financier**, les effets du plan ne seront pas chiffrés : propose `/business:modele-financier` ;
- **sans le temps disponible du fondateur** (`heures_par_semaine`), le plan dira combien d'heures il demande, sans pouvoir dire s'il tient : propose `/business:demarrer`.

Si `etudes/gtm/` existe déjà, c'est une **mise à jour**. Le stratège modifie les fichiers en place, sans les écraser. Une question précise, comme « quel prix ? », ne change que la partie concernée et ce qui en dépend.

## 2. Lancer le stratège

Attribue-lui une plage d'identifiants de sources : la centaine libre qui suit le plus grand identifiant de `business/sources.md`. Après des sources en S-4xx, ce sera S-500 à S-599. Un identifiant n'est jamais réutilisé.

Lance un agent `business:strategiste-gtm`. Donne-lui :
- le chemin complet de la méthode ;
- le chemin complet du script du modèle financier, si `etudes/finance/modele.yaml` existe ;
- la date du jour et sa plage d'identifiants ;
- la demande du fondateur, avec ses mots ;
- le mode, création ou mise à jour.

Il écrit `etudes/gtm/strategie.md` et `etudes/gtm/plan-90-jours.md`, ajoute ses hypothèses à `business/hypotheses.yaml` et, s'il y a un modèle financier, le scénario `gtm` et sa version prudente `gtm_bas` dans `etudes/finance/modele.yaml`. Il travaille seul : ne modifie pas ces fichiers pendant ce temps. Attends qu'il ait fini, et ne donne rien au fondateur avant ta relecture.

## 3. Relire

1. **Le plan tient dans le temps du fondateur.** Aucune semaine ne dépasse `heures_par_semaine`, et ses créneaux sont respectés. Un objectif qui ne tient pas est présenté comme une décision à prendre.
2. **Les chiffres ont une origine.**
   - Refais les calculs de l'entonnoir à partir des valeurs des hypothèses.
   - Relance le script avec `--simulation`, et compare son résumé aux indicateurs de `gtm` et de `gtm_bas` cités dans la stratégie. Aucune hypothèse de `gtm_bas` n'est plus favorable que dans `gtm`, et il baisse au moins un taux de l'entonnoir.
   - Compare les clients signés de `gtm` à ce que le client de départ peut donner : sa taille, multipliée par les taux de l'entonnoir. S'il en manque, la stratégie le dit dès « En bref », et nomme la suite.
   - Vérifie que chaque S-… cité est dans le registre ou dans la section « Sources » de la stratégie.
3. **Les hypothèses sont honnêtes.**
   - Celles qu'il a ajoutées sont estimées et justifiées.
   - Aucune hypothèse existante n'a changé de valeur, et aucune valeur « décidé » n'a bougé.
   - Seuls les scénarios `gtm` et `gtm_bas` ont changé dans `etudes/finance/modele.yaml`. Dans un dépôt git, `git diff` le montre.
4. **Le plan suit la stratégie.**
   - Il teste les canaux retenus, avec le prix ou l'offre recommandés.
   - Chaque point de décision a son seuil.
   - La prospection porte « À faire valider par un professionnel », et aucune personne n'est nommée.

Corrige toi-même un écart simple. Pour un problème de fond, relance le stratège en mode mise à jour, avec une consigne précise.

## 4. Consolider les sources

Si la stratégie a une section « Sources », reporte ses lignes dans le registre :

```bash
uv run <dossier de ce skill>/../etude-marche/scripts/reporter_sources.py etudes/gtm/strategie.md
```

S'il signale un problème, corrige la ligne en cause dans la stratégie, puis relance-le.

## 5. Vérifier

Lance le skill `socle:verifier-projet` et corrige ce qu'il signale. Ne saute pas cette étape : le stratège a ajouté des hypothèses et cité des sources, et une seule erreur fausse tout ce qui s'appuie dessus.

## 6. Rendre compte

En quelques lignes :
- le client de départ, et la promesse en une phrase ;
- les options de prix et ta recommandation ;
- les canaux à tester, avec leurs seuils ;
- ce que le fondateur fait la semaine prochaine, et en combien d'heures ;
- le plan (`gtm`) et sa version prudente (`gtm_bas`) à côté du central : équilibre, objectif, et si le client de départ suffit à ces ventes ;
- le bilan de la vérification ;
- les décisions qui lui reviennent : prix, client de départ, canaux, et les contraintes qui bloquent le plan.

Une fois qu'il a tranché :
- consigne sa décision dans `business/decisions.md` ;
- passe les hypothèses qu'il a fixées au statut « décidé », en gardant l'ancienne valeur dans leur source ;
- propose `/business:modele-financier`, en mode mise à jour, pour que la synthèse financière suive, puis `/business:business-plan` si des livrables existent déjà ;
- si la vague produit est active, propose `/produit:premiere-version` : il choisit quoi construire pour tenir cette promesse, et quoi laisser de côté.

Les envois, publications et dépenses du plan attendent son accord explicite.

Aux points de décision du plan, les taux observés deviennent des hypothèses au statut « validé », avec pour source le suivi du plan. Relance alors ce skill, qui met la stratégie à jour.
