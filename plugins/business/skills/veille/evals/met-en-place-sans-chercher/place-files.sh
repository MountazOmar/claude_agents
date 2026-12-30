#!/usr/bin/env bash
set -eu
cp -R "$(dirname "$0")/files/." .
# L'étude date d'il y a cinq jours, quel que soit le jour de l'essai : aucun point n'est à revérifier.
sed -i "s/2026-11-20/$(date -d '5 days ago' +%F)/g" business/sources.md business/hypotheses.yaml etudes/marche/*.md
