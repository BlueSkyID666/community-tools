---
title: CharacterGen
tagline: SIGGRAPH '24 Apache-2.0 pipeline turning any action-posed single character image into canonical A-pose multi-views and a rig-ready 3D character mesh.
kind: tool
category: modeling-cad
platforms:
  - universal
  - threejs
  - godot
  - unity
  - unreal
tags:
  - character-generation
  - pose-canonicalization
  - a-pose
  - image-to-3d
  - anime-characters
  - open-weights
  - python
  - vrm
license: Apache-2.0
repo_url: https://github.com/zjp-shadow/CharacterGen
demo_url: https://charactergen.github.io/
image_url: https://raw.githubusercontent.com/zjp-shadow/CharacterGen/main/materials/teaser.png
install_cmd: git clone https://github.com/zjp-shadow/CharacterGen.git && cd CharacterGen && pip install -r requirements.txt
author:
  github: zjp-shadow
  name: Hao Peng, Jia-Peng Zhang et al. (SIGGRAPH '24)
  url: https://github.com/zjp-shadow
verify_note: Reviewed zjp-shadow/CharacterGen SIGGRAPH '24 2D pose-canonicalization + 3D reconstruction stages, webui.py, VRM render scripts, and Apache-2.0 license.
agent_prompt: |
  Set up zjp-shadow/CharacterGen (https://github.com/zjp-shadow/CharacterGen) locally to convert dynamic single-image character illustrations into canonical A-pose 3D game character meshes ready for skeletal rigging.

  1. Read the repository README and Apache-2.0 LICENSE first. Verify Python 3.9, PyTorch matching your CUDA toolkit, and an NVIDIA GPU with >= 12–16 GB VRAM.
  2. Ask before creating a Python 3.9 virtual environment or downloading the multi-GB `zjpshadow/CharacterGen` Hugging Face weights (`2D_Stage/*` and `3D_Stage/*`).
  3. Run the two-stage pipeline cleanly (`python webui.py` or a headless wrapper calling `2D_Stage` pose-canonicalizing multi-view diffusion followed by `3D_Stage` sparse-view TripoSR-derived reconstruction) to export the canonical A-pose mesh and back-projected texture.
  4. Convert the exported character mesh to `.glb`, normalize height to real-world meters (~1.65–1.80 m) with feet grounded at `minY = 0` facing `+Z`, and clean up hair/limb topology in Blender before sending it straight into `UniRig` for automatic skeleton and skinning weights.
  5. Verify canonical A-pose symmetry (arms clear of torso, legs separated for clean skinning), back-view garment consistency, texture resolution, and triangle budget via `glTF-Transform` and Three.js / `three-vrm`.
capabilities:
  - 3d-modeling
  - procedural-geometry
  - lighting-post-processing
  - reflections
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
search_terms:
  - 3D asset creation
  - parametric modeling
  - cinematic lighting
  - post-processing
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
threejs_integration: ready
related:
  - blockbench
  - direct3d-v3
  - hi3dgen
  - hunyuan3d-2
---

> Open-source project by **[zjp-shadow](https://github.com/zjp-shadow)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Most general Image-to-3D generators faithfully reconstruct whatever dynamic pose appears in your concept art—crossed arms, twisted torsos, or lunging legs—which makes the resulting mesh nearly impossible to rig or animate without hours of manual re-posing. **CharacterGen** (SIGGRAPH '24 / ACM TOG, from the same research group behind **[UniRig](/tools/unirig/)**) solves this directly through **multi-view pose canonicalization**: feed it a single stylized or anime character illustration in *any* dynamic action pose, and it synthesizes consistent front/side/back views in a clean **canonical A-pose** before reconstructing the 3D character mesh and textures.

For Directed Games teams building RPGs, action roguelites, visual-novel 3D cast rosters, or VRM avatars, CharacterGen removes the single biggest blocker between 2D character concept art and playable animated characters. Because the output lands in a clean A-pose with separated arms and legs, you can pipe the resulting `.glb` straight into **[UniRig](/tools/unirig/)** for automatic skeletal rigging and load it directly in Three.js, **[three-vrm](/tools/three-vrm/)**, Godot, Unity, or Unreal.

## Key Capabilities & Technical Architecture

- **Stage 1 — Pose-Canonicalizing Multi-View Diffusion (`2D_Stage`)**: Adapts an image-conditioned multi-view diffusion transformer (built on Tune-A-Video attention mechanics) to simultaneously normalize arbitrary input character poses into a canonical A-pose and hallucinate consistent orthographic side and rear views.
- **Stage 2 — Efficient 3D Character Reconstruction (`3D_Stage`)**: Reconstructs clean 3D character geometry and multi-view back-projected textures from the canonicalized views using a TripoSR-derived feedforward reconstruction backbone, avoiding slow per-character SDS optimization.
- **Modular Stage Execution**: Allows running `2D_Stage` and `3D_Stage` independently so artists can inspect, touch up, or repaint the generated A-pose turnaround sheets in 2D before committing to 3D mesh extraction—or even feed the canonicalized A-pose views into newer 3D generators like **[TRELLIS.2](/tools/trellis-2/)** or **[TripoSG](/tools/triposg/)**.
- **Bundled VRM & Blender Rendering Tooling**: Includes dataset/pipeline rendering utilities built on **Blender VRM Add-on** and **[three-vrm](/tools/three-vrm/)** for teams building custom anime/stylized character fine-tuning pipelines.

## Integration & Implementation Playbook

1. **Provision Python 3.9 CUDA Environment**: Clone `zjp-shadow/CharacterGen`, create a `python=3.9` Conda/venv environment, install PyTorch matching your CUDA runtime, and run `pip install -r requirements.txt`. Pre-fetch weights cleanly with `huggingface-cli download --resume-download zjpshadow/CharacterGen --include 2D_Stage/* --local-dir .` and `--include 3D_Stage/*`.
2. **Generate Canonical A-Pose Turnarounds & Mesh**:
   - Launch `python webui.py` for end-to-end interactive runs, or run `cd 2D_Stage && python webui.py` first to verify/edit the canonicalized 4-view A-pose turnaround before running `3D_Stage`.
   - Pro tip for higher geometric sharpness: pair CharacterGen's `2D_Stage` A-pose front view with a newer high-res geometry model (**[TRELLIS.2](/tools/trellis-2/)** or **[TripoSG](/tools/triposg/)**) when you need modern PBR detail on top of CharacterGen's pose normalization.
3. **Convert to Rig-Ready `.glb` & Auto-Rig**:
   - Import the exported `.obj`/`.glb` into Blender to check arm/leg separation, remove stray floaters, set character height to real-world meters (`minY = 0`, facing `+Z`), and decimate to 12k–25k triangles.
   - Pass the clean A-pose `.glb` into **[UniRig](/tools/unirig/)** for automatic humanoid skeleton generation and skinning weights, then compress with **[glTF-Transform](/tools/gltf-transform/)** (`meshopt`, WebP/KTX2 textures).
4. **Deploy to Engine**: Load the rigged `.glb` into Three.js (`GLTFLoader` + `AnimationMixer`), **[three-vrm](/tools/three-vrm/)**, Godot `CharacterBody3D`, Unity Humanoid Avatar, or Unreal Skeleton Retargeter.

## Performance Budget, Trade-offs & Verification

- **Hardware & Domain Scope**: Offline GPU workstation tool requiring roughly **12–16 GB VRAM** (CUDA). Trained heavily on stylized/anime VRM character proportions—it excels on stylized, cel-shaded, and anime heroes, while hyper-photorealistic human scans or bulky non-humanoid monsters may require manual silhouette cleanup.
- **Topology & Material Caveats**: Stage 2 outputs baked RGB textures (no separated metallic/roughness PBR maps) and uniform marching-cubes triangulation rather than animation-ready quad edge loops around facial features or elbows. Use Blender quad remeshing if close-up facial expressions are required.
- **Verification Checklist**:
  - Confirm Stage 1 outputs a symmetric, non-self-intersecting A-pose with clear gaps between arms/torso and legs.
  - Inspect rear hair, capes, and shoes for hallucination artifacts before rigging.
  - Verify final `.glb` height (~1.7 m), ground pivot (`minY = 0`), triangle budget, single draw call, and clean joint deformation after **[UniRig](/tools/unirig/)** skinning.

## Source & Licensing

- **GitHub Repository**: [https://github.com/zjp-shadow/CharacterGen](https://github.com/zjp-shadow/CharacterGen)
- **Project Page**: [https://charactergen.github.io/](https://charactergen.github.io/)
- **Model Weights**: [https://huggingface.co/zjpshadow/CharacterGen](https://huggingface.co/zjpshadow/CharacterGen)
- **License**: **Apache-2.0** — permissive commercial license for studio character pipelines and derivative tooling.
