---
title: WebGPU-Ocean
tagline: Real-time 3D MLS-MPM particle-grid fluid simulation in WebGPU/WGSL using signed 32-bit fixed-point atomics.
kind: library
category: worlds-terrain
platforms:
  - webgpu
tags:
  - mls-mpm
  - fluid-simulation
  - webgpu
  - wgsl
  - particle-physics
  - water
  - compute-shaders
license: MIT
repo_url: https://github.com/matsuoka-601/WebGPU-Ocean
demo_url: ""
image_url: https://github.com/user-attachments/assets/5b008b16-7d46-4e09-af21-d70f6fa2ec20
install_cmd: git clone https://github.com/matsuoka-601/WebGPU-Ocean.git
author:
  github: matsuoka-601
  name: matsuoka-601
  url: https://github.com/matsuoka-601
agent_prompt: |
  First read the README and MIT license in matsuoka-601/WebGPU-Ocean.
  Inspect the WGSL compute stages and TypeScript host orchestration in `mls-mpm/p2g_1.wgsl` (`encodeFixedPoint`, `mass_contrib`), `mls-mpm/p2g_2.wgsl` (`decodeFixedPoint`, `stress`), `mls-mpm/updateGrid.wgsl` (`updateGrid`), `mls-mpm/g2p.wgsl` (`weighted_velocity`, `wall_stiffness`), and `mls-mpm/mls-mpm.ts` (`mlsmpmParticleStructSize`, `constants`, `cellBuffer`, `initDambreak`, `execute`).
  Integrate or port the 2-pass P2G + GridUpdate + G2P fixed-point atomic MLS-MPM solver into the user's WebGPU/Three.js or native compute project. Harden the port by guarding shader threads against active particle counts (not just buffer capacity), requiring integer grid dimensions with `7 <= R <= N`, zeroing empty-cell velocities on clear/update, and guarding against nonpositive/nonfinite density before computing pressure stress.
  Ask before allocating large GPU storage buffers or modifying the host render loop.
  Verify with an exact-arithmetic 1-particle fixture on a `12^3` grid (`x=(5.5,5.5,5.5)`, `v=(0.5,0,0)`, `C=0`, `S=2^20`, `dt=0.25`): assert exact center encoded mass `442368`, x-momentum `221184`, updated velocity `(524288,-78643,0)`, and final float particle fields within `2e-6`; also test affine `C_xy=0.125` gather reconstruction and wall-boundary velocity clamping at `x=1,2,9,10`.
verify_note: Reviewed matsuoka-601/WebGPU-Ocean WGSL MLS-MPM shaders and TypeScript simulation dispatch code.
capabilities:
  - procedural-terrain
  - worlds-terrain
  - ocean-water
  - fluid-simulation
  - procedural-cities
  - living-cities
  - destruction-fracture
  - environmental-interaction
search_terms:
  - open world terrain
  - procedural environments
  - realistic water
  - ocean waves
  - procedural cities
  - urban environments
  - destructible environments
  - real-time fracture
  - mls mpm
  - fluid simulation
technology:
  - WebGPU
  - WGSL
  - TypeScript
threejs_integration: ready
related:
  - markovjunior
  - crest
  - sylves
  - fluid-sim
---

> Open-source project by **[matsuoka-601](https://github.com/matsuoka-601)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

WebGPU lacks native 32-bit floating-point storage atomics, which traditionally made particle-to-grid (P2G) fluid solvers tricky to implement cleanly in browsers without CAS spin loops. **WebGPU-Ocean** sidesteps that limitation with a clean **fixed-point `atomic<i32>` MLS-MPM (Moving Least Squares Material Point Method)** fluid solver written in WGSL and TypeScript—running interactive 3D splashing, dam breaks, and dynamic container resizing directly in the browser.

For Directed Games creators building interactive pools, shore splashes, or physical water props alongside **Directed Ocean** and Three.js/WebGPU scenes, this repo is a concise, readable reference for quadratic B-spline particle-grid transfers, Tait-like equation-of-state pressure stress, and affine velocity reconstruction (`APIC`/`MLS-MPM`) on pure WebGPU compute shaders.

## Technical Architecture & Key Source Files

Each simulation substep executes a clean compute sequence—`clear → p2g_1 → p2g_2 → updateGrid → g2p`—over a dense 3D Cartesian grid (`jx * Ny * Nz + jy * Nz + jz`) and an array of particles holding position $\mathbf{x}$, velocity $\mathbf{v}$, and a $3\times 3$ affine velocity gradient matrix $\mathbf{C}$:

- **Fixed-Point P2G Mass & Affine Momentum Scatter:** [`encodeFixedPoint`](https://github.com/matsuoka-601/WebGPU-Ocean/blob/3bd932778650b5e756ba2590969ed618313843ad/mls-mpm/p2g_1.wgsl#L1-L34) and [`mass_contrib`](https://github.com/matsuoka-601/WebGPU-Ocean/blob/3bd932778650b5e756ba2590969ed618313843ad/mls-mpm/p2g_1.wgsl#L36-L60) evaluate the separable 3×3×3 quadratic B-spline stencil around `b = floor(x)` with local offset `f = x - (b + 0.5)` and weights `0.5*(0.5-f)^2`, `0.75-f^2`, and `0.5*(0.5+f)^2`. Each particle atomically accumulates fixed-point encoded (`trunc(S * value)`) unit mass $w$ and affine momentum $w(\mathbf{v} + \mathbf{C}\mathbf{d})$ into 27 neighboring cells.
- **Density Reconstruction & Fluid Stress Transfer:** [`decodeFixedPoint`](https://github.com/matsuoka-601/WebGPU-Ocean/blob/3bd932778650b5e756ba2590969ed618313843ad/mls-mpm/p2g_2.wgsl#L13-L59) and [`stress`](https://github.com/matsuoka-601/WebGPU-Ocean/blob/3bd932778650b5e756ba2590969ed618313843ad/mls-mpm/p2g_2.wgsl#L61-L89) gather interpolated grid density $\rho = \sum w \cdot m_{\text{cell}}$, derive transient volume $V = 1/\rho$, evaluate clamped pressure $p = \max(0, K[(\rho/\rho_0)^5 - 1])$ and viscous stress $\boldsymbol{\sigma} = -p\mathbf{I} + \mu(\mathbf{C} + \mathbf{C}^T)$, and scatter force-impulse momentum $-4 V \Delta t w \boldsymbol{\sigma}\mathbf{d}$ back onto the grid.
- **Grid Velocity Integration & Boundary Filtering:** [`updateGrid`](https://github.com/matsuoka-601/WebGPU-Ocean/blob/3bd932778650b5e756ba2590969ed618313843ad/mls-mpm/updateGrid.wgsl#L15-L43) converts positive-mass cells from momentum to velocity, applies gravity (`-0.3 * dt` on Y), zeros normal velocity components within two cells of the dynamic container walls (`< 2` or `> ceil(R) - 3`) while leaving tangential flow free, and stores encoded velocities back in the grid.
- **G2P Gather, Advection & Soft Wall Pushback:** [`weighted_velocity`](https://github.com/matsuoka-601/WebGPU-Ocean/blob/3bd932778650b5e756ba2590969ed618313843ad/mls-mpm/g2p.wgsl#L26-L69) and [`wall_stiffness`](https://github.com/matsuoka-601/WebGPU-Ocean/blob/3bd932778650b5e756ba2590969ed618313843ad/mls-mpm/g2p.wgsl#L72-L90) reconstruct $\mathbf{v} = \sum w\mathbf{u}$ and $\mathbf{C} = 4\sum w\mathbf{u}\mathbf{d}^T$, advect $\mathbf{x} \leftarrow \operatorname{clamp}(\mathbf{x} + \Delta t \mathbf{v}, 1, R - 2)$, and apply a predictive soft wall impulse using $\mathbf{s} = \mathbf{x} + 3\Delta t\mathbf{v}$ when approaching container margins.
- **Host Buffers & Substep Scheduling:** [`mlsmpmParticleStructSize`](https://github.com/matsuoka-601/WebGPU-Ocean/blob/3bd932778650b5e756ba2590969ed618313843ad/mls-mpm/mls-mpm.ts#L10-L45), [`constants`](https://github.com/matsuoka-601/WebGPU-Ocean/blob/3bd932778650b5e756ba2590969ed618313843ad/mls-mpm/mls-mpm.ts#L53-L111), [`cellBuffer`](https://github.com/matsuoka-601/WebGPU-Ocean/blob/3bd932778650b5e756ba2590969ed618313843ad/mls-mpm/mls-mpm.ts#L122-L142), [`initDambreak`](https://github.com/matsuoka-601/WebGPU-Ocean/blob/3bd932778650b5e756ba2590969ed618313843ad/mls-mpm/mls-mpm.ts#L184-L222), and [`execute`](https://github.com/matsuoka-601/WebGPU-Ocean/blob/3bd932778650b5e756ba2590969ed618313843ad/mls-mpm/mls-mpm.ts#L225-L274) define the 80-byte particle layout, 16-byte 4×`i32` cell buffer, dam-break spawner, and two-substep frame execution.

## Integration & Implementation Playbook

1. **Enforce Grid Stencil Invariants:** Because the 27-cell stencil performs no per-neighbor bounds checks, every active particle must stay strictly inside $1 \le \lfloor x_a \rfloor \le N_a - 2$ along all three axes, and real container extents $R$ must satisfy $7 \le R_a \le N_a$ with integer allocation strides $N_x, N_y, N_z$.
2. **Start with Observed Constants & Explicit Active Counts:** Baseline parameters are fixed-point scale $S = 10^7$, bulk stiffness $K = 3$, rest density $\rho_0 = 4$, viscosity $\mu = 0.1$, and substep $\Delta t = 0.20$ (two substeps per frame). In your own port, pass the *active* particle count in uniforms and guard shader invocations by active count—not just total buffer length—so resized particle counts never read stale tail entries.
3. **Fence Every Stage & Guard Edge Math:** Insert explicit compute-pass/storage barriers between `clear → p2g_1 → p2g_2 → updateGrid → g2p`. For production stability, explicitly clear empty-cell velocities and guard `p2g_2` against zero or nonfinite $\rho$ so extreme compression spikes never inject `NaN`s into the grid.
4. **Decouple World Rendering from Grid Units:** Keep simulation in unit-spaced grid coordinates and map updated particle positions into Three.js/WebGPU world space (e.g., screen-space fluid rendering, instanced droplets, or marching cubes) after the final `g2p` gather.

## Performance Budget, Trade-offs & Verification

- **Compute & Memory Cost:** Each particle touches 108 stencil cells per substep (27 each in `p2g_1`, density gather, stress scatter, and `g2p`) and issues 189 `atomicAdd` operations (`108 + 81`). A $64^3$ grid occupies 4 MiB (16 bytes/cell), plus 80 bytes per particle. Benchmark both uniform distributions and dense pileups—atomic contention spikes sharply when many particles collapse into a single cell.
- **Trade-offs & Pitfalls:**
  - *32-bit fixed-point overflow:* At $S = 10^7$, signed 32-bit accumulators wrap around $\pm 214.748$ decoded units! High particle stacking or huge fifth-power pressure impulses can flip signs and detonate the fluid; monitor peak absolute per-cell sums or lower $S$ / widen accumulators if using very high particle densities.
  - *Stride/extent mismatch:* Fractional initial box dimensions can desync `ceil`-allocated grid sizes from integer shader indexing strides—always enforce integer allocation dimensions.
- **Verification Checklist:**
  - *Exact 1-particle substep:* Run one particle on a cleared $12^3$ grid (`R=(12,12,12)`, `x=(5.5,5.5,5.5)`, `v=(0.5,0,0)`, `C=0`, `S=2^20`, `dt=0.25`) and verify exact center encoded mass `442368`, x-momentum `221184`, gravity-updated cell velocity `(524288, -78643, 0)`, and final float particle velocity/position within `2e-6`.
  - *Affine reconstruction check:* Inject grid velocities `u = (0.25 + 0.125*dy, 0, 0)` across all 27 stencil cells and confirm `g2p` recovers `v = (0.25, 0, 0)` and `C_xy = 0.125` (all other `C` entries `0`) within `2e-6`.
  - *Wall boundary & clear check:* Inject positive mass and momentum at `x = 1, 2, 9, 10` (`R = 12`) and verify X velocity zeroes only at `1` and `10` while Y/Z remain intact; confirm `clear` zeroes all four fields of a prefilled grid.

## Source & Licensing

- **Repository:** [https://github.com/matsuoka-601/WebGPU-Ocean](https://github.com/matsuoka-601/WebGPU-Ocean)
- **License:** MIT
