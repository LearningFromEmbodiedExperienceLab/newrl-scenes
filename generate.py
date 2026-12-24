"""Deterministic architectural navigation fixtures. Metres, Z up."""

from pathlib import Path
import json
import numpy as np
import trimesh
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components

FAMILIES = ("warehouse", "office", "workshop", "hotel", "garage", "district")


def make(kind, variant):
    rng = np.random.default_rng(6000 + 100 * FAMILIES.index(kind) + variant)
    out = Path("build") / f"{kind}_{variant:02}@2"
    (out / "optix").mkdir(parents=True, exist_ok=True)
    w, h = 24 + variant * 2, 18 + variant
    space = kind == "district"
    roof = {"office": 6.6, "warehouse": 5.5, "garage": 2.8, "workshop": 4}.get(kind, 3.1)
    boxes = []
    dark = "28333b"
    wood = "ae7549"
    paper = "e3d8c7"
    light = "fcf9e2"
    glass = "517783"
    steel = "73818c"
    accent = ["b85e31", "267b84", "994048"][variant]

    def box(x, y, z, a, b, c, col, solid=True):
        assert min(a, b, c) > 0
        boxes.append(([x, y, z], [a, b, c], col, solid))

    def wall(x, y, a, b):
        box(x, y, roof / 2, a, b, roof, paper)
        box(x, y, 0.1, a + 0.02, b + 0.02, 0.2, dark, False)
        box(x, y, 1.45, a + 0.018, b + 0.018, 0.14, accent, False)

    box(w / 2, h / 2, -0.1, w, h, 0.2, "937762" if kind in ("hotel", "office") else "898b86", False)
    if not space:
        box(w / 2, h / 2, roof + 0.1, w, h, 0.2, paper, False)
        for x in [0, w]:
            wall(x, h / 2, 0.18, h)
        for y in [0, h]:
            wall(w / 2, y, w, 0.18)
        for x in np.arange(2, w, 4):
            for y in np.arange(2, h, 4):
                box(x, y, roof - 0.06, 1.6, 0.25, 0.1, light, False)
    else:
        for x in [0, w]:
            box(x, h / 2, 0.25, 0.25, h, 0.5, steel)
        for y in [0, h]:
            box(w / 2, y, 0.25, w, 0.25, 0.5, steel)
    for x in np.arange(1, w, 1 if kind == "office" else 2):
        box(x, h / 2, 0.001, 0.009, h, 0.002, "696968", False)
    if kind == "warehouse":
        for x in np.arange(3, w - 1, 4.4 - variant * 0.2):
            for y in [h * 0.27, h * 0.73]:
                for dx in [-0.61, 0.61]:
                    for dy in [-2.7, 0, 2.7]:
                        box(x + dx, y + dy, 2, 0.09, 0.1, 4, "254968")
                for level in range(4):
                    z = 0.12 + level
                    box(x, y, z, 1.3, 5.5, 0.12, accent)
                    for j in range(5):
                        if rng.random() < 0.22:
                            continue
                        height = rng.uniform(0.34, 0.86)
                        box(
                            x,
                            y - 2.1 + j * 1.05,
                            z + 0.06 + height / 2,
                            1,
                            0.94,
                            height,
                            rng.choice([wood, "be956d", "dfba88", glass]),
                        )
                        box(
                            x,
                            y - 2.1 + j * 1.05,
                            z + 0.06 + height / 2,
                            1.01,
                            0.07,
                            height + 0.01,
                            paper,
                            False,
                        )
    elif kind == "garage":
        for x in np.arange(3, w, 5):
            for y in [4, h - 4]:
                box(x, y, 1.4, 0.62, 0.62, 2.8, steel)
                for j in range(3):
                    box(x, y, 0.5 + j * 0.32, 0.64, 0.64, 0.15, "e5b438", False)
            box(x, h / 2, 2.55, 0.4, h, 0.42, steel, False)
        for y in (2.6, h - 2.6):
            for x in np.arange(1.6, w - 1, 2.5):
                box(x - 1.2, y, 0.004, 0.08, 4.7, 0.008, light, False)
                if rng.random() < 0.5:
                    continue
                if min(abs(x - a) for a in np.arange(3, w, 5)) < 1.28:
                    continue
                box(x, y, 0.56, 1.75, 4, 0.72, rng.choice([accent, paper, glass]))
                box(x, y, 1.18, 1.55, 2.3, 0.54, dark)
                for dx in (-0.86, 0.86):
                    for dy in (-1.3, 1.3):
                        box(x + dx, y + dy, 0.27, 0.2, 0.65, 0.54, dark)
    elif kind == "hotel":
        for side in [-1, 1]:
            y = h / 2 + side * (1.45 + 0.15 * variant)
            for j in range(6):
                a = w / 6
                x = (j + 0.5) * a
                wall(x - a / 2, (y + (h if side > 0 else 0)) / 2, 0.15, h / 2 - abs(y - h / 2))
                wall(x - 0.78, y, a - 1.56, 0.16)
                box(x + a / 2 - 0.78, y, 2.65, 1.56, 0.16, 0.9, wood, False)
                for dx in [-1.48, -0.11]:
                    box(x + a / 2 + dx, y, 1.1, 0.09, 0.22, 2.2, wood)
                box(x - 0.4, y + side * 3.7, 0.27, 1.8, 2.4, 0.54, wood)
                box(x - 0.4, y + side * 3.7, 0.6, 1.8, 2.4, 0.12, light)
                box(x - 0.4, y + side * 4.6, 0.74, 1.4, 0.41, 0.18, paper)
                box(x - 0.6, y - side * 0.11, 1.4, 0.9, 0.06, 0.7, glass, False)
        box(w / 2, h / 2, 0.004, w, 1.4, 0.008, accent, False)
    elif kind == "office":
        # Split-level offices, no overlapping walkable XY coordinates.
        box((w + 14) / 2, h / 2, 1.5, w - 14, h, 3, steel, False)
        for j in range(20):
            height = 0.15 * (j + 1)
            box(8 + 0.3 * j + 0.15, h / 2, height / 2, 0.3, 3, height, wood, False)
        for sign in [-1, 1]:
            box(11, h / 2 + sign * 1.54, 1.98, 6, 0.08, 3.96, glass)
            box(14, h / 2 + sign * (h / 4 + 0.77), 2.05, 0.12, h / 2 - 1.54, 4.1, glass)
        for x in (3, 8, 17, w - 3):
            floor = 3 if x > 14 else 0
            for y in (3, h - 3):
                box(x, y, floor + 0.38, 2.4, 1, 0.76, wood)
                box(x, y, floor + 1.05, 0.88, 0.11, 0.58, dark)
                box(x, y - 0.06, floor + 1.08, 0.79, 0.03, 0.43, glass, False)
                box(x, y + 1.1, floor + 0.25, 0.58, 0.58, 0.5, accent)
                box(x, y + 1.36, floor + 0.74, 0.58, 0.1, 0.5, accent)
    elif kind == "workshop":
        for x in np.arange(2, w - 1, 4.7):
            for y in (3, h / 2, h - 3):
                if rng.random() < 0.22:
                    continue
                box(x, y, 0.85, 2.8, 1.4, 0.16, wood)
                for dx in [-1.23, 1.23]:
                    for dy in [-0.57, 0.57]:
                        box(x + dx, y + dy, 0.39, 0.12, 0.12, 0.78, dark)
                for j in range(4):
                    z = rng.uniform(0.13, 0.85)
                    box(
                        x - 0.97 + j * 0.65,
                        y,
                        0.93 + z / 2,
                        0.49,
                        0.74,
                        z,
                        rng.choice([accent, steel, glass, wood]),
                    )
                box(x, y + 0.66, 1.47, 2.8, 0.08, 1.1, steel)
        for y in np.arange(1, h, 3):
            for j in range(3):
                box(w / 2, y + j * 0.26, 3.1, w, 0.15, 0.15, [accent, dark, steel][j], False)
    else:
        for x in np.arange(3, w - 1, 6):
            for side in [1, -1]:
                y = side * (h / 2 - 2.1) + h / 2
                height = rng.integers(2, 5) * 3
                box(x, y, height / 2, 5.7, 4, height, rng.choice([wood, paper, "cc9c80", steel]))
                for z in np.arange(1.6, height, 3):
                    for dx in [-1.7, 0, 1.7]:
                        box(x + dx, y - side * 2.03, z, 1.18, 0.1, 1.52, glass, False)
                box(x, y - side * 2.55, 2.65, 5.7, 1.1, 0.15, accent, False)
                box(x, y - side * 3.8, 0.24, 2.4, 0.6, 0.48, wood)
                box(x - 2, y - side * 4, 1.4, 0.3, 0.3, 2.8, wood)
                box(x - 2, y - side * 4, 3.2, 2, 1.9, 1.9, "47764c", False)
    xy = np.stack(np.meshgrid(np.arange(0.075, w, 0.15), np.arange(0.075, h, 0.15)), -1).reshape(-1, 2)
    gap = np.full(len(xy), 10.0)
    for p, s, _, solid in boxes:
        if solid:
            gap = np.minimum(
                gap, np.linalg.norm(np.maximum(abs(xy - p[:2]) - np.array(s[:2]) * 0.5, 0), axis=1)
            )
    x, y = xy.T
    height = np.zeros(len(x))
    if kind == "office":
        on = np.abs(y - h / 2) < 1.5
        height = np.where(x >= 14, 3, np.where(on, np.clip(np.floor((x - 8) / 0.3) + 1, 0, 20) * 0.15, 0))
        gap = np.minimum(gap, np.where(on & (x >= 7.55) & (x < 14), 1.5 - abs(y - h / 2), 10))
    safe = gap > 0.44
    xyz = np.c_[xy, height][safe]

    def graph(pts):
        tree = cKDTree(pts)
        g = tree.sparse_distance_matrix(tree, 0.225, output_type="coo_matrix").tocsr()
        g.eliminate_zeros()
        return g

    _, labels = connected_components(graph(xyz))
    keep = labels == np.bincount(labels).argmax()
    xyz = xyz[keep]
    assert len(xyz) > 3000 and (kind != "office" or np.ptp(xyz[:, 2]) == 3)
    g = graph(xyz)
    np.savez_compressed(
        out / "navigation.npz",
        xyz=xyz.astype("f"),
        clearance=gap[safe][keep].astype("f"),
        costs=g.data,
        indices=g.indices,
        indptr=g.indptr,
    )
    tri = trimesh.creation.box()
    vertices = np.vstack([tri.vertices * s + p for p, s, _, _ in boxes]).astype("f")
    faces = np.vstack([tri.faces + 8 * i for i in range(len(boxes))]).astype("i")
    collision = np.concatenate(
        [
            tri.faces + 8 * i
            for i, (_, _, _, solid) in enumerate(boxes)
            if solid
            or i == 0
            or (kind == "office" and i > 0 and boxes[i][0][2] >= 0.075)
            or boxes[i][0][2] > 2
        ]
    )
    mesh = trimesh.Trimesh(vertices, collision, process=False)
    mesh.remove_unreferenced_vertices()
    mesh.export(out / "collision.ply")
    normals = tri.face_normals
    lightdir = np.array([[0.55, 0.1, 0.8], [-0.4, 0.6, 0.65], [0.3, -0.7, 0.62]])[variant]
    shade = 0.65 + 0.34 * (normals @ lightdir)
    colors = np.array([list(bytes.fromhex(c)) for _, _, c, _ in boxes])
    tex = np.clip(colors[:, None, :] * shade[None, :, None], 0, 255).astype("uint8").reshape(-1, 3)
    np.savez_compressed(
        out / "optix/surface.npz",
        vertices=vertices,
        faces=faces,
        texels=tex,
        tiles=np.c_[np.arange(len(faces)), np.ones(len(faces))].astype("i"),
    )
    (out / "objects.json").write_text(
        json.dumps(dict(family=kind, variant=variant, boxes=boxes), default=float)
    )
    print(out, len(boxes), len(xyz), flush=True)


if __name__ == "__main__":
    for family in FAMILIES:
        for n in range(3):
            make(family, n)
