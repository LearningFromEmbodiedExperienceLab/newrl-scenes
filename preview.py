import json
from pathlib import Path

import numpy as np
import warp as wp
from newrl.visualizations.indoor import indoor_mesh
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial.transform import Rotation
from spatial_memory.render import draw
from spatial_memory.resolution import make_renderer


def main(version):
    canvas = Image.new("RGB", (3 * 320, 6 * 358), "#111c27")
    for i, root in enumerate(sorted(Path("build").glob(f"*@{version}"))):
        path = root / "optix/surface.npz"
        indoor_mesh(path)
        nav = np.load(root / "navigation.npz")["xyz"]
        p = nav[np.argmin(np.linalg.norm(nav[:, :2] - np.array([2, 9]), axis=1))]
        eye = np.array([*p, 0, 0, 0, 1], dtype="f")
        eye[2] += 0.62
        eye[3:] = Rotation.from_euler("zy", [0.32, -0.12]).as_quat()
        if root.name.startswith("office"):
            eye[:3] = [5, 9 + i % 3 * 0.5, 0.65]
            eye[3:] = Rotation.from_euler("y", -0.24).as_quat()
        c, z = draw(make_renderer(path, 320), eye[None], 320)
        im = Image.fromarray(c.reshape(320, 320, 3))
        im.save(root / "preview.png")
        x, y = i % 3 * 320, i // 3 * 358
        canvas.paste(im, (x, y))
        ImageDraw.Draw(canvas).text(
            (x + 8, y + 324), root.name, font=ImageFont.truetype("DejaVuSans.ttf", 19)
        )
        (root / "validation.json").write_text(
            json.dumps(
                {
                    "view": eye.tolist(),
                    "nodes": len(nav),
                    "coverage": float((z > 0).mean()),
                },
                indent=2,
            )
        )
    canvas.save(f"build/preview{version}.jpg", quality=94)


with wp.ScopedDevice("cuda:0"):
    import sys

    main(sys.argv[1])
