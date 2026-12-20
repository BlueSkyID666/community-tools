---
title: XeGTAO
tagline: Intel's Ground-Truth Ambient Occlusion (GTAO) compute pipeline with depth prefiltering, horizon integration, and edge-aware denoising.
kind: library
category: rendering-lighting
platforms:
  - cpp
tags:
  - ambient-occlusion
  - gtao
  - hlsl
  - wgsl
  - compute-shaders
  - lighting
  - post-processing
license: MIT
repo_url: https://github.com/GameTechDev/XeGTAO
demo_url: ""
image_url: https://raw.githubusercontent.com/GameTechDev/XeGTAO/master/Images/exterior-assao-medium-vs-gtao-high.png
install_cmd: git clone https://github.com/GameTechDev/XeGTAO.git
author:
  github: GameTechDev
  name: Intel GameTechDev
  url: https://github.com/GameTechDev
agent_prompt: |
  Integrate or port GameTechDev/XeGTAO's Ground-Truth Ambient Occlusion compute pipeline into this WebGPU/Three.js or native rendering stack.
  1. Read the upstream README and MIT LICENSE at https://github.com/GameTechDev/XeGTAO first.
  2. Inspect the core reference files: `Source/Rendering/Shaders/XeGTAO.h` (`GTAOSettings`, `GTAOUpdateConstants`), `Source/Rendering/Shaders/XeGTAO.hlsli` (`XeGTAO_DepthMIPFilter`, `XeGTAO_CalculateEdges`, `XeGTAO_MainPass`, `XeGTAO_Denoise`, `XeGTAO_ComputeViewspaceNormal`, `XeGTAO_OutputWorkingTerm`), `Source/Rendering/Shaders/vaGTAO.hlsl` (`LoadNormal`), and `Source/Rendering/Effects/vaGTAO.cpp` (`Compute`, `m_hilbertLUT`).
  3. Ask the user before adding dependencies or overwriting files; confirm whether they need a direct HLSL integration or a WGSL/GLSL compute port for WebGPU/WebGL 2, and whether to start with scalar visibility before adding bent normals.
  4. Preserve point-clamp depth sampling, positive-forward view-space Z reconstruction, 2-bit packed LRTB depth-edge masks, and the `1/1.5` working-term encoding that is rescaled by `1.5` strictly on the final denoise pass.
  5. Verify with analytic unit tests: check the depth-mip reduction `[10, 10, 8.5, 7]` (`R=8/3, f=0.5`) yields `9.7` within `1e-5`; verify center `Z=10` with LRTB `[9, 10, 10, 10]` packs edge byte `63`; confirm a constant working byte `120` stays `120` on intermediate passes and becomes `180` on the final pass; test non-multiple-of-16 viewports (e.g., `17x19`) for clean boundary writes.
verify_note: Reviewed GameTechDev/XeGTAO depth prefilter, horizon integration, bent-normal moment accumulation, and edge-preserving denoiser.
capabilities:
  - lighting-post-processing
  - global-illumination
  - reflections
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
search_terms:
  - photorealistic lighting
  - real-time rendering
  - cinematic lighting
  - post-processing
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
  - ambient occlusion
  - gtao
technology:
  - C++
  - WGSL
  - HLSL
threejs_integration: reference
related:
  - kajiya
  - zetaray
  - charactergen
  - unityurptoonlitshaderexample
---

> Open-source project by **[GameTechDev](https://github.com/GameTechDev)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Screen-space ambient occlusion grounds characters, props, and architecture in indirect light—but naive SSAO either blurs across object silhouettes into muddy halos or burns frame budget with dozens of random depth taps. **XeGTAO** is Intel's production reference implementation of **Ground-Truth Ambient Occlusion (GTAO)**, engineered around three tightly coupled compute passes: a farthest-favoring 5-level view-space depth pyramid, analytical horizon-angle integration with Hilbert-curve spatial noise, and a fast depth-edge-aware bilateral denoiser (with optional view-space bent normals).

For **Directed Lighting** pipelines and Three.js/WebGPU renderers targeting crisp, physically grounded contact shadows on indie frame budgets, XeGTAO translates cleanly from HLSL compute shaders into WGSL with minimal memory overhead and predictable quality presets.

## Technical Architecture & Key Source Files

XeGTAO is organized as a portable HLSL header (`XeGTAO.hlsli`), a C/C++ constant helper (`XeGTAO.h`), entry-point bindings (`vaGTAO.hlsl`), and a host orchestrator (`vaGTAO.cpp`):

- **Depth pyramid prefiltering:** [`XeGTAO_DepthMIPFilter`](https://github.com/GameTechDev/XeGTAO/blob/a5b1686c7ea37788eeb3576b5be47f7c03db532c/Source/Rendering/Shaders/XeGTAO.hlsli#L578-L637) converts hardware depth to positive view-space $Z$ and builds mip levels 0–4 inside 16×16 tiles using 8×8 compute groups and shared memory. Each 2×2 reduction weights texels by proximity to the *farthest* neighbor $M$ (`saturate((r - (M - Z)) / (f * r))` with $r = 0.75 R$), keeping foreground silhouettes from bleeding into background depth mips.
- **Depth-edge encoding & optional normal reconstruction:** [`XeGTAO_CalculateEdges`](https://github.com/GameTechDev/XeGTAO/blob/a5b1686c7ea37788eeb3576b5be47f7c03db532c/Source/Rendering/Shaders/XeGTAO.hlsli#L103-L160) evaluates both raw and slope-compensated left/right/top/bottom depth differences and packs four 2-bit connectivity weights into a single `R8_UNORM` byte (decoded via [`XeGTAO_UnpackEdges`](https://github.com/GameTechDev/XeGTAO/blob/a5b1686c7ea37788eeb3576b5be47f7c03db532c/Source/Rendering/Shaders/XeGTAO.hlsli#L639-L696)). When a G-buffer normal map ([`LoadNormal`](https://github.com/GameTechDev/XeGTAO/blob/a5b1686c7ea37788eeb3576b5be47f7c03db532c/Source/Rendering/Shaders/vaGTAO.hlsl#L52-L85)) is absent, [`XeGTAO_ComputeViewspaceNormal`](https://github.com/GameTechDev/XeGTAO/blob/a5b1686c7ea37788eeb3576b5be47f7c03db532c/Source/Rendering/Shaders/XeGTAO.hlsli#L829-L854) reconstructs normals using edge-weighted neighbor cross products.
- **Horizon slice integration & bent normals:** [`XeGTAO_MainPass`](https://github.com/GameTechDev/XeGTAO/blob/a5b1686c7ea37788eeb3576b5be47f7c03db532c/Source/Rendering/Shaders/XeGTAO.hlsli#L245-L287) projects the surface normal into each rotated slice plane ([`projectedNormalVec`](https://github.com/GameTechDev/XeGTAO/blob/a5b1686c7ea37788eeb3576b5be47f7c03db532c/Source/Rendering/Shaders/XeGTAO.hlsli#L366-L414)), steps outward at mip levels picked from offset length minus mip bias ([`mipLevel`](https://github.com/GameTechDev/XeGTAO/blob/a5b1686c7ea37788eeb3576b5be47f7c03db532c/Source/Rendering/Shaders/XeGTAO.hlsli#L416-L442), [`horizonCos0`](https://github.com/GameTechDev/XeGTAO/blob/a5b1686c7ea37788eeb3576b5be47f7c03db532c/Source/Rendering/Shaders/XeGTAO.hlsli#L458-L507)), integrates visible cosine-weighted arcs ([`localVisibility`](https://github.com/GameTechDev/XeGTAO/blob/a5b1686c7ea37788eeb3576b5be47f7c03db532c/Source/Rendering/Shaders/XeGTAO.hlsli#L531-L562)), and optionally accumulates bent-normal moments rotated into view space via [`XeGTAO_RotFromToMatrix`](https://github.com/GameTechDev/XeGTAO/blob/a5b1686c7ea37788eeb3576b5be47f7c03db532c/Source/Rendering/Shaders/XeGTAO.hlsli#L211-L243). Output encodes visibility divided by `1.5` in [`XeGTAO_OutputWorkingTerm`](https://github.com/GameTechDev/XeGTAO/blob/a5b1686c7ea37788eeb3576b5be47f7c03db532c/Source/Rendering/Shaders/XeGTAO.hlsli#L170-L206) to avoid clipping during multi-bounce brightening.
- **Edge-preserving denoise & host dispatch:** [`XeGTAO_Denoise`](https://github.com/GameTechDev/XeGTAO/blob/a5b1686c7ea37788eeb3576b5be47f7c03db532c/Source/Rendering/Shaders/XeGTAO.hlsli#L704-L755) blends a 3×3 neighborhood weighted by bidirectional cardinal and two-leg diagonal edge products, restoring the `1.5×` scale strictly on the last pass. Host dispatch, constant packing, and the 64×64 Hilbert LUT live in [`GTAOSettings`](https://github.com/GameTechDev/XeGTAO/blob/a5b1686c7ea37788eeb3576b5be47f7c03db532c/Source/Rendering/Shaders/XeGTAO.h#L101-L159), [`GTAOUpdateConstants`](https://github.com/GameTechDev/XeGTAO/blob/a5b1686c7ea37788eeb3576b5be47f7c03db532c/Source/Rendering/Shaders/XeGTAO.h#L163-L198), and [`vaGTAO.cpp`](https://github.com/GameTechDev/XeGTAO/blob/a5b1686c7ea37788eeb3576b5be47f7c03db532c/Source/Rendering/Effects/vaGTAO.cpp#L239-L401).

## Integration & Implementation Playbook

1. **Match depth, UV, and view-space conventions:** Reconstruct linear positive-forward depth $Z = A / (B - d)$ and view position $Z \cdot ((2u - 1)\tan(\text{FOV}_x/2), (1 - 2v)\tan(\text{FOV}_y/2), 1)$ with integer pixel coordinates and Y-down UVs. Keep depth gathers and horizon taps on a point-clamp sampler, while reconstructing offset positions from the unclamped offset UV.
2. **Allocate reusable intermediate textures:** Maintain one 5-level float depth pyramid (`R16F` or `R32F`), one `R8_UNORM` packed edge texture, and two ping-pong working AO buffers, reallocating only on viewport resize or scalar/bent-normal mode switch.
3. **Start with FP32 scalar visibility and exact `acos`:** In a WebGPU/WGSL port, bring up scalar AO first with exact clamped `acos`, zero-delta guards, explicit partial-tile bounds checks, and `passCount = max(1, denoisePasses)`. Compute the 64×64 Hilbert index arithmetically if you want to avoid uploading a LUT texture, and freeze the 64-frame temporal sequence offset when TAA is off.
4. **Apply defaults and presets cleanly:** Use `radius = 0.5`, `radiusMultiplier = 1.457` ($R = 0.7285$), `falloffRange = 0.615`, `sampleDistributionPower = 2.0`, `finalValuePower = 2.2`, `mipBias = 3.30`, and slice/step presets `1/2` (Low), `2/2` (Medium), `3/3` (High), or `9/3` (Ultra).
5. **Composite onto indirect diffuse only:** Decode the final output byte (`ao / 255.0`) and modulate ambient/IBL diffuse irradiance—never multiply direct sun or point lights by screen-space AO.

## Performance Budget, Trade-offs & Verification

- **Bandwidth & sample budget:** The High preset (`3` slices × `3` steps × 2 directions) issues 18 mip-filtered horizon depth fetches plus 2 depth gathers per pixel; each denoise pass processes two horizontal pixels per thread with 7 texture gathers. Working GPU memory (with FP16 depth pyramid + R8 edges + 2× scalar ping-pong) is roughly **5.66 bytes/pixel** (~11.7 MB at 1080p); bent normals add ~6 bytes/pixel.
- **Common pitfalls:** Forgetting to restore the `1.5×` multiplier on the final denoise pass leaves the entire scene ~33% too dark. Reversing LRTB bit-shift order (`6, 4, 2, 0`) or feeding world-space instead of view-space normals causes glowing halos along silhouettes. Omitting compute write-bounds guards leaves uninitialized strips on non-multiple-of-16 viewports.
- **Verification checks:**
  - *Depth mip & edge fixtures:* With $R = 8/3$ and $f = 0.5$, a 2×2 block `[10, 10, 8.5, 7]` has weights `[1, 1, 0.5, 0]` and must reduce to `9.7` within `1e-5`. Center $Z = 10$ with LRTB `[9, 10, 10, 10]` must produce quantized edges `[0, 3, 3, 3]` and packed byte `63`.
  - *Open-sky & final rescale checks:* For an isolated unoccluded slice with $P = V$ and $\rho \ge 10$, both horizon arcs must integrate to `0.5`. Passing a constant working byte of `120` into the denoiser must emit `120` on intermediate passes and `180` on the final write.
  - *Viewport & Hilbert checks:* Dispatch on a `17×19` target and confirm every pixel writes cleanly with zero out-of-bounds stores; verify direct Hilbert indexing matches a 64×64 LUT across all 4,096 entries and wraps cleanly at frame 64.

## Source & Licensing

- **Repository:** [GameTechDev/XeGTAO](https://github.com/GameTechDev/XeGTAO)
- **License:** MIT — permissive for commercial, open-source, and browser/WebGPU game integrations and ports.
