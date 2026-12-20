---
title: UniRig
tagline: SIGGRAPH 2025 autoregressive auto-rigging framework predicting skeletons and per-vertex skinning weights for humans, animals, and arbitrary 3D meshes.
kind: tool
category: rigging-animation
platforms:
  - universal
tags:
  - auto-rigging
  - rigging
  - skinning
  - skeletal-animation
  - 3d-characters
  - glb
  - python
  - ai-assets
license: MIT
repo_url: https://github.com/VAST-AI-Research/UniRig
demo_url: https://zjp-shadow.github.io/works/UniRig/
image_url: https://raw.githubusercontent.com/VAST-AI-Research/UniRig/main/assets/doc/unirig_teaser.png
install_cmd: git clone https://github.com/VAST-AI-Research/UniRig.git
author:
  github: VAST-AI-Research
  name: VAST AI Research (Tripo / Tsinghua)
  url: https://github.com/VAST-AI-Research
verify_note: Reviewed VAST-AI-Research/UniRig SIGGRAPH 2025 two-stage skeleton + skinning architecture, Hugging Face weights, and SkinTokens successor note.
agent_prompt: |
  You are helping a game developer set up UniRig (https://github.com/VAST-AI-Research/UniRig) to auto-rig 3D characters, creatures, or props for game engines like Three.js, Godot, Unity, or Unreal.
  1. Read the repository README and MIT LICENSE first; also inform the user about VAST-AI-Research's newer successor repository (`SkinTokens`) if they want to evaluate the latest unified autoregressive rigging release.
  2. Check local environment prerequisites (Python, PyTorch, CUDA GPU, Blender/FBX/GLB export utilities per the repo README) and Hugging Face model downloads (`VAST-AI/UniRig`).
  3. Ask the user what mesh categories they are rigging (biped humanoids, quadrupeds/dragons/creatures, or articulated props) and their target engine format (`.glb` with `SKIN` + `JOINTS_0`/`WEIGHTS_0` for Three.js/WebGPU, or `.fbx` for Blender/Unity/Unreal).
  4. Ask before creating Python/Conda environments, downloading model checkpoints, or modifying existing character asset scripts.
  5. Wire a two-stage pipeline—skeleton tree prediction followed by bone-point cross-attention skinning weight prediction—and add a verification/post-process step clamping max bone influences per vertex to 4 (the WebGL/Three.js GPU skinning limit) and renormalizing weights to sum to `1.0`.
  6. Verify by posing the rigged output mesh through extreme joint rotations (arms, knees, tail/wings) and confirming the exported `.glb` loads into Three.js `SkinnedMesh` without collapsed vertices or inverted bind matrices.
capabilities:
  - skeletal-rigging
  - animation-export
  - character-realism
  - image-to-3d
  - 3d-modeling
search_terms:
  - character animation
  - skeletal rigging
  - realistic characters
  - 3D avatars
  - AI 3D asset generation
  - GLB pipeline
  - auto rigging
  - rigging
  - skinning
  - skeletal animation
technology:
  - Python
  - Blender
threejs_integration: ready
related:
  - comfyui-unirig
  - make-it-animatable
  - meshgrip
  - magicarticulate
---

> Open-source project by **[VAST-AI-Research](https://github.com/VAST-AI-Research)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

AI 3D generators (like TRELLIS and Hunyuan3D-2) and kitbashed sculpts can produce awesome monsters, stylized robots, dragons, and props in minutes—but static statues aren't playable characters. Traditional auto-riggers (such as Mixamo) only understand standard T-pose humanoids, leaving quadrupeds, winged creatures, mechs, and multi-limbed bosses stuck behind hours of manual skeleton placement and weight painting in Blender.

**UniRig** (SIGGRAPH 2025, Tsinghua University & Tripo / VAST AI Research) breaks the humanoid-only barrier with a **unified autoregressive rigging model** that predicts topologically valid bone hierarchies and smooth per-vertex skinning weights for *any* 3D mesh category—humans, animals, dragons, fantasy creatures, and articulated objects alike. *(Note: the authors have also released a successor, [SkinTokens](https://github.com/VAST-AI-Research/SkinTokens), unifying skeleton and skinning into a single sequence; UniRig remains a clean, MIT-licensed benchmark pipeline.)*

## Key Capabilities & Technical Architecture

UniRig decomposes automatic rigging into two dedicated neural stages:

- **Stage 1 — Autoregressive Skeleton Prediction (`Skeleton Tree Tokenization`)**: A GPT-style transformer inspects the input 3D mesh geometry and autoregressively emits a topologically valid parent-child joint tree—naturally adapting bone counts and limb branching to bipeds, quadrupeds, wings, tails, or mechanical appendages without hardcoded templates.
- **Stage 2 — Skinning Weight & Attribute Prediction (`Bone-Point Cross Attention`)**: Given the predicted skeleton and mesh surface points, a cross-attention network computes smooth per-vertex skinning weights (with framework hooks for bone stiffness/secondary-motion attributes), avoiding the bleeding and rigid creases common to heat-diffusion auto-weighters.
- **Universal Asset Coverage**: Handles stylized, non-humanoid, and generative meshes that routinely fail template-based auto-riggers.

## Integration & Implementation Playbook

1. **Pre-Clean Input Meshes Before Rigging**:
   - Export characters in a neutral, unoccluded rest pose (A-pose or T-pose for bipeds; standing neutral for quadrupeds) so limbs don't fuse together during cross-attention skinning.
   - Decimate ultra-dense sculpts down to game-ready topology (5k–25k triangles) and weld duplicate vertices before running UniRig so skinning weights transfer cleanly and inference stays fast.
2. **Run Two-Stage Prediction Locally**: Clone `VAST-AI-Research/UniRig`, install dependencies per the README, fetch pretrained checkpoints from `VAST-AI/UniRig` on Hugging Face, and run skeleton prediction followed by skinning prediction on your `.glb`/`.obj`/`.fbx` asset.
3. **Sanitize Weights for Three.js / WebGPU GPU Skinning**:
   - WebGL and WebGPU `SkinnedMesh` shaders typically pack **4 bone influences per vertex** (`JOINTS_0` and `WEIGHTS_0`).
   - Before exporting the final `.glb` (in Blender or via a post-process script), limit vertex groups to max 4 influences, normalize weights so `sum(weights) == 1.0`, and verify total bone count fits comfortably inside hardware uniform limits (<64–128 bones for mobile WebGL).
4. **Retarget & Animate**: Bring the rigged character into Blender (or a procedural IK / keyframe retargeting script) to apply walk/run/attack clips, then run `glTF-Transform` (`resample()`, `meshopt()`) to pack compact animated `.glb` characters for Three.js.

## Performance Budget, Trade-offs & Verification

- **Offline GPU Pipeline**: Requires a CUDA GPU workstation to run neural inference; ships zero runtime overhead to your game client (players download only a standard rigged `.glb`).
- **Bone Naming & Retargeting Caveat**: Because UniRig generates topology-adaptive trees rather than a single fixed humanoid naming convention, retargeting off-the-shelf Mixamo/mocap clips requires a bone-mapping pass (automated or quick Blender retargeting) on custom skeletons.
- **Verification Checklist**:
  - Load the rigged `.glb` in Three.js with `THREE.SkeletonHelper(skinnedMesh)` to verify root bone hierarchy, bone scale (`[1, 1, 1]`), and clean joint placement inside limbs.
  - Pose shoulder, hip, knee, neck, and tail joints by ±45°–90° to verify zero weight bleeding across adjacent limbs (e.g., left thigh pulling right thigh vertices) and zero unskinned stray vertices stuck at the origin.
  - Confirm `JOINTS_0` / `WEIGHTS_0` normalization (`abs(w0 + w1 + w2 + w3 - 1.0) < 1e-4`) and verify skeletal frustum culling (`skinnedMesh.computeBoundingSphere()` or appropriate bounding box) works during animation.

## Source & Licensing

- **Repository**: [https://github.com/VAST-AI-Research/UniRig](https://github.com/VAST-AI-Research/UniRig)
- **Project Page**: [https://zjp-shadow.github.io/works/UniRig/](https://zjp-shadow.github.io/works/UniRig/)
- **License**: MIT — permissive for commercial games and indie rigging pipelines.
