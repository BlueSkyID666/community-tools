---
title: BoneDry
tagline: 1.03 MB pure-Rust/WASM headless 3D & 2D rigging, IK, XPBD cloth/hair, kinematics, and procedural animation engine for AI agents.
kind: tool
category: rigging-animation
platforms:
  - universal
  - threejs
  - godot
  - unity
  - unreal
  - rust
tags:
- 3d
- rigging
- animation
- ik
- cloth
- rust
- wasm
- mcp
license: MIT OR Apache-2.0
repo_url: https://github.com/wrong-nebula/bonedry
demo_url: https://wrong.systems/bonedry/
image_url: https://raw.githubusercontent.com/wrong-nebula/bonedry/main/assets/readme_hero.png
install_cmd: git clone https://github.com/wrong-nebula/bonedry.git && cd bonedry && cargo build --release
author:
  github: wrong-nebula
  name: wrong-nebula (wrong.systems)
  url: https://wrong.systems/
verify_note: Reviewed wrong-nebula/bonedry repository and wrong.systems documentation.
capabilities:
  - skeletal-rigging
  - animation-export
  - weather-precipitation
  - wind-simulation
  - ocean-water
  - fluid-simulation
  - hair-groom
  - character-realism
search_terms:
  - character animation
  - skeletal rigging
  - realistic weather
  - dynamic weather
  - realistic water
  - ocean waves
  - realistic hair
  - character hair
  - realistic cloth
  - garment simulation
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
  - motion-matching
  - step1x-3d
  - magicarticulate
  - make-it-animatable
---

> Created by **[wrong-nebula](https://github.com/wrong-nebula)** · **[wrong.systems](https://wrong.systems/)**. Community tool listed on Directed Games with full attribution to wrong.systems.

## What it is for (and when you need it)

Static 3D models are statues; to make a character walk, swing a weapon, wave a cape, or make a vehicle's suspension, pistons, and doors move realistically, you need **rigging** (adding a skeleton and joints) and **animation**. Traditionally that requires learning complex GUI tools like Blender Rigify, Maya, or Spine—which AI coding agents struggle to drive reliably.

**BoneDry** (`bonedry-3d`) is a **1.03 MB** pure-Rust/WASM headless rigging, kinematics, cloth, and procedural animation engine built specifically for AI agents, game developers, and robotics. You or your agent describe skeletons, constraints, inverse kinematics (IK), cloth, and motion in a compact script (`BoneDry-Pipe`), preview an 8-frame contact sheet instantly without a GPU, and export ready-to-play animated `.glb` files.

## How it is used (step by step)

1. **Build the tiny binary or wire up MCP:** Clone and compile with `cargo build --release` (or use the WASM build), and optionally expose `bonedry mcp` to Claude Code or Cursor.
2. **Author a rig or attach to an existing mesh:** Define 3D or 2D skeletons, mechanical linkages (gears, pistons, closed loops), weapon sockets, two-hand IK, combat hitboxes, or `.bvh` motion-capture cleanup in `BoneDry-Pipe`.
3. **Skin cleanly & simulate cloth/hair:** Uses Geodesic Voxel and Center-of-Rotation (CoR) skinning (avoiding the ugly "candy-wrapper" pinching around elbows and wrists) plus 3D/2D XPBD cloth and hair simulation.
4. **Verify visually & export:** Run with `--strict` to output an **8-frame contact sheet `.png`** alongside animated `.glb`, `.mjcf`, or `.urdf` files—~39.6× faster than headless Blender `bpy`, with a 3.9M steps/sec reinforcement-learning bridge for physics-driven agents.

## How it fits with other tools

Start with a model from **[Sculta](https://directedgames.com/tools/sculta/)** (or conditioned in **[Hullyeah](https://directedgames.com/tools/hullyeah/)**), rig and animate it in **BoneDry**, and render turntables or previews in **[Jolteon](https://directedgames.com/tools/jolteon/)**.

## Quick start & links

- **Docs & benchmarks:** https://wrong.systems/bonedry/
- **GitHub:** https://github.com/wrong-nebula/bonedry
