---
title: Godot Engine (Core Subsystems)
tagline: MIT-licensed 3D engine reference for stitched navmesh funneling, GPU path-traced lightmaps, and shape-cast spring-arm cameras.
kind: library
category: gameplay-physics
platforms:
  - godot
  - cpp
tags:
- godot
- navmesh
- lightmapping
- path-tracing
- third-person-camera
- glsl
- cpp
license: MIT
repo_url: https://github.com/godotengine/godot
demo_url: ""
image_url: https://raw.githubusercontent.com/godotengine/godot-design/master/screenshots/editor_tps_demo_1920x1080.jpg
install_cmd: git clone https://github.com/godotengine/godot.git
author:
  github: godotengine
  name: Godot Engine
  url: https://github.com/godotengine
agent_prompt: |
  You are helping extract or port one or more of three core 3D subsystems from godotengine/godot into this game project: (1) stitched navmesh navigation with 3D funneling, (2) GPU path-traced UV lightmapping, or (3) shape-cast third-person spring-arm camera collision.

  1. Read the upstream README and MIT license at https://github.com/godotengine/godot first.
  2. Inspect the relevant source files for the subsystem requested by the user:
     - Navmesh: modules/navigation_3d/nav_map_3d.cpp (`merge_rasterizer_cell_scale`, `query_path`, `iteration_is_free`), modules/navigation_3d/3d/nav_map_builder_3d.cpp (`get_point_key`, `EdgeConnectionPair`, `projected_p1_ratio`), modules/navigation_3d/3d/nav_mesh_queries_3d.cpp (`_query_task_find_start_end_positions`, `poly_enter_cost`, `THREE_POINTS_CROSS_PRODUCT`, `_query_task_clip_path`)
     - Lightmapper: modules/lightmapper_rd/lightmapper_rd.cpp (`atlas_offsets`, `triangle_box_overlap`, `cluster_aabb`, `grid_texture`, `p_bounces`, `_pack_l1`, `_dilate`, `uv_offsets`), modules/lightmapper_rd/lm_raster.glsl (`FLAT_THRESHOLD`, `smooth_position`), modules/lightmapper_rd/lm_compute.glsl (`unocclude_mask`, `ray_hits_triangle`, `light_for_bounces`, `HALF_PATCH_WINDOW`), modules/lightmapper_rd/lm_blendseams.glsl (`src_uv`)
     - Spring Arm: scene/3d/physics/spring_arm_3d.h (`current_spring_length`), scene/3d/physics/spring_arm_3d.cpp (`excluded_objects`, `get_pyramid_shape_rid`, `intersect_ray`, `child_transform`)
  3. Ask the user which subsystem(s) to target before creating files or adding dependencies.
  4. Preserve unit/coordinate contracts and fix known edge cases when porting (e.g., use infinity for stationary DDA axes and explicit cluster lengths in lightmap grid traversal; clamp ray margin or guard zero-length spring arms intentionally).
  5. Verify each ported subsystem against its quantitative fixture: two-rectangle 0.125-margin navmesh stitch (length 1.5), 16-ray one-bounce lightmap accumulation yielding RGB (2,2,2), and z=5 plane spring-arm sweep (safe fraction 0.4375 -> 1.75 m vs. ray hit 1.99 m).
verify_note: Reviewed godotengine/godot navigation_3d, lightmapper_rd, and spring_arm_3d C++ and GLSL implementations.
capabilities:
  - gameplay-physics
  - environmental-interaction
  - global-illumination
  - ray-tracing
  - reflections
  - procedural-cities
  - living-cities
  - crowd-npcs
search_terms:
  - game physics
  - gameplay systems
  - global illumination
  - photorealistic lighting
  - procedural cities
  - urban environments
  - ambient NPCs
  - crowd simulation
  - godot
  - navmesh
technology:
  - Godot
  - C++
  - GLSL
threejs_integration: reference
related:
  - rtxpt
  - behaviortree-cpp
  - goap
  - godot-steering-ai-framework
---

> Open-source project by **[godotengine](https://github.com/godotengine)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Beyond being a complete open-source game engine, **Godot's** modular C++ and GLSL codebase is a goldmine of clean, permissive MIT-licensed reference implementations for core 3D game systems. Three self-contained subsystems stand out for builders and AI coding agents creating browser WebGPU/Three.js games or custom native engines:

1. **Stitched Region Navmesh Navigation (`modules/navigation_3d`)** — multi-region dynamic stitching, portal-aware A\*, and 3D corridor funneling without needing a monolithic world rebake.
2. **GPU Path-Traced Lightmap Baker (`modules/lightmapper_rd`)** — directly applicable to **Directed Lighting** workflows: UV-atlas rasterization, clustered 128³ DDA ray traversal, multi-bounce compute path tracing, patch denoising, and seam blending.
3. **Shape-Cast Third-Person Camera Spring Arm (`scene/3d/physics/spring_arm_3d`)** — volume-swept camera collision avoidance that prevents near-plane corner clipping.

## Technical Architecture & Key Source Files

### 1. Stitched Region Navmesh Navigation & 3D Funneling

Godot stitches independently baked convex polygon regions into a double-buffered map iteration so streaming chunks or moving platforms update without stalling active path queries:

- **Exact & Margin Edge Stitching:** [`nav_map_builder_3d.cpp`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/navigation_3d/3d/nav_map_builder_3d.cpp#L41-L74) quantizes boundary vertices with `get_point_key` against cell dimensions scaled by [`merge_rasterizer_cell_scale`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/navigation_3d/nav_map_3d.cpp#L79-L104) (clamped $\le 0.1$). Matching pairs in [`EdgeConnectionPair`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/navigation_3d/3d/nav_map_builder_3d.cpp#L103-L153) form reciprocal portal arcs (buckets with $>2$ edges are ignored). Remaining singletons from distinct owners with [`use_edge_connections`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/navigation_3d/3d/nav_map_builder_3d.cpp#L155-L188) enabled undergo an ordered nearby pass ([`projected_p1_ratio`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/navigation_3d/3d/nav_map_builder_3d.cpp#L210-L268)) that projects facing segments, rejects squared 3D separations above $\text{margin}^2$, and averages surviving samples into directed portals.
- **Lock-Free Iteration Publication:** [`nav_map_3d.cpp`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/navigation_3d/nav_map_3d.cpp#L338-L389) (`iteration_is_free`, [`NavMapIterationRead3D`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/navigation_3d/nav_map_3d.cpp#L59-L69), [`query_path`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/navigation_3d/nav_map_3d.cpp#L147-L182)) builds into whichever of two slots has zero active readers, while [`path_query_slots_mutex`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/navigation_3d/3d/nav_map_builder_3d.cpp#L395-L430) allocates exclusive scratch per query.
- **Portal-Aware A\* & Reverse 3D Funnel:** [`nav_mesh_queries_3d.cpp`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/navigation_3d/3d/nav_mesh_queries_3d.cpp#L237-L277) snaps start and goal to closest eligible triangle fans (`_query_task_find_start_end_positions`, [`_query_task_is_connection_owner_usable`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/navigation_3d/3d/nav_mesh_queries_3d.cpp#L1281-L1307)), projects entries onto each full portal segment during relaxation ([`new_traveled_distance`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/navigation_3d/3d/nav_mesh_queries_3d.cpp#L279-L317), [`poly_enter_cost`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/navigation_3d/3d/nav_mesh_queries_3d.cpp#L425-L481), [`reachable_end`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/navigation_3d/3d/nav_mesh_queries_3d.cpp#L376-L424)), and unwinds the corridor from goal to start using signed 3D cross-product funneling ([`THREE_POINTS_CROSS_PRODUCT`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/navigation_3d/3d/nav_mesh_queries_3d.cpp#L776-L828), [`_query_task_clip_path`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/navigation_3d/3d/nav_mesh_queries_3d.cpp#L1246-L1279), [`path_reverse`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/navigation_3d/3d/nav_mesh_queries_3d.cpp#L540-L580)).

### 2. GPU Path-Traced Lightmap Baker (`lightmapper_rd`)

Godot's Vulkan/RD lightmapper bakes global illumination in compute shaders without requiring hardware ray-tracing extensions—making it an ideal blueprint for WebGPU lightmap bakers:

- **Atlas Packing & Smooth-Normal UV Rasterization:** [`lightmapper_rd.cpp`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/lightmapper_rd/lightmapper_rd.cpp#L344-L382) (`atlas_offsets`, [`blit_rect`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/lightmapper_rd/lightmapper_rd.cpp#L414-L433)) packs padded material charts into layered slices. [`lm_raster.glsl`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/lightmapper_rd/lm_raster.glsl#L29-L62) (`FLAT_THRESHOLD`, [`smooth_position`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/lightmapper_rd/lm_raster.glsl#L96-L148)) rasterizes world positions and normals into UV space, projecting curved-surface samples outward when corner-normal dot products fall below `0.99`.
- **Clustered 128³ Grid & Compute Path Tracing:** The host sorts triangles by slice ([`triangles`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/lightmapper_rd/lightmapper_rd.cpp#L570-L596)), recursively subdivides padded scene bounds into a 128³ uniform grid ([`triangle_box_overlap`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/lightmapper_rd/lightmapper_rd.cpp#L208-L252), [`cluster_aabb`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/lightmapper_rd/lightmapper_rd.cpp#L254-L287), [`grid_texture`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/lightmapper_rd/lightmapper_rd.cpp#L731-L767)), and uploads bounding clusters. [`lm_compute.glsl`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/lightmapper_rd/lm_compute.glsl#L1045-L1090) first runs four tangent-plane unocclusion rays (`unocclude_mask`) to push embedded texels out of adjacent walls, then traces direct and multi-bounce cosine-hemisphere paths via 3D DDA ([`ray_hits_triangle`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/lightmapper_rd/lm_compute.glsl#L110-L168), [`light_for_bounces`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/lightmapper_rd/lm_compute.glsl#L908-L962), [`throughput`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/lightmapper_rd/lm_compute.glsl#L722-L772)) batched in ranges controlled by [`p_bounces`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/lightmapper_rd/lightmapper_rd.cpp#L1913-L1959) and [`ray_iterations`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/lightmapper_rd/lightmapper_rd.cpp#L1971-L2018).
- **Denoising, Dilation & Seam Blending:** Built-in 7×7 non-local patch denoising ([`HALF_PATCH_WINDOW`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/lightmapper_rd/lm_compute.glsl#L1212-L1246), [`patch_square_dist`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/lightmapper_rd/lm_compute.glsl#L1252-L1288)), optional directional L1 packing ([`_pack_l1`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/lightmapper_rd/lightmapper_rd.cpp#L2165-L2204)), 8-direction padding dilation ([`_dilate`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/lightmapper_rd/lightmapper_rd.cpp#L2222-L2254)), and paired seam rasterization ([`uv_offsets`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/lightmapper_rd/lightmapper_rd.cpp#L2336-L2389), [`lm_blendseams.glsl`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/lightmapper_rd/lm_blendseams.glsl#L44-L70)) eliminate chart border artifacts before readback ([`lightmap_textures`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/modules/lightmapper_rd/lightmapper_rd.cpp#L2409-L2449)).

### 3. Shape-Cast Third-Person Camera Spring Arm (`SpringArm3D`)

[`spring_arm_3d.h`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/scene/3d/physics/spring_arm_3d.h#L36-L44) and [`spring_arm_3d.cpp`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/scene/3d/physics/spring_arm_3d.cpp#L90-L136) resolve third-person camera obstructions on each physics tick by sweeping along transformed local `+Z` multiplied by [`spring_length`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/scene/3d/physics/spring_arm_3d.cpp#L74-L84):

- **Three-Tier Query Priority:** First tries an explicit convex/sphere shape at the arm's world transform; otherwise scans direct children in reverse for a camera's near-plane pyramid ([`get_pyramid_shape_rid`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/scene/3d/physics/spring_arm_3d.cpp#L138-L169)) swept from the pivot using the *camera's* world basis; if neither exists, falls back to a filtered [`intersect_ray`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/scene/3d/physics/spring_arm_3d.cpp#L170-L194) minus a configurable margin (default `0.01 m`).
- **Safe-Fraction Child Placement:** Shape sweeps commit only the `safe_fraction` to [`current_spring_length`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/scene/3d/physics/spring_arm_3d.h#L36-L44), then reposition every direct 3D child ([`child_transform`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/scene/3d/physics/spring_arm_3d.cpp#L196-L207)) to the resolved world endpoint while preserving each child's existing world orientation basis and respecting [`excluded_objects`](https://github.com/godotengine/godot/blob/f2547cfeeaad81e43a4537c58ee5b27f2eaa19d7/scene/3d/physics/spring_arm_3d.cpp#L90-L136) and the 32-bit collision mask.

## Integration & Implementation Playbook

1. **Porting Navmesh Stitching:** Keep all polygons in a shared map-space coordinate frame (e.g. Y-up, cell size/height `0.25`, scale `0.1`, margin `0.125`). Always run exact vertex-key stitching *before* nearby margin stitching, preserve full portal endpoints (never collapse portals to midpoints), and publish new graph iterations into an inactive double-buffer slot so live queries never observe partial adjacency.
2. **Porting GPU Lightmapping to WebGPU:** Start with an offline scalar RGB baseline: opaque diffuse surfaces, 1 bounce, 64 rays in batches of 16, cluster size 8, bias `0.001` scene units. Follow the pipeline order **Raster → Unocclude → Direct + Cache → Secondary Bounces → Denoise → Dilate → Seam Blend**, and harden two shader details: set stationary DDA axes' next-boundary time to `∞` (not `0`) and explicitly bound each cell's last partial cluster triangle count.
3. **Porting Spring-Arm Collision:** Run the arm update inside your fixed physics tick *after* character/camera-rig rotation. Require a rigid (unscaled) pivot basis and guard `L == 0` so division by zero cannot occur on ray hits; if your engine lacks a camera-pyramid primitive, build a 5-vertex convex hull from the camera origin and its four near-plane corners.

## Performance Budget, Trade-offs & Verification

- **Resource Costs:**
  - *Navmesh:* $O(E)$ exact-edge hashing plus $F^2$ ordered pair tests for $F$ singleton edges (250k checks at $F = 500$), and $O(P)$ scratch + $O(R \log P)$ heap work per path query across $P$ polygons.
  - *Lightmapper:* The 2-uint 128³ grid takes **16 MiB** plus $4R + 8C$ bytes for $R$ triangle references and $C$ occupied cells; indirect baking launches up to $P \times N \times B$ path segments across $P$ covered texels, $N$ rays, and $B$ bounces.
  - *Spring Arm:* Exactly 1 physics query and up to $2N$ direct-child checks per physics tick (60 queries/s at 60 Hz).
- **Key Pitfalls & Verification Fixtures:**
  - *Navmesh fixture:* Two Y=0 rectangles spanning `z=[0,1]` with A on `x=[0,1]` and B on `x=[1.125,2.125]` (`margin=0.125`). Query `(0.5,0,0.5) → (2,0,0.5)` and assert waypoints `(0.5,0,0.5), (1.0625,0,0.5), (2,0,0.5)` (length `1.5`, reversed symmetrically in reverse direction); drop margin to `0.124` and assert partial endpoint `(1,0,0.5)`.
  - *Lightmap fixture:* Receiver with direct RGB `(1,1,1)` and 16 one-bounce rays hitting albedo `(0.5,0.25,1)`, emission `(0,0,0)`, cached direct `(2,4,1)` across two 8-ray batches → assert exact RGB `(2,2,2)` (and `(1,1,1)` at 0 bounces). Cross-check DDA hits against brute force on axis-parallel and boundary rays within `1e-5`.
  - *Spring-arm fixture:* Rigid pivot at `(1,2,3) m`, `+Z`, `L=4 m`, `margin=0.01 m`, wall plane `z=5`. Explicit shape with `0.25 m` forward extent yields safe fraction `0.4375`, length `1.75 m`, endpoint `(1,2,4.75) m`; ray fallback hits at `2 m`, yielding `1.99 m` and `(1,2,4.99) m` with child bases unchanged.

## Source & Licensing

- **Repository:** [https://github.com/godotengine/godot](https://github.com/godotengine/godot)
- **License:** MIT — permissive for commercial and open-source games, engine forks, and standalone shader/C++ subsystem ports.
