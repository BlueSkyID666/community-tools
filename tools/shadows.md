---
title: Shadows
tagline: Reference HLSL shadow-mapping suite with four-moment shadow maps (MSM), Hamburger/Hausdorff bounds, 16-bit encoding, and cascade filtering.
kind: library
category: rendering-lighting
platforms:
  - cpp
tags:
  - shadows
  - moment-shadow-maps
  - hlsl
  - rendering
  - lighting
  - cascades
  - webgpu
license: MIT
repo_url: https://github.com/TheRealMJP/Shadows
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/TheRealMJP/Shadows.git
author:
  github: TheRealMJP
  name: Matt Pettineo (MJP)
  url: https://github.com/TheRealMJP
verify_note: Reviewed TheRealMJP/Shadows four-moment shadow map conversion, 16-bit affine moment quantization, separable blur, and Hamburger/Hausdorff HLSL solvers.
agent_prompt: |
  You are helping a game developer study or port four-moment shadow maps (MSM) from TheRealMJP/Shadows (https://github.com/TheRealMJP/Shadows) into a WebGPU/WGSL, Three.js, or DirectX/Vulkan lighting pipeline.
  1. Read the repository README and MIT LICENSE before reusing or porting code.
  2. Inspect the key HLSL source files:
     - Moment encoding & solvers: Shadows/MSM.hlsl (GetOptimizedMoments, ComputeMSMHamburger, ComputeMSMHausdorff, zFree)
     - Depth resolve & separable blur: Shadows/VSMConvert.hlsl (SampleRadius_, ConvertToVSM, BlurSample, KernelSize)
     - Cascade sampling & lighting integration: Shadows/Mesh.hlsl (SampleShadowMapMSM, SampleShadowCascade, shadowVisibility)
  3. Ask whether the user wants raw float32 MSM first (recommended for WebGPU bring-up) or quantized 16-bit UNORM moment storage, and whether they use single or cascaded directional shadow maps.
  4. Ask before adding dependencies or overwriting existing shadow/lighting shaders.
  5. Preserve key contracts: average powers of depth (d, d^2, d^3, d^4) per MSAA sample rather than taking powers of averaged depth, keep caster and receiver in identical [0, 1] forward light depth, apply separable blur over non-aliasing scratch with clamped texel bounds, blend biased moments b_k = (1 - a)*m_k + a/2 before LDL^T factorization, guard singular pivots/negative discriminants with a depth fallback, and multiply direct lighting (not ambient) by visibility.
  6. Verify with the 3-depth raw fixture ({1/4, 1/2, 3/4} at t = 1/2 -> visibility 2/3 within 1e-4), Hausdorff out-of-range root check ({0, 1/2, 1} at t = 1/4 -> l < 0, f = 1/2, visibility 2/3), 1x1 blur invariance at K = 3, and unquantized encoding round-trip checks at d = 0, 0.5, 1.
capabilities:
  - lighting-post-processing
  - global-illumination
  - reflections
  - procedural-cities
  - living-cities
search_terms:
  - photorealistic lighting
  - real-time rendering
  - cinematic lighting
  - post-processing
  - procedural cities
  - urban environments
  - shadows
  - moment shadow maps
  - hlsl
  - rendering
technology:
  - C++
  - HLSL
threejs_integration: reference
related:
  - bgfx
  - brush
  - drei
  - falcor
---

> Open-source project by **[TheRealMJP](https://github.com/TheRealMJP)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Standard PCF shadow maps need huge per-pixel tap counts to achieve soft penumbrae without shimmering, while 2-moment Variance Shadow Maps (VSM) suffer from distracting light bleeding whenever occluders overlap. **Shadows**—Matt Pettineo's celebrated MIT-licensed HLSL shadow-mapping testbed—provides a crystal-clear production implementation of **four-moment Moment Shadow Maps (MSM)** using both **Hamburger** and **Hausdorff** visibility bounds, complete with MSAA depth conversion, 16-bit affine moment quantization, and cascade-scaled separable box filtering.

For Directed Games lighting engineers building crisp outdoor sun shadows (such as **Directed Lighting** or **Directed Desert** scenes on WebGPU/Three.js), MSM delivers hardware-filterable, pre-blurred soft shadows with dramatically less light bleeding than VSM and only a single filtered texture fetch per lit pixel.

## Technical Architecture & Key Source Files

MSM works by storing the first four powers of normalized light depth `(d, d², d³, d⁴)` per shadow texel—linearly pre-filtering them with separable blurs and hardware bilinear/anisotropic sampling—and solving a tiny 3×3 Hankel system in the lighting shader to bound occluded depth probability.

- **Depth-to-moment resolve & cascade-aware separable blur** ([VSMConvert.hlsl#L22-L193](https://github.com/TheRealMJP/Shadows/blob/a83ce99377c7b46f2faecfbd7769726004f4db81/Shadows/VSMConvert.hlsl#L22-L193)):
  - `ConvertToVSM`: Reads each of `S` MSAA depth samples at an integer shadow texel, computes `(d, d², d³, d⁴)` *per sample* (averaging powers, never taking powers of averaged depth), and optionally applies the 16-bit affine encoding matrix before averaging with weight `1 / S`.
  - `BlurSample` & `KernelSize`: Runs horizontal then vertical separable box/tent-edge filtering with cascade-scaled width `K = clamp(min(FilterSize, MaxKernelSize / s0) * s, 1, MaxKernelSize)` using weights `clamp(K/2 + 0.5 - |i|, 0, 1) / K`.
- **16-bit affine encoding & Hamburger / Hausdorff reconstruction** ([MSM.hlsl#L11-L147](https://github.com/TheRealMJP/Shadows/blob/a83ce99377c7b46f2faecfbd7769726004f4db81/Shadows/MSM.hlsl#L11-L147)):
  - `GetOptimizedMoments`: Applies a 4×4 affine transform plus `+0.035955884801` offset on channel 0 so moments survive `RGBA16_UNORM` quantization cleanly—and because affine maps commute with normalized linear filters, lighting decodes only *once* after sampling.
  - `ComputeMSMHamburger` & `ComputeMSMHausdorff`: Blends moment bias `b_k = (1 - a) * m_k + a / 2` toward uniform stability, solves `H c = (1, t, t²)ᵀ` via closed-form 3×3 `LDLᵀ` factorization (`v = b2 - b1²`, `e = b3 - b1*b2`, third pivot `b4 - b2² - e²/v`), finds quadratic roots `l <= h`, and computes the 3-node Hamburger shadow bound—switching to the 4-node Hausdorff (`zFree`) bound whenever either root escapes `[0, 1]`. Returns `1 - clamp(intensity, 0, 1)`.
- **Cascade projection & direct lighting hook** ([Mesh.hlsl#L487-L503](https://github.com/TheRealMJP/Shadows/blob/a83ce99377c7b46f2faecfbd7769726004f4db81/Shadows/Mesh.hlsl#L487-L503), [Mesh.hlsl#L670-L830](https://github.com/TheRealMJP/Shadows/blob/a83ce99377c7b46f2faecfbd7769726004f4db81/Shadows/Mesh.hlsl#L670-L830)): `SampleShadowCascade` and `SampleShadowMapMSM` sample the selected cascade layer with explicit scaled UV gradients (`ddx`/`ddy`), decode 16-bit moments if active, apply `MSMDepthBias * 0.001` and `MSMMomentBias * 0.001`, and scale only direct lighting (`shadowVisibility`)—leaving ambient/IBL untouched.

## Integration & Implementation Playbook

1. **Bootstrap in raw `RGBA32F` before optimizing to 16-bit UNORM**: Start with one shadow cascade, unit scale, single-sample depth (`S = 1`), raw `RGBA32F` moments, `K = 1` (then `K = 3` for blur bring-up), bilinear sampling, `depthBias = 0`, and `momentBias a = 0.001`. Once raw reconstruction passes analytical checks, add `GetOptimizedMoments` + `RGBA16_UNORM` to halve bandwidth.
2. **Keep caster and receiver depth conventions identical**: Normalize both caster and receiver light depth strictly to forward `[0, 1]` (`0` nearest the light). Ensure the blur passes read and write separate non-aliasing scratch textures and clamp sample indices strictly to `[0, dim - 1]`.
3. **Add defensive numerical guards for WebGPU / FP16 targets**: Before dividing by `LDLᵀ` pivots (`v`, third pivot) or taking `sqrt` of the quadratic discriminant, guard nonfinite moments, tiny pivots, or negative discriminants by falling back to a simple nearest-depth comparison (`t <= d ? 1 : 0`), and return `1.0` (lit) outside single-cascade bounds.
4. **Apply optional light-bleeding reduction last**: Keep light-bleeding smoothstep remapping disabled during initial validation so you can measure true Hamburger vs. Hausdorff accuracy before tuning aesthetics.

## Performance Budget, Trade-offs & Verification

- **Memory & pass budget**: Two ping-pong `RGBA32F` 1024² moment surfaces occupy `32 MiB` (`16 MiB` in 16-bit encoded mode), excluding the shadow depth map. Resolve reads `P * S` depths across `P` texels; separable blur reads `P * (2*Rx + 2*Ry + 2)` four-channel texels (up to `10` reads/texel at `K = 3`). Lighting pays just **one** filtered texture lookup plus ~35 ALU ops for the closed-form 3×3 `LDLᵀ` solve—scaling effortlessly to wide soft penumbrae where PCF would require 25–64 taps.
- **Common pitfalls**:
  - *Black/white pixel speckles on flat receivers*: Singular Hankel matrices on zero-variance regions (constant depth); verify `momentBias a` and add the singular-pivot fallback.
  - *Massive raw vs. 16-bit discrepancy*: Matrix row/column transpose error or omitted `+0.035955884801` offset in `GetOptimizedMoments`—round-trip constant depths `0`, `0.5`, `1.0` before enabling blur.
  - *Detached Peter-Panning shadows*: Over-aggressive `MSMDepthBias` or mismatched near/far depth normalization between caster and receiver.
  - *Cascade border seams*: Clamping blur coordinates to `dim` instead of `dim - 1` or omitting cascade scale factors on explicit UV derivatives.
- **Verification checklist**:
  - **Raw 3-depth Hamburger/Hausdorff fixture**: Average depths `{1/4, 1/2, 3/4}` (`m = (1/2, 7/24, 3/16, 49/384)`) with `K = 1` and zero biases at `t = 1/2`. Assert pivots `1/24` and `1/1152`, quadratic roots `1/4` and `3/4`, and visibility `2/3` within `1e-4` for both methods.
  - **Hausdorff boundary branch**: Average `{0, 1/2, 1}` at `t = 1/4` with zero biases; assert `l < 0`, `f = 1/2`, and visibility `2/3` within `1e-4`.
  - **Blur, fallback & encoding checks**: Confirm a `1 × 1` map at `d = 0.5` with `K = 3` preserves all four raw moments within `1e-6`; test singular fallback at `t = 0.5` (`1.0`) and `t = 0.75` (`0.0`); verify unquantized 16-bit matrix encode/decode round-trips `d ∈ {0, 0.5, 1}` within `1e-5` per channel.

## Source & Licensing

- **Repository**: [https://github.com/TheRealMJP/Shadows](https://github.com/TheRealMJP/Shadows)
- **License**: MIT — permissive for commercial, indie, native, and WebGPU/Three.js games.
