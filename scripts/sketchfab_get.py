"""Download a Sketchfab model (glTF zip) via the Download API and unzip it.
Usage: SKETCHFAB_ACCESS_TOKEN=xxx python3 scripts/sketchfab_get.py <model-url-or-uid> [outdir]
Only works for models the owner marked downloadable. Respect each model's license.
"""
import io, os, re, sys, zipfile
import requests

src = sys.argv[1]
out = sys.argv[2] if len(sys.argv) > 2 else "models"
m = re.search(r"([0-9a-f]{32})", src)
if not m:
    sys.exit("Could not find a 32-character model id in: " + src)
uid = m.group(1)
tok = (os.environ.get("SKETCHFAB_ACCESS_TOKEN") or os.environ.get("SKETCHFAB_TOKEN") or "").strip()
if not tok:
    sys.exit("SKETCHFAB_ACCESS_TOKEN is not set (add it under repository Settings > Secrets and variables > Actions).")

api = f"https://api.sketchfab.com/v3/models/{uid}/download"
r = None
for scheme in ("Token", "Bearer"):
    r = requests.get(api, headers={"Authorization": f"{scheme} {tok}"}, timeout=60)
    if r.status_code == 200:
        break
if r.status_code != 200:
    sys.exit(f"Download API said {r.status_code}: {r.text[:300]}")
info = r.json()
url = (info.get("gltf") or {}).get("url")
if not url:
    sys.exit("No glTF download offered for this model. Keys: " + ", ".join(info.keys()))
data = requests.get(url, timeout=300)
data.raise_for_status()
dest = os.path.join(out, uid)
os.makedirs(dest, exist_ok=True)
zipfile.ZipFile(io.BytesIO(data.content)).extractall(dest)
print("Saved to", dest, "->", os.listdir(dest))
