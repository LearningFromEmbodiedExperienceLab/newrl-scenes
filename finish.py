"""Combine metre-scaled photographic albedo with Cycles light in triangle tiles."""

import json
import shutil
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates


@lru_cache(None)
def photo(name):
    a = np.asarray(
        Image.open("build/materials/" + name + ".jpg")
        .convert("RGB")
        .resize((512, 512)),
        dtype="f",
    )
    return gaussian_filter(a, (1.45, 1.45, 0)) / a.mean()


def build(src):
    out = src.with_name(src.name[:-1] + "3")
    (out / "optix").mkdir(exist_ok=True)
    for name in ["objects.json", "collision.ply", "navigation.npz"]:
        shutil.copyfile(src / name, out / name)
    data = json.loads((src / "objects.json").read_text())
    family = data["family"]
    boxes = data["boxes"]
    g = np.load(src / "optix/surface.npz")
    vertices, faces = g["vertices"], g["faces"]
    bake = np.load(out / "lighting.npz")
    uv = bake["uv"].astype("f")
    light = gaussian_filter(bake["rgb"], (0.79, 0.79, 0))
    tri = vertices[faces]
    lengths = np.sort(np.ptp(tri, axis=1))[:, 1:]
    sizes = np.clip(70 * np.sqrt(lengths.prod(1)) + 9 * lengths[:, 1], 8, 1664)
    sizes = (sizes * min(1, np.sqrt(48e6 / (sizes @ sizes)))).astype(int)
    offsets = np.cumsum(sizes**2)
    tex = np.empty((offsets[-1], 3), "uint8")
    for i, (p, n, stop) in enumerate(zip(tri, sizes, offsets, strict=True)):
        k = i // 12
        center, s, c, _solid = boxes[k]
        axis = np.ptp(p, axis=0).argmin()
        pos = np.delete(p, axis, axis=1)
        origin = np.delete(center, axis) - np.delete(s, axis) * 0.5
        spans = np.delete(s, axis)
        pattern = "white_plaster_02"
        scale = 2
        if k == 0 or (family == "office" and s[2] == 3 and s[0] > 8 and axis == 2):
            pattern, scale, c = {
                "office": ("herringbone_parquet", 3.2, "be9167"),
                "hotel": ("oak_wood_planks", 3, "b78864"),
                "garage": ("concrete_floor_worn_001", 5, "898a88"),
                "warehouse": ("hangar_concrete_floor", 5, "9b9c99"),
                "workshop": ("concrete_floor_02", 4, "97958d"),
                "district": ("brick_pavement_02", 4, "ae9884"),
            }[family]
        elif family == "district" and s[2] >= 6:
            pattern, scale = (
                ["brick_wall_005", "factory_brick", "white_bricks"][k % 3],
                3,
            )
        elif family == "hotel" and s[1] == 1.4:
            pattern = "dirty_carpet"
        elif c == "e3d8c7" and s[2] >= 2:
            pattern = {
                "warehouse": "concrete_block_wall",
                "garage": "concrete_panels",
                "workshop": "white_bricks",
                "office": "white_bricks",
            }.get(family, pattern)
            scale = 3
        elif c == "73818c":
            pattern = "concrete_panels"
            scale = 3
        elif c in ("ae7549", "dfba88", "be956d"):
            pattern = "plywood" if family == "warehouse" else "oak_wood_planks"
            scale = 2.4
        elif c == "517783" and family == "office" and s[2] > 3:
            pattern = "concrete_panels"
            scale = 2.5
        albedo = photo(pattern)
        tint = np.array(list(bytes.fromhex(c)), "f")
        for start in range(0, n, 160):
            y, x = np.mgrid[start : min(n, start + 160), :n].astype("f")
            den = np.maximum(n - 1, x + y) + 0.06
            a, b = (x + 0.02) / den, (y + 0.02) / den

            def interpolate(q, a=a, b=b):
                return [o + a * (r - o) + b * (t - o) for o, r, t in q.T]

            x, y = interpolate(pos)
            u, w = (x - origin[0]) / spans[0], (y - origin[1]) / spans[1]
            col = (
                albedo[
                    (-y * (512 / scale)).astype(int) % 512,
                    (x * (512 / scale)).astype(int) % 512,
                ]
                * tint
            )
            if family == "hotel" and s[1] == 1.4:
                edge = abs(w - 0.5)
                col[
                    (abs(edge - 0.435) < 0.018)
                    | (abs(edge - 0.47) < 0.007)
                    | (abs(np.cos(13 * x) + np.cos(13 * y)) < 0.095)
                ] = [224, 184, 111]
            if family == "warehouse" and s[0] == 1 and axis != 2:
                label = (u > 0.12) & (u < 0.42) & (w > 0.46) & (w < 0.83)
                col[label] = 225
                col[
                    label
                    & (w > 0.55)
                    & (w < 0.72)
                    & (np.sin(u * 300) + np.sin(u * 97) > 0)
                ] = 35
            if family == "office" and s[0] == 0.3 and axis == 2:
                col[u < 0.09] = [66, 53, 44]
            if family == "district" and c == "517783":
                col *= 0.58 + 0.75 * w[..., None]
                col[
                    (abs(u - 0.5) < 0.024)
                    | (abs(w - 0.68) < 0.017)
                    | (np.minimum(u, 1 - u) < 0.05)
                    | (np.minimum(w, 1 - w) < 0.04)
                ] = [221, 211, 189]
            if family == "workshop" and s[0] == 0.49 and axis != 2:
                col[(abs(w - 0.74) < 0.02) | (abs(w - 0.37) < 0.02)] = 43
                col[(abs(w - 0.66) < 0.03) & (abs(u - 0.5) < 0.2)] = 190
            coords = interpolate(uv[i])[::-1]
            irr = np.stack(
                [map_coordinates(t, coords, order=1) for t in light.transpose(2, 0, 1)],
                -1,
            )
            if c == "fcf9e2" and s[0] == 1.6:
                rgb = [255, 252, 237]
            else:
                energy = (irr * (0.78 if family == "district" else 0.96) + 0.025) * (
                    col / 210
                ) ** 2.2
                rgb = 255 * (energy / (1 + energy)) ** (1 / 2.2)
            offset = stop - n * n + start * n
            tex[offset : offset + x.size].reshape(*x.shape, 3)[:] = rgb
    np.savez(
        out / "optix/surface.npz",
        vertices=vertices,
        faces=faces,
        tiles=np.c_[offsets - sizes**2, sizes].astype("i"),
        texels=tex,
    )
    print(out, len(tex), flush=True)


if __name__ == "__main__":
    build(Path(sys.argv[1]))
