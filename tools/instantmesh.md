---
title: InstantMesh
tagline: Apache-2.0 sparse-view LRM pairing Zero123++ multi-view diffusion with FlexiCubes mesh extraction for fast single-image 3D game assets.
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
  - sparse-view-lrm
  - flexicubes
  - zero123
  - open-weights
  - apache-2
  - python
license: Apache-2.0
repo_url: https://github.com/TencentARC/InstantMesh
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/TencentARC/InstantMesh.git && cd InstantMesh && pip install -r requirements.txt
author:
  github: TencentARC
  name: Tencent ARC Lab (Jiale Xu et al.)
  url: https://github.com/TencentARC
verify_note: Reviewed TencentARC/InstantMesh Zero123++ + FlexiCubes LRM architecture, run.py --export_texmap CLI, multi-GPU Gradio/Docker support, and Apache-2.0 license.
agent_prompt: |
  Set up TencentARC/InstantMesh (https://github.com/TencentARC/InstantMesh) locally as an Apache-2.0 sparse-view LRM pipeline for fast single-image 3D prop and stylized character generation.

  1. Read the repository README and Apache-2.0 LICENSE first. Verify Python >= 3.10, PyTorch >= 2.1.0, CUDA >= 12.1, Ninja, matching `xformers`, and GPU VRAM (>= 12–16 GB single GPU, or note upstream's automatic 2-GPU memory split in `app.py` and Docker option).
  2. Ask before creating the `instantmesh` Conda environment, compiling CUDA/FlexiCubes extensions, or downloading the multi-GB `TencentARC/InstantMesh` Hugging Face checkpoints (customized Zero123++ UNet + `instant-mesh-large` / `instant-mesh-base`).
  3. Build a clean CLI invocation around `python run.py configs/instant-mesh-large.yaml <image.png> --export_texmap` (adding `--no_rembg` when supplying pre-masked RGBA PNGs) and convert the resulting `.obj` + texture map cleanly to `.glb` via Blender or `trimesh` + `glTF-Transform`.
  4. Post-process every exported `.glb` with `glTF-Transform` / `meshoptimizer` (decimate dense FlexiCubes triangles, compress textures to WebP/KTX2, normalize bottom-center pivot `minY = 0` and real-world meter scale).
  5. Verify 6-view Zero123++ consistency, silhouette fidelity, UV texture seams, scale, and triangle budget in Three.js or Blender.
capabilities:
  - 3d-modeling
  - procedural-geometry
  - weather-precipitation
  - wind-simulation
  - character-realism
  - skeletal-rigging
  - image-to-3d
search_terms:
  - 3D asset creation
  - parametric modeling
  - realistic weather
  - dynamic weather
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
  - pixal3d
  - sam-3d-objects
  - step1x-3d
  - make-it-animatable
---

> Open-source project by **[TencentARC](https://github.com/TencentARC)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Single-view feedforward models like **[TripoSR](/tools/triposr/)** are instant but struggle to hallucinate crisp back-sides, while 3B–4B diffusion transformers demand 24–32 GB GPUs and longer runtimes. **InstantMesh** (Tencent ARC Lab) bridges the gap under a clean **Apache-2.0 license**: it generates 6 consistent multi-view renders via a customized white-background **Zero123++** diffusion model, then feeds all 6 views into a **sparse-view Large Reconstruction Model (LRM)** that directly optimizes a differentiable **FlexiCubes** mesh in ~10 seconds.

For Directed Games teams prototyping stylized anime characters, collectible items, weapons, and mid-ground props on 12–16 GB GPUs (or dual consumer cards), InstantMesh offers a predictable, well-documented CLI (`run.py`), official Docker containers, ComfyUI nodes, and full training/fine-tuning code—delivering far cleaner 360° back-side structure than single-view LRMs without needing workstation-class 32 GB VRAM.

## Key Capabilities & Technical Architecture

- **Customized Zero123++ Multi-View Stage**: Generates 6 consistent surrounding views on a clean white background from one input image, giving the downstream 3D reconstructor explicit back and side geometric cues (with full Zero123++ fine-tuning code included).
- **Direct FlexiCubes Sparse-View LRM (`instant-mesh-large` / `base`)**: Integrates differentiable iso-surface extraction (**FlexiCubes**) directly into the LRM transformer—supervising geometric normals and depth maps during training for much sharper edges and cleaner surfaces than NeRF-to-Marching-Cubes extraction (though `instant-nerf-large` configs are also provided).
- **Flexible Export & Memory Scaling**: CLI `run.py` exports fast vertex-colored `.obj` meshes by default or UV-baked texture maps via `--export_texmap` (plus `--no_rembg` for pre-masked PNGs). The Gradio app (`app.py`) automatically splits stages across two GPUs when available to reduce per-card VRAM pressure.
- **Full Open Training & Ecosystem**: Ships with Apache-2.0 inference + training code, Docker recipes, and mature ComfyUI (`ComfyUI-InstantMesh`) integration.

## Integration & Implementation Playbook

1. **Install CUDA 12.1 Environment (or Docker)**: Clone `TencentARC/InstantMesh`, create a Python 3.10 Conda env with `Ninja`, `CUDA 12.1`, `torch==2.1.0+cu121`, `xformers==0.0.22.post7`, and `pip install -r requirements.txt`—or use the repo's `docker/` build to avoid local CUDA wheel mismatches.
2. **Generate Textured Meshes via CLI**:
   - Standard UV-textured run:
     `python run.py configs/instant-mesh-large.yaml examples/character.png --export_texmap --no_rembg`
   - Drop `--export_texmap` during fast greybox passes if vertex colors are sufficient, or switch to `configs/instant-mesh-base.yaml` for lighter memory usage.
3. **Convert `.obj` to Engine-Ready `.glb`**:
   - InstantMesh outputs `.obj` + `.mtl` + `.png` texture maps. Convert automatically to `.glb` via Blender CLI (`bpy.ops.wm.obj_import` -> `bpy.ops.export_scene.gltf`) or `obj2gltf` / `trimesh`.
   - Normalize coordinate orientation (Y-up, forward `+Z`), ground pivot (`minY = 0`), and meter scale, then compress with **[glTF-Transform](/tools/gltf-transform/)** (`weld`, `simplify`, `meshopt`, WebP/KTX2 textures).
4. **Rig or Upgrade Hero Assets**: For stylized rest-pose characters, clean topology in Blender and rig via **[UniRig](/tools/unirig/)**; for hero assets requiring true metallic/roughness PBR maps, graduate to **[TRELLIS.2](/tools/trellis-2/)** or add PBR channels in **[Material Maker](/tools/material-maker/)**.

## Performance Budget, Trade-offs & Verification

- **VRAM & Speed Profile**: Offline CUDA workstation tool running cleanly on **12–16 GB VRAM** (roughly ~10–25s per textured asset depending on `--export_texmap` UV baking), with automatic 2-GPU splitting in `app.py`. Zero runtime overhead in shipped games.
- **Topology & Material Caveats**: Zero123++ multi-view inconsistencies (such as mismatched side patterns on intricate costumes) can introduce mild seam blur during UV baking. Textures are baked RGB albedo without native metallic/roughness channels, and FlexiCubes outputs require decimation and quad retopology before facial/joint deformation.
- **Verification Checklist**:
  - Inspect the intermediate 6-view Zero123++ grid before trusting the mesh—if a side view drifts off-model, re-run with a cleaner seed or better-framed input.
  - Confirm `.obj` -> `.glb` conversion preserves UVs, orientation, and single-material draw call.
  - Verify decimated triangle budget, meter scale, and compressed `.glb` payload size in Three.js or Godot.

## Source & Licensing

- **GitHub Repository**: [https://github.com/TencentARC/InstantMesh](https://github.com/TencentARC/InstantMesh)
- **Model Weights**: [https://huggingface.co/TencentARC/InstantMesh](https://huggingface.co/TencentARC/InstantMesh)
- **Research Paper**: [InstantMesh: Efficient 3D Mesh Generation from a Single Image with Sparse-view Large Reconstruction Models (arXiv:2404.07191)](https://arxiv.org/abs/2404.07191)
- **License**: **Apache-2.0** — permissive commercial license for InstantMesh code and weights (note: FlexiCubes / `nvdiffrast` rasterization utilities follow NVIDIA's upstream terms if redistributing the generator stack itself rather than shipping exported `.glb` game assets).
