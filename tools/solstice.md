---
title: Solstice (WGSL Volumetric Clouds)
tagline: WebGPU/WGSL volumetric cloud utilities for camera-centered drifting ground shadows and histogram-linearized sky coverage control.
kind: library
category: shaders-vfx
platforms:
  - webgpu
  - rust
tags:
- volumetric-clouds
- wgsl
- webgpu
- cloud-shadows
- atmosphere
- shaders
- lighting
license: MIT
repo_url: https://github.com/SamG-Coder/solstice
demo_url: ""
image_url: https://raw.githubusercontent.com/SamG-Coder/solstice/main/docs/temple-clouds.jpg
install_cmd: git clone https://github.com/SamG-Coder/solstice.git
author:
  github: SamG-Coder
  name: SamG-Coder
  url: https://github.com/SamG-Coder
agent_prompt: |
  You are helping integrate or port SamG-Coder/solstice's WGSL volumetric cloud shaders (moving ground cloud shadows and histogram-based coverage linearization) into a WebGPU/Three.js TSL or native atmosphere renderer.

  1. Read the upstream README and MIT license at https://github.com/SamG-Coder/solstice first.
  2. Inspect these exact WGSL shaders and symbols:
     - crates/solstice-render/shaders/clouds/shadow.wgsl (`SAMPLES`, `cloud_density`)
     - crates/solstice-render/shaders/clouds/coverage.wgsl (`histogram`, `accumulate`)
  3. Ask the user before adding shader passes, storage buffers, or altering existing sky/lighting pipelines.
  4. Preserve the shared-density contract: both the sky raymarcher and cloud shadow pass must evaluate the exact same shape/detail volumes, weather map, wind offset, sun direction, and coverage CDF LUT. Synchronize the 256-bin histogram pass before its single-invocation prefix sum, and synchronize the RGBA16F shadow map before direct sunlight evaluation.
  5. Verify with two quantitative fixtures:
     - Shadow map: vertical sun over a 1600-unit layer uses 16 midpoint steps of 100 units (offsets 50..1550); zero extinction/rain yields 1.0; extreme optical depth + full rain yields `0.04 * (1 - 0.3) = 0.028`; panning the camera without wind keeps a fixed world point's shadow stationary.
     - Coverage CDF: weather values `[0, 0.5, 0.5, 1.0]` populate bins `0, 128, 255` with counts `1, 2, 1` and inclusive ranks `0.25, 0.75, 1.0`; requesting `0.25` coverage passes only values strictly above `1 - 0.25 = 0.75`.
verify_note: Reviewed SamG-Coder/solstice WGSL volumetric cloud shadow projection and 256-bin coverage CDF shaders.
capabilities:
  - volumetric-clouds
  - cloud-shadows
  - dynamic-sky
  - atmospheric-scattering
  - weather-precipitation
search_terms:
  - realistic weather
  - AAA skies
  - moving cloud cover
  - cloud shadows on terrain
  - volumetric cloud coverage
  - atmospheric realism
technology:
  - WebGPU
  - WGSL
  - Rust
threejs_integration: reference
feature_compat:
  volumetric-clouds: requires-port
  cloud-shadows: requires-port
  coverage-cdf: requires-port
related:
  - three-geospatial
  - cloud-lab
  - directed-lighting
  - threejs-skills
benchmarks: "16-tap midpoint sun-ray optical depth into RGBA16F shadow map + 256-bin GPU coverage histogram."
---

> Open-source project by **[SamG-Coder](https://github.com/SamG-Coder)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Procedural volumetric clouds often suffer from two visual disconnects: landscapes stay uniformly sun-baked even under thick overcast skies, and artist "cloud coverage" sliders behave non-linearly—staying empty until `0.45` and snapping to solid overcast by `0.55` because underlying Perlin/Worley weather noise clusters around its mean. **Solstice** solves both problems directly in native **WGSL compute shaders**, projecting synchronized drifting cloud shadows onto the ground and remapping raw weather fields through a GPU cumulative distribution table so a `0–100%` coverage slider corresponds directly to sky area.

Because these shaders are written directly in **WGSL**, they port cleanly into WebGPU renderers, Three.js WebGPU / TSL pipelines, and atmospheric outdoor worlds like **Directed Ocean**, **Directed Desert**, and **Directed Lighting**.

## Technical Architecture & Key Source Files

### 1. Moving Volumetric Cloud Shadows (`shadow.wgsl`)

[`crates/solstice-render/shaders/clouds/shadow.wgsl`](https://github.com/SamG-Coder/solstice/blob/7f12a9e7e22088c67099092ba39b46b3bca509d1/crates/solstice-render/shaders/clouds/shadow.wgsl#L4-L21) (`SAMPLES`, [`cloud_density`](https://github.com/SamG-Coder/solstice/blob/7f12a9e7e22088c67099092ba39b46b3bca509d1/crates/solstice-render/shaders/clouds/shadow.wgsl#L22-L47)) computes a camera-centered horizontal shadow map by marching from the ground toward the sun through the *exact same* cloud density field rendered in the sky:

- **Bounded Sun-Ray Interval:** Each output texel reconstructs its world XZ ground position via `origin + extent * (idx + 0.5) / size`. When clouds are active (`coverage > 0.001`), base and top slab heights divide by $\max(\text{sun}_y, 0.08)$ and clamp total path length to `12,000` world units to prevent grazing sun angles from blowing out step spacing.
- **16-Tap Midpoint Optical Depth:** The shader evaluates `cloud_density` at `16` evenly spaced midpoints along the normalized sun direction (clamping sample height $\ge \text{base} + 1$), integrates optical depth $\tau = \sum \rho \cdot \Delta s \cdot \text{extinction} \cdot \text{densityScale}$, and outputs linear sunlight transmission into the red channel of an `RGBA16F` storage texture using a two-lobe Beer-powder approximation with rain darkening:
  $$T = \max\!\left(0.04,\; 0.7 e^{-\tau} + 0.3 e^{-0.1\tau}\right) \cdot (1 - 0.3\,r)$$

### 2. Histogram-Linearized Coverage Control (`coverage.wgsl`)

[`crates/solstice-render/shaders/clouds/coverage.wgsl`](https://github.com/SamG-Coder/solstice/blob/7f12a9e7e22088c67099092ba39b46b3bca509d1/crates/solstice-render/shaders/clouds/coverage.wgsl#L7-L19) (`histogram`, [`accumulate`](https://github.com/SamG-Coder/solstice/blob/7f12a9e7e22088c67099092ba39b46b3bca509d1/crates/solstice-render/shaders/clouds/coverage.wgsl#L21-L31)) converts any skewed procedural weather noise into a uniform percentile distribution in two lightweight passes:

- **256-Bin Atomic Histogram:** Dispatched at $\lceil W/8 \rceil \times \lceil H/8 \rceil$ groups, `histogram` quantizes each weather red-channel texel in $[0, 1]$ via `min(round(v * 255.0), 255)` and increments one of 256 `atomic<u32>` counters.
- **Inclusive CDF Normalization:** After a storage barrier, a single invocation in `accumulate` walks bins `0..255` and stores `runningCount / totalTexels` into a 256-entry `f32` lookup table. Consumers map any weather sample to its exact area rank and select cloudy regions strictly above `1.0 - coverage` with a soft edge transition.

## Integration & Implementation Playbook

1. **Share One Canonical Cloud Density Contract:** Feed identical 3D shape/detail noise volumes, 2D weather texture, 256-entry coverage CDF table, wind time, and sun vector into both sky raymarching and `shadow.wgsl`—drifting ground shadows only stay locked to overhead clouds when both passes agree on coordinates and coverage thresholds.
2. **Rebuild the Coverage CDF Only on Weather Regeneration:** Clear the 256-bin histogram, dispatch `histogram`, insert a storage barrier, then dispatch `accumulate` whenever you synthesize a new weather texture (not every frame when merely scrolling UV wind offsets). Track a generation counter so sky and shadow passes always read matched pairs.
3. **Dispatch Shadow Projection Before Direct Lighting:** Run `shadow.wgsl` in `8×8` workgroups, synchronize before your PBR/terrain lighting pass, project world receiver XZ using the exact same `origin` and `extent`, fade transmission smoothly toward a distant ambient/average value near map borders, and disable direct sun contribution below the horizon.
4. **Snap Camera-Centered Origins Carefully:** When moving the shadow box with the camera, snap `origin` to exact world-space texel increments (or keep continuous world reconstruction identical between write and read) so shadows never swim across static terrain.

## Performance Budget, Trade-offs & Verification

- **VRAM & Compute Cost:** A `512×512` `RGBA16F` cloud shadow map takes **2 MiB** and performs up to **4,194,304** 3D density evaluations per full refresh (16 samples/texel); you can amortize refreshes over multiple frames only if receivers reproject with stable world origins. The two coverage tables consume just **2 KiB** total (`256 × 4 B × 2`). Note that the `0.08` sun-elevation floor and `12,000`-unit path cap bound sunset GPU cost at the trade-off of slightly detaching grazing shadows from distant clouds.
- **Common Pitfalls:**
  - *Banded/stepped cloud pop-in on flat weather maps:* Large plateaus in weather noise pile into one histogram bin, causing large patches to toggle together; add subtle spatial hash dithering before quantization if exact smooth coverage sweeps are needed.
  - *Atomic contention on uniform maps:* Flat test maps hammer a single bin counter—only optimize to workgroup-shared sub-histograms if profiling shows measurable cost.
- **Verification Harness:**
  - *Cloud shadow fixture:* Vertical sun over a `1600`-unit slab must sample 16 midpoints of step `100` at offsets `50, 150, …, 1550`. Zero extinction and zero rain must output `1.0`; extreme optical depth with full rain (`r = 1`) must output **`0.028`**. Pan the camera without wind and verify a fixed world coordinate keeps constant transmission.
  - *Coverage CDF fixture:* Feed a 4-texel weather texture `[0.0, 0.5, 0.5, 1.0]` and assert bin counts `[0:1, 128:2, 255:1]` with inclusive CDF ranks `[0.25, 0.75, 1.0]`. At `coverage = 0.25`, only the `1.0` sample passes `rank > 0.75`. Sweep coverage `0 → 1` across multiple seeds and verify monotonic sky-area fraction matching requested coverage.

## Source & Licensing

- **Repository:** [https://github.com/SamG-Coder/solstice](https://github.com/SamG-Coder/solstice)
- **License:** MIT — permissive for open-source and commercial games, WGSL shader reuse, and WebGPU/Three.js ports.
