---
title: Puppeteer (Seed3D)
tagline: NeurIPS 2025 Spotlight Apache-2.0 framework for universal 3D skeleton generation, skinning weights, FBX export, and video-guided 3D animation.
kind: tool
category: rigging-animation
platforms:
  - universal
  - threejs
  - godot
  - unity
  - unreal
tags:
  - auto-rigging
  - skeleton-generation
  - skinning-weights
  - video-to-animation
  - fbx
  - character-pipeline
  - creature-rigging
  - python
license: Apache-2.0
repo_url: https://github.com/Seed3D/Puppeteer
demo_url: https://chaoyuesong.github.io/Puppeteer
image_url: https://raw.githubusercontent.com/Seed3D/Puppeteer/main/assets/puppeteer_teaser.gif
install_cmd: git clone https://github.com/Seed3D/Puppeteer.git --recursive && cd Puppeteer && pip install -r requirements.txt
author:
  github: Seed3D
  name: Seed3D (Chaoyue Song et al.)
  url: https://github.com/Seed3D
verify_note: Reviewed Seed3D/Puppeteer (NeurIPS 2025 Spotlight, Apache-2.0) skeleton + skinning + differentiable video-guided animation pipeline and FBX export.
agent_prompt: |
  Integrate Puppeteer (Seed3D/Puppeteer) into our local character-to-3D and creature-to-3D game pipeline for universal automatic rigging (arbitrary skeletons + skinning weights), FBX export, and optional video-guided animation synthesis.

  Repository: https://github.com/Seed3D/Puppeteer
  Weights: https://huggingface.co/Seed3D/Puppeteer

  1. Read the repository README, sub-folder READMEs (`skeleton/`, `skinning/`, `animation/`), and Apache-2.0 LICENSE first.
  2. Verify our environment matches the upstream stack (Python 3.10.13, PyTorch 2.1.1 + CUDA 11.8, `flash-attn==2.6.3`, `torch-scatter`, `pytorch3d`, and `bpy==4.2.0` for FBX export) or confirm compatible wheel builds for our GPU.
  3. Ask me before creating a Conda environment, compiling CUDA wheels (`flash-attn`, `torch-scatter`, `pytorch3d`), or downloading multi-GB checkpoints from `Seed3D/Puppeteer`.
  4. Wire a reproducible rigging pass (`demo_rigging.sh` / per-stage `skeleton` and `skinning` commands) followed by `python export.py --mesh <input.obj> --rig results/final_rigging/<name>.txt --output <name>.fbx`, and optionally convert to `.glb` for Three.js/WebGPU.
  5. If video-guided animation (`demo_animation.sh`) is requested, document the differentiable optimization runtime and verify exported rig joint hierarchies, skinning weight normalization, and mesh deformation in Blender and our target engine.
capabilities:
  - skeletal-rigging
  - animation-export
  - weather-precipitation
  - wind-simulation
  - foliage-vegetation
  - character-realism
search_terms:
  - character animation
  - skeletal rigging
  - realistic weather
  - dynamic weather
  - realistic vegetation
  - procedural foliage
  - realistic characters
  - 3D avatars
  - auto rigging
  - skeleton generation
technology:
  - Three.js
  - Godot
  - Unity
  - Unreal Engine
  - Python
threejs_integration: ready
related:
  - motion-matching
  - bonedry
  - magicarticulate
  - make-it-animatable
---

> Open-source project by **[Seed3D](https://github.com/Seed3D)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Humanoid auto-riggers break down the moment your game calls for a four-legged mount, a winged boss creature, a multi-tentacled alien, or an articulated mechanical companion. **Puppeteer** (NeurIPS 2025 Spotlight, by ByteDance Seed & NTU) delivers a complete, **topology-agnostic auto-rigging and animation pipeline**: given an arbitrary static 3D mesh, it autoregressively generates a matching skeletal tree, predicts smooth skinning weights, exports a rigged `.fbx`, and can even drive the rigged model directly from a reference video via differentiable optimization.

Trained on **Articulation-XL2.0** (59.4K curated, diverse-pose rigged assets spanning humanoids, quadrupeds, birds, dragons, and articulated props), Puppeteer gives Directed Games creators an Apache-2.0 local pipeline that takes raw meshes from **[Hunyuan3D-2](/tools/hunyuan3d-2/)**, **[TRELLIS](/tools/trellis/)**, or **[Direct3D-V3](/tools/direct3d-v3/)** all the way to skinned, motion-ready game assets without manually placing bones or painting weights.

## Key Capabilities & Technical Architecture

- **Three Modular Pipeline Stages (`skeleton/`, `skinning/`, `animation/`):**
  1. **Autoregressive Skeleton Generation:** Extends **[MagicArticulate](/tools/magicarticulate/)** to predict variable-length skeletal hierarchies (joints + parent-child bones) directly conditioned on 3D geometry, handling arbitrary topologies without fixed bone templates.
  2. **Neural Skinning-Weight Prediction:** Computes smooth, topology-aware skinning weights binding mesh vertices to the predicted skeletal hierarchy, leveraging geometric/part-aware features (inspired by Michelangelo and PartField).
  3. **Differentiable Video-Guided 3D Animation:** Optimizes per-frame skeletal joint rotations against a reference video sequence through differentiable rendering—letting indie devs transfer custom creature gaits or stylized motion from short video clips without a mocap studio.
- **Native Rig-to-FBX Export (`export.py`):** Ships with a `bpy==4.2.0` exporter that converts predicted `.txt` rig definitions plus input `.obj` meshes directly into standard rigged `.fbx` files ready for Blender, Godot, Unity, Unreal, or conversion to `.glb` for Three.js.
- **Open Articulation-XL2.0 Dataset & Checkpoints:** Both the 59.4K rigged dataset (`Seed3D/Articulation-XL2.0`) and inference checkpoints (`Seed3D/Puppeteer`) are publicly available on Hugging Face.

## Integration & Implementation Playbook

1. **Provision the Pinned CUDA 11.8 / PyTorch 2.1.1 Environment:** Clone `Seed3D/Puppeteer --recursive`, create a Python 3.10.13 Conda env, install `torch==2.1.1+cu118`, `requirements.txt`, `flash-attn==2.6.3`, `torch-scatter`, and the matching `pytorch3d` wheel, plus `bpy==4.2.0` for FBX exporting.
2. **Download Per-Stage Model Checkpoints:** Follow each subdirectory README (`skeleton/`, `skinning/`, `animation/`) to place the `Seed3D/Puppeteer` weights from Hugging Face into the expected checkpoint folders.
3. **Run Automatic Rigging & FBX Export:**
   - Pre-decimate ultra-dense AI-generated meshes to game-friendly counts (10k–40k triangles) and orient them upright in `.obj` format.
   - Execute `bash demo_rigging.sh` (or call the `skeleton` and `skinning` scripts individually for batch processing) to produce rig files in `results/final_rigging/`.
   - Export the skinned asset via `python export.py --mesh examples/deer.obj --rig results/final_rigging/deer.txt --output deer.fbx`.
4. **Handoff to Browser & Native Game Engines:**
   - Open the `.fbx` in Blender to rename bones cleanly (if retargeting to a shared humanoid or quadruped rig), trim excess influences to max 4 weights/vertex, and export `.glb` for Three.js/WebGPU or Godot.
   - Optionally run `bash demo_animation.sh` on a short reference clip to prototype custom creature cycles, then bake and clean keyframes in Blender's Graph Editor before shipping.

## Performance Budget, Trade-offs & Verification

- **Workstation Compute & Optimization Cost:** Skeleton and skinning inference run offline on a local NVIDIA CUDA GPU (16–24 GB VRAM recommended). Note that the **video-guided animation stage** uses iterative differentiable optimization rather than single-pass feed-forward inference, so budget several minutes per clip compared to near-instant rigging.
- **Dependency Sensitivity:** Because Puppeteer pins `torch==2.1.1+cu118`, `flash-attn==2.6.3`, `torch-scatter`, and `pytorch3d`, keep it in its own isolated Conda environment rather than sharing a Python environment with newer PyTorch 2.6+/CUDA 12.x ComfyUI installs.
- **Verification Checklist:**
  - Inspect bone hierarchy connectivity and root placement in Blender—verify there are no disconnected floating bones or inverted child chains.
  - Verify skinning weight rows sum cleanly to `1.0` and clamp vertex influences to 4 bones before exporting `.glb` for WebGL/WebGPU engines.
  - Preview the final `.glb` in **[Directed GLB & glTF 3D Viewer](/viewer/)** to confirm textures, normals, and skinned bounds survive the `.obj` → `.fbx` → `.glb` round-trip.

## Source & Licensing

- **GitHub Repository:** https://github.com/Seed3D/Puppeteer
- **Project Page & Paper:** https://chaoyuesong.github.io/Puppeteer · https://arxiv.org/abs/2508.10898
- **Weights & Dataset:** https://huggingface.co/Seed3D/Puppeteer · https://huggingface.co/datasets/Seed3D/Articulation-XL2.0
- **License:** Apache-2.0 (repository code; verify individual dataset/checkpoint card terms on Hugging Face before redistributing model weights).
