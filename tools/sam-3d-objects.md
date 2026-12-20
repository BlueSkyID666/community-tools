---
title: SAM 3D Objects
tagline: Meta's open-weights model reconstructing occluded single- and multi-object 3D meshes, textures, Gaussians, and scene layout from real photos.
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
  - scene-reconstruction
  - occluded-objects
  - gaussian-splatting
  - open-weights
  - python
  - game-props
license: ""
repo_url: https://github.com/facebookresearch/sam-3d-objects
demo_url: ""
image_url: https://raw.githubusercontent.com/facebookresearch/sam-3d-objects/main/doc/intro.png
install_cmd: git clone https://github.com/facebookresearch/sam-3d-objects.git && cd sam-3d-objects && pip install -e '.[dev]'
author:
  github: facebookresearch
  name: Meta Superintelligence Labs (SAM 3D Team)
  url: https://github.com/facebookresearch
verify_note: Reviewed facebookresearch/sam-3d-objects multi-object mask-to-3D architecture, 32 GB Linux setup, gated HF checkpoints, and Meta SAM License.
agent_prompt: |
  Set up facebookresearch/sam-3d-objects (https://github.com/facebookresearch/sam-3d-objects) locally to reconstruct 3D props, clutter, and multi-object scene layouts directly from masked real-world photographs or concept scenes.

  1. IMPORTANT: Read the upstream README, `doc/setup.md`, and `LICENSE` (Meta SAM License) FIRST. Flag to the user that checkpoints require gated Hugging Face approval (`facebook/sam-3d-objects`), carry Trade Controls/export compliance and non-reverse-engineering clauses, require providing the SAM License on redistribution of SAM Materials, and warrant commercial legal review before shipping in production pipelines.
  2. Verify hardware/OS prerequisites: strictly 64-bit Linux (`linux-64`) with an NVIDIA GPU having **>= 32 GB VRAM**, `mamba`/`conda`, CUDA 12.1, PyTorch 2.5.1, `pytorch3d`, and `kaolin`.
  3. Ask before creating the `sam3d-objects` mamba environment, installing `.[dev]` / `.[p3d]` / `.[inference]` + `./patching/hydra`, authenticating Hugging Face (`hf auth login`), or downloading multi-GB gated checkpoints into `checkpoints/hf`.
  4. Wire a repeatable Python script based on `demo.py` / `notebook/demo_single_object.ipynb` (or `demo_multi_object.ipynb` for full-room layout reconstruction) that accepts an RGB image + object segmentation mask(s) and exports either 3D Gaussian Splats (`output["gs"].save_ply(...)`) or textured `.glb` meshes.
  5. Convert/optimize exported meshes through Blender and `glTF-Transform` (decimate, compress textures to WebP/KTX2, normalize real-world meter scale and bottom-center pivot `minY = 0`), then verify occlusion completion, scale, pose alignment, and triangle budget in Three.js or Godot.
capabilities:
  - 3d-modeling
  - procedural-geometry
  - weather-precipitation
  - wind-simulation
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
search_terms:
  - 3D asset creation
  - parametric modeling
  - realistic weather
  - dynamic weather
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
  - pixal3d
  - blockbench
  - charactergen
  - direct3d-v3
---

> Open-source project by **[facebookresearch](https://github.com/facebookresearch)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Almost every image-to-3D generator breaks the moment an object is photographed inside a real, messy room—half-hidden behind a desk, overlapping other props, or shot at an awkward angle. **SAM 3D Objects** (Meta Superintelligence Labs, sibling to SAM 3D Body) was explicitly trained with progressive human-feedback data engines to reconstruct **full 3D shape, texture, 6-DoF pose, and multi-object layout from masked objects inside cluttered, occluded real-world photos**.

For Directed Games studios building realistic interior levels, environmental storytelling props, furniture sets, or reference-photo blockouts, SAM 3D Objects unlocks a workflow closed generators struggle with: snap a single reference photo of a cluttered workshop, café, or street corner, mask 10 individual props with Segment Anything, and reconstruct **each prop's complete 3D asset AND relative scene placement** in one cohesive coordinate frame—exportable to meshes (`.glb`) for physics/gameplay or 3D Gaussian Splats (`.ply`) for **[Spark](/tools/spark/)** backdrops.

## Key Capabilities & Technical Architecture

- **Occlusion-Robust Single- & Multi-Object 3D Reconstruction**: Takes an RGB scene photo plus per-object segmentation masks and jointly predicts each object's complete 3D geometry, surface texture, and 3D scene pose/layout—even when heavily occluded by foreground clutter.
- **Dual Mesh & Gaussian Splat Output**: Reconstructs assets ready for both explicit mesh pipelines (for collision, dynamic lighting, and engine prefabs) and `.ply` 3D Gaussian Splats (`output["gs"].save_ply(...)`) for photorealistic real-time splat rendering.
- **Progressive Training + 3D Artist Object Benchmark**: Built on a human-in-the-loop data engine and paired with Meta's public **SA-3DAO (SAM 3D Artist Objects)** benchmark and released encoder weights for reproducible evaluation and research extensions.
- **Dedicated Single- & Multi-Object Notebooks**: Ships with `demo.py`, `notebook/demo_single_object.ipynb`, and `notebook/demo_multi_object.ipynb` demonstrating end-to-end mask-to-scene assembly.

## Integration & Implementation Playbook

1. **Review Meta SAM License & Request Gated Weights**: Read `LICENSE` in full, request access on [huggingface.co/facebook/sam-3d-objects](https://huggingface.co/facebook/sam-3d-objects), and authenticate locally via `hf auth login` (unavailable in comprehensively sanctioned jurisdictions).
2. **Provision a 32 GB+ Linux GPU Environment**: Follow `doc/setup.md` on 64-bit Linux:
   - Create the `sam3d-objects` Mamba/Conda env (`mamba env create -f environments/default.yml`), set `PIP_EXTRA_INDEX_URL` for CUDA 12.1, install in the required staged order (`pip install -e '.[dev]'`, then `pip install -e '.[p3d]'`, then `pip install -e '.[inference]'` with the Kaolin find-links URL), and run `./patching/hydra`.
   - Download checkpoints via `hf download --repo-type model facebook/sam-3d-objects` into `checkpoints/hf/`.
3. **Extract Single Props or Full Multi-Object Room Layouts**:
   - Feed reference photography + SAM masks into `Inference("checkpoints/hf/pipeline.yaml", compile=False)` to recover each object's 3D asset and spatial transform.
   - For character bodies specifically, pair with Meta's sibling **[SAM 3D Body](https://github.com/facebookresearch/sam-3d-body)** rather than SAM 3D Objects.
4. **Condition Assets for Game Engines**:
   - Export reconstructed props to `.glb` (or `.ply` splats for **[Spark](/tools/spark/)** / **[gsplat](/tools/gsplat/)**), run **[Hullyeah](/tools/hullyeah/)** for convex collision hulls and cleanup, and compress with **[glTF-Transform](/tools/gltf-transform/)** (`meshopt`, KTX2/WebP textures, meter-scale normalization) before importing into Three.js, Godot, Unity, or Unreal.

## Performance Budget, Trade-offs & Verification

- **High Hardware Floor (32 GB VRAM, Linux-Only)**: Officially requires **64-bit Linux** and an **NVIDIA GPU with >= 32 GB VRAM** (e.g., A100/H100/RTX 5090/A6000) and a multi-step PyTorch3D + Kaolin build. Strictly an offline workstation / cloud-GPU build tool, never a runtime dependency.
- **Mesh Topology & Material Scope**: Reconstructed geometry from heavily occluded regions is plausible for environment dressing and greyboxing, but hero props still benefit from Blender decimation, UV cleanup, and PBR metallic/roughness tuning. Note that `demo.py` defaults to `.ply` Gaussian output—configure mesh extraction cleanly if targeting standard triangle-mesh pipelines.
- **Verification Checklist**:
  - Verify occluded rear/bottom surfaces of reconstructed props are solid and free of floating splat/mesh debris.
  - Check multi-object layout transforms (ground-plane alignment, inter-object penetration, real-world meter scale) in Blender or Three.js.
  - Confirm post-processed `.glb` assets meet per-prop triangle, draw-call, and compressed MB budgets.

## Source & Licensing

- **GitHub Repository**: [https://github.com/facebookresearch/sam-3d-objects](https://github.com/facebookresearch/sam-3d-objects)
- **Gated Model Checkpoints**: [https://huggingface.co/facebook/sam-3d-objects](https://huggingface.co/facebook/sam-3d-objects)
- **Project Overview**: [https://ai.meta.com/sam3d/](https://ai.meta.com/sam3d/)
- **License**: **Meta SAM License** (custom open-weights license; SPDX field intentionally left empty). Grants a non-exclusive, worldwide, royalty-free license with patent grant for SAM Materials, subject to Trade Controls/export compliance (including sanctions and prohibited military/weapons end-uses), non-reverse-engineering restrictions, research publication attribution, and mandatory license propagation if redistributing SAM Materials or derivative works. Review the full `LICENSE` text with legal counsel before commercial studio deployment.
