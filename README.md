# 3D Studio — Sketchfab vehicle scene

Build a cinematic parked-vehicle Blender scene using the **Sketchfab Download API**.

- Five curated models and license notes: [SKETCHFAB_MODEL.md](SKETCHFAB_MODEL.md)
- List choices: `bash scripts/download_and_build.sh --list`
- Download + import choice 1: `bash scripts/download_and_build.sh 1`
- Scene builder: `scripts/build_scene.py`

## One-time setup

1. Obtain Sketchfab OAuth app credentials and complete the user authorization flow as described in [Sketchfab OAuth docs](https://sketchfab.com/developers/oauth).
2. Add the resulting user OAuth access token to Codespaces Secrets with the exact name `SKETCHFAB_ACCESS_TOKEN`.
3. Restart the Codespace so the secret is available in its environment.

The downloader fetches only the chosen model into a temporary directory, imports it through Blender, then removes the temporary archive/extracted files. It does not reinstall Blender. Keep attribution/license requirements with any published output.

**Important:** Sketchfab Download API access is OAuth-based; a generic API key alone is not sufficient. The first download/import must be run and tested in the user's Codespace.
