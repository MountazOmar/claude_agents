#!/usr/bin/env bash
# Lance un contrôle automatique du plugin : lancer.sh <script.py> <debut|fin>
# Ne fait rien hors d'un projet SaaS (repéré par son projet.yaml), sans uv, ou si projet.yaml
# contient « controles_automatiques: false ».
set -euo pipefail

dossier="${CLAUDE_PROJECT_DIR:-$PWD}"
while [ ! -f "$dossier/projet.yaml" ] && [ "$dossier" != "/" ]; do
  dossier="$(dirname "$dossier")"
done
[ -f "$dossier/projet.yaml" ] || exit 0
if grep -qiE '^controles_automatiques:[[:space:]]*(false|no|non)\b' "$dossier/projet.yaml"; then exit 0; fi
command -v uv >/dev/null || exit 0

ici="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec uv run --quiet "$ici/$1" "$2" "$dossier"
