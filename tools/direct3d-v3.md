---
title: Direct3D-V3
tagline: MIT-licensed latent-free voxel diffusion transformer generating crisp 512/1024/1536 SDF 3D meshes from images or refining existing coarse GLB/OBJ meshes.
kind: tool
category: modeling-cad
platforms:
  - universal
  - threejs
  - godot
  - unity
  - unreal
tags:
  - 3d-generation
  - image-to-3d
  - mesh-refinement
  - diffusion
  - voxel-sdf
  - glb
  - python
  - open-weights
license: MIT
repo_url: https://github.com/DreamTechAI/Direct3D-V3
demo_url: https://huggingface.co/wushuang98/Direct3D-V3
image_url: https://raw.githubusercontent.com/DreamTechAI/Direct3D-V3/main/assets/teaser.png
install_cmd: git clone https://github.com/DreamTechAI/Direct3D-V3.git && cd Direct3D-V3 && pip install -r requirements.txt
author:
  github: DreamTechAI
  name: DreamTechAI (Shuang Wu et al.)
  url: https://github.com/DreamTechAI
agent_prompt: |
  Set up Direct3D-V3 (DreamTechAI/Direct3D-V3) locally alongside this game project for high-resolution image-to-3D mesh generation and coarse-mesh geometric refinement.

  Repository: https://github.com/DreamTechAI/Direct3D-V3
  Weights (Hugging Face): https://huggingface.co/wushuang98/Direct3D-V3 (and v1.1: https://huggingface.co/wushuang98/Direct3D-V3-1.1)

  1. Read the repository README and MIT LICENSE first, and verify our GPU meets the CUDA 13 / PyTorch 2.14 / FlashAttention 2 and C++20 extension requirements.
  2. Ask me before installing Conda environments, compiling CUDA extensions (`voxelization`, `fill_holes`), or downloading multi-GB Hugging Face weights.
  3. Set up a repeatable CLI invocation using `infer.py`—either full generation via VecShape or refining an existing coarse `.glb`/`.obj` with `--coarse-mesh` at 1024 (or 1536) resolution using an aligned clay/normal reference image.
  4. Condition any generated mesh through Hullyeah or glTF-Transform (decimation, UV packing, LODs, Draco/Meshopt compression) and inspect the resulting `.glb` in Directed's GLB Viewer before placing it in our game.
verify_note: Reviewed DreamTechAI/Direct3D-V3 (MIT, ACM TOG / SIGGRAPH Asia 2026) and wushuang98/Direct3D-V3 Hugging Face weights.
capabilities:
  - 3d-modeling
  - procedural-geometry
  - procedural-terrain
  - hydraulic-erosion
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
search_terms:
  - 3D asset creation
  - parametric modeling
  - procedural terrain
  - erosion landscape
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
  - AI 3D asset generation
  - GLB pipeline
technology:
  - Three.js
  - Godot
  - Unity
  - Unreal Engine
  - Python
threejs_integration: ready
related:
  - blockbench
  - charactergen
  - hunyuan3d-2
  - pixal3d
---

> Open-source project by **[DreamTechAI](https://github.com/DreamTechAI)** (Shuang Wu et al., ACM TOG / SIGGRAPH Asia 2026). Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Most neural 3D generators compress geometry through a 3D VAE latent space before running diffusion—which softens fine armor engravings, melts crisp silhouettes, and blurs small surface grooves. **Direct3D-V3** removes the VAE bottleneck altogether by running a **latent-free diffusion transformer directly in the native SDF voxel domain** across cascaded 512, 1024, and 1536 resolutions.

For Directed Games creators building Three.js / WebGPU browser games or indie 3D titles, Direct3D-V3 stands out for two big reasons:
1. **MIT-licensed open code and weights:** Both inference code (`DreamTechAI/Direct3D-V3`) and model checkpoints (`wushuang98/Direct3D-V3` and the upgraded 22-block `Direct3D-V3-1.1`) are released under MIT.
2. **Coarse-mesh geometric refinement (`--coarse-mesh`):** Beyond single-image generation (paired with `VecShape`), you can pass your own aligned blockout `.glb`, `.obj`, or `.ply`—such as a clean silhouette blocked out in **[Sculta](/tools/sculta/)** or Blender—and let Direct3D-V3 sculpt fine high-resolution surface detail onto it from a clay or normal-map reference.

## Key Capabilities & Technical Architecture

- **Latent-Free Native Voxel SDF Cascade:** Models raw signed distance fields directly across **512 → 1024 → 1536** resolution stages, avoiding latent reconstruction smoothing and preserving thin structures and sharp edges.
- **Multi-Layer DINOv3 Conditioning + v1.1 Weights:** Combines features from four DINOv3 layers and trains with the Muon optimizer; the v1.1 release scales all three stages from 17 to 22 transformer blocks for crisper surface reliefs and armor/prop engravings.
- **Two Workflows in `infer.py`:**
  - *Image-to-3D:* Runs `VecShape` for Stage 1 coarse geometry, then refines through the Direct3D-V3 512/1024(/1536) voxel cascade.
  - *Mesh Refinement (`--coarse-mesh`):* Skips Stage 1 and refines a user-supplied aligned `.glb`/`.obj`/`.ply` directly against a clay render or surface normal map (e.g., via Lotus-2 or an albedo-stripped reference).
- **Roadmap Transparency:** Inference code, `VecShape`, and v1.0/v1.1 geometry checkpoints are public now; latent-free texture generation and training code are tracked openly on the repository README.

## Integration & Implementation Playbook

1. **Provision a Local Linux CUDA Environment:** Follow the upstream README (`Python 3.12`, `PyTorch 2.14.1` + `CUDA 13.0`, `FlashAttention 2` built with `-std=c++20`, plus the bundled `./third_party/voxelization` and `./third_party/fill_holes` extensions and `DreamTechAI/VecShape`).
2. **Prep Clean Geometric Reference Views:** For best detail, feed the original RGB image to VecShape and an aligned white-clay or surface-normal image into Direct3D-V3 so lighting highlights are not mistaken for bumpy geometry.
3. **Turn Dense Sculpted Meshes Into Game-Ready GLBs:** High-resolution 1024/1536 voxel extractions are high-poly sculpts, not final browser assets. Pipe the raw export through **[Hullyeah](/tools/hullyeah/)** (mesh repair, quad retopology/decimation, normal-map baking from high-poly to low-poly, convex collision hulls) and **[glTF-Transform](/tools/gltf-transform/)** (Draco/Meshopt + KTX2 compression).
4. **Validate Before Shipping:** Drop the final `.glb` into **[Directed GLB & glTF 3D Viewer](/viewer/)** to verify triangle budget, normals, scale, and Khronos glTF 2.0 spec compliance.

## Performance Budget, Trade-offs & Verification

- **Hardware & Runtime Scope:** Direct3D-V3 is an offline local GPU asset generator (Linux + modern NVIDIA CUDA GPU), never a browser runtime dependency. Start at default `1024` resolution before opting into `1536` for hero assets.
- **No Built-In Texture Model Yet:** Pair Direct3D-V3 geometry with PBR projection/texturing pipelines such as **[3D AI Modelling Workflows](/tools/agentic-3d-modelling-workflows/)**, **[Pixal3D](/tools/pixal3d/)**, or **[Material Maker](/tools/material-maker/)**.
- **Verification Checklist:**
  - Confirm raw outputs are watertight and free of disconnected floaters before baking normal maps onto your low-poly game mesh.
  - Keep final browser `.glb` hero props under your target triangle & MB budget after decimation and compression.

## Source & Licensing

- **GitHub Repository:** https://github.com/DreamTechAI/Direct3D-V3
- **Hugging Face Weights:** https://huggingface.co/wushuang98/Direct3D-V3 · https://huggingface.co/wushuang98/Direct3D-V3-1.1
- **Project Page & Paper:** https://dreamtechai.github.io/Direct3D-V3
- **License:** MIT
