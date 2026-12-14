---
title: Pocketling
tagline: TypeScript pattern for projecting an interactive miniature 3D pet world onto a handheld in-world screen with inverse ray picking.
kind: library
category: gameplay-physics
tags:
  - diegetic-ui
  - camera-projection
  - raycasting
  - typescript
  - threejs
  - mini-world
  - gameplay
license: MIT
repo_url: https://github.com/kevintngo/pocketling
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/kevintngo/pocketling.git
author:
  github: kevintngo
  name: Kevin Ngo
  url: https://github.com/kevintngo
agent_prompt: |
  Adapt kevintngo/pocketling's in-world handheld screen projection and inverse ray-picking pattern into this Three.js/TypeScript game project.
  1. Read the upstream README and MIT LICENSE at https://github.com/kevintngo/pocketling first.
  2. Inspect `src/pet/world.ts` (`clampWalk` L21-L32 and `rayAt` L44-L64) to see the miniature camera ray reconstruction, analytic ground mound, and elliptical walk clamping.
  3. Ask the user before adding dependencies or overwriting files, and confirm whether the in-world display is square or rectangular (requiring aspect-ratio scaling on horizontal projection and inverse rays).
  4. Keep device-surface UVs, virtual display pixels, and miniature-world coordinates strictly separate; flip top-origin pointer Y exactly once; reject picks outside the display surface or behind the miniature camera's near plane.
  5. Verify with round-trip projection tests: assert center UV reproduces the miniature camera's forward vector, all four screen corners round-trip with subpixel accuracy and non-inverted axes, a walk request at `(0.72, 0)` clamps to `(0.36, 0)` along the ellipse, and rotating the physical handheld prop leaves the pet grounded inside its own world.
verify_note: Reviewed kevintngo/pocketling miniature-camera ray reconstruction and elliptical walk-boundary clamping in src/pet/world.ts.
---

> Open-source project by **[kevintngo](https://github.com/kevintngo)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Diegetic gadgets—handheld virtual pets, Pip-Boy maps, security monitors, sonar scopes, and miniature terrarium screens—feel magical when players can click directly onto the 3D prop's screen and interact with a living world inside it. **Pocketling** offers a clean, minimal TypeScript reference for **in-world screen projection and two-stage ray picking**: it runs a self-contained miniature 3D world with its own perspective camera, maps pointer hits on the handheld mesh's UV surface into miniature-world rays, intersects an analytic ground mound, and keeps the character cleanly grounded inside an elliptical boundary no matter how the player tilts or spins the physical device.

For Directed Games creators building tactile WebGPU/Three.js props, cozy desktop companions, or diegetic puzzle terminals, Pocketling's compact coordinate contract prevents the classic headaches of DPI scaling bugs, flipped Y axes, and host-rotation drift.

## Technical Architecture & Key Source Files

The core spatial math lives in a tight, zero-dependency TypeScript module:

- **Miniature camera projection & inverse ray casting:** [`rayAt`](https://github.com/kevintngo/pocketling/blob/2aff56d7ed699c8899a327a962eae069313d826e/src/pet/world.ts#L44-L64) constructs an orthonormal camera basis (`forward`, `right`, `up`) for the miniature world. Forward projection subtracts the eye position from a miniature-world point, projects onto the three basis axes, divides lateral/vertical offsets by `forwardDepth * tan(halfFov)`, and maps `[-1, 1]` into virtual display pixel coordinates while keeping Euclidean depth separate. The inverse operation takes a screen hit coordinate, scales `right` and `up` by the signed normalized coordinate times `tan(halfFov)`, adds `forward`, and normalizes into a miniature-world pick ray.
- **Elliptical walk clamping & analytic ground height:** [`clampWalk`](https://github.com/kevintngo/pocketling/blob/2aff56d7ed699c8899a327a962eae069313d826e/src/pet/world.ts#L21-L32) bounds horizontal movement within an ellipse via $k = \operatorname{hypot}(x / 0.36, z / 0.2)$; whenever $k > 1$, both coordinates divide by $k$ before resampling the analytic upper-ellipsoid ground mound (clamping the radial term before `sqrt` and clamping final height at `0`).

## Integration & Implementation Playbook

1. **Keep three coordinate frames strictly separated:** Never conflate (a) host viewport pixels / device-pixel-ratio coordinates, (b) the handheld screen's virtual pixel / UV space, and (c) the miniature pet world's local 3D space. Convert top-origin pointer Y into upward screen coordinates exactly once.
2. **Run a clean two-stage pick:** Raycast the player's pointer into the main 3D scene and accept hits *only* on the handheld's active display surface (checking nearest visible occluder first if physical buttons or fingers can block the glass). Interpolate the triangle UV on the screen quad, map it into the miniature display's normalized coordinates, and generate the second ray via `rayAt`.
3. **Solve ground intersection portably:** Intersect the miniature ray against the mound heightfield by stepping to bracket a sign change of `rayY(t) - groundHeight(rayX(t), rayZ(t))` and bisecting to the nearest positive hit $t > 0$, then pass the hit $(x, z)$ through `clampWalk` and resample ground height.
4. **Support rectangular screens cleanly:** Pocketling's base math targets a square display; if your in-world terminal or handheld screen is rectangular, apply the display aspect ratio consistently to the horizontal component in *both* forward projection and `rayAt`.
5. **Decouple host prop transforms from simulation:** Drive pet locomotion, physics, and ground contact strictly in miniature-world coordinates, and render the miniature scene into the handheld screen texture (or canvas) transformed by the physical prop's matrix—so shaking or rotating the device never offsets the pet's feet.

## Performance Budget, Trade-offs & Verification

- **Runtime cost:** Both camera projection and elliptical clamping are $O(1)$ arithmetic per frame; bracketing plus ~12 bisection iterations against an analytic ellipsoid takes negligible microseconds on CPU. Pre-cache camera basis vectors and reuse scratch `Vector3` instances to stay allocation-free at 120 Hz.
- **Common pitfalls:** Mixing CSS/viewport pixels with internal render-target pixels breaks picking immediately on Retina/HiDPI displays. Forgetting to reject points at or behind the miniature camera's near plane flips projected coordinates across the screen center. Letting the handheld's world transform bleed into the pet's locomotion frame causes the pet to slide whenever the player orbits the prop.
- **Verification checks:**
  - *Forward/inverse round-trip:* Verify the center UV reproduces the exact miniature camera forward vector, and project known points at the center and all four screen corners before regenerating rays through those pixels—assert subpixel agreement and non-inverted X/Y axes.
  - *Walk boundary check:* Pass target `(0.72, 0)` into `clampWalk` and assert it clamps exactly to `(0.36, 0)` with non-negative, finite mound height.
  - *Host rotation invariance:* Rotate the physical handheld mesh by arbitrary Euler angles, repeat corner picks and walk targets, and verify the pet stays cleanly grounded inside the miniature world.

## Source & Licensing

- **Repository:** [kevintngo/pocketling](https://github.com/kevintngo/pocketling)
- **License:** MIT — permissive for commercial and indie browser/WebGPU games and diegetic UI adaptations.
