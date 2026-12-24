#!/usr/bin/env bash
# Builds the documentation site into build/site. Needs agents-atlas installed.
set -euo pipefail

cd "$(dirname "$0")/../.."

agents-atlas build . --output build/site --repository Maria-Cacau/Maria-Cacau-AI --site-name Maria-Cacau-AI
