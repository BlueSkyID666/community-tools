---
title: ComfyUI-Lux3D
tagline: MIT ComfyUI nodes linking local graphs to Manycore's Lux3D API for multi-view 3D generation, retopology, segmentation, rigging, and animation.
kind: workflow
category: rigging-animation
platforms:
  - universal
  - threejs
  - godot
  - unity
  - unreal
tags:
  - comfyui
  - lux3d
  - humanoid-rigging
  - retopology
  - mesh-segmentation
  - character-pipeline
  - glb
  - fbx
license: MIT
repo_url: https://github.com/manycore-research/ComfyUI-Lux3D
demo_url: ""
image_url: ""
install_cmd: cd ComfyUI/custom_nodes && git clone https://github.com/manycore-research/ComfyUI-Lux3D.git && cd ComfyUI-Lux3D && pip install -r requirements.txt
author:
  github: manycore-research
  name: Manycore Research (manycore-research)
  url: https://github.com/manycore-research
verify_note: Reviewed manycore-research/ComfyUI-Lux3D (MIT) 12-node suite (Generate + 5 Postprocess nodes + local GLB Viewer) and regional LUX3D_API_KEY env config.
agent_prompt: |
  Integrate ComfyUI-Lux3D (manycore-research/ComfyUI-Lux3D) into our ComfyUI character-to-3D game pipeline for cloud-offloaded image/multi-view-to-3D generation, budget-controlled retopology, mesh segmentation, articulation, humanoid rigging, and humanoid animation export.

  Repository: https://github.com/manycore-research/ComfyUI-Lux3D

  1. Read the repository README and MIT LICENSE first. Make clear to the user that while the ComfyUI extension is MIT-licensed and lightweight (zero local GPU weights required), all generation and postprocessing nodes call Manycore's hosted **Lux3D API** (requiring `LUX3D_API_KEY_INTL` for `https://api.aholo.ai` or `LUX3D_API_KEY_CN` for `https://api.aholo.cn`); only `Lux3D Viewer` runs completely offline without an API key.
  2. Ask me before cloning into `ComfyUI/custom_nodes/`, installing `requirements.txt`, or configuring regional API key environment variables in the ComfyUI server launch environment.
  3. Never hardcode API keys inside workflow `.json` files—set `LUX3D_API_KEY_INTL` (Global) or `LUX3D_API_KEY_CN` (China) in the ComfyUI server process environment and match each node's `base_api_path` strictly to one region.
  4. Wire a character pipeline graph: optional `Lux3D Multi-View Generator` → `Lux3D Image to 3D` (up to 8 images/URLs) → `Lux3D/Postprocess` Retopology (explicit face budget + texture baking) → Humanoid Rigging → Humanoid Animation (GLB/FBX, separate or combined clips, in-place motion) → `Lux3D Viewer`.
  5. Verify exported `.glb`/`.fbx` outputs (triangle budget, baked PBR textures, animation clips via `actions_json`, in-place root motion, and partial-failure flags) in Blender and our target game engine.
---

> Open-source project by **[manycore-research](https://github.com/manycore-research)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Not every indie studio or laptop developer has a 24 GB CUDA workstation capable of running multi-view diffusion, 3D reconstruction, quad retopology, and skeletal rigging locally back-to-back. **ComfyUI-Lux3D** bridges local ComfyUI visual workflows with Manycore Research's hosted **Lux3D** 3D generation and postprocessing pipeline—exposing **12 modular nodes** that cover the entire character-to-3D lifecycle: single- or multi-image 3D generation, **budget-controlled retopology**, **mesh segmentation**, **articulation**, **humanoid rigging**, **humanoid animation**, and an offline-capable **GLB Viewer with clip selection**.

For Directed Games creators, ComfyUI-Lux3D is especially practical for **rapid character-to-animated-GLB iteration on low-VRAM machines** or hybrid pipelines where local 2D concept art nodes (Flux/SDXL/ControlNet) feed directly into cloud 3D generation and postprocessing, then return clean, face-budgeted, rigged `.glb`/`.fbx` files into your local project directory.

## Key Capabilities & Technical Architecture

- **Multi-Image & Multi-View 3D Generation (`Lux3D/Generate`):**
  - `Lux3D Image to 3D` accepts 1 to 8 reference views (`image_1` through `image_8`), freely mixing ComfyUI `IMAGE` tensors, upstream `STRING` URLs, and public HTTP(S) image links.
  - Optional `Lux3D Multi-View Generator` expands a single character concept image into four matched views (`image_1`–`image_4`) before 3D synthesis.
- **Five Production-Focused `Lux3D/Postprocess` Nodes:**
  1. **Retopology:** Takes a local or public `.glb`, a required **face budget**, topology mode, and optional texture baking; emits fixed `.glb`, `.obj`, and optional `.obj` ZIP outputs tailored to real-time polygon budgets.
  2. **Mesh Segmentation:** Splits generated assets into discrete structural components.
  3. **Articulation:** Generates articulated asset structures while preserving the native result format (ZIP archives for multi-part articulated outputs).
  4. **Humanoid Rigging:** Automatically rigs bipedal character meshes for downstream motion retargeting.
  5. **Humanoid Animation:** Exports animated characters in **GLB or FBX**, supporting **separate or combined** clip packaging, **in-place motion** (critical for game engine character controllers), complete `actions_json` metadata, and explicit partial-failure reporting.
- **Local `Lux3D Viewer` Node:** Previews generated and animated `.glb` assets directly inside ComfyUI with interactive **animation clip selection**—and calls no external API, so it works offline even without an API key.

## Integration & Implementation Playbook

1. **Install the Lightweight Extension:** Clone `manycore-research/ComfyUI-Lux3D` into `ComfyUI/custom_nodes/` and run `pip install -r requirements.txt` inside ComfyUI's Python environment. No local CUDA rasterizers or multi-GB model weights are required.
2. **Configure Regional API Keys Safely in the Server Environment:**
   - Provision an API key for your service region (`labs.aholo.ai/api-keys` for Global or `labs.aholo.cn/api-keys` for China).
   - Export `LUX3D_API_KEY_INTL` (matching `base_api_path: https://api.aholo.ai`) or `LUX3D_API_KEY_CN` (matching `base_api_path: https://api.aholo.cn`) in the shell/process that launches ComfyUI, then restart ComfyUI. Do **not** mix regional endpoints or paste API keys into saved workflow JSON files.
3. **Wire an End-to-End Game Character Graph:**
   - Connect your local 2D concept generation (or `Load Image`) → `Lux3D Multi-View Generator` → `Lux3D Image to 3D`.
   - Pipe the resulting `.glb` into `Lux3D/Postprocess` **Retopology** with an explicit target face count (e.g., 12,000–25,000 faces) and texture baking enabled.
   - Chain into **Humanoid Rigging** → **Humanoid Animation** (enable **in-place motion** for Three.js/Godot/Unity/Unreal locomotion controllers, choose GLB or FBX, and inspect `actions_json`).
   - Connect the animated `.glb` to `Lux3D Viewer` to audition clips inside ComfyUI.
4. **Finalize Assets for WebGL / WebGPU & Native Engines:** Run exported `.glb` files through **[glTF-Transform](/tools/gltf-transform/)** (`prune`, KTX2/WebP texture compression, `meshopt`) for browser budgets, or import `.fbx` / `.glb` into Blender, Godot, Unity, or Unreal.

## Performance Budget, Trade-offs & Verification

- **Cloud API Dependency vs. Zero Local VRAM:** Unlike fully offline local workflows (**[ComfyUI-TRELLIS2](/tools/comfyui-trellis2/)**, **[ComfyUI-Hunyuan3DWrapper](/tools/comfyui-hunyuan3dwrapper/)**, **[ComfyUI-UniRig](/tools/comfyui-unirig/)**), ComfyUI-Lux3D offloads compute to Manycore's Lux3D servers. That means near-zero local GPU memory usage, at the trade-off of requiring internet connectivity, API credits/quotas, and sending concept images/meshes to an external endpoint.
- **Format-Specific Node Wiring Caveat:** As documented upstream, the **Articulation** node preserves native archive outputs—download ZIP results rather than wiring ZIP outputs directly into `Lux3D Viewer`.
- **Verification Checklist:**
  - Verify `base_api_path` on every saved node matches your active region (`https://api.aholo.ai` for `LUX3D_API_KEY_INTL`, or `https://api.aholo.cn` for `LUX3D_API_KEY_CN`; migrate legacy `api.aholo3d.com` workflows to `https://api.aholo.ai`).
  - Inspect `actions_json` and check for any visible partial failures when batch-generating multiple humanoid animation clips.
  - Validate retopologized face counts, baked texture UVs, and in-place root bone locking in **[Directed GLB & glTF 3D Viewer](/viewer/)** or Blender before shipping.

## Source & Licensing

- **GitHub Repository:** https://github.com/manycore-research/ComfyUI-Lux3D
- **Official Service Portals:** https://3d.aholo.ai/lux3d/home (Global) · https://3d.aholo.cn/lux3d/home (China)
- **License:** MIT (for the `ComfyUI-Lux3D` custom-node client code; usage of the hosted Lux3D cloud API, quotas, and commercial rights to generated outputs are additionally governed by Manycore/Aholo's Lux3D platform Terms of Service).
