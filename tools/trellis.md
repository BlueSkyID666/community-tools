---
title: TRELLIS
tagline: Microsoft's open-source Structured 3D Latents (SLAT) model generating textured GLB meshes, 3D Gaussian Splats, and asset variants from images or text.
kind: tool
category: modeling-cad
platforms:
  - universal
tags:
  - 3d-generation
  - image-to-3d
  - text-to-3d
  - gaussian-splatting
  - glb
  - ai-assets
  - python
license: MIT
repo_url: https://github.com/microsoft/TRELLIS
demo_url: https://trellis3d.github.io
image_url: https://raw.githubusercontent.com/microsoft/TRELLIS/main/assets/teaser.png
install_cmd: git clone --recurse-submodules https://github.com/microsoft/TRELLIS.git
author:
  github: microsoft
  name: Microsoft Research
  url: https://github.com/microsoft
verify_note: Reviewed microsoft/TRELLIS SLAT architecture, image/text/variant pipelines, 16 GB+ CUDA Linux prerequisites, and MIT license.
agent_prompt: |
  You are helping a game developer set up microsoft/TRELLIS (https://github.com/microsoft/TRELLIS) as a local offline 3D prop and asset generation pipeline.
  1. Read the repository README and MIT LICENSE first.
  2. Check hardware/OS prerequisites before installing: TRELLIS is tested on Linux with an NVIDIA GPU (>= 16 GB VRAM), CUDA Toolkit 11.8 or 12.2, Conda, and Python >= 3.8. (Flag Windows caveats early if the host is Windows.)
  3. Ask the user whether they want single-image-to-3D (`example.py`), multi-image conditioning, asset variant editing (`example_variant.py`), or a Gradio local studio UI (`app.py`), and which output format they need (textured `.glb` mesh for Three.js/Godot/Unity or `.ply` 3D Gaussians for Spark).
  4. Note upstream's workflow tip: for text-to-3D, generating a clean concept image first and feeding it into `TRELLIS-image` produces significantly sharper silhouettes and details than direct `TRELLIS-text`.
  5. Ask before creating Conda environments, compiling CUDA submodules, or overwriting existing asset pipeline scripts.
  6. Wire an automatic post-processing pass (`glTF-Transform` / `meshoptimizer` to decimate, compress textures to WebP/KTX2, and center/normalize meter scale) and verify by generating one test prop and confirming its GLB loads cleanly in Three.js under budget.
capabilities:
  - 3d-modeling
  - procedural-geometry
  - weather-precipitation
  - wind-simulation
  - foliage-vegetation
  - gaussian-splatting
  - photorealistic-environments
  - procedural-cities
search_terms:
  - 3D asset creation
  - parametric modeling
  - realistic weather
  - dynamic weather
  - realistic vegetation
  - procedural foliage
  - photorealistic 3D scenes
  - Gaussian splatting
  - procedural cities
  - urban environments
technology:
  - Python
threejs_integration: ready
related:
  - pixal3d
  - sam-3d-objects
  - hunyuan3d-2-1
  - instantmesh
---

> Open-source project by **[microsoft](https://github.com/microsoft)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Indie game teams and solo builders spend enormous time modeling background props, furniture, statues, foliage clusters, and collectible items. While closed APIs lock generation behind per-asset fees and opaque queues, **TRELLIS** (Microsoft Research, CVPR '25 Spotlight) gives studios an MIT-licensed, 2B-parameter local 3D foundation model that outputs **both textured game-ready `.glb` meshes and 3D Gaussian Splats (`.ply`)** from a single image, multi-view photos, or text prompts.

What makes TRELLIS uniquely valuable in a Directed Games pipeline is its **Structured LATent (SLAT)** representation: the same generated 3D latent can be decoded to a triangle mesh for Three.js/Godot/Unity gameplay, decoded to 3D Gaussians for `spark` backdrops, or locally edited into consistent prop variants (e.g., weathered, gilded, or alternate silhouettes) without starting from scratch.

## Key Capabilities & Technical Architecture

- **Unified SLAT Backbone + Rectified Flow Transformers**: Encodes both 3D geometry structure and fine surface appearance into sparse active voxels paired with dense multi-view visual features, trained on 500K diverse 3D objects (`TRELLIS-500K`).
- **Multi-Format Decoding**: Decodes a single generation cleanly into **textured triangle meshes (GLB)**, **3D Gaussians (PLY)**, or **Radiance Fields**, letting one asset pipeline feed both standard PBR meshes and Gaussian Splat scenes.
- **Image-to-3D, Multi-Image & Local Variant Editing**: Supports single-image conditioning (`TRELLIS-image-large`), tuning-free multi-image conditioning, text conditioning (`TRELLIS-text`), and `example_variant.py` for generating stylistic variations or localized edits on an existing asset.
- **Full Open Weights & Training Code**: Ships with inference scripts, Gradio web apps (`app.py`, `app_text.py`), dataset prep toolkits, and full training code under the permissive MIT license.

## Integration & Implementation Playbook

1. **Provision Local GPU Environment**: On a Linux workstation or cloud GPU runner with >= 16 GB VRAM and CUDA 11.8/12.2, clone recursively (`git clone --recurse-submodules https://github.com/microsoft/TRELLIS.git`) and follow the repo's Conda setup script to build the sparse-conv and rasterization extensions.
2. **Adopt the Concept-Image → TRELLIS-Image Workflow**: Follow Microsoft's own recommendation—generate a clean, well-lit, unoccluded orthographic/three-quarter concept image on a neutral background first, then feed it to `TRELLIS-image` rather than prompting `TRELLIS-text` directly.
3. **Export GLB or Gaussians Programmatically**: Run a batch Python script based on `example.py` that ingests a folder of concept PNGs, runs `TrellisImageTo3DPipeline`, bakes UVs/textures via `postprocessing_utils.to_glb(...)` with tuned `simplify` ratio and `texture_size` (`512`–`1024` for props), and optionally writes `.ply` Gaussians.
4. **Post-Process Before Shipping to Browser Games**: Raw AI-generated GLBs still need game-engine hygiene:
   - Normalize pivot to bottom-center (`y = 0`) and set real-world meter scale.
   - Run `glTF-Transform` (`dedup`, `prune`, `meshopt`, WebP/KTX2 texture compression) to shrink a 15 MB raw bake down to ~300–800 KB.
   - If the asset is a hero character or creature, route the cleaned mesh straight into **UniRig** for automatic skeleton and skinning weights.

## Performance Budget, Trade-offs & Verification

- **Local Hardware Requirement**: Demands a Linux NVIDIA GPU with at least **16 GB VRAM** (verified on A100/A6000; 16–24 GB consumer RTX cards work with careful memory settings). It is an offline asset-generation workstation tool, not a browser runtime dependency.
- **Topology & Material Caveats**: Like all neural 3D generators, raw TRELLIS meshes have dense unstructured triangles and baked albedo lighting (no true separated metallic/roughness PBR channels out of the box). Decimate aggressively for background props, neutralize baked highlights if your scene has strong dynamic shadows, and use **Sculta** or **Manifold** instead for sharp mechanical CAD parts that require exact dimensions.
- **Verification Checklist**:
  - Run `example.py` on a single test concept image and verify both `mesh` GLB and `gaussian` PLY export without CUDA OOM errors.
  - Inspect the resulting GLB in Three.js under neutral studio lighting: check backfaces, seam artifacts, triangle count, texture resolution, and bottom-center pivot placement.
  - Confirm post-processed GLB passes `gltf-transform inspect` within your target per-prop draw-call (1 primitive) and file-size (<1 MB) budget.

## Source & Licensing

- **Repository**: [https://github.com/microsoft/TRELLIS](https://github.com/microsoft/TRELLIS)
- **Project Page**: [https://trellis3d.github.io](https://trellis3d.github.io)
- **License**: MIT — permissive for commercial games and custom studio pipelines (verify individual third-party checkpoints/datasets if fine-tuning on `TRELLIS-500K`).
