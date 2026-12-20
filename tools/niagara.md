---
title: Niagara
tagline: Arseny Kapoulkine's modern Vulkan GPU-driven renderer demonstrating two-phase Hi-Z reversed-Z occlusion culling and packed discrete meshlet LOD pipelines.
kind: library
category: rendering-lighting
platforms:
  - cpp
tags:
- gpu-driven
- hi-z-culling
- occlusion-culling
- meshlets
- mesh-lod
- vulkan
- webgpu-architecture
- shaders
license: MIT
repo_url: https://github.com/zeux/niagara
demo_url: ""
image_url: https://github.com/user-attachments/assets/b102622e-fbe7-4e9c-b575-e4d4533eadfe
install_cmd: git clone https://github.com/zeux/niagara.git
author:
  github: zeux
  name: Arseny Kapoulkine (zeux)
  url: https://github.com/zeux
agent_prompt: |
  Study and adapt the two-phase Hi-Z occlusion culling or packed meshlet LOD architecture from https://github.com/zeux/niagara into my WebGPU, Vulkan, or custom 3D renderer.
  1. Read the upstream README and MIT LICENSE first.
  2. Ask whether I want to port (a) two-phase reversed-Z Hi-Z draw/meshlet occlusion culling, (b) discrete packed meshlet LOD cooking and screen-space error selection, or both, and confirm my target stack (WebGPU WGSL + compute indirect draws vs. native Vulkan/C++). Ask before adding dependencies or overwriting renderer files.
  3. Inspect the upstream sources:
     - Culling & Hi-Z: `src/niagara.cpp` (`depthReduction`, `meshletVisibilityBytes`, `lodTarget`, `clustercullProgram`, `depthreduceProgram`), `src/shaders/depthreduce.comp.glsl` (`DILATE`), `drawcull.comp.glsl` (`getOcclusionMip`, `lateDrawVisibility`), `clustercull.comp.glsl` (`coneCull`, `clusterCount`), and `meshlet.task.glsl`.
     - Meshlet LODs: `src/scene.cpp` (`appendMeshlet`, `appendMesh`, `lodError`), `src/scene.h` (`Meshlet`, `Geometry`), `src/shaders/mesh.h`, `drawcull.comp.glsl` (`lodIndex`), and `meshlet.mesh.glsl` (`shortRefs`, `meshletData8`).
  4. Preserve reversed-Z (`znear / z`, clear `0.0`), conservative ceiling-division odd-dimension min reduction, frame-local early-submission markers to prevent double draws across phases, strict `< threshold` LOD selection, and 16-bit vs. 32-bit delta-encoded meshlet vertex references.
  5. Verify with deterministic unit fixtures: Hi-Z `8×8` viewport (`sphere (0,0,9), r=1`) rejects against uniform `1/4` depth and emits late when pixel `(3,3)` clears to `0`, plus odd `5×3` edge coverage; meshlet LOD fixture (`view=(0,0,10), scaledR=2, scale=2, lodTarget=1/64`, errors `[0, 1/32, 1/16]`) selects LOD `1` and packs refs `[100,105,102]` + corners `[0,2,1]` into exact words `[0x00050000, 0x00000002, 0x00010200]`.
verify_note: Reviewed zeux/niagara two-phase Hi-Z culling shaders, meshlet visibility tracking, and packed discrete meshlet LOD cooking at commit 4a6e611.
capabilities:
  - lighting-post-processing
  - global-illumination
  - procedural-cities
  - living-cities
  - webgpu-optimization
  - lod-impostors
search_terms:
  - photorealistic lighting
  - real-time rendering
  - procedural cities
  - urban environments
  - WebGPU performance
  - draw call optimization
  - gpu driven
  - hi z culling
  - occlusion culling
  - meshlets
technology:
  - C++
  - Vulkan
threejs_integration: reference
related:
  - babylon-js
  - playcanvas-engine
  - bgfx
  - drei
---

> Open-source project by **[zeux](https://github.com/zeux)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Drawing millions of triangles across open worlds without drowning the CPU in frustum checks or overdrawing hidden walls behind hills is the core challenge of modern GPU-driven rendering. **Niagara** (built live by Arseny Kapoulkine, author of `meshoptimizer`) is a famously concise, crystal-clear Vulkan reference renderer demonstrating two cornerstone techniques side by side: **two-phase reversed-Z Hi-Z occlusion culling** (zero one-frame popping lag!) and **packed discrete meshlet LODs** selected directly on the GPU.

Even if you target **WebGPU** (via compute shaders + `drawIndexedIndirect` without hardware mesh shaders) or **Directed Lighting / Directed Desert** vistas in Three.js WebGPU, Niagara's data structures, reversed-Z depth pyramid reduction, and compact delta-encoded meshlet layout translate directly to compute-driven indirect rendering.

## Technical Architecture & Key Source Files

### Two-Phase Hi-Z Reversed-Z Occlusion Culling

Instead of testing this frame's objects against *last* frame's stale depth buffer (which pops whenever the camera rotates), Niagara runs two raster passes per frame. **Phase 1 (Early)** frustum-tests only draws and meshlets that were visible last frame at their *current* transforms and rasterizes them into a cleared reversed-Z (`0.0` far, `znear / z`) depth buffer. Next, a compute pass builds a conservative minimum-depth `R32F` mip pyramid from that fresh early depth. **Phase 2 (Late)** tests the full scene against the pyramid, updates persistent per-draw (`uint32`) and per-meshlet (1-bit packed) visibility histories, and rasterizes newly revealed survivors onto the loaded early color/depth attachments—guaranteeing zero false culling when occluders shift or cameras turn rapidly.

- Host pass scheduling, visibility buffers & LOD target setup: [`src/niagara.cpp`](https://github.com/zeux/niagara/blob/4a6e611ffe68ecdead6ca86b665dd9cf0093b472/src/niagara.cpp#L424-L1836) (`perspectiveProjection`, `depthReduction`, `meshletVisibilityBytes`, `dvb`, `mvbCleared`, `lodTarget`, `clusterBackfaceEnabled`, `clustercullProgram`, `passGlobals`, `depthreduceProgram`, `depthClear`).
- Reversed-Z pyramid reduction & compute/task culling shaders: [`depthreduce.comp.glsl`](https://github.com/zeux/niagara/blob/4a6e611ffe68ecdead6ca86b665dd9cf0093b472/src/shaders/depthreduce.comp.glsl#L3-L42) (`DILATE` fallback for non-min-filter samplers), [`drawcull.comp.glsl`](https://github.com/zeux/niagara/blob/4a6e611ffe68ecdead6ca86b665dd9cf0093b472/src/shaders/drawcull.comp.glsl#L54-L155) (`getOcclusionMip`, `lateDrawVisibility`), [`clustercull.comp.glsl`](https://github.com/zeux/niagara/blob/4a6e611ffe68ecdead6ca86b665dd9cf0093b472/src/shaders/clustercull.comp.glsl#L56-L146) (`coneCull`, `clusterCount`), and [`meshlet.task.glsl`](https://github.com/zeux/niagara/blob/4a6e611ffe68ecdead6ca86b665dd9cf0093b472/src/shaders/meshlet.task.glsl#L64-L147).

### Packed Discrete Meshlet LODs

Offline cooking deduplicates and quantizes shared vertices (half-float positions/UVs, 10-bit packed normals + tangent/handedness), computes an object-space bounding sphere, and iteratively simplifies up to 8 LOD levels via `meshoptimizer` (`0.6×` index target per step, stopping on `< 15%` reduction or `error > 0.1`, accumulating heuristic `e = max(1.5 * e, reportedError) * meshScale`). Each level clusters independently into meshlets (`<= 64` vertices, `<= 96` triangles) whose vertex indices are stored as delta offsets from a per-meshlet `baseVertex`—packing paired `uint16` deltas whenever the index span is `< 65,536` and `uint8` triangle corners padded to whole 32-bit words. At runtime, compute culling picks the coarsest LOD whose object-space error satisfies `error < max(|viewCenter| - scaledRadius, 0) * lodTarget / scale`.

- Offline LOD simplification & delta-packed meshlet cooking: [`src/scene.cpp`](https://github.com/zeux/niagara/blob/4a6e611ffe68ecdead6ca86b665dd9cf0093b472/src/scene.cpp#L20-L278) (`appendMeshlet`, `appendMesh`, `lodError`) and [`src/scene.h`](https://github.com/zeux/niagara/blob/4a6e611ffe68ecdead6ca86b665dd9cf0093b472/src/scene.h#L10-L103) (`Meshlet`, `Geometry`).
- GPU LOD selection & mesh-shader decoding: [`src/shaders/mesh.h`](https://github.com/zeux/niagara/blob/4a6e611ffe68ecdead6ca86b665dd9cf0093b472/src/shaders/mesh.h#L3-L43), [`drawcull.comp.glsl`](https://github.com/zeux/niagara/blob/4a6e611ffe68ecdead6ca86b665dd9cf0093b472/src/shaders/drawcull.comp.glsl#L54-L155) (`drawData`, `lodIndex`), and [`meshlet.mesh.glsl`](https://github.com/zeux/niagara/blob/4a6e611ffe68ecdead6ca86b665dd9cf0093b472/src/shaders/meshlet.mesh.glsl#L94-L174) (`shortRefs`, `meshletData8`).

## Integration & Implementation Playbook

1. **Freeze Camera & Track Explicit Early Submission Markers:** Keep per-instance persistent visibility histories (`uint32` per draw + 1 bit per reserved max-LOD meshlet slot) initialized to `0`, plus a frame-local early-submission flag so late culling updates next-frame history cleanly without double-drawing already-submitted work—even across LOD switches.
2. **Build a Conservative Reversed-Z Min Pyramid:** Clear depth to `0.0` (infinite far), rasterize Phase 1 opaque survivors, and dispatch mip reductions with explicit GPU barriers between every level. For odd viewport dimensions, use ceiling division and include extra edge texels (`3×3` gather dilation) so no border clear pixel (`0.0`) is ever dropped.
3. **Evaluate Conservative Screen-Space Occlusion & LODs:** Skip occlusion (retain as visible) whenever `center.z - radius <= znear`. Project the conservative bounding footprint to pixels using the exact same Y convention as rasterization, pick `mip = clamp(ceil(log2(max(w, h))), 0, maxMip)`, take the minimum depth across overlapping texels, and reject strictly when `znear / (center.z - radius) < minDepth`. Select the highest LOD with `error < d * lodTarget / scale` where `lodTarget = 2 * pixelThreshold / (viewportHeight * |P11|)`.
4. **Pack & Decode Meshlets Without Hardware Mesh Shaders (WebGPU Ready):** Store `24`-byte `Meshlet` descriptors plus one flat `uint32` payload stream (paired `uint16` deltas low-half first when span `< 65,536`, else `uint32` deltas, followed by zero-padded `uint8` corner triples). On WebGPU, keep the per-LOD index spans or emit indirect indexed draw ranges per surviving meshlet from compute culling.

## Performance Budget, Trade-offs & Verification

- **Memory & Reduction Budget:** On a `1024 × 1024` viewport aliasing raster depth as mip `0`, the Hi-Z chain adds **349,525 floats (~1.33 MiB)** across upper levels. Persistent visibility history takes `4N + 4 * ceil(S / 32)` bytes for `N` draws and `S` meshlet slots. Packed `64`-vertex / `96`-triangle meshlets occupy **440 bytes** with 16-bit short refs (or **568 bytes** with 32-bit refs) excluding shared vertices; LOD selection runs at most 7 scalar comparisons per visible draw.
- **Common Pitfalls:**
  - *False popping / missing geometry:* Almost always caused by mismatched Y-flip between projection and Hi-Z sampling, dropped odd-dimension border texels, missing inter-mip barriers, or overflowing indirect command buffers silently dropping late draws.
  - *Partial workgroup lane reads:* In upstream `meshlet.task.glsl`, guard metadata reads for out-of-bounds workgroup lanes while ensuring every lane still participates in workgroup barriers.
  - *Discrete LOD popping:* Without hysteresis or screen-space dithering, instances hovering near a threshold can oscillate across frames.
- **Verification Checklist:**
  - *Hi-Z Occlusion Fixture:* On an `8 × 8` viewport (`P00 = P11 = 1, near = 1`), test an unseen sphere at `(0, 0, 9), r = 1` (projects to pixels `[3.5, 4.5]`, querying mip 1 cells `(1,1)..(2,2)`): against uniform early depth `0.25`, `nearestDepth = 0.125 < 0.25` must reject (`emit = 0, history = 0`); clearing pixel `(3, 3)` to `0` must emit `1` late command and write `history = 1`. Also assert a `5 × 3` depth image with `0` at `(4, 2)` reduces to root `0.0`, and verify zero missing nearer pixels against an unculled depth buffer.
  - *Meshlet LOD Fixture:* With `viewCenter = (0, 0, 10), scaledRadius = 2, scale = 2, lodTarget = 1/64`, assert `d = 8, threshold = 1/16`, errors `[0, 1/32, 1/16]` select LOD `1` strictly, and meshlet refs `[100, 105, 102]` (`meshVertexOffset = 1000`, corners `[0, 2, 1]`) pack to exact words `[0x00050000, 0x00000002, 0x00010200]` decoding to shared vertices `[1100, 1102, 1105]`. Verify short-vs-long threshold at spans `65,535` vs. `65,536`.

## Source & Licensing

- **Repository:** [zeux/niagara](https://github.com/zeux/niagara)
- **License:** MIT — permissive for commercial and indie games; preserve the upstream copyright and license notice.
