---
title: Manifold
tagline: Topologically guaranteed C++, WASM, and Python solid geometry library for watertight CSG booleans, procedural CAD, and bulletproof mesh generation.
kind: library
category: modeling-cad
platforms:
  - universal
  - threejs
  - cpp
tags:
  - csg
  - manifold
  - cad
  - procedural-modeling
  - wasm
  - cpp
  - watertight-mesh
  - threejs
license: Apache-2.0
repo_url: https://github.com/elalish/manifold
demo_url: ""
image_url: ""
install_cmd: npm install manifold-3d
author:
  github: elalish
  name: Emmett Lalish (elalish)
  url: https://github.com/elalish
verify_note: Reviewed elalish/manifold C++, JS/TS/WASM (manifold-3d), Python (manifold3d), and topological guarantee documentation.
agent_prompt: |
  You are helping a game developer integrate Manifold (https://github.com/elalish/manifold) for guaranteed-watertight CSG booleans or procedural solid modeling in Three.js (WASM), Python, or C++.
  1. Read the repository README, JS/TS/WASM API docs (https://manifoldcad.org/docs/jsapi/), and Apache-2.0 LICENSE first.
  2. Ask which runtime binding the project needs: JS/TS WASM (`manifold-3d`), Python (`manifold3d` for offline Blender/asset scripts), or native C++ (`CMake`/`vcpkg`).
  3. Ask before adding npm/PyPI dependencies, configuring WASM asset bundling in Vite/Webpack, or overwriting existing procedural mesh builders.
  4. In JS/TS WASM workflows, initialize `await Module()` once, call `wasm.setup()`, convert `Manifold.getMesh()` typed arrays cleanly into `THREE.BufferGeometry` (`position`, `index`, plus recomputed or interpolated `normal`/`uv` attributes), and explicitly `.delete()` WASM `Manifold` / `CrossSection` objects to prevent linear-memory leaks.
  5. Note that Manifold enforces watertight two-manifold inputs (`status() === 'NoError'`); validate or repair imported meshes (`Mesh.merge()`) before running chained booleans.
  6. Verify by executing a chained multi-cut boolean (e.g., beveled chassis with coplanar cutouts and holes), asserting `manifold.status() === 'NoError'` and `manifold.volume() > 0`, and inspecting the converted `THREE.BufferGeometry` for clean shading and zero open edges.
capabilities:
  - 3d-modeling
  - procedural-geometry
  - weather-precipitation
  - wind-simulation
  - ocean-water
  - fluid-simulation
  - procedural-terrain
  - hydraulic-erosion
search_terms:
  - 3D asset creation
  - parametric modeling
  - realistic weather
  - dynamic weather
  - realistic water
  - ocean waves
  - procedural terrain
  - erosion landscape
  - cinematic lighting
  - post-processing
technology:
  - Three.js
  - C++
  - JavaScript
  - WebAssembly
  - Python
  - Blender
threejs_integration: ready
related:
  - step1x-3d
  - godot-voxel
  - lygia
  - mapgen4
---

> Open-source project by **[elalish](https://github.com/elalish)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Procedural level generators, modular vehicle/weapon builders, voxel-to-smooth terrain cutters, and AI-driven CAD scripts frequently chain dozens of boolean unions, subtractions, and intersections. Standard floating-point CSG libraries inevitably crack under coplanar faces, grazing vertices, or deeply nested operations—leaving behind T-junctions, inverted shells, and non-manifold holes that break shadow volumes, physics collision hulls, and 3D-printable merchandising exports.

**Manifold** is a high-performance geometry kernel engineered from the ground up for **guaranteed manifold output with zero topological edge-case failures**. Trusted by Blender, OpenSCAD, Godot, Babylon.js, and Nomad Sculpt, it ships as fast C++ with first-class **WebAssembly (`manifold-3d` on npm)** and **Python (`manifold3d` on PyPI)** bindings (plus a pure-Rust port). For Directed Games developers and AI agents, it turns procedural solid modeling in the browser or offline asset scripts into a deterministic, crash-proof pipeline.

## Key Capabilities & Technical Architecture

- **Guaranteed Watertight Topology**: Every boolean (`add`, `subtract`, `intersect`), extrusion, revolution, loft, hull, warp, and smooth-subdivision operation is mathematically guaranteed to output a valid, closed two-manifold triangle mesh—even on exact coplanar faces and tangencies.
- **2D CrossSections & 3D Solid Primitives**: Build 2D profiles (`CrossSection`) with boolean ops, offsets, and filleting, then `extrude()`, `revolve()`, or `hull()` them into 3D `Manifold` solids—ideal for architectural moldings, dungeon doorways, sci-fi panels, and mechanical weapons.
- **Arbitrary Vertex Properties & Material Mapping**: Tracks per-vertex attributes (UVs, vertex colors, normals) and original mesh IDs (`originalID`) across boolean cuts so you can assign distinct Three.js materials to different input primitives or cut cross-sections automatically.
- **Parallel Speed & Multi-Language Bindings**: Uses parallelized spatial algorithms in C++ and compiles compactly to WebAssembly (`manifold-3d`) for browser editors, Three.js games, and Node.js asset builders, alongside `manifold3d` for Python pipelines.

## Integration & Implementation Playbook

1. **Initialize WASM Once (`manifold-3d`)**:
   ```ts
   import Module from 'manifold-3d';
   import * as THREE from 'three';

   const wasm = await Module();
   wasm.setup();
   const { Manifold } = wasm;

   const block = Manifold.cube([2, 2, 2], true);
   const bore = Manifold.cylinder(3, 0.6, 0.6, 32, true);
   const part = block.subtract(bore);

   const mesh = part.getMesh();
   const geometry = new THREE.BufferGeometry();
   geometry.setAttribute('position', new THREE.BufferAttribute(mesh.vertProperties, 3));
   geometry.setIndex(new THREE.BufferAttribute(mesh.triVerts, 1));
   geometry.computeVertexNormals();

   // Free WASM memory explicitly
   block.delete();
   bore.delete();
   part.delete();
   ```
2. **Generate Crisp Hard-Surface Normals**: Manifold outputs shared vertices by default (which produces smooth averaged normals if you call `computeVertexNormals()` directly). For sharp mechanical edges and architectural bevels, either call `part.calculateNormals(0, 35)` (splitting normals above a crease angle) before `getMesh()`, or convert to non-indexed / `toCreasedNormals()` in Three.js.
3. **Preserve Multi-Material Regions via `runOriginalID`**: Read `mesh.runIndex` and `mesh.runOriginalID` to build `geometry.addGroup(start, count, materialIndex)`—giving every subtracted hole or added trim piece its own PBR material automatically.
4. **Choose Between Manifold vs. `three-bvh-csg`**: Use **Manifold** when topological correctness, coplanar stability, deep boolean chains, offline CAD/GLB generation, or physics/3D-print watertightness matter most; use `three-bvh-csg` when you need hollow non-manifold shell cutting on existing Three.js meshes without WASM memory management.
5. **Run Heavy Generation in a Web Worker**: For complex parametric level kits or interactive sliders, host the `manifold-3d` WASM module inside a Web Worker and transfer raw `Float32Array` / `Uint32Array` buffers back to Three.js with zero copy overhead.

## Performance Budget, Trade-offs & Verification

- **Explicit WASM Disposal Required**: Emscripten/WASM handles (`Manifold`, `CrossSection`) live on the WASM heap. Wrap boolean builders in helper scopes (or `try / finally`) that call `.delete()` on intermediate operands—otherwise interactive sliders will rapidly exhaust browser WASM memory.
- **Input Watertightness Requirement**: Existing Three.js meshes imported from artists or generative AI must be watertight before constructing a `Manifold` (use `mesh.merge()` to weld coincident vertices and check `m.status() === 'NoError'`).
- **Verification Checklist**:
  - Assert `part.status() === 'NoError'` and `part.volume() > 0` in automated tests for every procedural prop or level generator.
  - Test deliberately adversarial coplanar cuts (identical `Y` faces, stacked modular bricks, zero-clearance bores) and inspect wireframe shading for zero missing faces or inverted normals.
  - Run 100 consecutive rebuild iterations in a stress test and verify WASM heap size stabilizes (proving every intermediate handle was `.delete()`d).

## Source & Licensing

- **Repository**: [https://github.com/elalish/manifold](https://github.com/elalish/manifold)
- **License**: Apache-2.0 — permissive for commercial games, browser editors, and C++/WASM/Python pipelines.
