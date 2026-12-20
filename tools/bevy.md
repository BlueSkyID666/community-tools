---
title: Bevy Engine
tagline: Data-driven Rust & WebGPU game engine with reference implementations for Hillaire atmosphere, Hi-Z culling, virtual geometry, ReSTIR GI, and ECS scheduling.
kind: library
category: rendering-lighting
platforms:
  - rust
  - webgpu
tags:
  - rust
  - webgpu
  - rendering
  - ecs
  - restir
  - meshlets
  - atmosphere
  - culling
license: Apache-2.0
repo_url: https://github.com/bevyengine/bevy
demo_url: ""
image_url: https://repository-images.githubusercontent.com/234798675/18016580-dab2-11ea-9864-452f7149499c
install_cmd: cargo add bevy
author:
  github: bevyengine
  name: Bevy Engine
  url: https://github.com/bevyengine
agent_prompt: |
  Study `bevyengine/bevy` before modifying the user's project.
  1. Read the repository README and verify the Apache-2.0 (dual MIT/Apache-2.0 upstream) license terms.
  2. Ask the user whether they are integrating Bevy directly into a Rust/WebGPU project or porting one of its six core subsystems into a custom/Three.js/WebGPU engine:
     - Atmospheric scattering LUTs (`crates/bevy_pbr/src/atmosphere/*.wesl`)
     - Two-phase GPU Hi-Z occlusion culling (`crates/bevy_pbr/src/render/mesh_preprocess.wesl`, `occlusion_culling.wesl`, `build_indirect_params.wesl`, `gpu_preprocess.rs`)
     - Access-aware ECS dependency scheduler (`crates/bevy_ecs/src/schedule/schedule.rs`, `auto_insert_apply_deferred.rs`, `query/access.rs`)
     - Fixed-timestep accumulator loop (`crates/bevy_time/src/fixed.rs`)
     - Border-locked meshlet virtual geometry & visibility buffer (`crates/bevy_pbr/src/meshlet/from_mesh.rs`, `cull_clusters.wesl`, `visibility_buffer_*.wesl`)
     - ReSTIR lighting with world-space radiance cache (`crates/bevy_solari/src/realtime/*.wesl`)
  3. Confirm before adding dependencies or overwriting files.
  4. When porting, preserve exact coordinate conventions (kilometers for planetary shells, reversed-Z NDC for Hi-Z and visibility buffers, nanosecond integer arithmetic for fixed timesteps, and 64-bit packed depth/ID visibility words).
  5. Write and run targeted unit or headless GPU tests matching the numeric fixtures for whichever subsystem is implemented.
verify_note: Reviewed bevyengine/bevy WESL shaders and Rust engine modules across bevy_pbr, bevy_solari, bevy_ecs, and bevy_time.
capabilities:
  - lighting-post-processing
  - global-illumination
  - dynamic-sky
  - atmospheric-scattering
  - ocean-water
  - fluid-simulation
  - procedural-terrain
  - hydraulic-erosion
search_terms:
  - photorealistic lighting
  - real-time rendering
  - photorealistic sky
  - atmospheric scattering
  - realistic water
  - ocean waves
  - procedural terrain
  - erosion landscape
  - global illumination
  - procedural cities
technology:
  - Rust
  - WebGPU
  - WGSL
threejs_integration: reference
related:
  - three-js
  - godot-voxel
  - lygia
  - threejs-conference
---

> Open-source project by **[bevyengine](https://github.com/bevyengine)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

**Bevy** is a modular, open-source Rust game engine built around an ergonomic Entity Component System (ECS) and a modern `wgpu` / WebGPU shader pipeline written in WESL/WGSL. Even if you are shipping a browser game in Three.js or a bespoke WebGPU renderer, Bevy's codebase doubles as one of the clearest public references for production-grade real-time graphics and engine architecture.

For Directed Games creators and coding agents, six subsystems in Bevy stand out as directly portable blueprints: **Hillaire atmospheric scattering** (relevant to **Directed Desert**, **Directed Ocean**, and **Directed Lighting**), **two-phase GPU Hi-Z culling**, **access-aware ECS scheduling**, **nanosecond fixed-timestep loops**, **border-locked meshlet virtual geometry**, and **ReSTIR global illumination with a world-space radiance cache**.

## Technical Architecture & Key Source Files

### 1. Hillaire Atmospheric Scattering LUTs
Precomputes planetary light attenuation and multiple scattering in spherical shells, caching per-view sky radiance and froxel aerial haze in compact RGBA16F lookup tables:
- [`ray_optical_depth` in `transmittance_lut.wesl`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_pbr/src/atmosphere/transmittance_lut.wesl#L12-L51): Integrates extinction (`absorption + scattering`) along midpoint-shifted ray segments over `(radius, zenith cosine)` and emits `exp(-optical_depth)`.
- [`s2_sequence`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_pbr/src/atmosphere/multiscattering_lut.wesl#L16-L53), [`psi_ms`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_pbr/src/atmosphere/multiscattering_lut.wesl#L55-L77), and [`sample_multiscattering_dir`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_pbr/src/atmosphere/multiscattering_lut.wesl#L84-L137): Reduces 64 quasirandom Fibonacci/R2 spherical directions per texel into isotropic multi-scatter factor `mean(l) / (1 - mean(f))`, including Lambertian ground bounce and throughput early-out below `0.001`.
- [`raymarch_atmosphere` in `sky_view_lut.wesl`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_pbr/src/atmosphere/sky_view_lut.wesl#L18-L40), [`log_inscattering` in `aerial_view_lut.wesl`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_pbr/src/atmosphere/aerial_view_lut.wesl#L12-L63), and [`mean_transmittance` in `render_sky.wesl`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_pbr/src/atmosphere/render_sky.wesl#L32-L81): Caches 2D sky radiance and log-encoded 3D aerial perspective slices (`log(max(radiance, 1e-6))`), then composites over opaque depth using dual-source RGB transmittance or scalar mean fallback.

### 2. Two-Phase GPU Hi-Z Occlusion Culling
Eliminates wasted geometry work on GPU-driven scenes by separating early occluders (tested against previous-frame depth) from deferred candidates (retested against fresh current-frame depth):
- [`LatePreprocessWorkItemIndirectParameters`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_pbr/src/render/mesh_preprocess.wesl#L34-L83), [`view_frustum_intersects_obb`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_pbr/src/render/mesh_preprocess.wesl#L128-L178), [`max_depth_view`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_pbr/src/render/mesh_preprocess.wesl#L257-L316), and [`output_work_item_index`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_pbr/src/render/mesh_preprocess.wesl#L318-L349): 64-lane compute preprocessing that runs 5-plane OBB frustum and `[min, max)` distance gates, projects 8 bounding corners into screen UV/reversed-Z depth, and atomically queues deferred work items while incrementing the late indirect dispatch X count every 64 entries.
- [`get_occluder_depth` in `occlusion_culling.wesl`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_pbr/src/render/occlusion_culling.wesl#L3-L31), [`indirect_parameters_index` in `build_indirect_params.wesl`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_pbr/src/render/build_indirect_params.wesl#L71-L130), and [`early_downsample_depth` in `gpu_preprocess.rs`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_pbr/src/render/gpu_preprocess.rs#L551-L577): Selects mip `ceil(log2(max_dim))`, loads 4 integer texels, takes their minimum (farthest reversed-Z occluder), and packs contiguous batch ranges `[B, B+E)` early, `[B+E, B+E+L)` late, and `[B, B+E+L)` main.

### 3. Access-Aware ECS Dependency Scheduling
Compiles system ordering constraints, component/resource access masks, and deferred structural mutations into a conflict-free parallel execution DAG:
- [`ScheduleBuilt` in `schedule.rs`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_ecs/src/schedule/schedule.rs#L637-L674) and [`get_conflicting_systems` in `node.rs`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_ecs/src/schedule/node.rs#L590-L639): Separates execution order from data-race safety and flags unordered read/write or exclusive conflicts as diagnostics.
- [`is_compatible` in `system/access.rs`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_ecs/src/system/access.rs#L123-L134), [`FilteredAccess`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_ecs/src/query/access.rs#L565-L592), [`is_ruled_out_by`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_ecs/src/query/access.rs#L768-L796), and [`IS_RESOURCE`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_ecs/src/query/access.rs#L1062-L1096): Performs fast aggregate bitset overlap tests, falling back to pairwise DNF filter disjointness (`With(X)` vs. `Without(X)`) for components while keeping singleton resources strictly isolated.
- [`get_sync_point`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_ecs/src/schedule/auto_insert_apply_deferred.rs#L36-L80) and [`target_distance` in `auto_insert_apply_deferred.rs`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_ecs/src/schedule/auto_insert_apply_deferred.rs#L180-L217): Two-pass topological rewrite that tracks synchronization distance and bubbles deferred-command demand across `ignore_deferred` edges to insert or reuse shared `ApplyDeferred` barriers.

### 4. Fixed-Timestep Accumulator Loop
Decouples physics and simulation ticks from variable rendering framerates without floating-point drift:
- [`DEFAULT_TIMESTEP`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_time/src/fixed.rs#L69-L109), [`set_timestep_hz`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_time/src/fixed.rs#L118-L176), [`expend`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_time/src/fixed.rs#L178-L237), and [`run_fixed_main_schedule` in `fixed.rs`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_time/src/fixed.rs#L239-L258): Accumulates virtual time at nanosecond resolution (default 64 Hz / 15,625 µs), drains whole steps while swapping the active generic clock to fixed time per tick, re-reads timestep dynamically between ticks, and exposes raw `overstep / timestep` for render interpolation.

### 5. Border-Locked Meshlet Virtual Geometry
Builds a crack-free hierarchical cluster DAG (Nanite-style) and rasterizes visible meshlets into a 64-bit visibility buffer:
- [`generate_position_remap`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_pbr/src/meshlet/from_mesh.rs#L71-L120), [`build_meshlets`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_pbr/src/meshlet/from_mesh.rs#L341-L393), [`lock_group_borders`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_pbr/src/meshlet/from_mesh.rs#L491-L524), [`simplify_with_attributes_and_locks`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_pbr/src/meshlet/from_mesh.rs#L526-L570), and [`verify_bvh` in `from_mesh.rs`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_pbr/src/meshlet/from_mesh.rs#L996-L1040): Welds position-only connectivity keys while preserving UV/normal splits, partitions 128-triangle/256-vertex meshlets into 8-cluster groups via METIS + meshopt, locks shared group boundary positions, and rejects simplifications retaining >60% of triangles.
- [`cull_clusters` in `cull_clusters.wesl`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_pbr/src/meshlet/cull_clusters.wesl#L27-L60), [`write_visibility_buffer_pixel` in `visibility_buffer_software_raster.wesl`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_pbr/src/meshlet/visibility_buffer_software_raster.wesl#L146-L181), [`fragment` in `visibility_buffer_hardware_raster.wesl`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_pbr/src/meshlet/visibility_buffer_hardware_raster.wesl#L28-L66), and [`resolve_vertex_output` in `visibility_buffer_resolve.wesl`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_pbr/src/meshlet/visibility_buffer_resolve.wesl#L102-L148): Routes clusters ≤64×64 px to 128-lane compute rasterization and larger/near-clipping clusters to hardware rasterization, atomically maximizing `(depth_bits << 32) | (slot << 7) | triangle_id` before perspective-correct resolve.

### 6. ReSTIR Lighting with World-Space Radiance Cache (`bevy_solari`)
Combines presampled light tiles, spatiotemporal reservoir resampling, and a hashed world-space diffuse cache for real-time global illumination:
- [`pack_resolved_light_sample` in `presample_light_tiles.wesl`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_solari/src/realtime/presample_light_tiles.wesl#L16-L75): Packs 128 tiles × 1,024 presampled lights into 32-byte entries using RGB9E5 log-radiance and octahedral normals.
- [`sample_light_ris`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_solari/src/realtime/initial_path.wesl#L295-L337) and [`reconnection_reusable` in `initial_path.wesl`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_solari/src/realtime/initial_path.wesl#L493-L521): Separates non-reusable local radiance from reusable first-hit (`x2`) reconnection candidates gated by roughness/metallic and solid-angle footprint.
- [`temporal`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_solari/src/realtime/restir.wesl#L16-L57), [`spatial_and_shade`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_solari/src/realtime/restir.wesl#L59-L88), [`jacobian`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_solari/src/realtime/restir.wesl#L135-L187), and [`merge_reservoirs` in `restir.wesl`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_solari/src/realtime/restir.wesl#L194-L253): Reprojects history via screen motion, merges up to 5 spatial disk candidates (30 px radius) with Jacobian clamping `[0.125, 8]` and cross-visibility checks.
- [`query_world_cache` in `world_cache_query.wesl`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_solari/src/realtime/world_cache_query.wesl#L11-L56) and [`update_world_cache` in `world_cache_update.wesl`](https://github.com/bevyengine/bevy/blob/68a10d402d5b0c3a16ca110e34e5dcd54a14f484/crates/bevy_solari/src/realtime/world_cache_update.wesl#L22-L77): Terminates eligible deep bounces (`t > sqrt(3) * cell_size`) into a distance-LOD quantized hash grid (16-slot linear probing) updated incrementally from an active-cell ring.

## Integration & Implementation Playbook

1. **Pick the exact unit and depth contract up front:** Use kilometers and planet-centered coordinates for atmospheric LUTs; reversed-Z infinite-far NDC (`clear = 0.0`, `d = near / -z_view`) for both Hi-Z occlusion and 64-bit visibility buffers; and exact integer nanoseconds for fixed-timestep accumulators.
2. **Start with minimal baseline sizes before scaling up:**
   - *Atmosphere:* `64×16` transmittance, `16×16` multi-scatter, `128×32` sky view, `32×18×16` aerial LUT (100 km range), 16 march steps, midpoint `0.5`.
   - *Hi-Z Culling:* `512×512` R32F pyramid (min-reduction over 2×2 footprints), keeping current-frame early depth separate from next-frame history depth, bypassing occlusion on near-plane intersections or invalid history.
   - *ReSTIR:* 128×1,024 light tiles (4 MiB payload), 2 bounces, 4 RIS draws, confidence cap 8, base cache cell 1.0 unit, LOD scale 16, active update budget 256 cells/frame.
3. **Wire explicit barriers between GPU phases:** Enforce memory visibility between early depth downsample → late cull → late prepass → main pass; between meshlet cluster cull → software/hardware raster → visibility resolve; and between light-tile presample → world-cache update → initial path → temporal → spatial merge.
4. **Keep ECS scheduling deterministic:** Lower `before`/`after` chains into strict and weak edges, run the two-pass deferred-barrier insertion before pruning weak edges, validate barriers for acyclicity, and drain queued commands in deterministic ascending system-ID order at every barrier.
5. **Interpolate visuals without mutating simulation state:** For fixed-timestep loops, snapshot `previous` and `current` transforms around each tick and render at `lerp(previous, current, overstep / timestep)` without clamping or mutating the clock's reported fraction.

## Performance Budget, Trade-offs & Verification

- **Memory & GPU footprints:**
  - *Atmosphere LUTs:* ~116 KiB across all four RGBA16F textures; ≤508k march samples on a full rebuild.
  - *Hi-Z Pyramid (512² R32F):* ~1.40 MiB per chain; at most `8(N+R)` corner projections and `4(N+R)` depth fetches across `N` candidates and `R` deferred items.
  - *Meshlet Visibility Buffer:* ~16.6 MiB at 1080p for a single-sample 64-bit target; 3,072 bytes of shared memory per 256-vertex compute workgroup.
  - *ReSTIR Tiles:* 4 MiB resolved tile buffer; up to 48 hash probe slots on jittered world-cache inserts plus up to 4 cross-visibility rays per pixel across temporal/spatial merges.
  - *Fixed Clock & ECS:* 32 bytes for four 64-bit nanosecond counters; `O(N(N+E))` reachability build (8 KiB bitmatrix at `N=256`).
- **Pitfalls to watch:** Missing `>=` bounds guards on rounded compute dispatches (atmosphere), mismatched previous-frame camera matrices causing false Hi-Z disappearance, altered boundary-edge multisets creating meshlet LOD cracks, Jacobian blow-ups causing ReSTIR fireflies, and float-based timestep checks causing tick drift.
- **Verification checks:**
  - *Atmosphere:* In a uniform medium (`L=4 km, D=2, N=1, k=ln 2, S=k`), assert aerial slices store `ln(1/2)` and `ln(7/8)` within `1e-6` in float32, and verify vacuum yields transmittance `1` and zero sky radiance.
  - *Hi-Z:* Inject an 8×8 pyramid with rectangle `(0.25, 0.25)→(0.50, 0.375)` (mip 1) and verify deferred queue counts across `0, 1, 64, 65` items produce exact indirect X counts `0, 1, 1, 2`.
  - *Meshlets:* Verify a pixel at depth `0.5`, slot `9`, triangle `3` packs to exact `0x3F00000000000483`, and assert clusters at `(64, 64)` route to compute while `(65, 64)` routes to hardware.
  - *ReSTIR:* Feed two unit-Jacobian reservoirs (`conf=1, W=1, targets=2, u=0.25, exposure=0.5, local=(1,0,0)`) and assert shaded output `(1.5, 1, 1, 1)`; sweep Jacobian bounds `0.125` and `8.0`.
  - *Fixed Timestep & ECS:* Feed `10 ms` then `25.15625 ms` into a 64 Hz clock and assert 2 ticks with exact final fraction `0.25`; test `A→B (ignore_deferred)→C (weak)` and confirm a single shared sync barrier makes A's deferred resource visible to C.

## Source & Licensing

- **Repository:** [bevyengine/bevy](https://github.com/bevyengine/bevy)
- **License:** Apache-2.0 (dual-licensed under MIT or Apache-2.0 upstream; check `LICENSE-APACHE` and `LICENSE-MIT` in the repository).
