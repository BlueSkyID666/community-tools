---
title: Firefly Jar
tagline: Evidence-driven adaptive render-resolution governor pattern for Three.js browser games that verifies GPU pixel savings before committing scale reductions.
kind: library
category: cli-pipeline
tags:
  - adaptive-resolution
  - performance
  - threejs
  - webgl
  - webgpu
  - dynamic-scaling
  - browser-games
license: ""
repo_url: https://github.com/StarKnightt/firefly-jar
demo_url: https://starknightt.github.io/firefly-jar/
image_url: ""
install_cmd: git clone https://github.com/StarKnightt/firefly-jar.git
author:
  github: StarKnightt
  name: StarKnightt
  url: https://github.com/StarKnightt
verify_note: Reviewed StarKnightt/firefly-jar browser acceptance test and adaptive render-scale governor contracts.
agent_prompt: |
  You are helping a game developer implement a GPU-verified adaptive render-quality governor inspired by StarKnightt/firefly-jar (https://github.com/StarKnightt/firefly-jar) in a Three.js or WebGPU browser game.
  1. Read the repository README and check the upstream repository for license terms before reusing code verbatim; offer to write a clean-room TypeScript/Three.js adaptive resolution governor matching the behavioral contracts.
  2. Inspect tools/govtest.mjs (specifically throttle and gov around lines 10-37) to see the three acceptance scenarios: healthy desktop staying at scale 1, GPU-bound high-res dropping scale only on >1.2x FPS improvement, and CPU-throttled mobile rolling back to scale 1.
  3. Ask the user about their renderer setup (Three.js EffectComposer / WebGPURenderer, DPR handling, raycast pointer picking, HUD overlay) and target FPS.
  4. Ask before adding dependencies or overwriting existing renderer/resize files.
  5. Preserve key contracts: separate physical display pixels from internal render scale, keep HUD and pointer picking in display coordinates, exclude pauses/loading/resizes from timing windows, reallocate dependent depth/post-process targets atomically, discard warm-up frames after scaling, only keep a lower scale when measured FPS improves strictly above the gain threshold (e.g., > 1.2x), and roll back cleanly when CPU-bound.
  6. Verify with deterministic synthetic window fixtures (50 fps baseline -> 61 fps trial keeps lower scale; 60 fps trial restores scale 1), CPU-throttled rollback checks, and picking/aspect invariance assertions.
---

> Open-source project by **[StarKnightt](https://github.com/StarKnightt)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Naive dynamic resolution scalers in browser 3D games often make visuals blurry *without* speeding up the game: if a phone or laptop is bottlenecked by JavaScript simulation, GC churn, or draw-call overhead rather than fragment shading, slashing the WebGL/WebGPU canvas resolution yields zero FPS gain while ruining sharpness. **Firefly Jar** illustrates a disciplined, **experiment-driven adaptive render-quality governor** for Three.js—one that actively probes a lower internal resolution, measures whether frame rate actually jumps by a meaningful margin, and **rolls right back to native scale** if the bottleneck turns out to be CPU-bound.

For Directed Games creators shipping rich Three.js / WebGPU worlds across wildly different hardware (from 4K Retina laptops to mid-range mobile browsers), this trial-and-verify governor pattern protects crispness while still rescuing truly fill-rate-limited devices automatically.

## Technical Architecture & Key Source Files

The repository captures the governor's behavioral specification through an automated Playwright/browser verification suite in `tools/govtest.mjs`.

- **CPU-throttled control vs. GPU-limited trial acceptance tests** ([govtest.mjs#L10-L37](https://github.com/StarKnightt/firefly-jar/blob/5ec7b01b1252e22d6fab8cc46703317faf1c6542/tools/govtest.mjs#L10-L37)): Verifies three crisp state-machine outcomes by inspecting the live canvas backing dimensions and logged frame-timing windows (`gov`, `throttle`):
  1. *Healthy scene*: Stays in `watch` state at full internal scale `1.0`.
  2. *GPU-bound scene* (e.g., aggressive `150 fps` target at `1920 × 1080`): Trials a reduced internal resolution and latches `done` at the lower scale *only* when the second measurement window exceeds `1.2×` the baseline FPS.
  3. *CPU-bound scene* (`844 × 390` mobile viewport at `DPR = 2` under `20×` CPU throttling): Trials lower scale, observes insufficient speedup because CPU overhead dominates, and automatically restores internal scale `1.0`.

## Integration & Implementation Playbook

1. **Decouple display coordinates from internal render-target scale**: Store physical viewport size (`displayWidth`, `displayHeight`), dimensionless `internalScale ∈ (0, 1]`, and an immutable snapshot of original target allocations inside a single governor object. Keep DOM/HUD layout, camera aspect ratio, and raycast pointer picking strictly in CSS/display coordinates so scaling never shifts click targets or UI sharpness.
2. **Gate sampling on clean, representative play**: Wait until shaders compile and initial assets finish uploading. Exclude tab pauses, loading screens, and window-resize transitions from timing windows, estimating window FPS via `1000 * frameCount / sum(frameDurationsMs)`.
3. **Run an atomic trial-and-rollback probe**:
   - Accumulate a stable baseline window (e.g., `2.0 s`). Only if `baselineFps < targetFps`, transition to a trial scale (e.g., `0.8`, cutting shaded pixel count to `64%`).
   - Resize the main renderer backing buffer *and* all dependent post-processing, depth, and temporal history targets together, then discard several warm-up frames before measuring an equal-length trial window.
   - If `trialFps > 1.2 * baselineFps` (strict gain gate), keep the lower scale and latch `done`; otherwise restore full `1.0` scale and latch `done` until the viewport size or graphics preset changes.
4. **Do not confuse frame caps with GPU headroom**: Never trigger scaling solely because FPS sits below a hardcoded target—check whether browser VSync, battery-saver `30 Hz` caps, or DevTools throttling are clamping frames flat.

## Performance Budget, Trade-offs & Verification

- **Pixel vs. non-pixel savings**: Dropping internal scale from `1.0` to `0.8` trims fragment shader invocations and fill-rate bandwidth by **36%**, but leaves JavaScript game logic, Three.js scene-graph traversal, draw-call submission, and fixed-resolution shadow maps virtually unchanged—which is precisely why the post-trial FPS gain check is indispensable.
- **Common pitfalls**:
  - *Oscillating quality pops*: Failing to latch `done` after a completed decision causes visible sharpness flickering during camera pans.
  - *Broken post-processing or raycasting*: Resizing the canvas backing store without resizing `EffectComposer` / depth targets or forgetting to normalize pointer events against CSS `clientWidth`/`clientHeight` breaks picking and blurs HUD overlays.
  - *False negatives under VSync / software rasterization*: A `60 Hz` VSync cap can mask a `55 → 80 fps` speedup down to `55 → 60 fps` (`1.09×`), and headless software rasterizers like SwiftShader invert CPU/GPU scaling profiles—always test on real GPU hardware as well as throttled CI harnesses.
- **Verification checklist**:
  - **Strict gain-gate fixture**: Feed a `50 fps` baseline window and a `61 fps` trial window (`61 > 60 = 1.2 × 50`) and assert the reduced scale stays latched. Feed `50 fps` baseline and exactly `60 fps` trial and assert exact rollback to original backing dimensions (`scale = 1.0`).
  - **CPU-bottleneck rollback & UI invariance**: Run under `20×` CPU throttling on a mobile viewport (`844 × 390, DPR 2`) and assert final `scale = 1.0`, unchanged HUD dimensions, unchanged camera aspect ratio, and accurate screen-to-world picking before, during, and after the trial.

## Source & Licensing

- **Repository**: [https://github.com/StarKnightt/firefly-jar](https://github.com/StarKnightt/firefly-jar)
- **Live Demo**: [https://starknightt.github.io/firefly-jar/](https://starknightt.github.io/firefly-jar/)
- **License**: Not specified in catalog metadata — **verify the upstream repository's license terms** before copying repository code directly, or implement this adaptive-governor state machine cleanly in your own Three.js/WebGPU project.
