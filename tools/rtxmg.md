---
title: NVIDIA RTX Mega Geometry (RTXMG)
tagline: DX12 and Vulkan cluster ray-tracing SDK unifying continuous Cluster LOD streaming and dynamic Catmull-Clark cluster tessellation for billion-triangle scenes.
kind: library
category: mesh-processing
platforms:
  - cpp
  - unreal
tags:
  - mega-geometry
  - cluster-lod
  - ray-tracing
  - bvh
  - tessellation
  - directx12
  - vulkan
  - rtx-kit
license: ""
repo_url: https://github.com/NVIDIA-RTX/RTXMG
demo_url: ""
image_url: https://raw.githubusercontent.com/NVIDIA-RTX/RTXMG/main/docs/images/courtyard-facade-nm-lpe1.pt.jpg
install_cmd: git clone --recursive https://github.com/NVIDIA-RTX/RTXMG.git
author:
  github: NVIDIA-RTX
  name: NVIDIA RTX
  url: https://github.com/NVIDIA-RTX
agent_prompt: |
  Evaluate NVIDIA RTX Mega Geometry (NVIDIA-RTX/RTXMG) for native DX12/Vulkan cluster-accelerated ray tracing (Cluster LOD streaming + dynamic Catmull-Clark cluster tessellation) or as an architectural reference for Nanite-style virtualized meshlet/cluster streaming.

  Repository: https://github.com/NVIDIA-RTX/RTXMG

  1. Inspect the README, `docs/QuickStart.md`, `docs/ClusterLOD.md`, `docs/ClusterTess.md`, and upstream NVIDIA SDK LICENSE files before commercial use.
  2. Match our platform cleanly:
     - Native C++ DX12/Vulkan/Unreal engines targeting RTX hardware can study and integrate Cluster Acceleration Structures (DXR clusters / NVAPI or Vulkan `VK_NV_cluster_acceleration_structure`), BLAS sharing/caching/merging, and Hi-Z occluded-detail reduction.
     - Browser/Three.js WebGPU engines cannot use hardware CLAS extensions directly; instead, study RTXMG's continuous Cluster LOD DAG hierarchy, VRAM streaming budget management, and meshlet culling concepts alongside CPU/WebGPU meshlet libraries like `meshoptimizer`.
  3. Ask me before downloading massive demo datasets (note: the Zorah Textured glTF scene is a 70 GB archive / ~79 GB extracted and peaks at up to 64 GB RAM during initial LOD baking—use `--bake-workers <n>` if memory-constrained).
  4. Verify smaller scenes first (`amy_kitchenset.scene.json` or `amy_abeautifulgame.scene.json`), inspecting the Profiler and VRAM Budget windows to confirm steady frame times and CLAS memory caps.
verify_note: Reviewed NVIDIA-RTX/RTXMG README (DX12 DXR/NVAPI & Vulkan VK_NV_cluster_acceleration_structure; Cluster LOD streaming + Cluster Tessellation, BLAS sharing/merging, Zorah 1.6B-tri sample); upstream NVIDIA SDK license applies.
capabilities:
  - mesh-processing
  - webgpu-optimization
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
  - lod-impostors
search_terms:
  - mesh repair
  - LOD decimation
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
  - WebGPU performance
  - draw call optimization
  - mega geometry
  - cluster lod
technology:
  - C++
  - Unreal Engine
  - Vulkan
  - DirectX 12
threejs_integration: reference
related:
  - hunyuan3d-part
  - hullyeah
  - comfyui-3d-pack
  - comfyui-hunyuan3dwrapper
---

> Open-source project by **[NVIDIA-RTX](https://github.com/NVIDIA-RTX)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Traditional ray-tracing acceleration structures (BLAS/TLAS) choke on Nanite-scale worlds: rebuilding full per-mesh BVHs every frame for animated tessellated surfaces or millions of instanced micro-triangles blows past both frame-time and VRAM budgets. **NVIDIA RTX Mega Geometry (RTXMG)** solves this with **Cluster Acceleration Structures (CLAS)** across DirectX 12 and Vulkan—demonstrating how to path-trace scenes with **1.6 billion unique triangles (18.9 billion instanced)** like NVIDIA's Zorah courtyard in ~15.5 ms/frame on RTX 5090 (4K DLSS Quality) while keeping resident mesh data and CLAS strictly bounded in VRAM.

For Directed Games teams across native and web pipelines:
- **Native DX12 / Vulkan / Unreal engineers:** RTXMG is NVIDIA's open reference implementation uniting two production cluster pipelines inside one TLAS and material table: **Continuous Cluster LOD streaming** for massive pre-baked static worlds and **Dynamic Cluster Tessellation** for animated displaced Catmull-Clark subdivision surfaces.
- **WebGPU / Three.js & indie engine architects:** While hardware CLAS (`VK_NV_cluster_acceleration_structure` / DXR clusters) is native RTX technology, RTXMG's **Cluster LOD DAG design** (`docs/ClusterLOD.md`), **Hi-Z occluded detail reduction**, and **VRAM streaming budget architecture** directly illuminate how modern virtualized geometry works—patterns you can apply at smaller scale in WebGPU meshlet renderers paired with **[meshoptimizer](/tools/meshoptimizer/)**.

## Key Capabilities & Technical Architecture

- **Continuous Cluster LOD (`docs/ClusterLOD.md`):** Selects pre-baked triangle clusters dynamically per frame from a continuous LOD hierarchy and streams only screen-visible clusters into VRAM on demand—enabling worlds whose full source geometry far exceeds GPU memory.
- **Dynamic Cluster Tessellation (`docs/ClusterTess.md`):** Adaptively samples Catmull-Clark limit surfaces, tessellates and displaces them into clusters on the fly, and rebuilds cluster acceleration structures every frame from reusable cluster templates.
- **Unified Scene Graph & BLAS Optimization:** Runs both Cluster LOD and Cluster Tessellation inside a single scene graph, material table, and TLAS, using **BLAS sharing, caching, and merging** so acceleration-structure build costs stay flat as instance counts climb into the tens of thousands.
- **Hardware Cluster BVH + Hi-Z Culling + DLSS-RR:** Builds cluster BVHs via DXR clusters / NVAPI (DX12) or `VK_NV_cluster_acceleration_structure` (Vulkan), uses a Hierarchical Z-buffer to dial back cluster detail on occluded geometry, and pairs with DLSS-RR for 4K path-traced denoising and upscaling.

## Integration & Implementation Playbook

1. **Start with the Lightweight Subdivision Samples Before Zorah:** Validate your build and inspect `ClusterTess.md` using `subdivision/amy_kitchenset.scene.json` and the combined `subdivision/amy_abeautifulgame.scene.json` before attempting the 70 GB Zorah dataset.
2. **Plan Memory & Checkpointing for Large LOD Bakes:** When testing massive glTF exports like Zorah (2,852 geometries), expect peak baking RAM up to 64 GB unless throttled via `--bake-workers <n>`. RTXMG checkpoints every completed geometry shard automatically so interrupted bakes resume cleanly.
3. **Profile VRAM & CLAS Budgets Continuously:** Use the built-in Inspector, Profiler, and **VRAM Budget** UI panels (`docs/QuickStart.md`) to balance resident mesh pool size vs. CLAS memory allocation (e.g., Zorah courtyard runs 56M unique / 778M instanced active triangles in 1.5 GB resident mesh + 2.3 GB CLAS).
4. **Translating Cluster LOD Concepts to WebGPU / Browser Games:** For Three.js/WebGPU, generate meshlet clusters offline with **[meshoptimizer](/tools/meshoptimizer/)**, perform GPU frustum + Hi-Z occlusion culling in a WGSL compute pass into an indirect draw buffer (`drawIndexedIndirect`), and stream LOD chunks over HTTP range requests rather than loading entire worlds upfront.

## Performance Budget, Trade-offs & Verification

- **Hardware & API Requirements:** Full hardware Cluster Acceleration Structure acceleration requires modern NVIDIA RTX GPUs and drivers supporting DXR clusters/NVAPI (DX12) or `VK_NV_cluster_acceleration_structure` (Vulkan).
- **Offline Preprocessing & Storage Overhead:** Cluster LOD hierarchies require an offline DAG baking pass and disk space for streamed cluster pages; budget asset build times and storage footprints accordingly.
- **Verification Checklist:**
  - Verify zero geometric cracking ("T-junction" seams) across neighboring Cluster LOD transitions and dynamic Catmull-Clark tessellation edges under rapid camera zoom.
  - Monitor VRAM Budget and CLAS rebuild timings across worst-case dense overdraw viewpoints to ensure streaming never stalls the render thread.

## Source & Licensing

- **GitHub Repository:** https://github.com/NVIDIA-RTX/RTXMG
- **License:** Custom NVIDIA SDK / Source Code License (not a standard SPDX license). Review the upstream `LICENSE` file in `NVIDIA-RTX/RTXMG` carefully before commercial shipping or redistribution.
