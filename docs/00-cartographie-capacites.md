# Cartographie des capacités : système d'agents pour tes projets SaaS

> v0.9 · 30/12/2026 · Ce que je sais faire pour toi, vague par vague. L'architecture du système est décrite dans [01-architecture.md](01-architecture.md). Document vivant : on le met à jour à chaque étape.

**Objectif du système** : une base commune d'agents et de skills, réutilisée par tous tes projets SaaS, pour les choisir, les chiffrer, les concevoir, les construire et les piloter. Elle se construit en quatre vagues : business, produit et UX/UI, réalisation technique, puis gestion de projet.

## Légende

| Statut | Signification |
|---|---|
| 🟢 Autonome | Je le fais seul, de façon fiable |
| 🟡 Outillé | Je le fais avec un outil (web, Python, fichiers) ; la qualité dépend des sources et des hypothèses |
| 🟠 À brancher | Possible après une installation ou une connexion |
| 🔴 Hors de portée | Je prépare, mais c'est toi (ou un professionnel) qui fais ou valides |

## 1. Vue d'ensemble

| Couche | Ce que ça couvre | Statut |
|---|---|---|
| Méthode et raisonnement | Frameworks (TAM/SAM/SOM, jobs-to-be-done, Lean Canvas, positionnement, pricing…), rédaction, structuration, critique | 🟢 |
| Recherche | Recherche web rapide ou approfondie, lecture de pages, recherche multi-agents en parallèle | 🟡 |
| Calcul | Modèle financier, scénarios, sensibilité, Monte Carlo en Python | 🟢 via `uv run`, sans installation globale |
| Développement | Code, tests, conteneurs, versionnement | 🟢 |
| Production de documents | Markdown par défaut ; sur demande, Google Sheets, Docs et Slides, PDF ou PowerPoint ; pages interactives, graphiques | 🟢 Markdown · 🟠 suite Google (connecteurs à ajouter) |
| Orchestration | Sous-agents, skills, plugins, commandes, hooks, tâches planifiées, mémoire | 🟢 |
| Intégrations | Notion, Slack, Linear, Atlassian, Intercom, Figma… ; Stripe, analytics, CRM via MCP | 🟠 |
| Monde réel | Parler aux clients, vendre, signer, lever des fonds, valider juridiquement, mettre en production sans ton accord | 🔴 |

## 2. Vague 1 : capacités business

### 2.1 Étude de marché (et choix de l'idée)

| Je peux produire | Comment | Statut | Fiabilité |
|---|---|---|---|
| Carte des opportunités d'un domaine (`/business:evaluer-idees`) | Segments, problèmes et leur preuve (tâches déjà payées, avis négatifs, règles contrôlées), puis recherche contradictoire de ce qui les règle déjà ; le manque est calculé | 🟡 | Indices tirés du web, à confirmer en entretien |
| Comparaison d'idées de SaaS (`/business:evaluer-idees`) | Fiches sourcées, puis grille : intensité du problème, ce que les clients paient déjà, accès aux clients, concurrence, faisabilité en solo, et revenu que ton temps permet | 🟡 | Aide à la décision, pas une garantie |
| Taille de marché TAM / SAM / SOM | Triangulation top-down (rapports publics) et bottom-up (nombre de cibles × prix × taux de pénétration réaliste) | 🟡 | Moyenne ; le bottom-up est le plus défendable |
| Panorama concurrentiel | Concurrents directs, indirects et substituts : prix publics, fonctionnalités, positionnement, levées de fonds, avis clients | 🟡 | Haute pour ce qui est public et daté |
| Douleurs et attentes des clients | Analyse des avis (G2, Capterra, magasins d'applications), Reddit, forums métiers | 🟡 | Signal qualitatif, pas statistique |
| Tendances et réglementation | `/business:veille` : revérification des faits qui décident, textes officiels | 🟡 | Tout point juridique est vérifié à la source |
| Client idéal (ICP), personas, segments, jobs-to-be-done | Frameworks et données collectées | 🟢 | Hypothèses à confirmer en entretien |

Limite principale : pas d'accès aux bases payantes (Statista, Gartner, Crunchbase Pro, Similarweb, Semrush, Ahrefs…). 🟠 Si tu as des exports ou des clés API, je les exploite.

### 2.2 Étude de rentabilité (unit economics)

| Je peux produire | Détail | Statut |
|---|---|---|
| Unit economics | Revenu moyen par compte (ARPA), marge brute, coût d'acquisition (CAC) par canal, churn (clients et revenu), valeur vie client (LTV), ratio LTV/CAC, délai de récupération du CAC, rétention nette (NRR) | 🟢 calcul · 🟡 benchmarks |
| Coût de revient | Hébergement et coût par utilisateur, frais de paiement, support, outils ; **coût des API d'IA si ton SaaS en utilise**, souvent le poste qui détruit la marge | 🟡 |
| Point mort | Nombre de clients et revenu mensuel récurrent (MRR) nécessaires pour couvrir les charges, **ta rémunération comprise** | 🟢 |
| Scénarios et sensibilité | Pessimiste, réaliste, optimiste ; quelles hypothèses font le plus bouger le résultat ; simulation Monte Carlo | 🟡 Python via `uv run` |
| Modèle financier vivant | Calcul sur 36 mois en Python à partir de `hypotheses.yaml`, restitué en tableaux Markdown ; sur demande, un Google Sheets avec formules | 🟢 calcul · 🟠 Google Sheets (connecteurs à ajouter, ou fichier .xlsx à importer) |

La mécanique de calcul est sûre, mais le résultat ne vaut que ce que valent les hypothèses. D'où la traçabilité de chaque hypothèse (voir l'architecture, § 7).

### 2.3 Besoin en capital et financement

| Je peux produire | Détail | Statut |
|---|---|---|
| Plan de trésorerie mensuel sur 24 à 36 mois | Consommation de trésorerie (burn), runway, creux de trésorerie | 🟢 |
| Calcul du besoin | Creux de trésorerie maximal plus un coussin de sécurité | 🟢 |
| Stratégie de financement | Bootstrap, préventes et abonnements annuels prépayés, non-dilutif (subventions, prêts d'honneur, aides publiques), banque, business angels, fonds de capital-risque, selon ton ambition | 🟡 dispositifs vérifiés à date et selon ton pays |
| Dilution et table de capitalisation | Simulation des tours, valorisation pré et post-money, réserve d'options (BSPCE en France) | 🟢 |
| Dossiers | Executive summary, pitch deck, one-pager investisseur, dossier de prêt ou de subvention, liste de contrôle de la data room | 🟢 rédaction en Markdown · 🟠 suite Google ou PDF sur demande |

🔴 Pas de conseil juridique, fiscal ou comptable certifié (forme juridique, TVA, statuts et crédits d'impôt comme JEI ou CIR/CII en France, BSPCE) : je prépare et j'explique, un expert-comptable ou un avocat valide.

### 2.4 Business plan

| Je peux produire | Détail | Statut |
|---|---|---|
| Lean Canvas ou Business Model Canvas | Version d'une page, pour itérer vite | 🟢 |
| Business plan complet | Résumé, problème et solution, marché, concurrence, modèle économique, go-to-market, opérations, équipe, prévisionnel, risques, besoin de financement | 🟢 rédaction · 🟡 chiffres |
| Versions par lecteur | Banque, organisme public, business angel, fonds, futur associé | 🟢 |
| Cohérence | Tous les chiffres viennent du modèle financier, jamais retapés à la main | Règle du système |

Format par défaut : Markdown dans le projet. Sur demande : Google Docs ou Slides, PDF, PowerPoint.

### 2.5 Go-to-market

| Je peux produire | Détail | Statut |
|---|---|---|
| Positionnement et messages | Méthode d'April Dunford : alternatives réelles du client, attributs uniques, valeur apportée, cible la plus réceptive, catégorie de marché | 🟢 |
| Pricing et packaging | Métrique de valeur, paliers, freemium ou essai gratuit, remise annuelle, comparaison des prix concurrents, enquête de sensibilité au prix (Van Westendorp) | 🟢 · 🟡 benchmarks |
| Choix des canaux | SEO et contenu, prospection directe, communautés, croissance par le produit, partenariats, marketplaces et intégrations, lancements, publicité ; chaque canal noté selon ta cible et ton budget | 🟢 |
| Plan de lancement sur 90 jours | Objectifs, expériences priorisées (score ICE), métriques du funnel | 🟢 |
| Contenus | Landing page, séquences d'emails, scripts de prospection, posts | 🟢 |
| Découverte client | Guides d'entretien (approche *The Mom Test*), questionnaires, synthèse des entretiens | 🟢 |

🔴 Je n'exécute pas les campagnes (envoi d'emails, publicité, appels). 🟠 Une partie devient possible via des intégrations, toujours avec ton accord. La prospection B2B doit respecter le RGPD.

### 2.6 Transverse : contrôle qualité et décision

- **Avocat du diable et pré-mortem** : chaque hypothèse est attaquée, les failles sont listées. 🟢
- **Vérification des sources** : chaque chiffre est relié à une source datée ou étiqueté « hypothèse ». 🟡
- **Cohérence entre documents** : étude de marché, modèle financier, business plan et deck racontent la même histoire. 🟢
- **Mémos de décision** (go, no-go, pivot) avec des critères posés à l'avance. 🟢

## 3. Vague 2 : capacités produit et UX/UI

La vague business dit à qui vendre, et ce que ces gens paient. Celle-ci dit quoi construire pour eux, à quoi ça ressemble, et comment savoir si ça marche. Elle s'arrête là où commence le code : à une fonction décrite assez précisément pour qu'on puisse vérifier qu'elle est faite.

Les lignes qui portent une commande existent déjà. Les autres décrivent ce que je sais faire, et que la vague contiendra (ordre en § 3.6).

### 3.1 Décider quoi construire

| Je peux produire | Comment | Statut | Limite |
|---|---|---|---|
| Contenu de la première version (`/produit:premiere-version`) | Le parcours du client, chaque fonction reliée à sa preuve, ce qui attend ou se fait à la main, le temps calculé face à ta limite, le test fixé d'avance | 🟢 méthode et calcul · 🟡 estimations | Les heures sont des ordres de grandeur, que ta première fonction livrée corrige |
| Réponse à « et si j'ajoutais… ? » (`/produit:premiere-version`) | Le même calcul : les semaines en plus, et ce qu'il faudrait sortir. L'idée est notée, la version ne change pas | 🟢 | La même |
| Tri des retours après le lancement | Qui demande, combien de fois, ce qu'il fait en attendant ; puis l'ordre de ce qui suit | 🟢 | Il faut de vrais retours |

### 3.2 Concevoir l'expérience

| Je peux produire | Comment | Statut | Limite |
|---|---|---|---|
| Parcours et liste des écrans (`/produit:prototype`) | Chaque étape du client, avec l'écran vide, l'erreur et l'attente, qu'on oublie souvent | 🟢 | |
| Maquette cliquable (`/produit:prototype`) | Un seul fichier HTML, qui s'ouvre dans un navigateur, avec de fausses données, à montrer sur un téléphone | 🟢 | Rien ne s'enregistre : elle sert à montrer, pas à utiliser |
| Relecture de ce que je dessine (`/produit:prototype`) | Un script ouvre chaque écran dans Firefox, aux dimensions d'un téléphone, mesure contrastes et boutons, et suit les liens ; je regarde ensuite les images avant de te donner la maquette | 🟢 testé le 30/12/2026 | Un navigateur d'ordinateur, pas un vrai téléphone. Il faut Firefox ; essayé sous Linux seulement |
| Parcours plus courts (`/produit:design`) | Chaque geste compté en clics et en champs, sur la maquette ; les plus fréquents raccourcis d'abord ; avant et après côte à côte | 🟢 testé le 30/12/2026 | Un compte mesure l'effort, pas la compréhension : seul un essai avec de vraies personnes la juge |
| Design system (`/produit:design`) | Une identité, des couleurs calculées à partir d'un accent, les mots, les motifs et les composants communs ; un guide de style à ouvrir, `tokens.css` pour le code, et un script qui dit quel écran s'en écarte | 🟢 testé le 30/12/2026 | Une identité cohérente et lisible. Une marque forte demande tes références, ou un graphiste |
| Textes de l'interface | Boutons, erreurs, écrans vides, messages envoyés | 🟢 français et anglais · 🟡 autres langues | Une langue que tu ne lis pas se fait relire par quelqu'un dont c'est la langue |
| Travail à partir de tes maquettes Figma | Connecteur Figma | 🟠 à autoriser | |
| Logo, illustrations, photos | Un logo provisoire, dessiné en SVG | 🔴 pour le définitif | C'est le métier d'un graphiste |

### 3.3 Vérifier avec des utilisateurs

| Je peux produire | Comment | Statut | Limite |
|---|---|---|---|
| Plan de test d'une maquette (`/produit:prototype`) | Les tâches à donner, ce qu'on observe sans aider, les seuils fixés d'avance ; cinq personnes au plus, puis on corrige et on recommence | 🟢 | 🔴 C'est toi qui es en face des gens |
| Analyse des séances (`/produit:prototype`) | Tes notes, une par personne, comparées aux seuils ; puis la correction des écrans et une décision proposée | 🟢 | Elle vaut ce que valent les notes |
| Critique d'un écran (agent `relecteur-ecrans`) | Un relecteur séparé, qui n'a pas dessiné l'écran, refait les tâches en le découvrant et le confronte aux règles d'ergonomie connues | 🟡 | Il trouve les défauts évidents, pas ce qui surprendra tes clients |
| Accessibilité | Contrastes, taille des boutons, clavier, libellés | 🟡 | Une partie seulement se vérifie sans utilisateur |

### 3.4 Préparer la réalisation

| Je peux produire | Comment | Statut | Limite |
|---|---|---|---|
| Modèle du métier (`/produit:specifications`) | Méthode DDD : les mots et leur sens, les contextes, les agrégats avec leurs commandes et leurs événements, dessinés comme dans un Event Storming | 🟢 testé le 30/12/2026 | Seul, on n'a pas les désaccords d'un vrai atelier : les questions les remplacent en partie |
| Règles d'une fonction (`/produit:specifications`) | Chaque règle avec ses exemples en Gherkin et son origine ; un script relie le tout à la maquette et aux entretiens, et dit ce qui est prêt à coder | 🟢 testé le 30/12/2026 | Les règles viennent de toi et de tes clients. Ce que personne n'a dit est marqué comme supposé |
| Réponse à « et si… ? » (`/produit:specifications`) | La règle qui couvre le cas ou, s'il n'y en a pas, la plus simple, avec la question à poser | 🟢 | La même |
| Relecture avant de coder (agent `relecteur-specifications`) | Un relecteur séparé déroule chaque règle comme s'il devait la coder, et relit les entretiens cités | 🟡 | Il trouve les trous, pas ce que tes clients ont oublié de dire |
| Données gardées par le produit (`/produit:specifications`) | Lesquelles, pourquoi, jusqu'à quand | 🟢 | À faire valider par un professionnel |

### 3.5 Suivre l'usage après le lancement

| Je peux produire | Comment | Statut | Limite |
|---|---|---|---|
| Ce qu'il faut compter | Les quelques gestes qui montrent qu'un client s'en sert vraiment, revient ou s'en va | 🟢 | |
| Lecture des mesures | À partir d'un export, ou d'un outil d'analyse branché | 🟡 export · 🟠 outil à brancher | Avec trois clients, une conversation apprend plus qu'un graphique |

### 3.6 Dans quel ordre

Chaque étape s'appuie sur la précédente, et une erreur y coûte plus cher à corriger.

| Étape | Commande | Ce que tu obtiens | État |
|---|---|---|---|
| 1 | `/produit:premiere-version` | Ce qu'on construit d'abord, ce qu'on laisse, et en combien de temps | Construite |
| 2 | `/produit:prototype` | Une maquette à montrer sur un téléphone, de quoi la tester avec cinq personnes, puis ce qu'on en tire | Construite |
| 3 | `/produit:design` | Des gestes plus courts, et un design system que la maquette, les spécifications et le code partagent | Construite |
| 4 | `/produit:specifications` | Le modèle de ton métier (DDD), et les prochaines fonctions décrites pour être codées et vérifiées | Construite |
| 5 | `/produit:feuille-de-route` | Après le lancement : les retours triés, et ce qui vient ensuite | Prochaine |

## 4. Vagues 3 et 4 : aperçu

Chaque vague aura sa propre cartographie détaillée au moment de la construire. Voici déjà ce que je couvre.

| Vague | Ce que je sais faire | Déjà disponible | Limites ou à brancher |
|---|---|---|---|
| 3. Réalisation technique | Architecture, code back et front, base de données et migrations, authentification, facturation (Stripe), tests, revue de code, sécurité, conteneurs, intégration continue | git, GitHub CLI connecté, Docker et Compose, uv, services partagés de `~/dev/infra` ; commandes intégrées `/code-review`, `/security-review`, `/simplify` ; travail en parallèle dans des copies de travail séparées (worktrees) | 🔴 mise en production, secrets et dépenses cloud soumis à ton accord ; 🟠 comptes cloud à configurer |
| 4. Gestion de projet | Découpage en lots et en tâches, estimation, planning, suivi d'avancement à partir de git, registre des risques, comptes rendus, rétrospectives | Fichiers du projet, tâches planifiées (point d'avancement hebdomadaire) | 🟠 Linear ou Atlassian à autoriser ; Asana est configuré mais sa connexion échoue ; les estimations restent indicatives |

## 5. Boîte à outils disponible ici

État vérifié sur ta machine le 14/12/2026, sauf mention d'une autre date.

| Capacité | Outil | Usage | Statut |
|---|---|---|---|
| Recherche web rapide | WebSearch (mode standard) | Prix des concurrents, chiffres ponctuels, actualité | 🟢 |
| Recherche approfondie | WebSearch (mode extended), skill `deep-research` (sous-agents en parallèle) | Étude de marché, panorama concurrentiel | 🟢 |
| Lecture de pages | Agent `web-fetch` | Pages de prix, rapports publics, avis | 🟢 sauf pages derrière une connexion |
| Calcul | Bash, Python 3.14 et uv | Modèle financier, scénarios, Monte Carlo | 🟢 chaque script déclare ses librairies et `uv run` les installe à la volée (testé) |
| Tableur | Google Sheets (skill `google-workspace`), ou fichier .xlsx | Modèle financier, sur demande | 🟠 connecteurs Google Drive et Google Sheets à ajouter dans claude.ai ; à défaut, fichier .xlsx à importer dans Google Drive (génération testée) |
| Documents | Google Docs (skill `google-workspace`) | Business plan à partager, sur demande | 🟠 connecteur Google Docs à ajouter ; Markdown par défaut |
| Présentations | Google Slides (skill `google-workspace`), ou skill `pptx` | Pitch deck, sur demande | 🟠 connecteur Google Slides à ajouter ; un fichier .pptx demanderait d'installer Node.js |
| PDF | Skill `pdf` | Business plan, dossiers de financement, sur demande | 🟡 librairies Python via `uv run`, pas encore testé |
| Documents partageables | Claude Docs (skill `docs`) | Business plan commentable, export Word ou PDF | 🟢 sans installation |
| Voir une page web | Firefox, déjà installé, lancé sans fenêtre | Mesurer et relire une maquette aux dimensions d'un téléphone | 🟢 testé le 30/12/2026, sans rien installer |
| Pages interactives | Artifacts | Simulateur de rentabilité, tableau de bord des KPI, prototypes, formulaires qui conservent leurs données | 🟢 sans installation |
| Graphiques | Skill `dataviz`, outil `chart` | MRR, trésorerie, scénarios | 🟢 |
| Développement | git, GitHub CLI connecté, Docker et Compose, services partagés de `~/dev/infra` | Vague 3 : code, tests, conteneurs | 🟢 |
| Recherche utilisateur et design | Skills `design:*` | Guides d'entretien, synthèses, critique, design system, accessibilité, textes d'interface | 🟢 |
| Sous-agents | Outil Agent | Rôles spécialisés, travail en parallèle | 🟢 |
| Création de skills | Skill `skill-creator` | Créer, tester (evals) et optimiser nos skills | 🟢 |
| Automatisation | Skill `schedule` (agents planifiés dans le cloud), `/loop`, hooks | Veille concurrentielle mensuelle, sur demande, point d'avancement, revue des KPI | 🟢 |
| Mémoire | `CLAUDE.md`, fichiers des projets, mémoire persistante | Continuité entre les sessions | 🟢 |
| Connecteurs | Notion, Slack, Linear, Atlassian, Intercom, Figma | Documents, notifications, gestion de projet, retours clients, maquettes | 🟠 à autoriser dans les réglages des connecteurs claude.ai ou via `/mcp` ; Asana est configuré mais sa connexion échoue, à réessayer |
| Données métier | Serveurs MCP (Stripe, analytics, CRM, Google Sheets…) | Métriques réelles après le lancement | 🟠 à brancher |

## 6. Les briques Claude Code pour construire le système

| Brique | Où, dans notre système | Rôle | Exemple |
|---|---|---|---|
| Catalogue de plugins | `agent_team/.claude-plugin/marketplace.json` | **La distribution** : la base commune, que chaque projet déclare | `agent-team` |
| Plugin | `agent_team/plugins/<nom>/`, décrit par `.claude-plugin/plugin.json` | **Un paquet par vague**, activé projet par projet | `socle`, `business`, `produit`, puis `tech`, `pilotage` |
| Sous-agent | `agents/<nom>.md` dans un plugin | **Un collaborateur** : contexte séparé, prompt système, outils et modèle dédiés ; il rend un résumé | `analyste-marche`, `modelisateur-financier` |
| Skill | `skills/<nom>/SKILL.md` dans un plugin, avec `scripts/`, `references/`, `assets/` | **Un savoir-faire** : méthode, scripts et modèles, chargé seulement quand il sert | `unit-economics`, `tam-sam-som` |
| Workflow | Skill invocable en `/plugin:nom` | **Un processus** qui enchaîne agents et skills dans un ordre défini | `/business:etude-marche` |
| Hooks | `hooks/hooks.json` dans un plugin, ou `.claude/settings.json` | **Garde-fous automatiques** déclenchés par des événements (avant ou après un outil, fin de tâche, début de session) | Recalculer le modèle quand une hypothèse change ; bloquer un livrable sans sources |
| MCP | `.mcp.json` dans un plugin ou un projet | **Connecteurs** vers des données et des outils externes | Stripe, Notion, Google Sheets |
| `CLAUDE.md` | Racine de chaque projet, et de la base | **La constitution** : contexte et règles, chargés à chaque session | Le contexte propre à un SaaS |
| Tâches planifiées | Skill `schedule` | **Agents récurrents** dans le cloud | Veille concurrentielle chaque mois, si tu le demandes |
| Agent SDK | Code Python ou TypeScript | **Alternative** : application autonome hors de Claude Code | Plus tard, pour automatiser hors de l'éditeur |

**Règle de conception**

- **Plugin = une vague** : chaque projet n'active que ce dont il a besoin.
- **Skill = comment faire** : une méthode réutilisable, partagée par plusieurs agents.
- **Agent = qui le fait** : un rôle avec sa propre fenêtre de contexte, idéal pour les tâches qui lisent beaucoup (recherche web, analyse de documents) sans encombrer la session principale.
- **Workflow = quand et dans quel ordre.**
- **Fichiers du projet = mémoire partagée** : les agents se passent le travail par des fichiers, pas par la conversation.

## 7. Limites et garde-fous

| Limite | Risque | Garde-fou dans le système |
|---|---|---|
| Pas de bases de données payantes | Chiffres de marché partiels | Triangulation, priorité au bottom-up ; tu peux fournir des exports |
| Erreurs possibles sur des chiffres ou des citations | Un faux chiffre dans le business plan | Chaque chiffre porte une source (URL et date) ou l'étiquette « hypothèse » ; un agent vérifie |
| Rapports publics biaisés (« un marché de X milliards ») | TAM gonflé | Registre des sources avec niveau de confiance |
| Connaissances arrêtées à une date passée (octobre 2026 pour le modèle actuel) | Informations périmées | Recherche web systématique pour tout ce qui est daté |
| Pas de mémoire entre sessions en dehors des fichiers | Perte de contexte | Tout est écrit dans les fichiers du projet |
| Fenêtre de contexte limitée | Une grosse étude déborde | Sous-agents, livrables écrits en fichiers, résumés courts |
| Pas de validation juridique, fiscale ou comptable | Erreur légale | Points marqués « à faire valider par un professionnel » |
| Je ne remplace pas tes clients | Validation illusoire | Entretiens, préventes et liste d'attente sont des critères obligatoires pour passer à l'étape suivante |
| Pas d'action dans le monde réel sans intégration ni accord | Action non voulue | Toute action externe (envoi, publication, mise en production, dépense) est soumise à ton approbation |

## 8. Architecture

L'architecture est décrite dans [01-architecture.md](01-architecture.md) : la base commune sous forme de catalogue de plugins (un socle, puis un plugin par vague), la structure de chaque projet SaaS, le contrat entre la base et les projets, le détail des vagues construites et la feuille de route.

## 9. Ce dont j'ai besoin pour la suite

Les questions sur un SaaS en particulier (idée, marché, ambition, ressources) ne conditionnent plus la construction de la base : la commande d'accueil `/business:demarrer` les posera pour chaque projet. Les décisions à prendre pour construire la base sont listées dans [01-architecture.md](01-architecture.md), section 10.
