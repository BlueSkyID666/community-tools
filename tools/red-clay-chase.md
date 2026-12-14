---
title: Red Clay Chase
tagline: Compact JavaScript 2D OBB SAT collision solver and kinematic-to-dynamic traffic handoff pattern for arcade driving games.
kind: library
category: gameplay-physics
tags:
  - vehicle-physics
  - sat-collision
  - obb
  - traffic-ai
  - arcade-driving
  - javascript
  - gameplay
license: MIT
repo_url: https://github.com/noclipepe/red-clay-chase
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/noclipepe/red-clay-chase.git
author:
  github: noclipepe
  name: noclipepe
  url: https://github.com/noclipepe
agent_prompt: |
  Adapt noclipepe/red-clay-chase's OBB SAT collision solver and kinematic-to-dynamic traffic handoff into this JavaScript/TypeScript driving or chase game.
  1. Read the upstream README and MIT LICENSE at https://github.com/noclipepe/red-clay-chase first.
  2. Inspect `js/game.js` (`sat` L249-L273, `resolve` L272-L298, `pair` L299-L319) to study the 4-axis OBB overlap test, contact-point averaging, impulse resolution, and lane-follower handoff threshold.
  3. Ask before adding dependencies or overwriting files; clarify whether to integrate alongside a Three.js/WebGPU car controller or a 2D canvas/top-down engine.
  4. Enforce single transform ownership (suppress lane writes the moment a civilian car hands off to dynamic motion), preserve pre-impact tangent velocity during handoff, separate overlaps beyond `0.01` slop in inverse-mass ratios, and apply `1.18` restitution + `±0.4j` Coulomb friction clamping.
  5. Verify with deterministic fixtures: two equal `1000 kg` vehicles colliding centrally at `-4 m/s` relative normal velocity must exchange `2360 N*s` normal impulse and separate at `0.72 m/s`; test `2.39 m/s` vs. `2.41 m/s` impacts against ordinary lane traffic to confirm the `2.4 m/s` handoff threshold and single-owner write continuity.
verify_note: Reviewed noclipepe/red-clay-chase 4-axis OBB SAT, rigid-body yaw impulse resolution, and traffic collision handoff in js/game.js.
---

> Open-source project by **[noclipepe](https://github.com/noclipepe)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

In open-road chase games, simulating every background car with full rigid-body suspension burns CPU and causes AI traffic to pile up chaotically. Yet keeping traffic strictly on rails makes collisions feel lifeless. **Red Clay Chase** solves this cleanly in ~70 lines of readable JavaScript: background cars cruise cheaply along kinematic lane splines until a meaningful impact crosses a velocity threshold (or a police cruiser rams them), at which point ownership **hands off seamlessly** to a 2D rigid body carrying the car's exact pre-impact world velocity and yaw—sending struck vehicles spinning across the road with realistic impulse and angular recoil.

For Directed Games builders creating arcade racers, desert road-chase scenes (e.g., paired with **Directed Desert** terrain), or lightweight Three.js browser action games, this pattern delivers punchy, satisfying vehicle takedowns without importing a heavy full-3D physics engine.

## Technical Architecture & Key Source Files

Everything needed for planar vehicle collision and traffic handoff is encapsulated in three functions inside `js/game.js`:

- **4-axis OBB Separating Axis Test (SAT):** [`sat`](https://github.com/noclipepe/red-clay-chase/blob/a929a5327982b9d220c31e751316b385a11c6b1f/js/game.js#L249-L273) projects both oriented bounding rectangles onto each car's forward and lateral unit vectors (`radius = halfLength * |dot(fwd, u)| + halfWidth * |dot(lat, u)|`), immediately rejecting non-positive overlaps and tracking the minimum-penetration axis oriented from body `B` toward `A`. Contact position averages corners falling inside the opposing box (with `0.03` margin), falling back to the midpoint.
- **2D planar impulse & yaw resolution:** [`resolve`](https://github.com/noclipepe/red-clay-chase/blob/a929a5327982b9d220c31e751316b385a11c6b1f/js/game.js#L272-L298) computes contact-point velocity `(vx + omega * rz, vz - omega * rx)` and directional effective inverse mass $K(d) = m_A^{-1} + m_B^{-1} + (r_{zA} d_x - r_{xA} d_z)^2 I_A^{-1} + (r_{zB} d_x - r_{xB} d_z)^2 I_B^{-1}$. After splitting penetration beyond `0.01` slop proportionally by inverse mass, it skips separating contacts, computes normal impulse $j = -1.18 \, v_{\text{rel},n} / K(n)$ (coefficient of restitution `0.18`), clamps the tangent friction impulse to $\pm 0.4 j$, and applies opposite linear and yaw impulses.
- **Thresholded lane-to-dynamic handoff:** [`pair`](https://github.com/noclipepe/red-clay-chase/blob/a929a5327982b9d220c31e751316b385a11c6b1f/js/game.js#L299-L319) keeps a lane-following civilian vehicle effectively kinematic (zero inverse mass/inertia) whenever absolute relative normal impact speed stays below `2.4 m/s` (unless struck by a police vehicle). Once a mobile civilian car receives a positive impulse above threshold, it transitions to free dynamic motion with its corrected velocity preserved and lane steering disabled.

## Integration & Implementation Playbook

1. **Maintain a unified planar body state:** Give every vehicle horizontal position `(x, z)`, yaw angle, world velocity `(vx, vz)`, yaw rate $\omega$, `invMass`, and `invInertia`. While a car follows a lane spline, derive its world velocity directly from lane speed × spline tangent so its momentum is always valid the instant a crash occurs.
2. **Enforce strict single ownership on handoff:** Model vehicle mode as an explicit state (`LANE_KINEMATIC` vs. `FREE_DYNAMIC`). When `pair` triggers handoff on a positive impact impulse, flip the mode immediately, apply the contact impulse once, and block the lane controller from writing position or yaw for that vehicle.
3. **Add broad-phase spatial binning and substepping:** Group vehicles into a coarse 2D spatial grid so `sat` runs only on nearby pairs (each unordered pair once in stable order). When top speeds cause per-tick travel to approach half a vehicle's width, split the physics update into fixed substeps to prevent tunneling.
4. **Define a clean post-crash lifecycle:** Once a civilian car enters `FREE_DYNAMIC`, apply tire drag/damping until it comes to a stop, then either leave it as a dynamic hazard, smoothly steer it back onto a clear lane after recovery, or recycle/despawn it once behind the camera.

## Performance Budget, Trade-offs & Verification

- **Compute cost:** Each OBB pair test performs only 4 axis projections (`O(1)` arithmetic, zero allocations if scratch vectors are reused). With spatial hashing over 50–100 active road vehicles, full collision + handoff easily completes in well under 0.2 ms per tick in JavaScript.
- **Common pitfalls:** Allowing both the lane spline updater and the physics integrator to write the car's transform in the same frame causes violent snapping. Initializing a handed-off vehicle with `(0, 0)` velocity instead of its lane tangent velocity makes highway traffic feel like parked cardboard boxes. Note that momentum is conserved only when both vehicles are dynamic; low-speed bumps against kinematic lane cars behave like impacts against heavy walls by design.
- **Verification checks:**
  - *Central impulse fixture:* Two equal `1000 kg` dynamic bodies colliding head-on at `-4 m/s` relative normal velocity with zero tangential motion must produce a normal impulse of exactly `2360 N·s` and separate at `0.72 m/s`.
  - *Handoff threshold boundary:* Test ordinary player impacts against a lane car at `2.39 m/s` (stays kinematic on lane) vs. `2.41 m/s` (hands off to dynamic mode), plus a `< 2.4 m/s` police-car tap (hands off immediately).
  - *Continuity & ownership audit:* Log transform writers across side-swipe and rear-end impacts to confirm position, velocity, and yaw stay continuous across the handoff tick and only the dynamic solver writes the vehicle afterward.

## Source & Licensing

- **Repository:** [noclipepe/red-clay-chase](https://github.com/noclipepe/red-clay-chase)
- **License:** MIT — permissive for commercial and indie games and custom Three.js/TypeScript vehicle controllers.
