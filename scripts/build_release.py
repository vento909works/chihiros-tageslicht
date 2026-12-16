"""Build clean installation/source ZIPs without caches or private HA data."""

from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT=Path(__file__).resolve().parents[1]
version=json.loads((ROOT/"custom_components/chihiros_daylight/manifest.json").read_text(encoding="utf-8"))["version"]
dist=ROOT/"dist"
dist.mkdir(exist_ok=True)
excluded={".git","__pycache__",".venv","dist",".pytest_cache",".ruff_cache","node_modules"}
files=sorted(p for p in ROOT.rglob("*") if p.is_file() and not excluded.intersection(p.relative_to(ROOT).parts) and p.suffix not in (".pyc",".pyo"))
for kind in ("install","source"):
    target=dist/f"chihiros-tageslicht-{version}-{kind}.zip"
    with ZipFile(target,"w",compression=ZIP_DEFLATED) as archive:
        for path in files:
            rel=path.relative_to(ROOT)
            if kind=="install" and rel.parts[0] not in ("custom_components","docs") and str(rel) not in ("README.md","LICENSE","THIRD_PARTY_NOTICES.md"):
                continue
            archive.write(path,rel.as_posix())
    print(f"{target.name}: {target.stat().st_size} bytes")
checksums="".join(f"{sha256(path.read_bytes()).hexdigest()}  {path.name}\n" for path in sorted(dist.glob("*.zip")))
(dist/"SHA256SUMS.txt").write_text(checksums,encoding="utf-8")
