#!/usr/bin/env bash
set -euo pipefail

if ! command -v blender >/dev/null 2>&1; then
  echo "ERROR: Blender is not on PATH. This script does not reinstall Blender."
  exit 3
fi
if ! command -v python3 >/dev/null 2>&1; then
  echo "ERROR: python3 is required."
  exit 3
fi

mkdir -p renders
if [[ "${1:-}" == "--list" ]]; then
  python3 scripts/download_sketchfab.py --list
  exit 0
fi

CHOICE="${1:-1}"
if ! [[ "$CHOICE" =~ ^[1-5]$ ]]; then
  echo "Usage: bash scripts/download_and_build.sh [1-5]"
  echo "Use --list to see the five curated models."
  exit 2
fi

python3 scripts/download_sketchfab.py --choice "$CHOICE"
