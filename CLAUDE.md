# agent_team : base commune des projets SaaS

Ce dépôt (GitHub : `MountazOmar/claude_agents`) est un catalogue de plugins Claude Code, nommé `agent-team`, partagé par tous les projets SaaS de `~/dev`. Il contient des agents, des skills, des hooks, des modèles et des conventions, et aucune donnée de projet.

## Organisation

- `.claude-plugin/marketplace.json` : le catalogue des plugins.
- `plugins/socle/` : le commun à toutes les vagues (création de projet, conventions, hooks de démarrage et de contrôle).
- `plugins/<vague>/` : un plugin par vague, construites dans l'ordre business, tech, pilotage, produit.
- `docs/` : cartographie des capacités, architecture et décisions.
- `tests/` : tests des scripts, lancés avec `uv run --with pytest pytest -q -p no:cacheprovider tests`.

## Règles pour faire évoluer la base

1. **Rien de propre à un projet ici.** Ce qui concerne un projet se lit dans le dossier de ce projet.
2. **Le contrat avec les projets** est dans `plugins/socle/conventions/projet-saas.md`. Lis-le avant de créer ou de modifier un agent ou un skill. Changer un format de ce fichier oblige à mettre à jour les vagues qui l'utilisent.
3. **Agents et skills génériques** : chemins relatifs à la racine du projet ouvert, jamais de chemin vers un projet précis.
4. **Versions** : toute modification d'un plugin s'accompagne d'une nouvelle `version`, identique dans son `plugin.json` et dans `marketplace.json`, sinon les projets risquent de garder l'ancienne version en cache.
5. **Validation** : `claude plugin validate .` pour le catalogue, `claude plugin validate plugins/<nom>` pour un plugin. Si `claude` n'est pas dans le PATH, le binaire fourni par l'extension VS Code est sous `~/.vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude`.
6. **Nouveaux skills** : suivre la méthode du skill `skill-creator`, avec une description qui déclenche bien et des cas de test dans `evals/` (format lu par `claude plugin eval`).
7. **Scripts Python** : en-tête PEP 723, exécution avec `uv run`. Un script qui écrit dans un projet ne remplace jamais un fichier existant sans le dire.
8. **Langue** : français, en tutoyant l'utilisateur.

## Mode développement

Les sessions ouvertes dans ce dépôt chargent les plugins de `plugins/` directement depuis le disque, grâce à la variable `CLAUDE_CODE_PLUGIN_DIRS` de `.claude/settings.json`. Une modification se teste en relançant la session, sans réinstaller. C'est aussi d'ici qu'on crée un nouveau projet avec `/socle:nouveau-projet`.
