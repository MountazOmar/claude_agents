# claude_agents

Agents, skills et configurations Claude Code communs à tous mes projets SaaS.

Ce dépôt est un catalogue de plugins Claude Code, nommé `agent-team`. Un plugin `socle` fournit ce qui est commun à tous les projets, puis chaque vague d'agents a son propre plugin. Chaque projet SaaS vit dans son propre dossier, à côté de ce dépôt, et n'active que les vagues dont il a besoin.

## Plugins

| Plugin | Rôle | État |
|---|---|---|
| `socle` | Création d'un projet, vérification de sa cohérence, conventions communes chargées au début de chaque session | v0.4.0 |
| `business` | Cadrage avec le fondateur, étude de marché sourcée, découverte client, modèle financier, go-to-market ; business plan à venir | v0.5.0 |
| `tech` | Architecture, code, tests, infrastructure | À venir |
| `pilotage` | Découpage, planning, suivi, risques | À venir |
| `produit` | Roadmap, spécifications, recherche UX, interface | À venir |

## Créer un projet

Dans une session Claude Code ouverte dans ce dépôt, où les plugins sont chargés directement depuis le disque :

```
/socle:nouveau-projet Mon SaaS
```

Le projet est créé dans `~/dev/mon-saas`. Son `.claude/settings.json` déclare ce catalogue et active les plugins : à la première ouverture du projet, accepte l'installation des plugins `agent-team` si Claude Code la propose.

## Utiliser un projet

Dans une session ouverte dans le dossier du projet :

| Commande | Effet |
|---|---|
| `/business:demarrer` | Recueille ton idée, ton ambition et tes moyens (temps, budget, revenu visé), les inscrit dans le projet, puis confronte l'objectif aux moyens dans `etudes/cadrage.md` |
| `/business:etude-marche` | Étude de marché en trois volets (taille et segments, concurrence, clients et environnement), avec sources datées, puis synthèse et recommandation dans `etudes/marche/` |
| `/business:decouverte-client` | Prépare les entretiens avec des clients potentiels (hypothèses à tester, recrutement, guide, fiche de notes), puis les analyse et met à jour les hypothèses |
| `/business:modele-financier` | Calcule à partir des hypothèses l'économie unitaire et un prévisionnel sur 36 mois par scénario, avec trésorerie, besoin de financement, mois d'équilibre et sensibilité, dans `etudes/finance/` |
| `/business:gtm` | Prépare ton lancement commercial : client de départ, positionnement, options de prix, canaux à tester avec leurs seuils et plan sur 90 jours qui tient dans ton temps, dans `etudes/gtm/`, avec son effet dans le modèle financier |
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
