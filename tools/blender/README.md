# FitPulse Blender rig foundation

This folder contains the first original Blender-authored asset source for the premium exercise library.

## What it creates

- A procedural Blender 4.x scene generator.
- Two proportion variants (male/female) built from original meshes.
- A named armature: torso, pelvis, head, upper/lower arms, hands, individual fingers, thighs, shins and feet.
- Bone-weighted mesh components, materials, softbox lighting, camera and render setup.
- An editable native `.blend` scene and PNG review render when run in Blender.

## Run

From the repository root:

```bash
blender --background --python tools/blender/build_fitpulse_rig.py
```

The script writes `fitpulse_rig_foundation.blend` and `fitpulse_rig_foundation.png` in the current working directory.

## Acceptance status

**BLOCKOUT — NOT APPROVED FOR APP USE.** This is a first rig/shape foundation, not finished premium anatomy or an exercise animation. It needs Blender execution and inspection, continuous topology and deformation loops around shoulders/elbows/hips/knees, face and clothing refinement, rig deformation tests, a biomechanically reviewed push-up action, male/female proportion review, phone-scale render review, and transparent PNG sequence export.

Do not integrate this asset into the mobile app until visual, rig, technique, offline and device gates pass. Geometry and materials are original; no third-party exercise frames or models are used. The neutral A-pose is for rig inspection only and must not be presented as exercise technique.
