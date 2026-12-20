---
title: Fluid-Sim
tagline: GPU-accelerated 3D SPH fluid simulation and screen-space liquid surface reconstruction with bilateral depth smoothing, normal recovery, and Fresnel optics.
kind: library
category: worlds-terrain
platforms:
  - unity
  - universal
tags:
  - fluid-simulation
  - sph
  - water-shader
  - compute-shaders
  - spatial-hash
  - screen-space-fluid
  - hlsl
license: MIT
repo_url: https://github.com/SebLague/Fluid-Sim
demo_url: ""
image_url: https://raw.githubusercontent.com/SebLague/Images/master/Fluid%20vid%20thumb.jpg
install_cmd: git clone https://github.com/SebLague/Fluid-Sim.git
author:
  github: SebLague
  name: Sebastian Lague
  url: https://github.com/SebLague
verify_note: Reviewed SebLague/Fluid-Sim 3D spatially hashed GPU SPH compute kernels and screen-space bilateral liquid surface shaders.
agent_prompt: |
  You are helping a game developer study or port the GPU SPH fluid simulation and screen-space water surface pipeline from SebLague/Fluid-Sim (https://github.com/SebLague/Fluid-Sim) into Unity, WebGPU/WGSL, or Three.js.
  1. Read the repository README and MIT LICENSE before copying or adapting code.
  2. Inspect the key simulation and rendering files:
     - 3D SPH compute: Assets/Scripts/Simulation/Compute/SpatialHash3D.hlsl, Assets/Scripts/Helpers/SpatialHash/Offsets/Resources/SpatialOffsets.compute, Assets/Scripts/Simulation/Compute/FluidMaths3D.hlsl, Assets/Scripts/Simulation/Compute/FluidSim.compute, Assets/Scripts/Simulation/FluidSim.cs
     - Screen-space fluid rendering: Assets/Scripts/Rendering/ScreenSpace/Shaders/ParticleDepth.shader, ParticleThickness.shader, Bilateral_2D/BilateralFilter2D.shader, NormalsFromDepth.shader, FluidRender.shader
  3. Ask whether the user wants the SPH physics compute pass, the screen-space liquid surfacing pass, or both—and whether they are targeting Unity or WebGPU/Three.js.
  4. Ask before adding dependencies or overwriting existing simulation/shader files.
  5. Preserve key contracts: pair spatial-hash key sorting with synchronized permutation reordering of position/predicted/velocity buffers, use explicit barriers between density/pressure/viscosity passes (and snapshot velocity for deterministic viscosity if desired), bind opaque scene depth—never fluid cap depth—for additive thickness rendering, and guard near-horizontal refracted rays and sentinel depth values (> 10000).
  6. Verify with the N=2, h=1 SPH fixture (positions (0,0,0) & (0.5,0,0), dt = 1/16 -> x velocities (-3/40, +3/40) and x positions (-3/640, 323/640) within 1e-6), sorted-key offset check ([0,2,2,3] -> [0,4,1,3]), and the 3x3 bilateral + normal fixture yielding (-1/sqrt(11), -1/sqrt(11), -3/sqrt(11), 1).
capabilities:
  - procedural-terrain
  - worlds-terrain
  - ocean-water
  - fluid-simulation
  - lighting-post-processing
  - reflections
  - character-realism
  - skeletal-rigging
search_terms:
  - open world terrain
  - procedural environments
  - realistic water
  - ocean waves
  - cinematic lighting
  - post-processing
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
technology:
  - Unity
  - WGSL
  - HLSL
threejs_integration: reference
related:
  - crest
  - godot-voxel
  - three-js
  - fantasy-map-generator
---

> Open-source project by **[SebLague](https://github.com/SebLague)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Heightfield water handles open oceans beautifully (like **Directed Ocean**), but splashing fountains, pouring potions, dam breaks, and sloshing tanks demand true volumetric **Smoothed Particle Hydrodynamics (SPH)** paired with a continuous glossy liquid surface. Sebastian Lague's **Fluid-Sim** is one of the clearest MIT-licensed GPU fluid codebases available—combining a clean 3D spatially hashed SPH compute pipeline with a full **screen-space fluid reconstruction** renderer (depth billboards, additive thickness, edge-preserving bilateral filtering, depth-derived normals, Beer-Lambert absorption, and dielectric Fresnel reflection/refraction).

For Directed Games engineers and coding agents porting interactive water or liquid VFX to **WebGPU / WGSL** or Three.js compute pipelines, Fluid-Sim lays out every kernel, smoothing constant, and render pass in readable, bite-sized shaders.

## Technical Architecture & Key Source Files

Fluid-Sim divides cleanly into a multi-pass compute solver (`Assets/Scripts/Simulation/`) and a screen-space optical reconstruction chain (`Assets/Scripts/Rendering/ScreenSpace/`).

### Spatially Hashed GPU SPH Simulation

Each substep predicts particle positions, sorts particles into 3D hash buckets for `O(1)` 27-cell neighborhood traversal, and integrates dual-density pressure forces, optional viscosity, and container collisions.

- **3D spatial hashing & start-offset lookup** ([SpatialHash3D.hlsl#L1-L68](https://github.com/SebLague/Fluid-Sim/blob/4717b7259718d349b0001c82836f24ce5fec81d7/Assets/Scripts/Simulation/Compute/SpatialHash3D.hlsl#L1-L68), [SpatialOffsets.compute#L11-L37](https://github.com/SebLague/Fluid-Sim/blob/4717b7259718d349b0001c82836f24ce5fec81d7/Assets/Scripts/Helpers/SpatialHash/Offsets/Resources/SpatialOffsets.compute#L11-L37)): Quantizes predicted positions to cell coordinates `floor(pos / h)`, shifts each component by `+25` in `uint32`, splits into quotient/remainder modulo `50`, computes a prime-weighted `uint32` hash modulo particle count `N`, sorts `(key, originalIndex)` pairs, fills an `N`-entry offset table with `N`, and records the start index of every contiguous key run.
- **Dual-density kernels, pressure, viscosity & collisions** ([FluidMaths3D.hlsl#L1-L88](https://github.com/SebLague/Fluid-Sim/blob/4717b7259718d349b0001c82836f24ce5fec81d7/Assets/Scripts/Simulation/Compute/FluidMaths3D.hlsl#L1-L88), [FluidSim.compute#L17-L488](https://github.com/SebLague/Fluid-Sim/blob/4717b7259718d349b0001c82836f24ce5fec81d7/Assets/Scripts/Simulation/Compute/FluidSim.compute#L17-L488), [FluidSim.cs#L15-L445](https://github.com/SebLague/Fluid-Sim/blob/4717b7259718d349b0001c82836f24ce5fec81d7/Assets/Scripts/Simulation/FluidSim.cs#L15-L445)): Runs `3` substeps per capped `60 Hz` frame (`g = -10`, `h = 0.2`, `targetDensity = 630`, pressure multipliers `288` / near `2.15`, damping `0.95`). Predicts `x + v / 120`, gathers sorted buffers into cache-coherent order, sums ordinary (`A(h - d)²`, `A = 15 / (2πh⁵)`) and near (`B(h - d)³`, `B = 15 / (πh⁶)`) densities across the 27-cell stencil, applies symmetric pressure gradients (`-2A(h-d)`, `-3B(h-d)²`) with sparse-neighbor drag (`< 8` visits → `1 - 0.75*dt`), optionally applies Poly6 viscosity (`315(h² - d²)³ / (64πh⁹)`), integrates `x += v * dt`, and reflects box-local positions against `±0.5` walls.

### Screen-Space Water Surface Reconstruction

Instead of running marching cubes every frame, Fluid-Sim renders smooth liquid surfaces directly in screen space from particle centers.

- **Spherical-cap depth & additive thickness billboards** ([ParticleDepth.shader#L16-L61](https://github.com/SebLague/Fluid-Sim/blob/4717b7259718d349b0001c82836f24ce5fec81d7/Assets/Scripts/Rendering/ScreenSpace/Shaders/ParticleDepth.shader#L16-L61), [ParticleThickness.shader#L4-L51](https://github.com/SebLague/Fluid-Sim/blob/4717b7259718d349b0001c82836f24ce5fec81d7/Assets/Scripts/Rendering/ScreenSpace/Shaders/ParticleThickness.shader#L4-L51)): Instanced camera-facing quads discard `|q|² > 1` (`q = 2 * UV - 1`) and export radial cap depth `D = dist(cam, quadPos) - scale * sqrt(1 - |q|²)` with matching hardware depth. A separate additive pass discards `|q|² >= 1` and accumulates `0.1` thickness per particle with depth writes disabled.
- **2D bilateral smoothing & discontinuity-aware normals** ([BilateralFilter2D.shader#L39-L109](https://github.com/SebLague/Fluid-Sim/blob/4717b7259718d349b0001c82836f24ce5fec81d7/Assets/Scripts/Rendering/ScreenSpace/Smoothing/Bilateral_2D/BilateralFilter2D.shader#L39-L109), [NormalsFromDepth.shader#L39-L84](https://github.com/SebLague/Fluid-Sim/blob/4717b7259718d349b0001c82836f24ce5fec81d7/Assets/Scripts/Rendering/ScreenSpace/Shaders/NormalsFromDepth.shader#L39-L84)): Scales filter radius inversely with view depth (`round(|W * P00 * worldRadius / (2 * viewZ)|)`, clamped to `maxScreenSpaceRadius`), weighting samples by spatial Gaussian and depth-difference rejection so foreground splashes never bleed into background fluid. `NormalsFromDepth` chooses the minimum-`|ΔZ|` forward/backward one-texel tangent on each axis and takes `normalize(dY × dX)` rotated to world space.
- **Optical Fresnel & absorption composite** ([FluidRender.shader#L144-L479](https://github.com/SebLague/Fluid-Sim/blob/4717b7259718d349b0001c82836f24ce5fec81d7/Assets/Scripts/Rendering/ScreenSpace/Shaders/FluidRender.shader#L144-L479)): Evaluates dielectric Fresnel (`IOR 1.0 → 1.33`), offsets refracted background sampling by `smoothThickness * refractionMultiplier`, attenuates transmitted light via `exp(-G * extinction)`, and composites reflection, refraction, and optional foam.

## Integration & Implementation Playbook

1. **Pair with a fast GPU radix sort in WebGPU/WGSL**: Upstream delegates key/index sorting to a helper; on WebGPU, pair `SpatialHash3D` with a portable 32-bit GPU radix sort (such as `Brush`'s `brush-sort`)—or start with a CPU sort + buffer upload during early bring-up. Always reorder `position`, `predicted`, and `velocity` together with the same permutation before running density/pressure passes.
2. **Eliminate subtle race conditions in viscosity & hash aliasing**: Upstream's `CalculateViscosity` reads and writes the same velocity buffer in place; ping-pong into a post-pressure velocity snapshot for deterministic WebGPU execution. Also note that `SpatialHash3D` scans by hash key without checking exact integer cell equality—keep hash table size `>= N` (or add a cell-coordinate match check) if small particle counts cause repeated-key aliasing.
3. **Wire screen-space render targets with strict depth-attachment separation**: Pack `(D, T, T, D)` into `RGBA32F` (or `RGBA16F`), filter into a separate target with `smoothMask = (1, 1, 0)` (`worldRadius = 2 * scale`, radius cap `4`, `strength = 0.5`, `diffStrength = 1 / scale²`, sentinel depth `20000`), and bind *opaque scene depth*—never the fluid's own front-cap depth—when rendering additive thickness so back particles accumulate properly.
4. **Guard degenerate optics**: Bypass bilateral filtering on sentinel depths (`> 10000`), fall back to a camera-facing normal if tangents vanish, guard near-horizontal refracted rays (`|refractDir.y| ≈ 0`) before floor projection, and use pure reflection under total internal reflection.

## Performance Budget, Trade-offs & Verification

- **Simulation & rendering costs**:
  - *SPH solver*: `92 * N` bytes of packed core particle buffers (six `vec3`, one `vec2`, three `uint32` arrays, excluding sort scratch). Each neighbor pass executes `27 * N` hash lookups and `N * C` scanned entries—watch bucket crowding in compressed splashes.
  - *Screen-space surface*: At `1280 × 720` with bilateral radius cap `4`, a non-separable 2D filter issues up to `921,600 × 82 ≈ 75.6M` logical fetches (consider narrow-range separable bilateral filtering if targeting mobile/integrated WebGPU). Three full-res `RGBA32F` targets take `~44.2 MB`.
- **Common pitfalls**:
  - *Exploding pressure on small test scenes*: Small `N` causes multiple cells in the 27-cell stencil to hash to the same `key % N` bucket, multiplying visits unless deduplicated or accounted for.
  - *Missing fluid thickness / paper-thin water*: Binding the fluid's own cap depth buffer to the thickness pass culls every particle behind the frontmost sphere cap.
  - *Inverted specular highlights*: Flipping `dY × dX` winding or mismatched Y-up/Y-down UV derivatives turns highlights inside out; test on a flat eye-Z plane first.
- **Verification checklist**:
  - **2-particle SPH fixture**: `N = 2, h = 1`, positions `(0, 0, 0)` & `(0.5, 0, 0)`, zero velocity/gravity, ordinary multiplier `0`, near multiplier `1`, viscosity `0`, `dt = 1/16`, box scale `4`. Assert hash `63775`, key `1`, exact x-velocities `(-3/40, +3/40)` and x-positions `(-3/640, 323/640)` within `1e-6`, sorted-keys `[0, 2, 2, 3] → offsets [0, 4, 1, 3]`, and box collision at `x = 0.5, vx = -2, damping = 0.95 → vx = +1.9`.
  - **3×3 screen-space surface fixture**: Constant radial depth `5`, center `G = B = 0.2` (neighbors `0`), `P00 = P11 = 8/9`, `worldRadius = 15/4`, cap `1`, `strength = 1 / sqrt(2 ln 2)`. Assert filtered center `(5, 0.05, 0.2, 5)` and reconstructed world normal `(-1/√11, -1/√11, -3/√11, 1)` within `1e-6`, plus zero normal at depth `10001` and `(0, 0, -1, 1)` on a constant eye-Z plane.

## Source & Licensing

- **Repository**: [https://github.com/SebLague/Fluid-Sim](https://github.com/SebLague/Fluid-Sim)
- **License**: MIT — permissive for commercial, indie, Unity, and WebGPU/Three.js games.
