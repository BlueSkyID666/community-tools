---
title: msdfgen
tagline: Multi-channel signed distance field (MSDF/MTSDF) generator for razor-sharp GPU text and vector HUD rendering at any zoom level.
kind: tool
category: ui-hud
platforms:
  - universal
  - cpp
tags:
  - msdf
  - mtsdf
  - gpu-text
  - shaders
  - ui-hud
  - signed-distance-field
  - typography
license: MIT
repo_url: https://github.com/Chlumsky/msdfgen
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/Chlumsky/msdfgen.git
author:
  github: Chlumsky
  name: Viktor Chlumský
  url: https://github.com/Chlumsky
agent_prompt: |
  Integrate Chlumsky/msdfgen (or port its corner-colored MSDF/MTSDF baking & fragment decoding pipeline) into this game project.
  1. Read the upstream README and MIT LICENSE at https://github.com/Chlumsky/msdfgen before using or adapting code.
  2. Inspect the core reference files: `core/edge-coloring.cpp` (`isCorner`, `edgeColoringSimple`, `symmetricalTrichotomy`), `core/edge-selectors.cpp` (`getPerpendicularDistance`, `computeDistance`, `MultiAndTrueDistanceSelector`), `core/edge-segments.cpp` (`signedDistance`, `distanceToPerpendicularDistance`, `splitInThirds`), `core/msdfgen.cpp` (`generateDistanceField`, `msdfErrorCorrection`), and `core/render-sdf.cpp` (`renderSDF`, `median`).
  3. Ask the user before adding build dependencies or overwriting files; clarify whether to bake glyph atlases offline with the `msdfgen` CLI/C++ library or embed a minimal runtime baker + WebGPU/WebGL fragment shader.
  4. Preserve linear texture sampling (sRGB and mipmaps disabled initially), compute `median(R, G, B)` strictly *after* hardware bilinear filtering, and keep MTSDF alpha as true signed distance rather than opacity.
  5. Verify with an analytic clockwise square fixture `(0,0)-(0,8)-(8,8)-(8,0)` (scale `s=1`, translation `T=(1,1)`, span `4` texels): check texel `(0,0)` encodes RGB `(0.375, 0.375, 0.375)` and alpha `0.5 - sqrt(2)/8` within `1e-6`, interior `(0.5, 0.5)` encodes `0.625` across all channels, and midpoint filtering between `(0.2, 0.8, 0.8)` and `(0.8, 0.2, 0.8)` yields median `0.5`.
verify_note: Reviewed Chlumsky/msdfgen edge coloring, perpendicular/true distance selectors, and median decoding pipeline.
capabilities:
  - ui-hud
  - ui-text
  - lighting-post-processing
  - reflections
  - procedural-cities
  - living-cities
search_terms:
  - game UI
  - HUD rendering
  - cinematic lighting
  - post-processing
  - procedural cities
  - urban environments
  - msdf
  - mtsdf
  - gpu text
  - shaders
technology:
  - C++
threejs_integration: ready
related:
  - lil-gui
  - stats-gl
  - imgui
  - troika-three-text
---

> Open-source project by **[Chlumsky](https://github.com/Chlumsky)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Standard single-channel signed distance fields round off sharp corners on fonts, tactical icons, and diegetic HUD panels whenever the camera zooms in close. **msdfgen** eliminates corner rounding by coloring glyph contour edges across three RGB channels so that any two incident edges at a corner live in separate channels; taking the **median of RGB after GPU bilinear interpolation** reconstructs crisp, razor-sharp corners from tiny 32×32 or 64×64 glyph tiles. Its **MTSDF** mode additionally stores the true Euclidean signed distance in the alpha channel so you can render soft shadows, outlines, and glow effects alongside crisp fills in one texture fetch.

In Directed Games web and native titles—from diegetic cockpit displays and world-space billboards in Three.js/WebGPU to crisp minimalist HUDs—msdfgen lets a single compact font atlas stay tack-sharp from distant overview cameras right up to macro zoom.

## Technical Architecture & Key Source Files

msdfgen decouples topological edge coloring from per-texel distance selection and post-bake error correction:

- **Corner detection & channel coloring:** [`isCorner`](https://github.com/Chlumsky/msdfgen/blob/ec84cd53590bb114c5a7fa4fe7be5adafec6276a/core/edge-coloring.cpp#L19-L25) flags a join between unit edge tangents $u, v$ whenever $u \cdot v \le 0$ or $|u \times v| > \sin(\theta_{\text{threshold}})$. [`edgeColoringSimple`](https://github.com/Chlumsky/msdfgen/blob/ec84cd53590bb114c5a7fa4fe7be5adafec6276a/core/edge-coloring.cpp#L38-L91) and [`symmetricalTrichotomy`](https://github.com/Chlumsky/msdfgen/blob/ec84cd53590bb114c5a7fa4fe7be5adafec6276a/core/edge-coloring.cpp#L93-L142) paint constant-color runs between corners using two-channel masks (cyan `GB`, magenta `RB`, yellow `RG`), splitting single-corner contours via [`splitInThirds`](https://github.com/Chlumsky/msdfgen/blob/ec84cd53590bb114c5a7fa4fe7be5adafec6276a/core/edge-segments.cpp#L508-L527) so adjacent edges always share one channel while preserving two independent edge slopes around each vertex.
- **Per-channel perpendicular & true distance selection:** [`generateDistanceField`](https://github.com/Chlumsky/msdfgen/blob/ec84cd53590bb114c5a7fa4fe7be5adafec6276a/core/msdfgen.cpp#L26-L76) inverse-projects texel centers into shape space and scans alternating rows with cache bounds (`DISTANCE_DELTA_FACTOR = 1.001` in [`core/edge-selectors.cpp`](https://github.com/Chlumsky/msdfgen/blob/ec84cd53590bb114c5a7fa4fe7be5adafec6276a/core/edge-selectors.cpp#L8-L28)). Each channel tracks both its nearest true signed edge ([`signedDistance`](https://github.com/Chlumsky/msdfgen/blob/ec84cd53590bb114c5a7fa4fe7be5adafec6276a/core/edge-segments.cpp#L173-L185)) and separate closest-to-zero positive and negative perpendicular endpoint extensions ([`getPerpendicularDistance`](https://github.com/Chlumsky/msdfgen/blob/ec84cd53590bb114c5a7fa4fe7be5adafec6276a/core/edge-selectors.cpp#L42-L94), [`distanceToPerpendicularDistance`](https://github.com/Chlumsky/msdfgen/blob/ec84cd53590bb114c5a7fa4fe7be5adafec6276a/core/edge-segments.cpp#L28-L52), [`computeDistance`](https://github.com/Chlumsky/msdfgen/blob/ec84cd53590bb114c5a7fa4fe7be5adafec6276a/core/edge-selectors.cpp#L108-L121)). [`MultiAndTrueDistanceSelector`](https://github.com/Chlumsky/msdfgen/blob/ec84cd53590bb114c5a7fa4fe7be5adafec6276a/core/edge-selectors.cpp#L235-L260) adds the uncorrected true minimum distance into alpha for MTSDF atlases.
- **Error correction & median decoding:** [`msdfErrorCorrection`](https://github.com/Chlumsky/msdfgen/blob/ec84cd53590bb114c5a7fa4fe7be5adafec6276a/core/msdfgen.cpp#L92-L106) detects and resolves edge-coloring artifacts on narrow stems, while [`renderSDF`](https://github.com/Chlumsky/msdfgen/blob/ec84cd53590bb114c5a7fa4fe7be5adafec6276a/core/render-sdf.cpp#L70-L92) and [`median`](https://github.com/Chlumsky/msdfgen/blob/ec84cd53590bb114c5a7fa4fe7be5adafec6276a/core/render-sdf.cpp#L122-L144) demonstrate the fundamental rule: bilinearly interpolate RGB channels first, then evaluate `max(min(r, g), min(max(r, g), b))`.

## Integration & Implementation Playbook

1. **Standardize contour winding and Y-axis convention:** Keep shape coordinates Y-up with clockwise outer boundaries and counter-clockwise holes (filled material on the right of directed segments, positive distance inside). Reject zero-length segments and emit no quad for empty glyphs.
2. **Choose encoding span and atlas padding:** Start with `angleThreshold = 3.0` radians and a full pixel range of `4` atlas texels ($D = 4 / s$ in shape units, where $s$ is texels per shape unit). Encode distances with `clamp(0.5 + d / D, 0, 1)` and reserve at least $\lceil sD/2 \rceil + 1$ texels of padding around each glyph rect to prevent atlas bleed.
3. **Upload as strictly linear RGBA/RGB without sRGB conversion:** Bind the atlas with linear/bilinear filtering, clamp-to-edge wrapping, sRGB decode **off**, and mipmaps disabled initially (screen-space derivatives handle anti-aliasing cleanly; mipmaps blur channel independence unless carefully biased).
4. **Decode fill coverage and effects in the fragment shader:** Compute screen pixel range $k \cdot sD$ (from uniform scale or `fwidth` screen derivatives of UVs), sample RGB, take `sd = median(rgb.r, rgb.g, rgb.b) - 0.5`, and compute anti-aliased opacity via `clamp(0.5 + screenPxRange * sd, 0.0, 1.0)`. For outlines, dropshadows, or outer glow, read true distance `D * (sample.a - 0.5)` from the MTSDF alpha channel.
5. **Keep baking offline or cache-driven:** Re-bake only when glyph geometry, atlas scale, or distance range changes—never when text quads move, scale, or rotate in 3D space.

## Performance Budget, Trade-offs & Verification

- **Bake & runtime costs:** Exhaustive CPU baking over a $W \times H$ tile with $E$ edges runs $W H E$ segment evaluations (e.g., 163,840 distance checks for a 64×64 glyph with 40 edges; 64 KiB for RGBA32F scratch before quantization to RGBA8). At runtime, rendering costs a single bilinear texture fetch and ~6 ALU ops per fragment—virtually identical to bitmap fonts while scaling smoothly to arbitrary 3D perspective.
- **Common pitfalls:** Turning on sRGB texture decoding bends the `0.5` zero-crossing and bloats or starves stroke weights. Taking the median *before* interpolation destroys sharp corners. Reversed contour winding or an unflipped Y axis inverts inside/outside fills. Omitting error correction on ultra-thin serif glyphs can leave isolated false contours; fall back to scalar SDF or run msdfgen's error-correction pass.
- **Verification checks:**
  - *Clockwise square fixture:* Bake `(0,0), (0,8), (8,8), (8,0)` with masks `RG, GB, RG, GB`, scale `s = 1`, translation `T = (1, 1)`, and 4-texel range. Texel `(0, 0)` (sampling `(-0.5, -0.5)`) must encode RGB `(0.375, 0.375, 0.375)` and alpha `0.5 - sqrt(2)/8` within `1e-6`; interior point `(0.5, 0.5)` must encode `0.625` across all four channels; boundary `(0, 1)` must encode `0.5`.
  - *Filtering order regression:* Interpolate halfway between `(0.2, 0.8, 0.8)` and `(0.8, 0.2, 0.8)` first, then take the median—the result must be `0.5` (not `0.8`, which pre-median filtering erroneously produces).
  - *Input validation:* Assert zero-length edges are rejected and empty contours emit zero draw quads.

## Source & Licensing

- **Repository:** [Chlumsky/msdfgen](https://github.com/Chlumsky/msdfgen)
- **License:** MIT — freely usable for offline atlas generation and runtime integration in commercial and open-source games.
