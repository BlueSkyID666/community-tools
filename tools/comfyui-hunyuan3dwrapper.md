---
title: ComfyUI-Hunyuan3DWrapper
tagline: ComfyUI node wrapper by Kijai for Hunyuan3D-2 shape generation, multi-view texture painting, safetensors checkpoints, and optional BPT retopology.
kind: workflow
category: cli-pipeline
platforms:
  - universal
  - threejs
  - godot
  - unity
  - unreal
tags:
  - comfyui
  - hunyuan3d-2
  - image-to-3d
  - texture-painting
  - safetensors
  - glb
  - character-pipeline
  - python
license: ""
repo_url: https://github.com/kijai/ComfyUI-Hunyuan3DWrapper
demo_url: ""
image_url: https://github.com/user-attachments/assets/a5fcd4e1-f9d1-4c21-b299-c9af85dee163
install_cmd: cd ComfyUI/custom_nodes && git clone https://github.com/kijai/ComfyUI-Hunyuan3DWrapper.git && cd ComfyUI-Hunyuan3DWrapper && pip install -r requirements.txt
author:
  github: kijai
  name: Kijai (Jukka Seppänen)
  url: https://github.com/kijai
verify_note: Reviewed kijai/ComfyUI-Hunyuan3DWrapper safetensors weights, custom_rasterizer/mesh_processor builds, optional BPT, and Tencent Hunyuan 3D 2.0 Community License.
agent_prompt: |
  Integrate ComfyUI-Hunyuan3DWrapper (kijai/ComfyUI-Hunyuan3DWrapper) into our local ComfyUI character-to-3D pipeline for generating and texture-painting 3D character meshes using Hunyuan3D-2 inside visual node graphs.

  Repository: https://github.com/kijai/ComfyUI-Hunyuan3DWrapper
  Safetensors Weights: https://huggingface.co/Kijai/Hunyuan3D-2_safetensors

  1. Read the repository `readme.md` and `LICENSE.txt` FIRST. Flag that `LICENSE.txt` carries the **Tencent Hunyuan 3D 2.0 Community License Agreement** (which explicitly excludes the EU, UK, and South Korea, and includes commercial/acceptable-use terms) before deploying in production.
  2. Check our ComfyUI version (modern ComfyUI required for `Preview3D`), OS, Python version, PyTorch, and CUDA version—especially for compiling or matching prebuilt wheels for `custom_rasterizer` and `hy3dgen/texgen/differentiable_renderer` (`mesh_processor`).
  3. Ask me before cloning into `ComfyUI/custom_nodes/`, compiling C++/CUDA rasterizer extensions, installing optional BPT (`bpt-8-16-500m.pt`), or downloading multi-GB safetensors checkpoints into `ComfyUI/models/diffusion_models/`.
  4. Wire a reproducible ComfyUI graph separating shape generation (`Hunyuan3D-DiT`) from multi-view texture baking (`Hunyuan3D-Paint` + optional vertex inpainting), with clean `.glb` export and optional upstream multi-view conditioning from `ComfyUI-MVAdapter`.
  5. Verify UV unwrapping quality (note upstream `xatlas` high-poly notes), texture seam continuity, polygon count, and scale on the exported `.glb` in Blender and Directed's GLB Viewer.
capabilities:
  - cli-pipeline
  - webgpu-optimization
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
  - image-to-3d
  - 3d-modeling
search_terms:
  - game engine architecture
  - profiling pipeline
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
  - AI 3D asset generation
  - GLB pipeline
  - spatial audio
  - procedural SFX
technology:
  - Three.js
  - Godot
  - Unity
  - Unreal Engine
  - Python
  - ComfyUI
threejs_integration: ready
related:
  - comfyui-3d-pack
  - comfyui-mvadapter
  - comfyui-trellis2
  - gltfjsx
---

> Open-source project by **[kijai](https://github.com/kijai)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Kijai's **ComfyUI-Hunyuan3DWrapper** is the go-to ComfyUI integration for **[Hunyuan3D-2](/tools/hunyuan3d-2/)**, wrapping Tencent's decoupled two-stage 3D diffusion pipeline (`Hunyuan3D-DiT` shape synthesis + `Hunyuan3D-Paint` multi-view texture baking) into clean, memory-conscious ComfyUI nodes backed by converted `.safetensors` weights.

For Directed Games character-to-3D workflows, running Hunyuan3D-2 inside ComfyUI unlocks visual orchestration that standalone CLI scripts lack: you can generate a character turnaround with **[ComfyUI-MVAdapter](/tools/comfyui-mvadapter/)**, feed front/side/back views into Hunyuan3D-2 shape nodes, optionally run **BPT** (Blocked and Patchified Tokenization) for cleaner mesh topology, paint coherent albedo textures, preview the asset directly inside ComfyUI's `Preview3D` node, and hand the exported `.glb` straight to **[ComfyUI-UniRig](/tools/comfyui-unirig/)** for rigging.

## Key Capabilities & Technical Architecture

- **Safetensors Checkpoints & Native ComfyUI Storage:** Supports Kijai's converted `.safetensors` weights (`Kijai/Hunyuan3D-2_safetensors`) dropped directly into `ComfyUI/models/diffusion_models/`, avoiding pickle-based `.ckpt` loading while keeping diffusers texture sub-models cleanly cached.
- **Modular Shape + Texture + Inpainting Nodes:** Splits shape synthesis, UV unwrapping (`xatlas`), multi-view texture generation (`custom_rasterizer`), and vertex-color texture inpainting (`mesh_processor`) into distinct graph nodes—so you can iterate on character silhouette cheaply before paying the compute cost of texture baking, or re-texture an existing artist-made mesh.
- **Precompiled Windows Wheels + Linux Source Builds:** Ships prebuilt `custom_rasterizer` wheels and `mesh_processor` binaries for common Windows 11 / Python 3.12 / PyTorch 2.6 + CUDA 12.6 portable ComfyUI setups, with straightforward `setup.py` build instructions for Linux and custom CUDA toolchains.
- **Optional BPT Mesh Tokenization Support:** Integrates optional **BPT** (`bpt-8-16-500m.pt`) nodes for generating cleaner artist-like polygon meshes alongside the default high-density SDF/marching-cubes outputs.

## Integration & Implementation Playbook

1. **Verify Upstream Tencent License Terms First:** Review `LICENSE.txt` inside `kijai/ComfyUI-Hunyuan3DWrapper` and confirm your studio's territory and commercial plans satisfy the Tencent Hunyuan 3D 2.0 Community License Agreement.
2. **Install Custom Node & Native Extensions:**
   - Clone into `ComfyUI/custom_nodes/ComfyUI-Hunyuan3DWrapper` and install `requirements.txt` into ComfyUI's Python environment.
   - Install a matching `wheels/custom_rasterizer-*.whl` (Windows portable) or compile `hy3dgen/texgen/custom_rasterizer` (`pip install .`) and `hy3dgen/texgen/differentiable_renderer` (`python setup.py build_ext --inplace`) so GPU-accelerated texture projection and vertex inpainting work without falling back to slow CPU inpainting.
3. **Download Weights & Wire Your Character Graph:**
   - Place the `.safetensors` shape model from `Kijai/Hunyuan3D-2_safetensors` into `ComfyUI/models/diffusion_models/`.
   - Update ComfyUI so the built-in `Preview3D` node is available, then wire `LoadImage` (or multi-view turnaround outputs) → Hunyuan3D shape nodes → decimation / UV unwrap → `Hunyuan3D-Paint` → GLB export.
4. **Post-Process for Real-Time Game Engines:**
   - If UV unwrapping hangs or stalls on ultra-dense meshes, follow the README's `xatlas` build note or decimate the raw mesh to 15k–40k triangles *before* UV unwrapping and texture baking.
   - Run the exported `.glb` through **[glTF-Transform](/tools/gltf-transform/)** (`weld`, `simplify`, KTX2/WebP texture compression, `meshopt`) and rig humanoid characters via **[Make-It-Animatable (MIA)](/tools/make-it-animatable/)** or **[ComfyUI-UniRig](/tools/comfyui-unirig/)**.

## Performance Budget, Trade-offs & Verification

- **VRAM & Extension Trade-offs:** Shape generation runs comfortably on 10–16 GB VRAM (especially with `mini`/`Turbo` variants), while full shape + multi-view texture painting benefits from 16–24 GB VRAM or sequential node execution with model offloading. Skipping the `mesh_processor` binary forces a much slower CPU fallback for vertex inpainting (or requires bypassing the inpainting node at the cost of seam holes).
- **BPT Optional Overhead:** BPT carries hefty extra dependencies and model weights (`bpt-8-16-500m.pt`); treat it as an opt-in experiment rather than a mandatory requirement when standard decimation + Blender/Hullyeah cleanup already meets your polygon budget.
- **Verification Checklist:**
  - Verify `custom_rasterizer` imports cleanly in ComfyUI's Python environment before queuing batch jobs.
  - Inspect underarms, inner legs, and back-of-head texture regions in **[Directed GLB & glTF 3D Viewer](/viewer/)** to verify vertex inpainting filled occluded UV islands cleanly.
  - Check triangle count, single-atlas texture dimensions (`1024px`–`2048px`), and glTF 2.0 validity prior to rigging or engine import.

## Source & Licensing

- **GitHub Repository:** https://github.com/kijai/ComfyUI-Hunyuan3DWrapper
- **Safetensors Weights:** https://huggingface.co/Kijai/Hunyuan3D-2_safetensors
- **Upstream Project:** https://github.com/Tencent-Hunyuan/Hunyuan3D-2
- **License:** **Unspecified SPDX (`license: ""`) — Tencent Hunyuan 3D 2.0 Community License Agreement.** The repository's `LICENSE.txt` carries the Tencent Hunyuan 3D 2.0 Community License (dated January 21, 2025), which includes an Acceptable Use Policy and explicitly states it **does not apply in the European Union, United Kingdom, and South Korea**. Review `LICENSE.txt` and upstream Hugging Face model cards carefully before commercial use or redistribution.
