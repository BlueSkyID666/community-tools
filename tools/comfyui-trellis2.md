---
title: ComfyUI-TRELLIS2
tagline: MIT-licensed ComfyUI custom nodes wrapping Microsoft TRELLIS.2 for single-image character-to-3D generation with PBR materials in local visual graphs.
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
  - trellis-2
  - image-to-3d
  - pbr-materials
  - character-pipeline
  - glb
  - local-workflow
  - python
license: MIT
repo_url: https://github.com/PozzettiAndrea/ComfyUI-TRELLIS2
demo_url: ""
image_url: https://raw.githubusercontent.com/PozzettiAndrea/ComfyUI-TRELLIS2/main/docs/tpose.png
install_cmd: cd ComfyUI/custom_nodes && git clone https://github.com/PozzettiAndrea/ComfyUI-TRELLIS2.git && cd ComfyUI-TRELLIS2 && pip install -r requirements.txt && python install.py
author:
  github: PozzettiAndrea
  name: Andrea Pozzetti (PozzettiAndrea)
  url: https://github.com/PozzettiAndrea
verify_note: Reviewed PozzettiAndrea/ComfyUI-TRELLIS2 (MIT) ComfyUI custom nodes for Microsoft TRELLIS.2, comfy-env/pixi isolated install, and T-pose PBR workflows.
agent_prompt: |
  Integrate ComfyUI-TRELLIS2 (PozzettiAndrea/ComfyUI-TRELLIS2) into our local ComfyUI character-to-3D game asset workflow for generating PBR-textured 3D character meshes directly from concept art inside reproducible node graphs.

  Repository: https://github.com/PozzettiAndrea/ComfyUI-TRELLIS2
  Upstream Model: https://github.com/microsoft/TRELLIS.2

  1. Read the repository README and MIT LICENSE first (and check upstream Microsoft TRELLIS.2 model license/checkpoint requirements). Note that `install.py` uses `comfy-env` / `pixi` to provision an isolated runtime for TRELLIS.2's CUDA extensions.
  2. Check our local ComfyUI version, Python environment, PyTorch/CUDA version, and available GPU VRAM before installing.
  3. Ask me before cloning into `ComfyUI/custom_nodes/`, running `python install.py` (which installs `comfy-env` / `pixi` dependencies), or downloading multi-GB TRELLIS.2 weights.
  4. Wire a repeatable ComfyUI workflow JSON that chains concept-image generation or background removal (`rmbg`) into T-pose character generation via TRELLIS.2 with PBR albedo/roughness/metallic export to `.glb`, optionally connecting directly into `ComfyUI-UniRig` for auto-rigging.
  5. Verify the exported `.glb` in Blender and our target engine (triangle count, PBR metallic/roughness channel packing, UV layout, scale, and orientation) and run `glTF-Transform` compression before committing to the game repo.
capabilities:
  - cli-pipeline
  - webgpu-optimization
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
  - destruction-fracture
  - environmental-interaction
search_terms:
  - game engine architecture
  - profiling pipeline
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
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
  - ComfyUI
threejs_integration: ready
related:
  - comfyui-3d-pack
  - comfyui-hunyuan3dwrapper
  - luau
  - sokol
---

> Open-source project by **[PozzettiAndrea](https://github.com/PozzettiAndrea)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Running cutting-edge 3D diffusion models from raw Python scripts works for one-off experiments, but game art teams need **reproducible, seed-locked local graphs** that connect 2D concept generation, background removal, 3D geometry/PBR synthesis, and rigging in a single pipeline. **ComfyUI-TRELLIS2** brings Microsoft's **TRELLIS.2** image-to-3D model straight into ComfyUI as modular custom nodes—producing crisp 3D meshes with full **Physically Based Rendering (PBR) materials** from a single character or prop image.

For Directed Games creators building local character-to-3D pipelines, ComfyUI-TRELLIS2 pairs seamlessly with upstream 2D character-sheet generators (such as SDXL/Flux T-pose prompt graphs or **[ComfyUI-MVAdapter](/tools/comfyui-mvadapter/)**) and downstream auto-rigging nodes from the same author (**[ComfyUI-UniRig](/tools/comfyui-unirig/)**). Because everything lives in exportable ComfyUI `.json` workflows, both solo devs and AI coding agents can trigger repeatable batch runs via ComfyUI's local HTTP API.

## Key Capabilities & Technical Architecture

- **Native ComfyUI Nodes for Microsoft TRELLIS.2:** Exposes TRELLIS.2's image-to-3D latent geometry and PBR appearance synthesis inside standard ComfyUI node graphs, outputting textured `.glb` assets with albedo, roughness, and metallic properties rather than flat baked lighting.
- **Built-In T-Pose & Background-Removal Workflow Patterns:** Ships with tested example workflows (including `rmbg` foreground matting and T-pose character generation) and a live public test gallery (`pozzettiandrea.github.io/ComfyUI-TRELLIS2`) showcasing real character and prop outputs.
- **Isolated Dependency Management (`comfy-env` / `pixi`):** TRELLIS.2 relies on specialized CUDA rasterization and sparse-3D libraries that frequently conflict with other ComfyUI custom nodes. `ComfyUI-TRELLIS2` uses `comfy-env` (powered by `pixi`) via `install.py` to isolate those native binaries cleanly from the rest of your ComfyUI environment.
- **Composable End-to-End Character Graphs:** Outputs standard 3D mesh/GLB references that feed directly into **[ComfyUI-UniRig](/tools/comfyui-unirig/)** (for MIA humanoid or UniRig arbitrary-topology rigging) or external Blender / **[Hullyeah](/tools/hullyeah/)** decimation scripts.

## Integration & Implementation Playbook

1. **Install Into `ComfyUI/custom_nodes/`:** Install via ComfyUI Manager (search `TRELLIS2`) or clone manually into `ComfyUI/custom_nodes/ComfyUI-TRELLIS2`, run `pip install -r requirements.txt --upgrade`, and execute `python install.py`. Review `comfy-env` / `pixi` isolation behavior before running on a shared workstation.
2. **Build a Reproducible Character-to-GLB Graph:**
   - Start from a clean, front-facing **T-pose or A-pose** character render (from Flux/SDXL or hand-painted concept art).
   - Run an alpha-matting / background-removal (`rmbg`) node so the character silhouette has crisp edges and zero floor shadows.
   - Feed the matted RGBA image into the ComfyUI-TRELLIS2 generation nodes to synthesize geometry and PBR textures, saving the output `.glb` into a tracked staging folder.
3. **Chain Into Auto-Rigging & Optimization:**
   - For humanoid game characters, pipe the exported `.glb` straight into **[ComfyUI-UniRig](/tools/comfyui-unirig/)** (selecting the MIA humanoid backend) or standalone **[Make-It-Animatable (MIA)](/tools/make-it-animatable/)**.
   - Decimate high-density meshes to your target game polygon budget (e.g., 10k–30k triangles for hero browser characters) and compress textures/geometry via **[glTF-Transform](/tools/gltf-transform/)** (`meshopt` + KTX2/WebP).
4. **Automate Batch Runs via ComfyUI API:** Export the finalized graph in ComfyUI's *API Format* JSON so build scripts or coding agents can regenerate character variants deterministically by swapping seed and input concept image paths.

## Performance Budget, Trade-offs & Verification

- **VRAM & CUDA Extension Footprint:** Offline local NVIDIA CUDA workstation workflow (16–24 GB VRAM recommended for comfortable TRELLIS.2 high-resolution geometry + PBR baking; monitor peak VRAM when combining Flux/SDXL + TRELLIS.2 + UniRig in the same graph—enable model unloading between stages).
- **Experimental `comfy-env` Isolation Note:** Upstream flags `comfy-env` / `pixi` as experimental; if you hit wheel or CUDA version mismatches on custom Linux distros, check the repository's GitHub Discussions or fall back to manual venv/conda inspection alongside upstream **[TRELLIS](/tools/trellis/)**.
- **Verification Checklist:**
  - Inspect generated PBR channels (BaseColor, Metallic, Roughness, Normal) under an IBL environment in **[Directed GLB & glTF 3D Viewer](/viewer/)** to catch overly glossy skin or inverted roughness values.
  - Check limb separation (arms away from torso, legs parted) on T-pose outputs before passing to auto-rigging—fused hands/thighs cause skinning tears.
  - Confirm final compressed `.glb` file size, single-material draw call count, and upright `+Y` / meter-scale alignment for Three.js, Godot, Unity, or Unreal.

## Source & Licensing

- **GitHub Repository:** https://github.com/PozzettiAndrea/ComfyUI-TRELLIS2
- **Upstream Model Reference:** https://github.com/microsoft/TRELLIS.2
- **Live Workflow Test Gallery:** https://pozzettiandrea.github.io/ComfyUI-TRELLIS2/
- **License:** MIT (for the `ComfyUI-TRELLIS2` wrapper nodes; verify upstream Microsoft TRELLIS.2 model weight license terms as well).
