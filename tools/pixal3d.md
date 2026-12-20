---
title: Pixal3D
tagline: MIT-licensed SIGGRAPH 2026 pixel-aligned single- and multi-view 3D generator built on TRELLIS.2, producing detailed geometry and PBR textures locally.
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
  - multi-view-3d
  - pbr-textures
  - trellis
  - comfyui
  - glb
  - open-weights
license: MIT
repo_url: https://github.com/TencentARC/Pixal3D
demo_url: https://ldyang694.github.io/projects/pixal3d/
image_url: https://raw.githubusercontent.com/TencentARC/Pixal3D/master/assets/teaser.png
install_cmd: git clone https://github.com/TencentARC/Pixal3D.git && cd Pixal3D && pip install -r requirements.txt
author:
  github: TencentARC
  name: Tencent ARC Lab (Dong-Yang Li et al.)
  url: https://github.com/TencentARC
agent_prompt: |
  Set up Pixal3D (TencentARC/Pixal3D) locally alongside this game repository (or via Directed's ComfyUI 3D AI Modelling Workflows) to generate pixel-aligned textured 3D GLB assets from single or multi-view concept art.

  Repository: https://github.com/TencentARC/Pixal3D
  Hugging Face Weights: https://huggingface.co/TencentARC/Pixal3D

  1. Read the repository README and MIT LICENSE first. Confirm whether we want the standalone Python/TRELLIS.2 checkout or Directed's ComfyUI multi-view pipeline (https://directedgames.com/tools/agentic-3d-modelling-workflows/).
  2. Ask me before installing CUDA dependencies (`natten`, `utils3d`, TRELLIS.2 base environment) or downloading multi-GB Hugging Face checkpoints.
  3. Generate a test asset from evenly lit, near-orthographic turnaround views (front/back/left/right at matched scale) so back-projection aligns cleanly without silhouette drift.
  4. Finish the output mesh with Hullyeah or glTF-Transform (decimation, quad retopo, PBR texture compression) and inspect the final `.glb` in Directed's GLB Viewer.
verify_note: Reviewed TencentARC/Pixal3D (MIT, SIGGRAPH 2026) and integration in Directed Games 3D AI Modelling Workflows.
capabilities:
  - 3d-modeling
  - procedural-geometry
  - weather-precipitation
  - wind-simulation
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
search_terms:
  - 3D asset creation
  - parametric modeling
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
  - ComfyUI
threejs_integration: ready
related:
  - sam-3d-objects
  - blockbench
  - charactergen
  - direct3d-v3
---

> Open-source project by **[TencentARC](https://github.com/TencentARC)** (Dong-Yang Li et al., SIGGRAPH 2026). Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Generic image-to-3D diffusion models inject image context loosely via cross-attention, which frequently causes generated 3D props and characters to drift away from the concept art's exact proportions and surface details. **Pixal3D** (`TencentARC/Pixal3D`) fixes this by explicitly **back-projecting 2D pixel features into 3D space**, establishing direct pixel-to-3D correspondence for near-reconstruction-level geometry and PBR textures.

Pixal3D is a core pillar of Directed Games' own **[3D AI Modelling Workflows](/tools/agentic-3d-modelling-workflows/)** and **[Directed Workbench](/tools/workbench/)** multi-view pipeline—fully **MIT-licensed** with single-view inference, multi-view inference, training code, and an upgraded `main` branch running on the **TRELLIS.2** backbone.

## Key Capabilities & Technical Architecture

- **Explicit Pixel-to-3D Back-Projection:** Lifts 2D image features directly onto 3D geometry coordinates instead of relying purely on global attention, preserving crisp silhouettes, emblems, and fine texture alignment.
- **Single-View & Multi-View Inference:** Supports quick single-image generation as well as multi-view turnaround generation (front, back, left, right—and optional top/bottom views) so unseen sides stay faithful instead of hallucinated.
- **TRELLIS.2 Backbone (`main` branch) + Paper Reproduction (`paper` branch):** The active `main` branch upgrades the backbone to `TRELLIS.2` for stronger geometry and PBR material quality, while preserving the original SIGGRAPH 2026 `Direct3D-S2` implementation on the `paper` branch.
- **First-Class ComfyUI & Workbench Fit:** Available as core nodes in ComfyUI 0.46+ and wired directly into Directed's `comfy-ui-model-workflows` one-command `make_asset.py` + Blender cleanup pipeline.

## Integration & Implementation Playbook

1. **Choose Standalone Python or ComfyUI:**
   - *Standalone:* Set up the `TRELLIS.2` base environment per `TencentARC/Pixal3D`, then install `requirements.txt`, `natten==0.21.0`, and `utils3d`, or try the Hugging Face Space first (`https://huggingface.co/spaces/TencentARC/Pixal3D`).
   - *Directed Pipeline:* Use **[3D AI Modelling Workflows](/tools/agentic-3d-modelling-workflows/)** on ComfyUI 0.46+ for an end-to-end multi-view turnaround → Pixal3D → Blender cleanup/quad-remesh → `.glb` export workflow.
2. **Prepare Disciplined Turnaround Views:** For multi-view generation, supply evenly lit, near-orthographic views 90° apart at eye level with matched subject height and no harsh cast shadows—or generate a consistent 4-view turnaround first.
3. **Condition for Three.js / WebGPU Games:** Raw neural 3D exports often exceed 100k–500k triangles. Decimate or quad-remesh and bake PBR maps via **[Hullyeah](/tools/hullyeah/)** (or Blender finish pass), compress textures and geometry with **[glTF-Transform](/tools/gltf-transform/)**, and separate clothes/props if needed with **[MeshShears](/tools/meshshears/)**.
4. **Inspect & Rig:** Validate the exported `.glb` in **[Directed GLB & glTF 3D Viewer](/viewer/)**, and auto-rig characters with **[UniRig](/tools/unirig/)** or **[BoneDry](/tools/bonedry/)**.

## Performance Budget, Trade-offs & Verification

- **VRAM & Hardware:** Runs locally as an offline GPU asset-generation pipeline (measured around ~12–13 GB peak VRAM on an RTX 4090 inside Directed's ComfyUI multi-view workflow).
- **Hard-Surface vs. Organic Assets:** Pixal3D shines on organic characters, creatures, stylized props, and detailed sculptural assets; for strictly exact mechanical CAD parts or architectural kits, pair it with **[Sculta](/tools/sculta/)**.
- **Verification Checklist:**
  - Compare front, side, back, and top/bottom renders of the exported `.glb` against your input concept views to catch unviewed-side texture drift.
  - Verify final `.glb` file size, triangle count, pivot origin (ground-centered, Y-up, meters), and clean Khronos glTF 2.0 validation before committing to your game repo.

## Source & Licensing

- **GitHub Repository:** https://github.com/TencentARC/Pixal3D
- **Project Page:** https://ldyang694.github.io/projects/pixal3d/
- **Hugging Face Weights & Demo:** https://huggingface.co/TencentARC/Pixal3D · https://huggingface.co/spaces/TencentARC/Pixal3D
- **License:** MIT
