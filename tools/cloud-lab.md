---
title: Cloud Lab
tagline: Seeded 3D byte-volume cumulus scaffolding and WebGL ray-marched volumetric clouds with smooth ellipsoid unions, carved clefts, and temporal stability tests.
kind: library
category: rendering-lighting
platforms:
  - webgl
  - threejs
tags:
- volumetric-clouds
- raymarching
- shaders
- webgl
- atmosphere
- signed-distance
- lighting
- procedural
license: ""
repo_url: https://github.com/lovisdotio/cloud-lab
demo_url: https://cloud-lab-lovis.vercel.app
image_url: https://raw.githubusercontent.com/lovisdotio/cloud-lab/main/preview.jpg
install_cmd: git clone https://github.com/lovisdotio/cloud-lab.git
author:
  github: lovisdotio
  name: lovisdotio
  url: https://github.com/lovisdotio
agent_prompt: |
  Study and adapt the seeded volumetric cloud scaffolding and ray-marching architecture from https://github.com/lovisdotio/cloud-lab into my 3D renderer.
  1. Read the upstream README and inspect the repository for license terms first; because no explicit license is listed in registry metadata, confirm permissions before copying code and prefer a clean-room port of the math/architecture if unlicensed.
  2. Inspect `engine/forms.mjs` (`scaffold`, lines 13-47), `engine/volume.glsl` (`cleft`, lines 68-86), and `tests/stability.mjs` (`checkStability`, lines 4-26).
  3. Ask before adding dependencies or modifying my sky/atmosphere shaders, and confirm target backend (Three.js WebGL2 3D texture or WebGPU WGSL `texture_3d`).
  4. Preserve the shared world-to-volume coordinate mapping across generation, lighting, and ray-marching (texel centers at half-integer indices, larger byte values farther inside, approximate distance field—never use as exact sphere-tracing steps), plus Beer-Lambert front-to-back transmittance accumulation (`t = exp(-extinction * density * ds)`).
  5. Verify with automated checks: a single ellipsoid surface point encodes ~`128`, uniform optical depth `1.0` produces transmittance ~`0.3679` invariant to doubling step count, and a moving-camera stability pass tracks thin backlit wisps for temporal luma spikes separate from silhouette motion.
verify_note: Reviewed lovisdotio/cloud-lab 3D ellipsoid scaffold builder, cumulus cleft shader, and temporal stability test at commit f248776.
capabilities:
  - volumetric-clouds
  - cloud-shadows
  - dynamic-sky
  - procedural-weather
search_terms:
  - cumulus clouds
  - realistic weather
  - raymarched clouds
  - moving cloud cover
  - temporal cloud stability
technology:
  - Three.js
  - WebGL
  - GLSL
  - JavaScript
threejs_integration: adaptation
feature_compat:
  volumetric-clouds: webgl-only
  ellipsoid-scaffold: native
  temporal-stability-tests: native
related:
  - solstice
  - three-geospatial
  - directed-lighting
  - threejs-skills
benchmarks: "112x80x112 8-bit 3D scaffold volume with automated 16x13 wisp temporal-stability regression harness."
---

> Open-source project by **[lovisdotio](https://github.com/lovisdotio)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Pure procedural 3D FBM noise often yields featureless, cottony fog instead of convincing cumulus clouds with billowing crowns, flat condensation bases, and dark sunlit clefts. **Cloud Lab** solves this structurally by baking a deterministic scaffold of smoothly unioned ellipsoids into a compact 3D byte volume, then carving distorted channels and base erosion directly in the WebGL ray-marcher.

For Directed Games environments—such as vast horizons in **Directed Ocean**, heat-haze skies over **Directed Desert**, or real-time skyboxes in **Directed Lighting**—Cloud Lab offers a practical WebGL/WebGPU blueprint for hero volumetric cloud banks that stay art-directable via seeds, remain decoupled from exposure, and include an explicit temporal-stability test harness to catch shimmer during camera motion.

## Technical Architecture & Key Source Files

Cloud Lab splits cloud authoring into deterministic CPU-side macro shape generation, GPU-side micro erosion + volumetric integration, and automated visual stability checking:

- **Smooth-Union 3D Ellipsoid Scaffold:** [`engine/forms.mjs`](https://github.com/lovisdotio/cloud-lab/blob/f248776f42401642afb877dee238faee870b957b/engine/forms.mjs#L13-L47) (`scaffold`) rasterizes seeded overlapping ellipsoids into a `112 × 80 × 112` single-byte 3D volume. For each voxel center, offsets from a puff center are normalized by its three radii to length `q`; using the smallest radius `r`, the candidate byte is `127.5 + (127.5 / 0.84) * r * (1 - q)`. Overlapping lobes blend via quadratic smooth maximum (`max(b, v) + max(0, w - |b - v|)² / (4w)`), producing continuous, rounded cloud silhouettes where higher byte values lie deeper inside the volume.
- **Cumulus Clefts & Condensation Base Clipping:** [`engine/volume.glsl`](https://github.com/lovisdotio/cloud-lab/blob/f248776f42401642afb877dee238faee870b957b/engine/volume.glsl#L68-L86) (`cleft`) decodes the byte volume, carves two warped negative-space channels between lobes so sunlight can penetrate deep pockets, and trims the underside against a noisy condensation altitude while keeping the broad silhouette intact.
- **Temporal Stability Harness:** [`tests/stability.mjs`](https://github.com/lovisdotio/cloud-lab/blob/f248776f42401642afb877dee238faee870b957b/tests/stability.mjs#L4-L26) (`checkStability`) tracks a small `16 × 13` pixel wisp region across frames during camera motion to catch flickering and temporal intensity spikes independently of expected silhouette drift.

## Integration & Implementation Playbook

1. **Unify World-to-Volume Mapping:** Pass the same seed, local bounding box center, and positive extents to the CPU scaffold generator, light march, and primary ray-march pass. Sample texel centers at half-integer indices and preserve the sign convention (values `> 127.5` inside, `127.5` on surface).
2. **Rasterize Bounded Ellipsoid Puffs:** Stack seeded lobes of shrinking radius above a shared base so minor turrets cling naturally to the main tower. Restrict voxel writes to each puff's expanded bounding box to keep CPU generation fast on biome load or weather shifts.
3. **Decode Density Without Sphere-Tracing Assumptions:** Unpack each 8-bit sample with `(value - 127.5) * 0.84 / 127.5` and remap a controlled edge band into non-negative density `ρ`. Treat the encoded field as an approximate shape scaffold—never take large sphere-tracing steps from it, or rays will tunnel through thin edges.
4. **March Front-to-Back With Independent Lighting:** Intersect the camera ray with the volume AABB and evaluate fixed midpoint intervals `ds`. Compute per-step transmittance `t = exp(-extinction * ρ * ds)`, accumulate `radiance += scatteredLight * transmittance * (1 - t)`, multiply `transmittance *= t`, and early-exit once `transmittance < 0.01`. Estimate direct sunlight via a bounded secondary march toward the sun (or a cached low-res shadow volume) using the same density field, then composite the transmitted sky background last.
5. **Isolate Temporal Reprojection:** Keep density evaluation independent of exposure and temporal history; if applying TAA or temporal upscaling on a moving camera, reproject motion vectors and invalidate disoccluded cloud edges before blending.

## Performance Budget, Trade-offs & Verification

- **VRAM & Ray-March Cost:** The `112 × 80 × 112` `R8` 3D texture occupies **1,003,520 bytes (~0.96 MiB)** before mipmaps. The dominant GPU cost is the nested sunlight march—multiplying primary occupied steps by light-march sample counts. Pre-baking or amortizing a lower-resolution 3D light cache plus conservative empty-space skipping keeps frame times smooth at 60 FPS, while early-exiting below `0.01` transmittance bounds residual background error to under 1%.
- **Common Pitfalls:**
  - *Tiling & flicker under camera travel:* A static hero screenshot easily hides repeating noise patterns or bright-edge aliasing while flying past clouds; always verify on a moving camera spline.
  - *Coupled light/view step budgets:* Bound sunlight samples separately from primary ray steps so dense cumulus cores do not trigger runaway fragment shader latency.
- **Verification Checklist:**
  - *Encoding & Transmittance Invariants:* Assert that a point lying directly on a single ellipsoid surface encodes to `~128`, and that marching a uniform slab of optical depth `1.0` returns transmittance `~0.3679` (`e⁻¹`) both at baseline and doubled step counts.
  - *Backlit Wisp Stability:* Test three distinct seeds with the sun positioned behind a thin cloud edge, fly along a fixed camera path, and pan back. Track a `16 × 13` pixel region across 10 frames (for the pinned reference scene, mean 8-bit luma remains in `115–190` with no frame-to-frame jump exceeding `12`) while recording GPU frame time.

## Source & Licensing

- **Repository:** [lovisdotio/cloud-lab](https://github.com/lovisdotio/cloud-lab)
- **Live Demo:** [cloud-lab-lovis.vercel.app](https://cloud-lab-lovis.vercel.app)
- **License:** Not declared in repository metadata — inspect the upstream repository and verify usage and asset redistribution terms before incorporating code or assets into a commercial game.
