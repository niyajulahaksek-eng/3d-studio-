#!/usr/bin/env python3
"""Download one curated, downloadable Sketchfab vehicle and build the Blender scene.

Required environment variable: SKETCHFAB_ACCESS_TOKEN
The token must be a user OAuth access token with permission to download models.
Never commit the token or paste it into source code.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import urllib.error
import zipfile
from pathlib import Path

MODELS = [
    {
        "name": "1975 Porsche 911 (930) Turbo",
        "uid": "8568d9d14a994b9cae59499f0dbed21e",
        "license": "CC BY",
        "credit": "Lionsharp Studios",
        "url": "https://sketchfab.com/3d-models/free-1975-porsche-911-930-turbo-8568d9d14a994b9cae59499f0dbed21e",
    },
    {
        "name": "1995 Fiat Punto GT",
        "uid": "48db6facb4b64e99b60f36b8c01185e1",
        "license": "CC BY",
        "credit": "Lionsharp Studios",
        "url": "https://sketchfab.com/3d-models/free-1995-fiat-punto-gt-48db6facb4b64e99b60f36b8c01185e1",
    },
    {
        "name": "GMC Motorhome reimagined low poly",
        "uid": "6hiH0iyDqXqtdD9wbqSbyLLhKmz",
        "license": "CC BY",
        "credit": "Lionsharp Studios",
        "url": "https://sketchfab.com/3d-models/free-gmc-motorhome-reimagined-low-poly-6hiH0iyDqXqtdD9wbqSbyLLhKmz",
    },
    {
        "name": "Merc Hovercar",
        "uid": "oFfjKlslHqXgtKdKqEtpffmSv6h",
        "license": "CC BY-SA",
        "credit": "Lionsharp Studios",
        "url": "https://sketchfab.com/3d-models/free-merc-hovercar-oFfjKlslHqXgtKdKqEtpffmSv6h",
    },
    {
        "name": "Porsche 911 Carrera 4S",
        "uid": "d01b254483794de3819786d93e0e1ebf",
        "license": "CC BY-SA",
        "credit": "Lionsharp Studios",
        "url": "https://sketchfab.com/3d-models/free-porsche-911-carrera-4s-d01b254483794de3819786d93e0e1ebf",
    },
]

def list_models():
    for i, m in enumerate(MODELS, 1):
        print(f"{i}. {m['name']} | {m['license']} | {m['url']}")

def request_json(url, token):
    req = urllib.request.Request(url, headers={
        "Authorization": "Bearer " + token,
        "Accept": "application/json",
        "User-Agent": "3D-Studio-Sketchfab-Downloader/1.0",
    })
    with urllib.request.urlopen(req, timeout=60) as response:
        return json.loads(response.read().decode("utf-8"))

def download_file(url, destination):
    req = urllib.request.Request(url, headers={"User-Agent": "3D-Studio/1.0"})
    with urllib.request.urlopen(req, timeout=120) as response, open(destination, "wb") as out:
        shutil.copyfileobj(response, out)

def main():
    parser = argparse.ArgumentParser(description="Download a selected Sketchfab vehicle and build the Blender scene.")
    parser.add_argument("--choice", type=int, choices=range(1, 6), help="Model number 1-5")
    parser.add_argument("--list", action="store_true", help="Show the five curated models")
    parser.add_argument("--samples", type=int, default=32)
    args = parser.parse_args()

    if args.list:
        list_models()
        return 0
    if not args.choice:
        parser.error("Choose a model with --choice 1..5, or use --list.")

    token = os.environ.get("SKETCHFAB_ACCESS_TOKEN", "").strip()
    if not token:
        print("ERROR: SKETCHFAB_ACCESS_TOKEN is not set.")
        print("Add your Sketchfab OAuth access token as a Codespaces Secret, then restart the Codespace.")
        return 2

    model = MODELS[args.choice - 1]
    print(f"Selected: {model['name']}")
    print(f"Creator: {model['credit']} | License: {model['license']}")
    print("Requesting a temporary Sketchfab download URL...")

    try:
        payload = request_json(f"https://api.sketchfab.com/v3/models/{model['uid']}/download", token)
        archive_info = payload.get("gltf")
        if not archive_info or not archive_info.get("url"):
            print("ERROR: Sketchfab did not return a glTF download. The model may no longer be downloadable or your account may lack permission.")
            print("API response keys:", ", ".join(payload.keys()))
            return 5

        with tempfile.TemporaryDirectory(prefix="sketchfab_vehicle_") as tmp:
            tmp_path = Path(tmp)
            archive = tmp_path / "model.zip"
            extract_dir = tmp_path / "model"
            extract_dir.mkdir()
            print(f"Downloading archive ({archive_info.get('size', 'unknown')} bytes)...")
            download_file(archive_info["url"], archive)
            with zipfile.ZipFile(archive) as zf:
                zf.extractall(extract_dir)

            candidates = list(extract_dir.rglob("*.gltf")) + list(extract_dir.rglob("*.glb"))
            if not candidates:
                print("ERROR: Download archive did not contain a .gltf or .glb file.")
                return 6
            model_file = candidates[0]
            print("Downloaded model. Starting Blender import and scene build...")

            command = [
                "blender", "-b", "-P", "scripts/build_scene.py", "--",
                "--model", str(model_file),
                "--out", "renders/road_scene.blend",
                "--preview", "renders/road_preview.png",
                "--samples", str(args.samples),
            ]
            subprocess.run(command, check=True)

        # Keep a visible record of the source and license; the downloaded archive is removed.
        Path("renders").mkdir(exist_ok=True)
        attribution = (
            f"Model: {model['name']}" + chr(10)
            + f"Creator: {model['credit']}" + chr(10)
            + f"License: {model['license']}" + chr(10)
            + f"Source: {model['url']}" + chr(10)
        )
        (Path("renders") / "MODEL_ATTRIBUTION.txt").write_text(attribution, encoding="utf-8")
        print(chr(10) + "SUCCESS")
        print("Blender project: renders/road_scene.blend")
        print("Preview image:   renders/road_preview.png")
        print("Temporary model archive and extracted files were deleted to save Codespaces storage.")
        print("Keep MODEL_ATTRIBUTION.txt with the project and follow the model's license.")
        return 0
    except urllib.error.HTTPError as exc:
        print(f"Sketchfab API error: HTTP {exc.code}")
        if exc.code in (401, 403):
            print("Check that the OAuth token is valid and the signed-in account can download this model.")
        return 7
    except Exception as exc:
        print("ERROR:", str(exc))
        return 8

if __name__ == "__main__":
    sys.exit(main())
