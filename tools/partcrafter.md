---
title: PartCrafter
tagline: NeurIPS '25 MIT-licensed compositional diffusion transformer generating 3D characters, robots, and props as separately editable part meshes.
kind: tool
category: mesh-processing
platforms:
  - universal
  - threejs
  - godot
  - unity
  - unreal
tags:
  - part-generation
  - modular-3d
  - compositional-3d
  - image-to-3d
  - mesh-segmentation
  - glb
  - open-weights
  - python
license: MIT
repo_url: https://github.com/wgsxm/PartCrafter
demo_url: https://wgsxm.github.io/projects/partcrafter/
image_url: https://raw.githubusercontent.com/wgsxm/PartCrafter/main/assets/teaser.png
install_cmd: git clone https://github.com/wgsxm/PartCrafter.git && cd PartCrafter && bash settings/setup.sh
author:
  github: wgsxm
  name: Yuchen Lin, Chenguo Lin et al. (NeurIPS 2025)
  url: https://github.com/wgsxm
verify_note: Reviewed wgsxm/PartCrafter NeurIPS 2025 compositional DiT architecture, PartCrafter + PartCrafter-Scene weights, inference_partcrafter.py CLI, and MIT license.
agent_prompt: |
  Set up wgsxm/PartCrafter (https://github.com/wgsxm/PartCrafter) locally to generate modular, multi-part 3D game characters, robots, modular props, and multi-object scenes from a single RGB image.

  1. Read the repository README and MIT LICENSE first. Verify Python 3.11, PyTorch 2.5.1+cu124, CUDA 12.4, and GPU VRAM (tested on Linux NVIDIA GPUs; >= 12–16 GB VRAM recommended, with community Windows setup noted in PR #24). Install `libegl`, `libglu`, `pyopengl` via conda-forge if running headless without root access.
  2. Ask before creating the `partcrafter` Conda environment, running `settings/setup.sh`, or downloading multi-GB Hugging Face weights (`wgsxm/PartCrafter`, `wgsxm/PartCrafter-Scene`, and optional `briaai/RMBG-1.4`—flag RMBG-1.4's separate non-commercial license and suggest pre-masked alpha inputs for commercial pipelines).
  3. Build a clean CLI wrapper around `python scripts/inference_partcrafter.py --image_path <img.png> --num_parts <N> --tag <name>` (or `PartCrafter-Scene` for room compositions) so every output preserves separate semantic sub-meshes inside a structured `.glb` scene hierarchy.
  4. Post-process each sub-mesh independently in Blender or `glTF-Transform` (preserve distinct node names for swappable armor, limbs, wheels, or destructible pieces; assign per-part PBR materials, normalize meter scale and bottom-center pivot `minY = 0`, apply `meshopt`/Draco compression).
  5. Verify part separation cleanliness (no fused joints or unwanted intersections), individual sub-mesh watertightness, combined triangle budget, and node hierarchy in Three.js or Godot.
capabilities:
  - mesh-processing
  - webgpu-optimization
  - cloth-simulation
  - character-realism
  - skeletal-rigging
  - destruction-fracture
  - environmental-interaction
  - image-to-3d
search_terms:
  - mesh repair
  - LOD decimation
  - realistic cloth
  - garment simulation
  - realistic characters
  - 3D avatars
  - destructible environments
  - real-time fracture
  - AI 3D asset generation
  - GLB pipeline
technology:
  - Three.js
  - Godot
  - Unity
  - Unreal Engine
  - Python
  - Blender
threejs_integration: ready
related:
  - meshshears
  - hullyeah
  - hunyuan3d-part
  - comfyui-trellis2
---

> Open-source project by **[wgsxm](https://github.com/wgsxm)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Standard Image-to-3D generators output a single fused triangle soup: a mech's torso, arms, head, and weapon—or a character's hat, backpack, and boots—are welded into one inseparable blob. Trying to animate mechanical hinges, swap equipment cosmetics, fracture props on impact, or assign metal vs. cloth shaders requires painful manual knife-cutting in Blender. **PartCrafter** (NeurIPS 2025, MIT-licensed) eliminates that bottleneck by **jointly generating structured, semantically distinct 3D parts in one shot** from a single RGB image via a compositional latent diffusion transformer.

For Directed Games studios, PartCrafter is a breakthrough for **modular game characters, mechs/robots, articulated props, destructible furniture, and multi-object scenes**. Instead of slicing up a monolithic mesh after the fact, you specify `--num_parts` and receive clean, individually complete sub-meshes (including occluded interior contact surfaces!) ready for per-part PBR material assignment, rigid-body joint rigging, cosmetic swapping, or physics destruction in Three.js, Godot, Unity, and Unreal.

## Key Capabilities & Technical Architecture

- **Compositional 3D Latent Diffusion Transformer**: Extends pretrained 3D shape diffusion (TripoSG-lineage SDF latents) with hierarchical cross-part attention and learnable part identity embeddings, synthesizing *N* geometrically coherent, mutually aligned part meshes simultaneously from one image.
- **Complete Occluded Part Geometry**: Unlike 2D-to-3D mesh segmentation tools that merely slice open hollow shells along surface seams, PartCrafter generates **complete, closed geometry for every individual part**—so detaching a robot arm, opening a chest lid, or shattering a chair leg reveals solid surfaces underneath.
- **Dual Object-Level & Scene-Level Checkpoints**: Releases both **`wgsxm/PartCrafter`** (part-level articulated objects, robots, furniture, modular props) and **`wgsxm/PartCrafter-Scene`** (trained on 3D-Front for multi-object interior room generation from a single image), plus full training and preprocessing code.
- **One-Shot Controlled Part Count (`--num_parts`)**: Lets technical artists and coding agents directly control granularity (`--num_parts 3` to `16` depending on asset complexity) through a clean Python CLI (`scripts/inference_partcrafter.py`).

## Integration & Implementation Playbook

1. **Install CUDA 12.4 Environment**: Clone `wgsxm/PartCrafter`, create a `python=3.11` Conda env with `torch==2.5.1+cu124`, and run `bash settings/setup.sh` (add `conda install -c conda-forge libegl libglu pyopengl` on headless Linux machines without root OpenGL packages). Windows users can reference the community PR #24 / `PartCrafter-Windows` fork linked in the README.
2. **Generate Modular Multi-Part GLB Assets**:
   - Run `python scripts/inference_partcrafter.py --image_path concept_robot.png --num_parts 6 --tag mech_scout --render` to output both individual part meshes and the assembled multi-node `.glb`.
   - For commercial licensing hygiene, pass pre-masked transparent RGBA inputs (or swap foreground removal) rather than relying on the optional auto-downloaded `briaai/RMBG-1.4` weights.
3. **Preserve Node Hierarchy Through Texturing & Optimization**:
   - Import the multi-part `.glb` into Blender to rename semantic nodes (`head`, `torso`, `left_arm`, `weapon`), place mechanical pivot origins at exact joint axes, and assign per-part materials using **[Material Maker](/tools/material-maker/)** or PBR texture generators (**[TRELLIS.2](/tools/trellis-2/)** `example_texturing.py`).
   - Run **[glTF-Transform](/tools/gltf-transform/)** (`dedup`, `meshopt`, meter-scale normalization, `minY = 0` root pivot)—avoiding `flatten`/`join` passes that would destroy your modular part hierarchy—and generate per-part convex hulls with **[Hullyeah](/tools/hullyeah/)** for destructible physics.
4. **Animate or Rig in Engine**: Attach rigid mechanical limbs directly to scene-graph nodes in Three.js / Godot / Unity / Unreal, or route organic modular characters into **[UniRig](/tools/unirig/)** for full skeletal skinning.

## Performance Budget, Trade-offs & Verification

- **VRAM & Runtime Scope**: Offline local CUDA workstation generator (tested on Linux with CUDA 12.4; **12–16 GB+ VRAM** recommended, scaling slightly with `--num_parts`). Zero runtime AI overhead in shipped games.
- **Geometry-Only & Draw-Call Trade-Off**: PartCrafter generates untextured part geometry (assign PBR shaders or bake textures downstream). Keeping 8–16 separate sub-meshes raises runtime draw calls if every part uses a distinct material—atlas static non-moving sub-parts into shared PBR materials before shipping to WebGL/mobile budgets, keeping only animated, swappable, or destructible pieces as separate nodes.
- **Verification Checklist**:
  - Test multiple `--num_parts` counts on your concept image to find the cleanest semantic split without over-fragmenting or merging moving limbs.
  - Inspect hidden contact interfaces between parts in Blender wireframe/exploded view to confirm every piece is watertight and non-degenerate.
  - Verify combined triangle budget, per-part pivot origins, meter scale, and draw-call count in Three.js or Godot.

## Source & Licensing

- **GitHub Repository**: [https://github.com/wgsxm/PartCrafter](https://github.com/wgsxm/PartCrafter)
- **Project Page**: [https://wgsxm.github.io/projects/partcrafter/](https://wgsxm.github.io/projects/partcrafter/)
- **Model Weights**: [https://huggingface.co/wgsxm/PartCrafter](https://huggingface.co/wgsxm/PartCrafter) · [https://huggingface.co/wgsxm/PartCrafter-Scene](https://huggingface.co/wgsxm/PartCrafter-Scene)
- **License**: **MIT** for PartCrafter code and model checkpoints (permissive for commercial games and studio pipelines; note that optional `briaai/RMBG-1.4` background segmentation carries its own separate upstream license—use pre-masked PNGs or an MIT/Apache segmenter for strict commercial hygiene).
