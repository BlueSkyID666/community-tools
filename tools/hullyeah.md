---
title: Hullyeah
tagline: '1.0 MB pure-Rust/WASM 3D mesh conditioner: repairs scans & AI meshes, packs UVs, bakes PBR/ORM maps, LODs, and convex collision hulls.'
kind: tool
category: mesh-processing
platforms:
  - universal
  - threejs
  - godot
  - unity
  - unreal
  - rust
tags:
- 3d
- mesh-repair
- uv-atlas
- lod
- collision
- rust
- wasm
- mcp
license: MIT OR Apache-2.0
repo_url: https://github.com/wrong-nebula/hullyeah
demo_url: https://wrong.systems/hullyeah/
image_url: https://raw.githubusercontent.com/wrong-nebula/hullyeah/main/assets/readme_hero.png
install_cmd: npx -y hullyeah-3d eval --strict --quantize --out ready.glb -e 'load("scan.glb") | repair() | decompose()'
author:
  github: wrong-nebula
  name: wrong-nebula (wrong.systems)
  url: https://wrong.systems/
verify_note: Reviewed wrong-nebula/hullyeah repository and wrong.systems documentation.
capabilities:
  - mesh-processing
  - webgpu-optimization
  - character-realism
  - skeletal-rigging
  - lod-impostors
  - image-to-3d
  - 3d-modeling
search_terms:
  - mesh repair
  - LOD decimation
  - realistic characters
  - 3D avatars
  - WebGPU performance
  - draw call optimization
  - AI 3D asset generation
  - GLB pipeline
  - uv atlas
  - lod
technology:
  - Three.js
  - Godot
  - Unity
  - Unreal Engine
  - Rust
  - WebAssembly
  - Python
  - Blender
threejs_integration: ready
related:
  - meshshears
  - meshbarber
  - partcrafter
  - rtxmg
---

> Created by **[wrong-nebula](https://github.com/wrong-nebula)** · **[wrong.systems](https://wrong.systems/)**. Community tool listed on Directed Games with full attribution to wrong.systems.

## What it is for (and when you need it)

Raw 3D models coming out of **AI 3D generators** (Tripo, Meshy, Rodin, ComfyUI), **3D phone scans**, or **CAD tools** are almost never ready to drop straight into a game. They usually have way too many triangles (slowing down your frame rate), holes or inside-out faces, messy UVs, no lower-detail LOD versions for far-away cameras, and no simplified **collision hulls** for physics engines.

Normally fixing all of that means juggling four or five heavy tools (Blender + PyMeshLab + xatlas + CoACD + xNormal). **Hullyeah** packs the entire "make this 3D model game-ready" pipeline into a single **1.0 MB** zero-dependency CLI/WASM/MCP binary that can process hundreds of meshes per second.

## How it is used (step by step)

1. **Run in one command (or via MCP in your coding agent):** Use `npx -y hullyeah-3d` directly from your terminal, or connect `hullyeah-3d-mcp` to Claude Code/Cursor (compact 636-token MCP schema).
2. **Chain cleanup steps in `Hullyeah-Pipe`:** Load any `.glb`, `.obj`, or `.stl` and pipe operations like `repair()` (closes holes and fixes non-manifold edges), `decimate()` or `all_quads=true` quad retopology (cuts triangle counts cleanly), UV atlas packing, PBR/Normal/ORM map baking, LOD generation (`LOD1`/`LOD2`), and `decompose()` (builds convex `UCX_*` collision hulls).
3. **Batch-process whole asset folders:** Run `hullyeah batch` across an entire directory of props—measured at **369–400 meshes/second** (~2.7 ms per mesh) on multi-core CPUs, with optional Apple Metal GPU baking up to 4096².
4. **Export compact game files:** Outputs quantized `.glb` (~2× smaller for fast web game downloads), `.usdz`, plus physics formats (MJCF, URDF, OpenUSD) and diagnostic clay/zebra PNG renders.

## How it fits with other tools

Use **Hullyeah** on *any* 3D asset—whether it came from **[Sculta](https://directedgames.com/tools/sculta/)**, ComfyUI, Meshy, or a photogrammetry scan—before rigging it in **[BoneDry](https://directedgames.com/tools/bonedry/)** or dropping it into Three.js, Godot, Unity, or Unreal.

## Quick start & links

- **Docs & benchmarks:** https://wrong.systems/hullyeah/
- **GitHub:** https://github.com/wrong-nebula/hullyeah
