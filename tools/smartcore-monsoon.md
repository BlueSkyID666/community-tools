---
title: Smartcore Monsoon
tagline: Dual-phase flow-advected river ripples blended with bed-anchored detail and footprint-filtered normals in WebGPU WGSL.
kind: library
category: worlds-terrain
tags:
  - water-shader
  - river-flow
  - flow-map
  - webgpu
  - wgsl
  - procedural-water
  - normals
license: MIT
repo_url: https://github.com/SamG-Coder/smartcore-monsoon
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/SamG-Coder/smartcore-monsoon.git
author:
  github: SamG-Coder
  name: SamG-Coder
  url: https://github.com/SamG-Coder
agent_prompt: |
  First read the README and MIT license in SamG-Coder/smartcore-monsoon.
  Inspect the shallow river surface shader in `smartcore/grass/shaders/backdrop.frag.wgsl` (`waveSheet`, `streamSheet`, `FLOW_TURN`, `footprint`, `streamHeight`).
  Port this dual-phase periodic flow-advection + stationary riverbed-anchored ripple technique into the user's Three.js/WebGPU or WGSL/GLSL water shader (combining two half-cycle triangular-weighted phases with a low-frequency phase-jitter field, four rotated noise octaves filtered by pixel footprint in meters, finite-difference shading normals blended with wind chop, and shallow 4–30 mm depth foam). Keep the shading height strictly decoupled from buoyancy/geometry and reuse the same flow vector across all three finite-difference offsets.
  Ask before modifying existing ocean or terrain water materials.
  Verify numerically: at phase 0 expect phase weights `(0, 1)`, at phase 0.25 expect `(0.5, 0.5)`, at 2 m/s current confirm signed travel spans `[-2.6, +2.6]` m per cycle before zero-weight reset, and at a 3 m pixel footprint confirm all four ripple bands fade cleanly to zero; visually inspect highlights and foam over two full periods for pulsing, drift, or tiling seams.
verify_note: Reviewed SamG-Coder/smartcore-monsoon backdrop.frag.wgsl dual-phase river flow advection and footprint-filtered water normal shader.
---

> Open-source project by **[SamG-Coder](https://github.com/SamG-Coder)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Animating fast-moving streams and shallow rivers across curved banks is notoriously tricky: naive UV scrolling stretches and tears whenever flow direction bends, while standard two-phase flow maps often pulse rhythmically across the whole river at once. **Smartcore Monsoon** solves both problems in compact WebGPU WGSL by jittering the periodic phase clock with a low-frequency spatial noise field, blending two half-cycle advected ripple layers with a stationary bed-anchored layer, and fading four rotated noise octaves smoothly by screen-space pixel footprint to prevent distant specular aliasing.

For Directed Games creators crafting mountain streams, coastal runoffs, or canyon wadis alongside **Directed Ocean** and **Directed Desert**, this shader pattern drops straight into any WebGPU/WGSL or Three.js TSL water surface with minimal texture dependencies.

## Technical Architecture & Key Source Files

All river surface detail is synthesized procedurally in world-space XZ meters inside `smartcore/grass/shaders/backdrop.frag.wgsl`:

- **Spatially Jittered Dual-Phase Flow Advection:** [`streamSheet`](https://github.com/SamG-Coder/smartcore-monsoon/blob/04efb5910c4479e7b065663bcbcb38b8fabc6640/smartcore/grass/shaders/backdrop.frag.wgsl#L225-L237) and [`FLOW_TURN`](https://github.com/SamG-Coder/smartcore-monsoon/blob/04efb5910c4479e7b065663bcbcb38b8fabc6640/smartcore/grass/shaders/backdrop.frag.wgsl#L241-L255) build a local phase clock $p = \operatorname{fract}(t / 2.6 + 2 \cdot \text{noise}_G(\mathbf{x}/37))$ and a half-cycle partner $p_2 = \operatorname{fract}(p + 0.5)$ with complementary triangular weights $1 - |2p - 1|$. Each phase advects coordinates backward by $\mathbf{v} \cdot 2.6(p - 0.5)$ (offsetting phase 2 by `(1.9, 3.3)` to prevent self-interference) so every cycle reset occurs invisibly at zero weight.
- **Bed-Anchored Stationary Detail & Four-Band Octave Sheet:** [`waveSheet`](https://github.com/SamG-Coder/smartcore-monsoon/blob/04efb5910c4479e7b065663bcbcb38b8fabc6640/smartcore/grass/shaders/backdrop.frag.wgsl#L174-L180) evaluates four rotated noise bands—angle/scale pairs `(2.3, 9.5)`, `(0.41, 3.1)`, `(-0.83, 3.7)`, and `(1.37, 4.9)` with amplitudes `0.07`, `0.05`, `0.024`, and `0.007` m—scaled by surface roughness (`0.55 + 1.3 * flow.z`, where `flow.z` is a turbulence/roughness channel rather than vertical velocity). Blending `0.75×` the moving dual-phase sum with `0.5×` a stationary sample at `1.31 * xz + (7.7, 2.1)` simulates standing ripples anchored over submerged stones.
- **Footprint-Aware Derivatives & Wind Chop Blend:** [`footprint`](https://github.com/SamG-Coder/smartcore-monsoon/blob/04efb5910c4479e7b065663bcbcb38b8fabc6640/smartcore/grass/shaders/backdrop.frag.wgsl#L290-L311) and [`streamHeight`](https://github.com/SamG-Coder/smartcore-monsoon/blob/04efb5910c4479e7b065663bcbcb38b8fabc6640/smartcore/grass/shaders/backdrop.frag.wgsl#L304-L316) estimate the projected meter footprint per pixel as $\text{dist} \cdot \theta_{\text{px}} / \max(-V_y, 0.02)$, fade each ripple octave out smoothly over `[0.8, 3]`, `[0.25, 1]`, `[0.07, 0.3]`, and `[0.025, 0.1]` m, and compute forward finite-difference slopes at spacing `max(0.008, footprint / 2)` before blending in attenuated wind chop (`0.2 * (0.55 + 0.45 * wind)` in flowing water, full wind in still pools) and shallow-edge foam ramping over `4–30 mm` depth.

## Integration & Implementation Playbook

1. **Honor Meter-Scale Flow Contracts:** Supply world-space `xz` in meters, horizontal current velocity `(vx, vz)` in meters per second, and an auxiliary roughness/agitation scalar in the third flow channel (do not pass vertical velocity there). Keep shading height strictly separate from actual mesh displacement and buoyancy queries.
2. **Freeze Flow Across Finite-Difference Taps:** When evaluating center, `+X`, and `+Z` forward offsets to compute the normal `normalize(-slopeX, 1, -slopeZ)`, reuse the *exact same* flow vector at all three points; re-sampling a spatially varying flow map at the offset taps injects artificial shear creases into the normal.
3. **Skip Faded Bands in the Distance:** Branch or early-out octave lookups whose footprint fade weight reaches `0` (e.g., all four bands vanish by a `3 m` pixel footprint) to save texture bandwidth across wide river vistas.
4. **Tune Weights for Water Depth:** The `0.75` moving / `0.5` stationary mix shines on shallow gravel reaches; attenuate the stationary term in deep channels or whenever an upstream shallow-water solver already supplies physical standing waves.

## Performance Budget, Trade-offs & Verification

- **Texture Sampling Cost:** Evaluating three finite-difference heights with all four bands active consumes up to **39 noise texture reads per fragment** (`3 × (1 clock + 3 sheets × 4 bands)`) before foam—a meaningful ALU/sampler budget at 4K. Dynamic footprint skipping cuts distant cost sharply; if further savings are needed, switch from 3-tap finite differences to analytical normal-map noise channels.
- **Trade-offs & Pitfalls:**
  - *Frozen noise in deep pools:* Leaving the `0.5×` stationary layer active over deep slow water makes patterns look stuck to the riverbed.
  - *Grazing-angle shimmer:* Clamping `max(-viewDir.y, 0.02)` prevents infinite footprint blow-up at the horizon, while footprint-scaled finite-difference spacing keeps highlights crisp without sparkle noise.
- **Verification Checklist:**
  - Verify triangular phase weights yield `(0, 1)` at phase `0` and `(0.5, 0.5)` at phase `0.25`.
  - With a `2 m/s` current, assert signed advection displacement spans `[-2.6, +2.6]` meters across the `2.6 s` cycle with zero visible seam across the wrap frame on a frozen camera.
  - Set pixel footprint to `3.0 m` and verify all four ripple bands evaluate to zero amplitude.
  - Visually track foam and specular highlights over a shallow gravel reach for at least two complete `2.6 s` cycles, comparing against still water to confirm zero global pulsing, lateral drift, or obvious tile repetition.

## Source & Licensing

- **Repository:** [https://github.com/SamG-Coder/smartcore-monsoon](https://github.com/SamG-Coder/smartcore-monsoon)
- **License:** MIT
