---
title: TripoSG
tagline: MIT-licensed 1.5B rectified-flow 3D shape generator creating crisp SDF meshes from images or scribbles with face-count control on 8 GB GPUs.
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
  - rectified-flow
  - sdf-mesh
  - scribble-to-3d
  - glb
  - open-weights
  - python
license: MIT
repo_url: https://github.com/VAST-AI-Research/TripoSG
demo_url: https://yg256li.github.io/TripoSG-Page/
image_url: https://raw.githubusercontent.com/VAST-AI-Research/TripoSG/main/assets/doc/triposg_teaser.png
install_cmd: git clone https://github.com/VAST-AI-Research/TripoSG.git && cd TripoSG && pip install -r requirements.txt
author:
  github: VAST-AI-Research
  name: VAST AI Research (Tripo)
  url: https://github.com/VAST-AI-Research
verify_note: Reviewed VAST-AI-Research/TripoSG 1.5B rectified-flow DiT, --faces CLI flag, TripoSG-scribble, 8 GB VRAM requirement, and MIT license.
agent_prompt: |
  Set up VAST-AI-Research/TripoSG (https://github.com/VAST-AI-Research/TripoSG) locally as a lightweight, MIT-licensed geometry generation backend for game characters and props.

  1. Read the repository README and MIT LICENSE first. Verify Python 3.10, PyTorch matching the local CUDA toolkit, and an NVIDIA GPU with >= 8 GB VRAM.
  2. Ask before creating a Conda/venv environment or downloading multi-GB Hugging Face checkpoints (`VAST-AI/TripoSG`, optional `VAST-AI/TripoSG-scribble`, and `briaai/RMBG-1.4` for foreground masking—note RMBG-1.4's separate non-commercial license and offer swapping to an MIT/Apache background remover like BiRefNet or pre-masked PNGs for commercial games).
  3. Wrap `python -m scripts.inference_triposg --image-input <img.png> --faces <target> --output-path <out.glb>` (or `scripts.inference_triposg_scribble` for sketch+prompt rapid prototyping) into a clean batch CLI.
  4. Because TripoSG outputs untextured high-fidelity geometry (`.glb`), pair it with a downstream texturing tool (e.g., TRELLIS.2 texturing, Step1X-3D Texture, Material Maker, or Blender baking) and `glTF-Transform` / `meshoptimizer` for scale normalization, bottom-center pivot alignment, and Draco/Meshopt compression.
  5. Verify silhouette fidelity, manifoldness, triangle count (`--faces`), and world-meter scale in Three.js or Blender before moving the mesh to rigging or texturing.
capabilities:
  - 3d-modeling
  - procedural-geometry
  - ocean-water
  - fluid-simulation
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
search_terms:
  - 3D asset creation
  - parametric modeling
  - realistic water
  - ocean waves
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
  - blockbench
  - charactergen
  - direct3d-v3
  - hunyuan3d-2
---

> Open-source project by **[VAST-AI-Research](https://github.com/VAST-AI-Research)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Many indie workstations run 8–12 GB NVIDIA GPUs where 24–32 GB monolithic 3D generators are completely out of reach. **TripoSG** (VAST AI Research / Tripo) hits a rare sweet spot for local game development: a **1.5B-parameter MIT-licensed rectified-flow 3D shape generator** that runs comfortably on **8 GB VRAM**, handles photorealistic renders, anime/cartoon concept art, and rough sketches alike, and includes a built-in `--faces` flag to target polygon budgets right at export time.

For Directed Games creators building characters, stylized creatures, armor kits, and environment props, TripoSG shines as a **clean geometry-first sculpt generator**. Rather than coupling messy baked textures into a single black box, it generates sharp, watertight SDF-derived `.glb` meshes—plus a distilled 512-token **TripoSG-scribble** mode for turning quick 2D silhouettes + text prompts into 3D blockouts in seconds—ready to feed into dedicated PBR texturing, Blender retopology, or **[UniRig](/tools/unirig/)**.

## Key Capabilities & Technical Architecture

- **1.5B Rectified Flow Transformer**: Combines linear-trajectory rectified flow matching with a scalable DiT backbone conditioned on 2048 latent tokens, yielding sharp edges, thin silhouettes, and faithful semantic alignment across diverse art styles.
- **Hybrid-Supervised SDF VAE**: Trained on 2 million curated Image-SDF pairs using joint Signed Distance Function loss, surface normal supervision, and eikonal regularization—producing smooth yet crisp manifold surfaces with far fewer blobby artifacts than coarse voxel baselines.
- **Built-In Face Budget Control (`--faces`)**: Supports passing `--faces 5000` (or your target budget) directly in `scripts.inference_triposg` to export decimated `.glb` meshes ready for engine testing without an extra manual reduction step.
- **TripoSG-scribble Rapid Prototyping**: Includes a CFG-distilled 512-token scribble+prompt checkpoint (`VAST-AI/TripoSG-scribble`) ideal for rapid level-design prop ideation and silhouette exploration before committing to final concept art.

## Integration & Implementation Playbook

1. **Setup on an 8 GB+ CUDA GPU**: Clone `VAST-AI-Research/TripoSG`, create a Python 3.10 environment, install PyTorch matching your CUDA toolkit, and run `pip install -r requirements.txt`. (Only install `torch-cluster` if you plan to run the VAE encoder directly via `scripts.inference_vae`.)
2. **Run Single-Image or Scribble-to-GLB Inference**:
   - Standard image-to-mesh with polygon target:
     `python -m scripts.inference_triposg --image-input concept_hero.png --faces 15000 --output-path hero_base.glb`
   - Fast sketch + prompt blockout:
     `python -m scripts.inference_triposg_scribble --image-input sketch.png --prompt "stylized sci-fi drone" --scribble-conf 0.3 --output-path drone_blockout.glb`
3. **Swap Background Removal for Commercial Hygiene**: By default, the inference script auto-downloads `briaai/RMBG-1.4` for foreground segmentation. For strict commercial licensing hygiene, pre-cut transparent RGBA PNGs in your art pipeline (or substitute an MIT/Apache segmentation model) rather than relying on non-commercial RMBG weights.
4. **Texture, Retopologize & Pack for Engines**:
   - Feed TripoSG's untextured `.glb` into Blender for UV unwrapping/retopology, **[Material Maker](/tools/material-maker/)** for procedural PBR materials, or a dedicated texture painter (such as TRELLIS.2 `example_texturing.py` or Step1X-3D Texture).
   - Finish with **[glTF-Transform](/tools/gltf-transform/)** (`weld`, `meshopt`, meter-scale normalization, `minY = 0` pivot) and route A-pose character meshes to **[UniRig](/tools/unirig/)**.

## Performance Budget, Trade-offs & Verification

- **Lightweight VRAM Footprint**: Runs on **>= 8 GB VRAM** NVIDIA GPUs, making it one of the most accessible high-fidelity local 3D geometry generators for indie laptops and desktop workstations. Offline build-time tool only.
- **Geometry-Only Output**: TripoSG intentionally outputs untextured meshes (no albedo or PBR maps). While `--faces` controls final triangle count cleanly, decimated marching-cubes topology still benefits from quad retopology around character joints (shoulders, knees, face) before skeletal animation.
- **Verification Checklist**:
  - Run `scripts.inference_triposg` on a front-facing A-pose character or prop image and inspect watertightness, silhouette proportions, and back-side plausibility in Blender or Three.js.
  - Check `--faces` output against your engine budget (e.g., 5k–15k triangles for props, 15k–35k for hero characters before LODs).
  - Verify normals face outward, remove any tiny disconnected floaters, and confirm meter-scale dimensions before texturing or rigging.

## Source & Licensing

- **GitHub Repository**: [https://github.com/VAST-AI-Research/TripoSG](https://github.com/VAST-AI-Research/TripoSG)
- **Project Page**: [https://yg256li.github.io/TripoSG-Page/](https://yg256li.github.io/TripoSG-Page/)
- **Model Weights**: [https://huggingface.co/VAST-AI/TripoSG](https://huggingface.co/VAST-AI/TripoSG) · [https://huggingface.co/VAST-AI/TripoSG-scribble](https://huggingface.co/VAST-AI/TripoSG-scribble)
- **License**: **MIT** for TripoSG code and weights (permissive for commercial games). Note that the optional auto-downloaded `briaai/RMBG-1.4` background remover carries its own upstream license—use pre-masked alpha PNGs or a permissively licensed segmenter in commercial studio pipelines.
