# NewRL procedural scenes

Download [version 1](https://github.com/LearningFromEmbodiedExperienceLab/newrl-scenes/releases/tag/v1) for [NewRL](https://github.com/LearningFromEmbodiedExperienceLab/newrl). All five static scenes use metres and Z up.

| Scene ID | Description |
| --- | --- |
| aster_hall@1 | Stately home with a central gallery and twelve rooms. Supports the Spot navigation curriculum. |
| courtyard@1 | Outdoor courtyard |
| server_hall@1 | Server aisles |
| robohome_studio@1 | Furnished one-bedroom home |
| robohome_corridor@1 | Furnished two-bedroom home |

Each scene has three ZIP files. Extract the selected files into one directory per scene. Core contains collision and navigation. Visual adds baked RGB for the browser and OptiX. Validation includes a camera trajectory, comparison image and metrics. Verify downloaded archives against SHA256SUMS. The scenes.json catalog includes individual file hashes.

With a NewRL checkout that includes the scene command, run

```sh
export NEWRL_SCENE_SOURCE=https://github.com/LearningFromEmbodiedExperienceLab/newrl-scenes/releases/download/v1
newrl scene fetch aster_hall@1 --visual
```

For manual installation, unpack the Aster Hall core and visual ZIPs in the same folder and point SpotLocoIndoor at that directory.

## Sources and usage

NewRL generates Courtyard and Server Hall procedurally. Aster Hall uses props and parquet from [Poly Haven](https://polyhaven.com/) and [ambientCG Marble006](https://ambientcg.com/view?id=Marble006).

The two homes use [RoboHome demo plans](https://github.com/Roboparty/RoboHome/tree/b57f7b3866488c800da79873db0afb6681eed9cd) with fixed NewRL furnishings and lighting. Review the included RoboHome noncommercial license, notices and changes before use. See section 4 for generated outputs.

## Version 2 navigation fixtures

[Version 2](https://github.com/LearningFromEmbodiedExperienceLab/newrl-scenes/releases/tag/v2) adds 18 independent scenes. Each family has three variants numbered 00, 01 and 02. Examples are warehouse_00@2 and district_02@2. The other families are office, hotel, workshop and garage. The office is split-level with twenty 15 cm steps. Spatial memory experiments reserve garage and district and the 02 variants for evaluation.

These original static fixtures use simple boxes, per-face directional shading and a shared metre-scale coordinate frame. They target geometric diversity. There are no external texture dependencies or Blender light bakes. Each core includes collision.ply, navigation.npz and objects.json. Object records contain center, dimensions, color and a flag for clearance testing. The visual archive provides optix/surface.npz for OptiX and the browser viewer. Validation includes a camera pose, node count and preview.

Use a NewRL checkout whose scene catalog includes v2 or unpack the desired archives into one folder. Verify with SHA256SUMS. From this directory, use Python with NumPy, SciPy and trimesh to run python generate.py. With newrl-spatial-memory installed and an OptiX GPU available, run python preview.py and then python bundle.py. For terrain support checks run NewRL's tools/interiors/terrain_check.py on build/*@2. Generated assets stay outside Git. Views and compressed archive bytes can vary with platform and library versions.
