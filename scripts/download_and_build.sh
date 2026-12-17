#!/usr/bin/env bash
set -euo pipefail

# One-command pipeline: Sketchfab glTF download -> Blender import -> .blend + preview.
# Run from the repository root after SKETCHFAB_TOKEN is available in the environment.

MODEL_URL="https://sketchfab.com/3d-models/ca762cb927fe4271973ab6a7f32813cd"
MODEL_UID="ca762cb927fe4271973ab6a7f32813cd"
OUT_DIR="models"
BLEND_OUT="renders/road_scene.blend"
PREVIEW_OUT="renders/road_preview.png"

if [[ -z "${SKETCHFAB_TOKEN:-}" ]]; then
  echo "ERROR: SKETCHFAB_TOKEN is missing."
  echo "Add your own Sketchfab access token as a Codespaces secret named SKETCHFAB_TOKEN,"
  echo "restart the Codespace if needed, then run this script again."
  exit 2
fi

if ! command -v blender >/dev/null 2>&1; then
  echo "ERROR: Blender is not on PATH in this Codespace."
  exit 3
fi

python3 -c "import requests" 2>/dev/null || {
  echo "Installing the Python requests dependency..."
  python3 -m pip install --user requests
}

echo "[1/2] Requesting the Sketchfab glTF archive and extracting model + textures..."
python3 scripts/download_sketchfab.py "$MODEL_URL" "$OUT_DIR"

MODEL_FILE="$(find "$OUT_DIR/$MODEL_UID" -type f \\( -iname '*.gltf' -o -iname '*.glb' \\) -print -quit)"
if [[ -z "$MODEL_FILE" ]]; then
  echo "ERROR: Sketchfab returned an archive, but no .gltf/.glb file was found."
  find "$OUT_DIR/$MODEL_UID" -maxdepth 3 -type f -print || true
  exit 4
fi

mkdir -p renders
echo "[2/2] Importing $MODEL_FILE into Blender and building the parked-car scene..."
blender -b -P scripts/build_scene.py -- --model "$MODEL_FILE" --out "$BLEND_OUT" --preview "$PREVIEW_OUT"

echo "SUCCESS"
echo "Blender project: $BLEND_OUT"
echo "Preview image:   $PREVIEW_OUT"
