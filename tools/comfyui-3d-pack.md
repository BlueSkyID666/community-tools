---
title: ComfyUI-3D-Pack
tagline: MIT ComfyUI 3D node suite unifying mesh/UV processing, 3DGS, NeRF, InstantMesh, TripoSR, CRM, and PartCrafter part-segmented mesh generation.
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
  - 3d-generation
  - 3dgs
  - partcrafter
  - mesh-processing
  - uv-texturing
  - glb
  - python
license: MIT
repo_url: https://github.com/MrForExample/ComfyUI-3D-Pack
demo_url: ""
image_url: https://raw.githubusercontent.com/MrForExample/ComfyUI-3D-Pack/main/example_workflows/_Example_Outputs/Wonder3D_FatCat_MVs.jpg
install_cmd: cd ComfyUI/custom_nodes && git clone https://github.com/MrForExample/ComfyUI-3D-Pack.git && cd ComfyUI-3D-Pack && pip install -r requirements.txt && python install.py
author:
  github: MrForExample
  name: MrForExample
  url: https://github.com/MrForExample
verify_note: Reviewed MrForExample/ComfyUI-3D-Pack (MIT) multi-algorithm 3D node suite, PartCrafter part-segmentation nodes, prebuilt wheel pipeline, and compiler notes.
agent_prompt: |
  Integrate ComfyUI-3D-Pack (MrForExample/ComfyUI-3D-Pack) into our local ComfyUI 3D and character-to-3D pipeline for multi-algorithm mesh generation, UV texture baking, 3DGS/NeRF conversion, and part-segmented asset workflows (including PartCrafter).

  Repository: https://github.com/MrForExample/ComfyUI-3D-Pack

  1. Read the repository README, `_Pre_Builds/README.md`, `DOCKER_INSTRUCTIONS.md`, and MIT LICENSE first.
  2. Audit our exact OS, Python, PyTorch, CUDA, and C++ compiler (`gcc`/`g++` on Linux or Visual Studio Build Tools on Windows) compatibility—upstream pre-builds target Windows Python 3.12 + CUDA 12.4 + PyTorch 2.5.1, while other environments invoke `_Pre_Builds/_Build_Scripts/auto_build_all.py` or Docker.
  3. Ask me before cloning into `ComfyUI/custom_nodes/`, running `install.py` (which installs compiled CUDA wheels like `nvdiffrast`, `pytorch3d`, `kiuikit`, `diff-gaussian-rasterization`), or downloading multi-GB checkpoints into `Checkpoints/`.
  4. Select the specific example workflow from `example_workflows/` that fits our character/prop goal (e.g., `PartCrafter` single-image-to-segmented-parts, multi-view reconstruction with InstantMesh/CRM, or UV/mesh conditioning) and copy only needed sample inputs into `ComfyUI/input/`.
  5. Verify exported `.glb`/`.obj` meshes and UV textures in Blender and our target engine (triangle budget, manifold geometry, scale, and `glTF-Transform` compression) before committing game assets.
capabilities:
  - cli-pipeline
  - webgpu-optimization
  - gaussian-splatting
  - photorealistic-environments
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
search_terms:
  - game engine architecture
  - profiling pipeline
  - photorealistic 3D scenes
  - Gaussian splatting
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
  - ComfyUI
threejs_integration: ready
related:
  - comfyui-hunyuan3dwrapper
  - comfyui-trellis2
  - babylon-js
  - hunyuan3d-part
---

> Open-source project by **[MrForExample](https://github.com/MrForExample)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Building a local 3D asset workstation often devolves into juggling ten incompatible Python virtual environments just to test different 3D generators, Gaussian Splat converters, UV unwrappers, and part-segmentation models. **ComfyUI-3D-Pack** is the flagship all-in-one ComfyUI 3D node ecosystem (3,900+ GitHub stars), bringing mesh processing, UV texturing, 3D Gaussian Splatting (3DGS), NeRF, multi-view reconstruction (InstantMesh, CRM, TripoSR, Unique3D, Era3D), and **PartCrafter** part-segmented 3D generation into a single node graph interface.

For Directed Games teams prototyping character-to-3D and prop pipelines locally, ComfyUI-3D-Pack is especially valuable as a **Swiss-army experimentation and glue layer**: compare multi-view character reconstructors side-by-side against outputs from **[ComfyUI-MVAdapter](/tools/comfyui-mvadapter/)**, generate part-decomposed meshes with **PartCrafter** (exporting both a merged mesh and a ZIP of individual part meshes), and standardize mesh cleanup, UV baking, and GLB export without leaving ComfyUI.

## Key Capabilities & Technical Architecture

- **Broad Multi-Algorithm 3D Model Hub:** Wraps leading open-source 3D reconstruction and synthesis methods—including **PartCrafter** (single image → merged mesh + individual segmented part meshes), **InstantMesh**, **CRM**, **TripoSR**, **3DGS**, and **NeRF-to-Mesh / Marching Cubes**—behind consistent ComfyUI tensor, mesh, and orbit-camera node types.
- **Mesh, UV & Multi-View Utility Nodes:** Provides reusable 3D geometry utilities (orbit camera rendering, normal/depth rendering, UV unwrapping, texture projection, mesh loading/saving, and 3DGS-to-mesh extraction) that bridge different 2D and 3D custom node packs.
- **Automated Pre-Build & Wheel Build Pipeline:** `install.py` detects your Python/CUDA/PyTorch matrix and downloads matching compiled CUDA wheels from `Comfy3D_Pre_Builds` (targeting Windows 10/11, Python 3.12, CUDA 12.4, PyTorch 2.5.1+cu124), automatically falling back to `_Pre_Builds/_Build_Scripts/auto_build_all.py` or official Docker setups (`DOCKER_INSTRUCTIONS.md`) on Linux and custom toolchains.
- **Ready-to-Run Example Workflows:** Ships an extensive `example_workflows/` library covering image-to-3D, multi-view-to-mesh, 3DGS baking, and part-level generation so teams can inspect working node wiring before customizing graphs.

## Integration & Implementation Playbook

1. **Choose the Cleanest Install Path for Your OS:**
   - **Windows:** Install via ComfyUI Manager, use the community `Comfy3D-WinPortable` bundle, or run manual install (`git clone` into `ComfyUI/custom_nodes/ComfyUI-3D-Pack`, `pip install -r requirements.txt`, then `python install.py`) on Python 3.12 + PyTorch 2.5.1+cu124 to hit prebuilt wheels.
   - **Linux / CI Workstations:** Follow `DOCKER_INSTRUCTIONS.md` or ensure `gcc`/`g++` and the matching NVIDIA CUDA toolkit (`nvcc`) are installed so JIT C++/CUDA extensions (such as `nvdiffrast` and InstantNGP/3DGS-to-Mesh nodes) compile cleanly.
2. **Stage Checkpoints & Example Inputs Carefully:** Copy required files from `example_workflows/_Example_Inputs_Files/` into `ComfyUI/input/` when testing sample graphs; if downloading checkpoints manually into `Checkpoints/`, never overwrite the bundled `.json` metadata files.
3. **Wire Character & Part-Segmented Asset Graphs:**
   - Run **PartCrafter** (single-object mode) on stylized character/prop concepts when you want separated sub-part meshes out of the box (similar in goal to **[Hunyuan3D-Part](/tools/hunyuan3d-part/)**).
   - Pair **[ComfyUI-MVAdapter](/tools/comfyui-mvadapter/)** multi-view turnarounds with ComfyUI-3D-Pack's multi-view reconstruction and UV texture projection nodes to compare reconstruction fidelity against **[ComfyUI-TRELLIS2](/tools/comfyui-trellis2/)** or **[ComfyUI-Hunyuan3DWrapper](/tools/comfyui-hunyuan3dwrapper/)**.
4. **Condition & Compress Exports for Game Engines:** Export `.glb`/`.obj` into a staging directory, decimate/repair via Blender or **[Hullyeah](/tools/hullyeah/)**, auto-rig humanoid outputs with **[ComfyUI-UniRig](/tools/comfyui-unirig/)** or **[Make-It-Animatable (MIA)](/tools/make-it-animatable/)**, and optimize final assets via **[glTF-Transform](/tools/gltf-transform/)**.

## Performance Budget, Trade-offs & Verification

- **Heavy Native CUDA Dependency Footprint:** Because ComfyUI-3D-Pack bundles many 3D backends (differentiable renderers, 3DGS rasterizers, JIT torch C++ extensions), it is significantly heavier to install and maintain than single-model wrappers. Keep it in a dedicated ComfyUI installation or Docker container so PyTorch/CUDA upgrades do not break unrelated 2D workflows.
- **Model Quality Variance Across Included Algorithms:** Older fast reconstructors (e.g., TripoSR) run in seconds on modest VRAM (8–12 GB) and are great for greybox blockouts, while PartCrafter, 3DGS-to-Mesh, and modern multi-view diffusion flows demand 16–24 GB VRAM for crisp hero characters.
- **Verification Checklist:**
  - Confirm `install.py` completes with zero missing CUDA extension imports before running complex multi-stage graphs.
  - Check exported mesh winding, watertightness, and UV island utilization in Blender or **[Directed GLB & glTF 3D Viewer](/viewer/)**—especially after 3DGS/NeRF Marching Cubes extraction.
  - Verify individual model checkpoint licenses inside `Checkpoints/` before using a specific sub-model's weights in commercial titles.

## Source & Licensing

- **GitHub Repository:** https://github.com/MrForExample/ComfyUI-3D-Pack
- **Prebuilt Wheels Repo:** https://github.com/MrForExample/Comfy3D_Pre_Builds
- **License:** MIT (for the `ComfyUI-3D-Pack` node suite; individual third-party 3D models and checkpoints downloaded into `Checkpoints/`—such as PartCrafter, InstantMesh, CRM, or TripoSR—remain subject to their respective upstream model licenses).
