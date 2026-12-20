---
title: NVIDIA 3DGRUT
tagline: Apache-2.0 ray tracing and hybrid rasterization (3DGRT + 3DGUT + Neural Harmonic Textures) for Gaussian scenes with reflections, shadows, and distorted lenses.
kind: tool
category: rendering-lighting
platforms:
  - universal
tags:
  - gaussian-splatting
  - ray-tracing
  - 3dgrt
  - 3dgut
  - neural-rendering
  - 3d-reconstruction
  - apache-2
  - nvidia
license: Apache-2.0
repo_url: https://github.com/nv-tlabs/3dgrut
demo_url: ""
image_url: https://raw.githubusercontent.com/nv-tlabs/3dgrut/main/assets/render_lego.jpg
install_cmd: git clone --recursive https://github.com/nv-tlabs/3dgrut.git
author:
  github: nv-tlabs
  name: NVIDIA Toronto AI Lab (nv-tlabs)
  url: https://github.com/nv-tlabs
agent_prompt: |
  Set up NVIDIA 3DGRUT (nv-tlabs/3dgrut) as a local GPU reconstruction and rendering pipeline for ray-traced / hybrid 3D Gaussian particle scenes (3DGRT, 3DGUT, and v2.0 Neural Harmonic Textures).

  Repository: https://github.com/nv-tlabs/3dgrut

  1. Inspect the README, Apache-2.0 LICENSE, and CUDA/OptiX/PyTorch prerequisites first.
  2. Choose the right rendering mode for our goal:
     - **3DGRT** (pure OptiX ray tracing of Gaussian particles) when we need reflections, refraction, hard/soft shadows, or arbitrary non-pinhole cameras.
     - **3DGUT** (Unscented Transform rasterization) for fast primary-ray training with fisheye/rolling-shutter/distorted camera models.
     - **3DGRUT Hybrid** (3DGUT primary rasterization + 3DGRT secondary ray tracing) for the best speed-vs-optics balance.
     - Note: upstream itself recommends `nerfstudio-project/gsplat` for fast modular production 3DGS/3DGUT training, and exported `.ply`/`.usdz` Gaussian assets can be cleaned in SuperSplat and rendered in Three.js via Spark.
  3. Ask me before installing Conda environments, OptiX/CUDA extensions, or downloading datasets.
  4. Verify training and rendering on a small test capture, checking secondary reflection/shadow accuracy and clean export to downstream Gaussian viewers or USDZ/PLY consumers.
verify_note: Reviewed nv-tlabs/3dgrut README (Apache-2.0; SIGGRAPH Asia 2024 3DGRT, CVPR 2025 3DGUT, v2.0.0 Neural Harmonic Textures, NCore v4 support).
capabilities:
  - lighting-post-processing
  - global-illumination
  - ray-tracing
  - reflections
  - gaussian-splatting
  - photorealistic-environments
search_terms:
  - photorealistic lighting
  - real-time rendering
  - global illumination
  - cinematic lighting
  - post-processing
  - photorealistic 3D scenes
  - Gaussian splatting
  - ray tracing
  - 3dgrt
  - 3dgut
threejs_integration: ready
related:
  - brush
  - spark
  - babylon-js
  - falcor
---

> Open-source project by **[nv-tlabs](https://github.com/nv-tlabs)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Standard 3D Gaussian Splatting (3DGS) rasterizes splats through a pinhole camera approximation—which makes it blisteringly fast, but breaks down on **mirrors, glass refraction, cast shadows, fisheye lenses, and rolling-shutter video**. **NVIDIA 3DGRUT** (Apache-2.0, from NVIDIA Toronto AI Lab) unifies two breakthrough papers—**3D Gaussian Ray Tracing (3DGRT, SIGGRAPH Asia 2024)** and **3D Gaussian Unscented Transform (3DGUT, CVPR 2025)**—plus **Neural Harmonic Textures (v2.0.0)** into one cohesive framework. By aligning the math of ray tracing and Unscented Transform rasterization, 3DGRUT renders primary views via fast rasterization while shooting true **secondary ray-traced bounces** for reflections, refractions, and shadows—and seamlessly mixes Gaussian environments with conventional polygon game meshes!

Why Directed Games creators should watch and use 3DGRUT:
- **Permissively Licensed (Apache-2.0):** Unlike many research-only NVlabs repos, `nv-tlabs/3dgrut` is Apache-2.0, making it safe to build into commercial studio reconstruction and virtual-production pipelines.
- **Bridge Between Real-World Captures & Browser 3DGS:** Train high-fidelity Gaussian worlds from distorted GoPro/fisheye/action-cam or NCore v4 captures with 3DGUT (without cropping away wide-angle lenses), clean the resulting splats in **[SuperSplat](/tools/supersplat/)**, and ship lightweight splat backdrops to Three.js/WebGPU via **[Spark](/tools/spark/)**.
- **Hybrid Mesh + Splat Lighting:** In native/offline CUDA + OptiX workflows, insert shiny metallic vehicles or refractive glass meshes directly inside a captured Gaussian environment and get accurate ray-traced reflections and shadows between meshes and splats.

## Key Capabilities & Technical Architecture

- **3DGRT (3D Gaussian Ray Tracing):** Builds a BVH over stretched 3D Gaussian particles and traces rays directly using dedicated RT hardware (OptiX), natively unlocking arbitrary camera optics, multi-bounce reflections, refraction, and shadow rays across hybrid mesh + Gaussian scenes.
- **3DGUT (3D Gaussian Unscented Transform):** Replaces fragile Jacobian splat projection with sigma-point Unscented Transform projection inside a fast rasterizer—supporting fisheye, wide-angle, and time-dependent rolling-shutter cameras at rasterization speeds.
- **3DGRUT Hybrid Pipeline:** Aligns 3DGUT and 3DGRT formulations so primary camera visibility uses 3DGUT rasterization while secondary optical effects (mirrors, shadows, depth-of-field, mesh-to-splat bounces) trace rays through 3DGRT.
- **Neural Harmonic Textures (v2.0.0) & NCore v4:** Adds high-frequency appearance representation via Neural Harmonic Textures on top of primitive-based neural reconstruction, plus native training support for NCore v4 multi-sensor datasets.

## Integration & Implementation Playbook

1. **Pick 3DGRUT vs. `gsplat` Deliberately:** Upstream explicitly recommends **[gsplat](/tools/gsplat/)** when you need a lean, modular, production-tuned 3DGS/3DGUT rasterization library inside custom PyTorch pipelines. Reach for **3DGRUT** when you specifically need **ray-traced secondary bounces (reflections/refraction/shadows)**, **3DGRT**, **Neural Harmonic Textures**, or hybrid mesh + Gaussian rendering.
2. **Train from Wide-Angle / Action-Cam Footage:** Skip destructive image undistortion—pass calibrated fisheye or rolling-shutter captures straight into 3DGUT/3DGRUT so peripheral environment detail survives intact.
3. **Prepare Browser-Ready Splats for Three.js / WebGPU:** 3DGRUT itself is a CUDA/OptiX offline & workstation tool, not a browser runtime. Export trained Gaussian particle clouds to standard `.ply`, prune floaters and compress to `.sog`/`.splat` in **[SuperSplat](/tools/supersplat/)**, and render at 60 FPS in Three.js using **[Spark](/tools/spark/)**.
4. **Use Hybrid Ray Tracing for Offline Cinematics & Look-Dev:** Drop `.glb`/USD hero assets into a 3DGRUT-captured world to render grounded trailers, promo art, or environment cubemaps with true ray-traced splat reflections.

## Performance Budget, Trade-offs & Verification

- **Hardware Requirement:** Full 3DGRT ray tracing requires an NVIDIA RTX GPU (OptiX RT Cores) and runs slower per frame than pure 3DGS rasterization—use 3DGRUT's hybrid mode (3DGUT primary + 3DGRT secondary) whenever interactive workstation frame rates matter.
- **Runtime Scope:** Keep 3DGRUT in your reconstruction/workstation/render-farm pipeline; browser and mobile games cannot run OptiX Gaussian ray tracing natively.
- **Verification Checklist:**
  - Verify camera intrinsics and distortion parameters (pinhole vs. fisheye/FTheta) match your capture dataset before long training runs.
  - Compare exported `.ply` splat orientation, scale, and spherical-harmonics degree inside SuperSplat or Spark to ensure zero axis flips or clipped highlights.

## Source & Licensing

- **GitHub Repository:** https://github.com/nv-tlabs/3dgrut
- **Papers:** *3D Gaussian Ray Tracing* (SIGGRAPH Asia 2024) · *3DGUT* (CVPR 2025 Oral) · *Neural Harmonic Textures* (2026)
- **License:** Apache-2.0
