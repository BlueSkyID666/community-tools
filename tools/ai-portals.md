---
title: AI Portals
tagline: Time-budgeted WebGL/Three.js portal preloading that compiles shaders, warms textures, and stages the next world while the active scene stays interactive.
kind: library
category: worlds-terrain
tags:
- portal-preloading
- streaming
- shader-warmup
- world-transitions
- threejs
- webgl
- javascript
- frame-pacing
license: ""
repo_url: https://github.com/emollick/ai-portals
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/emollick/ai-portals.git
author:
  github: emollick
  name: Ethan Mollick
  url: https://github.com/emollick
agent_prompt: |
  Study and adapt the time-budgeted portal preloading pattern from https://github.com/emollick/ai-portals into my web/3D game project.
  1. Read the upstream README and check the repository for licensing terms before copying any code; report if no explicit license is present and prefer a clean-room implementation of the architecture.
  2. Inspect `src/core/engine.js` around `_budget` (lines 307-324) and `_prepare` (lines 325-356) to review the ETA-driven CPU budget schedule and staged GPU resource warmup.
  3. Ask before adding dependencies or modifying my scene manager/renderer files.
  4. Implement generation-tagged destination preloading that compiles shaders (including shadow variants) against the live linear floating-point target configuration, orders recursive drawables last, yields between items within the per-frame CPU budget (`4 ms → 10 ms → uncapped`), and restores render target, viewport, and static-shadow state on every yield or cancellation.
  5. Verify budget thresholds (`speed=10`, `revealDistance=30`, remaining `145/85/55` → `4ms / 10ms / uncapped`) and run an approach-backtrack-switch test confirming zero stale world publications, preserved current-world shadows, and no first-reveal shader hitch.
verify_note: Reviewed emollick/ai-portals adaptive CPU budget and staged scene preloading logic in src/core/engine.js at commit 210133f.
---

> Open-source project by **[emollick](https://github.com/emollick)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Seamless multi-world traversal in browser games often stumbles at the exact moment a player steps through a portal: compiling new shaders, uploading textures, and initializing shadow maps in a single frame triggers jarring multi-second WebGL/WebGPU freezes. **AI Portals** demonstrates a clean, time-sliced preloading pattern in JavaScript that predicts arrival time along a portal path and incrementally warms up the destination world across frames while keeping the active environment responsive.

For Directed Games creators building interconnected browser biomes—such as transitioning between a Directed Ocean archipelago, a Directed Desert expanse, and interior hubs—this staged warmup pattern eliminates first-reveal shader hitches without resorting to loading screens.

## Technical Architecture & Key Source Files

The engine couples a distance-to-portal ETA budget calculator with an incremental GPU warmup queue:

- **Adaptive Time-To-Arrival Budget:** [`_budget`](https://github.com/emollick/ai-portals/blob/210133f4e718acb7b461f2a40c90661a40a2397f/src/core/engine.js#L307-L324) computes remaining seconds to a safety boundary as `(pathLength - distanceTravelled - 45) / max(1, speed)`. During normal approach, background preloading is capped at **4 ms** of CPU submission time per frame; once the player enters `1.2 × revealDistance` or drops under **6 seconds** ETA, the budget rises to **10 ms**; below **1.5 seconds** (or when paused / no active world is visible), the cap is lifted so the destination finishes preparing before reveal.
- **Incremental GPU Warmup & State Restoration:** [`_prepare`](https://github.com/emollick/ai-portals/blob/210133f4e718acb7b461f2a40c90661a40a2397f/src/core/engine.js#L325-L356) walks the pending destination's generation-tagged resource cursor—compiling distinct shader programs (including shadow variants), initializing textures, and issuing tiny offscreen warm-up draws against the same linear floating-point target format used by the live view. Drawables whose callbacks recursively render secondary objects are ordered last, and static shadow flags, render targets, and viewports are always restored before yielding back to the active world or cancelling a stale load.

## Integration & Implementation Playbook

1. **Tag Every Destination With a Generation ID:** Represent each pending world as a self-contained job holding its generation token, scene transforms, ordered drawable list, visible light set, unique shader programs, upload cursor, and readiness state. Discard any async callback whose generation ID no longer matches the active target.
2. **Drive Frame Budgets From Player Proximity:** Start preloading as soon as the player commits toward a portal corridor. Escalate CPU slice budgets along clear ETA thresholds (`4 ms → 10 ms → uncapped`) and check elapsed wall-clock time between individual uploads/compiles so foreground rendering keeps hitting frame pace.
3. **Match Live Pipeline State During Warmup:** Compile shaders and execute tiny offscreen warmup draws against the exact linear floating-point render-target configuration, MSAA sample count, and shadow-map formats used in production; otherwise drivers will recompile pipelines on first visible reveal.
4. **Order Recursive Drawables Last & Guard Static Shadows:** Sort drawables with recursive render callbacks (mirrors, portals, dynamic probes) to the end of the warmup cursor. Preserve current-world baked/static shadow flags across every warmup slice and cancellation path so background preparation never invalidates active shadows.
5. **Promote Atomically & Defer Cleanup:** Keep current-world GPU resources live until the destination flags ready and prior frame submissions retire; then swap ownership to the new world and dispose unused geometries, textures, and render targets from the old scene.

## Performance Budget, Trade-offs & Verification

- **Memory & Frame-Time Trade-offs:** Holding two full worlds resident simultaneously can double peak VRAM, so budget texture dimensions and geometry complexity for simultaneous residency. Using a tiny offscreen render target minimizes fragment fill cost during warmup, though vertex buffer uploads and driver shader compiles still consume full CPU/bandwidth cost—a single monolithic shader compile can exceed a 4 ms slice on its own. For hard frame deadlines, keep a lightweight fallback proxy ready instead of blocking.
- **Common Pitfalls:**
  - *Silent recompilation on reveal:* Warmup target formats or active light counts that differ from the live render pass force fresh driver compiles on the first visible frame.
  - *Leaked GPU state on backtrack:* Failing to restore the active framebuffer, viewport, or shadow-auto-update flags when a player reverses away from a portal corrupts the current scene.
- **Verification Checklist:**
  - Test budget escalation with `speed = 10`, `revealDistance = 30`, and remaining distances `145`, `85`, and `55`: confirm CPU caps of `4 ms`, `10 ms`, and uncapped respectively.
  - Approach a portal halfway, reverse direction, and immediately enter an alternate portal: verify zero obsolete destinations publish, current-world shadows remain untouched, no blank frames appear, and first-frame reveal incurs zero unexpected shader compilation stalls.

## Source & Licensing

- **Repository:** [emollick/ai-portals](https://github.com/emollick/ai-portals)
- **License:** Not declared in repository metadata — inspect the upstream repository and confirm licensing terms with the author before redistributing or incorporating code into a commercial game.
