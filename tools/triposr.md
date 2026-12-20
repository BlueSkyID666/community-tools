---
title: TripoSR
tagline: MIT-licensed feedforward Large Reconstruction Model turning single images into 3D meshes in ~0.5s on ~6 GB VRAM for rapid game prototyping.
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
  - lrm
  - fast-prototyping
  - mesh-reconstruction
  - open-weights
  - python
  - game-props
license: MIT
repo_url: https://github.com/VAST-AI-Research/TripoSR
demo_url: https://www.tripo3d.ai/research/triposr
image_url: https://raw.githubusercontent.com/VAST-AI-Research/TripoSR/main/figures/teaser800.gif
install_cmd: git clone https://github.com/VAST-AI-Research/TripoSR.git && cd TripoSR && pip install --upgrade setuptools && pip install -r requirements.txt
author:
  github: VAST-AI-Research
  name: VAST AI Research & Stability AI
  url: https://github.com/VAST-AI-Research
verify_note: Reviewed VAST-AI-Research/TripoSR feedforward LRM architecture, run.py --bake-texture CLI, ~6 GB VRAM requirement, and MIT license.
agent_prompt: |
  Set up VAST-AI-Research/TripoSR (https://github.com/VAST-AI-Research/TripoSR) locally for ultra-fast single-image 3D greyboxing, batch prop prototyping, and low-VRAM reconstruction.

  1. Read the repository README and MIT LICENSE first. Verify Python >= 3.8, that the local CUDA toolkit major version strictly matches the PyTorch CUDA major version (required to build `torchmcubes`), and at least ~6 GB GPU VRAM (CPU fallback is possible though slower).
  2. Ask before creating a virtual environment, compiling `torchmcubes`, or downloading the `stabilityai/TripoSR` Hugging Face checkpoint.
  3. Set up a repeatable CLI runner around `python run.py <image.png> --output-dir output/ --bake-texture --texture-resolution 1024 --model-save-format glb` (or `.obj` converted via Blender/`glTF-Transform`), noting `--bake-texture` exports UV-mapped textures instead of raw vertex colors.
  4. Post-process every exported mesh with `glTF-Transform` / `meshoptimizer` (decimate Marching Cubes triangles, compress textures to WebP/KTX2, normalize bottom-center pivot `minY = 0` and real-world meter scale).
  5. Verify silhouette proportions, backface smoothness, scale, and triangle budget in Three.js or Blender—and remind the user when to graduate hero characters or PBR assets to heavier generators like TRELLIS.2 or TripoSG.
capabilities:
  - 3d-modeling
  - procedural-geometry
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
  - image-to-3d
search_terms:
  - 3D asset creation
  - parametric modeling
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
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
threejs_integration: ready
related:
  - hunyuan3d-2
  - blockbench
  - charactergen
  - direct3d-v3
---

> Open-source project by **[VAST-AI-Research](https://github.com/VAST-AI-Research)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

When whiteboxing a level, testing 40 background prop silhouettes, or generating quick 3D placeholders inside an agentic game-dev loop, waiting 60–150 seconds per diffusion asset kills creative flow. **TripoSR** (co-developed by Tripo AI and Stability AI) is a **feedforward Large Reconstruction Model (LRM)** that turns a single image into a textured 3D mesh in **under 0.5 seconds on an A100**—and runs smoothly in roughly **6 GB VRAM** on consumer GPUs (or even CPU fallback) under a clean **MIT license**.

For Directed Games teams, TripoSR excels as the **instant local greybox & background-prop engine**. While newer multi-billion-parameter diffusion models produce sharper hero characters and separated PBR maps, nothing beats TripoSR's latency-to-VRAM ratio for batch-generating distant set dressing, stylized low-poly props, prototype collectibles, or fast 3D thumbnails during early game jams and agentic iteration loops.

## Key Capabilities & Technical Architecture

- **Sub-Second Feedforward LRM Transformer**: Eliminates iterative denoising steps entirely—a single forward pass encodes the input image via DINOv1/ViT features into a 3D triplane representation, then extracts an iso-surface mesh via CUDA Marching Cubes (`torchmcubes`).
- **Low Hardware Barrier (~6 GB VRAM)**: Reconstructs a single object in ~6 GB GPU memory with default settings, making it viable on entry-level RTX laptops, older 8 GB cards, and local CI/batch runners without cloud API costs.
- **Vertex Color or UV-Baked Texture Export**: Exports fast vertex-colored meshes by default, or generates UV-unwrapped texture maps on demand via `--bake-texture --texture-resolution <px>` (`xatlas` UV parameterization).
- **Drop-In Batch CLI & Gradio UI**: Accepts multiple space-separated image paths in one `run.py` invocation for high-throughput folder prototyping, and includes `gradio_app.py` for quick interactive art tests.

## Integration & Implementation Playbook

1. **Match CUDA & PyTorch Versions Carefully**: Clone `VAST-AI-Research/TripoSR`, verify your local `nvcc --version` major release matches your PyTorch CUDA wheel (e.g., both CUDA 11.x or both CUDA 12.x) so `torchmcubes` compiles its CUDA extension cleanly, then run `pip install --upgrade setuptools && pip install -r requirements.txt`.
2. **Generate UV-Textured Meshes via CLI**:
   - Run `python run.py examples/chair.png --output-dir output/ --bake-texture --texture-resolution 1024 --model-save-format glb` (or omit `--bake-texture` if your game uses stylized vertex-colored shaders).
   - Feed front-three-quarter views with clear contrast against a clean background; pass `--no-remove-bg` if your PNGs already have clean alpha channels.
3. **Convert & Optimize for Three.js / WebGPU / Godot / Unity**:
   - Raw Marching Cubes meshes have uniform, overly dense triangulation (often 20k–60k tris even for simple furniture).
   - Pipe outputs through **[glTF-Transform](/tools/gltf-transform/)** (`weld`, `simplify` down to 500–3,000 tris for background props, `textureCompress` to 512px WebP/KTX2, `meshopt`) or **[Hullyeah](/tools/hullyeah/)** for collision hulls and `minY = 0` pivot centering.
4. **Upgrade Hero Assets Selectively**: Use TripoSR to validate scale, silhouette, and gameplay layout in minutes; once a prop or character earns hero camera time, swap it out with **[TRELLIS.2](/tools/trellis-2/)**, **[TripoSG](/tools/triposg/)**, or hand-sculpted topology.

## Performance Budget, Trade-offs & Verification

- **Speed vs. Back-Side Detail Trade-Off**: Because TripoSR is a compact feedforward triplane LRM rather than a multi-view diffusion model, unseen back-sides and fine concave details (fingers, thin weapon straps, intricate faces) are softer and blurrier than modern DiT generators. Texture output is baked RGB only (no metallic/roughness PBR maps).
- **Workstation / Build-Time Only**: Runs locally on Python + PyTorch (~6 GB VRAM); outputs are standard `.glb`/`.obj` files with zero runtime AI overhead.
- **Verification Checklist**:
  - Run `python run.py` on a test prop image and verify `torchmcubes` executes on CUDA (not silently falling back or throwing `mcubes_cuda` errors).
  - Inspect the rear 180° silhouette and texture projection in Three.js or Blender to confirm back-side softness is acceptable for the asset's camera distance.
  - Confirm post-processed `.glb` triangle count, single draw call, meter scale, and compressed payload size (<250 KB for background props).

## Source & Licensing

- **GitHub Repository**: [https://github.com/VAST-AI-Research/TripoSR](https://github.com/VAST-AI-Research/TripoSR)
- **Technical Blog & Overview**: [https://www.tripo3d.ai/research/triposr](https://www.tripo3d.ai/research/triposr)
- **Model Weights**: [https://huggingface.co/stabilityai/TripoSR](https://huggingface.co/stabilityai/TripoSR)
- **License**: **MIT** — fully permissive for commercial games, studio pipelines, and derivative tooling across both code and pretrained weights.
