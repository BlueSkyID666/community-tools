---
title: Proton Scatter
tagline: Procedural foliage and prop scattering with seeded Poisson-disk sampling, GPU compute relaxation, and batched instancing.
kind: library
category: worlds-terrain
platforms:
  - godot
tags:
- procedural-scatter
- poisson-disk
- foliage
- instancing
- glsl-compute
- terrain
- world-building
license: MIT
repo_url: https://github.com/HungryProton/scatter
demo_url: ""
image_url: https://user-images.githubusercontent.com/52043844/232775382-a9b1d1fe-44d3-4f3b-a1f8-73b7b38f1b5f.png
install_cmd: git clone https://github.com/HungryProton/scatter.git
author:
  github: HungryProton
  name: HungryProton
  url: https://github.com/HungryProton
agent_prompt: |
  You are helping integrate HungryProton/scatter (Godot) or port its Poisson-disk sampling and GPU relaxation modifier pipeline into a Three.js/WebGPU or native world-building tool.

  1. Read the upstream README and MIT license at https://github.com/HungryProton/scatter first.
  2. Inspect these core source files and symbols:
     - addons/proton_scatter/src/modifiers/create_inside_poisson.gd (`radius`, `_process_transforms`, `_get_starting_point`, `_is_valid`)
     - addons/proton_scatter/src/modifiers/relax.gd (`offset_step`, `_process_transforms`, `compute_closest`, `retval`)
     - addons/proton_scatter/src/modifiers/compute_shaders/compute_relax.glsl (`point_count`, `closest`)
     - addons/proton_scatter/src/stack/modifier_stack.gd (`start_update`)
     - addons/proton_scatter/src/scatter.gd (`global_seed`, `_update_multimeshes`, `transform_chunks`, `_on_transforms_ready`)
  3. Ask the user before adding dependencies or changing existing terrain/instancing code.
  4. IMPORTANT PORT HARDENING: Fix four known upstream quirks when porting—use proper x-fast strides (Nx in 2D; Nx, Nx*Ny in 3D) with multi-occupant cell buckets (since cell diagonal exceeds r in 3D at r/sqrt(2)), cap startup seed retries cleanly instead of an infinite OR loop, use an explicit no-neighbor sentinel instead of 99999/999999, and align CPU fallback relaxation to read a frozen position snapshot matching GPU semantics.
  5. Verify with a closed 4x2 planar box fixture (r=1, points (0.5,0,0.5) and (1.5,0,0.5)): assert squared-distance acceptance at exact r=1, 3-iteration snapshot relaxation (steps 0.01, 0.005, 0.0025 -> total 0.0175) placing points at (0.4825,0,0.5) and (1.5175,0,0.5), and 65-point GPU padding parity against CPU reference within 1e-6.
verify_note: Reviewed HungryProton/scatter Poisson-disk sampler, GLSL relaxation compute shader, and instanced modifier stack.
capabilities:
  - procedural-terrain
  - worlds-terrain
  - weather-precipitation
  - wind-simulation
  - hydraulic-erosion
  - foliage-vegetation
  - procedural-cities
  - living-cities
search_terms:
  - open world terrain
  - procedural environments
  - realistic weather
  - dynamic weather
  - procedural terrain
  - erosion landscape
  - realistic vegetation
  - procedural foliage
  - procedural cities
  - urban environments
technology:
  - Godot
  - GLSL
threejs_integration: reference
related:
  - fantasy-map-generator
  - mapgen4
  - solar-system
  - tiled
---

> Open-source project by **[HungryProton](https://github.com/HungryProton)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Scattering thousands of rocks, desert shrubs, trees, or architectural props across a game world quickly looks artificial with uniform random noise (clumping and overlapping) and becomes painful to hand-place. **Proton Scatter** is an MIT-licensed procedural placement pipeline that generates minimum-distance transforms via **seeded Bridson-style Poisson-disk sampling**, optionally refines spacing through an **iterative GPU compute relaxation pass**, and feeds chunked transform batches straight into GPU instancing.

For environment pipelines like **Directed Desert** or Three.js/WebGPU terrain tools (`InstancedMesh` / WebGPU indirect instancing), Proton Scatter provides a clean, modifier-stack blueprint for turning arbitrary domain volumes into natural, non-overlapping prop distributions.

## Technical Architecture & Key Source Files

Proton Scatter chains composable modifiers over a single working transform list inside `addons/proton_scatter/src/`:

- **Seeded Poisson-Disk Generator:** [`create_inside_poisson.gd`](https://github.com/HungryProton/scatter/blob/7198cc00078ebde61307578137c3f35223c6e438/addons/proton_scatter/src/modifiers/create_inside_poisson.gd#L74-L117) (`_process_transforms`, [`radius`](https://github.com/HungryProton/scatter/blob/7198cc00078ebde61307578137c3f35223c6e438/addons/proton_scatter/src/modifiers/create_inside_poisson.gd#L15-L45), [`_get_starting_point`](https://github.com/HungryProton/scatter/blob/7198cc00078ebde61307578137c3f35223c6e438/addons/proton_scatter/src/modifiers/create_inside_poisson.gd#L118-L172)) seeds an active list from the local bounds center (without emitting that initial anchor). Each round picks a random active center and draws up to 15 candidates (default) at uniform radial distance in $[r, 2r]$ along a random XZ circle (height-restricted mode) or uniform sphere (volume mode). [`_is_valid`](https://github.com/HungryProton/scatter/blob/7198cc00078ebde61307578137c3f35223c6e438/addons/proton_scatter/src/modifiers/create_inside_poisson.gd#L175-L230) tests domain membership and scans a $\pm 2$-cell spatial hash grid (cell size $r / \sqrt{2}$) to reject any neighbor closer than $r^2$, retiring exhausted centers and shuffling final outputs with the global seed.
- **GPU Compute & CPU Fallback Relaxation:** [`relax.gd`](https://github.com/HungryProton/scatter/blob/7198cc00078ebde61307578137c3f35223c6e438/addons/proton_scatter/src/modifiers/relax.gd#L60-L117) (`_process_transforms`, [`offset_step`](https://github.com/HungryProton/scatter/blob/7198cc00078ebde61307578137c3f35223c6e438/addons/proton_scatter/src/modifiers/relax.gd#L8-L21), [`compute_closest`](https://github.com/HungryProton/scatter/blob/7198cc00078ebde61307578137c3f35223c6e438/addons/proton_scatter/src/modifiers/relax.gd#L122-L161)) runs 3 decaying repulsion steps by default (`step_k = 0.01 * 0.5^k`). On GPU, [`compute_relax.glsl`](https://github.com/HungryProton/scatter/blob/7198cc00078ebde61307578137c3f35223c6e438/addons/proton_scatter/src/modifiers/compute_shaders/compute_relax.glsl#L5-L35) (`point_count`, [`closest`](https://github.com/HungryProton/scatter/blob/7198cc00078ebde61307578137c3f35223c6e438/addons/proton_scatter/src/modifiers/compute_shaders/compute_relax.glsl#L37-L54)) dispatches $\lceil N / 64 \rceil$ workgroups (`8×8×1` threads) over a frozen `vec4` position snapshot (16 bytes/point), returning unit push directions away from each point's nearest neighbor via [`retval`](https://github.com/HungryProton/scatter/blob/7198cc00078ebde61307578137c3f35223c6e438/addons/proton_scatter/src/modifiers/relax.gd#L163-L193). When local compute is unavailable, the CPU fallback scans squared distances in place.
- **Modifier Stack & Chunked MultiMesh Instancing:** [`modifier_stack.gd`](https://github.com/HungryProton/scatter/blob/7198cc00078ebde61307578137c3f35223c6e438/addons/proton_scatter/src/stack/modifier_stack.gd#L20-L32) (`start_update`) executes modifiers sequentially against an immutable domain and [`global_seed`](https://github.com/HungryProton/scatter/blob/7198cc00078ebde61307578137c3f35223c6e438/addons/proton_scatter/src/scatter.gd#L26-L31). [`scatter.gd`](https://github.com/HungryProton/scatter/blob/7198cc00078ebde61307578137c3f35223c6e438/addons/proton_scatter/src/scatter.gd#L736-L767) (`_on_transforms_ready`, [`_update_multimeshes`](https://github.com/HungryProton/scatter/blob/7198cc00078ebde61307578137c3f35223c6e438/addons/proton_scatter/src/scatter.gd#L425-L451), [`transform_chunks`](https://github.com/HungryProton/scatter/blob/7198cc00078ebde61307578137c3f35223c6e438/addons/proton_scatter/src/scatter.gd#L491-L534)) publishes the finished list to chunked GPU instance buffers.

## Integration & Implementation Playbook

When porting this scatter pipeline to WebGPU/WGSL, Three.js, or a custom native engine:

1. **Enforce Placement-Local Contracts:** Treat `r` as a center-to-center spacing threshold in placement-local scene units (not mesh radius). Lock down whether your domain box includes exact upper faces, and map included upper-face coordinates cleanly into the last grid cell.
2. **Fix Upstream Grid & Startup Edge Cases in Your Port:**
   - Use standard x-fast grid strides (`Nx` in 2D; `Nx`, `Nx*Ny` in 3D) and linked multi-occupant cell buckets—upstream's single-slot stride choices can alias rectangular domains and under-store 3D cells where cell diagonal exceeds $r$ at $r / \sqrt{2}$.
   - Bound initial seed search with a clean `&&` retry cap so empty/unreachable domains return an empty list instead of looping forever.
3. **Align GPU & CPU Relaxation Semantics:** Read from a frozen position snapshot on *both* GPU and CPU paths with ascending-index tie-breaking and a real "no neighbor found" flag (instead of hard-coded `99999` / `999999` sentinels). Skip relaxation when $N < 2$, and note that in height-restricted mode, nearest neighbor selection happens in full 3D before projecting displacement onto XZ.
4. **Guard Containment Post-Relaxation:** Because relaxation edits origins without re-checking domain bounds or minimum separation $r$, validate the relaxed array (or skip relaxation) whenever hard boundary containment is mandatory.
5. **Feed Directly Into GPU Instancing:** Bind storage buffers (`vec4` input, `vec4` output, `int32` real count) in WebGPU compute shaders, keeping transforms GPU-resident when rendering with `InstancedMesh` or indirect draw buffers.

## Performance Budget, Trade-offs & Verification

- **Sampling & Relaxation Scaling:** Accepting $A$ points at attempt budget $k$ executes at most $k(2A + 1)$ candidate tests, each probing up to 25 cells (2D) or 125 cells (3D). A linked grid needs ~$4(C + A)$ bytes for $C$ cells. Relaxation is brute-force $O(N^2)$ per iteration—**2,997,000** comparisons for 1,000 points over 3 iterations—and allocates $32P + 4$ bytes of GPU buffer storage ($P = 64 \lceil N / 64 \rceil$). For $N \gg 4{,}000$, replace brute-force relaxation with spatial-grid neighbor lookups.
- **Common Pitfalls:**
  - *Holes or clumping on non-square boxes:* Audit 2D/3D grid indexing strides and multi-occupant bucket storage.
  - *Missed disconnected islands:* A single startup seed only floods connected regions reachable within $2r$; seed multiple anchors for disjoint biome masks.
  - *Asymmetric CPU vs. GPU drift:* In-place CPU updates shift earlier points before later points scan them; snapshot reads eliminate backend divergence.
- **Verification Harness:**
  - *Exact planar relaxation fixture:* Closed bounds `X=[0,4], Z=[0,2], Y=0`, `r=1` (`6×3` grid). Place `(0.5,0,0.5)` and propose `(1.5,0,0.5)`: verify squared distance `1.0` passes. Run 3 snapshot relaxation steps (`0.01 + 0.005 + 0.0025 = 0.0175`) and assert final positions `(0.4825,0,0.5)` and `(1.5175,0,0.5)` within `1e-6`.
  - *Regression checks:* Reject a candidate at distance `0.75`; test exact upper-face coordinates; test an always-false domain predicate (must exit empty); test 65 collinear points spaced by 2 to verify GPU workgroup padding matches CPU snapshot within `1e-6`; test 1 step of `0.25` on `[0, 2, 4]` to distinguish snapshot `[-0.25, 2.25, 4.25]` from in-place `[-0.25, 1.75, 4.25]`.

## Source & Licensing

- **Repository:** [https://github.com/HungryProton/scatter](https://github.com/HungryProton/scatter)
- **License:** MIT — permissive for indie and commercial games, Godot addons, and WebGPU/Three.js ports.
