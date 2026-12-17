# Sketchfab source selected for the road-scene project

**Model:** Vintage Car by Uğur Yakışık  
**Sketchfab page:** https://sketchfab.com/3d-models/ca762cb927fe4271973ab6a7f32813cd  
**License:** CC BY 4.0 — include attribution in the final video description/credits.  
**Format:** Download as glTF (the existing downloader uses Sketchfab's official Download API).

The model source is recorded here so the project always uses the same asset. Sketchfab's official Download API requires an account token and only returns models whose authors enabled downloads. Never paste the token into chat or commit it to the repository; keep it in a Codespaces secret/environment variable named `SKETCHFAB_TOKEN`.

From the repository root, once the token is available:
```bash
python3 scripts/download_sketchfab.py https://sketchfab.com/3d-models/ca762cb927fe4271973ab6a7f32813cd models
```

Then locate the downloaded `.gltf` file and build the safe parked-car cinematic street scene:
```bash
blender -b -P scripts/build_scene.py -- --model models/<download-folder>/<model-file>.gltf --out renders/road_scene.blend --preview renders/road_preview.png
```

This project scene is a parked-car cinematic environment with camera orbit animation. It does not recreate a vehicle impact, gas-cylinder accident, fire, or explosion.
