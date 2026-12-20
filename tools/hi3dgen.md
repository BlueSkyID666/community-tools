---
title: Hi3DGen (Stable3DGen)
tagline: MIT-licensed normal-bridging 3D geometry generator adapted from TRELLIS with NVIDIA non-commercial deps removed for crisp, high-detail game sculpts.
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
  - normal-bridging
  - high-detail-mesh
  - open-weights
  - glb
  - python
  - commercial-safe
license: MIT
repo_url: https://github.com/Stable-X/Stable3DGen
demo_url: ""
image_url: https://raw.githubusercontent.com/Stable-X/Stable3DGen/main/assets/teaser.gif
install_cmd: git clone --recursive https://github.com/Stable-X/Stable3DGen.git && cd Stable3DGen && pip install -r requirements.txt
author:
  github: Stable-X
  name: Stable-X (Chongjie Ye et al.)
  url: https://github.com/Stable-X
verify_note: Reviewed Stable-X/Stable3DGen (Hi3DGen) normal-bridging architecture, removal of kaolin/nvdiffrast/flexicube deps, app.py workflow, and MIT license.
agent_prompt: |
  Set up Stable-X/Stable3DGen (Hi3DGen, https://github.com/Stable-X/Stable3DGen) locally for high-detail, commercially clean Image-to-3D geometry sculpting from concept art.

  1. Read the repository README and MIT LICENSE first—note that Stable3DGen specifically strips out `kaolin`, `nvdiffrast`, and `flexicube` dependencies from its TRELLIS lineage to keep the entire stack MIT-clean for commercial studio pipelines.
  2. Verify Python 3.10, PyTorch 2.4.0 matching your CUDA toolkit, `spconv-cu<ver>==2.3.6`, `xformers==0.0.27.post2`, and GPU VRAM (>= 12–16 GB recommended for smooth sparse-conv + normal-bridging inference).
  3. Ask before creating the `stablex` Conda environment or downloading multi-GB Hugging Face checkpoints (normal predictor + Hi3DGen geometry weights).
  4. Launch `python app.py` for interactive verification or build a clean headless Python script invoking the normal-bridging predictor (`StableNormal` / normal bridge) followed by Hi3DGen sparse-latent geometry decoding to `.glb`/`.obj`.
  5. Because Hi3DGen focuses on ultra-crisp untextured geometry (reliefs, cloth folds, armor details, facial structure), bake high-poly detail into tangent-space normal maps onto a decimated low-poly game cage via Blender or Hullyeah, compress with `glTF-Transform`, and verify silhouette, scale, and triangle budget in Three.js or Godot.
capabilities:
  - 3d-modeling
  - procedural-geometry
  - lighting-post-processing
  - reflections
  - hair-groom
  - character-realism
  - cloth-simulation
  - skeletal-rigging
search_terms:
  - 3D asset creation
  - parametric modeling
  - cinematic lighting
  - post-processing
  - realistic hair
  - character hair
  - realistic cloth
  - garment simulation
  - realistic characters
  - 3D avatars
technology:
  - Three.js
  - Godot
  - Unity
  - Unreal Engine
  - Python
threejs_integration: ready
related:
  - charactergen
  - unique3d
  - blockbench
  - direct3d-v3
---

> Open-source project by **[Stable-X](https://github.com/Stable-X)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Standard image-to-3D models feed raw RGB pixels directly into 3D shape decoders, which often confuses painted shadows, specular highlights, and texture noise for actual geometric bumps—yielding lumpy character faces and soft armor trim. **Hi3DGen (Stable3DGen)** introduces **Normal Bridging**: it first predicts a high-precision, lighting-invariant 2D surface normal map from your concept image, then generates 3D geometry conditioned on those normals via a sparse regularized latent diffusion model.

For Directed Games studios, Hi3DGen brings two standout advantages for **game characters, statues, weapons, and ornate props**:
1. **Sculpt-Grade Surface Relief**: Cloth creases, hair strands, belt buckles, and engraved armor reliefs stay dramatically sharper than RGB-conditioned generators, making raw exports ideal high-poly sources for normal-map baking onto low-poly game meshes.
2. **Commercially Clean MIT Stack**: Although adapted from **[TRELLIS](/tools/trellis/)**, the Stable-X authors deliberately removed `kaolin`, `nvdiffrast`, and `flexicube` dependencies so studios can embed or run the entire MIT codebase commercially without NVIDIA Research non-commercial library friction.

## Key Capabilities & Technical Architecture

- **Two-Stage Normal Bridging Pipeline**: Decouples visual appearance from shape by translating input RGB concept art into high-resolution surface normals before 3D synthesis, eliminating baked-shadow indentation artifacts and recovering fine geometric relief.
- **Regularized Sparse 3D Latent Diffusion**: Builds on structured sparse-voxel latents (`spconv` + `xformers`) tuned specifically for high-frequency geometric fidelity, sharp silhouette contours, and clean surface continuity.
- **Zero Non-Commercial NVIDIA Research Dependencies**: Replaces `kaolin`, `nvdiffrast`, and `flexicube` with permissively licensed equivalents so the entire repository and inference pipeline remain strictly MIT.
- **Local Gradio Studio (`app.py`)**: Ships with a ready-to-run interactive interface for previewing intermediate predicted normal maps alongside the reconstructed 3D mesh, making it easy for artists to spot and fix lighting ambiguity before baking.

## Integration & Implementation Playbook

1. **Install the Commercial-Clean CUDA Stack**: Clone recursively (`git clone --recursive https://github.com/Stable-X/Stable3DGen.git`), create a Python 3.10 Conda env, install `torch==2.4.0` + `torchvision==0.19.0` for your CUDA version, install `spconv-cu<ver>==2.3.6` and `xformers==0.0.27.post2`, then run `pip install -r requirements.txt`.
2. **Inspect the Normal Bridge Before Committing**: Launch `python app.py` and test a front-facing character bust, prop, or weapon concept. Verify the intermediate normal map captures crisp bevels and folds cleanly (soft diffuse studio concept art works far better than harsh rim-lit illustrations).
3. **Bake High-Poly Relief Into Game-Ready Low-Poly GLBs**:
   - Export the dense Hi3DGen sculpt (`.glb`/`.obj`) into Blender or **[Hullyeah](/tools/hullyeah/)**.
   - Retopologize or decimate to your runtime polygon target (e.g., 2k–8k tris for props, 12k–25k for characters) and **bake a tangent-space normal map** from the Hi3DGen high-poly sculpt onto the low-poly cage so you preserve every micro-relief at 60 FPS.
4. **Texture, Rig & Compress**: Paint PBR materials in Blender, **[Material Maker](/tools/material-maker/)**, or a dedicated texture synthesizer (such as **[TRELLIS.2](/tools/trellis-2/)** `example_texturing.py`), rig characters with **[UniRig](/tools/unirig/)**, and run **[glTF-Transform](/tools/gltf-transform/)** (`meshopt` + KTX2/WebP + `minY = 0` pivot) before importing into Three.js, Godot, Unity, or Unreal.

## Performance Budget, Trade-offs & Verification

- **VRAM & Runtime Scope**: Offline local CUDA workstation generator requiring roughly **12–16 GB+ VRAM** (Linux/Windows with matching `spconv` CUDA wheels). Zero browser/engine runtime overhead.
- **Geometry-First Focus**: Hi3DGen specializes in high-fidelity untextured geometry rather than end-to-end PBR texturing; treat it as an AI digital sculpting pass rather than a final one-click textured prop tool. Because outputs are dense sculpts, never drop raw exports straight into WebGL/WebGPU without decimation and normal-map baking.
- **Verification Checklist**:
  - Verify the intermediate normal prediction is free of inverted depth cues or false bumps from painted shadows.
  - Check raw mesh watertightness, manifold edges, and back-side silhouette balance before baking normal maps.
  - Confirm the final retopologized + baked `.glb` hits your triangle, draw-call, and compressed MB budget in Three.js or Blender.

## Source & Licensing

- **GitHub Repository**: [https://github.com/Stable-X/Stable3DGen](https://github.com/Stable-X/Stable3DGen)
- **Research Paper**: [Hi3DGen: High-fidelity 3D Geometry Generation from Images via Normal Bridging (arXiv:2503.22236)](https://arxiv.org/abs/2503.22236)
- **License**: **MIT** — explicitly cleaned of non-commercial NVIDIA Research libraries (`kaolin`, `nvdiffrast`, `flexicube`) for friction-free commercial game studio adoption.
