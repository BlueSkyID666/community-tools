---
title: three-bvh-csg
tagline: Fast, memory-compact Constructive Solid Geometry (CSG) boolean engine for Three.js powered by three-mesh-bvh for procedural levels and destructible props.
kind: library
category: modeling-cad
platforms:
  - threejs
  - webgpu
  - webgl
tags:
  - threejs
  - csg
  - boolean-geometry
  - bvh
  - procedural-modeling
  - level-design
  - destructible-meshes
license: MIT
repo_url: https://github.com/gkjohnson/three-bvh-csg
demo_url: ""
image_url: https://raw.githubusercontent.com/gkjohnson/three-bvh-csg/main/docs/csg-banner.png
install_cmd: npm install three-bvh-csg three-mesh-bvh
author:
  github: gkjohnson
  name: Garrett Johnson
  url: https://github.com/gkjohnson
verify_note: Reviewed gkjohnson/three-bvh-csg Evaluator, Brush, Operation hierarchy, hollow CSG modes, and manifold caveats.
agent_prompt: |
  You are helping a game developer integrate three-bvh-csg (https://github.com/gkjohnson/three-bvh-csg) into a Three.js procedural level, editor, or destructible geometry workflow.
  1. Read the repository README and MIT LICENSE first, and verify `three` and `three-mesh-bvh` version compatibility in `package.json`.
  2. Ask the user what boolean operations they need (`ADDITION`, `SUBTRACTION`, `INTERSECTION`, `DIFFERENCE`, `HOLLOW_SUBTRACTION`, `HOLLOW_INTERSECTION`, or hierarchical `Operation` trees) and whether multi-material preservation is required.
  3. Ask before adding npm packages or overwriting existing geometry generators.
  4. Enforce input prerequisites: ensure solid `Brush` geometries are watertight two-manifold meshes with matching vertex attributes (strip unused attributes or geometry groups if multi-material output isn't needed) and call `brush.updateMatrixWorld()` before evaluating.
  5. Note upstream's caveat: if the user needs guaranteed watertight manifold CAD booleans for 3D printing or chained precision cuts, recommend `elalish/manifold` instead; for fast Three.js runtime visual carving, reuse a single `Evaluator` and dispose old geometries cleanly.
  6. Verify by testing a boolean subtraction and union with UVs and normals intact, confirming zero NaN normals, proper material groups, and fast evaluation time on realistic brush triangle counts.
capabilities:
  - destruction-fracture
  - mesh-cutting
  - boolean-csg
  - environmental-interaction
search_terms:
  - real-time boolean cutting
  - destructible walls
  - Three.js CSG
  - slice meshes
  - carve craters
technology:
  - Three.js
  - TypeScript
  - JavaScript
threejs_integration: ready
feature_compat:
  threejs-geometry: native
  webgpu-compatible: native
related:
  - three-mesh-bvh
  - openfracture
  - manifold
  - meshshears
---

> Open-source project by **[gkjohnson](https://github.com/gkjohnson)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Procedural dungeons, carved doorways and windows, modular building configurators, destructible blast craters, and runtime level greyboxing all rely on 3D boolean operations (`A ∪ B`, `A - B`, `A ∩ B`). Legacy BSP-based JavaScript CSG libraries choke on anything beyond simple primitives, stalling the main thread and blowing memory budgets on curved meshes.

**three-bvh-csg** replaces slow BSP plane splitting with BVH-accelerated spatial clipping on top of `three-mesh-bvh`, running **100×+ faster** on complex Three.js meshes while keeping vertex attributes (`normal`, `uv`, vertex colors) and multi-material groups intact. For Directed Games developers and coding agents, it turns Three.js itself into a fast procedural solid-modeling workbench—whether you are carving rooms dynamically in a browser game or generating stylized hard-surface props to export as `.glb`.

## Key Capabilities & Technical Architecture

- **Complete Boolean & Hollow Operation Set**: Supports solid `ADDITION` (`A ∪ B`), `SUBTRACTION` (`A - B`), `REVERSE_SUBTRACTION` (`B - A`), `DIFFERENCE` (`A ⊕ B`), and `INTERSECTION` (`A ∩ B`), plus `HOLLOW_SUBTRACTION` and `HOLLOW_INTERSECTION`—where Brush A can be a non-manifold thin shell (like a terrain sheet or hollow wall) cut cleanly by a watertight Brush B.
- **Native Three.js `Brush` & `Operation` Hierarchy**: `Brush` extends `THREE.Mesh`, caching its BVH and world transform so repeated evaluations skip redundant acceleration builds. `Operation` extends `Brush` to compose nested CSG trees evaluated via `evaluator.evaluateHierarchy()`.
- **Multi-Material & Attribute Interpolation**: Preserves UVs, normals, tangents, and per-brush materials across clipped triangle boundaries, letting carved interior cavities automatically inherit a separate "cut cross-section" material (e.g., exposed concrete, wood grain, or glowing scorch marks).
- **Compact Memory Footprint**: Evaluates intersections lazily against BVH leaf triangles rather than constructing bloated global BSP trees.

## Integration & Implementation Playbook

1. **Prepare Clean Brush Geometries**:
   - Ensure solid brushes are watertight, two-manifold, and free of self-intersections.
   - Standardize attributes (`position`, `normal`, `uv`) across brushes (`evaluator.attributes = ['position', 'normal', 'uv']`) so attribute interpolation doesn't mismatch.
   - If you do not need multi-material groups, call `geometry.clearGroups()` and set `evaluator.useGroups = false` for a single draw call.
2. **Evaluate & Reuse Instances**:
   ```js
   import { SUBTRACTION, Brush, Evaluator } from 'three-bvh-csg';
   import { BoxGeometry, SphereGeometry } from 'three';

   const wall = new Brush(new BoxGeometry(4, 3, 0.4));
   wall.updateMatrixWorld();

   const doorway = new Brush(new BoxGeometry(1.2, 2.2, 1.0));
   doorway.position.set(0, -0.4, 0);
   doorway.updateMatrixWorld();

   const evaluator = new Evaluator();
   const result = evaluator.evaluate(wall, doorway, SUBTRACTION);
   ```
   Pass a reusable target `Brush` as the 4th argument to `evaluator.evaluate(a, b, op, target)` during interactive dragging or destruction to minimize object churn, and dispose replaced geometries explicitly.
3. **Use `Operation` Trees for Architectural Kits**: Build rooms, arches, and vehicles declaratively as a tree of `Operation` nodes (`ADDITION` for pillars, `SUBTRACTION` for alcoves/windows) and bake the output into a static `BufferGeometry` (or export via `GLTFExporter` + `glTF-Transform`) once generation finishes.
4. **Avoid Exact Coplanar Faces**: Slightly overshoot cutting brushes past wall surfaces (e.g., doorway depth `1.0` through a `0.4` wall) to sidestep floating-point Z-fighting and degenerate coplanar triangle splits.

## Performance Budget, Trade-offs & Verification

- **Numerical Robustness Caveat**: Upstream explicitly flags `three-bvh-csg` as experimental/in-progress; floating-point corner cases (coplanar faces, grazing edges, deeply chained booleans) can occasionally leave non-manifold seams or missing triangles. When you need guaranteed-watertight CAD-grade booleans (for 3D printing, physics convex decomposition, or deep multi-step CAD scripts), use **Manifold** (`elalish/manifold`).
- **Frame Budget Guidance**: Keep runtime interactive carving on mid-poly brushes (<10k triangles) or throttle updates during pointer drag; offload heavy batch level-generation cuts to scene load time rather than per-frame gameplay loops.
- **Verification Checklist**:
  - Verify `brush.updateMatrixWorld()` is called after every transform change before `evaluate()`—stale world matrices are the #1 cause of misaligned cuts.
  - Inspect backfaces (`DoubleSide` debug pass or wireframe) around cut junctions to catch flipped winding or coplanar slivers.
  - Check `result.geometry.attributes` and `result.geometry.groups` to ensure draw-call count matches the number of distinct materials used.

## Source & Licensing

- **Repository**: [https://github.com/gkjohnson/three-bvh-csg](https://github.com/gkjohnson/three-bvh-csg)
- **License**: MIT — permissive for commercial and indie games.
