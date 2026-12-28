---
name: modele-financier
description: Construit ou met à jour le modèle financier d'un projet SaaS de la base agent-team à partir de ses hypothèses. Calcule l'économie unitaire (revenu, marge et coût d'acquisition d'un client) et un prévisionnel sur 36 mois par scénario. En tire la trésorerie, le besoin de financement, le mois d'équilibre, le mois où l'objectif de revenu du fondateur est atteint, et les hypothèses qui décident du résultat. Utilise ce skill dès que l'utilisateur parle de rentabilité, de prévisionnel, de point mort, de trésorerie, de besoin en capital, de ce qu'il gagnerait ou de ce qu'il lui faut pour démarrer, ou demande « et si le prix… », même sans dire « modèle financier ».
argument-hint: "[question ou scénario, par exemple « et si le prix baisse de 20 % ? »]"
---

# Modèle financier

Un prix, une adoption ou un churn ne disent rien seuls. Le modèle dit ce qu'ils donnent ensemble : quand le projet devient rentable, combien d'argent il faut avant, et si l'objectif du fondateur est atteignable. Le fondateur décide de son prix, de son lancement et de son financement en s'appuyant sur ces chiffres. Chacun doit donc venir d'un calcul qu'on peut refaire, à partir d'hypothèses tracées.

Le calcul est fait par le script `scripts/modele_financier.py`, et la méthode est dans `references/methode-modele.md`. Ces deux fichiers sont dans le dossier de ce skill. Donne leur chemin complet au modélisateur : il ne voit pas ta conversation.

## 1. Lire le projet

Lis :
- `projet.yaml` ;
- `business/contexte.md`, `business/hypotheses.yaml` et `business/decisions.md` ;
- `etudes/cadrage.md` et `etudes/marche/synthese.md`, s'ils existent ;
- le dossier `etudes/finance/`, s'il existe.

Sans `projet.yaml`, arrête-toi et propose `/socle:nouveau-projet`.

**Il faut un prix et une base pour le nombre de clients** : une taille de marché, une adoption ou un rythme d'acquisition. S'il manque l'un ou l'autre, arrête-toi. Explique ce qui manque, et propose `/business:etude-marche`. Un prévisionnel construit sur un prix inventé donnerait une fausse assurance.

Si le budget de départ ou l'objectif de revenu du fondateur manquent, continue. Préviens simplement que le modèle ne pourra pas dire si le projet lui suffit, et propose `/business:demarrer`.

## 2. Lancer le modélisateur

Lance un agent `business:modelisateur-financier`. Donne-lui :
- le chemin complet de `references/methode-modele.md` et de `scripts/modele_financier.py` ;
- la date du jour ;
- la devise du modèle, celle du marché visé, et le taux de change des hypothèses s'il faut convertir ;
- la question du fondateur ou le scénario demandé, s'il y en a un ;
- le mode :
  - **création** s'il n'y a pas encore de `etudes/finance/modele.yaml` ;
  - **mise à jour** sinon : il modifie le modèle existant sans renommer ce qui existe.

Il écrit `etudes/finance/modele.yaml`, ajoute à `business/hypotheses.yaml` les entrées qui manquent, lance le calcul et écrit `etudes/finance/synthese.md`. Il travaille seul : ne modifie pas ces fichiers pendant ce temps. Attends qu'il ait fini, et ne donne aucun chiffre au fondateur avant ta relecture.

S'il n'a pas pu lancer le calcul, lance-le toi-même, puis complète la synthèse d'après `previsionnel.md`.

## 3. Relire

1. **Les chiffres viennent du calcul.** Relance le script avec `--simulation`. Compare son résumé à la synthèse : mois d'équilibre, besoin de financement, mois où l'objectif est atteint. S'ils diffèrent, corrige la synthèse d'après `previsionnel.md`.
2. **Les hypothèses ajoutées sont honnêtes.**
   - Elles sont estimées, avec une justification.
   - Aucune n'est « sourcé » sans identifiant du registre.
   - Aucune valeur « décidé » n'a changé.
3. **La synthèse répond aux cinq questions** de la méthode et nomme les hypothèses à vérifier en priorité. Les points fiscaux et juridiques portent « À faire valider par un professionnel ».

## 4. Vérifier

Lance le skill `socle:verifier-projet` et corrige ce qu'il signale. Ne saute pas cette étape : le modèle a ajouté des hypothèses, et une seule hypothèse mal formée fausse tout ce qui s'appuie dessus.

Si `livrables/gabarits/` existe, les documents du projet reprennent ces chiffres. Mets-les à jour, puis relis les phrases autour des valeurs qui ont changé :

```bash
uv run <dossier de ce skill>/../business-plan/scripts/assembler.py
```

## 5. Rendre compte

En quelques lignes :
- si le projet devient rentable, et à partir de quel mois ;
- combien d'argent il faut avant, comparé au budget de départ ;
- si l'objectif de revenu est atteint, et quand ;
- les trois hypothèses qui décident du résultat, et comment les vérifier ;
- le bilan de la vérification ;
- les choix qui reviennent au fondateur (prix, périmètre, financement), avec leurs options. Une fois qu'il a tranché, consigne sa décision dans `business/decisions.md`, et passe les hypothèses qu'il a fixées au statut « décidé ».

Le fichier `etudes/finance/previsionnel.csv` s'importe dans Google Sheets. Propose une feuille Google seulement si le fondateur le demande.

## Répondre à « et si… ? »

Pour une question précise, par exemple sur un autre prix ou une aide pour vendre, ne relance pas le modélisateur et ne touche pas au projet.

1. **Essaie avec le script**, sans rien écrire. Pars du scénario que le fondateur va suivre : `gtm` s'il a un plan de lancement, sinon le central.

   ```bash
   uv run <dossier de ce skill>/scripts/modele_financier.py --essai "reprend = gtm; prix_mensuel = 39"
   ```

   Répète `--essai` pour comparer plusieurs réponses d'un coup, par exemple avec et sans rémunération. La partie « Les scénarios » de la méthode montre comment écrire le temps d'un associé ou un prêt.
2. **Réponds en comparant** les deux cas côte à côte, avec les chiffres du tableau. Dis ce que l'écart suppose, et quelle hypothèse l'arrête, par exemple un plafond de demande.
3. **Propose de garder ce cas** s'il sert à une décision ou à un document. Ajoute-le alors comme scénario dans `etudes/finance/modele.yaml`, avec ses hypothèses nommées, et relance le script.

Si le fondateur l'adopte, change les hypothèses, en gardant l'ancienne valeur dans leur source. Relance ensuite le modélisateur en mode mise à jour, pour que la synthèse suive, puis l'assemblage des livrables s'il y en a (§ 4).
