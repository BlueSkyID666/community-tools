---
title: Ink Flight
tagline: Lightweight JavaScript named camera-view hook for deterministic screenshot verification, visual QA, and scene inspection.
kind: library
category: gameplay-physics
tags:
  - camera-system
  - visual-qa
  - screenshots
  - threejs
  - javascript
  - deterministic-views
  - testing
license: MIT
repo_url: https://github.com/StarKnightt/ink-flight
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/StarKnightt/ink-flight.git
author:
  github: StarKnightt
  name: StarKnightt
  url: https://github.com/StarKnightt
agent_prompt: |
  Adapt StarKnightt/ink-flight's named camera-view override hook into this Three.js/WebGPU or browser game project for repeatable visual QA and agent-driven screenshot inspection.
  1. Read the upstream README and MIT LICENSE at https://github.com/StarKnightt/ink-flight first.
  2. Inspect `src/world-taste-hook.js` (`setCamera` L21-L39 and `cam` L40-L45) to see the named view registry, readiness signal, orbit-controller target application, and URL/launch parameter selection.
  3. Ask before adding dependencies or overwriting project files; confirm which camera/controller system (e.g., Three.js `PerspectiveCamera` + `OrbitControls` or custom gameplay follow-cam) the hook should wrap.
  4. Preserve single coordinate space for eye/target triples, reject coincident eye/target points, explicitly specify vertical FOV on every named view, snapshot and restore live gameplay camera + time scale cleanly even on capture failure, and invalidate temporal effects (TAA/SSR) with fixed warm-up frames after a cut.
  5. Verify with deterministic checks: eye `(0, 2, 5)` aiming at `(0, 2, 0)` in Y-up must center the target along `-Z`; switching narrow -> wide -> narrow must restore identical projection matrices; requesting an unknown view name must run no pre-shot hook and leave the camera untouched; restoring gameplay controls must produce zero camera jump on the first live frame.
verify_note: Reviewed StarKnightt/ink-flight named camera hook and readiness flow in src/world-taste-hook.js.
---

> Open-source project by **[StarKnightt](https://github.com/StarKnightt)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

When humans and AI coding agents iterate on 3D lighting, shaders, foliage, or level layouts, ad-hoc mouse orbiting makes before/after comparisons nearly impossible—a two-degree camera shift can hide a broken horizon seam or change shadow framing. **Ink Flight** demonstrates a clean, ultra-lightweight **named camera-view hook** (`src/world-taste-hook.js`) that registers repeatable `(eye, target, fov)` bookmarks around a 3D scene, exposes a scene-readiness promise, accepts launch-parameter view overrides, and snaps the real scene camera cleanly for automated or manual visual inspection.

For **Directed Workbench** verification loops, **Directed Lighting** look-dev checks, and Playwright/browser regression harnesses on Three.js/WebGPU games, adding a 40-line named-view hook lets coding agents capture identical hero, closeup, and wide shots after every commit.

## Technical Architecture & Key Source Files

The entire inspection hook is intentionally minimal so it drops into any web 3D app without disturbing gameplay code:

- **Named view registry & camera application:** [`setCamera`](https://github.com/StarKnightt/ink-flight/blob/0c295b1bb14655d7ef57177bb7582c884b9393ba/src/world-taste-hook.js#L21-L39) and [`cam`](https://github.com/StarKnightt/ink-flight/blob/0c295b1bb14655d7ef57177bb7582c884b9393ba/src/world-taste-hook.js#L40-L45) expose a map of descriptive view keys, an optional time-scale override, and a readiness promise (defaulting to a two-`requestAnimationFrame` settle when no streaming barrier is provided). Selecting a registered key runs an optional pre-shot callback, sets the camera position, applies the look target through the active orbit controller (or directly via `lookAt` when no controller exists), and updates the projection matrix whenever a view overrides `fov`. Unknown keys are strict no-ops. A URL query/launch parameter can jump straight to a named shot on startup.

## Integration & Implementation Playbook

1. **Define an explicit, self-contained view table:** Author named shots (`hero_exterior`, `shoreline_closeup`, `overhead_layout`) in one consistent world coordinate space, declaring `(eye, target, verticalFovDegrees)` explicitly on *every* entry so arbitrary shot ordering never inherits a stale lens from the previous capture. Reject coincident `eye == target` entries before normalizing.
2. **Replace the 2-frame fallback with a real streaming barrier:** Once textures, glTF assets, or procedural terrain chunks stream asynchronously, resolve the readiness promise only after assets and shaders finish compiling, then apply any launch-parameter shot.
3. **Suspend gameplay controllers and snapshot live state:** Before applying an override view, save the live gameplay eye, target, FOV, input mode, and time multiplier; pause follow-camera damping and user input for the duration of the override; and restore the saved state inside a `try / finally` block so capture errors never strand the camera.
4. **Settle temporal passes without changing render quality:** After cutting to a named view, invalidate temporal history (TAA, temporal reflections, auto-exposure) and render a fixed warm-up frame count using the *real* gameplay camera, clipping planes, and quality settings—never swap in a separate "screenshot camera" that masks real frustum or culling bugs.

## Performance Budget, Trade-offs & Verification

- **Runtime cost:** View lookup is $O(1)$; capture cost is simply one scene render plus your chosen temporal warm-up frame count. Keep all batch QA shots at a single viewport resolution to avoid thrashing render-target reallocations.
- **Common pitfalls:** Omitting `fov` on some views silently inherits whatever wide/telephoto lens the previous view set. Leaving orbit-controller damping enabled causes the camera to drift slowly away from the requested target during warm-up frames. Changing near/far clip planes or shadow cascades just for screenshots hides Z-fighting and shadow acne players actually see.
- **Verification checks:**
  - *Y-up framing & projection test:* Register eye `(0, 2, 5)` looking at `(0, 2, 0)` and assert the target projects to exact viewport center with camera forward along `-Z`. Cycle `narrow -> wide -> narrow` shots and verify the two narrow projection matrices match identically.
  - *No-op & clean-restore tests:* Request an unknown view key and assert no pre-shot hook runs and camera matrices stay untouched; capture every named view twice from clean page starts for pixel/pose repeatability; exit override mode and verify the first resumed live frame does not snap or jump.

## Source & Licensing

- **Repository:** [StarKnightt/ink-flight](https://github.com/StarKnightt/ink-flight)
- **License:** MIT — permissive for commercial, indie, and internal QA tooling across web and native engines.
