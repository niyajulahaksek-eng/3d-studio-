#!/usr/bin/env bash
set -euo pipefail

# CGTrader manual-download workflow:
# 1) Download a free model from the CGTrader page in a browser.
# 2) Put its ZIP/GLB/GLTF file in models/inbox/
# 3) Run: bash scripts/download_and_build.sh
# This deliberately does not automate CGTrader downloads or bypass its account/download flow.

INBOX="models/inbox"
BLEND_OUT="renders/road_scene.blend"
PREVIEW_OUT="renders/road_preview.png"

if ! command -v blender >/dev/null 2>&1; then
  echo "ERROR: Blender is not on PATH in this Codespace."
  exit 3
fi

mkdir -p "$INBOX" renders
shopt -s nullglob
archives=("$INBOX"/*.zip "$INBOX"/*.ZIP)
if (("${#archives[@]}" > 0)); then
  echo "Extracting downloaded model archive(s)..."
  for archive in "${archives[@]}"; do
    unzip -o "$archive" -d "$INBOX/extracted"
  done
fi

MODEL_FILE="$(find "$INBOX" -type f \( -iname '*.glb' -o -iname '*.gltf' \) -print -quit)"
if [[ -z "$MODEL_FILE" ]]; then
  echo "No .glb/.gltf model found."
  echo "Download a FREE CGTrader model manually, then put its ZIP or GLB/GLTF file here:"
  echo "  $INBOX/"
  echo "CGTrader free models: https://www.cgtrader.com/3d-models?free=1"
  exit 4
fi

echo "Importing $MODEL_FILE into Blender and building the cinematic parked-car scene..."
blender -b -P scripts/build_scene.py -- --model "$MODEL_FILE" --out "$BLEND_OUT" --preview "$PREVIEW_OUT"

echo "SUCCESS"
echo "Blender project: $BLEND_OUT"
echo "Preview image:   $PREVIEW_OUT"
