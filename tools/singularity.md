---
title: Singularity
tagline: Real-time Three.js black-hole gravitational lensing shader using inverse-square steered raymarching and rotating volumetric accretion-disk noise.
kind: library
category: rendering-lighting
platforms:
  - threejs
  - webgpu
  - webgl
tags:
  - black-hole
  - gravitational-lensing
  - raymarching
  - threejs
  - shaders
  - webgpu
  - space-vfx
license: ""
repo_url: https://github.com/MisterPrada/singularity
demo_url: https://singularity.misterprada.com
image_url: ""
install_cmd: git clone https://github.com/MisterPrada/singularity.git
author:
  github: MisterPrada
  name: MisterPrada
  url: https://github.com/MisterPrada
verify_note: Reviewed MisterPrada/singularity steered raymarch black-hole lensing loop, accretion disk shaping, and compositing logic.
agent_prompt: |
  You are helping a game developer study or port the black-hole gravitational lensing raymarcher from MisterPrada/singularity (https://github.com/MisterPrada/singularity) into a Three.js, WebGPU/TSL, or WGSL/GLSL game scene.
  1. Read the repository README and check the upstream repository for license terms first; because no license is declared in catalog metadata, warn the user to verify redistribution rights before copying code verbatim and offer a clean-room implementation of the mathematical technique.
  2. Inspect src/Experience/Worlds/MainWorld/BlackHole.js (uniforms, startCoords, steerMag, alphaAcc) to understand the proxy-sphere entry, coordinate swizzle, delayed-turn double-advance loop, rotating disk emission/opacity, and sky compositing.
  3. Ask the user whether they are targeting Three.js WebGPU/TSL, GLSL fragment shaders, or WGSL compute/fragment passes, and whether the black hole moves/rotates in world space.
  4. Ask before adding dependencies or overwriting existing shader/scene files.
  5. Preserve key contracts: transform camera position and ray direction consistently into proxy-local space before swizzling (x, y, z) -> (x, -z, y), keep the delayed-turn double-advance order (compute turn at p, shade at p + s*d, advance to p + 2*s*d, commit new d), guard r <= 1e-6 and vanishing candidate directions, and composite disk/sky via lerp(C, sky, 1 - A) with consistent color-space conversions.
  6. Verify with the 1-iteration analytical fixture (p = (0.5, 0, 0), d = (0, 1, 0), s = 0.0071, P = 0.3 -> sample (0.5, 0.0071, 0), end (0.5, 0.0142, 0), turn coeff 0.00852), origin-guard check, core-radius (< 0.13) black-opaque check, and the 2-step red/green/blue-sky compositing check within 1e-6.
capabilities:
  - lighting-post-processing
  - global-illumination
  - dynamic-sky
  - atmospheric-scattering
  - reflections
  - procedural-cities
  - living-cities
  - webgpu-optimization
search_terms:
  - photorealistic lighting
  - real-time rendering
  - photorealistic sky
  - atmospheric scattering
  - cinematic lighting
  - post-processing
  - procedural cities
  - urban environments
  - WebGPU performance
  - draw call optimization
technology:
  - Three.js
  - WebGPU
  - WebGL
threejs_integration: ready
related:
  - bgfx
  - drei
  - babylon-js
  - brush
---

> Open-source project by **[MisterPrada](https://github.com/MisterPrada)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

True general-relativistic geodesic integration looks extraordinary, but full Schwarzschild/Kerr ODE solvers can burn huge fragment budgets in browser games. **Singularity** achieves an unmistakable, filmic black-hole silhouette—complete with Einstein-ring sky warping, a swirling accretion disk, and a crisp event-horizon shadow—using an art-directable **inverse-square steered raymarch** rendered on a simple unit-sphere proxy mesh in Three.js.

For Directed Games teams building sci-fi vistas, cosmic boss arenas, or stylized WebGPU/Three.js skyboxes (for instance alongside **Directed Lighting** environment maps), Singularity shows how to turn a 10-scalar ray state and a single repeating RGB noise texture into an iconic hero centerpiece without leaving standard real-time shader pipelines.

## Technical Architecture & Key Source Files

The entire lensing and accretion-disk pass lives inside `src/Experience/Worlds/MainWorld/BlackHole.js`, structured as a self-contained proxy-mesh shader graph.

- **Uniforms & proxy-sphere entry** ([BlackHole.js#L34-L55](https://github.com/MisterPrada/singularity/blob/51313b398583a84c9347470ce4b575e05739e302/src/Experience/Worlds/MainWorld/BlackHole.js#L34-L55), [BlackHole.js#L98-L143](https://github.com/MisterPrada/singularity/blob/51313b398583a84c9347470ce4b575e05739e302/src/Experience/Worlds/MainWorld/BlackHole.js#L98-L143)): Defines defaults (`N = 128` steps, `s = 0.0071`, steering power `P = 0.3`, start jitter `0.01`, event-horizon core radius `0.13`, band half-width `w = 0.03`). Swizzles coordinates `(x, y, z) → (x, -z, y)` so the accretion disk lies in march-space `XY` with `Z` as height, and handles both exterior camera entry (front face) and interior fly-throughs (camera origin on back face).
- **Delayed-turn, double-advance inverse-square steering** ([BlackHole.js#L146-L198](https://github.com/MisterPrada/singularity/blob/51313b398583a84c9347470ce4b575e05739e302/src/Experience/Worlds/MainWorld/BlackHole.js#L146-L198)): At each step, computes the candidate deflected direction at the current position `p` via `d' = normalize(d - (p / r) * (s * P / r²) * clamp(2 * (1 - r), 0, 1))`, which smoothly fades to zero at the proxy sphere boundary (`r = 1`). Crucially, the loop shades the disk at `p + s * d`, advances a second step to `p + 2 * s * d` along the *old* direction, and only then commits `d'`.
- **Rotating disk field & front-to-back compositing** ([BlackHole.js#L200-L238](https://github.com/MisterPrada/singularity/blob/51313b398583a84c9347470ce4b575e05739e302/src/Experience/Worlds/MainWorld/BlackHole.js#L200-L238)): Evaluates planar radius `ρ`, twists XY around `Z` by `4.270 * ρ - 0.1 * t`, samples repeating RGB noise across three vertical height lobes `c ∈ {-w, 0, +w}` (plus a `1.002×` UV finite-difference offset `n - m` to sharpen plasma filaments), maps color through a warm-to-black spline ramp (`0.050: (0.95, 0.71, 0.44)`, `0.425: (0.14, 0.05, 0.03)`, `1.0: black`, gain `2`, bias `(0.14, 0.129, 0.09)`), and overrides samples inside `r < 0.13` to opaque black. Accumulates via `C' = lerp(C, S, (1 - A) * a)` and `A' = A + (1 - A) * a`, then unswizzles the final bent ray `d` to sample the equirectangular sky and blends `lerp(C, sky, 1 - A)`.

## Integration & Implementation Playbook

1. **Keep entry origin and ray direction in one consistent local space**: Upstream mixes local proxy positions with world-space camera/fragment vectors, which assumes an unrotated/unscaled proxy. In a general 3D game scene, transform both camera origin and ray direction into the unit sphere's local space first, compute the exact ray-sphere entry (`0` if inside, nearest `t >= 0` if outside), and apply the `(x, y, z) → (x, -z, y)` swizzle to both.
2. **Preserve the exact double-advance step order and singularity guards**: Changing the loop to single-advance or committing `d'` before moving alters the Einstein-ring silhouette noticeably. Guard `r <= 1e-6` and `length(candidate_d) <= 1e-6` by retaining `d` (still advancing and shading) so central rays never generate NaN pixels.
3. **Wire self-contained procedural noise and color-space conversions**: You can drop the technique straight into WebGPU/WGSL or GLSL using a tileable 2D RGB noise texture (with bilinear repeat filtering) and cubic `smoothstep` remaps for radial (`1 → 0`) and height (`w → 0`) falloffs. Remember that the output is a fully composited emissive RGB color (including the bent background sky), not an alpha-blended transparent surface—render it into an unlit/emissive pass and keep sRGB/linear conversions consistent between disk and skybox.
4. **Adapt step count dynamically by screen coverage**: Expose `N` (e.g., `48–128` steps) and start-ray blue-noise jitter (`0.01`) as quality uniforms so mobile GPUs or distant black holes don't pay full 128-step fragment cost.

## Performance Budget, Trade-offs & Verification

- **Fragment & texture budget**: At default `N = 128`, each shaded fragment runs `128` turns, `256` position advances, up to `256` disk noise fetches (two UV taps per step), and `1` environment lookup—roughly `25.7M` logical texture fetches across `100,000` covered pixels. Per-ray register state stays tiny at `10` floats (`40` bytes: `p`, `d`, `C`, `A`). Note that core hits (`r < 0.13`) in upstream keep marching rather than early-exiting; adding an early break once `A > 0.999` or `r < 0.13` is an easy speed win once visual parity is confirmed.
- **Common pitfalls**:
  - *Tilted/drifting accretion disk under object rotation*: Caused by mixing world-space ray directions with local-space proxy entry points.
  - *White/black NaN dot dead center*: Missing `r <= 1e-6` guard in `1 / r²` steering.
  - *Overbright washed-out ring*: Substituting additive premultiplied blending for `lerp(C, S, (1 - A) * a)` and `lerp(C, sky, 1 - A)`, or mixing linear disk RGB with sRGB skybox RGB inconsistently.
- **Verification checklist**:
  - **1-step analytic lensing fixture**: Disable jitter, start at `p = (0.5, 0, 0)`, `d = (0, 1, 0)`, `s = 0.0071`, `P = 0.3`. Assert sample position `(0.5, 0.0071, 0)`, end position `(0.5, 0.0142, 0)`, and committed direction `(-0.00852, 1, 0) / sqrt(1.0000725904)` within `1e-6`.
  - **Boundary & core tests**: Verify zero turn at `r = 1` for tangential rays, straight `2 * N * s` travel when `P = 0`, finite zero-turn handling at `p = (0, 0, 0)`, and opaque black override for `r < 0.13`.
  - **Compositing regression**: Feed red `(1, 0, 0)` then green `(0, 1, 0)` at opacity `0.5` each over blue sky `(0, 0, 1)`—assert `C = (0.375, 0.25, 0)`, `A = 0.75`, and pre-conversion RGB `(0.28125, 0.1875, 0.25)` within `1e-6`.

## Source & Licensing

- **Repository**: [https://github.com/MisterPrada/singularity](https://github.com/MisterPrada/singularity)
- **Live Demo**: [https://singularity.misterprada.com](https://singularity.misterprada.com)
- **License**: Not specified in catalog metadata — **verify the upstream repository's license terms** before copying code into commercial or indie games, or re-implement the steered raymarching math cleanly from first principles.
