"""Blender Cycles diffuse irradiance for the static navigation fixtures."""

import json
import sys
from pathlib import Path

import bpy
import numpy as np

src = Path(sys.argv[-1])
out = src.with_name(src.name[:-1] + "3")
out.mkdir(exist_ok=True)
data = json.loads((src / "objects.json").read_text())
boxes = data["boxes"]
kind = data["family"]
v = data["variant"]
geom = np.load(src / "optix/surface.npz")
verts = geom["vertices"]
faces = geom["faces"]
tri = verts[faces]
axes = np.ptp(tri, axis=1).argmin(1)
idx = np.arange(len(faces)) // 12
norm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
sign = (norm.sum(1) > 0).astype(int)
keys = idx * 6 + axes * 2 + sign
pairs = np.argsort(keys).reshape(-1, 2)
assert np.all(keys[pairs] == np.arange(len(pairs))[:, None])
uv = np.zeros((len(faces), 3, 2))
rects = []
for i, j in pairs:
    xy = np.delete(tri[[i, j]], axes[i], axis=2)
    size = np.ptp(xy[0], axis=0)
    uv[[i, j]] = (xy - xy[0].min(0)) / size
    rects.append(np.ceil(size * 17).astype(int) + 3)
W = 2048
x = y = row = 0
for k in np.argsort(-np.array(rects)[:, 1]):
    w, h = rects[k]
    if x + w + 4 > W:
        x = 0
        y += row
        row = 0
    uv[pairs[k]] = uv[pairs[k]] * ([w - 1, h - 1]) + [x + 2.5, y + 2.5]
    x += w + 4
    row = max(row, h + 4)
H = int(y + row)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"
prefs.refresh_devices()
for d in prefs.devices:
    d.use = d.type == "OPTIX"
    print(d.name, d.use)
assert sum(d.use for d in prefs.devices) == 1
sc.cycles.device = "GPU"
sc.cycles.samples = 96
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 3
sc.cycles.sample_clamp_indirect = 4
sc.world = bpy.data.worlds.new("Sky")
sc.world.color = (0.36, 0.46, 0.62) if kind == "district" else (0, 0, 0)
mesh = bpy.data.meshes.new("Architecture")
mesh.from_pydata(verts.tolist(), [], faces.tolist())
mesh.update()
obj = bpy.data.objects.new("Architecture", mesh)
sc.collection.objects.link(obj)
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
mesh.uv_layers.new().data.foreach_set("uv", (uv / [W, H]).astype("f").ravel())
image = bpy.data.images.new("Light", W, H, float_buffer=True)
mat = {}
for n, (_, _, c, _) in enumerate(boxes):
    if c not in mat:
        m = bpy.data.materials.new(c)
        m.use_nodes = True
        nodes = m.node_tree.nodes
        bs = nodes.get("Principled BSDF")
        bs.inputs["Base Color"].default_value = (
            *((np.array(list(bytes.fromhex(c))) / 255) ** 2.2 * 0.74),
            1,
        )
        bs.inputs["Roughness"].default_value = 1
        t = nodes.new("ShaderNodeTexImage")
        t.image = image
        nodes.active = t
        mat[c] = len(mesh.materials)
        mesh.materials.append(m)
    for p in range(n * 12, n * 12 + 12):
        mesh.polygons[p].material_index = mat[c]


def light(pos, watts, color, size, sun=False):
    lamp = bpy.data.lights.new("Fixture", "SUN" if sun else "AREA")
    lamp.energy = watts
    lamp.color = color
    o = bpy.data.objects.new("Fixture", lamp)
    sc.collection.objects.link(o)
    o.location = pos
    if sun:
        lamp.angle = 0.055
        o.rotation_euler = (0.45 + 0.12 * v, -0.54, 0.3 * v)
    else:
        lamp.shape = "RECTANGLE"
        lamp.size = size
        lamp.size_y = 0.38


if kind == "district":
    light((0, 0, 20), 4, (1, 0.85, 0.68), 0, True)
else:
    for (x, y, z), s, c, _ in boxes:
        if c == "fcf9e2" and s[0] == 1.6:
            warm = kind == "hotel"
            tint = (
                (1, 0.72, 0.49)
                if warm
                else [(1, 0.93, 0.82), (0.83, 0.93, 1), (1, 0.83, 0.68)][v]
            )
            light(
                (x, y, z - 0.073),
                (95 if kind == "office" else 64) * (1 if int(x + y) % 3 else 0.72),
                tint,
                1.55,
            )
        if kind == "hotel" and s[0] == 0.9:
            light(
                (x, boxes[0][0][1] + np.sign(y - boxes[0][0][1]) * 1, 2.6),
                24,
                (1, 0.59, 0.28),
                0.65,
            )
bpy.ops.object.bake(
    type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, margin=1, margin_type="EXTEND"
)
pixels = np.empty(W * H * 4, "f")
image.pixels.foreach_get(pixels)
rgb = pixels.reshape(H, W, 4)[:, :, :3]
print(W, H, np.percentile(rgb, [50, 80, 95, 99, 100]))
assert np.isfinite(rgb).all() and rgb.max() > 0.1
np.savez(out / "lighting.npz", rgb=rgb, uv=uv - 0.5)
