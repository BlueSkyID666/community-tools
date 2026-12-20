---
title: NVIDIA RTX Global Illumination (RTXGI & NRC)
tagline: World-space multi-bounce radiance caching SDK providing both Tensor-Core Neural Radiance Cache (NRC) and cross-vendor Spatially Hashed Radiance Cache (SHaRC).
kind: library
category: rendering-lighting
platforms:
  - cpp
  - unreal
tags:
  - global-illumination
  - radiance-cache
  - nrc
  - sharc
  - path-tracing
  - neural-rendering
  - rtx-kit
  - directx12
license: ""
repo_url: https://github.com/NVIDIA-RTX/RTXGI
demo_url: ""
image_url: https://raw.githubusercontent.com/NVIDIA-RTX/RTXGI/main/Docs/Figures/banner.png
install_cmd: git clone --recursive https://github.com/NVIDIA-RTX/RTXGI.git
author:
  github: NVIDIA-RTX
  name: NVIDIA RTX
  url: https://github.com/NVIDIA-RTX
agent_prompt: |
  Evaluate NVIDIA RTX Global Illumination v2.0 (NVIDIA-RTX/RTXGI) for integrating Neural Radiance Cache (NRC) or Spatially Hashed Radiance Cache (SHaRC) into a native path tracer, or porting SHaRC's spatial hash grid design to WebGPU.

  Repository: https://github.com/NVIDIA-RTX/RTXGI

  1. Inspect README, Docs/NrcGuide.md, Docs/SharcGuide.md, and License.md (plus Assets/Media font EULAs) before using any binaries or source code commercially.
  2. Decide between the two caching backends:
     - **NRC (Neural Radiance Cache):** Online-trained tiny MLP running on NVIDIA Turing+ Tensor Cores for smooth, infinite-bounce indirect radiance on large dynamic worlds.
     - **SHaRC (Spatially Hashed Radiance Cache):** Vendor-agnostic DXR/Vulkan world-space spatial hash table that runs on any ray-tracing GPU and translates cleanly to WebGPU storage-buffer compute shaders.
  3. Ask me before installing CMake 4.5+, Vulkan SDK, Git LFS assets, or wiring NRC/SHaRC into an active renderer.
  4. Verify cache convergence latency when toggling dynamic lights, confirm cache eviction/age-out stability under camera movement, and compare indirect bounce accuracy against a multi-bounce path-traced reference.
verify_note: Reviewed NVIDIA-RTX/RTXGI v2.0 README (DX12 & Vulkan NRC + SHaRC world-space radiance caching; DDGI moved to RTXGI-DDGI); upstream NVIDIA SDK License.md applies.
capabilities:
  - global-illumination
  - ddgi
  - real-time-gi
  - reflections
search_terms:
  - DDGI dynamic diffuse global illumination
  - real-time bounce light
  - AAA global illumination
  - photorealistic interiors
technology:
  - C++
  - HLSL
  - DirectX 12
  - Vulkan
threejs_integration: reference
feature_compat:
  ddgi-probes: requires-port
related:
  - directed-lighting
  - rtxdi
  - gmshaders-radiance-cascades
  - voxel-cone-tracing
---

> Open-source project by **[NVIDIA-RTX](https://github.com/NVIDIA-RTX)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Traditional probe grids (like RTXGI v1.x DDGI) struggle with light leaks around thin walls, fixed world bounds, and expensive probe relocations in huge open scenes. **NVIDIA RTXGI v2.0** replaces probe grids with **world-space radiance caching** tailored for real-time path tracing—shipping two complementary architectures in one DX12/Vulkan SDK:
1. **Neural Radiance Cache (NRC):** Continuously trains a tiny neural network *online every frame* on self-supervised path suffixes to predict infinite-bounce outgoing radiance at any hit point.
2. **Spatially Hashed Radiance Cache (SHaRC):** Stores exponentially blended indirect radiance directly inside a multi-resolution world-space spatial hash table with zero vendor-specific ML hardware requirements.

For Directed Games developers, this split is especially valuable:
- **Native DX12 / Vulkan / Unreal teams:** Terminate expensive multi-bounce indirect rays early (after 1–2 bounces) by querying NRC (on NVIDIA Turing+ Tensor Cores) or SHaRC (on any DXR/Vulkan GPU), cutting path-tracing cost dramatically while preserving rich multi-bounce color bleed.
- **WebGPU / Three.js developers:** **SHaRC** is one of the most WebGPU-friendly GI algorithms in modern graphics. Its core data structure—a flat hash table of quantized 3D world-position + normal cells updated with atomic fixed-point accumulation and temporal decay—can be implemented directly in WGSL compute shaders with zero neural runtime dependencies.

## Key Capabilities & Technical Architecture

- **Neural Radiance Cache (NRC):** Executes online self-training + inference on Tensor Cores (NVIDIA Turing arch 70+ GPUs). A small fraction of training paths trace deeper bounces to teach the network every frame, allowing the cache to adapt dynamically to moving lights, opening doors, and changing time of day without pre-baking.
- **Spatially Hashed Radiance Cache (SHaRC):** Hardware-agnostic spatial hash cache (`Docs/SharcGuide.md`) using camera-distance-adaptive voxel levels so nearby surfaces get finer spatial resolution while distant geometry stays compact in VRAM.
- **Path-Tracer Early Termination:** Both caches plug cleanly into a path tracer's secondary hit evaluation—replacing deep recursive bounces with a single surface-area heuristic termination check and cache query, while keeping primary and first-bounce specular/diffuse sharp.
- **Complete DX12 & Vulkan Reference (`Samples/Pathtracer`):** Includes pre-structured `/Libraries`, `/Docs`, and `/Samples` directories demonstrating identical scene illumination across NRC, SHaRC, and full path-traced ground truth.

## Integration & Implementation Playbook

1. **Select NRC vs. SHaRC Based on Hardware Target:**
   - Need maximum smoothness, zero voxel discretization artifacts, and target NVIDIA RTX GPUs? Follow `Docs/NrcGuide.md` to allocate NRC's training/query buffers and schedule the per-frame online training pass.
   - Need cross-vendor GPU parity (AMD, Intel, Apple, or WebGPU port)? Follow `Docs/SharcGuide.md` to implement the spatial hash grid, cell-size LOD function, and stale-entry eviction pass.
2. **Tune Termination Heuristics:** Never query a radiance cache directly at primary camera hits—doing so exposes coarse spatial cells or MLP blur. Trace at least one real indirect bounce (or until path spread exceeds a footprint threshold) before terminating into NRC or SHaRC.
3. **Manage Dynamic Scene Response:** Keep SHaRC's temporal accumulation cap low enough (or NRC's learning rate tuned) so sudden light switches or explosions propagate across indirect bounces within a few frames instead of lagging behind.
4. **Porting SHaRC to WebGPU / Three.js:** Allocate a power-of-two WGSL `storage` buffer for hash slots (storing checksum key, accumulated RGB radiance in `u32` fixed-point atomics, sample count, and frame timestamp), trace sparse update rays each frame, resolve averages in a compute pass, and query the hash grid from your screen-space or BVH indirect rays.

## Performance Budget, Trade-offs & Verification

- **Prerequisites & Hardware Floor:** Building the native SDK requires Windows SDK ≥ 10.0.20348.0, VS 2022, CMake v4.5.0, Git LFS, and Vulkan SDK 1.4.363.1+. NRC requires NVIDIA Turing+ Tensor Cores; SHaRC runs on any DXR/Vulkan ray-tracing GPU.
- **Hash Collisions & Cell Size Trade-offs (SHaRC):** Oversized hash cells cause light leaking across thin geometry; undersized cells increase noise and hash table pressure. Include quantized surface normals in the hash key to prevent opposite sides of thin walls from sharing cache slots.
- **Verification Checklist:**
  - Toggle a bright point/sun light on and off and measure frames-to-convergence for indirect color bleed.
  - Check corners and thin double-sided walls for light leaking, and verify zero NaNs or hash-table saturation when rapidly teleporting the camera across large worlds.

## Source & Licensing

- **GitHub Repository:** https://github.com/NVIDIA-RTX/RTXGI
- **Legacy DDGI (v1.x):** https://github.com/NVIDIAGameWorks/RTXGI-DDGI
- **License:** Custom NVIDIA SDK License (`License.md` in the repository; bundled NVIDIA Sans font has a separate EULA). Review `License.md` thoroughly before commercial shipping.
