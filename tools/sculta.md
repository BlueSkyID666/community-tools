---
title: Sculta
tagline: 1.7 MB native / 0.8 MB WASM pure-Rust headless 3D polyhedral & B-rep CAD engine for AI agents—CLI, WASM, and MCP server.
kind: tool
category: modeling-cad
platforms:
  - universal
  - threejs
  - godot
  - unity
  - unreal
  - rust
tags:
- 3d
- cad
- rust
- wasm
- mcp
- glb
- ai-agents
- modeling
license: GPL-3.0-or-later
repo_url: https://github.com/wrong-nebula/sculta
demo_url: https://wrong.systems/sculta/
image_url: https://raw.githubusercontent.com/wrong-nebula/sculta/main/assets/readme_hero.png
install_cmd: npx -y sculta-3d eval --strict --out model.glb script.sculta
author:
  github: wrong-nebula
  name: wrong-nebula (wrong.systems)
  url: https://wrong.systems/
verify_note: Reviewed wrong-nebula/sculta repository and wrong.systems documentation.
capabilities:
  - 3d-modeling
  - procedural-geometry
  - ocean-water
  - fluid-simulation
  - procedural-cities
  - living-cities
  - image-to-3d
search_terms:
  - 3D asset creation
  - parametric modeling
  - realistic water
  - ocean waves
  - procedural cities
  - urban environments
  - AI 3D asset generation
  - GLB pipeline
  - cad
  - rust
technology:
  - Three.js
  - Godot
  - Unity
  - Unreal Engine
  - Rust
  - WebAssembly
  - Blender
threejs_integration: ready
related:
  - triposg
  - hunyuan3d-2
  - triposr
  - blockbench
---

> Created by **[wrong-nebula](https://github.com/wrong-nebula)** · **[wrong.systems](https://wrong.systems/)**. Community tool listed on Directed Games with full attribution to wrong.systems.

## What it is for (and when you need it)

Need crisp **3D buildings, vehicles, weapons, furniture, props, or mechanical parts** created by an AI coding agent—without installing a 1 GB desktop Blender stack or watching AI-generated `bpy` scripts crash over broken vertex numbers?

**Sculta** (formerly named **Forma**) is a tiny (~1.7 MB native / ~0.8 MB WASM) pure-Rust 3D modeling engine designed specifically so AI agents and programmers can build **clean, watertight, real-world-scale 3D models** in milliseconds. Unlike image-to-3D diffusion models that can melt sharp edges or guess unseen sides, Sculta builds exact geometry from short, readable recipes—and renders 4-view studio previews automatically so you or your agent can inspect the result without even needing a GPU.

## How it is used (step by step)

1. **Run via CLI or plug into your coding agent (MCP):** You don't even need Rust installed to try it—run `npx -y sculta-3d` directly, or add `sculta-mcp` (`npx -y -p sculta-3d sculta-mcp`) to Claude Code, Cursor, or Codex.
2. **Describe shapes in short `Sculta-Pipe` scripts:** Chain readable operations (`box | bevel | shell | cut | loft | sweep | pipe | thread`) with named selectors (`top_rim`, `vertical`, `sides`) and spatial placement (`| on(base)`, `| align(...)`) instead of brittle raw math.
3. **Inspect & verify automatically:** Run `--strict` and `sculta lint` to check that parts are watertight, don't accidentally intersect, and match required dimensions, while outputting a 4-view PNG preview and dimensioned SVG blueprint in milliseconds.
4. **Export straight to your game:** Output `.glb` (with generated UVs and PBR materials) ready for Three.js, Godot, Unity, or Unreal—plus `.obj`, `.stl`, `.3mf`, and exact engineering `.step` files.

## Benchmarks & how it fits with other tools

- **~77×–89× faster** cold-start eval + GLB export than headless Blender `bpy`, using **~3.5× fewer LLM tokens** and achieving **95.5%–100% pass rates** in multi-model tests.
- **Fits the wrong.systems 3D pipeline** (and integrates into Directed Workbench): Model in **Sculta** → optimize/bake/collision-hull in **[Hullyeah](https://directedgames.com/tools/hullyeah/)** → rig & animate in **[BoneDry](https://directedgames.com/tools/bonedry/)** → render beauty shots in **[Jolteon](https://directedgames.com/tools/jolteon/)**.

## Quick start & links

- **Docs & live benchmarks:** https://wrong.systems/sculta/
- **GitHub:** https://github.com/wrong-nebula/sculta
