# CGTrader car model workflow

**Model source:** [CGTrader free 3D models](https://www.cgtrader.com/3d-models?free=1)  
Use the Free filter and choose a car/vehicle model that offers a downloadable **GLB or glTF** file (or a ZIP containing one).

## Important: one manual download is required

CGTrader's free-download flow is performed on its website and may require an account, a preparation wait, and is subject to free-download limits. There is no public download API in this project. The repository therefore does not automate CGTrader downloads or bypass its website flow.

1. Open the CGTrader free-model page above in your browser.
2. Choose a free car/vehicle model and check its file formats and license.
3. Use the site's own Free download flow to download the model.
4. In Codespaces, upload the downloaded ZIP, GLB, or GLTF into `models/inbox/`. If the download is a ZIP, the script extracts it.
5. From the repository root, run:

```bash
bash scripts/download_and_build.sh
```

The script finds the GLB/glTF, imports it into Blender, builds the parked-car night-street scene with lighting and an animated camera orbit, and saves:

- `renders/road_scene.blend`
- `renders/road_preview.png`

Blender must already be available on PATH in the Codespace. The scene is a safe parked-car showcase; it does not simulate crashes, fire, or explosions. Check the individual model's license and keep any required creator credit.
