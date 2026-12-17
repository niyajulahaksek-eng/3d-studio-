# Selected car asset

**Model:** Vintage Car by Uğur Yakışık  
**Sketchfab page:** https://sketchfab.com/3d-models/ca762cb927fe4271973ab6a7f32813cd  
**Model UID:** `ca762cb927fe4271973ab6a7f32813cd`  
**License metadata:** CC BY 4.0 is listed for this asset in the paprika3d public car catalogue. Keep the author/source credit in the final video description.  
**Format requested:** Sketchfab glTF archive, including linked geometry buffers and textures where supplied.

Important: the public catalogue metadata confirms the model identity and listed license, but it does not prove that Sketchfab's Download API currently returns a glTF archive for this account. The pipeline below checks that live. If the author has not enabled downloads, the API will stop with an error; it will not bypass that restriction.

## Run the complete pipeline

The repository now includes `scripts/download_and_build.sh`. It performs the following in one run:
1. Requests the model's official Sketchfab glTF download.
2. Extracts the archive into `models/` (including supplied textures).
3. Finds the `.gltf` or `.glb` file.
4. Imports it into Blender and creates the parked-car night-street scene.
5. Saves `renders/road_scene.blend` and `renders/road_preview.png`.

Sketchfab requires an authenticated account for its Download API. Keep your access token private: configure it as a Codespaces secret/environment variable named `SKETCHFAB_TOKEN`. Never paste it into chat or commit it to this repository.

From the repository root, run:

```bash
bash scripts/download_and_build.sh
```

The script expects Blender to already be available on PATH in the Codespace. It does not reinstall Blender. The scene is a parked-car cinematic showcase with an animated camera orbit; it does not create an impact, fire, or explosion.
