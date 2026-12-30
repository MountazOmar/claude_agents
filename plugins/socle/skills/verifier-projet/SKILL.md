---
name: verifier-projet
description: Vérifie la cohérence d'un projet SaaS de la base agent-team — carte d'identité, hypothèses chiffrées, registre des sources, identifiants de sources (S-…) et d'entretiens (E-…) cités dans business/, etudes/, produit/ et livrables/ — et dit comment corriger chaque problème. Utilise ce skill après toute étude ou modification des fichiers de business/, avant de livrer ou de partager un document du projet, et dès que l'utilisateur demande si son projet est cohérent, si ses chiffres sont bien sourcés ou s'il manque des sources.
---

# Vérifier la cohérence d'un projet

Une source disparue du registre, ou une hypothèse marquée « sourcé » sans source, ne se voit pas à la lecture mais fragilise tout ce qui en dépend : modèle financier, business plan, pitch. Le script `scripts/verifier_projet.py`, dans le dossier de ce skill, fait ce contrôle sans rien modifier.

## Déroulé

1. **Lance le script** depuis le projet :

   ```bash
   uv run <dossier de ce skill>/scripts/verifier_projet.py
   ```

   Il remonte jusqu'au `projet.yaml` le plus proche ; `--dossier <chemin>` vérifie un autre projet.

2. **Lis le code de sortie.**
   - 0 : rien de bloquant, il peut rester des avertissements.
   - 1 : des erreurs.
   - 2 : le dossier n'est pas un projet de la base ; propose `/socle:nouveau-projet`.

3. **Corrige, ou fais corriger.**
   - Si tu viens de produire toi-même les fichiers en cause, au cours d'une étude par exemple, corrige-les et relance le script jusqu'à zéro erreur.
   - Sinon, explique chaque erreur en une ligne avec la correction proposée, et demande avant de modifier les fichiers de l'utilisateur.

   Ne fais jamais disparaître une erreur en inventant une source. Une source manquante se retrouve, dans l'étude qui la cite ou par une nouvelle recherche ; sinon, le chiffre redevient une estimation, marquée comme telle.

4. **Rends compte** en quelques lignes : le nombre d'erreurs et d'avertissements, ce qui a été corrigé, ce qui reste à décider.

## Ce que le script contrôle

| Contrôle | Gravité |
|---|---|
| `projet.yaml` lisible, avec nom, cree_le, stade, marche, ambition et vagues | erreur |
| `business/hypotheses.yaml` lisible, sans entrée en double | erreur |
| chaque hypothèse a valeur, statut, confiance, source et mis_a_jour, avec des valeurs permises | erreur |
| une hypothèse « sourcé » cite au moins une source S-… | erreur |
| chaque identifiant S-… cité existe dans `business/sources.md` | erreur |
| chaque entretien E-… cité a son fichier de notes dans `etudes/clients/entretiens/` | erreur |
| chaque source du tableau d'une étude figure aussi dans le registre | erreur |
| les identifiants du registre sont bien formés et uniques | erreur |
| titre, lien (sans espaces), date de consultation et fiabilité de chaque source | avertissement |
| sources jamais citées, valeurs non numériques, unités manquantes | avertissement |
| hypothèse « validé » qui ne cite ni entretien ni source | avertissement |
