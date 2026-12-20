---
title: Ten Minute Physics (GPU Cloth)
tagline: Matthias Mueller's parallel GPU cloth solver combining graph-colored Gauss-Seidel stretch passes with Jacobi accumulation.
kind: library
category: clothing
platforms:
  - universal
  - webgl
  - threejs
tags:
- cloth-simulation
- pbd
- gpu-physics
- webgpu-compute
- constraints
- python
- clothing
license: ""
repo_url: https://github.com/matthias-research/pages
demo_url: ""
image_url: https://raw.githubusercontent.com/matthias-research/pages/master/tenMinutePhysics/14.jpg
install_cmd: git clone https://github.com/matthias-research/pages.git
author:
  github: matthias-research
  name: Matthias Müller
  url: https://github.com/matthias-research
agent_prompt: |
  You are helping study or port Matthias Mueller's GPU cloth constraint-pass solver from matthias-research/pages into a WebGPU/WGSL, Three.js, or native game cloth simulation.

  1. IMPORTANT LICENSING CHECK: Inspect the repository and source headers at https://github.com/matthias-research/pages first. No top-level SPDX license is recorded in metadata; verify explicit license terms in the file/repo before copying code directly into commercial projects, or perform a clean-room implementation of the parallel PBD algorithm.
  2. Read these exact symbols in tenMinutePhysics/16-GPUCloth.py:
     - `numSubsteps`, `computeRestLengths`, `passIndependent`, `distConstIds`, `triIds`, `updateMesh`, `integrate`, `solveDistanceConstraints`, `simulate`, `handleKeyDown`, `timerCallback`
  3. Ask the user before adding GPU compute dependencies or replacing existing cloth/physics code.
  4. Preserve the hybrid pass architecture: semi-implicit Euler prediction + sphere/floor contact blend, four endpoint-disjoint Gauss-Seidel stretch passes, one Jacobi accumulation pass (scaled by 0.2 without neighbor-count division) for shear/bending constraints, and `(x - xPrev) / h` velocity reconstruction. Where WebGPU lacks float32 atomics, emit per-constraint shifts and gather per vertex in deterministic order; add a small length epsilon and `+Y` sphere fallback to prevent NaNs.
  5. Verify with an isolated 2-particle fixture: positions `(0,3,0)` and `(2,3,0)`, `w0=1`, `w1=3`, `L0=1`, `h=0.5`, `g=(0,-2,0)` -> direct pass gives `x=0.25, 1.25` and `vx=0.5, -1.5`; Jacobi pass gives `x=0.05, 1.85` and `vx=0.1, -0.3` within `1e-6`. Also verify floor-contact blend `(0.99, 0.001, 0)` and 2x2 grid pass sizes `[3, 3, 3, 3, 14]`.
verify_note: Reviewed matthias-research/pages tenMinutePhysics/16-GPUCloth.py hybrid Gauss-Seidel/Jacobi cloth solver; upstream license not declared in metadata.
capabilities:
  - cloth-simulation
  - garment-draping
  - weather-precipitation
  - wind-simulation
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
search_terms:
  - realistic clothing
  - cloth simulation
  - realistic weather
  - dynamic weather
  - realistic cloth
  - garment simulation
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
technology:
  - WebGL
  - Three.js
  - Python
threejs_integration: adaptation
related:
  - magicarticulate
  - pixal3d
  - sam-3d-objects
  - accesskit
---

> Open-source project by **[matthias-research](https://github.com/matthias-research)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

High-resolution character capes, banners, and drapes look lifeless at low vertex counts, yet serial CPU solvers bottleneck long before reaching tens of thousands of cloth particles. **Matthias Müller's Ten Minute Physics GPU Cloth** (`16-GPUCloth.py` in `matthias-research/pages`) demonstrates how to simulate **250,000+ cloth vertices at 60 FPS** on the GPU using a hybrid **Position-Based Dynamics (PBD)** constraint schedule: four graph-colored, race-free direct-write passes for primary stretch edges paired with a single Jacobi accumulation pass for diagonal shear and bending constraints.

For browser WebGPU games, Three.js character pipelines, or custom cloth tools in **Directed Workbench**, this single self-contained file is one of the clearest blueprints available for turning a dense triangle cloth grid into high-throughput GPU compute dispatches.

## Technical Architecture & Key Source Files

Everything in [`tenMinutePhysics/16-GPUCloth.py`](https://github.com/matthias-research/pages/blob/bfc4b63667c7e3ef683a7d6491c26f13c7e0d831/tenMinutePhysics/16-GPUCloth.py#L34-L64) maps cleanly onto an ordered GPU compute queue (written in NVIDIA Warp/CUDA, trivially translatable to WGSL/GLSL):

- **Substepped Prediction & Positional Contact:** [`simulate`](https://github.com/matthias-research/pages/blob/bfc4b63667c7e3ef683a7d6491c26f13c7e0d831/tenMinutePhysics/16-GPUCloth.py#L347-L395) steps a fixed `1/60 s` frame across `30` substeps ([`numSubsteps`](https://github.com/matthias-research/pages/blob/bfc4b63667c7e3ef683a7d6491c26f13c7e0d831/tenMinutePhysics/16-GPUCloth.py#L34-L64), $h = 1/1800\text{ s}$). [`integrate`](https://github.com/matthias-research/pages/blob/bfc4b63667c7e3ef683a7d6491c26f13c7e0d831/tenMinutePhysics/16-GPUCloth.py#L258-L292) snapshots `x → xPrev` for every particle, advances positive-inverse-mass vertices via semi-implicit Euler ($v \mathrel{+}= h g$, $x \mathrel{+}= h v$), then resolves sphere contact ($R + 0.001$) and floor contact ($y < 0.001$) in order by blending `99%` predicted position with `1%` `xPrev` (simple positional damping, not Coulomb friction) before projecting onto the collider surface.
- **Five-Range Graph-Colored Constraint Layout:** [`passIndependent`](https://github.com/matthias-research/pages/blob/bfc4b63667c7e3ef683a7d6491c26f13c7e0d831/tenMinutePhysics/16-GPUCloth.py#L128-L160), [`distConstIds`](https://github.com/matthias-research/pages/blob/bfc4b63667c7e3ef683a7d6491c26f13c7e0d831/tenMinutePhysics/16-GPUCloth.py#L162-L192), and [`computeRestLengths`](https://github.com/matthias-research/pages/blob/bfc4b63667c7e3ef683a7d6491c26f13c7e0d831/tenMinutePhysics/16-GPUCloth.py#L70-L120) partition all distance constraints into five contiguous index ranges:
  1. Even-start vertical stretch edges (disjoint endpoints).
  2. Odd-start vertical stretch edges (disjoint endpoints).
  3. Even-start horizontal stretch edges (disjoint endpoints).
  4. Odd-start horizontal stretch edges (disjoint endpoints).
  5. Combined diagonal shear + 2-hop bending edges (overlapping endpoints).
- **Hybrid Gauss-Seidel vs. Full Jacobi Solver:** [`solveDistanceConstraints`](https://github.com/matthias-research/pages/blob/bfc4b63667c7e3ef683a7d6491c26f13c7e0d831/tenMinutePhysics/16-GPUCloth.py#L295-L344) computes $q = \frac{x_1 - x_0}{|x_1 - x_0|} \cdot \frac{|x_1 - x_0| - L_0}{w_0 + w_1}$ and endpoint shifts $+w_0 q$, $-w_1 q$ (pure PBD projection—no XPBD compliance or persistent Lagrange multiplier). In **hybrid mode** (default, toggleable via [`handleKeyDown`](https://github.com/matthias-research/pages/blob/bfc4b63667c7e3ef683a7d6491c26f13c7e0d831/tenMinutePhysics/16-GPUCloth.py#L770-L784)), ranges 1–4 write directly to positions sequentially with barriers between passes, while range 5 atomically accumulates into a cleared scratch buffer and applies `0.2 × sum` per vertex. **Full Jacobi mode** accumulates all five ranges simultaneously before applying `0.2 × sum`. Every substep finishes by reconstructing velocities $v = (x - x_{\text{prev}}) / h$.
- **Mesh Topology & Normal Rebuild:** [`triIds`](https://github.com/matthias-research/pages/blob/bfc4b63667c7e3ef683a7d6491c26f13c7e0d831/tenMinutePhysics/16-GPUCloth.py#L194-L217), [`updateMesh`](https://github.com/matthias-research/pages/blob/bfc4b63667c7e3ef683a7d6491c26f13c7e0d831/tenMinutePhysics/16-GPUCloth.py#L228-L254), and [`timerCallback`](https://github.com/matthias-research/pages/blob/bfc4b63667c7e3ef683a7d6491c26f13c7e0d831/tenMinutePhysics/16-GPUCloth.py#L794-L816) keep rendering triangle indices separate from constraint buffers and recompute smooth vertex normals after simulation.

## Integration & Implementation Playbook

To port this solver cleanly into a WebGPU/WGSL compute pipeline for Three.js or a native engine:

1. **Enforce Even Cell Dimensions & Pinned Masks:** Round odd `Nx`/`Ny` grid counts up by one so the four alternating stretch passes pair cleanly. Store per-particle world-space `pos`, `prevPos`, `restPos`, `vel`, `scratch`, and `invMass` (`invMass == 0` pins a particle unconditionally, even inside colliders).
2. **Keep Positions GPU-Resident:** Upstream copies vertex buffers back to the CPU to compute normals for legacy OpenGL. In WebGPU/Three.js, bind the simulated position storage buffer directly as a vertex buffer and run a lightweight normal-recompute compute pass on GPU—zero CPU readbacks per frame.
3. **Handle Missing Float Atomics in WebGPU:** Standard WGSL lacks native `atomicAdd` on `f32`. For range 5 (Jacobi accumulation), either write two per-constraint delta records and run a deterministic per-vertex gather pass (using prebuilt adjacency slices), or use CAS-loop float atomics / fixed-point `atomicAdd<i32>` scaling.
4. **Add Degeneracy Guards:** Upstream omits guards for zero-length segments or a particle landing dead-center in the sphere. In your port, skip distance projection when $|x_1 - x_0| < \varepsilon$, fall back to world `+Y` for degenerate sphere normals, and reject $h \le 0$.
5. **Respect Pass Barriers:** Complete prediction before constraints, finish each direct-write stretch range before launching the next, clear scratch before Jacobi accumulation, and finish applying shifts before computing $(x - x_{\text{prev}})/h$.

## Performance Budget, Trade-offs & Verification

- **Memory & Dispatch Count:** At the default `500×500` grid (**251,001 vertices**, **1,500,998 constraints** with 999,998 in range 5), tightly packed `vec3f` particle arrays + `invMass` + 12-byte constraint records consume **~34.1 MB** of VRAM before mesh indices. Hybrid mode issues 8 compute dispatches + 1 buffer clear per substep; full Jacobi issues 4 dispatches + 1 clear, trading slower stretch convergence for fewer barriers.
- **Common Pitfalls:**
  - *Non-deterministic tearing or jitter in direct passes:* Almost always a missing storage barrier or an endpoint appearing twice inside ranges 1–4. Assert vertex uniqueness per direct range at init.
  - *Post-constraint collider penetration:* Contacts run only during prediction, not after distance projection—increase substep count or add a final post-solve contact clamp if tight character skin contact is required.
  - *Jacobi oscillation:* Because `0.2` scales the raw correction sum (not divided by incident constraint valence), meshes with high vertex valence can overshoot unless the relaxation factor is reduced.
- **Verification Harness:**
  - *Isolated pair fixture:* Two particles at `(0,3,0)` and `(2,3,0)`, `vel=0`, `w0=1, w1=3`, `L0=1`, `h=0.5`, `g=(0,-2,0)`, sphere out of range. Direct pass must yield `x = (0.25, 1.25)` and `v = ((0.5,-1,0), (-1.5,-1,0))`; Jacobi pass must yield `x = (0.05, 1.85)` and `v = ((0.1,-1,0), (-0.3,-1,0))` within `1e-6`.
  - *Edge-case assertions:* Zero both inverse masses (unchanged positions, zero velocity); test floor contact with `h=1, g=0, prev=(0,1,0), v=(1,-2,0)` → `(0.99, 0.001, 0)`; verify 3 equal-mass points at `x=0,2,4` (`L0=1`) yield `x=0.1, 2, 3.9` after one Jacobi pass even with dirty pre-clear scratch; confirm a `2×2`-cell grid yields pass counts `[3, 3, 3, 3, 14]` with disjoint endpoints in the first four.

## Source & Licensing

- **Repository:** [https://github.com/matthias-research/pages](https://github.com/matthias-research/pages)
- **License:** Not explicitly specified in repository metadata. Verify the upstream repository and file-level notices in `matthias-research/pages` before directly copying or redistributing source code in commercial or open-source games.
