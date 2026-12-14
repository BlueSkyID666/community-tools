---
title: Magpie
tagline: Compute-driven frame-graph and HLSL post-processing suite with FSR EASU/RCAS upscaling, SSIM downsampling, free-scale xBRZ, and duplicate-frame skipping.
kind: tool
category: textures-materials
tags:
  - hlsl
  - upscaling
  - pixel-art
  - frame-graph
  - fsr
  - xbrz
  - post-processing
  - compute-shaders
license: GPL-3.0
repo_url: https://github.com/Blinue/Magpie
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/Blinue/Magpie.git
author:
  github: Blinue
  name: Blinue
  url: https://github.com/Blinue
verify_note: Reviewed Blinue/Magpie compute effect pipeline, duplicate-frame detector, SSIM downscaler, FSR EASU/RCAS, and free-scale xBRZ HLSL shaders.
agent_prompt: |
  You are helping a game developer study, adapt, or cleanly re-implement techniques from Blinue/Magpie (https://github.com/Blinue/Magpie).
  1. Read the repository README and GPL-3.0 LICENSE first. Warn the user explicitly about GPL-3.0 copyleft obligations before copying code into a closed-source or permissively licensed game; offer to write a clean-room WGSL/GLSL/HLSL port of the underlying algorithms if their project uses a different license.
  2. Inspect the relevant source files for the user's goal:
     - Duplicate-frame suppression: src/Magpie.Core/FrameSourceBase.cpp, src/Magpie.Core/shaders/DuplicateFrameCS.hlsl, src/Magpie.Core/Renderer.cpp
     - Declarative compute effect graph: src/Magpie.Core/include/EffectDesc.h, src/Magpie.Core/EffectCompiler.cpp, src/Magpie.Core/EffectDrawer.cpp
     - Five-pass SSIM downscaler: src/Effects/SSimDownscaler.hlsl
     - Spatial upscaling (EASU + RCAS): src/Effects/FSR/FSR_EASU.hlsl, src/Effects/FSR/FSR_RCAS.hlsl
     - Free-scale xBRZ pixel-art filter: src/Effects/xBRZ/xBRZ_Freescale.hlsl
  3. Ask before adding dependencies or modifying existing renderer/post-processing files.
  4. Preserve exact pixel-center mapping ((idx + 0.5) / extent), clamp-to-edge sampling, intermediate precision formats (RGBA16F vs RGBA8 UNORM), and explicit pass barriers.
  5. Verify with deterministic small-grid fixtures: edge-texel RGB mutation tests for duplicate detection, constant-color and 90-degree-rotated diagonal tests for xBRZ, flat-field/variance checks for SSIM, and float64 reference parity for EASU/RCAS.
---

> Open-source project by **[Blinue](https://github.com/Blinue)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Whether you are shipping a crisp retro pixel-art game at arbitrary viewport aspect ratios, downsampling supersampled renders for Directed Workbench captures, or squeezing extra frame budget out of a WebGPU/Three.js post-processing stack on integrated GPUs, high-quality image resampling matters. **Magpie** is a Windows window-scaling engine whose C++ runtime and HLSL shader library package five battle-tested, compute-first image processing techniques in clean, readable source files.

For Directed Games engineers and AI coding agents, Magpie serves as both a production desktop tool and a rich shader engineering reference:
- Its declarative compute effect chain shows how to compile multi-pass post-processing graphs with automatic output-size resolution and conditional bicubic fallback.
- Its standalone HLSL kernels—**EASU + RCAS spatial upscaling**, **five-pass SSIM perceptual downsampling**, **free-scale xBRZ pixel-art contour reconstruction**, and **GPU duplicate-frame suppression**—translate directly into WebGPU/WGSL compute passes or Three.js render-target chains without needing motion vectors or temporal history buffers.

## Technical Architecture & Key Source Files

Magpie separates host frame orchestration (`Magpie.Core`) from self-contained multi-pass HLSL effects (`src/Effects`), executing even fragment-style filters through compute dispatches.

### Duplicate Frame Suppression (Compute Texture Comparison)

Before invoking an expensive upscaling chain, Magpie compares the newly captured frame against a retained GPU snapshot and short-circuits effect execution when every RGB texel matches.

- **Compute diff kernel** ([DuplicateFrameCS.hlsl](https://github.com/Blinue/Magpie/blob/3f421b58f11ade67221ec9bdb5e303cafa0b525b/src/Magpie.Core/shaders/DuplicateFrameCS.hlsl#L2-L35)): Launches `ceil(width / 16) × ceil(height / 16)` workgroups of `8 × 8` threads. Each thread owns a `2 × 2` footprint anchored at `(16*gx + 2*tx, 16*gy + 2*ty)`, gathering R, then G, then B via point-clamp sampling at `((anchorX + 1)/width, (anchorY + 1)/height)`. Alpha is intentionally ignored. Any mismatch writes `1` to a cleared `R32_UINT` flag so other threads can bail early.
- **Adaptive check/skip state machine & render gating** ([FrameSourceBase.cpp](https://github.com/Blinue/Magpie/blob/3f421b58f11ade67221ec9bdb5e303cafa0b525b/src/Magpie.Core/FrameSourceBase.cpp#L15-L339), [Renderer.cpp](https://github.com/Blinue/Magpie/blob/3f421b58f11ade67221ec9bdb5e303cafa0b525b/src/Magpie.Core/Renderer.cpp#L873-L1061)): Supports `Always` and `Dynamic` modes. In `Dynamic` mode, an initial checking budget of `16` decrements on changed frames and backs off into exponentially growing skip windows (length `1` up to `16`), resetting immediately upon detecting a duplicate. A zero CPU readback flips `NewFrame` to `Waiting`, letting the renderer reuse its previous scaled texture.

### Declarative Compute Frame & Effect Graphs

Magpie compiles numbered effect passes into bytecode blobs ahead of time, instantiates device compute shaders inside `EffectDrawer`, and wires inter-effect textures in declaration order.

- **Manifest compiler & PS-on-CS wrapper** ([EffectDesc.h](https://github.com/Blinue/Magpie/blob/3f421b58f11ade67221ec9bdb5e303cafa0b525b/src/Magpie.Core/include/EffectDesc.h#L69-L107), [EffectCompiler.cpp](https://github.com/Blinue/Magpie/blob/3f421b58f11ade67221ec9bdb5e303cafa0b525b/src/Magpie.Core/EffectCompiler.cpp#L875-L1789)): Enforces contiguous pass numbering starting at `1`, zero-based `IN`/`OUT` slot mapping, no read/write aliasing within a pass, and exclusive final-pass writes to `OUTPUT`. Pixel-shader-style (`PSStyle`) passes compile to `64 × 1 × 1` compute groups covering `16 × 16` tiles—each lane visits four `8 × 8`-spaced quadrant pixels with bounds guards and normalized `(pixel + 0.5) / extent` UVs.
- **Resource sizing, execution & conditional Bicubic tail** ([EffectDrawer.cpp](https://github.com/Blinue/Magpie/blob/3f421b58f11ade67221ec9bdb5e303cafa0b525b/src/Magpie.Core/EffectDrawer.cpp#L62-L630), [Renderer.cpp](https://github.com/Blinue/Magpie/blob/3f421b58f11ade67221ec9bdb5e303cafa0b525b/src/Magpie.Core/Renderer.cpp#L540-L1060)): Resolves `Normal`, `Absolute`, `Fill`, and `Fit` scaling policies using `lround`, reallocating only affected textures and views on resize while reusing compiled shaders. Automatically appends a Catmull-Rom (`B = 0, C = 0.5`) bicubic tail whenever windowed output mismatches target dimensions or fullscreen output overflows either axis.

### Five-Pass SSIM Perceptual Downsampling

Standard box or bilinear downscaling softens micro-contrast on high-res textures and supersampled captures. Magpie's SSIM downscaler restores local contrast without oversharpening flat regions.

- **Baseline cubic & second-moment passes** ([SSimDownscaler.hlsl](https://github.com/Blinue/Magpie/blob/3f421b58f11ade67221ec9bdb5e303cafa0b525b/src/Effects/SSimDownscaler.hlsl#L9-L190)): Pass 1 builds a sharp cubic baseline `P` (`C = 0.75`, stored in `RGBA8 UNORM`) using four explicit corner loads and five bilinear taps. Passes 2 and 3 separably downsample squared source RGB (`L2` at `Wi × Ho`, then `Q` at `Wo × Ho` in `RGBA16F`) with a bounded `C = 0.5` cubic kernel.
- **Local variance gain & affine reconstruction** ([SSimDownscaler.hlsl](https://github.com/Blinue/Magpie/blob/3f421b58f11ade67221ec9bdb5e303cafa0b525b/src/Effects/SSimDownscaler.hlsl#L192-L380)): Pass 4 computes `3 × 3` `[1, 2, 1] / 4` weighted averages of `P`, `P²`, and `Q`, derives Rec.709 luma variances `Sl` and `Sh`, and stores mean RGB plus scalar contrast gain `r` (`clamp(Sh/Sl, 0, 1)` when `Sl > Sh`, else `oversharp * sqrt((Sh + n)/(Sl + n))` with `n = 10/255²`) into `RGBA16F`. Pass 5 applies neighborhood-averaged affine correction `A(m) + A(r) * P - A(r * m)`, guaranteeing exact preservation on constant regions.

### Spatial Image Upscaling (FSR EASU + RCAS)

A pure-spatial, single-frame upscaler ideal for WebGPU games that want crisp resolution scaling without wiring motion vectors or TAA history buffers.

- **Edge-Adaptive Spatial Upsampling (EASU)** ([FSR_EASU.hlsl](https://github.com/Blinue/Magpie/blob/3f421b58f11ade67221ec9bdb5e303cafa0b525b/src/Effects/FSR/FSR_EASU.hlsl#L10-L470)): Maps each output center to source space `p = (i + 0.5) * src/dst - 0.5`, loads a 12-tap rounded-cross footprint, and estimates local edge direction and anisotropy strength from four inner luminance-proxy (`G + 0.5*(R+B)`) crosses. Projects tap offsets onto the steered edge basis to evaluate a negative-lobe Lanczos-like window, then clamps output RGB to the four inner taps' per-channel min/max to suppress ringing.
- **Robust Contrast Adaptive Sharpening (RCAS)** ([FSR_RCAS.hlsl](https://github.com/Blinue/Magpie/blob/3f421b58f11ade67221ec9bdb5e303cafa0b525b/src/Effects/FSR/FSR_RCAS.hlsl#L10-L237)): Samples a 5-tap axial cross at target resolution, derives a shared negative ring weight clamped to `[-3/16, 0]` across RGB channels, damps it by a local luminance noise factor, and outputs `(C + w * sum(ring)) / (1 + 4*w)` with configurable sharpness (default `0.87`).

### Stylized Pixel-Art Reconstruction (Free-Scale xBRZ)

Reconstructs smooth diagonal contours on low-resolution sprite art at any non-integer scale factor while leaving flat fills completely untouched.

- **Pass 1 — Per-texel corner classification** ([xBRZ_Freescale.hlsl](https://github.com/Blinue/Magpie/blob/3f421b58f11ade67221ec9bdb5e303cafa0b525b/src/Effects/xBRZ/xBRZ_Freescale.hlsl#L136-L273)): Evaluates a 21-tap `5 × 5` neighborhood (omitting the four outer corners) using BT.2020 YCbCr Euclidean distance (`near` threshold `< 30/255` kept distinct from exact RGB equality). Scores competing diagonals for each of the four rotated corners, promotes dominant diagonals (`3.6x` ratio), applies adjacent-corner line vetoes, detects `2.2x` shallow/steep slopes, and packs all four corners into a source-resolution `RGBA8 UNORM` metadata buffer (`class + 4*line + 16*shallow + 64*steep`).
- **Pass 2 — Analytic contour blending** ([xBRZ_Freescale.hlsl](https://github.com/Blinue/Magpie/blob/3f421b58f11ade67221ec9bdb5e303cafa0b525b/src/Effects/xBRZ/xBRZ_Freescale.hlsl#L276-L389), [xBRZ_2x.hlsl](https://github.com/Blinue/Magpie/blob/3f421b58f11ade67221ec9bdb5e303cafa0b525b/src/Effects/xBRZ/xBRZ_2x.hlsl#L59-L80)): Maps each destination center into a source cell plus fractional offset `f = frac(q) - 0.5`, reads `E`, its four axial neighbors, and metadata, then sequentially blends active contours in `BR → BL → TR → TL` order using scale-adjusted signed distance and smoothstep coverage `t²(3 - 2t)`.

## Integration & Implementation Playbook

1. **Standardize coordinate & sampling contracts**: Adopt zero-based top-left texel coordinates (`x` right, `y` down), pixel centers at `(k + 0.5) / N`, and explicit clamp-to-edge addressing when porting HLSL passes to WGSL or GLSL. Never bind data buffers like xBRZ metadata with linear filtering or sRGB decoding.
2. **Choose explicit scalar compute kernels first**: Port EASU, RCAS, SSIM, or xBRZ as straightforward one-pixel-per-invocation `f32` compute (or fragment) shaders with explicit bounds guards before adding FP16 packing or `2 × 2` quad shared-memory optimizations. (Note that Magpie's packed FP16 RCAS differs slightly from scalar RCAS in its upper limiter expression.)
3. **Add defensive branch and fallback guards**:
   - In **SSIM Pass 4**, use an explicit `if (Sl > Sh)` branch rather than a `lerp` so `Sh / Sl` never produces `0/0` NaNs on flat fills; guard zero moment-weight sums with a nearest-sample fallback.
   - In **EASU/RCAS**, treat undefined `0/0` channel-limit terms as nonbinding and fall back to bilinear RGB if the EASU weight sum is near zero (`< 1e-6`).
   - In **Duplicate Frame Detection**, use an atomic OR into the `R32_UINT` flag for portable WebGPU/Vulkan correctness, and treat any readback/map failure as `NewFrame` so frames never freeze.
4. **Enforce barriers and resize safety**: Insert write-to-read resource barriers (or distinct WebGPU render/compute pass boundaries) between every graph pass. On viewport resize, reuse compiled pipeline objects, reallocate only size-dependent textures, and avoid publishing a new chain if tail-resizer creation fails.

## Performance Budget, Trade-offs & Verification

- **Memory & fetch estimates**:
  - *Duplicate check (1080p)*: `120 × 68` workgroups (~522k threads), `~8.3 MB` for one `RGBA8` snapshot plus two 4-byte flag buffers; watch CPU readback latency on continuously moving scenes.
  - *SSIM downscaler*: `8 * Wi * Ho + 20 * Wo * Ho` bytes across four intermediates; bounded moment taps (`<= floor(4*N/M) + 1` per axis).
  - *EASU + RCAS*: One target-sized intermediate (`16 * N` bytes at `RGBA32F`, or `8 * N` at `RGBA16F`), `12` source reads per EASU pixel and `5` reads per RCAS pixel before tile/gather sharing.
  - *Free-scale xBRZ*: `4 * N_src` bytes of metadata; 21 source reads per source texel in Pass 1 and 5 source + 1 metadata read per output texel in Pass 2.
- **Common pitfalls**:
  - *Ignored alpha channel*: Duplicate detection, SSIM, EASU, RCAS, and xBRZ all output opaque alpha `1.0` and ignore input alpha—do not run them directly on transparent UI layers without preserving alpha separately.
  - *Half-texel drift or odd-size edge glitches*: Verify `(i + 0.5) * src/dst - 0.5` mapping and check every output coordinate individually in `2 × 2` quad shaders.
  - *Mirrored xBRZ diagonals or blurry flat fills*: Usually caused by linear-filtered metadata textures or swapped corner channel order (`TL, TR, BR, BL` in `RGBA`).
- **Verification checklist**:
  - **Duplicate suppression**: Mutate only alpha at the last texel `(16, 2)` of a `17 × 3` frame (expect `Waiting`), then mutate blue at `(16, 2)` (expect `NewFrame` followed by `Waiting` on repeat). Test dynamic mode backoff budgets (`16 → skip 1 → check 10 → skip 2 → check 9`).
  - **Frame graph**: Declare pass 2 before pass 1 on a `19 × 9` red texture, verify sorted execution and exact `171` valid writes, and check windowed vs. non-windowed Bicubic tail toggling on `24 × 12` and `18 × 12` targets.
  - **SSIM**: Downsample constant white `4 × 4 → 2 × 2` at `oversharp = 1.5` (expect exact `(1, 1, 1, 1)`), and verify a step neighborhood (`m = 0.75, Sl = 0.1875, Sh = 0.0625`) writes gain `~1/3`.
  - **EASU + RCAS**: Upscale constant `0.25` gray `4 × 4 → 8 × 8` (exact `0.25`), test RCAS on a `5/8` center with `1/2` ring at sharpness `1.0` (expect `0.7`), and verify sharpness `0` is an exact identity.
  - **xBRZ**: Run a `5 × 5` diagonal step (`x + y >= 1` white) at `2×` scale: assert center metadata `(0, 0, 6, 0)` and output pixel `(5, 5)` equal to `(0.5, 0.5, 0.5, 1.0)`, then rotate 90° and verify rotational symmetry.

## Source & Licensing

- **Repository**: [https://github.com/Blinue/Magpie](https://github.com/Blinue/Magpie)
- **License**: GPL-3.0 — **copyleft license**. Direct code reuse requires GPL-3.0 compatibility for the combined work; teams shipping proprietary or permissively licensed games should treat the repository as an architectural reference and author clean-room implementations (or consult upstream licensing for individual third-party shader algorithms such as AMD FSR).
