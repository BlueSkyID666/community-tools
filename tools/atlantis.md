---
title: Atlantis
tagline: Deterministic 60-second scripted camera flight benchmark harness with decoupled CPU/GPU timing streams for WebGPU games.
kind: library
category: cli-pipeline
tags:
  - benchmark
  - webgpu
  - performance
  - frame-timing
  - gpu-queries
  - camera-flythrough
  - telemetry
license: MIT
repo_url: https://github.com/Noniv/atlantis
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/Noniv/atlantis.git
author:
  github: Noniv
  name: Noniv
  url: https://github.com/Noniv
agent_prompt: |
  First read the README and MIT license in Noniv/atlantis.
  Inspect the scripted flight benchmark harness in `source/src/dev.js` (`logFrame`, `flyAt`).
  Integrate or port this deterministic 60-second spline camera benchmark into the user's Three.js/WebGPU or browser game repo: capture monotonic CPU frame intervals into a preallocated Float32Array (65,536 samples) after a 0.5s warm-up, log route coordinates for any frame exceeding 16.7ms without allocating strings in the hot draw loop, record asynchronous WebGPU timestamp query completions in a separate Float32Array only when the completion counter advances (distinguishing unavailable timestamps from 0 ms), and compute mean, p99 (`min(n-1, floor(0.99*n))`), max, and summed-wall-time FPS after the run completes.
  Ask before modifying the main render loop or exposing debug URL/hotkey flags.
  Verify with a synthetic replay fixture (`[10, 12, 16.7, 33]` ms -> only `33` flagged late, p99 = `33` ms), verify duplicate GPU completion IDs log exactly once, and confirm missing GPU timestamp support outputs a valid CPU report with an explicitly unavailable GPU section.
verify_note: Reviewed Noniv/atlantis source/src/dev.js scripted camera flight benchmark and decoupled CPU/GPU frame timing logger.
---

> Open-source project by **[Noniv](https://github.com/Noniv)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Optimizing a WebGPU or Three.js scene by eye—orbiting the camera by hand and watching a fluctuating FPS counter—makes it impossible to tell whether a shader refactor actually cut tail frame spikes or simply looked at fewer triangles. **Atlantis** includes a crisp, zero-bloat **scripted flight benchmark harness** that hijacks the camera along a repeatable 60-second path and records preallocated CPU frame intervals and asynchronous GPU timestamp queries separately.

For Directed Games teams and AI coding agents iterating on shaders, LODs, or draw-call batching inside **Directed Workbench**, **Directed Ocean**, or **Directed Lighting**, embedding a scripted flight harness turns performance tuning into an automated, reproducible A/B regression gate.

## Technical Architecture & Key Source Files

Atlantis keeps benchmark telemetry completely decoupled from interactive input and synchronous GPU readbacks so measurement does not distort the frame-time distribution:

- **Decoupled Frame & GPU Query Logging:** [`logFrame`](https://github.com/Noniv/atlantis/blob/db852e84a0f47e7c211d5cd906d8e7288e245aad/source/src/dev.js#L4-L16) samples a monotonic wall clock per frame, skips the first `0.5 s` of route time, writes CPU intervals into a fixed `65,536`-entry `Float32Array`, flags stalls strictly above `16.7 ms` alongside their path position, and appends a GPU pass duration into an independent `65,536`-entry buffer *only* when the asynchronous completed-query counter advances—keeping missing timestamp-query support distinct from a `0 ms` reading.
- **Deterministic Camera Override:** [`flyAt`](https://github.com/Noniv/atlantis/blob/db852e84a0f47e7c211d5cd906d8e7288e245aad/source/src/dev.js#L17-L28) advances route time by the engine delta across a 60-second scripted flight path, applies the deterministic pose directly to the camera, and zeroes residual free-flight velocity so initial state never leaks into the flythrough.

## Integration & Implementation Playbook

1. **Preallocate Dual Timing Buffers:** Allocate two `Float32Array(65536)` arrays and separate valid sample counters (`cpuCount`, `gpuCount`) plus an explicit overflow flag before the run starts. Never allocate strings, format console logs, or sort arrays inside the timed draw loop.
2. **Capture Run Metadata Alongside Samples:** Record viewport width/height, DPR, renderer/quality preset, procedural seed, and route revision with every benchmark summary so cross-commit diffs stay apples-to-apples.
3. **Separate Warm-Up from Measurement:** Compile pipelines and stream initial textures in a dedicated rehearsal pass (or discard samples before `routeTime > 0.5 s`), reset camera velocity and temporal shader history at camera cuts, and evaluate a deterministic spline keyed by elapsed route seconds.
4. **Compute Honest Post-Run Statistics:** After the 60-second run finishes, copy and sort the active slice of each nonempty stream to report median, mean, max, and 99th percentile at index `min(n - 1, floor(0.99 * n))`. Compute measured FPS from the *sum of recorded wall-clock intervals* rather than `frames / 60`, which would skew results due to the warm-up window.
5. **Pair Worst Spikes with Visual Evidence:** Save the route timestamps and camera poses of the top stalled frames (`> 16.7 ms`) so you or a Playwright/CI runner can jump straight to those views and capture screenshots after the benchmark ends.

## Performance Budget, Trade-offs & Verification

- **Overhead:** Two raw `Float32Array(65536)` buffers occupy exactly **512 KiB** total. Per-frame recording is $O(1)$ with zero heap allocations, and post-run sorting is $O(n \log n)$ outside the timed section.
- **Trade-offs & Pitfalls:**
  - *Synchronous GPU waits:* Blocking on `mapAsync()` inside the render loop destroys frame pacing and invalidates the benchmark—always read completed GPU timestamp queries asynchronously on a later frame.
  - *Display refresh caps & cold shaders:* VSync/60 Hz presentation caps flatten CPU frame times while hiding GPU headroom, and cold pipeline compilation inflates early percentiles—always warm pipelines first and track GPU timestamps when available.
  - *Not an input test:* A scripted camera flythrough catches rendering and streaming bottlenecks, not interactive input-latency or gameplay collision stalls.
- **Verification Checklist:**
  - Replay synthetic frame intervals `[10, 12, 16.7, 33]` ms: confirm only `33 ms` is flagged late (`> 16.7 ms`) and p99 resolves to `33 ms`.
  - Deliver the same GPU query completion ID twice in a row and verify exactly one GPU sample is appended.
  - Run with GPU timestamp queries disabled/unsupported and confirm a complete CPU timing report alongside an explicit `unavailable` GPU marker (never `0 ms`).
  - Run the baseline twice before changing shaders or quality settings to measure run-to-run noise floor across median, p99, and captured route screenshots.

## Source & Licensing

- **Repository:** [https://github.com/Noniv/atlantis](https://github.com/Noniv/atlantis)
- **License:** MIT
