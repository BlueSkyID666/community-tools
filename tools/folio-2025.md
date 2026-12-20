---
title: Bruno Simon Folio 2025
tagline: Open-source Three.js/WebGPU portfolio showcasing toroidally wrapped wind-bent grass and real-time scrolling vehicle tracks with snow deformation.
kind: library
category: worlds-terrain
platforms:
  - threejs
  - webgl
tags:
  - threejs
  - webgpu
  - tsl
  - grass
  - terrain-deformation
  - snow
  - shaders
  - vegetation
license: MIT
repo_url: https://github.com/brunosimon/folio-2025
demo_url: ""
image_url: https://raw.githubusercontent.com/brunosimon/folio-2025/main/static/social/share-image.png
install_cmd: git clone https://github.com/brunosimon/folio-2025.git
author:
  github: brunosimon
  name: Bruno Simon
  url: https://github.com/brunosimon
agent_prompt: |
  Study `brunosimon/folio-2025` before modifying the user's repository.
  1. Read the repository README and confirm MIT license compliance.
  2. Inspect the two terrain/foliage subsystems:
     - Toroidally wrapped grass & wind: `sources/Game/World/Grass.js` (`surfaceOverflow`, `heightRandomness`, `tipnessShadowMix`, `loopPosition`, `frustumCulled`) and `sources/Game/Wind.js` (`offsetNode`, `strengthBinding`).
     - Vehicle track buffer & snow deformation: `sources/Game/Tracks.js` (`OrthographicCamera`, `resetRendererState`, `timeThrottle`, `trackDataPrev`, `renderEdgeAlpha`, `lastTimeDelta`) and `sources/Game/World/Snow.js` (`subdivisionSize`, `tracksHeight`, `snowElevation`, `positionArray`, `elevationFromTexture`, `waterDrop`).
  3. Ask the user which technique (toroidal grass, scrolling snow/sand deformation, or both) they want to port into their Three.js/WebGPU project, and confirm before editing files or adding packages.
  4. Preserve exact coordinate invariants: floor-based modulo wrapping (`mod`, not JS `%`) for negative world coordinates, identity mesh transform for grass anchors, world-space XZ packing, explicit mask clear before redrawing trails, and synchronized focus snapshots between the track mask pass and elevation bake pass.
  5. Verify with deterministic checks: test grass wrapping across `±S/2` without re-uploading geometry, check `g <= 0.5` hiding behavior, verify snow wheel/chassis compression math (`min(1-r, 0.25+0.75*clamp((0.5-g)/0.5,0,1))`), and confirm world-space tracks stay anchored when the camera focus translates.
verify_note: Reviewed brunosimon/folio-2025 grass wrapping, wind displacement, orthographic track rasterization, and snow elevation bake shaders.
capabilities:
  - foliage-vegetation
  - wind-simulation
  - shader-vfx
  - webgpu-optimization
  - physics-vehicles
search_terms:
  - Bruno Simon Three.js WebGPU
  - stylized grass wind
  - TSL shaders
  - photorealistic WebGPU showcase
technology:
  - Three.js
  - WebGPU
  - TSL
  - Rapier
  - JavaScript
threejs_integration: ready
feature_compat:
  tsl-shaders: native
  webgpu: native
  rapier-physics: native
related:
  - threejs-skills
  - directed-lighting
  - directed-desert
  - living-trees
---

> Open-source project by **[brunosimon](https://github.com/brunosimon)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Open-world browser games hit two classic bottlenecks fast: covering an endless landscape with responsive foliage without streaming gigabytes of buffers, and letting players carve persistent footprints or tire ruts into snow or sand without rebuilding collision meshes every frame.

**Bruno Simon's Folio 2025** solves both cleanly in Three.js with shader-driven node graphs (TSL/WebGPU-ready). Its **toroidally wrapped grass** recycles a fixed vertex buffer seamlessly around the camera with zero CPU uploads during travel, while its **world-history track buffer + snow elevation bake** leaves crisp wheel and chassis impressions that stay rock-steady in world space as the vehicle moves. Both patterns drop straight into **Directed Desert** (sand tracks, scrub grass) and **Directed Workbench** outdoor terrain scenes.

## Technical Architecture & Key Source Files

### 1. Toroidally Wrapped Grass & Dual-Noise Wind
Rather than paging foliage chunks in and out, a single non-indexed triangle soup (280×280 jittered grid = 78,400 triangular blades, 235,200 vertices) wraps infinitely around a moving XZ view center:
- **Density scaling & jittered grid** ([`surfaceOverflow`](https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Grass.js#L8-L46), [`heightRandomness`](https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Grass.js#L49-L90), [`frustumCulled`](https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Grass.js#L198-L210)): Stores three copies of each blade's XZ anchor and an independent random scalar per vertex; frustum culling is disabled so shader-displaced blades never pop out when moving away from the mesh origin.
- **Toroidal anchor wrapping & camera billboarding** ([`loopPosition`](https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Grass.js#L139-L182), [`tipnessShadowMix`](https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Grass.js#L92-L137)): Wraps each anchor `p` around view center `c` over period `S = 2 * radius` via `c + mod(p - c + S/2, S) - S/2`. Terrain density `g` (green channel) scales width and height, `atan2(qz - camZ, qx - camX) - π/2` turns each blade toward the viewer, and regions with `g <= 0.5` hide blades by lifting all three vertices +100 units instead of branching/discarding.
- **Layered scrolling wind** ([`offsetNode`](https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/Wind.js#L20-L48), [`strengthBinding`](https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/Wind.js#L50-L77)): Combines two scrolling noise octaves along direction `D = (sin 0.6π, cos 0.6π)` weighted by weather-mapped strength `0.1 + 0.9 * clamp(w, 0, 1)` and bends only blade tips proportionally to twice their height.

### 2. World-History Wheel Tracks & Snow Deformation
Instead of ping-ponging and scrolling pixels (which blurs over time), vehicle trails are stored in compact GPU history strips and re-rasterized cleanly around the moving focus each frame:
- **Downward orthographic mask & renderer isolation** ([`OrthographicCamera`](https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/Tracks.js#L11-L41), [`resetRendererState`](https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/Tracks.js#L64-L90)): Renders a 512×512 mask covering 40×40 world units (`0.078125` units/texel) centered on the focus XZ using additive blending and no depth testing.
- **Throttled 128-slot trail histories & soft ribbon envelopes** ([`timeThrottle`](https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/Tracks.js#L94-L129), [`trackDataPrev`](https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/Tracks.js#L132-L177), [`renderEdgeAlpha`](https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/Tracks.js#L179-L199), [`lastTimeDelta`](https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/Tracks.js#L212-L249)): Each wheel or chassis owns a 128×1 RGBA float buffer `(X, Y, Z, contact)`. Older samples shift only when elapsed time `> 1/30 s` *and* 3D displacement `> 0.2` units, while slot 0 updates live. Vertex shaders expand each 128-segment ribbon perpendicular to consecutive XZ headings and multiply longitudinal, cross-strip, and outer-20%-edge fades into R (wheels) and G (chassis).
- **Baked snow elevation & adaptive-diagonal mesh** ([`subdivisionSize`](https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Snow.js#L13-L40), [`tracksHeight`](https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Snow.js#L43-L93), [`snowElevation`](https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Snow.js#L112-L143), [`positionArray`](https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Snow.js#L163-L200), [`elevationFromTexture`](https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Snow.js#L263-L314), [`waterDrop`](https://github.com/brunosimon/folio-2025/blob/70764a94756cc4de564e493c8ba46c4b5fe03ed1/sources/Game/World/Snow.js#L315-L344)): Bakes a snapped 257×257 R16F heightmap where wheel/chassis masks scale snow depth by `min(1 - r, 0.25 + 0.75 * clamp((0.5 - g) / 0.5, 0, 1))`, then displaces a 256×256 quad grid that flips quad diagonals dynamically to prevent jagged silhouettes along curved tracks.

## Integration & Implementation Playbook

1. **Enforce floor-based modulo & identity transforms for grass:** Use true mathematical modulo (`((x % S) + S) % S`), never signed remainder, so negative world coordinates wrap cleanly into `[-S/2, S/2)`. Keep the grass mesh transform at identity (or explicitly bring camera and pivot into mesh space) and derive vertex role (tip / +base / −base) from `vertexIndex % 3`.
2. **Sample terrain & wind at the wrapped anchor:** Evaluate terrain color, grass mask `g`, height noise, and dual-octave wind at the wrapped anchor `q`—not at displaced base/tip vertices—so blades stay rigid at the root and never shear apart.
3. **Order frame passes strictly for ground deformation:** Each frame, run: `contact history updates` → `snapshot focus F & clear/render 512×512 track mask at DPR 1` → `bake 257×257 snow heightmap using that same F` → `draw main scene`, restoring renderer targets and blend state between offscreen passes.
4. **Snap the snow lattice to prevent vertex swimming:** Quantize the snow view center `C` to multiples of `d = S / 256` and map bake texels via `P = C + (q - 0.5) * (S + d)` and track UVs via `(P + 20 - F) / 40`. Both attachments must use linear filtering with clamp-to-edge (never wrap).
5. **Handle resize & removal cleanly:** Rebuild grass geometry only on viewport resize (normal camera movement updates uniforms only); when deleting a vehicle trail, explicitly detach its ribbon mesh from the offscreen track scene so stale marks disappear on the next clear.

## Performance Budget, Trade-offs & Verification

- **Memory & draw footprint:**
  - *Grass:* 235,200 vertices × 3 floats ≈ **2.69 MiB** static VBO, zero per-frame geometry uploads, up to ~705k noise fetches per draw unless shared/optimized.
  - *Tracks & Snow:* 2 KiB per 128-slot float trail history (256 triangles each), **~1.05 MiB** RGBA8 track mask, **~132 KiB** R16F 257×257 elevation texture, and 393,216 vertices for the adaptive-diagonal unindexed snow mesh.
- **Common pitfalls:** Signed remainder causing blades to vanish across negative X/Z axes; lifted hidden blades (`+100` Y) becoming visible to high aerial cameras; sliding tracks caused by baking snow with a different focus `F` than the track pass; and startup geometry spikes when all 128 trail history slots initialize to coincident `(0, 0, 0)` without a finite tangent fallback.
- **Verification checks:**
  - *Grass wrapping:* With `S = 40` and center `(0, 0)`, confirm `+20` and `-20` both wrap to `-20` and `-21` wraps to `+19`, with zero buffer re-uploads during camera motion.
  - *Grass hide & wind fixture:* Verify `g = 0.5` lifts +100 units while `g = 0.501` stays grounded; at `S = 40, g = 0.75, tip r = 0.5, heightNoise = 0.5`, check tip height equals `0.315`.
  - *Snow compression math:* At `S = 40, C = (5, -2.5), F = (7, -3.5)`, center bake track UV must equal `(0.45, 0.525)`. With `r = 0.5, g = 0.375`, base `0.5`, and terrain blue `0.125`, assert baked height equals `-0.03125` (vs. `0.25` with a zero mask).
  - *Focus invariance:* Translate focus by `+1.25` X (16 texels) and verify the mask feature shifts `-16` texels while the world-space depression stays locked in place.

## Source & Licensing

- **Repository:** [brunosimon/folio-2025](https://github.com/brunosimon/folio-2025)
- **License:** MIT — free to study, port, and adapt for commercial or open-source games with attribution.
