---
title: Unique3D
tagline: NeurIPS '24 MIT-licensed multi-view normal diffusion and ISOMER mesh reconstruction pipeline generating textured 3D game assets in ~30 seconds.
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
  - multi-view-diffusion
  - normal-maps
  - isomer
  - glb
  - open-weights
  - python
license: MIT
repo_url: https://github.com/AiuniAI/Unique3D
demo_url: https://wukailu.github.io/Unique3D/
image_url: https://raw.githubusercontent.com/AiuniAI/Unique3D/main/assets/teaser_safe.jpg
install_cmd: git clone https://github.com/AiuniAI/Unique3D.git && cd Unique3D && pip install -r requirements.txt
author:
  github: AiuniAI
  name: AiuniAI (Kailu Wu et al., NeurIPS 2024)
  url: https://github.com/AiuniAI
verify_note: Reviewed AiuniAI/Unique3D NeurIPS 2024 multi-view RGB+normal + ISOMER reconstruction pipeline, Linux/Windows/Docker/ComfyUI setup, and MIT license.
agent_prompt: |
  Set up AiuniAI/Unique3D (https://github.com/AiuniAI/Unique3D) locally as an MIT-licensed multi-view normal + ISOMER Image-to-3D pipeline for fast (~30s) game character and prop mesh generation.

  1. Read the repository README, `Installation.md`, and MIT LICENSE first. Verify Python 3.11, CUDA 12.1, PyTorch 2.3.1, `diffusers==0.27.2`, `mmcv-full` matching Torch/CUDA, and an NVIDIA GPU with >= 12–16 GB VRAM (note official Linux, Windows, Docker, and ComfyUI paths).
  2. Ask before creating the `unique3d` Conda environment, installing `mmcv-full` / Triton wheels, or downloading the multi-GB `ckpt/*` checkpoints (`controlnet-tile`, `image2normal`, `img2mvimg`, `realesrgan-x4.onnx`).
  3. Launch `python app/gradio_local.py --port 7860` (or wire a clean CLI wrapper around `scripts/mesh_init.py` / `scripts/multiview_inference.py`) and prepare orthographic front-facing rest-pose input images that show the object's longest axis to avoid upstream's bounding-box squash quirk.
  4. Export `.glb`/`.obj`, then post-process through Blender or `glTF-Transform` (weld vertices, decimate high-frequency ISOMER triangles to target budget, compress textures to WebP/KTX2, normalize bottom-center pivot `minY = 0` and real-world meter scale).
  5. Verify silhouette proportions (no front-to-back squashing), normal/color consistency across all 4 orthographic views, scale, and triangle budget in Three.js or Godot.
capabilities:
  - 3d-modeling
  - procedural-geometry
  - cloth-simulation
  - character-realism
  - skeletal-rigging
  - image-to-3d
search_terms:
  - 3D asset creation
  - parametric modeling
  - realistic cloth
  - garment simulation
  - realistic characters
  - 3D avatars
  - AI 3D asset generation
  - GLB pipeline
  - 3d generation
  - image to 3d
technology:
  - Three.js
  - Godot
  - Unity
  - Unreal Engine
  - Python
  - ComfyUI
threejs_integration: ready
related:
  - hi3dgen
  - hunyuan3d-2
  - instantmesh
  - triposr
---

> Open-source project by **[AiuniAI](https://github.com/AiuniAI)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Early multi-view 3D generators either ran painfully slow optimization loops (10–30 minutes per asset) or produced blurry, low-resolution meshes that lost geometric detail on clothing folds, armor trim, and prop silhouettes. **Unique3D** (NeurIPS 2024) pairs **multi-view RGB + normal diffusion** with **ISOMER** (Instant and Consistent Mesh Reconstruction), turning a single image into a high-detail, consistently textured 3D mesh in roughly **30 seconds** under a clean **MIT license** with official Linux, Windows, Docker, and ComfyUI support.

For Directed Games creators prototyping stylized characters, collectible props, creatures, and statues on mid-range local GPUs, Unique3D shines when fed clean **orthographic front-facing rest-pose concept art**. Because it reconstructs explicit high-resolution multi-view normal maps alongside color maps before running ISOMER explicit mesh refinement, surface details pop cleanly even before external normal-map baking.

## Key Capabilities & Technical Architecture

- **Multi-View RGB + Normal Diffusion (`img2mvimg` + `image2normal`)**: Synthesizes 4 consistent orthographic views along with aligned surface normal maps, then upscales them via ControlNet-Tile and `realesrgan-x4.onnx` so both geometry and color carry crisp high-frequency detail.
- **ISOMER Explicit Mesh Reconstruction**: Initializes a coarse mesh from multi-view normals and runs rapid multi-level explicit vertex/color optimization (`~30s` total pipeline runtime) rather than slow neural radiance field optimization—producing sharp silhouettes and tightly aligned textures.
- **Cross-Platform Local Ecosystem**: Offers documented Ubuntu 22.04 + CUDA 12.1 setup, a dedicated Windows Python 3.11 batch installer, Docker images, a local Gradio studio (`app/gradio_local.py`), and community **ComfyUI-Unique3D** nodes for artists working inside visual node graphs.

## Integration & Implementation Playbook

1. **Setup Linux or Windows Environment**: Clone `AiuniAI/Unique3D`, create a `python=3.11` Conda environment with PyTorch 2.3.1 + CUDA 12.1, install `ninja`, `diffusers==0.27.2`, the matching `mmcv-full` wheel, and `requirements.txt`. Download the `ckpt/` folder (`controlnet-tile`, `image2normal`, `img2mvimg`, `realesrgan-x4.onnx`, `v1-inference.yaml`) from the upstream Hugging Face mirror.
2. **Prep Inputs to Avoid Bounding-Box Squashing**: Follow upstream's critical framing rule—because Unique3D normalizes training meshes by their longest XYZ edge, always supply an **orthographic front-facing image in a clean rest pose** where the object's longest axis is clearly visible (avoid extreme perspective foreshortening or occluded side limbs).
3. **Generate & Export Locally**: Run `python app/gradio_local.py --port 7860` (or automate via ComfyUI / custom Python wrapper) to inspect all 4 multi-view RGB + normal renders and export the reconstructed `.glb` / `.obj`.
4. **Handoff to Blender & Engine Pipelines**:
   - Import the exported mesh into Blender or **[Hullyeah](/tools/hullyeah/)** to decimate ISOMER's dense triangulation down to game-ready budgets (3k–10k tris for props, 12k–25k for characters) and optionally bake a clean low-poly tangent-space normal map.
   - Normalize world scale and bottom-center pivot (`minY = 0`), run **[glTF-Transform](/tools/gltf-transform/)** (`dedup`, `prune`, `meshopt`, WebP/KTX2 texture compression), and rig rest-pose characters with **[UniRig](/tools/unirig/)** before importing into Three.js, Godot, Unity, or Unreal.

## Performance Budget, Trade-offs & Verification

- **Hardware & Dependency Footprint**: Offline local CUDA workstation tool requiring roughly **12–16 GB VRAM** (CUDA 12.1 + PyTorch 2.3.1 + `mmcv-full` version pinning can be finicky—Docker is the fastest path to reproducible installs).
- **Input Sensitivity & Material Scope**: Strongly sensitive to camera angle and occlusions; non-orthographic three-quarter shots or objects pointing toward the camera can reconstruct flattened along Z. Outputs baked RGB color textures rather than full separated metallic/roughness PBR maps, so pair with **[Material Maker](/tools/material-maker/)** or Blender shader adjustments for PBR scenes.
- **Verification Checklist**:
  - Inspect all 4 generated views and normal maps before accepting the mesh—catch asymmetric limbs or depth flattening early.
  - Check front-to-back depth ratio (no squashed thickness), manifoldness, and seam alignment in Three.js or Blender.
  - Confirm post-processed `.glb` triangle count, single draw call, meter scale, and compressed file size fit your runtime target.

## Source & Licensing

- **GitHub Repository**: [https://github.com/AiuniAI/Unique3D](https://github.com/AiuniAI/Unique3D)
- **Project Page**: [https://wukailu.github.io/Unique3D/](https://wukailu.github.io/Unique3D/)
- **Weights & Demo**: [https://huggingface.co/spaces/Wuvin/Unique3D](https://huggingface.co/spaces/Wuvin/Unique3D)
- **License**: **MIT** — permissive for commercial game development and local studio pipelines (verify individual third-party checkpoint licenses such as Real-ESRGAN / SD checkpoints if redistributing model weights rather than generated `.glb` assets).
