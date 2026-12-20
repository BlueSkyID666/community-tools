---
title: ZetaRay
tagline: Real-time DX12 path-tracing engine featuring HLSL ReSTIR PT path replay, reconnection shift mappings, and reservoir reuse.
kind: library
category: rendering-lighting
platforms:
  - cpp
tags:
- restir-pt
- path-tracing
- global-illumination
- hlsl
- ray-tracing
- rendering
- webgpu-port
license: MIT
repo_url: https://github.com/alipbcs/ZetaRay
demo_url: ""
image_url: https://raw.githubusercontent.com/alipbcs/ZetaRay/master/Assets/Images/8.png
install_cmd: git clone https://github.com/alipbcs/ZetaRay.git
author:
  github: alipbcs
  name: alipbcs
  url: https://github.com/alipbcs
agent_prompt: |
  You are helping integrate or port ReSTIR Path Tracing (ReSTIR PT) path replay and reconnection techniques from alipbcs/ZetaRay into this game or renderer repository.

  1. First inspect the upstream README and MIT license at https://github.com/alipbcs/ZetaRay before copying or adapting shader code.
  2. Study these core HLSL files and symbols for the exact reservoir and shift-mapping mechanics:
     - Source/ZetaRenderPass/IndirectLighting/ReSTIR_PT/ReSTIR_PT_PathTrace.hlsl (`PathTrace`, `EstimateDirectAndUpdateRC`, `SetCase1`, `MaybeSetCase2OrCase3`, `rngReplay`)
     - Source/ZetaRenderPass/IndirectLighting/ReSTIR_PT/Reservoir.hlsli (`Update`)
     - Source/ZetaRenderPass/IndirectLighting/ReSTIR_PT/Shift.hlsli (`SetCase2`, `SetCase3`, `StepPath`, `Shift2`, `IsCase1`, `Replay_kGt2`, `partialJacobian`)
     - Source/ZetaRenderPass/IndirectLighting/ReSTIR_PT/ReSTIR_PT_Replay.hlsl (`prevUV`, `ctx_ntc`, `ctx_ctn`)
     - Source/ZetaRenderPass/IndirectLighting/ReSTIR_PT/ReSTIR_PT_Reconnect_CtS.hlsl (`m_curr`)
  3. Ask the user before adding dependencies, modifying existing render passes, or overwriting shader files.
  4. When porting to WebGPU/WGSL, Three.js custom ray tracers, or native engines, start with unpacked reservoir/context structs and a Lambertian directional-light baseline before enabling temporal reprojection or packed formats.
  5. Verify with a deterministic unit harness: check reservoir selection weight updates (including finite zero-weight offers incrementing M and NaN/Inf rejection), verify Case 1 Jacobian scaling across connection distances, confirm k=2 triggers zero prefix traces while k=3 triggers one, and validate local RGB fallback when neighbor lookup or anchor IDs fail.
verify_note: Reviewed alipbcs/ZetaRay ReSTIR PT HLSL passes, reservoir updates, and shift-mapping reconnection headers.
capabilities:
  - lighting-post-processing
  - global-illumination
  - ray-tracing
  - reflections
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
search_terms:
  - photorealistic lighting
  - real-time rendering
  - global illumination
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
  - WebGPU performance
  - draw call optimization
  - restir pt
technology:
  - C++
  - WGSL
  - GLSL
  - HLSL
  - DirectX 12
threejs_integration: reference
related:
  - kajiya
  - xegtao
  - falcor
  - rtxpt
---

> Open-source project by **[alipbcs](https://github.com/alipbcs)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Real-time indirect lighting in interactive 3D games normally requires dozens of noisy path-traced samples per pixel unless light transport paths are shared across neighboring pixels and frames. **ZetaRay** is an open-source DirectX 12 path tracer whose **ReSTIR PT (Reservoir-based Spatiotemporal Importance Resampling for Path Tracing)** shaders provide a clean, production-grade reference for reusing multi-bounce paths via hybrid path replay and vertex reconnection.

For teams building custom WebGPU path tracers, offline look-dev previews, or lighting pipelines alongside **Directed Lighting**, ZetaRay's HLSL implementation exposes the exact bookkeeping required to shift a multi-bounce light path from one pixel's primary surface to another—without retracing the entire suffix or introducing energy-exploding bias. Coding agents can inspect its modular `.hlsl` and `.hlsli` headers to port the reservoir math, reconnection taxonomy, and Jacobian weight adjustments into WGSL, GLSL, or CPU prototype harnesses.

## Technical Architecture & Key Source Files

ZetaRay separates ReSTIR PT into candidate generation, directional prefix replay, and reconnection with spatial weight adjustment:

- **Candidate Path Tracing & Reservoir Selection:** Starting from primary hit $x_1$, [`PathTrace`](https://github.com/alipbcs/ZetaRay/blob/6fd82f1e73360aa196e733e91b548bc95e19968a/Source/ZetaRenderPass/IndirectLighting/ReSTIR_PT/ReSTIR_PT_PathTrace.hlsl#L194-L244) and [`EstimateDirectAndUpdateRC`](https://github.com/alipbcs/ZetaRay/blob/6fd82f1e73360aa196e733e91b548bc95e19968a/Source/ZetaRenderPass/IndirectLighting/ReSTIR_PT/ReSTIR_PT_PathTrace.hlsl#L104-L143) trace indirect bounces using separate BSDF continuation ([`nextBsdfSample`](https://github.com/alipbcs/ZetaRay/blob/6fd82f1e73360aa196e733e91b548bc95e19968a/Source/ZetaRenderPass/IndirectLighting/ReSTIR_PT/ReSTIR_PT_PathTrace.hlsl#L145-L192)) and reservoir RNG streams ([`rngReplay`](https://github.com/alipbcs/ZetaRay/blob/6fd82f1e73360aa196e733e91b548bc95e19968a/Source/ZetaRenderPass/IndirectLighting/ReSTIR_PT/ReSTIR_PT_PathTrace.hlsl#L360-L379)). Each direct lighting estimate multiplies current path throughput by direct radiance and feeds luminance into [`Reservoir::Update`](https://github.com/alipbcs/ZetaRay/blob/6fd82f1e73360aa196e733e91b548bc95e19968a/Source/ZetaRenderPass/IndirectLighting/ReSTIR_PT/Reservoir.hlsli#L9-L45). On emissive scenes, BSDF-ray offers fire only on emitter hits, while dedicated light-sampling offers are bypassed on gloss-specular metallic or specular-transmissive surfaces lacking a rough coat. Every finite offer (including zero weight) increments offer count $M$, while positive weights probabilistically replace the reservoir's selected RGB and reconnection snapshot.
- **Three-Case Reconnection Anchoring:** To reuse a path suffix without retracing it, ZetaRay classifies reconnection vertices into three cases:
  - **Case 1 (Surface → Non-Light Vertex):** Managed by [`SetCase1`](https://github.com/alipbcs/ZetaRay/blob/6fd82f1e73360aa196e733e91b548bc95e19968a/Source/ZetaRenderPass/IndirectLighting/ReSTIR_PT/ReSTIR_PT_PathTrace.hlsl#L318-L355) and [`IsCase1`](https://github.com/alipbcs/ZetaRay/blob/6fd82f1e73360aa196e733e91b548bc95e19968a/Source/ZetaRenderPass/IndirectLighting/ReSTIR_PT/Shift.hlsli#L717-L753). Persists across subsequent bounces once an eligible rough vertex pair passes the minimum roughness threshold ($\alpha_{\min}$) and avoids back-to-back glossy transmission.
  - **Case 2 (Surface → Light) & Case 3 (Light Anchor):** Handled by [`MaybeSetCase2OrCase3`](https://github.com/alipbcs/ZetaRay/blob/6fd82f1e73360aa196e733e91b548bc95e19968a/Source/ZetaRenderPass/IndirectLighting/ReSTIR_PT/ReSTIR_PT_PathTrace.hlsl#L55-L102), [`SetCase2`](https://github.com/alipbcs/ZetaRay/blob/6fd82f1e73360aa196e733e91b548bc95e19968a/Source/ZetaRenderPass/IndirectLighting/ReSTIR_PT/Shift.hlsli#L65-L117), and [`SetCase3`](https://github.com/alipbcs/ZetaRay/blob/6fd82f1e73360aa196e733e91b548bc95e19968a/Source/ZetaRenderPass/IndirectLighting/ReSTIR_PT/Shift.hlsli#L119-L171). Cleared before continuing to deeper bounces; stores surface geometry density terms ($\text{pdf}_{\text{in}} \cdot |-\omega \cdot n| / t^2$) or solid-angle-to-area conversions for light anchors.
- **Prefix Replay & Shift Evaluation:** [`ReSTIR_PT_Replay.hlsl`](https://github.com/alipbcs/ZetaRay/blob/6fd82f1e73360aa196e733e91b548bc95e19968a/Source/ZetaRenderPass/IndirectLighting/ReSTIR_PT/ReSTIR_PT_Replay.hlsl#L362-L412) reprojects temporal neighbors via motion vectors (`prevUV`) with plane-distance (`0.01`), roughness (`≤ 0.3`), emissive, and transmission rejection checks, then builds bidirectional replay contexts ([`ctx_ntc`](https://github.com/alipbcs/ZetaRay/blob/6fd82f1e73360aa196e733e91b548bc95e19968a/Source/ZetaRenderPass/IndirectLighting/ReSTIR_PT/ReSTIR_PT_Replay.hlsl#L416-L474) and [`ctx_ctn`](https://github.com/alipbcs/ZetaRay/blob/6fd82f1e73360aa196e733e91b548bc95e19968a/Source/ZetaRenderPass/IndirectLighting/ReSTIR_PT/ReSTIR_PT_Replay.hlsl#L476-L533)). For anchor depths $k > 2$, [`Replay_kGt2`](https://github.com/alipbcs/ZetaRay/blob/6fd82f1e73360aa196e733e91b548bc95e19968a/Source/ZetaRenderPass/IndirectLighting/ReSTIR_PT/Shift.hlsli#L818-L858) and [`StepPath`](https://github.com/alipbcs/ZetaRay/blob/6fd82f1e73360aa196e733e91b548bc95e19968a/Source/ZetaRenderPass/IndirectLighting/ReSTIR_PT/Shift.hlsli#L476-L535) step $k-2$ bounces from the destination pixel using the saved replay seed. [`Shift2`](https://github.com/alipbcs/ZetaRay/blob/6fd82f1e73360aa196e733e91b548bc95e19968a/Source/ZetaRenderPass/IndirectLighting/ReSTIR_PT/Shift.hlsli#L662-L714) and [`partialJacobian`](https://github.com/alipbcs/ZetaRay/blob/6fd82f1e73360aa196e733e91b548bc95e19968a/Source/ZetaRenderPass/IndirectLighting/ReSTIR_PT/Shift.hlsli#L537-L545) validate geometry IDs and recompute shifted throughput and density.
- **Current-to-Spatial Weight Adjustment:** [`ReSTIR_PT_Reconnect_CtS.hlsl`](https://github.com/alipbcs/ZetaRay/blob/6fd82f1e73360aa196e733e91b548bc95e19968a/Source/ZetaRenderPass/IndirectLighting/ReSTIR_PT/ReSTIR_PT_Reconnect_CtS.hlsl#L179-L229) computes the Jacobian ratio $J = p_{\text{shifted}} / p_{\text{base}}$ and reweights the current reservoir sum $S$ using generalized balance heuristics against neighbor count $M_{\text{neighbor}}$ and shifted luminance.

## Integration & Implementation Playbook

When adapting ZetaRay's ReSTIR PT architecture into a WebGPU compute pipeline, Three.js ray tracer, or custom engine:

1. **Establish a Strict Data & Unit Contract:** Fix a single world-space unit for positions and ray distances $t$, keep all surface normals and ray directions unit-length, and express BSDF PDFs consistently per steradian. Keep pixel indices and reprojection UVs strictly separate from reconstructed world positions ([`WorldPosFromScreenSpace2`](https://github.com/alipbcs/ZetaRay/blob/6fd82f1e73360aa196e733e91b548bc95e19968a/Source/ZetaRenderPass/IndirectLighting/ReSTIR_PT/ReSTIR_PT_PathTrace.hlsl#L462-L480)).
2. **Start With a Lambertian Bring-Up Harness:** Implement candidate tracing first with cosine hemisphere sampling ($p = \cos\theta / \pi$), up to 4 indirect bounces, $\alpha_{\min} = 0.2$ (diffuse $\alpha = 1.0$), one spatial neighbor, and no Russian roulette or transmission. Store the exact RNG state per candidate before optimizing into compact seed/counter reconstruction.
3. **Preserve Pass Boundaries & Buffer Lifetimes:** Run **Generation → Replay → Reconnect → Weight Adjustment** with immutable history buffers until reuse finishes. Explicitly clear validity flags on transient context slots between frames so stale writes never leak into subsequent frames.
4. **Gate Temporal Reuse Behind Spatial Validation:** Bring up single-frame spatial reuse first and retain local candidate RGB as an automatic fallback whenever neighbor lookup, bounds checks (rejecting $UV = 1$), or reconnection visibility fails. Only enable temporal reprojection once spatial Jacobian weights match reference path tracing.

## Performance Budget, Trade-offs & Verification

- **Ray & Bandwidth Budget:** With one spatial neighbor evaluated bidirectionally, prefix replay costs up to $2(k-2)$ ray intersections at equal anchor depth $k$, plus up to two reconnection visibility rays and light shadow tests. ZetaRay's four packed context formats consume roughly **42 bytes/pixel/direction** (~166 MiB at 1080p for two directions before allocator padding).
- **Common Failure Modes:**
  - *Fireflies and bright spikes* usually trace to tiny base densities or near-zero connection lengths $t$; log both densities and $t$ before dividing.
  - *Ghosting* stems from stale history or unchecked visibility on shifted light directions; audit frame tags, motion vectors, and Case 3 shadow rays.
  - *Replay divergence* occurs when BSDF RNG draws diverge from candidate generation or an earlier vertex unexpectedly passes the reconnection roughness test. Prototype with unpacked structs to separate quantization bugs from shift-mapping bugs.
- **Concrete Verification Checks:**
  - *Reservoir & Jacobian unit fixture:* Feed grayscale offers `(2,2,2)` and `(6,6,6)` with RNG draws `0` and `0.9` to assert selection of the first offer (`M=2`, `S=8`, `W=4`). With a Case 1 anchor (`pdf_in = pdf_out = 0.5`, `|cos| = 1`, base `t=2`, shifted `t=1`, shifted RGB `(1,1,1)`, neighbor `M=1`), confirm `base_density = 1/16`, `shifted_density = 1/4`, `J = 4`, and adjusted `S = 4`.
  - *Edge-case checks:* Confirm finite zero-weight offers increment `M` without swapping selection, non-finite weights are dropped, `k=2` performs zero prefix traces while `k=3` performs one, and invalid anchor IDs or missing neighbors fall back cleanly to local RGB.

## Source & Licensing

- **Repository:** [https://github.com/alipbcs/ZetaRay](https://github.com/alipbcs/ZetaRay)
- **License:** MIT — permissive for both open-source and commercial game engines, subject to standard copyright and license notice retention.
