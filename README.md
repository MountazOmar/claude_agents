# claude_agents

Agents, skills et configurations Claude Code communs à tous mes projets SaaS.

Ce dépôt est un catalogue de plugins Claude Code, nommé `agent-team`. Un plugin `socle` fournit ce qui est commun à tous les projets, puis chaque vague d'agents a son propre plugin. Chaque projet SaaS vit dans son propre dossier, à côté de ce dépôt, et n'active que les vagues dont il a besoin.

## Plugins

| Plugin | Rôle | État |
|---|---|---|
| `socle` | Création d'un projet, conventions communes chargées au début de chaque session | v0.1.0 |
| `business` | Marché, rentabilité, besoin en capital, business plan, go-to-market | À venir |
| `tech` | Architecture, code, tests, infrastructure | À venir |
| `pilotage` | Découpage, planning, suivi, risques | À venir |
| `produit` | Roadmap, spécifications, recherche UX, interface | À venir |

## Créer un projet

Dans une session Claude Code ouverte dans ce dépôt, où les plugins sont chargés directement depuis le disque :

```
/socle:nouveau-projet Mon SaaS
```

Le projet est créé dans `~/dev/mon-saas`. Son `.claude/settings.json` déclare ce catalogue et active les plugins : à la première ouverture du projet, accepte l'installation des plugins `agent-team` si Claude Code la propose.

## Installer le catalogue sur une autre machine

```
/plugin install socle --marketplace MountazOmar/claude_agents
```

## Documentation

- [Cartographie des capacités](docs/00-cartographie-capacites.md)
- [Architecture](docs/01-architecture.md)
- [Conventions des projets](plugins/socle/conventions/projet-saas.md)
