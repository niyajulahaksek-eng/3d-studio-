# Selected CGTrader vehicle and scene plan

## Main vehicle
**Selected model:** Range Rover Sport 2018 — CGTrader free 3D model  
**Model page:** https://www.cgtrader.com/free-3d-models/car/luxury-car/range-rover-sport-2018-6caa7940-daea-4be7-954a-3340c35dad09  
**Verified on the public listing:** Free; formats listed as Blender, FBX and GLB; exterior-only model. The description recommends GLB where FBX material transmission has import issues.  
**License shown on page:** Royalty Free License (no AI). Read the current CGTrader license and creator terms before publishing or redistributing the asset.

Download the **GLB** format from the CGTrader page using its normal website download flow. No CGTrader API token is used by this project. The actual file is not stored in this GitHub repository yet.

## Scene art direction
- Blue-hour / deep navy night sky using Blender's Nishita sky shader.
- Wet dark asphalt boulevard with subtle roughness variation and reflective lane markings.
- Restrained modern city silhouettes with sparse cyan and warm amber windows.
- Warm street lamps, cyan/teal rim lighting and soft amber key light.
- Real downloaded vehicle remains the hero object; no extra placeholder car is generated.
- Smooth 6-second camera orbit around the parked vehicle.
- Cycles CPU render, denoising, AgX, subtle compositor bloom.
- No crash, impact, fire, or explosion simulation.

## Put the downloaded model into Codespaces
1. Download the GLB from the CGTrader model page.
2. In the repository, create `models/inbox/` if it does not exist.
3. Upload the downloaded `.glb` file there. A ZIP containing a GLB is also accepted.
4. From the repository root, run:

```bash
bash scripts/download_and_build.sh
```

The pipeline imports the model and creates:
- `renders/road_scene.blend`
- `renders/road_preview.png`

Blender must already be available on PATH in the Codespace. The import/render pipeline has not yet been executed in the user's Codespace, so the resulting file still needs to be generated and checked there.
