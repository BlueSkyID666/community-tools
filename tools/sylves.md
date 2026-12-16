---
title: "Sylves"
tagline: "C# grid geometry library featuring Townscaper-style irregular quad grids via seeded triangle pairing and seamless hex-chunk relaxation."
kind: library
category: worlds-terrain
platforms:
  - universal
  - unity
tags:
  - grids
  - procedural-generation
  - townscaper
  - irregular-quads
  - mesh-relaxation
  - csharp
  - worldbuilding
license: ""
repo_url: "https://github.com/BorisTheBrave/sylves"
demo_url: ""
image_url: ""
install_cmd: "git clone https://github.com/BorisTheBrave/sylves.git"
author:
  github: "BorisTheBrave"
  name: "BorisTheBrave"
  url: "https://github.com/BorisTheBrave"
agent_prompt: |
  Before integrating or porting irregular grid generation from `BorisTheBrave/sylves`, read the upstream `README.md` and check the repository's license file to verify terms for your project.

  Inspect these key source files for the Townscaper-style chunked quad grid and seamless relaxation modifier:
  - `src/Sylves/Grid/Extras/TownscaperGrid.cs` (`TriangleSize`, `TownscaperGrid`)
  - `src/Sylves/Mesh/MeshDataOperations.cs` (`RandomPairing`, `ApplyPairing`, `unpaired`, `WeldOffsets`, `invMap`, `Relax`, `Concat`)
  - `src/Sylves/Mesh/ConwayOperators.cs` (`Ortho`)
  - `src/Sylves/Grid/Modifiers/RelaxModifier.cs` (`relaxedPatchesByHex`, `HexToChunk`, `GetRelaxedPatch`, `GetRelaxedChunk`, `TryMove`, `FindNearbyHexes`)

  Then integrate Sylves or port the hex-chunk quad relaxation algorithm into the user's game repo (C#, TypeScript/Three.js, Rust, etc.):
  1. Ask the user before adding packages or modifying existing terrain/grid files.
  2. Keep topological cell IDs and adjacency derived from the unrelaxed raw quad mesh while only replacing vertex positions via blended 7-chunk relaxed patches.
  3. Preserve the exact dual-triangle blending math (`FindNearbyHexes`) and incident-face-weighted Laplacian averaging (`Relax`) so adjacent chunks agree seamlessly on borders regardless of generation order.
  4. Verify with unit tests: `n=1` triangle pairing quad count (`18 - 2P`), two-unit-square adjacency multiplicity (`(1,0)` moves to `(1, 0.5)`), exact dual-hex blend fixture at midpoint `(sqrt(3)/2, 0)`, and seam position agreement within `1e-6` across both chunk request orders.
verify_note: "Reviewed BorisTheBrave/sylves TownscaperGrid, Conway Ortho, mesh welding/relaxation, and RelaxModifier at commit 56bcc5e."
capabilities:
  - procedural-terrain
  - worlds-terrain
  - ocean-water
  - fluid-simulation
  - procedural-cities
  - living-cities
search_terms:
  - open world terrain
  - procedural environments
  - realistic water
  - ocean waves
  - procedural cities
  - urban environments
  - grids
  - procedural generation
  - townscaper
  - irregular quads
technology:
  - Unity
threejs_integration: reference
related:
  - crest
  - markovjunior
  - webgpu-ocean
  - fluid-sim
---

> Open-source project by **[BorisTheBrave](https://github.com/BorisTheBrave)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Regular square and hex grids immediately telegraph their math, which makes organic towns, coastal islands, and handcrafted settlements feel rigid. Yet infinite worlds cannot run global mesh relaxation across an entire map at once without stalling streaming or cracking chunk seams. **Sylves** solves this cleanly with its **Townscaper-style irregular quad grid**: it pairs seeded triangles inside hex-bounded chunks, subdivides every resulting triangle and quad into clean quads via Conway's `Ortho` operator, and then smoothly blends three overlapping seven-chunk relaxation patches so adjacent chunks lock together seamlessly without ever seeing the whole world.

For Directed Games creators building cozy city builders, island editors, or tactical boards in Unity, Godot, or browser-based Three.js/WebGPU engines, this technique unlocks organic, non-repeating quad topology with infinite streaming and stable logical cell adjacency—ideal for modular building placement or Wave Function Collapse tile sets.

## Technical Architecture & Key Source Files

Sylves splits irregular grid synthesis into deterministic local topology generation and a cached multi-patch spatial relaxation modifier.

- **Hex-bounded triangle chunking**: [`TownscaperGrid.cs#L14-L57`](https://github.com/BorisTheBrave/sylves/blob/56bcc5ee9e2509ef0d03f02118e4b5c549f6c8c7/src/Sylves/Grid/Extras/TownscaperGrid.cs#L14-L57) (`TriangleSize`) and [`TownscaperGrid.cs#L80-L87`](https://github.com/BorisTheBrave/sylves/blob/56bcc5ee9e2509ef0d03f02118e4b5c549f6c8c7/src/Sylves/Grid/Extras/TownscaperGrid.cs#L80-L87) (`TownscaperGrid`) instantiate a hex-bounded triangle grid (`TriangleSize = 0.5`, flat-sided orientation, chunk span `D = n`) and hash each chunk ID with the world seed to initialize an isolated PRNG stream per chunk.
- **Greedy triangle pairing & quad subdivision**: [`MeshDataOperations.cs#L17-L118`](https://github.com/BorisTheBrave/sylves/blob/56bcc5ee9e2509ef0d03f02118e4b5c549f6c8c7/src/Sylves/Mesh/MeshDataOperations.cs#L17-L118) (`RandomPairing`, `ApplyPairing`) and [`MeshDataOperations.cs#L169-L181`](https://github.com/BorisTheBrave/sylves/blob/56bcc5ee9e2509ef0d03f02118e4b5c549f6c8c7/src/Sylves/Mesh/MeshDataOperations.cs#L169-L181) shuffle triangles and edge directions within a single chunk (never crossing chunk borders), greedily dissolving shared edges to form quads while leaving unmatched triangles intact. [`ConwayOperators.cs#L48-L72`](https://github.com/BorisTheBrave/sylves/blob/56bcc5ee9e2509ef0d03f02118e4b5c549f6c8c7/src/Sylves/Mesh/ConwayOperators.cs#L48-L72) (`Ortho`) inserts face centroids and edge midpoints to emit one quad per original polygon corner, followed by bucket-based vertex welding in [`MeshDataOperations.cs#L299-L385`](https://github.com/BorisTheBrave/sylves/blob/56bcc5ee9e2509ef0d03f02118e4b5c549f6c8c7/src/Sylves/Mesh/MeshDataOperations.cs#L299-L385) (`WeldOffsets`, `invMap`).
- **Seven-chunk patch assembly & Laplacian smoothing**: [`MeshDataOperations.cs#L493-L536`](https://github.com/BorisTheBrave/sylves/blob/56bcc5ee9e2509ef0d03f02118e4b5c549f6c8c7/src/Sylves/Mesh/MeshDataOperations.cs#L493-L536) (`Concat`) and [`RelaxModifier.cs#L254-L287`](https://github.com/BorisTheBrave/sylves/blob/56bcc5ee9e2509ef0d03f02118e4b5c549f6c8c7/src/Sylves/Grid/Modifiers/RelaxModifier.cs#L254-L287) (`GetRelaxedPatch`) concatenate a center chunk with its six immediate hex neighbors, weld shared vertices while composing source-to-patch vertex index maps, and execute synchronous smoothing passes via [`MeshDataOperations.cs#L389-L421`](https://github.com/BorisTheBrave/sylves/blob/56bcc5ee9e2509ef0d03f02118e4b5c549f6c8c7/src/Sylves/Mesh/MeshDataOperations.cs#L389-L421) (`Relax`). Each edge contributes once per incident face (so interior shared edges count twice), with unpinned patch boundaries.
- **Dual-lattice seamless blending & preserved navigation**: [`RelaxModifier.cs#L120-L231`](https://github.com/BorisTheBrave/sylves/blob/56bcc5ee9e2509ef0d03f02118e4b5c549f6c8c7/src/Sylves/Grid/Modifiers/RelaxModifier.cs#L120-L231) (`relaxedPatchesByHex`, `HexToChunk`), [`RelaxModifier.cs#L291-L317`](https://github.com/BorisTheBrave/sylves/blob/56bcc5ee9e2509ef0d03f02118e4b5c549f6c8c7/src/Sylves/Grid/Modifiers/RelaxModifier.cs#L291-L317) (`GetRelaxedChunk`), and [`RelaxModifier.cs#L384-L434`](https://github.com/BorisTheBrave/sylves/blob/56bcc5ee9e2509ef0d03f02118e4b5c549f6c8c7/src/Sylves/Grid/Modifiers/RelaxModifier.cs#L384-L434) (`FindNearbyHexes`) map each raw vertex's unrelaxed world coordinate onto three enclosing dual-triangle hex centers and blend their relaxed vertex positions. Because face index loops remain untouched, [`RelaxModifier.cs#L348-L363`](https://github.com/BorisTheBrave/sylves/blob/56bcc5ee9e2509ef0d03f02118e4b5c549f6c8c7/src/Sylves/Grid/Modifiers/RelaxModifier.cs#L348-L363) (`TryMove`) routes gameplay navigation strictly through the raw topology.

## Integration & Implementation Playbook

Core geometric and ownership contracts to preserve when porting to C#, Rust, or TypeScript/Three.js:

- **Coordinate spaces**: Address chunks with axial integer coordinates `(q, r)` (cube `(q, r, -q - r)`). Store raw chunk vertices in local XY, relax patches relative to the patch center, and emit final meshes in world XY (`z = 0`).
- **Topology invariance**: Never rebuild cell adjacency from relaxed positions. Identify every cell by `(chunkId, faceIndex)` and reuse raw four-index quad loops; relaxation mutates vertex positions only.
- **Boundary support**: Bounding boxes restrict player/camera navigation to visible chunks, but relaxed patch builders must still instantiate offscreen neighbor support chunks to prevent seam discontinuities.

Step-by-step porting sequence:

1. **Generate the hex-bounded triangle lattice**: For subdivision `n` (span `D = n`), place pointy-hex chunk centers at `q * D * (sqrt(3)/2, 0) + r * D * (sqrt(3)/4, 3/4)`. Build the local triangle lattice using basis `U = (0, 0.5)`, `V = (sqrt(3)/4, 0.25)` and keep elementary triangles whose corners satisfy `max(|i|, |j|, |i + j|) <= n` with consistent winding.
2. **Run deterministic per-chunk pairing**: Seed an isolated PRNG from `(worldSeed, q, r)`. Fisher-Yates shuffle the chunk's triangles and each triangle's local edge list, greedily merging each triangle with its first still-unpaired in-chunk neighbor to form quads while retaining singletons.
3. **Apply Conway `Ortho` and bucket welding**: Split every polygon into corner quads `(corner, outgoingMidpoint, faceCenter, incomingMidpoint)`. Weld duplicate vertices via grid-bucket hashing (`u = (pos - firstPos) / tolerance`, probing `floor(u)` plus the 8 binary XYZ offsets and storing new entries at `floor(u + 0.5)`) while keeping the old-to-new vertex remap table. Townscaper defaults use `10` smoothing passes and weld tolerance `0.01` (standalone `RelaxModifier` defaults to size `10`, `3` passes, tolerance `1e-7`).
4. **Assemble and relax 7-chunk patches**: Gather the center chunk plus offsets `(-1,0), (-1,1), (0,-1), (0,1), (1,-1), (1,0)`, translate into patch-center space, concatenate, weld, and compose per-chunk vertex index maps. Build a directed edge-neighbor list (recording both endpoints for every face edge so shared interior edges contribute twice), run `K` synchronous double-buffered averaging passes (keeping isolated vertices unchanged to guard against division by zero), translate to world XY, and cache the patch.
5. **Blend final vertex positions from the dual lattice**: For each raw world point `(X, Y)`, compute `x = X / (D * sqrt(3)/2)`, `y = Y / (3 * D / 4)`, `t = (x - y/2, y, -x - y/2)`, and `h = (ceil(t1), floor(t2) + 1, ceil(t3))`. If `sum(h) == 1`, the three patch centers subtract 1 from each component `i` in turn with weight `h_i - t_i`; otherwise subtract 1 from the other two components with weight `1 + t_i - h_i`. Look up the mapped vertex in all three patches, emit the weighted sum, and publish the position buffer to your renderer and physics colliders.

## Performance Budget, Trade-offs & Verification

- **Compute & memory profile**: For a chunk with `Q` quads and `V` welded raw vertices, building a cold 7-chunk patch processes `~7V` vertices, up to `56V` weld-bucket probes, and `~56Q` directed neighbor entries. Running `K` smoothing passes across `W` welded patch vertices performs `~56 * K * Q` vector additions and `K * W` divisions. Index remap arrays alone take `~28V` bytes (at 4 bytes/index). Once patches are warm in cache, producing a chunk's final positions needs only 3 patch lookups per raw vertex.
- **Pitfalls to watch**:
  - *Seam cracks*: Indicate mismatched raw seam coordinates, wrong patch center keys, or broken concat-plus-weld index map composition. Always invalidate caches when `n`, pass count, weld tolerance, or seed changes.
  - *Collapsed short edges*: Bucket welding hashes grid cells rather than measuring Euclidean distance; if tiny edges collapse unexpectedly, tighten weld tolerance.
  - *Inverted or shrunken quads*: Because patch borders are unpinned and averaging is unconstrained, track signed quad areas and corner turns when increasing pass counts.
- **Verification checks**:
  - *Pairing invariant (`n = 1`)*: Starting from 6 elementary triangles, if `P` pairs merge, assert exactly `18 - 2P` output quads, four distinct vertex indices per quad, and zero adjacent unpaired triangles remaining.
  - *Adjacency multiplicity check*: Smooth two edge-sharing unit squares spanning `[0, 2] x [0, 1]` for 1 pass; assert vertex `(1, 0)` moves to `(1, 0.5)`—not `(1, 1/3)`—confirming the shared interior edge to `(1, 1)` contributes twice.
  - *Dual-lattice blend fixture (`D = 2`)*: Query midpoint `(sqrt(3)/2, 0)` between `(0,0,0)` and `(1,0,-1)`. Assert selected centers `[(1,0,-1), (0,1,-1), (0,0,0)]` with weights `(0.5, 0, 0.5)`. Inject relaxed positions `(1, 0.25)`, `(9, 9)`, and `(0.75, -0.25)` and verify both seam-owning chunks emit exactly `(0.875, 0)`. Also verify chunk seams match within `1e-6` regardless of chunk request order.

## Source & Licensing

- **Repository**: [https://github.com/BorisTheBrave/sylves](https://github.com/BorisTheBrave/sylves)
- **License**: Not specified in registry metadata — check the upstream repository's `LICENSE` file on GitHub before commercial or game redistribution.
