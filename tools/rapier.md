---
title: Rapier
tagline: Fast 2D/3D Rust and WASM physics engine with a sweep-and-slide character controller featuring autostep stairs, slope sliding, and pushing.
kind: library
category: gameplay-physics
platforms:
  - universal
  - threejs
  - rust
tags:
  - physics
  - character-controller
  - rust
  - wasm
  - shape-cast
  - collision
  - threejs
license: Apache-2.0
repo_url: https://github.com/dimforge/rapier
demo_url: ""
image_url: https://raw.githubusercontent.com/dimforge/rapier/master/website/static/img/rapier_debug_render.png
install_cmd: cargo add rapier3d
author:
  github: dimforge
  name: Dimforge
  url: https://github.com/dimforge
verify_note: Reviewed dimforge/rapier kinematic character controller shape-casting, autostep, slope sliding, ground snapping, and impulse transfer logic.
agent_prompt: |
  You are helping a game developer integrate dimforge/rapier (https://github.com/dimforge/rapier) or port its kinematic character controller into their game (Rust, WASM/TypeScript/Three.js, or custom engine).
  1. Read the repository README and Apache-2.0 LICENSE before reusing or porting code.
  2. Inspect src/control/character_controller.rs — specifically CharacterAutostep, EffectiveCharacterMovement, check_and_fix_penetrations, move_shape, CharacterCollision, predict_ground, is_grounded_at_contact_manifold, handle_slopes, handle_stairs, and dynamic impulse resolution.
  3. Ask the user whether they want to use the official Rust crate / `@dimforge/rapier3d-compat` WASM package directly or port the sweep-and-slide + autostep state machine onto their own spatial query backend.
  4. Ask before adding dependencies or overwriting existing player controller files.
  5. Preserve key contracts: fixed character rotation, explicit unit up vector, target skin gap g, exclusion of self collider, up to 20 sweep iterations, 4-probe autostep clearance (up, forward, down slope check, down settle), and separate impulse application after collecting hit records.
  6. Verify with a scripted stair-step fixture (wall hit + autostep lift/forward transfer), ceiling-blocked step fallback test, idle depenetration budget test, and inverted gravity (-Y up) grounding test.
capabilities:
  - gameplay-physics
  - destruction-fracture
  - environmental-interaction
  - character-controller
search_terms:
  - Three.js WASM physics
  - rigid body collisions
  - destructible props physics
  - fast Rust physics
technology:
  - Rust
  - WebAssembly
  - TypeScript
threejs_integration: ready
feature_compat:
  wasm-physics: native
  threejs: native
related:
  - joltphysics
  - newton
  - threejs-skills
  - openfracture
---

> Open-source project by **[dimforge](https://github.com/dimforge)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Player feel makes or breaks 3D action, exploration, and platforming games—yet rigid-body capsules notoriously snag on stair lips, bounce off slopes, or launch erratically off moving platforms. **Rapier** is Dimforge's high-performance 2D and 3D physics engine written in Rust (with official JavaScript/TypeScript WASM builds for Three.js and WebGPU games), and its built-in **kinematic character controller** (`KinematicCharacterController`) is a textbook collide-and-slide implementation with stair autostep, slope clamping, ground snapping, moving-platform tracking, and dynamic-body pushing.

For Directed Games teams shipping browser 3D worlds (such as walkable terrain in **Directed Desert** or architectural levels built in **Directed Workbench**), Rapier can be dropped in directly via WASM/Rust—or its pure, stateless `move_shape` algorithm can be ported onto any custom BVH or triangle-mesh query system.

## Technical Architecture & Key Source Files

Rapier's character controller operates purely through filtered scene queries without mutating the character's pose directly, returning a resolved world translation, grounding state, slide state, and ordered collision records.

- **Configuration & output types** ([character_controller.rs#L50-L85](https://github.com/dimforge/rapier/blob/475caa3ff4646fd9a796b67d14116256f4962bc7/src/control/character_controller.rs#L50-L85), [character_controller.rs#L208-L232](https://github.com/dimforge/rapier/blob/475caa3ff4646fd9a796b67d14116256f4962bc7/src/control/character_controller.rs#L208-L232), [character_controller.rs#L683-L718](https://github.com/dimforge/rapier/blob/475caa3ff4646fd9a796b67d14116256f4962bc7/src/control/character_controller.rs#L683-L718)): `CharacterAutostep`, `EffectiveCharacterMovement`, and `compute_dims` resolve absolute or AABB-relative offsets (skin gap `g`, max step height, min step width, snap distance) against an arbitrary unit world up vector `u`.
- **Idle depenetration pass** ([character_controller.rs#L240-L293](https://github.com/dimforge/rapier/blob/475caa3ff4646fd9a796b67d14116256f4962bc7/src/control/character_controller.rs#L240-L293)): When desired displacement is effectively zero (`|R| < 1e-5`), `check_and_fix_penetrations` runs up to 4 AABB-expanded overlap passes against non-sensor colliders, pushing out along rotated contact normals up to a cumulative cap of `0.25 * U`.
- **Iterative shape sweep & hit emission** ([character_controller.rs#L297-L400](https://github.com/dimforge/rapier/blob/475caa3ff4646fd9a796b67d14116256f4962bc7/src/control/character_controller.rs#L297-L400), [character_controller.rs#L931-L988](https://github.com/dimforge/rapier/blob/475caa3ff4646fd9a796b67d14116256f4962bc7/src/control/character_controller.rs#L931-L988)): `move_shape` runs up to 20 unit-direction shape casts with target skin distance `g`, transferring safe travel from remainder `R` into applied translation `A` and recording a `CharacterCollision` entry before running stair or slope resolution.
- **Four-probe stair autostep** ([character_controller.rs#L721-L929](https://github.com/dimforge/rapier/blob/475caa3ff4646fd9a796b67d14116256f4962bc7/src/control/character_controller.rs#L721-L929)): When a non-ceiling obstacle meets or exceeds the max climb angle, `handle_stairs` probes: (1) upward clearance `H = max_height + g`, (2) raised forward clearance `W = min_width + g`, (3) downward landing normal against the climb angle limit, and (4) final settle distance `D`, lifting by `(H - D)u` and advancing horizontally up to `W`. Any blocked probe falls back seamlessly to slope sliding.
- **Slope sliding, grounding & moving platforms** ([character_controller.rs#L401-L680](https://github.com/dimforge/rapier/blob/475caa3ff4646fd9a796b67d14116256f4962bc7/src/control/character_controller.rs#L401-L680)): `handle_slopes` splits the post-hit tangent along `n × u` and its vertical residual to block unprompted wall climbing and enforce `max_slope_climb_angle` / `min_slope_slide_angle`. `is_grounded_at_contact_manifold` and `predict_ground` inspect predictive contacts within `g + 0.05` (with `n · u >= 0.001`), inheriting kinematic platform normal and centroid tangent motion and optionally snapping downward when leaving flat ground (`A · u <= 0`).
- **Dynamic body pushing** ([character_controller.rs#L1101-L1141](https://github.com/dimforge/rapier/blob/475caa3ff4646fd9a796b67d14116256f4962bc7/src/control/character_controller.rs#L1101-L1141), [character_controller.rs#L1331-L1385](https://github.com/dimforge/rapier/blob/475caa3ff4646fd9a796b67d14116256f4962bc7/src/control/character_controller.rs#L1331-L1385)): Runs as a separate pass after `move_shape`, converting blocked remainder projections into relative normal velocity and applying reduced-mass point impulses transformed via each hit collider's own pose.

## Integration & Implementation Playbook

1. **Refresh spatial queries and exclude self**: Before calling `move_shape`, synchronize collider transforms in your physics world and configure the query filter to exclude the character's own rigid body/collider.
2. **Start from proven defaults**: Use `+Y` up (or any unit gravity-opposite vector for spherical/inverted worlds), relative skin gap `0.01`, slide enabled, `π/4` (45°) climb and slide angles, relative ground snap `0.2`, and normal nudge `1e-4`. When enabling autostep, start with relative height `0.25` and relative width `0.5`.
3. **Wire the two-phase commit loop**:
   - Call `move_shape(dt, desired_translation)` to obtain `EffectiveCharacterMovement` and collect `CharacterCollision` events—do not move the character yet.
   - Run dynamic impulse resolution against the *same* pre-commit scene state using the collected collisions, transforming obstacle contact points with the collider pose (not the parent body pose, which breaks torque on compound shapes).
   - Commit `initial_pose + movement.translation` to the kinematic body and update gameplay jump/coyote-time flags from `movement.grounded` and `movement.is_sliding_down_slope`.
4. **Keep `dt` and velocity units strictly consistent**: Moving-platform tracking and push impulses scale by `dt` and `1 / dt`; reject zero or nonpositive `dt` and zero masses before invoking impulse passes.

## Performance Budget, Trade-offs & Verification

- **Query bounds**: In the worst case, a single `move_shape` call executes at most `20` main sweeps, up to `80` autostep probes (4 probes × 20 iterations), and `1` snap-to-ground sweep; idle depenetration performs at most `4` expanded AABB scans. Collision event storage caps at `20` entries per move.
- **Common pitfalls**:
  - *Stair refusal*: Check whether the step failed the upward headroom probe, forward width probe, dynamic-body filter, or landing slope angle before tweaking `max_height`.
  - *Wall jitter or lost horizontal speed*: Inspect whether repeated near-zero hit distances are exhausting the 20-iteration cap before blindly increasing skin gap `g` or `normal_nudge`.
  - *Wrong spin on pushed crates*: Using parent rigid-body transforms instead of child collider transforms corrupts lever arms on offset colliders.
  - *Residual idle overlap*: Exhausting the `0.25 * U` depenetration cap leaves remaining overlap; log cumulative push distance if characters embed into moving doors.
- **Verification checklist**:
  - **Scripted autostep fixture**: With `U = 2, S = 1, g = 0.02, H = W = 0.52` and desired `(0.70, 0, 0)`, hit a wall at `0.20`, pass up/forward probes, and land at `D = 0.22` on `+Y`—assert final translation `(0.70, 0.30, 0)` within `1e-6`, `grounded = true`, `slope_slide = false`, and exactly 1 hit event.
  - **Headroom rejection**: Inject a ceiling hit in the upward probe and verify zero forward/downward probes execute and motion falls back to slope sliding.
  - **Idle depenetration & custom gravity**: Test single-pass exit when no overlap exists, budget capping at `0.50` for `U = 2`, and inverted `-Y` gravity with a radius-0.5 sphere walking under a ceiling box at `y = 0.5`.

## Source & Licensing

- **Repository**: [https://github.com/dimforge/rapier](https://github.com/dimforge/rapier)
- **License**: Apache-2.0 — permissive for commercial, indie, Rust, and browser WASM games.
