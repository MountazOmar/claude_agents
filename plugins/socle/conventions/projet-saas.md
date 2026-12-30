# Conventions des projets SaaS (base agent-team)

Cette session est ouverte dans un projet SaaS outillé par la base commune agent-team. Ces conventions valent pour toutes les vagues : business, produit, tech et pilotage.

## Structure du projet

- `projet.yaml` : carte d'identité du projet (nom, stade, marché, ambition, vagues actives). À lire en premier.
- `CLAUDE.md` : contexte et règles propres au projet.
- `business/` : source de vérité de la vague business.
  - `contexte.md` : vision, problème, cible, contraintes du fondateur.
  - `hypotheses.yaml` : toutes les hypothèses chiffrées, tracées.
  - `sources.md` : registre des sources datées.
  - `decisions.md` : journal des décisions.
- `etudes/` : analyses en Markdown, rangées par thème (`marche/`, `clients/`, `finance/`, `gtm/`, `financement/`…). Le cadrage du projet, qui confronte l'objectif du fondateur à ses moyens, est dans `etudes/cadrage.md`. La fiche de l'idée d'origine, quand elle vient de `/business:evaluer-idees`, est dans `etudes/fiche-idee.md`, et la carte des opportunités dont elle est tirée, s'il y en a une, dans `etudes/opportunites/`. Les notes d'entretien vont dans `etudes/clients/entretiens/`, un fichier par entretien. Les revues critiques vont dans `etudes/revues/`, un rapport daté par revue. La veille vit dans `etudes/veille/` : la liste des points suivis (`suivi.yaml`), puis un relevé et un rapport datés par passe.
- `produit/` : source de vérité de la vague produit, créée par `/produit:premiere-version`.
  - `fonctions.yaml` : le parcours du client, chaque fonction avec sa preuve, son estimation et son tour, et le test qui décide.
  - `premiere-version.md` : ce qu'on construit d'abord, ce qu'on laisse, et pourquoi.
  - `maquette/` : la maquette cliquable (`maquette.html`, avec de fausses données), le plan de son essai (`plan-de-test.md`) et ce que les séances ont appris (`resultats.md`). Ce n'est pas le code du produit.
  - `design/` : ce que tous les écrans partagent. `systeme.yaml` fixe l'identité, les clics à ne pas dépasser pour chaque geste, les motifs et les mots. `design-system.md` et `design-system.html` le donnent à lire, `tokens.css` le donne au code, et `mesures.csv` garde ce que chaque geste coûtait au départ.
  - `domaine.yaml` : le modèle du métier selon la méthode DDD (contextes, langage, agrégats, commandes, événements), et les questions ouvertes. `domaine.md` le donne à lire, avec l'état de chaque fonction.
  - `specifications/` : un fichier par fonction (`F-01-….feature`), ses règles et leurs exemples en Gherkin.
  - `decisions.md` : journal des décisions sur le produit.
- `livrables/` : documents finaux. Ceux qui contiennent des chiffres du projet sont assemblés à partir de leur gabarit, dans `livrables/gabarits/`.

Les vagues suivantes ajouteront leurs dossiers, et leurs formats rejoindront ces conventions.

## Contrôles automatiques

À la fin de chaque réponse, des scripts vérifient le projet. Ils se taisent s'il n'y a rien de nouveau.
- **Sources** : signale une hypothèse sans source ou une source absente du registre, si l'erreur est apparue pendant la session.
- **Calculs** (vague business) : si une hypothèse, le modèle ou un gabarit a changé, régénère `etudes/finance/previsionnel.md` et `.csv`, puis les livrables assemblés. Les synthèses écrites à la main ne sont pas touchées : c'est à toi de dire lesquelles sont périmées.

C'est un filet, pas une excuse : lance quand même le calcul dès que tu en as besoin dans ta réponse. Le fondateur peut tout couper avec `controles_automatiques: false` dans `projet.yaml`.

## Règles

1. **Chemins relatifs à la racine du projet.** Une session ouverte dans un projet n'écrit jamais dans la base agent-team : la base s'améliore depuis une session ouverte dans la base.
2. **Markdown par défaut.** Un format bureautique seulement sur demande explicite : la suite Google (Sheets, Docs, Slides) de préférence, sinon PDF ou PowerPoint.
3. **Aucun chiffre sans origine.** Un chiffre cite une source de `business/sources.md`, ou renvoie à une hypothèse de `business/hypotheses.yaml` avec son statut et sa confiance. Un chiffre retenu de mémoire ou approximé n'a pas sa place dans un livrable.
4. **Les calculs partent des hypothèses.** Un livrable reprend un chiffre du calcul qui l'a produit au lieu de le retaper, pour que changer une hypothèse mette tout à jour. Après un changement d'hypothèse ou de modèle, relance donc le calcul (`/business:modele-financier`), puis l'assemblage des livrables s'il y en a (`/business:business-plan`).
5. **Les décisions structurantes sont consignées** dans le journal de leur vague : `business/decisions.md` ou `produit/decisions.md`.
6. **Juridique, fiscal, comptable** : tout point de ce type porte la mention « À faire valider par un professionnel ».
7. **Actions externes** : un envoi, une publication, une dépense ou une mise en production attend l'accord explicite de l'utilisateur.
8. **Scripts Python** : dépendances déclarées dans l'en-tête du script (PEP 723), exécution avec `uv run`.
9. **Langue** : français, en tutoyant l'utilisateur, sauf demande contraire.
10. **Données personnelles** : les notes d'entretien sont pseudonymisées (E-01, E-02…) et ne contiennent ni nom ni coordonnées. Ceux-ci restent dans des fichiers `*.prive.md`, que le `.gitignore` du projet exclut de git.

## Formats

### Une hypothèse dans `business/hypotheses.yaml`

```yaml
churn_mensuel:
  valeur: 0.03
  unite: ratio
  statut: estimé        # sourcé | estimé | validé (par des données du projet) | décidé (par le fondateur)
  confiance: faible     # faible | moyenne | forte
  source: S-003         # identifiant dans sources.md, ou justification de l'estimation
  mis_a_jour: 2026-12-14
  utilise_par: [modele-financier]
```

Une hypothèse au statut « validé » s'appuie sur des données du projet, par exemple des entretiens : `source: "entretiens E-03, E-07 et E-12"`.

Une hypothèse au statut « décidé » est un choix du fondateur : budget de départ, temps disponible, revenu visé, prix retenu. Sa source dit qui l'a fixée, quand, et avec quels mots : `source: "fondateur, 2026-12-14 : « une dizaine d'heures par semaine, le soir »"`. Les calculs s'en servent comme des autres hypothèses, mais aucune recherche ne la remplace : seul le fondateur la change.

### Une source dans `business/sources.md`

| ID | Titre | Lien | Publiée le | Consultée le | Fiabilité | Utilisée pour |
|---|---|---|---|---|---|---|
| S-001 | Titre du document | https://… | 2026-03 | 2026-12-14 | moyenne | taille du marché |

### Un entretien dans `etudes/clients/entretiens/`

Un fichier par entretien, nommé par son identifiant (`E-07.md`, ou `E-07-gerante-casablanca.md`), au format de la fiche d'entretien du projet. On le cite par son identifiant (E-07) dans les hypothèses, les synthèses et les livrables. Quand la personne essaie une maquette, le résultat va dans la même fiche, sous « Essai de la maquette ».

### Un gabarit dans `livrables/gabarits/`

Un document Markdown où chaque chiffre du projet est un nom entre doubles accolades, que l'assemblage remplace par sa valeur : `{{prix_mensuel}}` pour une hypothèse, `{{gtm.clients_fin}}` pour un indicateur d'un scénario, `{{ceil(revenu_mensuel_vise / prix_mensuel)}}` pour un calcul. Un chiffre repris d'une étude indique son fichier dans un commentaire : `<!-- origine : etudes/cadrage.md -->`. Une ligne `<!-- longueur : 2500 -->` fixe le nombre de mots à ne pas dépasser, hors annexes ; l'assemblage signale un document trop long. On modifie le gabarit, jamais le document assemblé dans `livrables/`.

### Une fonction dans `produit/fonctions.yaml`

```yaml
fonctions:
  F-01:
    nom: "Noter un vélo en quinze secondes, sur un téléphone"
    quand: v1             # v1 | a-la-main | plus-tard | jamais
    etapes: [P-1]         # étapes du parcours qu'elle fait passer
    preuve: [E-01, E-02]  # entretiens et sources, ou « pari », ou « indispensable »
    raison: "sans elle, il n'y a rien à suivre"
    heures: [5, 10]       # heures du fondateur, de la plus basse à la plus haute
```

Une fonction (F-01) et une étape du parcours (P-1) gardent leur identifiant pour toujours, même abandonnées. Une spécification, une tâche ou un test les cite ainsi. L'ordre des fonctions `v1` est l'ordre de construction. Une fonction livrée reçoit en plus `heures_reelles`.

### Une règle dans `produit/specifications/F-NN-….feature`

```gherkin
  Règle: R-01 · Un vélo noté a toujours un numéro où prévenir son client
    S'applique à : NoterVelo
    D'après : E-02, Q-01

    Exemple: le numéro manque
      Quand l'atelier note « Gazelle bleu » sans numéro
      Alors aucun vélo n'est noté
```

`D'après` dit qui l'a racontée ou décidée. Une règle qui cite une question ouverte (Q-01) est encore une supposition. Qui code une fonction suit ses règles, emploie les noms de `domaine.yaml`, et fait de chaque exemple un test qui cite sa règle. Une règle et une question gardent leur identifiant pour toujours.

### Un geste et un motif dans `produit/design/systeme.yaml`

```yaml
gestes:
  NoterVelo:                             # la commande ou la vue de domaine.yaml
    mot: "Noter le vélo"                 # ce que dit le bouton
    fonction: F-01
    chemin: [atelier, noter, velo-note]  # les écrans de la maquette
    clics: 2                             # au plus
motifs:
  M-01: {nom: "Défaire plutôt que confirmer", quand: "un geste qui peut se défaire", fait: "il se fait tout de suite ; un message propose « Annuler »"}
```

Qui dessine ou code un écran part de ce fichier : les mêmes mots, les mêmes motifs, les couleurs et les espaces de `tokens.css`, et pas un clic de plus que la limite. Ce qui manque s'y ajoute d'abord, avec `/produit:design`. Un motif garde son identifiant pour toujours, et une règle peut le citer dans `D'après`.

### Une décision dans `business/decisions.md` ou `produit/decisions.md`

La plus récente en haut :

```markdown
## 2026-12-14 · Titre de la décision
- **Contexte** : …
- **Décision** : …
- **Alternatives écartées** : …
- **Conséquences** : …
```
