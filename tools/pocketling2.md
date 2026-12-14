---
title: "Pocketling2 (Charm Secondary Motion)"
tagline: "240 Hz TypeScript Verlet/constraint dynamics for hanging charms, tassels, and handheld props driven by host acceleration and rotation."
kind: library
category: rigging-animation
tags:
  - secondary-motion
  - spring-physics
  - animation
  - typescript
  - verlet
  - props
  - web-games
license: "MIT"
repo_url: "https://github.com/kevintngo/pocketling2"
demo_url: ""
image_url: ""
install_cmd: "git clone https://github.com/kevintngo/pocketling2.git && cd pocketling2 && npm install"
author:
  github: "kevintngo"
  name: "kevintngo"
  url: "https://github.com/kevintngo"
agent_prompt: |
  Before integrating or porting hanging-charm secondary motion from `kevintngo/pocketling2`, read the upstream `README.md` and `LICENSE` (MIT).

  Inspect these key source ranges:
  - `src/device/charms/physics.ts#L13-L31` (`SWING_DAMP`)
  - `src/device/charms/physics.ts#L279-L292` (`MAX_STEPS`)
  - `src/device/charms/physics.ts#L690-L733` (`TW_K`)
  - `src/device/charms/physics.ts#L761-L782` (`sleep`)

  Then integrate or port this secondary-motion solver into the user's TypeScript / Three.js / WebGPU or native game repository:
  1. Ask the user before installing packages or overwriting existing character/rigging files.
  2. Express gravity, anchor displacement, and attachment offsets in a single consistent device/host-local coordinate frame, stepping at fixed `h = 1/240 s` capped at `MAX_STEPS = 24` per frame with 6 constraint projection iterations per substep.
  3. Preserve pivot-relative velocity damping (`exp(-2.1*h)` free / `exp(-14*h)` settling), independent twist stiffness `(2*pi*1.6)^2` with `exp(-3.6*h)` damping, and multi-timer sleep/wake logic so momentary apex zero-velocity never falsely sleeps a swinging prop.
  4. Verify with deterministic tests: at 60 Hz expect 4 substeps and 24 projection sweeps, verify uniform anchor+bob translation produces zero relative impulse, confirm twist peak decay, verify sleep followed by host rotation wakes the charm, and test swing period/stretch invariance across 60 Hz and 120 Hz refresh rates.
verify_note: "Reviewed kevintngo/pocketling2 hanging charm 240 Hz dynamics, twist stiffness, and sleep logic at commit b0dcd3b."
---

> Open-source project by **[kevintngo](https://github.com/kevintngo)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Small tactile details—a keychain swaying on a handheld device, a lantern dangling from a belt, an earring reacting to a sharp turn—bring 3D characters and interactive props to life. Running a full rigid-body physics engine just for decorative attachments wastes CPU and often jitters under fast camera or parent-bone movement. **Pocketling2** provides a crisp TypeScript secondary-motion solver engineered specifically for **hanging charms**: it steps relative to a moving host pivot at `240 Hz`, handles coupled swing and axial twist cleanly, projects tight length and collision constraints, and sleeps without prematurely freezing at the top of a swing arc.

For Directed Games artists and coding agents working in Three.js, React Three Fiber, or WebGPU, this lightweight module drops directly onto any animated bone, weapon mount, or handheld UI prop to add silky, refresh-rate-independent physical follow-through.

## Technical Architecture & Key Source Files

All dynamics live inside a focused TypeScript physics module that decouples host motion sampling from high-frequency substep integration and sleep management.

- **Relative-velocity swing damping**: [`src/device/charms/physics.ts#L13-L31`](https://github.com/kevintngo/pocketling2/blob/b0dcd3b4c15d1d787377defd0af211e76f7cb3d7/src/device/charms/physics.ts#L13-L31) (`SWING_DAMP`) defines exponential damping factors applied strictly to the bob's displacement *relative* to its moving pivot—`exp(-2.1 * h)` during active free motion and `exp(-14 * h)` during settling—so smooth host translation does not drag the charm artificially backward.
- **Bounded 240 Hz substep loop**: [`src/device/charms/physics.ts#L279-L292`](https://github.com/kevintngo/pocketling2/blob/b0dcd3b4c15d1d787377defd0af211e76f7cb3d7/src/device/charms/physics.ts#L279-L292) (`MAX_STEPS`) fixes integration increments at `h = 1 / 240 s` and caps catch-up at `24` substeps (`100 ms`) per render frame, preventing browser tab suspension or frame hitches from triggering runaway CPU loops. Each substep runs `6` constraint projection iterations to keep tether length taut.
- **Coupled axial twist oscillator**: [`src/device/charms/physics.ts#L690-L733`](https://github.com/kevintngo/pocketling2/blob/b0dcd3b4c15d1d787377defd0af211e76f7cb3d7/src/device/charms/physics.ts#L690-L733) (`TW_K`) models torsional spin around the charm's tether axis independently from pendulum swing, using angular stiffness `(2 * pi * 1.6)^2` toward a rest angle with `exp(-3.6 * h)` exponential damping.
- **Apex-safe sleep state machine**: [`src/device/charms/physics.ts#L761-L782`](https://github.com/kevintngo/pocketling2/blob/b0dcd3b4c15d1d787377defd0af211e76f7cb3d7/src/device/charms/physics.ts#L761-L782) (`sleep`) separates calm, quiet, and held timers so a charm pausing momentarily at the apex of a high swing (where velocity crosses zero) is never misclassified as resting, while immediately waking on host acceleration or device rotation.

## Integration & Implementation Playbook

Coordinate and state contracts to maintain when wiring this solver onto Three.js bones or handheld rigs:

- **Unified frame discipline**: Keep current and prior bob centers, current and prior pivot positions, rest tether length, current and prior twist angles, and accumulated time inside a single host/device-local frame. When the host object rotates, rotate the local gravity vector accordingly—never subtract positions sampled from mismatched coordinate origins.
- **Zero-radius & discontinuity guards**: Cache the last valid unit tether direction to avoid `NaN` normalization if the bob ever collapses onto the pivot, and explicitly zero relative velocity (`prevBob = currBob`) whenever the host teleports or the browser tab resumes from background suspension.

Implementation steps:

1. **Sample host motion per render frame**: Read the attachment socket's transform from the animated host (or handheld camera/device orientation) and express gravity and pivot delta in the shared local frame.
2. **Accumulate and step at `240 Hz`**: Add `dt` to the accumulator and run at most `24` substeps of `h = 1 / 240 s` (logging any discarded overflow time).
3. **Integrate swing and twist**: For each substep, subtract pivot displacement from bob displacement, multiply the relative term by the active exponential damping (`exp(-2.1*h)` or settling `exp(-14*h)`), add pivot translation back, and add `gravity * h^2`. Advance twist using damped angular velocity plus restoring angular acceleration `TW_K * (restAngle - twist) * h^2`.
4. **Project length and contact constraints**: Run `6` iterations enforcing the tether's allowed radius and resolving penetration against the host body or neighboring charms. After hard-contact projections, strip spurious outward velocity induced by leaving `prevBob` untouched.
5. **Project pose back to the visual mesh**: Convert the solved bob position and twist angle into a local `Quaternion`/`Matrix4` aligned along the tether vector and apply it to the charm mesh or bone. Wake sleeping charm groups whenever anchor acceleration or gravity rotation exceeds your wake threshold.

## Performance Budget, Trade-offs & Verification

- **Per-frame sweep budget**: At a normal `60 Hz` display rate, the solver executes `4` substeps and `24` constraint projection passes per charm per frame—practically free for a handful of props. Under a saturated `100 ms` catch-up frame, it performs up to `24 * 6 = 144` sweeps. Because pairwise collisions between multiple charms on the same keychain scale quadratically (`O(M^2)`), keep charm clusters small and sleep settled groups aggressively.
- **Common failure modes**:
  - *Micro-jitter*: Tiny effective mass combined with stiff hard-surface contacts can bounce endlessly; increase settling damping or cancel outward normal velocity on hard contacts.
  - *Tab-switch explosions*: Unclamped `requestAnimationFrame` deltas after minimizing a browser window will spike CPU unless capped at `MAX_STEPS = 24` and velocity-reset on visibility change.
- **Verification checks**:
  - *60 Hz cadence & translation invariance fixture*: At `60 Hz`, verify exactly `4` substeps and `24` projection iterations run per frame. Translate anchor and bob by the exact same vector and assert zero artificial relative impulse.
  - *Twist decay, sleep/wake & refresh-rate parity*: Release the charm with a small initial twist offset and verify monotonic decay across consecutive oscillation peaks. Allow the charm to settle into `sleep`, then rotate the host frame and assert immediate wakeup. Finally, execute a sharp host rotation-and-stop impulse at both `60 Hz` and `120 Hz` presentation rates and compare swing period, decay envelope, peak tether stretch, and final resting angle.

## Source & Licensing

- **Repository**: [https://github.com/kevintngo/pocketling2](https://github.com/kevintngo/pocketling2)
- **License**: `MIT` — permissive open-source license suitable for indie and commercial browser/native games with attribution.
