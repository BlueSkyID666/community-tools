---
title: Godot Voxel
tagline: Production C++ voxel terrain module for Godot with crack-free Transvoxel LOD transition cells and clipbox/octree asynchronous world streaming.
kind: plugin
category: worlds-terrain
platforms:
  - godot
  - cpp
tags:
  - voxel
  - transvoxel
  - terrain
  - lod
  - streaming
  - godot
  - procgen
license: MIT
repo_url: https://github.com/Zylann/godot_voxel
demo_url: ""
image_url: https://raw.githubusercontent.com/Zylann/godot_voxel/master/doc/source/images/textured-terrain.jpg
install_cmd: git clone https://github.com/Zylann/godot_voxel.git
author:
  github: Zylann
  name: Marc Gilleron (Zylann)
  url: https://github.com/Zylann
verify_note: Reviewed Zylann/godot_voxel Transvoxel transition-cell meshing and clipbox/octree multi-LOD streaming architecture.
agent_prompt: |
  You are helping a game developer use Zylann/godot_voxel (https://github.com/Zylann/godot_voxel) in Godot or port its Transvoxel LOD stitching and clipbox/octree voxel streaming architecture into a custom C++/Rust/Three.js/WebGPU terrain engine.
  1. Read the repository README and MIT LICENSE before reusing or porting code.
  2. Inspect the key C++ source files:
     - Transvoxel regular & transition meshing: meshers/transvoxel/transvoxel.cpp (sign_f, get_border_offset, get_secondary_position, isolevel, case_code, corner_positions, vertex_border_mask, face_to_block, get_face_axes, transition_hint_mask, flip_triangles), meshers/transvoxel/voxel_mesher_transvoxel.cpp
     - Clipbox & octree LOD streaming: terrain/variable_lod/voxel_lod_terrain_update_clipbox_streaming.cpp, terrain/variable_lod/voxel_lod_terrain_update_octree_streaming.cpp, terrain/variable_lod/lod_octree.h, terrain/variable_lod/voxel_lod_terrain_update_task.cpp
  3. Ask whether the user wants to install the Godot C++ module/GDExtension directly or port the multi-LOD streaming scheduler and/or 2:1 transition-cell seam stitching into a WebGPU/Three.js or Rust engine.
  4. Ask before adding dependencies or modifying existing terrain/streaming files.
  5. Preserve key contracts: separate voxel data residency from mesh activation, keep padded sample grids (N + 3 per axis for gradients), enforce power-of-two chunk sizes M >= D with mathematical floor division on negative coordinates, apply 6-slab A-minus-B box deltas coarse-to-fine, only refine an active parent when all 8 siblings are loaded for that feature (visual/collision independently), and recompute transition seam masks on the finer side facing active coarser neighbors.
  6. Verify with the -Z Transvoxel fixture (h=1, (4,4,4), d = u - 0.5 -> case code 193, primary (0.5, 1, 0), secondary (0.5, 1, 0.25), offline strip area 0.5 across all 6 faces) and the clipbox streaming fixture (D=16, M=32, L=2, viewer (0,0,0) -> (64,0,0) yielding exactly 32 fine mesh and 400 fine data deltas per side, plus 8th-sibling refinement gating).
capabilities:
  - procedural-terrain
  - worlds-terrain
  - weather-precipitation
  - wind-simulation
  - ocean-water
  - fluid-simulation
  - hydraulic-erosion
  - lighting-post-processing
search_terms:
  - open world terrain
  - procedural environments
  - realistic weather
  - dynamic weather
  - realistic water
  - ocean waves
  - procedural terrain
  - erosion landscape
  - cinematic lighting
  - post-processing
technology:
  - Godot
  - C++
threejs_integration: reference
related:
  - mapgen4
  - lygia
  - manifold
  - fantasy-map-generator
---

> Open-source project by **[Zylann](https://github.com/Zylann)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Destructible caves, overhanging arches, floating islands, and planet-scale smooth terrain demand volumetric voxel fields—yet naive marching-cubes chunks crack horribly along 2:1 LOD boundaries and stutter whenever players cross chunk lines. **Godot Voxel** (`godot_voxel`) is Marc Gilleron's mature, MIT-licensed C++ voxel terrain system for Godot, pairing Eric Lengyel's **Transvoxel transition-cell meshing** with a dual-strategy (**clipbox** and **octree**) asynchronous **multi-LOD streaming scheduler**.

For Directed Games teams shipping open worlds in Godot—or porting volumetric terrain into **WebGPU / Three.js** or Rust engines—`godot_voxel` is a goldmine for two notoriously hard engineering problems: watertight 2:1 LOD seam stitching and hole-free asynchronous data/mesh streaming with independent visual and collision lifecycles.

## Technical Architecture & Key Source Files

The repository decouples per-chunk surface extraction (`meshers/transvoxel/`) from viewer-driven multi-LOD residency and seam-mask scheduling (`terrain/variable_lod/`).

### Transvoxel Regular & Transition-Cell Meshing

Instead of leaving T-junction gaps where a fine chunk meets a `2×` coarser neighbor, Transvoxel inserts a thin transition strip whose fine side matches the fine chunk's contour and whose coarse side matches the neighbor's coarse contour.

- **Regular & transition extraction** ([transvoxel.cpp#L1-L116](https://github.com/Zylann/godot_voxel/blob/5c13111d4589f0a2b0ea7fb07837776ab714230b/meshers/transvoxel/transvoxel.cpp#L1-L116), [transvoxel.cpp#L198-L595](https://github.com/Zylann/godot_voxel/blob/5c13111d4589f0a2b0ea7fb07837776ab714230b/meshers/transvoxel/transvoxel.cpp#L198-L595), [transvoxel.cpp#L610-L1086](https://github.com/Zylann/godot_voxel/blob/5c13111d4589f0a2b0ea7fb07837776ab714230b/meshers/transvoxel/transvoxel.cpp#L610-L1086)):
  - Classifies 8-corner regular cubes and `3 × 3` row-major transition faces (where coarse endpoints `9..12` alias fine corners `0, 2, 6, 8` in value, position, and central-difference gradient), reading case bits in `0, 1, 2, 5, 8, 7, 6, 3, 4` order with winding controlled by class bit 7 (`flip_triangles`).
  - Interpolates edge crossings via clamped weight `t = clamp(b / (b - a), m, 1 - m)` and blends central-difference normals (defaulting zero gradients to `+Y`).
  - Computes **secondary vertex positions** (`get_border_offset`, `get_secondary_position`) that slide fine-contour and adjacent regular vertices inward along the surface tangent (`Δ - n * (n · Δ)` over border band `W = 0.25 * h`) so transition cells open cleanly on the GPU via `vertex_border_mask` without shifting the coarse boundary.
- **Mesher orchestration & thread-local caches** ([voxel_mesher_transvoxel.cpp#L97-L508](https://github.com/Zylann/godot_voxel/blob/5c13111d4589f0a2b0ea7fb07837776ab714230b/meshers/transvoxel/voxel_mesher_transvoxel.cpp#L97-L508)): Builds regular surfaces first using `tls_cache`, exits early on uniform/empty blocks, records collision prefix lengths, and appends transition faces for all six directions (`-X, +X, -Y, +Y, -Z, +Z`) whenever LOD transitions are active.

### Clipbox & Octree Multi-LOD World Streaming

Streaming voxel data and rendering meshes live in separate coordinate maps so chunks never stall waiting for distant neighbors and visual vs. physics collision features activate independently.

- **Clipbox sliding-window streaming** ([voxel_lod_terrain_update_clipbox_streaming.cpp#L53-L1687](https://github.com/Zylann/godot_voxel/blob/5c13111d4589f0a2b0ea7fb07837776ab714230b/terrain/variable_lod/voxel_lod_terrain_update_clipbox_streaming.cpp#L53-L1687)): Builds fine-to-coarse half-open mesh boxes per viewer (`get_base_box_in_chunks`), rounds non-root bounds outward to even coordinates so subdivisions stay in 8-sibling groups, pads each parent around its halved child (`enforce_neighboring_rule`), and derives same-LOD data boxes with a 1-block halo (`mesh_to_data_factor`). Computes 6-slab `A - B` box differences (`difference_to_vec`) so stationary interiors are never revisited, and replaces an active parent only when `all_siblings_loaded` holds for the relevant feature.
- **Octree LOD forest streaming** ([voxel_lod_terrain_update_octree_streaming.cpp#L23-L781](https://github.com/Zylann/godot_voxel/blob/5c13111d4589f0a2b0ea7fb07837776ab714230b/terrain/variable_lod/voxel_lod_terrain_update_octree_streaming.cpp#L23-L781), [lod_octree.h#L194-L341](https://github.com/Zylann/godot_voxel/blob/5c13111d4589f0a2b0ea7fb07837776ab714230b/terrain/variable_lod/lod_octree.h#L194-L341)): Maintains a forest of root octrees around the primary viewer, splitting nodes when squared distance to node center is strictly below `(primary * 2^i)²` (`is_below_split_distance`) and joining bottom-up only after no child remains subdivided (`has_split_child`).
- **Task dispatch & transition seam masks** ([voxel_lod_terrain_update_task.cpp#L127-L1047](https://github.com/Zylann/godot_voxel/blob/5c13111d4589f0a2b0ea7fb07837776ab714230b/terrain/variable_lod/voxel_lod_terrain_update_task.cpp#L127-L1047)): Executes edits → selection/eviction → dispatch (`flush_pending_lod_edits`, `send_mesh_requests`) and updates 6-bit visual transition masks (`update_transition_masks`) on finer chunks facing active coarser neighbors (keeping the coarsest LOD mask zero).

## Integration & Implementation Playbook

1. **Standardize signed grid math and padded sample layouts**: Keep base data block size `D` and mesh block size `M` as powers of two (`M >= D`, ratio `r = M / D`; a great starting baseline is `D = 16, M = 32, L = 2`), store `N + 3` samples per axis so central-difference normals have a 1-voxel margin on every edge, and use strict mathematical floor division (`Math.floor(x / s)`) on negative coordinates rather than truncating integer division.
2. **Adopt table-free tetrahedral transition stitching for fast prototypes**: If you are porting to WebGPU/TypeScript without importing the full Transvoxel lookup tables, you can achieve identical watertight 2:1 stitching by meshing regular grids with 6 tetrahedra per cube (insetting fine interface vertices by `h / 4`) and filling each `2h × 2h` gap with 22 tetrahedra coned to a shared geometric midpoint—guaranteed crack-free as long as opposite sides share sample IDs and face diagonals.
3. **Keep data residency, mesh readiness, and feature activation separate**: Track pending and resident demand via refcounts per `(blockCoord, LOD)`. Trigger meshing only when a chunk's padded data footprint is resident, tag async worker jobs with request generations to drop stale completions, and gate parent-to-children swaps on all 8 siblings finishing *for that specific feature* (visual or collision).
4. **Prevent retreat holes and mixed-seam frames**: When zooming out, retain fine children until the coarser parent mesh is verified usable, publish swapped chunk batches atomically, and recompute transition masks for the modified level and its immediate `±1` neighbor levels before presenting the frame.

## Performance Budget, Trade-offs & Verification

- **Meshing & streaming costs**:
  - *Transition strips*: In the 22-tetrahedra offline variant, each `2h × 2h` patch checks at most `132` edges and emits at most `44` triangles (`<= 8,448` edge checks and `~33.8 KB` of 32-bit indices across a `16 × 16` face).
  - *Clipbox streaming*: Delta work scales strictly with *entering plus leaving* boundary slabs rather than total volume. A batch of `B` completed data blocks checks at most `27 * B` neighbor coordinates before deduplication; at `r = 2`, a mesh readiness check performs at most `64` map lookups.
- **Common pitfalls**:
  - *Thin sky slits along LOD borders*: Caused by mismatched shared sample values, flipped face diagonals, wrong negative-coordinate floor division, or stale seam masks not refreshed on both adjacent levels.
  - *Degenerate zero-area triangles*: Exact zero scalar values on grid corners can emit collapsed triangles unless filtered post-interpolation.
  - *Pop-in holes during fast camera movement*: Missing completion retries or dropping fine children before a coarse parent mesh finishes building.
- **Verification checklist**:
  - **Transvoxel `-Z` face fixture**: With `h = 1`, `(4, 4, 4)` cells, decoded `d = u - 0.5`, `m = 0`, assert fine negative corners `{0, 3, 6}` yield upstream case code `193`, edge `(0,1,0) → (1,1,0)` yields primary crossing `(0.5, 1, 0)` and secondary `(0.5, 1, 0.25)`, and the offline strip covers `0 <= y <= 2, 0 <= z <= 0.25` (area `0.5`) with zero unmatched seam edges across all 6 face orientations. Confirm uniform positive/negative/zero fields emit zero triangles.
  - **Clipbox & octree streaming fixtures**: With `D = 16, M = 32, L = 2`, bounds `[-256, 256)³`, and a visual viewer at `(0, 0, 0)`, assert both mesh boxes have `64` entries (`[-2, 2)³`) and both data boxes have `1,000` entries (`[-5, 5)³`). Move viewer to `(64, 0, 0)` and assert exactly `32` fine mesh and `400` fine data entries on each side of the delta. Verify duplicate-viewer handoff unloads zero blocks, delaying the 8th sibling keeps the parent active until all 8 finish, and an octree LOD-1 root centered at `(32, 32, 32)` (`M = 32, primary = 32`) does *not* split at viewer `(96, 32, 32)` but *does* split at `(95, 32, 32)`.

## Source & Licensing

- **Repository**: [https://github.com/Zylann/godot_voxel](https://github.com/Zylann/godot_voxel)
- **License**: MIT — permissive for commercial and indie Godot games as well as engine-agnostic C++/Rust/WebGPU ports.
