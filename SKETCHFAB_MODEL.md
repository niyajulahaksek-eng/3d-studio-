# Sketchfab vehicle choices and scene plan

The project now uses the **Sketchfab Download API**. It no longer uses CGTrader.

## Five curated downloadable vehicles

These are five free Sketchfab vehicle listings with a visible Download 3D Model option when checked. The API will still verify current download permission at runtime.

| Choice | Model | Creator | License | Notes |
|---|---|---|---|---|
| 1 | [1975 Porsche 911 (930) Turbo](https://sketchfab.com/3d-models/free-1975-porsche-911-930-turbo-8568d9d14a994b9cae59499f0dbed21e) | Lionsharp Studios | CC BY | Mid-poly hero car; credit required |
| 2 | [1995 Fiat Punto GT](https://sketchfab.com/3d-models/free-1995-fiat-punto-gt-48db6facb4b64e99b60f36b8c01185e1) | Lionsharp Studios | CC BY | Compact, relatively light model |
| 3 | [GMC Motorhome reimagined low poly](https://sketchfab.com/3d-models/free-gmc-motorhome-reimagined-low-poly-6hiH0iyDqXqtdD9wbqSbyLLhKmz) | Lionsharp Studios | CC BY | 43.4k triangles; older/pre-PBR textures may need tweaking |
| 4 | [Merc Hovercar](https://sketchfab.com/3d-models/free-merc-hovercar-oFfjKlslHqXgtKdKqEtpffmSv6h) | Lionsharp Studios | CC BY-SA | Futuristic option; 34.5k triangles |
| 5 | [Porsche 911 Carrera 4S](https://sketchfab.com/3d-models/free-porsche-911-carrera-4s-d01b254483794de3819786d93e0e1ebf) | Lionsharp Studios | CC BY-SA | Detailed model; 652.8k triangles |

**License note:** CC BY requires attribution. CC BY-SA requires attribution and ShareAlike for adaptations. Check the live listing/license before publishing a final video or distributing a .blend. The vehicle designs may also be protected trademarks/designs.

## How authentication works

Sketchfab's Download API requires a **user OAuth access token**, not merely a public model URL. The user must be authenticated with Sketchfab and authorize the app. Sketchfab's app registration process may require requesting Client ID/Client Secret from Sketchfab.

- Official Download API: https://sketchfab.com/developers/download-api
- Download workflow: https://sketchfab.com/developers/download-api/downloading-models
- OAuth setup: https://sketchfab.com/developers/oauth

Store the resulting user access token in GitHub Codespaces Secrets as:

`SKETCHFAB_ACCESS_TOKEN`

Never put the token in a source file, commit, or chat message.

## Download and import

The script asks Sketchfab for a short-lived glTF archive URL, downloads the ZIP to a temporary directory, extracts the glTF/GLB, runs Blender in background mode to import it, and then deletes the temporary download to avoid filling the repository/Codespaces workspace.

From the repository root:

```bash
bash scripts/download_and_build.sh --list
bash scripts/download_and_build.sh 1
```

Choose 1-5. Output:
- `renders/road_scene.blend`
- `renders/road_preview.png`
- `renders/MODEL_ATTRIBUTION.txt`

Only one selected model is downloaded per run. Blender must already be installed and available on PATH. The assistant can edit repository source files, but cannot run the user's Codespaces terminal; the first real download/import/render still needs to be run there and verified.
