---
title: MagicArticulate
tagline: CVPR 2025 Apache-2.0 autoregressive transformer and Articulation-XL2.0 dataset generating variable-topology 3D skeletons from arbitrary meshes.
kind: tool
category: rigging-animation
platforms:
  - universal
  - threejs
  - godot
  - unity
  - unreal
tags:
  - skeleton-generation
  - auto-rigging
  - autoregressive-3d
  - articulation-xl
  - character-pipeline
  - blender
  - glb
  - python
license: Apache-2.0
repo_url: https://github.com/Seed3D/MagicArticulate
demo_url: https://chaoyuesong.github.io/MagicArticulate/
image_url: https://raw.githubusercontent.com/Seed3D/MagicArticulate/main/assets/MagicArticulate_teaser.gif
install_cmd: git clone https://github.com/Seed3D/MagicArticulate.git --recursive && cd MagicArticulate && pip install -r requirements.txt
author:
  github: Seed3D
  name: Seed3D (Chaoyue Song et al.)
  url: https://github.com/Seed3D
verify_note: Reviewed Seed3D/MagicArticulate (CVPR 2025, Apache-2.0) autoregressive skeleton transformer, Articulation-XL2.0 dataset, and Blender GLB/rig scripts.
agent_prompt: |
  Integrate MagicArticulate (Seed3D/MagicArticulate) into our local character-to-3D and articulated-asset pipeline for generating variable-length 3D skeletons on arbitrary meshes and/or leveraging Articulation-XL2.0 rigging utilities.

  Repository: https://github.com/Seed3D/MagicArticulate
  Weights: https://huggingface.co/Seed3D/MagicArticulate

  1. Read the repository README and Apache-2.0 LICENSE first. Note that MagicArticulate provides skeleton generation and Articulation-XL2.0 tooling (while its successor `Seed3D/Puppeteer` adds learned skinning weights and video-guided animation).
  2. Check our local environment against the upstream requirements (Python 3.10.13, PyTorch 2.1.1 + CUDA 11.8, `flash-attn==2.6.3`, plus Michelangelo aligned shape latent checkpoints).
  3. Ask me before creating a Conda environment, compiling `flash-attn`, or running `python download.py` to pull Michelangelo and MagicArticulate weights from Hugging Face.
  4. Wire a reproducible inference command (spatial or hierarchical sequence ordering) that takes a character or creature `.glb`/`.obj`, generates a `.txt` skeleton rig, and imports both mesh and armature into Blender via the provided Blender helper script.
  5. Confirm downstream skinning (Blender Automatic Weights, geodesic voxel bind, or pairing with Puppeteer/UniRig) and verify bone alignment, joint hierarchy, and `.glb`/`.fbx` export in Blender and our target game engine.
capabilities:
  - skeletal-rigging
  - animation-export
  - weather-precipitation
  - wind-simulation
  - character-realism
  - procedural-cities
  - living-cities
  - image-to-3d
search_terms:
  - character animation
  - skeletal rigging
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
  - Blender
threejs_integration: ready
related:
  - make-it-animatable
  - pages
  - pixal3d
  - sam-3d-objects
---

> Open-source project by **[Seed3D](https://github.com/Seed3D)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Traditional auto-rigging systems assume a fixed bone template (such as a 22-bone or 52-bone human skeleton), which instantly fails on non-humanoid game assets—winged creatures, crabs, mechs, multi-component props, or stylized monsters with tails and capes. **MagicArticulate** (CVPR 2025) reframes 3D skeleton generation as **autoregressive sequence modeling**, enabling a transformer to emit variable-length joint and bone hierarchies directly from 3D mesh shape latents.

Alongside its open inference weights, MagicArticulate introduced **Articulation-XL2.0**—a manually verified, deduplicated dataset of 48K+ rigged multi-component 3D models filtered from Objaverse-XL—and directly laid the foundation for **[Puppeteer (Seed3D)](/tools/puppeteer-3d/)**. For Directed Games engineers building custom local character-to-3D pipelines or training bespoke studio rigging models, MagicArticulate is both a practical skeleton generator and the canonical open-source reference architecture for arbitrary-topology rigging.

## Key Capabilities & Technical Architecture

- **Autoregressive Skeleton Transformer:** Treats skeletal trees as token sequences conditioned on 3D shape representations (via **Michelangelo** aligned shape latents), naturally adapting bone counts from simple 5-joint articulated props up to complex multi-limbed creatures.
- **Spatial & Hierarchical Sequence Ordering:** Supports two distinct skeleton tokenization strategies—spatial ordering and hierarchical parent-child ordering—letting pipeline engineers trade off geometric coverage vs. strict kinematic tree structure.
- **Articulation-XL2.0 Dataset & Data Tooling (`data_utils/`):** Releases cleaned NPZ training/testing splits (46.7K train / 2K test, with vertex normals, joints, bones, root indices, and sparse skinning weights), Pyrender visualization utilities, and dataset QA scripts (`update_npz_rm_issue_data.py`).
- **Blender GLB + Rig Bridge:** Includes an official Blender script for reading `.txt` rig outputs alongside `.obj`/`.glb` meshes so technical artists can inspect, tweak, and bind generated skeletons directly inside Blender.

## Integration & Implementation Playbook

1. **Create an Isolated Python 3.10 + CUDA 11.8 Environment:** Clone `Seed3D/MagicArticulate --recursive`, run `conda create -n magicarti python==3.10.13 -y`, install `torch==2.1.1+cu118`, `requirements.txt`, and `flash-attn==2.6.3 --no-build-isolation`.
2. **Fetch Updated Skeleton Weights & Michelangelo Encoder:** Run `python download.py` to fetch the Michelangelo `aligned_shape_latents` checkpoints and the updated `Seed3D/MagicArticulate` skeleton weights (make sure you grab the August 2025+ weights that fixed the earlier mesh-skeleton normalization alignment bug).
3. **Generate Skeletons for Characters & Creatures:**
   - Normalize input character/creature meshes (centered, upright, unit bounding box) exported from **[Hunyuan3D-2](/tools/hunyuan3d-2/)**, **[TRELLIS](/tools/trellis/)**, or **[Sculta](/tools/sculta/)**.
   - Run skeleton inference with hierarchical sequence ordering to preserve clean parent-child chains for game engines.
4. **Bind Skinning Weights & Export Game-Ready GLB/FBX:**
   - Load the mesh and predicted `.txt` skeleton into Blender using the repository's Blender import script.
   - Bind weights via Blender's Automatic Weights (quick pass for clean watertight meshes) or step up to **[Puppeteer (Seed3D)](/tools/puppeteer-3d/)** / **[UniRig](/tools/unirig/)** when you want end-to-end neural skinning weights too.
   - Export `.glb` or `.fbx` and optimize with **[glTF-Transform](/tools/gltf-transform/)** before loading into Three.js, Godot, Unity, or Unreal.

## Performance Budget, Trade-offs & Verification

- **Skeleton-Only Scope:** MagicArticulate's core inference release focuses on **skeleton generation** (joints and bone hierarchy) plus the Articulation-XL2.0 dataset. If you want learned neural skinning weights and video-guided animation out of the box from the same research team, use its direct successor **[Puppeteer (Seed3D)](/tools/puppeteer-3d/)**.
- **Workstation Compute & Environment Pinning:** Offline NVIDIA CUDA GPU workflow (12–16 GB+ VRAM recommended for Michelangelo + autoregressive transformer inference). Keep `torch==2.1.1+cu118` and `flash-attn==2.6.3` isolated in a dedicated Conda environment.
- **Verification Checklist:**
  - Visually overlay the generated skeleton on the mesh in Blender (or Pyrender) to verify zero mesh-skeleton offset and confirm symmetric left/right limb joint placement on bipedal characters.
  - Ensure the armature has a single clean root bone (pelvis/hips or ground root) before exporting to Godot `Skeleton3D`, Unity Humanoid/Generic Avatar, or Three.js `SkinnedMesh`.
  - If training custom rigging models on Articulation-XL2.0, always normalize per-vertex skinning weight rows to sum to `1.0` in your dataloader as noted upstream.

## Source & Licensing

- **GitHub Repository:** https://github.com/Seed3D/MagicArticulate
- **Project Page & Paper:** https://chaoyuesong.github.io/MagicArticulate/ · https://arxiv.org/abs/2502.12135
- **Weights & Dataset:** https://huggingface.co/Seed3D/MagicArticulate · https://huggingface.co/datasets/chaoyue7/Articulation-XL2.0
- **License:** Apache-2.0 (repository code; verify upstream Michelangelo checkpoint and Objaverse-XL / Articulation-XL2.0 dataset license terms before commercial redistribution).
