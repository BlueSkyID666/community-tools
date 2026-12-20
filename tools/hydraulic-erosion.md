---
title: Hydraulic Erosion
tagline: Particle-based hydraulic terrain erosion in C# and HLSL compute shaders for carving realistic gullies, ridges, and alluvial fans.
kind: library
category: worlds-terrain
platforms:
  - unity
  - universal
tags:
  - hydraulic-erosion
  - terrain
  - heightfield
  - compute-shaders
  - procgen
  - unity
  - worldbuilding
license: MIT
repo_url: https://github.com/SebLague/Hydraulic-Erosion
demo_url: ""
image_url: https://i.imgur.com/4p5Rmk4.png
install_cmd: git clone https://github.com/SebLague/Hydraulic-Erosion.git
author:
  github: SebLague
  name: Sebastian Lague
  url: https://github.com/SebLague
agent_prompt: |
  Port or integrate SebLague/Hydraulic-Erosion's droplet-based hydraulic terrain erosion algorithm into this game's heightfield generator (CPU TypeScript/Rust/C# or WebGPU WGSL compute).
  1. First read the upstream README and MIT LICENSE at https://github.com/SebLague/Hydraulic-Erosion.
  2. Inspect `Assets/Scripts/Erosion.cs` (`erosionRadius` L5-L22) and `Assets/Scripts/ComputeShaders/Erosion.compute` (`deltaHeight` L70-L93, `sediment` L94-L123).
  3. Ask before adding dependencies or overwriting files; clarify whether to start with a deterministic serial CPU baseline (recommended for reproducible terrain seeds) or add a WebGPU compute pass, and explicitly confirm the gravitational speed-update sign (`speed^2 - 4 * deltaHeight` for downhill acceleration vs. upstream compute's `speed^2 + 4 * deltaHeight`).
  4. Preserve row-major cell coordinates, bilinear height/gradient sampling, normalized radius-3 erosion brush weights, sufficient border margins for both brush offsets and bilinear interpolation, and crediting only actual clamped soil removal to droplet sediment.
  5. Verify with deterministic mass-balance fixtures: a drop of `0.1` at unit speed/water must give capacity `0.4`, cap erosion at `0.1`, and credit `0.1` sediment; a subsequent `0.04` climb at cell center must deposit `0.01` to each of the four corners; audit total bed height + carried sediment across a sloped ramp, ridge, and flat basin for zero NaNs and clean tile borders.
verify_note: Reviewed SebLague/Hydraulic-Erosion C# brush initialization and HLSL compute droplet advection/erosion kernels.
capabilities:
  - procedural-terrain
  - hydraulic-erosion
  - heightmaps
search_terms:
  - realistic terrain erosion
  - hydraulic erosion heightmap
  - mountain canyons
  - procedural landscape
technology:
  - "C#"
  - Unity
  - HLSL
  - Compute Shaders
threejs_integration: reference
feature_compat:
  compute-erosion: requires-port
related:
  - directed-desert
  - rootcause
  - terrain3d-scatter
---

> Open-source project by **[SebLague](https://github.com/SebLague)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Pure procedural noise creates lumpy hills, not believable landscapes. Real mountains and desert mesas have dendritic drainage gullies, crisp ridges, and smooth sedimentary basins carved by water running downhill. **SebLague/Hydraulic-Erosion** is a crystal-clear, widely studied particle-based hydraulic erosion implementation (C# + Unity compute shader) that simulates tens of thousands of rain droplets rolling across a heightfield—picking up soil on steep slopes with a smooth circular brush and depositing sediment wherever water slows down or pools in hollows.

For Directed Games teams sculpting natural canyons and arroyos in **Directed Desert**, coastal cliffs feeding into **Directed Ocean**, or heightmaps baked inside **Directed Workbench** before scattering foliage and roads, this compact algorithm ports directly into TypeScript, Rust/WASM, or WebGPU WGSL compute in under 200 lines of code.

## Technical Architecture & Key Source Files

The algorithm runs independent droplet lifetimes over a flat row-major float height grid using precomputed brush stencils:

- **Brush stencil setup & parameters:** [`Erosion.cs`](https://github.com/SebLague/Hydraulic-Erosion/blob/f245576d204978e3186f41c8abbd75c326c6857e/Assets/Scripts/Erosion.cs#L5-L22) (`erosionRadius`) precomputes relative cell offsets and normalized radial falloff weights proportional to $\max(0, 1 - \text{dist} / r)$ (default radius `3`, summing to `1.0`) so erosion carves smooth rounded channels instead of jagged 1-texel trenches.
- **Bilinear gradient advection & height delta:** [`Erosion.compute`](https://github.com/SebLague/Hydraulic-Erosion/blob/f245576d204978e3186f41c8abbd75c326c6857e/Assets/Scripts/ComputeShaders/Erosion.compute#L70-L93) (`deltaHeight`) spawns each droplet with unit water, unit speed, zero sediment, and zero heading. At fractional cell offsets $(u, v)$, it evaluates bilinear height and analytical X/Y gradients, blends `0.05` of the prior heading with `-0.95` of the gradient, normalizes safely via `max(length, 0.01)`, steps one cell unit forward, and computes $\Delta = h_{\text{new}} - h_{\text{old}}$.
- **Sediment capacity, deposition & brush erosion:** [`Erosion.compute`](https://github.com/SebLague/Hydraulic-Erosion/blob/f245576d204978e3186f41c8abbd75c326c6857e/Assets/Scripts/ComputeShaders/Erosion.compute#L94-L123) (`sediment`) computes carrying capacity $\max(-4 \Delta \cdot \text{speed} \cdot \text{water}, 0.01)$. If climbing ($\Delta > 0$) or over capacity, it deposits $\min(\Delta, \text{sediment})$ uphill or `30%` of the surplus downhill across the four old cell corners using bilinear weights $(1-u)(1-v), u(1-v), (1-u)v, uv$. Otherwise it erodes $\min(0.3 \cdot (\text{capacity} - \text{sediment}), -\Delta)$ through the normalized brush, clamping each cell removal to available height and crediting only *actual* removed soil to sediment. Water evaporates by `0.99` per step for up to `30` steps.

## Integration & Implementation Playbook

1. **Reserve border margins before running droplets:** Keep the heightfield row-major in continuous cell units and pad your active spawn/simulation bounds by at least `erosionRadius + 1` cells (covering both brush offsets and the `+1` bilinear interpolation row/column) so droplets terminate cleanly before hitting array edges.
2. **Build a seeded serial CPU baseline first:** Implement the droplet loop serially with a deterministic PRNG (e.g., mulberry32/PCG) in TypeScript/Rust/C# before moving to GPU compute. Unsynchronized GPU threads updating overlapping height cells create non-deterministic read-modify-write races that drop sediment mass.
3. **Audit the speed-update sign deliberately:** Notice that the upstream compute shader updates speed with `sqrt(max(0, speed^2 + 4 * deltaHeight))`—because $\Delta$ is negative downhill, that sign actually *slows* droplets going downhill. If you want physically intuitive gravitational acceleration downhill, flip the sign to `speed^2 - 4 * deltaHeight` and document the deviation explicitly in your engine.
4. **Bake erosion upstream of gameplay systems:** Run hydraulic erosion in terrain-height units as a deterministic generation stage *before* computing vertex normals, splatmap slope/sediment masks (accumulated deposition makes awesome sand/gravel masks!), roads, navmesh, foliage placement, and physics heightfield colliders.
5. **Make GPU erosion deterministic if needed:** If you port to WebGPU WGSL compute for real-time authoring, either run small non-overlapping spatial batches with fixed-point atomics or sort per-cell delta contributions and reduce deterministically per pass.

## Performance Budget, Trade-offs & Verification

- **Work budget:** For $D$ droplets and a brush with $B$ taps (e.g., $B \approx 29$ taps at radius 3), worst-case work is $30 D B$ height reads/writes plus bilinear interpolations—about 43.5 million simple float ops for 50,000 droplets, completing in tens of milliseconds on a single CPU thread or under 2 ms on GPU.
- **Common pitfalls:** Concurrent unguarded GPU height writes break seed repeatability and subtly deflate terrain volume. Applying erosion *after* placing props or roads leaves floating meshes and buried highways. Forgetting to clamp per-node soil removal against available terrain height creates negative pits and phantom sediment mass.
- **Verification checks:**
  - *Single-step erosion & climb fixture:* On a drop $\Delta = -0.1$ at `speed = 1, water = 1`, verify capacity is `0.4`, requested erosion caps at `0.1`, and the droplet gains `0.1` sediment when soil is available. On a subsequent climb $\Delta = +0.04$ from cell center `(0.5, 0.5)`, verify exactly `0.01` is deposited into each of the four corners.
  - *Mass-conservation & grazing-light checks:* Run seeded tests on a sloped ramp, flat basin, and sharp ridge; verify `sum(heights) + carriedSediment` is conserved before terminal droplet discard, assert zero `NaN` values, check border margin integrity, and inspect carved gullies under low grazing directional light.

## Source & Licensing

- **Repository:** [SebLague/Hydraulic-Erosion](https://github.com/SebLague/Hydraulic-Erosion)
- **License:** MIT — permissive for commercial and indie terrain generators, web/WebGPU compute ports, and offline heightmap bakers.
