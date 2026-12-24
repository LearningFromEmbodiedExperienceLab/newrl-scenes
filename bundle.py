"""Package the generated scenes for the NewRL scene fetcher."""

import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(version):
    catalog = {}
    out = Path("release") if version == "2" else Path("release") / "v3"
    out.mkdir(exist_ok=True, parents=True)
    for root in sorted(Path("build").glob(f"*@{version}")):
        record = {}
        for group, files in {
            "core": ["navigation.npz", "collision.ply", "objects.json"],
            "visual": ["optix/surface.npz"],
            "validation": ["preview.png", "validation.json"],
        }.items():
            archive = out / (root.name.replace("@", "-v") + f"-{group}.zip")
            with ZipFile(archive, "w") as z:
                for file in files:
                    z.writestr(
                        ZipInfo(file),
                        (root / file).read_bytes(),
                        compress_type=ZIP_DEFLATED,
                    )
            record[group] = {
                "archive": archive.name,
                "size": archive.stat().st_size,
                "sha256": digest(archive),
                "files": {f: digest(root / f) for f in files},
            }
        catalog[root.name] = record
    assert len(catalog) == 18
    (out / "scenes.json").write_text(json.dumps(catalog, indent=2) + "\n")
    (out / "SHA256SUMS").write_text(
        "".join(f"{digest(p)}  {p.name}\n" for p in sorted(out.glob("*.zip")))
    )


if __name__ == "__main__":
    import sys

    build(sys.argv[1])
