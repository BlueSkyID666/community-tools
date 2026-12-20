---
title: "Three.js GPU Collision Rain"
tagline: "WebGPU/Three.js orthographic heightmap capture with compute-driven colliding rain streaks and surface splash sprites."
kind: library
category: shaders-vfx
platforms:
  - threejs
  - webgpu
tags:
  - threejs
  - webgpu
  - weather
  - gpu-particles
  - rain
  - compute-shaders
  - vfx
license: "MIT"
repo_url: "https://github.com/ektogamat/threejs-conference"
demo_url: ""
image_url: https://raw.githubusercontent.com/ektogamat/threejs-conference/main/public/preview.jpg
install_cmd: "git clone https://github.com/ektogamat/threejs-conference.git && cd threejs-conference && npm install"
author:
  github: "ektogamat"
  name: "ektogamat"
  url: "https://github.com/ektogamat"
agent_prompt: |
  Before integrating or porting GPU colliding rain from `ektogamat/threejs-conference`, read the upstream `README.md` and `LICENSE` (MIT).

  Inspect these key source files:
  - `src/world/weather/createCollisionHeight.js` (`CollisionHeight`, `getUV`, `frameSkip`, `visibilityStates`)
  - `src/world/weather/collisionHideObjects.js` (`collectCollisionHideObjects`)
  - `src/world/weather/createCollisionRain.js` (`DEFAULT_COUNT`, `computeInit`, `computeUpdate`, `computeSplashUpdate`, `syncCameraUniforms`, `verticalFade`, `splashMaterial`, `setDropCount`, `useDedicatedPass`)

  Then integrate or port the heightmap-colliding rain system into the user's Three.js / WebGPU project:
  1. Ask the user before adding dependencies or overwriting existing weather/renderer modules.
  2. Supply a local 5-frame horizontal grayscale splash atlas and a deterministic scalar hash function (neither is embedded in the shader excerpts).
  3. Wrap the orthographic height-capture state save/restore (exclusions, MRT, render target, override material) in a `try/finally` block, and clear uncovered texels to alpha 0 so out-of-footprint or sky pixels are handled safely.
  4. Verify UV mapping orientation `(u, v) = ((x - Cx)/W + 0.5, (z - Cz)/H + 0.5)`, toroidal XZ wrapping (`+S/2` wraps to `-S/2`), strict impact recycling (`Y < sampledY + 0.05`), independent splash cycle placement (`sampledY + 0.06`), and renderer state restoration with deterministic unit/harness tests.
verify_note: "Reviewed ektogamat/threejs-conference collision heightmap and GPU rain compute shaders at commit 8cc2059."
capabilities:
  - shader-vfx
  - lighting-post-processing
  - weather-precipitation
  - wind-simulation
  - dynamic-sky
  - atmospheric-scattering
  - ocean-water
  - fluid-simulation
search_terms:
  - real-time shaders
  - visual effects
  - realistic weather
  - dynamic weather
  - photorealistic sky
  - atmospheric scattering
  - realistic water
  - ocean waves
  - procedural terrain
  - erosion landscape
technology:
  - Three.js
  - WebGPU
threejs_integration: ready
related:
  - lygia
  - bevy
  - fluid-hierarchical-task-network
  - godot-voxel
---

> Open-source project by **[ektogamat](https://github.com/ektogamat)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Nothing breaks atmospheric immersion faster than rain falling straight through rooftops, canopies, and porch overhangs. **Three.js GPU Collision Rain** (from `ektogamat/threejs-conference`) demonstrates a lean, browser-native WebGPU/Three.js solution: it periodically renders the scene's upper surfaces from a downward-looking orthographic camera into a world-height texture, updates thousands of falling rain streaks inside a persistent compute buffer against that heightmap, and spawns independently animated splash billboards right on exposed rooftops and terrain.

For Directed Games builders working in **Three.js**, **WebGPU**, or weather-enabled **Directed Ocean** and **Directed Workbench** scenes, this architecture delivers physically grounded precipitation at a tiny GPU budget—no CPU raycasts, no per-drop collision events, and effortless camera-following toroidal volume wrapping.

## Technical Architecture & Key Source Files

The system pairs an orthographic top-down height capture pass with two decoupled compute kernels (raindrop streaks and surface splashes) feeding instanced transparent quads.

- **Top-down world-height capture**: [`createCollisionHeight.js#L5-L35`](https://github.com/ektogamat/threejs-conference/blob/8cc20593b2270e2ce832e7b7b44356705daddec4/src/world/weather/createCollisionHeight.js#L5-L35) (`CollisionHeight`) positions a downward orthographic camera above the viewer's XZ coordinates (`Y = 50`, `W = H = 100`, `near = 0.1`, `far = 80`) and renders into a nearest-filtered, mipmap-free half-float target using an override material that outputs world XYZ (with the green channel storing absolute world `Y`). [`createCollisionHeight.js#L37-L146`](https://github.com/ektogamat/threejs-conference/blob/8cc20593b2270e2ce832e7b7b44356705daddec4/src/world/weather/createCollisionHeight.js#L37-L146) (`getUV`, `frameSkip`, `visibilityStates`) throttles re-captures by a configurable frame-skip cadence and temporarily hides non-occluding meshes collected by [`collisionHideObjects.js#L1-L25`](https://github.com/ektogamat/threejs-conference/blob/8cc20593b2270e2ce832e7b7b44356705daddec4/src/world/weather/collisionHideObjects.js#L1-L25) (rain, sky, planes, smoke emitters), saving and restoring MRT bindings, render target, override material, and visibility flags.
- **Persistent GPU rain simulation**: [`createCollisionRain.js#L25-L184`](https://github.com/ektogamat/threejs-conference/blob/8cc20593b2270e2ce832e7b7b44356705daddec4/src/world/weather/createCollisionRain.js#L25-L184) (`DEFAULT_COUNT`, `computeInit`, `computeUpdate`) allocates per-instance storage buffers for 500–5,000 drops covering a `60 x 60` XZ volume offset 15 units forward along the horizontal view direction ([`createCollisionRain.js#L237-L258`](https://github.com/ektogamat/threejs-conference/blob/8cc20593b2270e2ce832e7b7b44356705daddec4/src/world/weather/createCollisionRain.js#L237-L258) `syncCameraUniforms`). Each dispatch advances `position += velocity`, wraps XZ toroidally around the moving rain volume, samples the heightmap, and immediately recycles any drop whose `Y < sampledY + 0.05` back into the upper spawn band (`Y in [20, 35]`).
- **Decoupled surface splash simulation**: [`createCollisionRain.js#L186-L235`](https://github.com/ektogamat/threejs-conference/blob/8cc20593b2270e2ce832e7b7b44356705daddec4/src/world/weather/createCollisionRain.js#L186-L235) (`computeSplashUpdate`) avoids expensive drop-to-splash synchronization by driving each splash instance with an independent phase `q = time * splashSpeed + 6.28 * hash(index)`. Whenever `floor(q)` increments, the splash hashes a fresh XZ location, snaps to `sampledY + 0.06`, and re-samples height whenever toroidal volume wrapping shifts either horizontal coordinate.
- **Streak & splash billboard rendering**: [`createCollisionRain.js#L260-L388`](https://github.com/ektogamat/threejs-conference/blob/8cc20593b2270e2ce832e7b7b44356705daddec4/src/world/weather/createCollisionRain.js#L260-L388) (`verticalFade`, `splashMaterial`, `setDropCount`) and [`createCollisionRain.js#L454-L486`](https://github.com/ektogamat/threejs-conference/blob/8cc20593b2270e2ce832e7b7b44356705daddec4/src/world/weather/createCollisionRain.js#L454-L486) (`useDedicatedPass`) draw depth-tested, non-depth-writing `0.13 x 0.13` splash quads (crossfading adjacent frames of a 5-frame horizontal grayscale atlas with randomized scale) ahead of `0.04 x 1.1` upright rain streak billboards shaped by a squared centerline mask and smooth UV end fades.

## Integration & Implementation Playbook

Data and coordinate contracts to maintain in a Three.js or custom WebGPU port:

- **World-to-heightmap UV mapping**: In a Y-up world with capture center `C = (Cx, Cy, Cz)` and spans `(W, H)`, map world XZ via `u = (x - Cx) / W + 0.5` and `v = (z - Cz) / H + 0.5`. Double-check your backend's texture row origin (WebGPU vs. WebGL Y-flip) against known elevation test pads so impacts are never mirrored.
- **Per-update velocity cadence**: Upstream fall velocity (`-0.7 + 0.07 * (h - 0.5)`) is defined per compute dispatch rather than multiplied by `dt`. Drive rain updates on a fixed 60 Hz simulation step (or scale explicitly by `dt * 60`) while keeping splashes on a continuous seconds clock.
- **Resource lifecycle**: The height capture owns its render target and override material; the rain module owns its instanced meshes, materials, and atlas. Dispose rain before tearing down the height capture, and guard capture state swaps with `try/finally` so a render error never leaves scene objects permanently hidden.

Porting steps:

1. **Build the orthographic height capture**: Allocate a `256 x 256` (scalable) RGBA16F nearest-filtered target with depth testing enabled. Clear uncovered texels to alpha `0` and write alpha `1` from the world-position override shader so out-of-coverage regions are detectable. Run one initial capture before the first rain tick.
2. **Initialize persistent GPU buffers**: Allocate `position (vec3)`, `velocity (vec3)`, `splashPosition (vec3)`, and `splashCycle (u32)` for `N` instances (`500`–`5,000`). Seed initial XZ across the rain footprint, `Y = 25 * hash`, zero horizontal velocity, and a sentinel initial splash cycle so every splash places cleanly on frame one.
3. **Implement the drop update kernel**: Add velocity, apply toroidal XZ wrap `d' = S * fract((d + S/2) / S) - S/2`, sample heightmap `(u, v)`, and when alpha indicates valid coverage and `Y < sampledY + 0.05`, respawn `Y = 20 + 15 * h` along with fresh XZ and vertical speed derived from `index + 1000 * time` with distinct hash offsets (`77.7`, `11.1`, `44.4`, `99.9`). Recycle drops falling below a lower floor bound when outside capture coverage.
4. **Implement the splash update kernel**: Compute `q = time * splashSpeed + 6.28 * hash(index)`. On cycle rollover, pick fresh XZ using `index + 196613 * cycle` (and `+ 77777` for Z) and place at `sampledY + 0.06`. Wrap horizontally every tick, re-sampling height if wrapped, and suppress splashes on uncovered or out-of-bounds texels.
5. **Render splashes then streaks**: Draw depth-tested transparent splashes first using a locally generated 5-frame horizontal grayscale atlas (blending `floor(5f)` and `min(floor(5f) + 1, 4)` by `fract(5f)` where `f = fract(q)`), followed by upright rain streaks offset `+0.825` locally. Insert compute-to-render barriers between dispatches and draws.

## Performance Budget, Trade-offs & Verification

- **Memory & dispatch budget**: At 16-byte `vec3` alignment plus 4-byte cycle indices, particle buffers require `52 * N` bytes (~260 KB at `N = 5,000`). An RGBA16F + 32-bit depth capture target of resolution `R` uses `12 * R^2` bytes (~786 KB at `256 x 256`). Each active frame executes `2N` compute invocations, `N`–`3N` heightmap lookups, and `2N` transparent instanced quads—plus the scene draw cost of the orthographic depth-height capture on non-skipped frames.
- **Known trade-offs & pitfalls**:
  - *Single top-surface height*: Depth testing stores only the highest roof per texel, so rain cannot collide separately with stacked bridges or multi-story balconies.
  - *Tall structures*: Roofs exceeding the orthographic camera's `Y = 50` or respawn band `[20, 35]` either clip out of the heightmap or trigger instant respawn loops; size camera height and spawn ceiling to your tallest level geometry.
  - *Dynamic count resizing*: Upstream `setDropCount` alters draw count without resizing compute dispatch capacity; clamp draw counts to allocated buffer capacity or reallocate cleanly.
- **Verification checks**:
  - *Exact collision & splash fixture*: Place a flat height-10 surface under capture center `(0, 50, 0)` with `W = H = 100` and rain center `(5, 0)` (`20 x 20` span). Advance a drop at `(24, 10.5, 0)` with velocity `(0, -0.7, 0)` to `Y = 9.8` and wrapped `X = 4` (`UV = (0.54, 0.50)`). Because `9.8 < 10.05`, stubbing respawn hashes `(Y, X, Z, speed) = (0.5, 0.75, 0.25, 0.5)` must yield `(10, 27.5, -5)` and `vy = -0.7`. For a splash with phase `0`, `time = 0.25`, `speed = 6` (`q = 1.5`), prior cycle `0`, and placement hashes `(0.5, 0.5)`, assert cycle `1`, position `(5, 10.06, 0)`, and a 50/50 blend between atlas frames `2` and `3`.
  - *Boundary & state-hygiene checks*: Confirm `Y == sampledY + 0.05` does not recycle while one ULP lower does, `+S/2` wraps to `-S/2`, capture calls without a camera leave frame counters untouched, and every renderer state flag returns intact after capture.

## Source & Licensing

- **Repository**: [https://github.com/ektogamat/threejs-conference](https://github.com/ektogamat/threejs-conference)
- **License**: `MIT` — permissive license suitable for commercial and indie Three.js/WebGPU games with upstream attribution.
