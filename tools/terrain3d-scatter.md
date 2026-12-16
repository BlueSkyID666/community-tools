---
title: Terrain3D Scatter
tagline: Native C++ GDExtension for Godot 4 Terrain3D adding procedural object scattering, auto-LODs/impostors, non-destructive sculpting, roads, and rivers.
kind: plugin
category: worlds-terrain
platforms:
  - godot
  - cpp
tags:
  - godot
  - terrain3d
  - gdextension
  - foliage
  - scatter
  - procedural
  - rivers
  - cpp
license: MIT
engine_version: Godot 4.7+, Terrain3D 1.1.0
repo_url: https://github.com/aL1-robot/terrain3d_scatter
demo_url: https://www.youtube.com/watch?v=0Hy7uEvVCUE
image_url: ""
install_cmd: Download terrain3d_scatter-<version>.zip from GitHub Releases and copy addons/terrain3d_scatter into your Godot project's addons/ next to terrain_3d
author:
  github: aL1-robot
  name: aL1-robot
  url: https://github.com/aL1-robot
verify_note: Reviewed aL1-robot/terrain3d_scatter MIT C++ GDExtension for Godot 4.7+ and Terrain3D 1.1.0, including worker-threaded 32m cell scattering, baked impostors, streaming foliage/collision, and road/river carving.
agent_prompt: |
  Help me install and configure aL1-robot/terrain3d_scatter (https://github.com/aL1-robot/terrain3d_scatter) in my Godot 4 + Terrain3D project.

  1. Brief me first on Terrain3D Scatter: MIT-licensed native C++ GDExtension requiring Godot 4.7+ and Terrain3D 1.1.0, prebuilt for Windows/Linux x86_64 (no prebuilt macOS binary; Forward+ or Mobile required for the river shader).
  2. Before writing any `.tscn` scene or `.gd` setup scripts, inspect `project.godot` and `addons/terrain_3d` to verify the Godot version, renderer, existing Terrain3D node/data paths, and asset meshes so mismatched versions or locked GDExtension binaries never break the project.
  3. Remind me to close the Godot editor before copying or updating `addons/terrain3d_scatter` from a GitHub Release archive (not GitHub's source ZIP) next to `addons/terrain_3d`, or ask if I want to build from source with SCons.
  4. Ask before modifying scene trees or overwriting existing `ScatterProfile` / `TerrainArea` / `TerrainPath` resources.
  5. Use `addons/terrain3d_scatter/example_setup.gd` as reference to wire up an initial `TerrainScatter` + `TerrainArea` + `ScatterProfile`, then verify the Output panel logs `Terrain3D Scatter <version>` with no warnings.
capabilities:
  - foliage-vegetation
  - procedural-terrain
  - wind-simulation
  - lod-impostors
  - rivers-roads
search_terms:
  - procedural foliage scattering
  - impostor LODs
  - Godot terrain vegetation
  - roads and rivers
  - open world biome scatter
technology:
  - Godot
  - C++
  - GDExtension
threejs_integration: reference
feature_compat:
  godot-terrain3d: native
  impostor-baking: requires-port
related:
  - living-trees
  - directed-desert
  - hydraulic-erosion
  - scatter
benchmarks: "Worker-threaded 32m cell scattering directly into Terrain3D native instancer with baked impostors."
---

> Open-source GDExtension by **[aL1-robot](https://github.com/aL1-robot)** under the **MIT license**.

## What It Does

**Terrain3D Scatter** is a native C++ GDExtension for **Godot 4** and **[Terrain3D](https://github.com/TokisanGames/Terrain3D)** that adds rule-based procedural scattering, automatic LODs & baked impostors, non-destructive terrain sculpting/painting, roads, and rivers—without raycasts or runtime scene-node overhead.

It reads Terrain3D's height and control maps directly, generates instances per 32 m cell on worker threads, and writes them straight into Terrain3D's native instancer storage so exported games don't even need a scatter node at runtime (while dense layers like grass can stream around the camera with constant memory).

## Key Features

- **Rule-Based & Ecological Placement**: Filter layers by density, slope, height, texture, and noise with inter-layer avoid/attract rules, clumping, canopy shade, wet hollows/dry ridges, and forest-edge transitions.
- **Automatic LODs & Baked Impostors**: Generates simplified LOD levels and depth/lighting-aware impostors per mesh with screen-error switch distances, plus instant wind parameters (bend, flutter, gusts, or Sky3D direction) without re-scattering.
- **Non-Destructive Areas & Terrain Shaping**: `TerrainArea` nodes support `Scatter`, `Hole` (with soft feathered perimeters), `Protect terrain`, `Patch`, and `Paint` modes, plus automatic mounds, flattening, and canopy-shaped leaf-litter ground paint.
- **Roads, Rivers & Streaming Collision**: `TerrainPath` carves channels, paints textures, generates road/water meshes with a river shader and experimental 2D flow simulation; `TerrainCollider` streams physics collisions around the player with zero scene nodes.

## Requirements & Installation

- **Godot:** `4.7+` (tested on 4.7.2 and 4.8-rc1)
- **Terrain3D:** `1.1.0`
- **Platforms:** Prebuilt Windows x86_64 and Linux x86_64 binaries (build via `scons` for other targets); Forward+ or Mobile required for the river water shader.

1. Install **Terrain3D** in `addons/terrain_3d`.
2. Close Godot, download `terrain3d_scatter-<version>.zip` from GitHub **Releases** (not the source ZIP), and copy `addons/terrain3d_scatter` into `addons/`.
3. Reopen Godot—the GDExtension registers automatically (no plugin toggle needed).

## Links

- **Source Repository & Releases:** https://github.com/aL1-robot/terrain3d_scatter
- **Video Demo:** https://www.youtube.com/watch?v=0Hy7uEvVCUE
- **License:** MIT
