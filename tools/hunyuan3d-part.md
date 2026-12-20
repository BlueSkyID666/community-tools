---
title: Hunyuan3D-Part
tagline: Native 3D part segmentation (P3-SAM) and part synthesis (X-Part) decomposing holistic character and prop meshes into editable sub-parts.
kind: tool
category: mesh-processing
platforms:
  - universal
  - threejs
  - godot
  - unity
  - unreal
tags:
  - part-segmentation
  - mesh-decomposition
  - 3d-generation
  - character-pipeline
  - p3-sam
  - x-part
  - glb
  - python
license: ""
repo_url: https://github.com/Tencent-Hunyuan/Hunyuan3D-Part
demo_url: ""
image_url: https://raw.githubusercontent.com/Tencent-Hunyuan/Hunyuan3D-Part/main/P3-SAM/images/teaser.jpg
install_cmd: git clone https://github.com/Tencent-Hunyuan/Hunyuan3D-Part.git && cd Hunyuan3D-Part
author:
  github: Tencent-Hunyuan
  name: Tencent Hunyuan
  url: https://github.com/Tencent-Hunyuan
verify_note: Reviewed Tencent-Hunyuan/Hunyuan3D-Part P3-SAM + X-Part architecture, Hugging Face weights, and Tencent Hunyuan 3D-Part Community License territorial terms.
agent_prompt: |
  Integrate Hunyuan3D-Part (Tencent-Hunyuan/Hunyuan3D-Part) into our local character-to-3D game asset pipeline for decomposing holistic AI-generated or scanned character meshes into clean, editable 3D sub-parts.

  Repository: https://github.com/Tencent-Hunyuan/Hunyuan3D-Part
  Weights: https://huggingface.co/tencent/Hunyuan3D-Part

  1. Read the root README, `P3-SAM/README.md`, `XPart/README.md`, and the `LICENSE` file FIRST. Flag the Tencent Hunyuan 3D-Part Community License Agreement explicitly (including its territorial exclusion of the EU, UK, and South Korea, plus commercial/MAU and acceptable-use clauses) before adopting it for any shipping game.
  2. Inspect our local Python, PyTorch, and NVIDIA CUDA versions against the separate `P3-SAM` and `XPart` environment requirements.
  3. Ask me before creating virtual environments, compiling CUDA/point-cloud extensions, or downloading multi-GB Hugging Face weights (`tencent/Hunyuan3D-Part`).
  4. Wire a two-stage CLI pipeline: run P3-SAM to produce native 3D part masks and bounding boxes on a holistic character mesh (e.g., from Hunyuan3D-2 or TRELLIS), then run X-Part (light release) to synthesize complete, non-intersecting sub-part meshes (helmet, pauldrons, cloak, torso, weapon).
  5. Export separated parts as named nodes inside a clean `.glb` or `.fbx`, then optimize UV atlases, triangle budgets, and scale via Blender or `glTF-Transform` and verify part alignment and watertightness before rigging.
capabilities:
  - mesh-processing
  - webgpu-optimization
  - hair-groom
  - character-realism
  - cloth-simulation
  - skeletal-rigging
  - procedural-cities
  - living-cities
search_terms:
  - mesh repair
  - LOD decimation
  - realistic hair
  - character hair
  - realistic cloth
  - garment simulation
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
technology:
  - Three.js
  - Godot
  - Unity
  - Unreal Engine
  - Python
threejs_integration: ready
related:
  - rtxmg
  - three-vrm
  - meshshears
  - partcrafter
---

> Open-source project by **[Tencent-Hunyuan](https://github.com/Tencent-Hunyuan)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Single-pass image-to-3D generators produce impressive silhouettes, but they fuse everything into one monolithic triangle soup—armor plates welded to robes, hair melted into shoulders, and weapons fused to hands. That makes material assignment, modular character customization, clean UV unwrapping, and rigid-vs-soft rigging painful. **Hunyuan3D-Part** solves this structural bottleneck in character-to-3D pipelines by pairing **P3-SAM** (native 3D part segmentation) with **X-Part** (structure-coherent part completion).

Instead of merely slicing triangles along noisy boundaries—which leaves gaping holes behind overlapping pauldrons or belts—Hunyuan3D-Part detects semantic part regions and bounding boxes, then generates complete, geometrically coherent 3D parts. For Directed Games creators building browser-first Three.js/WebGPU or Godot/Unity/Unreal characters, clean part separation unlocks swappable equipment slots, per-part PBR materials (metallic armor vs. matte cloth), tighter collision hulls, and cleaner skinning weights downstream.

## Key Capabilities & Technical Architecture

- **P3-SAM (Native 3D Point-Promptable Part Segmentation):** Inspired by Segment Anything (SAM) but operating natively in 3D, P3-SAM combines a 3D feature extractor, multi-granularity segmentation heads, an IoU predictor, and an automatic mask-selection/merging algorithm. Trained on nearly 3.7 million segmented 3D models, it handles arbitrary input meshes—scanned, artist-modeled, or AI-generated—and supports both fully automatic decomposition and interactive point prompts.
- **X-Part (High-Fidelity Structure-Coherent Shape Decomposition):** Consumes the holistic mesh along with P3-SAM's semantic features, part masks, and 3D bounding boxes to synthesize complete individual part geometries that fit together cleanly without hollow back-faces. Note that the public repository ships the **light release of X-Part** (optimized for scanned or AI-generated meshes such as **[Hunyuan3D-2](/tools/hunyuan3d-2/)** V2.5/V3.0 outputs), while the full studio variant is hosted on Hunyuan3D-Studio.
- **Clean Handoff to Retopology & Rigging:** Separated sub-meshes can be decimated independently according to visual importance (higher density on faces and armor trim, aggressive simplification on pouches or undersides) before being recombined into a multi-primitive `.glb` for **[Make-It-Animatable](/tools/make-it-animatable/)** or **[UniRig](/tools/unirig/)**.

## Integration & Implementation Playbook

1. **Audit License Eligibility Before Setup:** Open the repository `LICENSE` file and confirm your team's territory and commercial scope comply with the Tencent Hunyuan 3D-Part Community License Agreement before installing weights or generating production game assets.
2. **Isolate Environments for P3-SAM and X-Part:** Clone `Tencent-Hunyuan/Hunyuan3D-Part`, inspect `P3-SAM/` and `XPart/` requirements separately, and provision a dedicated Linux CUDA Conda/venv environment so custom 3D point-cloud and mesh kernels do not collide with other generators.
3. **Run the Two-Stage Character Decomposition Pass:**
   - Feed a clean, upright character mesh (`.glb` or `.obj`) from **[Hunyuan3D-2](/tools/hunyuan3d-2/)**, **[Direct3D-V3](/tools/direct3d-v3/)**, or **[TRELLIS](/tools/trellis/)** into **P3-SAM** to extract semantic part masks and bounding boxes.
   - Pass the holistic mesh plus P3-SAM detections into **X-Part** to reconstruct complete, watertight part meshes.
4. **Condition & Package Modular Character Parts for Game Engines:**
   - Import the decomposed part meshes into Blender (or process via **[Hullyeah](/tools/hullyeah/)**), assign distinct material slots per part (skin, armor, leather, weapon), and bake high-to-low normal maps if needed.
   - Keep rigid attachments (helmets, weapons, shields) as separate child nodes that socket onto bones at runtime, while merging deforming body/clothing parts cleanly before auto-rigging.
   - Run **[glTF-Transform](/tools/gltf-transform/)** (`prune`, `dedup`, `meshopt` or `draco`, KTX2 texture compression) to produce a compact `.glb` for Three.js, Godot, Unity, or Unreal.

## Performance Budget, Trade-offs & Verification

- **Workstation Compute & VRAM:** Both P3-SAM and X-Part are offline Python + PyTorch + NVIDIA CUDA pipeline tools—never runtime game dependencies. Expect high-VRAM GPU requirements (16–24 GB+ recommended for smooth X-Part inference on dense character sculpts) and multi-GB weight downloads from `tencent/Hunyuan3D-Part`.
- **Light-Version Scope & Input Sensitivity:** P3-SAM accepts any valid mesh, whereas X-Part's open light release is tuned primarily for watertight scanned or AI-generated holistic meshes; non-manifold CAD assemblies or thin single-sided cloth cards should be remeshed/solidified first.
- **Verification Checklist:**
  - Inspect hidden contact zones (neck-to-collar, shoulder-to-pauldron, hand-to-hilt) in Blender or **[Directed GLB & glTF 3D Viewer](/viewer/)** to verify generated parts are watertight and properly seated without z-fighting.
  - Check total draw-call count after part separation—merge static parts that share a PBR texture atlas so modular characters do not explode browser WebGL/WebGPU draw calls.
  - Validate that every separated sub-mesh shares a consistent world origin, forward axis, and meter scale prior to rigging.

## Source & Licensing

- **GitHub Repository:** https://github.com/Tencent-Hunyuan/Hunyuan3D-Part
- **Weights & Demo Space:** https://huggingface.co/tencent/Hunyuan3D-Part · https://huggingface.co/spaces/tencent/Hunyuan3D-Part
- **Research Papers:** P3-SAM (https://arxiv.org/abs/2509.06784) · X-Part (https://arxiv.org/abs/2509.08643)
- **License:** **Unspecified SPDX (`license: ""`) — Tencent Hunyuan 3D-Part Community License Agreement.** The upstream `LICENSE` file (dated September 23, 2025) imposes custom Tencent community terms, an Acceptable Use Policy, and an explicit territorial restriction stating the agreement **does not apply in the European Union, United Kingdom, and South Korea**. Review the exact upstream `LICENSE` text with legal/production stakeholders before commercial use or redistribution.
