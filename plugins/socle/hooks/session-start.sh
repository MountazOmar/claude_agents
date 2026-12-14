#!/usr/bin/env bash
# Hook SessionStart du plugin socle.
# Dans un projet SaaS, repéré par son projet.yaml, il ajoute au contexte de la session
# les conventions communes de la base et la carte d'identité du projet.
# Partout ailleurs, il ne fait rien.
set -euo pipefail

dossier="${CLAUDE_PROJECT_DIR:-$PWD}"
while [ ! -f "$dossier/projet.yaml" ] && [ "$dossier" != "/" ]; do
  dossier="$(dirname "$dossier")"
done
[ -f "$dossier/projet.yaml" ] || exit 0

socle="${CLAUDE_PLUGIN_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"

cat "$socle/conventions/projet-saas.md"
cat <<EOF

## Carte d'identité de ce projet

Fichier \`$dossier/projet.yaml\` :

\`\`\`yaml
$(cat "$dossier/projet.yaml")
\`\`\`
EOF
