---
title: GMShaders Radiance Cascades
tagline: Public-domain 2D Radiance Cascades global illumination shaders featuring direction-first atlases and bilinear reprojection fixes.
kind: library
category: rendering-lighting
platforms:
  - universal
  - webgl
  - webgpu
tags:
- radiance-cascades
- global-illumination
- 2d-lighting
- sdf
- shaders
- webgpu-port
- rendering
license: Unlicense
repo_url: https://github.com/Yaazarai/GMShaders-Radiance-Cascades
demo_url: ""
image_url: https://github.com/user-attachments/assets/b117e3ec-65f9-4565-886b-7a1df3b34b9d
install_cmd: git clone https://github.com/Yaazarai/GMShaders-Radiance-Cascades.git
author:
  github: Yaazarai
  name: Yaazarai (GMShaders)
  url: https://github.com/Yaazarai
agent_prompt: |
  You are helping integrate or port Yaazarai/GMShaders-Radiance-Cascades (public-domain Unlicense) 2D Radiance Cascades global illumination into a WebGPU/WGSL, Three.js, Canvas/WebGL, or native 2D renderer.

  1. Read the upstream README and Unlicense dedication at https://github.com/Yaazarai/GMShaders-Radiance-Cascades first.
  2. Inspect these exact fragment shaders and symbols:
     - RadianceCascades-Optimized/shaders/Shd_RadianceCascades/Shd_RadianceCascades.fsh (`cascadeTexelInfo`, `clampedUVN1`)
     - RadianceCascades-Optimized/shaders/Shd_RadianceCascades_BilinearFix/Shd_RadianceCascades_BilinearFix.fsh (`mergeNearestProbe`, `ray_start`)
     - RadianceCascades-Optimized/shaders/Shd_RadianceCascades_NearestFix/Shd_RadianceCascades_NearestFix.fsh (`probeN1`)
     - RadianceCascades-Optimized/shaders/Shd_RadianceCascades_InterlacedFix/Shd_RadianceCascades_InterlacedFix.fsh (`getInterlacedProbes`, `offset`)
     - RadianceCascades/shaders/Shd_RadianceIntervals/Shd_RadianceIntervals.fsh (`marchInterval_VanillaBranch`)
  3. Ask the user before adding render targets or modifying existing 2D lighting/post-processing pipelines.
  4. Preserve the direction-first atlas layout (`a = 2^c`, tile extent `P = A / a`, axis divisible by `2^(C-1)`), coarse-to-fine ping-pong merging (`C-1` down to `0`), interval bounds `S = B*(4^c - 1)/3` and `L = B*4^c`, explicit accumulator zero-initialization, and UV bounds checks before sampling. Start with NearestFix, then upgrade to BilinearFix if probe-block artifacts appear.
  5. Verify with a 2-level bilinear fixture: `A=(16,16), s=2, B=4, p=(2,2)` -> `O=(5,5), S=0, E=4, b=(0,0)`, bilinear weights `0.75, 0.75`; force all connecting traces to miss and set coarse probe `(0,0)` to `(1,0,0,1)` (others `0`) across all direction tiles -> assert finest output `((1/16)^(1/2.2), 0, 0, 1)` within `1e-5`, opaque black when traces hit black, and interior reprojected endpoints matching next-level ray starts within `1e-5` px.
verify_note: Reviewed Yaazarai/GMShaders-Radiance-Cascades direction-first baseline, BilinearFix, NearestFix, and InterlacedFix fragment shaders.
capabilities:
  - global-illumination
  - real-time-gi
  - lighting-post-processing
  - webgpu-optimization
search_terms:
  - radiance cascades GI
  - 2D 3D global illumination
  - real-time bounce lighting
  - photorealistic lighting
technology:
  - GLSL
  - WGSL
  - WebGPU
threejs_integration: reference
feature_compat:
  radiance-cascades: requires-port
related:
  - rtxgi
  - directed-lighting
  - voxel-cone-tracing
  - rtxdi
---

> Open-source project by **[Yaazarai](https://github.com/Yaazarai)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Real-time 2D global illumination with soft colored shadows, emissive neon signs, and crisp occluders used to require noisy Monte Carlo raymarching plus heavy temporal denoisers. **GMShaders Radiance Cascades** (dedicated to the public domain under the **Unlicense**) implements Alexander Sannikov's **Radiance Cascades** algorithm in clean, direction-first fragment shaders—including the crucial **Bilinear, Nearest, and Interlaced reprojection fixes** that eliminate ringing and light-leaking artifacts around thin walls.

For 2D/2.5D browser WebGPU games, top-down tactics levels, stylized UI lighting, or prototyping multi-cascade GI techniques for **Directed Lighting**, these compact shaders give noise-free, fixed-cost 2D GI in just a handful of ping-pong passes.

## Technical Architecture & Key Source Files

Instead of storing angular rays grouped per spatial probe, the optimized shaders pack a **direction-first atlas** where every cascade level writes the exact same atlas resolution $A$:

- **Direction-First Atlas & Baseline Merge:** [`Shd_RadianceCascades.fsh`](https://github.com/Yaazarai/GMShaders-Radiance-Cascades/blob/355b2a48e50d4edcf7a75a3da95f220b8d07790c/RadianceCascades-Optimized/shaders/Shd_RadianceCascades/Shd_RadianceCascades.fsh#L11-L51) (`cascadeTexelInfo`, [`clampedUVN1`](https://github.com/Yaazarai/GMShaders-Radiance-Cascades/blob/355b2a48e50d4edcf7a75a3da95f220b8d07790c/RadianceCascades-Optimized/shaders/Shd_RadianceCascades/Shd_RadianceCascades.fsh#L54-L85)) partitions level $c$ ($a = 2^c$) into an $a \times a$ grid of direction tiles, each holding a $P \times P$ spatial probe grid ($P = A / a$). Moving one level coarser doubles probe spacing and quadruples direction count, keeping total texel count constant. Each texel marches 4 subrays over geometric intervals $S = B(4^c - 1)/3$ and $L = B \cdot 4^c$ through a 16-bit RG-packed pixel distance field ($d = R + \frac{1}{255}G$, step $= d \cdot |R_{\text{render}}|$), merging misses with the next coarser level's tile.
- **Reprojection Variants Eliminating Penumbra Ringing:** Standard baseline merging extends intervals by the coarse diagonal and blurs visibility before merging, causing light leaks. Three reprojection passes bend each subray from its fine centerline start $O + S v$ directly to the exact start $Q + E u$ of its corresponding coarse direction, resolving visibility per coarse probe *before* blending:
  - **Bilinear Fix (highest quality):** [`Shd_RadianceCascades_BilinearFix.fsh`](https://github.com/Yaazarai/GMShaders-Radiance-Cascades/blob/355b2a48e50d4edcf7a75a3da95f220b8d07790c/RadianceCascades-Optimized/shaders/Shd_RadianceCascades_BilinearFix/Shd_RadianceCascades_BilinearFix.fsh#L11-L44) (`mergeNearestProbe`, [`ray_start`](https://github.com/Yaazarai/GMShaders-Radiance-Cascades/blob/355b2a48e50d4edcf7a75a3da95f220b8d07790c/RadianceCascades-Optimized/shaders/Shd_RadianceCascades_BilinearFix/Shd_RadianceCascades_BilinearFix.fsh#L48-L104)) traces to all 4 surrounding coarse probes per subray and bilinearly blends resolved radiance using weights $0.25 + 0.5(p - (2b + 1))$.
  - **Nearest Fix (4× fewer traces):** [`Shd_RadianceCascades_NearestFix.fsh`](https://github.com/Yaazarai/GMShaders-Radiance-Cascades/blob/355b2a48e50d4edcf7a75a3da95f220b8d07790c/RadianceCascades-Optimized/shaders/Shd_RadianceCascades_NearestFix/Shd_RadianceCascades_NearestFix.fsh#L39-L84) (`probeN1`) connects each subray to one coarse probe $q = \lfloor p/2 \rfloor$.
  - **Interlaced Fix (smooth at 1× trace cost):** [`Shd_RadianceCascades_InterlacedFix.fsh`](https://github.com/Yaazarai/GMShaders-Radiance-Cascades/blob/355b2a48e50d4edcf7a75a3da95f220b8d07790c/RadianceCascades-Optimized/shaders/Shd_RadianceCascades_InterlacedFix/Shd_RadianceCascades_InterlacedFix.fsh#L39-L52) (`getInterlacedProbes`, [`offset`](https://github.com/Yaazarai/GMShaders-Radiance-Cascades/blob/355b2a48e50d4edcf7a75a3da95f220b8d07790c/RadianceCascades-Optimized/shaders/Shd_RadianceCascades_InterlacedFix/Shd_RadianceCascades_InterlacedFix.fsh#L75-L105)) selects one of the four coarse offsets via spatial phase $(2p_x + p_y) \bmod 4$.
- **Reference Interval Marcher:** [`Shd_RadianceIntervals.fsh`](https://github.com/Yaazarai/GMShaders-Radiance-Cascades/blob/355b2a48e50d4edcf7a75a3da95f220b8d07790c/RadianceCascades/shaders/Shd_RadianceIntervals/Shd_RadianceIntervals.fsh#L28-L84) (`marchInterval_VanillaBranch`) provides a standalone probe-first interval tracer for educational comparison (not required by the direction-first pipeline).

## Integration & Implementation Playbook

1. **Generate Matching Emissive & Pixel-Metric SDF Inputs:** Render your 2D scene emitters/occluders (linearized via $\text{RGB}^{2.2}$ on hit) and compute an unsigned 2D Jump Flooding Algorithm (JFA) distance field normalized by the render diagonal `length(renderSize)` (0 inside occluders), packed into RG or stored directly in an `R16F`/`R32F` target in WebGPU.
2. **Enforce Atlas Divisibility & Ping-Pong Ordering:** Choose cascade count $C$, base spacing $s$, base interval $B$, and atlas extent $A$ divisible by $2^{C-1}$ on both axes (a crisp bring-up setup is `64×64` render, `32×32` atlas, `C = 4`, `s = 2 px`, `B = 4 px`). Allocate two `RGBA16F` ping-pong atlases and execute passes strictly **coarse-to-fine** from $c = C - 1$ down to `0`, keeping the completed coarse buffer immutable while level $c$ samples it.
3. **Clamp Within Direction Tiles & Harden Edge Handling:** Compute coarse tile origin $P' \cdot (j \bmod 2a,\; \lfloor j / (2a) \rfloor)$ with $P' = P / 2$, clamping lookups strictly to $[0.5, P' - 0.5]$ inside the tile so hardware filtering never bleeds across adjacent angular directions. Always zero-initialize your shader accumulator explicitly, treat zero-length segments as misses, reject UVs outside $[0, 1)^2$ before sampling, and apply inverse gamma (`pow(rgb, 1/2.2)`, `alpha = 1`) only on level `0`.
4. **Pick the Right Variant for Your Frame Budget:** Bring up **NearestFix** first to verify tile addressing and SDF marching, upgrade to **BilinearFix** if probe-block silhouettes appear around sharp point lights, or pair **InterlacedFix** with light spatial filtering for mobile/integrated GPUs.

## Performance Budget, Trade-offs & Verification

- **Trace Count & VRAM:** For $N$ atlas texels and $C$ cascades, Baseline, Nearest, and Interlaced launch **$4NC$** raymarch intervals per frame; Bilinear launches **$16NC$** (e.g., at $32 \times 32$ and $C = 4$: `16,384` vs. `65,536` traces, with just **16 KiB** for two `RGBA16F` atlases). Actual GPU time depends heavily on SDF step counts near thin walls, so benchmark on empty, cluttered, and thin-wall test scenes.
- **Common Pitfalls:**
  - *Colored angular seams across the screen:* Linear texture filtering bled across neighboring direction tiles; verify per-tile clamp bounds (and note the baseline clamp fails if a coarse tile shrinks to 1×1).
  - *Subtle edge light leaks:* At outer screen boundaries, shaders clamp the coarse lookup index without clamping geometric target coordinates; pad your render/SDF margin if edge accuracy matters.
  - *Checkerboard patterns:* Expected side effect of `InterlacedFix`'s 2×2 phase pattern when unfiltered; cross-check against `NearestFix` and `BilinearFix`.
- **Verification Harness:**
  - *2-level bilinear fixture:* Set $A = (16, 16)$, $s = 2$, $B = 4$, probe $p = (2, 2)$ on level `0` → $O = (5, 5)$, $S = 0$, $E = 4$, base $b = (0, 0)$, bilinear weights `(0.75, 0.75)`. Force all connecting traces to miss, and set coarse probe `(0, 0)` to `(1, 0, 0, 1)` (all other probes `0`) across every direction tile. Probe `(0, 0)` contributes $0.25^2 = 1/16$ per subray, so exact level-0 output must equal **`((1/16)^(1/2.2), 0, 0, 1)`** within `1e-5`.
  - *Marcher & geometry assertions:* Force every connecting trace to hit opaque black and require `(0, 0, 0, 1)`; confirm a first SDF advance equal to segment length misses even at the hit threshold; confirm sampling `UV.x == 1.0` misses; fill each coarse direction tile with a unique color to verify tile addressing; and assert interior reprojected ray endpoints match the next cascade's stored-direction ray start within `1e-5` pixels.

## Source & Licensing

- **Repository:** [https://github.com/Yaazarai/GMShaders-Radiance-Cascades](https://github.com/Yaazarai/GMShaders-Radiance-Cascades)
- **License:** **Unlicense** — dedicated to the public domain; completely unrestricted for commercial and open-source games, shader ports, and educational use.
