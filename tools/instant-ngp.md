---
title: Instant NGP
tagline: Lightning-fast CUDA neural graphics suite training NeRFs, neural SDFs, neural images, and volumes in seconds with interactive mesh export and VR viewing.
kind: tool
category: rendering-lighting
platforms:
  - cpp
  - universal
tags:
  - nerf
  - neural-sdf
  - 3d-reconstruction
  - hash-grid
  - cuda
  - photogrammetry
  - mesh-extraction
  - neural-rendering
license: ""
repo_url: https://github.com/NVlabs/instant-ngp
demo_url: https://nvlabs.github.io/instant-ngp
image_url: https://raw.githubusercontent.com/NVlabs/instant-ngp/master/docs/assets_readme/testbed.png
install_cmd: git clone --recursive https://github.com/NVlabs/instant-ngp.git
author:
  github: NVlabs
  name: NVIDIA Research (NVlabs)
  url: https://github.com/NVlabs
agent_prompt: |
  Use Instant NGP (NVlabs/instant-ngp) as an offline local-GPU neural capture, NeRF/SDF training, and mesh-extraction workbench alongside this game project.

  Repository: https://github.com/NVlabs/instant-ngp
  Project Page: https://nvlabs.github.io/instant-ngp

  1. Read the repository README and upstream NVIDIA Research LICENSE file first—note that Instant NGP is distributed under an NVIDIA source code / research license (commercial use requires checking the license terms or contacting NVIDIA Research Licensing).
  2. Clarify our workflow: Instant NGP is a native CUDA C++/Python desktop tool (with prebuilt Windows zips per GPU generation—RTX 5000, 3000/4000, 2000, GTX 1000—or source builds on Linux/Windows). For browser/Three.js games, use Instant NGP offline to capture NeRFs or neural SDFs and export triangle meshes (`NeRF->Mesh` / `SDF->Mesh`) or camera flythroughs; for live real-time browser radiance fields, prefer 3D Gaussian Splatting via gsplat + SuperSplat + Spark instead.
  3. Ask me before installing CUDA toolchains, building from source, or downloading large release archives/datasets.
  4. Verify exported meshes by inspecting watertightness, polygon count, and scale, then retopologizing/compressing into `.glb` (via Hullyeah / glTF-Transform) before loading into the game engine.
verify_note: Reviewed NVlabs/instant-ngp README (SIGGRAPH 2022; NeRF, neural SDF, neural image/volume primitives on tiny-cuda-nn, NeRF->Mesh & SDF->Mesh export, VR mode); NVIDIA Research license applies.
capabilities:
  - lighting-post-processing
  - global-illumination
  - weather-precipitation
  - wind-simulation
  - gaussian-splatting
  - photorealistic-environments
search_terms:
  - photorealistic lighting
  - real-time rendering
  - realistic weather
  - dynamic weather
  - photorealistic 3D scenes
  - Gaussian splatting
  - nerf
  - neural sdf
  - 3d reconstruction
  - hash grid
technology:
  - C++
threejs_integration: ready
related:
  - gsplat
  - spark
  - 3dgrut
  - babylon-js
---

> Open-source project by **[NVlabs](https://github.com/NVlabs)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

**Instant NGP (Instant Neural Graphics Primitives)** transformed neural rendering from an overnight server job into an interactive 5-second desktop workflow. Built directly atop **[tiny-cuda-nn](/tools/tiny-cuda-nn/)**, Instant NGP trains and renders four neural primitives in real time on a single NVIDIA GPU: **Neural Radiance Fields (NeRFs)**, **Neural Signed Distance Functions (SDFs)**, **gigapixel neural images**, and **neural volumes**—complete with an interactive viewport, VR viewing, camera-path video authoring, and built-in **`NeRF->Mesh` / `SDF->Mesh` extraction**.

How Instant NGP fits into a Directed Games pipeline today:
- **Rapid Real-World Prop & Environment Scanning:** Capture 30–100 smartphone photos of a rock formation, prop, or architectural facade, optimize camera poses + NeRF in under a minute, and export a dense triangle mesh (`NeRF->Mesh`) for retopology and texture baking.
- **Neural SDF Compression & Prototyping:** Fit high-detail 3D meshes into compact multiresolution hash-grid SDFs (`SDF->Mesh`) to study implicit geometry representations before building procedural or neural SDF workflows.
- **Choosing Instant NGP vs. 3D Gaussian Splatting for Web Games:** Instant NGP's volumetric ray-marching NeRFs require native CUDA and do **not** run directly in Three.js/WebGPU browsers at 60 FPS. Use Instant NGP for **mesh extraction, SDF experiments, and offline video flythroughs**; if you want interactive browser-rendered neural captures, pair **[gsplat](/tools/gsplat/)**, **[SuperSplat](/tools/supersplat/)**, and **[Spark](/tools/spark/)** instead.

## Key Capabilities & Technical Architecture

- **Four Multiresolution Hash-Grid Primitives:** Trains NeRF (view-dependent radiance + density), Neural SDF (continuous signed distance fields), Neural Image (instant 2D super-resolution/fitting), and Neural Volume primitives using `tiny-cuda-nn`'s `HashGrid` + `FullyFusedMLP`.
- **Interactive Real-Time GUI & VR Mode:** Drag-and-drop datasets directly into `instant-ngp.exe`, scrub training live as scenes sharpen in seconds, edit smooth Bezier camera paths for trailers, and inspect captures natively in VR headsets.
- **Built-In Pose Optimization & Mesh Conversion:** Jointly refines imperfect COLMAP camera poses and lens distortion during training, saves portable `.ingp` snapshots, and converts trained NeRFs or SDFs into standard meshes via marching cubes.
- **Prebuilt GPU-Targeted Windows Releases + Python Bindings:** Ships ready-to-run Windows binaries segmented by architecture (Blackwell RTX 5000, Ada/Ampere RTX 3000/4000, Turing RTX 2000, Pascal GTX 1000), plus build-from-source Linux/Windows support with Python bindings for headless scripting.

## Integration & Implementation Playbook

1. **Quick-Start Without Compiling (Windows):** Download the exact GPU-generation release zip from GitHub Releases and launch `instant-ngp.exe` with `data/nerf/fox` to verify local GPU throughput before setting up full C++/CUDA builds or Linux Python bindings.
2. **Capture Clean Real-World Datasets:** Follow `docs/nerf_dataset_tips.md`—keep shutter speed fast to avoid motion blur, maintain consistent exposure/white balance, and run COLMAP (`scripts/colmap2nerf.py`) with crisp overlap before launching training.
3. **Convert Captures into Game-Ready `.glb` Assets:** Use Instant NGP's `NeRF->Mesh` or `SDF->Mesh` export to pull out raw geometry, clean floaters and decimate/retopologize in Blender or **[Hullyeah](/tools/hullyeah/)**, bake albedo/normal textures, and compress via **[glTF-Transform](/tools/gltf-transform/)** for Three.js, Godot, Unity, or Unreal.
4. **Automate via Python Bindings:** Build with Python bindings on Linux/Windows when running batch SDF fitting, automated turntable renders, or synthetic dataset generation for downstream ML workflows.

## Performance Budget, Trade-offs & Verification

- **Strict NVIDIA Research License Caution:** Unlike Apache-2.0 tools such as `gsplat` or `3DGRUT`, Instant NGP uses an NVIDIA Research source code license—**do not ship Instant NGP binaries or code inside commercial games** without reviewing `LICENSE.txt` and clearing commercial rights through NVIDIA Research Licensing.
- **NeRF Mesh Extraction Noise:** Raw `NeRF->Mesh` surfaces can exhibit bumpy floaters on reflective or textureless surfaces (glass, blank walls); prefer diffuse matte objects for NeRF scanning or use neural SDF pipelines when crisp geometric surfaces are the primary goal.
- **Verification Checklist:**
  - Confirm camera poses converged cleanly (sharp crisp edges, minimal background haze) before exporting meshes or video paths.
  - Inspect extracted meshes for inverted normals, disconnected floating blobs, and real-world metric scale before bringing them into a game level.

## Source & Licensing

- **GitHub Repository:** https://github.com/NVlabs/instant-ngp
- **Project Page & Paper:** https://nvlabs.github.io/instant-ngp (SIGGRAPH 2022)
- **License:** NVIDIA Source Code / Research License (not a permissive commercial open-source license). Review `LICENSE.txt` in `NVlabs/instant-ngp` and contact NVIDIA Research Licensing before any commercial use.
