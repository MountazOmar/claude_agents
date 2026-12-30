# Architecture de la base commune `agent_team`

> v0.16 · 30/12/2026 · Socle v0.9.0 ; vague business v0.10.1, complète : carte des opportunités, choix d'une idée, cadrage, étude de marché, découverte client, modèle financier, go-to-market, financement, business plan et pitch deck, revue critique et veille ; vague produit v0.4.0, en cours : contenu de la première version, maquette cliquable, design system et parcours raccourcis, puis spécifications selon la méthode DDD. Le tout est testé sur des cas d'essai fictifs, dont un étudié avec de vraies données. Complète la [cartographie des capacités](00-cartographie-capacites.md).

## 1. Le principe

`~/dev/agent_team` est la **base commune** à tous tes projets SaaS. Elle contient les agents, les skills, les hooks, les modèles et les conventions, et aucune donnée propre à un projet.

Chaque SaaS vit dans son propre dossier, à côté de la base, avec ses données (business, études, livrables), son code et son contexte. Les agents sont génériques : ils travaillent sur le projet dans lequel la session est ouverte.

```
~/dev/
├── agent_team/     # la base commune (ce dépôt) : agents, skills, conventions
├── infra/          # services partagés : Postgres, Redis, Maildev, émulateur AWS, Portainer
├── idees/          # idées à comparer avant de créer un projet, par /business:evaluer-idees
└── <mon-saas>/     # chaque SaaS, créé par /socle:nouveau-projet
```

## 2. Les vagues

La base se construit en quatre vagues, précédées d'un socle commun. Chaque vague est un plugin, que chaque projet active quand il en a besoin.

| Ordre de construction | Plugin | Mission | État |
|---|---|---|---|
| 0 | `socle` | Commun à toutes les vagues : création d'un projet, vérification de sa cohérence, conventions, chargement des conventions à chaque session | Construit (v0.9.0) |
| 1 | `business` | Décider et chiffrer : marché, rentabilité, capital, business plan, go-to-market | Construit (v0.10.1) |
| 2 | `produit` | Décider quoi construire et le concevoir : première version, maquettes, tests avec des utilisateurs, design system, spécifications, feuille de route | En cours (v0.4.0) |
| 3 | `tech` | Réaliser : architecture, code, tests, infrastructure, sécurité | À concevoir |
| 4 | `pilotage` | Organiser et suivre : découpage, planning, avancement, risques | À concevoir |

Dans un projet, on suit en général le même ordre : du business au produit, puis à la technique, et le pilotage accompagne l'ensemble. Les vagues échangent par des fichiers du projet, dans des formats fixés par le socle (§ 6), pour que chaque nouvelle vague se branche sur les précédentes.

## 3. Comment la base atteint les projets

Mécanisme vérifié dans Claude Code 2.1.346 :

- **`agent_team` est un catalogue de plugins** (une « marketplace » au sens de Claude Code). Le fichier `.claude-plugin/marketplace.json` déclare les plugins.
- **Chaque projet déclare la base et choisit ses vagues** dans son `.claude/settings.json`, écrit par `/socle:nouveau-projet` :

  ```json
  {
    "extraKnownMarketplaces": {
      "agent-team": {
        "source": { "source": "directory", "path": "/home/<utilisateur>/dev/agent_team" },
        "autoUpdate": true
      }
    },
    "enabledPlugins": {
      "socle@agent-team": true
    }
  }
  ```

- **Les commandes portent le nom de leur plugin** : `/socle:nouveau-projet`, `/business:etude-marche`… Deux vagues ne peuvent pas entrer en collision.
- **Mise à jour** : avec `autoUpdate`, le catalogue et les plugins installés se mettent à jour au démarrage de Claude Code.
- **Mode développement** : le `.claude/settings.json` de la base définit `CLAUDE_CODE_PLUGIN_DIRS=~/dev/agent_team/plugins`. Toute session ouverte dans la base charge donc les plugins directement depuis le disque, et une modification se teste en relançant la session. Un chemin relatif ne fonctionne pas, un chemin commençant par `~` si.
- **Autre machine** : le dépôt `MountazOmar/claude_agents` sert de source. On installe avec `/plugin install socle --marketplace MountazOmar/claude_agents`, et `/socle:nouveau-projet` accepte l'option `--github MountazOmar/claude_agents`.

**Pourquoi des plugins plutôt que des copies ou des liens symboliques ?** Une seule source versionnée, une activation par projet et par vague, et le mécanisme officiel pour livrer ensemble agents, skills, hooks et connecteurs.

**Vérifié** : le chargement des plugins depuis le disque, l'ajout des conventions au contexte au démarrage d'une session, et la création d'un projet par le skill, de bout en bout.

**Reste à vérifier** à la première ouverture d'un projet : l'installation des plugins que Claude Code doit proposer à partir de `.claude/settings.json`, et le délai de prise en compte d'une nouvelle version de la base.

## 4. Structure du dépôt `agent_team`

```
agent_team/
├── .claude-plugin/
│   └── marketplace.json            # catalogue : socle, puis business, produit, tech, pilotage
├── .claude/settings.json           # mode développement : plugins chargés depuis le disque
├── plugins/
│   ├── socle/
│   │   ├── .claude-plugin/plugin.json
│   │   ├── conventions/
│   │   │   └── projet-saas.md      # le contrat commun (§ 6)
│   │   ├── hooks/
│   │   │   ├── hooks.json          # déclare les hooks de démarrage et de fin de réponse
│   │   │   ├── session-start.sh    # charge les conventions et la carte d'identité du projet
│   │   │   ├── lancer.sh           # trouve le projet, puis lance un contrôle ; ne fait rien ailleurs
│   │   │   └── controler_sources.py  # signale les erreurs de sources apparues pendant la session
│   │   ├── skills/
│   │   │   ├── nouveau-projet/     # crée ou équipe un projet : scripts/init_projet.py
│   │   │   └── verifier-projet/    # contrôle hypothèses, sources et citations : scripts/verifier_projet.py
│   │   └── templates/projet/       # modèle d'un projet SaaS (§ 5)
│   ├── business/
│   │   ├── .claude-plugin/plugin.json
│   │   ├── hooks/                  # recalculer.py : prévisionnel et livrables périmés, chiffres sans origine
│   │   ├── agents/
│   │   │   ├── analyste-marche.md  # recherche web sourcée : un volet d'étude, une carte des opportunités, une idée, un relevé de veille
│   │   │   ├── chercheur-client.md # trouve où recruter les personnes à interroger, analyse des entretiens
│   │   │   ├── modelisateur-financier.md  # structure du modèle, entrées estimées, calcul, synthèse
│   │   │   ├── strategiste-gtm.md  # client de départ, positionnement, prix, canaux, plan sur 90 jours
│   │   │   ├── conseiller-financement.md  # ce qui manque, comment le réduire, où le trouver
│   │   │   ├── redacteur.md        # business plan et pitch deck, sans rien inventer
│   │   │   └── avocat-du-diable.md # attaque un document, avec preuves, sans le modifier
│   │   └── skills/
│   │       ├── evaluer-idees/      # avant le projet : carte des opportunités d'un domaine, puis comparaison d'idées
│   │       │   ├── SKILL.md
│   │       │   ├── references/     # carte (demande, offre), fiche d'une idée, grille, repères de vente sourcés
│   │       │   └── scripts/        # cartographier.py : manque et verdict de chaque problème ; comparer_idees.py : revenu et classement
│   │       ├── demarrer/           # cadrage avec le fondateur : contexte, ambition, moyens, confrontation
│   │       ├── etude-marche/       # lance trois analystes en parallèle, consolide, synthétise
│   │       │   ├── SKILL.md
│   │       │   ├── references/     # méthode de chaque volet, formats des volets et de la synthèse
│   │       │   └── scripts/reporter_sources.py  # reporte les sources des volets dans le registre
│   │       ├── decouverte-client/  # kit d'entretiens, puis analyse des entretiens et mise à jour des hypothèses
│   │       │   ├── SKILL.md
│   │       │   └── references/     # méthode The Mom Test, formats du kit et de l'analyse
│   │       ├── modele-financier/   # lance le modélisateur, relit le calcul et la synthèse
│   │       │   ├── SKILL.md
│   │       │   ├── references/     # méthode du modèle, format de la synthèse
│   │       │   └── scripts/modele_financier.py  # calcule le prévisionnel, les scénarios et la sensibilité
│   │       ├── gtm/                # lance le stratège, relit la cohérence avec le temps et le modèle
│   │       │   ├── SKILL.md
│   │       │   └── references/     # méthode : client de départ, positionnement, prix, canaux, plan, formats
│   │       ├── financement/        # lance le conseiller, refait ses calculs, consolide ses sources
│   │       │   ├── SKILL.md
│   │       │   └── references/     # méthode : besoin, coussin, sources d'argent, plan, dilution, format
│   │       ├── business-plan/      # rédaction, contrôle, revue, correction
│   │       │   ├── SKILL.md
│   │       │   ├── references/     # méthode : lecteur, scénario de référence, gabarits, formats
│   │       │   └── scripts/assembler.py  # remplit les gabarits avec les chiffres du projet
│   │       ├── challenge/          # revue critique de n'importe quel document business
│   │       │   ├── SKILL.md
│   │       │   └── references/     # méthode : cinq passes, gravité, format du rapport
│   │       └── veille/             # revérifie sur le web les faits qui décident
│   └── produit/
│       ├── .claude-plugin/plugin.json
│       ├── agents/
│       │   ├── designer.md         # raccourcit les gestes et tient le design system
│       │   ├── relecteur-ecrans.md # découvre la maquette et refait les tâches, sans l'avoir dessinée
│       │   └── relecteur-specifications.md  # lit les règles comme celui qui devra les coder, et relit les entretiens cités
│       └── skills/
│           ├── premiere-version/   # ce qu'on construit d'abord, ce qu'on laisse, en combien de temps
│           │   ├── SKILL.md
│           │   ├── references/     # méthode : preuves, parcours, coupes, estimation, test, formats
│           │   └── scripts/premiere_version.py  # contrôle la liste, calcule les semaines et le verdict
│           ├── prototype/          # la maquette cliquable, son essai avec cinq personnes, ce qu'on en tire
│           │   ├── SKILL.md
│           │   ├── assets/base.html  # page de départ : charte, composants, icônes, navigation
│           │   ├── references/     # dessiner.md, puis essayer.md : séances, seuils, analyse
│           │   └── scripts/        # maquette.py et mesurer.js : contrôle, mesure dans Firefox, images
│           ├── design/             # moins de clics et de champs, une seule identité pour tout le produit
│           │   ├── SKILL.md
│           │   ├── assets/design-system.html  # gabarit du guide de style
│           │   ├── references/     # raccourcir.md, puis systeme.md
│           │   └── scripts/design.py  # compte les gestes, calcule les couleurs, compare écrans et spécifications au système
│           └── specifications/     # le modèle du métier (DDD), les règles et leurs exemples, ce qui est prêt à coder
│               ├── SKILL.md
│               ├── references/     # modeliser.md, puis regles-et-exemples.md
│               └── scripts/specifications.py  # relie modèle, règles, preuves et maquette ; dessine le schéma
├── tests/                          # tests des scripts (pytest, lancé avec uv)
├── docs/                           # cartographie, architecture
├── CLAUDE.md                       # règles pour faire évoluer la base
└── README.md
```

Chaque skill a son `SKILL.md`, ses scripts éventuels et ses cas de test dans `evals/`, au format de `claude plugin eval`. Les vagues suivantes ajouteront `plugins/tech/` et `plugins/pilotage/`, chacun avec ses `agents/` et ses `skills/`.

Les conventions et le modèle vivent dans le plugin `socle`, pas à la racine du dépôt : un plugin installé ne voit de façon fiable que ses propres fichiers.

## 5. Structure d'un projet SaaS

La commande `/socle:nouveau-projet` la crée à partir du modèle du socle :

```
~/dev/<mon-saas>/
├── CLAUDE.md               # contexte propre au projet
├── projet.yaml             # carte d'identité : nom, stade, marché, ambition, vagues actives
├── .claude/settings.json   # déclare la base et active les plugins utiles
├── business/               # vague 1 : source de vérité business
│   ├── contexte.md         # vision, problème, cible, tes contraintes
│   ├── hypotheses.yaml     # hypothèses chiffrées et tracées
│   ├── sources.md          # registre des sources datées
│   └── decisions.md        # journal des décisions
├── etudes/                 # analyses en Markdown : cadrage.md, puis marché, clients, finance, GTM, financement, revues…
├── produit/                # vague 2 : source de vérité du produit, créée par /produit:premiere-version
│   ├── fonctions.yaml      # parcours du client, fonctions avec leur preuve et leur estimation, test
│   ├── premiere-version.md # ce qu'on construit d'abord, ce qu'on laisse, et pourquoi
│   ├── maquette/           # maquette.html, plan-de-test.md, puis resultats.md, par /produit:prototype
│   ├── design/             # systeme.yaml (la source), puis design-system.md et .html, tokens.css, mesures.csv, par /produit:design
│   ├── domaine.yaml        # le modèle du métier : contextes, langage, agrégats, questions, par /produit:specifications
│   ├── domaine.md          # ce modèle à lire, avec l'état de chaque fonction
│   ├── specifications/     # un fichier Gherkin par fonction : ses règles et leurs exemples
│   └── decisions.md        # journal des décisions sur le produit
├── livrables/              # documents finaux, assemblés à partir de livrables/gabarits/
└── …                       # dossiers des vagues suivantes, définis avec elles
```

`projet.yaml` est le premier fichier que lit chaque agent, quelle que soit sa vague :

```yaml
# Carte d'identité du projet, lue en premier par tous les agents de la base agent-team.
nom: "Compta Facile"
cree_le: 2026-12-14
stade: idee  # idee | validation | mvp | lance | croissance
marche: "France"  # pays ou zone visée
ambition: bootstrap  # bootstrap | levee | a-definir
vagues: [socle]  # plugins de la base activés pour ce projet
```

Le script ne remplace jamais un fichier existant : dans un projet qui contient déjà du code, il ajoute seulement ce qui manque. Relancé avec `--vagues`, il ajoute une vague sans toucher au reste.

## 6. Le contrat entre la base et les projets

1. **Rien de propre à un projet dans `agent_team`.** Un agent qui a besoin d'une information la lit dans le projet.
2. **Chaque agent lit d'abord `projet.yaml`.** Si le fichier n'existe pas, l'agent s'arrête et propose `/socle:nouveau-projet`.
3. **Les chemins sont relatifs à la racine du projet.** Aucun chemin absolu dans les agents ni dans les skills.
4. **Une session ouverte dans un projet n'écrit jamais dans `agent_team`.** On améliore la base depuis une session ouverte dans `agent_team`.
5. **Les vagues se passent le relais par des fichiers du projet.** Par exemple, `produit` part des entretiens et du client de départ choisis par `business`. `tech` reprendra ses fonctions et leurs règles, chacune sous un identifiant qui ne change jamais (F-01, R-01), les noms de son modèle, et la grille tarifaire pour coder la facturation. Chaque exemple d'une règle deviendra un test.
6. **Les scripts Python déclarent leurs librairies dans leur en-tête** (format standard PEP 723) et s'exécutent avec `uv run`. Il n'y a aucun environnement Python global à maintenir.
7. **Les conventions communes vivent dans le socle** (`plugins/socle/conventions/projet-saas.md`). Au début de chaque session ouverte dans un projet, un hook du socle les ajoute au contexte, avec la carte d'identité du projet. Les modifier dans la base suffit à les mettre à jour partout.
8. **Formats** : Markdown par défaut. Sur demande, la suite Google (Sheets, Docs, Slides) de préférence, sinon PDF ou PowerPoint.

## 7. Vague 1 : business

```
                           TOI (fondateur)
                                  │  /commandes
                                  ▼
               ┌─────────────────────────────────────┐
               │ ORCHESTRATEUR                       │
               │ session principale + CLAUDE.md      │
               └──────────────────┬──────────────────┘
      ┌─────────────┬─────────────┼─────────────┬─────────────┐
      ▼             ▼             ▼             ▼             ▼
  analyste-    chercheur-   modelisateur- strategiste-   conseiller-
   marche        client       financier        gtm       financement
      │             │             │             │             │
      └─────────────┴─────────────┼─────────────┴─────────────┘
                                  ▼  lisent / écrivent
               ┌─────────────────────────────────────┐
               │ business/ = SOURCE DE VÉRITÉ        │
               │ projet · hypothèses · sources       │
               └──────────────────┬──────────────────┘
                        ┌─────────┴─────────┐
                        ▼                   ▼
                    redacteur       avocat-du-diable
                BP et pitch deck   revue, vérification
```

Le dossier `business/` est celui du projet ouvert : chaque projet a sa propre source de vérité.

### L'équipe

| Agent | Mission | Livrables dans le projet | Skills utilisés |
|---|---|---|---|
| `analyste-marche` | Marché, concurrence, clients et environnement : un volet par instance, trois instances en parallèle. Avant le projet, la demande puis l'offre d'un domaine, et une fiche par idée à comparer. Ensuite, un relevé par passe de veille | `etudes/marche/` et `etudes/veille/` ; `~/dev/idees/` avant le projet | `etude-marche`, `evaluer-idees`, `veille` |
| `chercheur-client` | Découverte client : où recruter les personnes à interroger, analyse des entretiens | `etudes/clients/` | `decouverte-client` |
| `modelisateur-financier` | Économie unitaire, prévisionnel, trésorerie, besoin en capital | `etudes/finance/` en Markdown et CSV ; Google Sheets sur demande | `modele-financier` |
| `strategiste-gtm` | Client de départ, positionnement, pricing, canaux, plan sur 90 jours | `etudes/gtm/` ; dans le modèle financier, le plan chiffré (`gtm`) et sa version prudente (`gtm_bas`) | `gtm` |
| `conseiller-financement` | Besoin d'argent, coussin compris ; sources de financement, dilution, plan par étapes | `etudes/financement/` | `financement` |
| `redacteur` | Business plan, pitch deck, résumé d'une page ; **n'invente aucun chiffre** | `livrables/`, à partir de `livrables/gabarits/` | `business-plan` |
| `avocat-du-diable` | Critique, vérification des sources, cohérence, pré-mortem | `etudes/revues/`, un rapport daté par revue | `challenge`, et `business-plan` avant chaque remise |

Construits à ce jour : `/business:demarrer`, qui n'a pas besoin d'agent, `analyste-marche` avec `/business:evaluer-idees` et `/business:etude-marche`, `chercheur-client` avec `/business:decouverte-client`, `modelisateur-financier` avec `/business:modele-financier`, `strategiste-gtm` avec `/business:gtm`, `conseiller-financement` avec `/business:financement`, et `redacteur` et `avocat-du-diable` avec `/business:business-plan` et `/business:challenge`. La veille (`/business:veille`) réutilise `analyste-marche`. Le modèle financier réunit l'économie unitaire, le prévisionnel et la trésorerie, prévus d'abord comme trois skills : ils partagent les mêmes hypothèses et le même calcul. Ce calcul est un script testé (`modele_financier.py`), et non du texte écrit par un modèle de langage. Le go-to-market réunit de même le positionnement, le pricing et le plan, prévus d'abord comme trois skills : le client de départ décide des canaux, et les canaux et le prix décident du modèle financier. Un seul stratège les traite donc ensemble, et chiffre leur effet dans un scénario `gtm` du modèle financier. La découverte client porte sa propre méthode (The Mom Test) dans ses références, plutôt que de dépendre des skills du plugin `design`, qui n'est pas installé partout. Les méthodes prévues comme skills séparés (`tam-sam-som`, `analyse-concurrentielle`) vivent pour l'instant dans les références de `etude-marche`, une par volet ; elles deviendront des skills à part entière quand un autre agent en aura besoin. La vérification des sources, prévue comme skill `sourcing`, est devenue `/socle:verifier-projet`, car toutes les vagues en auront besoin.

### Les commandes

| Commande | Effet | État |
|---|---|---|
| `/business:demarrer` | Entretien avec toi : idée, marché, ambition, moyens. Remplit `business/contexte.md`, `projet.yaml` et les premières hypothèses (statut « décidé »), puis confronte l'objectif aux moyens dans `etudes/cadrage.md` | Disponible |
| `/business:evaluer-idees` | Avant de créer un projet. À partir d'un domaine : la carte des segments, de leurs problèmes prouvés et de ce qui manque dans l'offre. À partir d'idées : compare de trois à cinq idées. Une fiche sourcée par idée, une note sur six critères, le revenu que ton temps permet, un classement calculé et un test court de la première. Range tout dans `~/dev/idees` | Disponible |
| `/business:etude-marche` | Marché, concurrence et clients, en trois volets traités en parallèle, puis une synthèse. Une étude existante se met à jour volet par volet | Disponible |
| `/business:decouverte-client` | Avant les entretiens : hypothèses à tester, recrutement, guide et fiche de notes. Après : analyse, synthèse, mise à jour des hypothèses | Disponible |
| `/business:modele-financier` | Économie unitaire, prévisionnel sur 36 mois par scénario, trésorerie, besoin de financement, mois d'équilibre, sensibilité. Répond aussi à « et si… ? » en comparant des variantes, sans toucher au projet | Disponible |
| `/business:gtm` | Client de départ, positionnement, options de prix, canaux à tester avec leurs seuils, plan sur 90 jours qui tient dans ton temps, et son effet dans le modèle financier (scénario `gtm`, et sa version prudente) | Disponible |
| `/business:financement` | Ce qui manque, coussin de sécurité compris ; comment le réduire ; sources d'argent comparées, avec leurs conditions datées ; plan par étapes ; dilution pour une levée | Disponible |
| `/business:business-plan` | Business plan et pitch deck pour un lecteur précis (banque, investisseur, organisme public, associé, toi), avec les chiffres du modèle, relus par un contradicteur avant d'être remis | Disponible |
| `/business:challenge` | Revue critique de n'importe quel document business : chiffres, sources, contradictions, hypothèses décisives, questions du lecteur, pré-mortem | Disponible |
| `/business:veille` | Revérifie sur le web une courte liste de faits qui décident (prix et offres des concurrents, règles, partenaires), cherche les nouveaux entrants, et relie chaque changement aux hypothèses et aux documents qu'il touche. Lancée à la main ; planifiable sur demande | Disponible |
| `/socle:verifier-projet` | Contrôle de cohérence : hypothèses, registre des sources, sources (S-…) et entretiens (E-…) cités dans les études et livrables | Disponible |

### Une hypothèse tracée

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

### Principes

1. **Une seule source de vérité par projet** : `hypotheses.yaml` alimente le modèle financier, qui alimente le business plan et le deck. Changer une hypothèse met tout à jour.
2. **Un fait n'est pas une hypothèse** : chaque chiffre indique son statut (sourcé, estimé, validé, ou décidé quand c'est un choix du fondateur) et son niveau de confiance.
3. **Des rôles séparés** : les chercheurs collectent, le modélisateur calcule, le rédacteur assemble sans rien inventer.
4. **Une revue critique avant chaque livrable final.**
5. **Tu décides aux points clés** : prix, go ou no-go, financement.
6. **On itère** : Lean Canvas, puis validation, puis business plan complet. Pas l'inverse.

## 8. Vague 2 : produit

Elle répond à trois questions, dans cet ordre : quoi construire d'abord, à quoi ça ressemble, et comment savoir que c'est bien fait. La [cartographie](00-cartographie-capacites.md) (§ 3) détaille ce que je sais faire pour chacune.

```
 business/ et etudes/                 produit/                          code
 entretiens, promesse, temps  ─►  fonctions.yaml = SOURCE DE VÉRITÉ  ─►  vague tech
                                  parcours P-1… · fonctions F-01…
                                  systeme.yaml + motifs M-01…
                                  domaine.yaml + règles R-01…
                                        │            ▲
                                        ▼            │
                                  première version, maquette, tests,
                                  design system, spécifications,
                                  feuille de route
```

| Commande | Effet | État |
|---|---|---|
| `/produit:premiere-version` | Écrit le parcours du client, relie chaque fonction à sa preuve, coupe ce qui attend ou se fait à la main, calcule les semaines face à la limite du fondateur, fixe le test qui décide. Répond aussi à « et si j'ajoutais… ? » : l'idée est notée et chiffrée, la version ne change pas | Disponible |
| `/produit:prototype` | Dessine la maquette cliquable de la première version, avec de fausses données ; la mesure et la regarde dans un navigateur ; la fait relire par `relecteur-ecrans`, qui ne l'a pas dessinée ; prépare les tâches et les seuils de l'essai. Au retour des séances, compte, corrige et propose une décision | Disponible |
| `/produit:design` | Lance l'agent `designer` : il compte les clics et les champs de chaque geste sur la maquette, raccourcit les plus fréquents, puis écrit le design system (identité, motifs, mots, composants). `design.py` calcule les couleurs, les pose dans la maquette, inscrit dans chaque spécification les clics à ne pas dépasser, et signale ce qui s'écarte. `relecteur-ecrans` vérifie ensuite que plus court reste compréhensible | Disponible |
| `/produit:specifications` | Écrit le modèle du métier selon la méthode DDD (langage, contextes, agrégats, commandes, événements), puis les règles des trois prochaines fonctions, chacune avec ses exemples en Gherkin et son origine ; les fait relire par `relecteur-specifications` ; dit ce qui est prêt à coder et quelles questions retiennent le reste. Répond aussi à « et si… ? » | Disponible |
| `/produit:feuille-de-route` | Après le lancement : tri des retours, et ordre de ce qui suit | À construire |

### Principes

1. **Une fonction a une preuve, ou c'est un pari**, et un pari se montre avant de se construire.
2. **Le temps du fondateur est la limite.** Quand ça ne tient pas, on retire une fonction ; on ne baisse pas l'estimation.
3. **Rien ne disparaît sans trace.** Une idée écartée garde sa ligne, sa raison et ce qui la ferait revenir.
4. **Le test est écrit avant le code**, avec des actes et des seuils.
5. **Comprendre n'est pas vouloir.** Une tâche réussie juge l'écran ; seul un engagement juge le besoin.
6. **Moins de clics, à compréhension égale.** On coupe d'abord ce qui se répète le plus, et une question retirée vaut mieux qu'un écran plus chargé.
7. **Une valeur s'écrit à un seul endroit.** Couleurs, mots et motifs vivent dans `systeme.yaml` ; la maquette, les spécifications et le code les reprennent.
8. **Une règle dit d'où elle vient.** Racontée, lue, décidée ou supposée ; une supposition qui coûterait cher à refaire devient une question, et retient la fonction.

## 9. Feuille de route

| Étape | Contenu | Résultat testable | État |
|---|---|---|---|
| 0. Prérequis | Dépôt git relié à GitHub, uv pour les scripts Python. Node.js et LibreOffice ne sont plus nécessaires | Un script qui installe ses librairies à la volée | Fait |
| 1. Socle | Catalogue, plugin `socle` (conventions, hook de démarrage, modèle de projet, `/socle:nouveau-projet`), mode développement | Un projet créé de bout en bout, qui reçoit les conventions | Fait (v0.1.0) |
| 2. Business : marché | `analyste-marche`, `/business:etude-marche`, `/socle:verifier-projet`, puis `chercheur-client` et les guides d'entretien | Une étude de marché sur un cas d'essai | Fait : étude de marché et découverte client, testées sur le cas d'essai |
| 3. Business : cadrage et finance | `/business:demarrer` (objectif et moyens du fondateur), puis `modelisateur-financier`, calcul du modèle en Python, trésorerie, besoin en capital ; Google Sheets sur demande | Un modèle financier sur 36 mois | Fait : cadrage et modèle financier, testés sur le cas d'essai. La feuille Google reste à faire, sur demande |
| 4. Business : go-to-market | `strategiste-gtm`, pricing | Un plan de lancement sur 90 jours | Fait : go-to-market, testé sur le cas d'essai |
| 5. Business : assemblage | `conseiller-financement`, `redacteur`, `avocat-du-diable`, assemblage des chiffres dans les livrables | Un business plan et un pitch deck relus | Fait : financement, business plan, pitch deck et revue critique, testés sur le cas d'essai |
| 6. Business : choix d'une idée et automatisation | `/business:evaluer-idees`, puis contrôles automatiques (hooks) et veille | La vague 1 complète | Fait : choix d'une idée, contrôles automatiques et veille, testés sur le cas d'essai |
| 7. Produit : première version | Cartographie de la vague, `/produit:premiere-version`, dossier `produit/` dans les conventions | Une première version qui tient dans le temps du fondateur | Fait, testé sur le cas d'essai |
| 8. Produit : maquette | `/produit:prototype`, son relecteur, plan de test et analyse | Une maquette prête à montrer à cinq personnes, et une décision tirée de leurs séances | Fait, testé sur des cas d'essai, séances inventées comprises. Aucune vraie personne ne l'a encore essayée |
| 9. Produit : spécifications | `/produit:specifications` et son relecteur, règles et modèle dans les conventions | Une fonction que la vague technique peut coder et vérifier | Fait, testé sur des cas d'essai. Aucune fonction n'a encore été codée à partir d'elles |
| 10. Produit : design | `/produit:design`, l'agent `designer`, design system dans les conventions | Moins de clics et de champs, comptés avant et après, et un seul langage visuel dans la maquette et les spécifications | Fait, testé sur des cas d'essai. Aucune vraie personne n'a encore essayé les écrans raccourcis |
| 11. Produit : feuille de route | `/produit:feuille-de-route` | Après le lancement, les retours triés et l'ordre de ce qui suit | À faire |
| 12 et 13. Vagues 3 et 4 | `tech`, puis `pilotage`. Chacune commence par sa propre cartographie, puis suit la même boucle | Un plugin par vague | À faire |

Chaque étape suit la même boucle : construire, tester sur un cas d'essai, corriger. Les skills sont testés avec `skill-creator`, et leurs cas de test peuvent être relancés avec `claude plugin eval`.

## 10. Décisions

### Prises le 14/12/2026

- `projet-a` était un simple test ; il est supprimé.
- La base vit sur le dépôt GitHub `MountazOmar/claude_agents`.
- Les plugins s'appellent `socle`, `business`, `tech`, `pilotage` et `produit`.
- Les livrables sont en Markdown uniquement par défaut ; PDF ou PowerPoint sur demande.
- Pour la bureautique, la suite Google plutôt que LibreOffice.
- Les conventions communes sont chargées par un hook de démarrage du socle.
- L'étude de marché se fait en trois volets (taille et segments, concurrence, clients et environnement), traités en parallèle par trois instances d'`analyste-marche`. Seule la session principale écrit dans `business/sources.md` et `business/hypotheses.yaml`, pour que deux agents n'écrivent jamais dans le même fichier.
- Chaque étude se termine par `/socle:verifier-projet` : un identifiant de source cité mais absent du registre est une erreur.
- La vague business se teste sur un cas fictif, étudié avec de vraies données. Ses données restent dans son dossier, hors de ce dépôt public. Pour ce cas, les choix du fondateur sont des valeurs d'essai fixées par Claude.
- Les notes d'entretien sont pseudonymisées (E-01, E-02…). Les noms et coordonnées restent dans des fichiers `*.prive.md`, exclus de git par le `.gitignore` du modèle de projet. `/socle:verifier-projet` contrôle que chaque entretien cité a sa note.
- Les agents ne lisent le web qu'avec `WebSearch` et `WebFetch` : ni `curl`, ni script de téléchargement, ni identité de navigateur empruntée. Une page qui refuse la lecture automatique est citée par son extrait, avec cette mention.
- Le modèle financier se calcule avec un script testé, à partir de `etudes/finance/modele.yaml` et des hypothèses. Le modélisateur, qui travaille seul, ajoute lui-même les hypothèses qui manquent au modèle, en les estimant et en les justifiant. Il ne cherche rien sur le web : le sourçage revient à l'étude de marché.
- Les choix du fondateur (budget de départ, temps disponible, revenu visé, prix retenu) sont des hypothèses au statut « décidé ». Les calculs s'en servent ; aucune recherche ne les remplace, seul le fondateur les change.
- Le go-to-market est l'œuvre d'un seul stratège, car ses choix dépendent les uns des autres. Son plan tient dans le temps déclaré par le fondateur. Il ne touche au modèle financier que par deux scénarios calculés par le script, `gtm` et sa version prudente `gtm_bas`. Il ne cherche sur le web que pour combler un manque qui change une recommandation, avec dix sources au plus.
- Les livrables chiffrés sont écrits sous forme de gabarits (`livrables/gabarits/`), où chaque chiffre du projet est un nom. Un script testé (`assembler.py`) y met les valeurs, calculées avec le même moteur que le modèle financier, et signale tout nombre sans origine, ainsi que tout document plus long que sa limite. Changer une hypothèse et relancer le script met les documents à jour ; il reste à relire les phrases autour des chiffres modifiés.
- Le pitch deck et le résumé d'une page, prévus d'abord comme un skill à part, vivent dans `business-plan` : ils racontent la même histoire, avec les mêmes chiffres. Un document suit un seul scénario, `gtm` s'il existe. Ce que le lecteur apporterait (le temps d'un associé, un prêt) se montre à côté, par un scénario qui part de celui-là (`reprend: gtm`). Parti d'un autre, l'écart mélange deux changements : au premier essai, il inversait la conclusion.
- Le modèle financier ignore la taille du marché : il ajoute des clients tant que le fondateur a des heures. Le go-to-market compare donc les ventes prévues à ce que le client de départ peut donner (sa taille, multipliée par les taux de rendez-vous et de signature), et la revue critique refait ce calcul. Sur le cas d'essai, le plan comptait 26 signatures, pour environ 8 possibles. La version prudente du plan baisse aussi un taux de rendez-vous ou de signature : sans cela, elle signait autant de clients que lui.
- Une question « et si… ? » se calcule sans rien écrire dans le projet (`modele_financier.py --essai`). Un scénario n'est ajouté au modèle que s'il sert à une décision ou à un document.
- Une revue critique précède la remise de chaque business plan. L'avocat du diable prouve chaque objection et ne modifie rien ; la session principale vérifie ses objections avant de corriger.
- Le besoin de financement se mesure aussi dans le scénario prudent, avec un coussin, et l'étude cherche à le réduire avant de chercher de l'argent. La dilution se calcule avec le même script que les livrables, sans skill `cap-table` séparé. Un projet autofinancé ne reçoit pas de plaidoyer pour une levée.
- Une étude existante se met à jour volet par volet, sans l'écraser : les nouvelles sources prennent la centaine d'identifiants suivante (S-400…) et la synthèse note la date et l'objet de la mise à jour.

### Prises le 28/12/2026

- Le choix d'une idée précède le projet. Les idées vivent dans `~/dev/idees`, un dossier local : ni dans la base, qui est publique, ni dans un projet, qui n'en porte qu'une. L'idée retenue emporte sa fiche et ses sources dans son projet (`etudes/fiche-idee.md`).
- Une idée se juge d'abord sur les moyens du fondateur. Le script calcule ce que ses heures permettent de vendre, et donc le prix qu'il lui faut selon sa façon de vendre : c'est souvent ce qui écarte le plus d'idées. Le classement est calculé par ce script, et non écrit par un modèle de langage.
- Les taux de vente et de départ viennent d'un seul fichier de repères, avec leurs sources et leurs limites (`references/reperes.md`). Ce sont des ordres de grandeur, justes à un facteur deux près : ils servent à comparer des idées, pas à prévoir un revenu. Le modèle financier garde ses propres hypothèses.
- Une note de 0 élimine une idée. Une note de 0 ou de 3 cite sa preuve, une source ou la parole du fondateur, sinon le script la refuse. L'analyste rapporte des faits sans noter, et ne sait pas quelle idée le fondateur préfère.

### Prises le 29/12/2026

- Les contrôles automatiques passent à la fin de chaque réponse, et non à chaque modification : un changement en plusieurs étapes ne donne pas de fausses alertes. Ils voient aussi ce qui a changé hors de Claude, par exemple dans l'éditeur.
- Ils ne signalent que les problèmes apparus pendant la session, une seule fois, et Claude ne reprend la main qu'une fois par réponse. Ils attendent quand un agent travaille en arrière-plan.
- Le recalcul ne touche qu'à des fichiers déjà produits par un script. Il n'en crée aucun et ne remplace jamais un livrable modifié à la main. Les synthèses écrites sont signalées comme périmées, pas réécrites.
- Les chiffres sans origine sont cherchés dans `livrables/` et dans les hypothèses. Dans `etudes/`, seules les sources citées sont vérifiées : y contrôler chaque nombre donnerait trop de fausses alertes.
- Chaque plugin s'installe seul : `lancer.sh` et la mémoire des problèmes sont donc copiés dans les deux, et un test vérifie que les copies restent identiques.

### Prises le 30/12/2026

- La veille se lance à la main. Une passe planifiée consommerait du quota même quand rien n'a bougé : elle ne se met en place que sur demande explicite.
- Elle suit une liste courte de faits précis, et non « les concurrents » en général : c'est ce qui permet de comparer une passe à la suivante. Un point vu récemment n'est pas relu.
- Un point est inchangé, changé, corrigé ou non vérifié. « Corrigé » veut dire que l'étude se trompait, ce qui n'est pas un mouvement du marché. « Non vérifié » n'est jamais présenté comme « inchangé ». Un script refuse un statut sans preuve.
- Elle signale et chiffre, sans modifier ni hypothèse ni étude : adapter le plan est la décision du fondateur.

- `/business:evaluer-idees` commence par une carte des opportunités quand le fondateur arrive avec un domaine ou sans idée. Une opportunité réunit un segment, un problème constaté, une dépense déjà faite et un manque prouvé. Elle vaut ce que vaut son maillon le plus faible.
- La demande et l'offre sont cherchées par deux analystes, l'un après l'autre : celui qui a trouvé un problème croit facilement que rien ne le règle. Le second doit essayer de prouver que le manque n'existe pas.
- Le manque ne se note pas, il se déduit : un script le calcule d'après ce que chaque solution règle, et le dit non prouvé si moins de trois solutions ont été regardées, ou si l'analyste signale ce qu'il n'a pas pu regarder. Un problème déduit d'une règle, que personne ne décrit, ne peut pas donner une opportunité. Un manque sans dépense existante est « suspect ».
- La carte garde six problèmes au plus. Il faut regarder trois solutions pour chacun : au-delà, la recherche survole et aucun manque n'est prouvé.
- Quand deux analystes cherchent la demande, ils se partagent les clients, jamais les raisons d'acheter. Au premier essai, le meilleur segment avait deux raisons d'acheter, et il est tombé entre les deux analystes. Claude relit donc la demande et cherche lui-même le client évident qui manque, avant de faire chercher l'offre.
- Un accès incertain n'empêche pas une opportunité : il dépend des contacts du fondateur, pas du marché.
- La carte montre la taille de chaque segment à côté de son verdict : dix grands comptes et cinq mille artisans ne se vendent pas de la même façon.
- La carte ne demande pas les moyens du fondateur : ils servent à comparer des idées, pas à décrire un marché. Elle remplace la liste de pistes de la première version.

- La vague produit passe avant la vague technique : il faut savoir quoi construire avant de le construire.
- Le contenu de la première version vit dans `produit/fonctions.yaml`. Un script en tire les tableaux, les semaines et le verdict : une liste écrite par un modèle de langage paraît toujours tenir dans le temps.
- Le skill travaille dans la session principale, avec le fondateur et sans agent : choisir et couper sont ses décisions.
- Il faut trois clients engagés pour dire « prête à construire ». C'est une règle de prudence, pas une mesure : avec deux, un seul départ et le test n'apprend plus rien.
- Sans entretien, le skill ne refuse pas. Il écrit une première version provisoire, faite de paris, avec le verdict « à montrer d'abord ».
- Les heures se comptent sur le haut de la fourchette, et la limite se fixe avant de compter. Si ça dépasse, le skill coupe ou présente le choix ; il ne repousse jamais la limite lui-même.
- La preuve et la taille sont deux questions, et le verdict répond aux deux : « à montrer d'abord, et trop grosse ». Avec un seul mot, la taille cachait le manque de clients.
- « Indispensable » est réservé à ce que le client ne vient pas chercher, comme se connecter ou sauvegarder. Au premier essai, ce mot servait aussi à des étapes du parcours que personne n'avait racontées : ce sont des paris, et le script le refuse.
- Une fonction livrée porte ses heures réelles. Un dépassement se reporte sur tout ce qui reste ; aller plus vite que prévu ne réduit rien, car une bonne surprise ne se répète pas forcément.

- La maquette est un seul fichier HTML, qui ne charge rien d'Internet : il s'ouvre partout, se copie et se suit dans git. Ce n'est pas le début du code ; elle est faite pour être jetée.
- Elle ne montre que la première version. Un écran pour une idée qui attend prendrait la place des autres dans la conversation, et « ça me plaît » ne prouve rien.
- Un script mesure ce que l'œil rate (contrastes, taille des boutons, liens sans suite, écrans impossibles à atteindre) dans le Firefox de la machine, sans rien installer d'autre. Il ne sait pas dire si un écran se comprend : Claude ouvre donc chaque image.
- Celui qui dessine sait où appuyer. Un relecteur séparé refait donc les tâches en découvrant les écrans. Au deuxième essai, il a trouvé deux blocages que ni le script ni l'auteur n'avaient vus : un panier impossible à cocher, et aucun moyen d'annuler.
- Les tâches, les seuils et la demande finale s'écrivent avant les séances. Un seuil manqué retient la fonction de cette tâche ; les autres peuvent commencer.
- Le résultat d'une séance va dans la fiche d'entretien de la personne : ce qu'elle raconte et ce qu'elle fait devant l'écran se lisent ensemble.
- Mettre la maquette en ligne, ou l'envoyer, attend l'accord du fondateur, même avec de fausses données.

- Les spécifications suivent la méthode DDD, celle du fondateur : un langage commun, un seul contexte à construire (deux au plus), des agrégats petits. Microservices et *event sourcing* n'y entrent pas d'office.
- Le modèle couvre toute la première version, parce qu'une frontière se juge sur l'ensemble. Les règles ne s'écrivent que pour les trois prochaines fonctions : écrites trop tôt, elles vieillissent avant d'être codées.
- Une règle dit d'où elle vient. Une règle inventée et une règle vraie se lisent pareil quand un modèle de langage les écrit : le script vérifie donc que l'entretien, la source, la décision ou la question existent, et compte les règles supposées.
- Les règles sont en Gherkin, qu'une personne du métier lit et qu'un outil de test comprend. Le modèle est en YAML : un script en tire les tableaux, le schéma, et les gestes que chaque état interdit, qui sont autant de cas d'erreur à prévoir.
- Un relecteur qui n'a pas écrit les règles les lit comme celui qui devra les coder. Au premier essai, il a trouvé une coche impossible à défaire, et obtenu que la question des paniers reportés retienne la fonction principale.
- Le modèle ne contient que ce que le métier raconte. Au premier essai, il créait chaque nuit les paniers à venir : ce qui se répète se calcule, et seul l'écart s'enregistre.

- L'expérience et l'identité passent avant la vague technique : un écran de trop se retire en une minute dans une maquette, pas dans un produit codé.
- Un seul agent tient les deux. Raccourcir un geste change en même temps ses écrans, ses mots et ses motifs ; deux agents se corrigeraient l'un l'autre.
- Le script compte, l'agent dessine. Les clics et les champs se comptent sur la maquette, avant et après : un modèle de langage qui juge à l'œil trouve toujours qu'il a simplifié.
- Un compte de clics est un signal, pas un but. Aucune étude ne confirme la règle des trois clics, et un écran retiré qui fait hésiter revient. `relecteur-ecrans`, qui n'a rien raccourci, sert de contrepoids : au premier essai, il a vu qu'un raccourci remplaçait une absence par une autre sans le dire.
- Un geste porte le nom de sa commande dans `domaine.yaml` : la même chose a le même nom dans le modèle, la règle, le bouton et le code.
- Un formulaire se raccourcit en posant moins de questions, pas en les serrant sur un écran. Chaque champ qui reste dit pourquoi. À l'essai, un formulaire de dix champs en a gardé deux et un choix : le modèle du métier ne se servait pas des autres.
- Le fondateur choisit une couleur. Le script calcule les autres, refuse celle sur laquelle rien ne se lit, et signale celle de la page de départ, que tous les projets ont. Tout part d'un seul fichier, `systeme.yaml`, que reprennent la maquette, le guide de style et `tokens.css`.
- Les spécifications reçoivent leurs limites du script : clics, champs, motifs. Une règle du métier ne change jamais pour gagner un clic : l'agent dit ce qu'elle coûte, le fondateur tranche.
- Ni thème sombre, ni animations, ni bibliothèque de composants pour l'instant : un grand design system ne se rembourse pas sur un premier produit.

### Encore ouvertes

1. **Connecteurs Google** : les ajouter côté claude.ai (Google Drive et Google Sheets, plus Google Docs ou Slides si besoin) pour que je crée et modifie directement tes fichiers Google. Ce ne sera utile qu'à l'étape finance.
