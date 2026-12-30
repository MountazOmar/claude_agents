# claude_agents

Agents, skills et configurations Claude Code communs à tous mes projets SaaS.

Ce dépôt est un catalogue de plugins Claude Code, nommé `agent-team`. Un plugin `socle` fournit ce qui est commun à tous les projets, puis chaque vague d'agents a son propre plugin. Chaque projet SaaS vit dans son propre dossier, à côté de ce dépôt, et n'active que les vagues dont il a besoin.

## Plugins

| Plugin | Rôle | État |
|---|---|---|
| `socle` | Création d'un projet, vérification de sa cohérence, conventions communes chargées au début de chaque session, contrôle automatique des sources | v0.9.0 |
| `business` | Carte des opportunités d'un domaine, choix d'une idée, cadrage avec le fondateur, étude de marché sourcée, découverte client, modèle financier, go-to-market, financement, business plan et pitch deck, revue critique, veille, recalcul automatique | v0.10.1 |
| `produit` | Contenu de la première version, relié aux preuves et au temps disponible ; maquette cliquable et son essai avec cinq personnes ; design system et parcours raccourcis ; spécifications selon la méthode DDD. À venir : feuille de route | v0.4.0 |
| `tech` | Architecture, code, tests, infrastructure | À venir |
| `pilotage` | Découpage, planning, suivi, risques | À venir |

## Trouver une opportunité, puis choisir une idée

Avant de créer un projet, dans une session ouverte dans ce dépôt, donne un domaine :

```
/business:evaluer-idees l'hygiène alimentaire en Belgique
```

Tu obtiens la **carte des opportunités** du domaine : les segments de clients, leurs problèmes et la preuve qu'ils existent, ce qu'ils paient déjà, ce qui existe et ce qui manque. Un analyste cherche les problèmes, un autre essaie de prouver qu'ils sont déjà réglés, et un script en déduit un verdict : opportunité, à vérifier, suspecte (personne ne paie), disputée ou écartée.

Tu peux aussi donner tes idées :

```
/business:evaluer-idees j'hésite entre un outil pour les syndics et une appli de budget
```

Sans domaine ni idée, écris « trouve-moi une idée » : le skill part des métiers que tu connais. Il compare de trois à cinq idées avec tes moyens (temps, revenu visé, contacts), calcule ce que chacune peut rapporter et propose un test court de la première. Tout est rangé dans `~/dev/idees`, hors de ce dépôt public.

## Créer un projet

Dans une session Claude Code ouverte dans ce dépôt, où les plugins sont chargés directement depuis le disque :

```
/socle:nouveau-projet Mon SaaS
```

Le projet est créé dans `~/dev/mon-saas`. Son `.claude/settings.json` déclare ce catalogue et active les plugins : à la première ouverture du projet, accepte l'installation des plugins `agent-team` si Claude Code la propose.

## Choisir quoi construire d'abord

Dans le projet, une fois quelques clients entendus, donne ta liste telle quelle :

```
/produit:premiere-version je veux un agenda, des rappels par SMS, une appli mobile et des statistiques
```

Tu obtiens le parcours de ton client du début à la fin, et pour chaque idée une réponse : on la construit, on la fait à la main au début, elle attend, ou on ne la fera pas. Un script calcule les semaines d'après le temps que tu as vraiment, et donne un verdict : prête à construire, trop grosse, ou à montrer d'abord si trop peu de clients l'attendent.

Ensuite, demande « et si j'ajoutais un chat ? » : tu reçois les semaines en plus et ce qu'il faudrait sortir. L'idée est notée, et la première version ne change pas tant que tu n'as pas tranché. Quand une fonction est finie, dis combien d'heures elle t'a pris : le reste est recalculé avec le même écart.

## Montrer avant de coder

Une fois la première version décidée, demande à la voir :

```
/produit:prototype
```

Tu obtiens une maquette cliquable avec de fausses données, dans un seul fichier à ouvrir dans ton navigateur. Un script vérifie les liens, les contrastes et la taille des boutons, et un relecteur qui n'a pas dessiné les écrans refait les tâches. Il faut Firefox ; sans lui, seul le fichier est contrôlé.

Avec elle vient le plan de l'essai : quoi demander à cinq personnes, ce qui compte comme réussi, et l'engagement à leur proposer à la fin. Les séances, c'est toi. Note chacune dans la fiche de la personne, puis reviens :

```
/produit:prototype j'ai fini mes essais
```

Tu reçois les comptes face aux seuils, les écrans corrigés, et une décision proposée : construire, faire essayer de nouveau, ou retourner voir les clients.

La maquette reste sur ta machine. Pour la voir sur ton téléphone, le skill te donne une commande qui l'ouvre à ton réseau Wi-Fi le temps de l'essai.

## Raccourcir et unifier

Quand la maquette existe, demande moins de clics et une seule identité :

```
/produit:design
```

Un designer reprend les gestes de tes clients, en commençant par ceux qui pèsent le plus sur un mois. Il retire des clics et des champs, donne les mêmes mots et les mêmes motifs à toutes les fonctions, et choisit la couleur, le caractère et les espacements du produit. Un script compte tout avant et après, sur la maquette elle-même : aucun chiffre n'est estimé à l'œil.

Ouvre `produit/design/design-system.html` dans ton navigateur : c'est le guide de style, avec les clics de chaque geste, et ta maquette et ses composants à essayer dans la page.

La suite s'y tient. Chaque fonction décrite porte ses clics et ses champs à ne pas dépasser, et le code reprendra `tokens.css`. Pour changer la couleur, dis « passe l'accent au vert » : la valeur change à un endroit, et tous les écrans suivent.

## Décrire avant de coder

Quand une fonction peut commencer, demande sa description :

```
/produit:specifications
```

Tu obtiens d'abord le modèle de ton métier, selon la méthode DDD (*Domain-Driven Design*) : les mots et leur sens, les contextes, les agrégats avec leurs commandes et leurs événements. Puis, pour les prochaines fonctions à coder, leurs règles, chacune montrée par des exemples en Gherkin que tes tests pourront reprendre. Un script vérifie que tout se tient et dit quelles fonctions sont prêtes à coder.

Chaque règle dit d'où elle vient : racontée par un client, lue, décidée par toi, ou supposée. Une supposition qui coûterait cher à refaire devient une question, et retient la fonction jusqu'à ta réponse.

Demande ensuite « et si l'abonné prévient deux fois ? » : tu reçois la réponse avec sa règle ou, si rien ne le disait, la règle la plus simple à confirmer.

Le skill s'arrête avant le code : l'architecture et la base de données viendront avec la vague technique.

## Contrôles automatiques

Dans un projet, des scripts passent à la fin de chaque réponse de Claude, sans consommer de quota quand tout va bien :

- **Une hypothèse a changé** : le prévisionnel et les livrables assemblés sont recalculés, et tu vois ce qui a bougé.
- **Un chiffre n'a pas d'origine**, ou une source manque au registre : Claude est prévenu et corrige, ou te demande.

Un livrable modifié à la main n'est jamais remplacé. Pour tout couper dans un projet, ajoute `controles_automatiques: false` à son `projet.yaml`.

## Utiliser un projet

Dans une session ouverte dans le dossier du projet :

| Commande | Effet |
|---|---|
| `/business:demarrer` | Recueille ton idée, ton ambition et tes moyens (temps, budget, revenu visé), les inscrit dans le projet, puis confronte l'objectif aux moyens dans `etudes/cadrage.md` |
| `/business:etude-marche` | Étude de marché en trois volets (taille et segments, concurrence, clients et environnement), avec sources datées, puis synthèse et recommandation dans `etudes/marche/` |
| `/business:decouverte-client` | Prépare les entretiens avec des clients potentiels (hypothèses à tester, recrutement, guide, fiche de notes), puis les analyse et met à jour les hypothèses |
| `/business:modele-financier` | Calcule à partir des hypothèses l'économie unitaire et un prévisionnel sur 36 mois par scénario, avec trésorerie, besoin de financement, mois d'équilibre et sensibilité, dans `etudes/finance/`. Répond aussi à « et si… ? » sans toucher au projet |
| `/business:gtm` | Prépare ton lancement commercial : client de départ, positionnement, options de prix, canaux à tester avec leurs seuils et plan sur 90 jours qui tient dans ton temps, dans `etudes/gtm/`, avec son effet dans le modèle financier |
| `/business:financement` | Calcule ce qui te manque pour tenir, coussin de sécurité compris, cherche d'abord à le réduire, puis compare les sources d'argent (clients, apport, aides, prêts, investisseurs) avec leurs conditions datées, dans `etudes/financement/` |
| `/business:business-plan` | Écrit le business plan et le pitch deck pour un lecteur précis (banque, investisseur, associé…), dans `livrables/`. Les chiffres viennent du modèle financier et se mettent à jour avec lui, et une revue critique précède la remise |
| `/business:challenge` | Fait attaquer un document ou une décision par un contradicteur : chiffres faux, sources, contradictions, hypothèses fragiles, questions du lecteur, raisons d'échouer. Rapport dans `etudes/revues/` |
| `/business:veille` | Revérifie sur le web les faits dont dépendent tes décisions (prix et offres des concurrents, règles, partenaires), cherche les nouveaux entrants, et dit ce que chaque changement touche dans ton projet. Tu la lances toi-même, une fois par mois par exemple. Rapport dans `etudes/veille/` |
| `/produit:premiere-version` | Décide ce que contient la première version : parcours du client, fonctions reliées à leur preuve, ce qui attend ou se fait à la main, semaines calculées, test qui décide. Dans `produit/` |
| `/produit:prototype` | Dessine la maquette cliquable de la première version, la mesure, la fait relire et prépare son essai avec cinq personnes. Après les séances, analyse les notes, corrige les écrans et propose une décision. Dans `produit/maquette/` |
| `/produit:design` | Retire les clics et les champs de trop des gestes fréquents, puis fixe une seule identité pour tout le produit : mots, motifs, composants, couleurs, tailles. Compte avant et après, et le reporte dans la maquette et les spécifications. Dans `produit/design/` |
| `/produit:specifications` | Décrit les prochaines fonctions à coder selon la méthode DDD : modèle du métier, règles et cas d'erreur avec leurs exemples, origine de chaque règle, questions à trancher, puis ce qui est prêt à coder. Répond aussi à « et si… ? ». Dans `produit/domaine.md` et `produit/specifications/` |
| `/socle:verifier-projet` | Vérifie que chaque chiffre renvoie à une source du registre ou à une hypothèse tracée, et chaque entretien cité à ses notes |

Une demande en langage courant suffit aussi, par exemple « fais l'étude de marché de mon projet ».

## Installer le catalogue sur une autre machine

```
/plugin install socle --marketplace MountazOmar/claude_agents
```

## Documentation

- [Cartographie des capacités](docs/00-cartographie-capacites.md)
- [Architecture](docs/01-architecture.md)
- [Conventions des projets](plugins/socle/conventions/projet-saas.md)
