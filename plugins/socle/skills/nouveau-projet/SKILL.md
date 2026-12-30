---
name: nouveau-projet
description: Crée un nouveau projet SaaS (dans ~/dev par défaut) ou équipe un dossier existant avec la structure commune de la base agent-team — projet.yaml, CLAUDE.md, business/, etudes/, livrables/ — et un .claude/settings.json qui active les plugins de la base. Utilise ce skill dès que l'utilisateur veut démarrer, créer, initialiser ou outiller un projet SaaS, brancher un projet sur la base agent-team, ajouter une vague (business, produit, tech, pilotage) à un projet, ou quand un agent de la base ne trouve pas de projet.yaml.
argument-hint: "[nom du projet] [dossier]"
---

# Créer ou équiper un projet SaaS

Les agents de la base agent-team ne savent travailler que dans un projet qui suit la structure commune : ils lisent d'abord `projet.yaml`, puisent dans `business/`, écrivent dans `etudes/` et `livrables/`. Ce skill pose cette structure et déclare la base dans `.claude/settings.json`, pour que le projet charge ses plugins.

Le travail mécanique est fait par `scripts/init_projet.py`, dans le dossier de ce skill. Le script ne remplace jamais un fichier existant : il crée ce qui manque, et complète seulement `.claude/settings.json` et la liste des vagues de `projet.yaml`. On peut donc l'utiliser sur un projet qui contient déjà du code, et le relancer pour ajouter une vague.

## Déroulé

1. **Recueille le minimum.** Seul le nom est nécessaire. Le dossier par défaut est `~/dev/<nom>`, en minuscules et avec des tirets (`Compta Facile` donne `~/dev/compta-facile`). Le stade (`idee` par défaut), le marché, l'ambition (`bootstrap`, `levee` ou `a-definir`) et les vagues (`socle,business,produit` par défaut) sont facultatifs. Reprends ce que l'utilisateur a déjà dit sans le questionner sur le reste : l'entretien de démarrage de la vague business s'en chargera.

2. **Si le dossier existe déjà, simule d'abord.** L'option `--simulation` montre ce qui serait créé, conservé ou complété, sans rien écrire :

   ```bash
   uv run <dossier de ce skill>/scripts/init_projet.py --dossier ~/dev/compta-facile --nom "Compta Facile" --marche France --ambition bootstrap --simulation
   ```

   Si le plan ne contient que des créations et des compléments, continue sans attendre. S'il affiche des remarques (base déclarée autrement, plugin désactivé, format inattendu), montre-les à l'utilisateur avant d'aller plus loin.

3. **Applique** la même commande sans `--simulation`. Autres options : `--stade`, `--vagues socle,business,produit`, `--base <dossier>` si la base n'est pas dans `~/dev/agent_team`, `--github <propriétaire/dépôt>` pour déclarer la base par son dépôt GitHub plutôt que par son dossier local.

4. **Garde ce que l'utilisateur a déjà dit de son idée.** S'il l'a décrite, reporte-la en une ou deux phrases dans `business/contexte.md` (sous « Vision » ou « Problème ») et dans la section « Contexte » du `CLAUDE.md` du projet, avec ses mots, sans rien ajouter ni chiffrer. Sinon, cette information se perd avant l'entretien de démarrage.

5. **Rends compte** en quelques lignes : le dossier, ce qui a été créé, les vagues activées et celles qui ne sont pas encore disponibles dans la base. Tiens-t'en à la création du projet : l'analyse du marché, de la réglementation ou du nom viendra avec la vague business, sources à l'appui, alors qu'un avis donné ici de mémoire serait invérifiable. Puis explique la suite :
   - ouvrir le dossier du projet dans une nouvelle session Claude Code, et accepter l'installation des plugins `agent-team` si Claude Code la propose ;
   - les conventions communes seront alors chargées au début de chaque session ;
   - une vague « pas encore disponible » s'ajoutera en relançant ce skill quand elle existera.

6. **Propose git** si le dossier n'est pas un dépôt : `git init` puis un premier commit. Demande avant de le faire, car c'est le dépôt de l'utilisateur.

## Si le script refuse

Il refuse de créer un projet dans la base, dans le dossier qui contient la base (`~/dev` lui-même) ou dans le dossier personnel : les données d'un projet ne doivent ni se mélanger à la base ni s'éparpiller. Il refuse aussi de toucher à un `.claude/settings.json` qui n'est pas du JSON valide. Son message dit quoi corriger : relaie-le à l'utilisateur.
