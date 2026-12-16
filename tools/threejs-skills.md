---
title: Three.js-Skills
tagline: 30 battle-tested Three.js 0.187 WebGPU & TSL agent skills for Claude Code, Cursor, and Codex—covering materials, lighting, Jolt driving, oceans, and ngin.
kind: skill
category: agent-guardrails
platforms:
  - threejs
  - webgpu
tags:
  - threejs
  - webgpu
  - tsl
  - agent-skills
  - jolt-physics
  - shaders
  - procedural
  - claude-code
license: MIT
engine_version: Three.js 0.187.0 (WebGPU / TSL), Jolt Physics 1.0–1.1
repo_url: https://github.com/wolffe/three.js-skills
demo_url: https://vault80.com/3d/skills/
image_url: https://raw.githubusercontent.com/wolffe/three.js-skills/master/_assets/social-preview.png
install_cmd: npx skills@latest add wolffe/three.js-skills
author:
  github: wolffe
  name: Ciprian Popescu
  url: https://github.com/wolffe
verify_note: Audited wolffe/three.js-skills MIT repository (30 Agent Skills, scripts/validate-skills.mjs, TSL modules, Jolt vehicle/character controllers, and r187 WebGPU migration notes).
agent_prompt: |
  Install selected skills from wolffe/three.js-skills (https://github.com/wolffe/three.js-skills) for my Three.js WebGPU / TSL project.

  1. Brief me first on the catalog: 30 MIT-licensed Agent Skills targeting Three.js 0.187.0 (`three/webgpu` and `three/tsl`, WebGPU-only with no WebGL fallback or GLSL strings) plus Jolt Physics WASM (`1.0.0` in `jolt-driving`, `1.1.0` in `character-kit` and `ngin`).
  2. Read `README.md`, `SKILLS_GUIDE.md`, and `skills/orchestration/threejs-director/SKILL.md` before installing anything.
  3. Ask which skills fit this project (copy only the needed skill folders rather than all 30 if the project is focused) and whether to install via `npx skills@latest add wolffe/three.js-skills`, Claude Code plugin marketplace, or manual copy into `.claude/skills/` or `.agents/skills/`.
  4. Check our project's installed `three` and `jolt-physics` versions first; flag any version mismatch (especially `jolt-physics` 1.0 vs 1.1 if combining `character-kit` and `jolt-driving`, or non-r187 TSL/lighting APIs) before copying shipped `scripts/*.js` modules into our repo.
  5. Note that a few newest r187 skills (such as `indirect-lighting`) explicitly mark their LightProbeGrid/LightMapper settings as drawn from r187 examples rather than run inside the author's demos—verify on a small scene fixture before wiring into production.
capabilities:
  - agent-skills
  - volumetric-clouds
  - weather-precipitation
  - dynamic-sky
  - foliage-vegetation
  - ocean-water
  - global-illumination
  - physics-vehicles
  - character-controller
  - procedural-cities
search_terms:
  - Three.js r187 WebGPU
  - TSL materials
  - realistic weather
  - blizzard snow rain
  - photo sky dome
  - clustered forward lighting
  - Jolt driving
  - parallax building window interiors
  - megacity facades
  - far terrain canopy ambient occlusion
  - Gerstner ocean planar reflection
technology:
  - Three.js
  - WebGPU
  - TSL
  - Jolt Physics
  - JavaScript
threejs_integration: ready
feature_compat:
  tsl-materials: native
  clustered-lighting: native
  snow-weather: native
  ocean-water: native
  indirect-lighting: experimental
related:
  - directed-lighting
  - directed-ocean
  - directed-desert
  - three-geospatial
benchmarks: "30 Three.js 0.187 WebGPU skills; 64k-flake GPU compute blizzard, 1,500+ clustered lights, 3x3 streamed Jolt terrain."
---

> Open-source Agent Skills catalog by **[Ciprian Popescu (wolffe)](https://github.com/wolffe)** under the **MIT license**. Extracted from real browser WebGPU games ([Hard Road](https://hardroad.xyz/) and [Vault 80](https://vault80.com/3d/)).

## What It Is

**Three.js-Skills** is a structured catalog of **30 specialist Agent Skills** (`SKILL.md` guides paired with drop-in ES modules and reference docs) built specifically for **Three.js 0.187.0 WebGPU (`three/webgpu`) and TSL (`three/tsl`)**—compatible with **Claude Code**, **Cursor**, **Codex**, **Windsurf**, and **Gemini CLI**.

Unlike generic prompt collections, these skills distill production engineering details and pitfalls from shipped WebGPU games (e.g., Jolt WASM memory cleanup, `LinearCurve` tire friction, `SunLight.registerNode(SunLightNode)` and `a.mix(b, t)` argument-order traps in r187, `compileAsync` re-entrancy limits, and `ClusteredLighting` silent fallback conditions) alongside copyable vanilla-JS modules with no build step required.

## Catalog Highlights (30 Skills across 9 Areas)

- **Orchestration (`skills/orchestration/threejs-director/`):** Routes multi-discipline requests to the right specialist skills in dependency order (scale → sky/light → geometry → materials → cover → weather → player/vehicles) and documents cross-skill conflicts.
- **TSL Materials (`skills/materials/`):** Parent `tsl-materials` plus `glass`, `metal`, `paint`, `rust`, `water`, `material-composition`, and `interior-mapping` (ships `windowMaterial.tsl.js` for layered-parallax building interiors on flat panes).
- **Lighting & GI (`skills/lighting/`):** `lighting` (fixture vs. emission discipline and r187 `ClusteredLighting` Forward+ setup for 1,000+ point/spot lights) and `indirect-lighting` (r187 `LightProbeGrid` and `LightMapper` workflows).
- **Outdoor Kits (`skills/outdoor/`):**
  - `photo-sky` — Equirectangular photo sky dome with exact ACES inverse blending and PMREM bake gating (`photo-sky.tsl.js`).
  - `snow-weather` — 64k-flake GPU compute toroidal blizzard + weather spell scheduler (`blizzard.tsl.js`, `weather-spells.js`).
  - `ocean-water` — Camera-following Gerstner sea sheet, baked seabed tile, Beer-Lambert depth, shore foam, and `PlanarReflection` mirror (`ocean.tsl.js`, `planar-reflection.js`).
  - `card-grass` & `far-shade` — Per-tile instanced grass cards and a toroidal height/canopy atlas replacing far shadow cascades.
- **Character & Vehicle Physics (`skills/character/`, `skills/physics/`):**
  - `character-kit` (4 children: walking, camera, input, procedural figure) built on Jolt 1.1.0 `CharacterVirtual`.
  - `jolt-driving` — Full Jolt `VehicleConstraint` kit (`jolt-world.js`, `jolt-vehicle.js`, `jolt-towing.js`) with 3×3 streamed heightfield colliders, budgeted body retirement, per-surface slip curves, and swing-twist trailer towing with overrun braking.
- **Geometry, Environments & Full Engine (`skills/geometry/`, `skills/environments/`, `skills/engine/ngin/`):** `procedural-geometry`, `pipes`, `greenhouse`, `signage`, `engineered-environments`, `station-maglev`, `megacity`, plus `ngin` (a complete no-bundler WebGPU + Jolt game engine with a worker-meshed chunk-streamed voxel world example and `references/three-r187-notes.md`).

## Quick Start

Install selectively with the `skills` CLI (works for Claude Code, Cursor, Codex, Gemini CLI, and others):

```sh
npx skills@latest add wolffe/three.js-skills
```

Or install as a Claude Code plugin (`/threejs-skills:<name>`), or copy only the skill folders you need into `.claude/skills/` or `.agents/skills/`:

```sh
git clone https://github.com/wolffe/three.js-skills.git
cp -r three.js-skills/skills/orchestration/threejs-director /path/to/project/.agents/skills/
cp -r three.js-skills/skills/materials/tsl-materials /path/to/project/.agents/skills/
```

Run `node scripts/validate-skills.mjs` inside a clone to verify skill frontmatter, 500-line limits, local links, and router coverage.

## Trade-offs & Caveats

- **WebGPU-only stance:** Skills assume `three/webgpu` + `three/tsl` on Three.js `0.187.0` with no WebGL2 fallback and no GLSL strings.
- **Jolt version split:** `jolt-driving` targets `jolt-physics` `1.0.0` (`wasm-compat`) while `character-kit` and `ngin` target `1.1.0`; if combining them in one project, initialize a single Jolt world and test both adapters against one pinned Jolt version.
- **Experimental r187 notes:** Newer r187 skills such as `indirect-lighting` transparently note where settings are adapted from Three.js r187 examples rather than already run in the author's games—test them on an isolated scene first.

## Links

- **Source Repository:** https://github.com/wolffe/three.js-skills
- **Skills Catalog & WebGPU Demos:** https://vault80.com/3d/skills/
- **Example Game (Hard Road):** https://hardroad.xyz/
- **License:** MIT
