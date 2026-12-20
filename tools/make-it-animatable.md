---
title: Make-It-Animatable (MIA)
tagline: CVPR 2025 Highlight MIT-licensed humanoid auto-rigging framework predicting Mixamo skeletons, skinning weights, and rest poses in under one second.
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
  - skinning-weights
  - humanoid-character
  - mixamo
  - fbx
  - glb
  - blender
  - python
license: MIT
repo_url: https://github.com/jasongzy/Make-It-Animatable
demo_url: https://jasongzy.github.io/Make-It-Animatable/
image_url: https://raw.githubusercontent.com/jasongzy/Make-It-Animatable/main/assets/teaser.jpg
install_cmd: git clone https://github.com/jasongzy/Make-It-Animatable --recursive --single-branch && cd Make-It-Animatable && pip install -r requirements.txt
author:
  github: jasongzy
  name: Zhiyang Guo et al. (jasongzy)
  url: https://github.com/jasongzy
verify_note: Reviewed jasongzy/Make-It-Animatable (CVPR 2025 Highlight, MIT) v1/v2 Hunyuan3D-2.1 ShapeVAE backbone, Mixamo bone/skinning/pose prediction, and FBX/GLB export.
agent_prompt: |
  Integrate Make-It-Animatable (jasongzy/Make-It-Animatable, MIA) into our local character-to-3D game pipeline for fast, automated humanoid rigging, skinning-weight prediction, and Mixamo-compatible pose canonicalization.

  Repository: https://github.com/jasongzy/Make-It-Animatable
  Weights: https://huggingface.co/jasongzy/Make-It-Animatable

  1. Read the repository README (including the `v2` branch notes using the Hunyuan3D 2.1 ShapeVAE backbone) and MIT LICENSE first. Verify our Python 3.11, PyTorch, CUDA, and Blender (`bpy`) / `FBX2glTF` environment requirements.
  2. Ask me before creating a Conda environment (`python=3.11`), downloading pretrained MIA weights or Mixamo skeleton templates from Hugging Face (`hf download jasongzy/Make-It-Animatable`), or fetching `FBX2glTF`.
  3. Confirm whether we should run MIA v1 (`app.py`, supports mesh and 3DGS inputs) or MIA v2 (`v2` branch, `app_v2.py`, higher capacity mesh-only backbone with improved skinning post-processing and global-transform restoration).
  4. Wire a reproducible local batch or Gradio rigging workflow that ingests unrigged character `.glb`/`.obj` meshes (even in non-standard stylized proportions or non-T-poses), predicts Mixamo joints, ortho6d pose-to-rest transforms, and linear blend skinning weights, and exports cleanly to `.fbx` and `.glb`.
  5. Verify the exported rigged character by playing a Mixamo walk/idle clip in Blender or Three.js, checking shoulder/hip deformation, joint orientation, root transform, and max bone influences per vertex (<= 4 for WebGL/WebGPU).
capabilities:
  - skeletal-rigging
  - animation-export
  - weather-precipitation
  - wind-simulation
  - character-realism
  - image-to-3d
  - 3d-modeling
search_terms:
  - character animation
  - skeletal rigging
  - realistic weather
  - dynamic weather
  - realistic characters
  - 3D avatars
  - AI 3D asset generation
  - GLB pipeline
  - auto rigging
  - skinning weights
technology:
  - Three.js
  - Godot
  - Unity
  - Unreal Engine
  - Python
  - Blender
threejs_integration: ready
related:
  - magicarticulate
  - instantmesh
  - bonedry
  - comfyui-unirig
---

> Open-source project by **[jasongzy](https://github.com/jasongzy)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Rigging is historically the hardest wall in an automated character-to-3D pipeline: AI mesh generators frequently output stylized chibi proportions, asymmetrical action stances, thick armor silhouettes, or non-T-pose limbs that break template auto-riggers. **Make-It-Animatable (MIA)** (CVPR 2025 Highlight) turns arbitrary humanoid 3D characters into **animation-ready, Mixamo-compatible rigged assets in roughly one second**—predicting blend skinning weights, bone joint locations, and pose-to-rest transformations directly from 3D surface geometry.

Because MIA targets the standard **Mixamo humanoid skeleton** and includes training augmentation from 3DBiCar/RaBit stylized characters with unusual head-to-body ratios, Directed Games developers can take a raw character mesh from **[Hunyuan3D-2](/tools/hunyuan3d-2/)**, **[TRELLIS](/tools/trellis/)**, or **[Direct3D-V3](/tools/direct3d-v3/)**, rig it automatically under an MIT license, and immediately retarget thousands of locomotion, combat, and emote clips in Three.js, Godot, Unity, or Unreal. For visual graph users, MIA is also directly available inside **[ComfyUI-UniRig](/tools/comfyui-unirig/)**.

## Key Capabilities & Technical Architecture

- **Sub-Second Feed-Forward Rigging:** Replaces slow per-character optimization with fast neural inference across three dedicated predictors—**joint/bone localization**, **per-vertex linear blend skinning (LBS) weights**, and **pose-to-rest transformation** (using continuous `ortho6d` rotations plus joint positions rather than dual quaternions).
- **Handles Non-T-Pose & Stylized Proportions:** Predicts the canonical rest pose even when input AI-generated characters arrive in subtle A-poses or dynamic hero stances, and generalizes across non-standard head/limb ratios thanks to Mixamo + 3DBiCar training diversity.
- **MIA v1 vs. MIA v2 (`v2` Branch):**
  - *v1 (`main`, `app.py`):* Built on `3DShape2VecSet` point-cloud/shape latents, supporting both triangle meshes and 3D Gaussian Splatting (3DGS) avatars.
  - *v2 (`v2` branch, `app_v2.py`):* Upgraded to the **Hunyuan3D 2.1 ShapeVAE backbone** (mesh-only) with larger capacity, upgraded joint/skinning/pose architectures, improved skinning-weight post-processing, tighter Blender integration, and automatic global-transform restoration.
- **Direct Mixamo Motion Retargeting & Export:** Ships with Blender `bpy` utilities and `FBX2glTF` hooks to preview motion clips immediately and export game-ready `.fbx` and `.glb` rigged skeletons.

## Integration & Implementation Playbook

1. **Choose v1 vs. v2 and Provision Python 3.11 + CUDA:** Clone `jasongzy/Make-It-Animatable --recursive --single-branch` (or check out the `v2` branch for higher-fidelity mesh-only character rigging), create a Python 3.11 Conda/venv environment, and run `pip install -r requirements.txt`.
2. **Download Pretrained Checkpoints & Templates:** Authenticate with Hugging Face CLI (`hf download jasongzy/Make-It-Animatable --include 'output/best/new/**' --local-dir .` and the `jasongzy/Mixamo` bone/animation template subset) and place `FBX2glTF` in `util/` if converting FBX outputs to glTF/GLB.
3. **Prepare Input Character Meshes:**
   - Decimate raw 100k+ triangle diffusion meshes down to a clean real-time character budget (e.g., 10k–35k triangles) via Blender or **[Hullyeah](/tools/hullyeah/)** *before* rigging so skinning evaluation and runtime GPU vertex skinning stay crisp and fast.
   - Ensure the character is upright, facing forward, and free of floating ground pedestals or detached props.
4. **Run Inference & Condition for Game Engines:**
   - Launch `python app.py` (or `python app_v2.py` on `v2`) to inspect predictions interactively or wrap the inference pipeline for batch CLI runs.
   - Export rigged `.fbx` (for Unity/Unreal/Godot) or `.glb` (for Three.js/WebGPU). Run **[glTF-Transform](/tools/gltf-transform/)** (`prune`, `meshopt`, texture compression) and verify that `JOINTS_0` / `WEIGHTS_0` are normalized and capped at **4 bone influences per vertex** for single-pass WebGL/WebGPU skinning shaders.

## Performance Budget, Trade-offs & Verification

- **Inference Speed & Hardware:** Feed-forward GPU inference completes in roughly **~1 second per character** on a modern NVIDIA CUDA GPU (8–16 GB VRAM depending on v1 vs. v2 backbone). Training from scratch targets high-VRAM GPUs (A100 80 GB defaults in `train.sh`), though inference is lightweight for local dev workstations.
- **Humanoid Specialization Trade-off:** MIA is purposefully specialized for **humanoid/biped Mixamo rigs**—it excels on humanoids, mascots, knights, and stylized bipeds, but for quadrupeds, multi-limbed creatures, dragons, or articulated mechanical props, pair it with **[UniRig](/tools/unirig/)** or **[Puppeteer (Seed3D)](/tools/puppeteer-3d/)**.
- **Verification Checklist:**
  - Test extreme joint bends (arms raised 150°, deep squat, torso twist) using Mixamo clips in Blender or **[Directed GLB & glTF 3D Viewer](/viewer/)** to catch armpit/crotch weight bleeding or inverted shoulder twists.
  - Confirm global scale (1 unit = 1 meter), ground-plane foot contact (`minY = 0`), and root bone hierarchy before connecting to Three.js `AnimationMixer` or Godot `AnimationTree`.
  - Check finger/hand deformation if your mesh has fused mitten hands—re-weight or simplify finger bones for low-poly stylized characters.

## Source & Licensing

- **GitHub Repository:** https://github.com/jasongzy/Make-It-Animatable
- **Project Page & Paper:** https://jasongzy.github.io/Make-It-Animatable/ · https://arxiv.org/abs/2411.18197
- **Demo & Weights:** https://huggingface.co/spaces/jasongzy/Make-It-Animatable · https://huggingface.co/jasongzy/Make-It-Animatable
- **License:** MIT (code); note that Mixamo reference animations/datasets downloaded separately are subject to Adobe Mixamo / dataset terms, and the `v2` branch builds upon the Hunyuan3D 2.1 ShapeVAE backbone—verify upstream backbone license terms when choosing `v2` vs. `v1`.
