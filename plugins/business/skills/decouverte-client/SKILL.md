---
name: decouverte-client
description: Prépare puis exploite les entretiens de découverte client d'un projet SaaS de la base agent-team. Avant les entretiens, choisit les hypothèses à tester et écrit un plan de recrutement, un guide d'entretien (méthode The Mom Test) et une fiche de notes. Après, analyse les notes, écrit une synthèse et met à jour les hypothèses du projet. Utilise ce skill dès que l'utilisateur veut parler à des clients potentiels, valider son idée, son problème ou son prix, préparer des interviews, trouver des personnes à interroger, ou tirer des conclusions de ses entretiens, même sans dire « découverte client ».
argument-hint: "[préparer | analyser]"
---

# Découverte client

Une étude de marché dit ce qui est plausible ; des entretiens disent ce qui est vrai pour de vraies personnes. Ce skill prépare les entretiens à partir des hypothèses du projet, puis les exploite pour faire évoluer ces hypothèses.

Il suit la méthode *The Mom Test* : on interroge les gens sur leur activité et sur ce qu'ils ont fait, jamais sur l'idée. Les opinions et les compliments ne prédisent pas les achats ; les actes passés, si.

Les fichiers `references/…` sont dans le dossier de ce skill. Donne leur chemin complet aux agents que tu lances : ils ne voient pas ta conversation.

## 1. Lire le projet et choisir la phase

Lis `projet.yaml`, `business/contexte.md`, `business/hypotheses.yaml`, `etudes/marche/synthese.md` s'il existe, et le dossier `etudes/clients/`. Sans `projet.yaml`, arrête-toi et propose `/socle:nouveau-projet`.

- Pas encore de notes dans `etudes/clients/entretiens/` : phase **Préparer**.
- Des notes à analyser : phase **Analyser**.
- En cas de doute, l'argument du skill (`préparer` ou `analyser`) tranche ; sinon, demande.

## Préparer

Lis `references/methode-entretien.md` et `references/preparer.md`, puis :

1. **Choisis trois à six hypothèses à tester**, celles dont dépend la décision. Prends en priorité celles que la synthèse de marché désigne, puis les hypothèses à confiance faible qui pèsent le plus dans les calculs. Pour chacune, fixe d'avance ce qui la confirmera ou l'infirmera, avec un seuil : repris de l'étude s'il existe, sinon proposé et marqué comme tel. Sans étude de marché, pars de `business/contexte.md` et dis-le.
2. **Lance un agent `business:chercheur-client`, mission « recrutement ».** Donne-lui le chemin complet de `references/preparer.md`, le fichier à écrire (`etudes/clients/recrutement.md`), les profils à interroger, le pays et les villes, et la date du jour. Pendant qu'il cherche, écris le reste du kit.
3. **Écris le kit** dans `etudes/clients/`, selon `references/preparer.md` : `plan-entretiens.md`, `guide-entretien.md` et `fiche-entretien.md`.
4. **Rends compte** :
   - les hypothèses retenues et leurs seuils ;
   - les profils et le nombre d'entretiens visés ;
   - les meilleurs canaux de recrutement ;
   - la marche à suivre : une fiche par entretien dans `etudes/clients/entretiens/` (`E-01.md`, `E-02.md`…), les noms et coordonnées seulement dans `etudes/clients/contacts.prive.md`, que git ignore, et ce skill à relancer une fois les entretiens faits.

## Analyser

Lis `references/analyser.md`, puis :

1. **Fais l'inventaire des notes** `etudes/clients/entretiens/E-*.md`. Si une note contient un nom ou des coordonnées, signale-le à l'utilisateur avant d'aller plus loin : ces données n'ont rien à faire dans un fichier versionné.
2. **Analyse les notes.**
   - **Jusqu'à huit entretiens**, analyse-les toi-même : un agent seul n'apporterait ni parallélisme ni gain de contexte.
   - **Au-delà**, répartis-les en lots de six au plus, avec un agent `business:chercheur-client` en mission « analyse » par lot, tous lancés dans un seul message. Chacun reçoit :
     - les hypothèses testées avec leurs seuils ;
     - les chemins de ses notes ;
     - le chemin complet de `references/analyser.md` ;
     - son fichier à écrire, `etudes/clients/analyse/lot-N.md`.
3. **Écris la synthèse** `etudes/clients/synthese-entretiens.md` selon `references/analyser.md` : un verdict par hypothèse, avec le décompte des entretiens et les preuves. Avant de garder une citation, vérifie qu'elle figure mot pour mot dans les notes.
4. **Mets à jour `business/hypotheses.yaml`.**
   - Une hypothèse ne passe au statut « validé » que sur des faits observés en entretien, avec leurs identifiants en source (`source: "entretiens E-02, E-05 et E-09"`). Ajuste sa valeur et sa confiance.
   - Si les entretiens donnent une autre valeur que l'estimation, remplace-la et garde l'ancienne dans `source`.
   - Les opinions et les compliments ne changent aucun statut.
5. **Vérifie** avec le skill `socle:verifier-projet`, et corrige ce qu'il signale.
6. **Rends compte** : les verdicts, les surprises, ce que cela change à la décision, et les prochains entretiens ou tests à mener. Quand l'utilisateur tranche, consigne sa décision dans `business/decisions.md`. Si la vague produit est active, propose ensuite `/produit:premiere-version`, qui choisit quoi construire d'après ces entretiens.
