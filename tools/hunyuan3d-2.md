---
title: Hunyuan3D-2
tagline: Tencent's large-scale two-stage 3D diffusion pipeline generating high-resolution geometry meshes and multi-view textures from images or text.
kind: tool
category: modeling-cad
platforms:
  - universal
tags:
  - 3d-generation
  - diffusion-models
  - image-to-3d
  - text-to-3d
  - texture-generation
  - glb
  - blender-addon
  - python
license: ""
repo_url: https://github.com/Tencent-Hunyuan/Hunyuan3D-2
demo_url: https://3d.hunyuan.tencent.com/
image_url: https://raw.githubusercontent.com/Tencent-Hunyuan/Hunyuan3D-2/main/assets/images/system.jpg
install_cmd: git clone https://github.com/Tencent-Hunyuan/Hunyuan3D-2.git
author:
  github: Tencent-Hunyuan
  name: Tencent Hunyuan
  url: https://github.com/Tencent-Hunyuan
verify_note: Reviewed Tencent-Hunyuan/Hunyuan3D-2 two-stage DiT+Paint architecture, Turbo/Mini/MV variants, Blender addon, and flagged license verification.
agent_prompt: |
  You are helping a game developer set up Tencent-Hunyuan/Hunyuan3D-2 (https://github.com/Tencent-Hunyuan/Hunyuan3D-2) for a local 3D asset generation pipeline.
  1. IMPORTANT: Read the repository README and upstream LICENSE / Tencent Hunyuan Community License terms FIRST—GitHub metadata leaves `license` unspecified, so confirm geographic, revenue/MAU, and commercial redistribution terms with the user before shipping assets or bundling weights.
  2. Check GPU VRAM and OS prerequisites, and help the user pick the right model variant for their hardware: full `Hunyuan3D-2` / `Hunyuan3D-2-Turbo` (fast distilled inference), `Hunyuan3D-2mini` / `Hunyuan3D-2mini-Turbo` (0.6B lighter VRAM), `Hunyuan3D-2mv` (multi-view conditioning), or `Hunyuan3D-Paint-v2-0-Turbo` for texture synthesis. (Also note newer sibling `Hunyuan3D-2.1` if full PBR material output is needed.)
  3. Ask whether they want a Python batch script (`minimal_demo.py`), local API/Gradio UI, ComfyUI workflow, or the official Blender addon.
  4. Ask before creating Python virtual environments, compiling custom rasterizer C++/CUDA extensions, downloading multi-GB Hugging Face weights, or modifying existing asset scripts.
  5. Wire a downstream GLB cleanup step (`glTF-Transform` / `meshoptimizer`) to decimate raw dense meshes, resize textures, and normalize scale/pivots for Three.js or WebGPU.
  6. Verify by generating one test asset from an image, inspecting mesh watertightness and texture UV seams, and confirming the optimized GLB loads cleanly in the game's viewer.
capabilities:
  - 3d-modeling
  - procedural-geometry
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
  - image-to-3d
search_terms:
  - 3D asset creation
  - parametric modeling
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
  - AI 3D asset generation
  - GLB pipeline
  - 3d generation
  - diffusion models
technology:
  - Python
  - Blender
  - ComfyUI
threejs_integration: ready
related:
  - triposr
  - blockbench
  - charactergen
  - direct3d-v3
---

> Open-source project by **[Tencent-Hunyuan](https://github.com/Tencent-Hunyuan)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Generating game props, stylized characters, monsters, and environment set-pieces from concept art often fails on one of two fronts: either the geometry is blobby and soft, or the textures smear across unseen back-sides. **Hunyuan3D-2** tackles both by decoupling 3D asset creation into two specialized large-scale diffusion models—a high-resolution shape generator (**Hunyuan3D-DiT**) and a multi-view texture painter (**Hunyuan3D-Paint**).

For Directed Games teams running local GPU workstations, Hunyuan3D-2 offers flexible speed-vs-VRAM model tiers (`2mini` 0.6B, `2mv` multi-view, `Turbo` distilled models, and `FlashVDM`), an official **Blender addon**, and strong ComfyUI community support—plus an active sibling release (`Hunyuan3D-2.1`) adding full PBR material generation. Paired with `glTF-Transform` and `UniRig`, it forms a rapid local concept-to-GLB prototyping pipeline.

## Key Capabilities & Technical Architecture

- **Decoupled Two-Stage Pipeline**:
  1. **Shape Generation (`Hunyuan3D-DiT`)**: Scalable flow-based diffusion transformer synthesizing crisp, high-detail untextured meshes from single images or multi-view turnarounds (`Hunyuan3D-2mv`).
  2. **Texture Synthesis (`Hunyuan3D-Paint`)**: Multi-view consistent texture diffusion model that paints high-definition textures onto either newly generated meshes or *existing artist-made untextured meshes* (UV-unwrapped + back-projected).
- **Speed & VRAM Tiers**: Includes `Hunyuan3D-2mini` (0.6B parameters for lighter GPUs), `Hunyuan3D-2-Turbo` / `Hunyuan3D-2mini-Turbo` + `Hunyuan3D-Paint-v2-0-Turbo` (distilled fast sampling), and `FlashVDM` acceleration to cut generation times dramatically during art iteration.
- **Creator Ecosystem Integrations**: Ships with a minimal Python API (`minimal_demo.py`), Gradio studio server, official Blender addon (generate and paint right inside Blender scenes), and widespread ComfyUI wrapper support.

## Integration & Implementation Playbook

1. **Review Upstream License Before Production**: Read the `LICENSE` file in `Tencent-Hunyuan/Hunyuan3D-2` (and on the corresponding Hugging Face model cards) carefully before incorporating generated assets or weights into commercial titles.
2. **Select the Right Model Variant for Your GPU**:
   - **8–12 GB VRAM**: Start with `Hunyuan3D-2mini-Turbo` for rapid blockout meshes, running shape and paint passes sequentially (unloading shape weights before loading texture weights).
   - **16–24 GB+ VRAM**: Use `Hunyuan3D-2-Turbo` + `Hunyuan3D-Paint-v2-0-Turbo` (or `Hunyuan3D-2mv` when you have front/side/back character turnarounds for maximum back-side accuracy).
3. **Re-Texture Existing Greybox Meshes**: One underrated strength of Hunyuan3D-2 is running **Hunyuan3D-Paint standalone** on clean low-poly or CAD-modeled meshes (e.g., from Sculta or Blender) to project coherent concept-art textures onto clean game topology.
4. **Optimize Outputs for WebGL / WebGPU**:
   - Raw diffusion outputs often exceed 50k–150k triangles with uncompressed PNG textures.
   - Pipe every exported `.glb` through `meshoptimizer` / `glTF-Transform` (`simplify`, `weld`, `textureCompress` to 1024px WebP/KTX2, `meshopt`) before committing to your Three.js repo.
   - Normalize world scale, forward orientation (`+Z` or `-Z`), and ground-plane pivot (`minY = 0`).

## Performance Budget, Trade-offs & Verification

- **Offline Workstation Only**: Requires Python + PyTorch + NVIDIA CUDA (and compiled custom rasterizer wheels for texture painting); never runs in the browser.
- **Mesh Topology & Baking Caveats**: Auto-generated meshes use high-density triangulation unsuitable for hand-weighted facial animation without retopology. For characters, feed the decimated mesh into **UniRig** for skeletal rigging, or use Hunyuan3D-2 primarily for static props, creatures, statues, and environment hero rocks.
- **Verification Checklist**:
  - Run `minimal_demo.py` on a clean front-view concept image (transparent/white background) and confirm both untextured mesh and textured GLB export cleanly.
  - Inspect the back and underside of the textured mesh in Three.js for UV stretching, seam artifacts, or baked harsh directional shadows.
  - Verify triangle count, single-material draw call, and compressed GLB payload size after running your `glTF-Transform` post-pass.

## Source & Licensing

- **Repository**: [https://github.com/Tencent-Hunyuan/Hunyuan3D-2](https://github.com/Tencent-Hunyuan/Hunyuan3D-2)
- **Official Studio / Demo**: [https://3d.hunyuan.tencent.com/](https://3d.hunyuan.tencent.com/)
- **License**: **Unspecified SPDX in GitHub metadata (custom upstream license)** — read and verify the exact `LICENSE` terms in `Tencent-Hunyuan/Hunyuan3D-2` and its Hugging Face model repositories (including any commercial, geographic, or attribution clauses) before commercial use or redistribution.
