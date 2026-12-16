---
title: Living Trees (Living Forest)
tagline: Three.js library and WebGL 2 studio simulating wind, branch bending, 100-year tree growth, and individual leaf contact across four species.
kind: library
category: worlds-terrain
platforms:
  - threejs
  - webgl
  - universal
tags:
  - threejs
  - webgl
  - trees
  - foliage
  - wind
  - physics
  - vegetation
  - procedural
license: Unspecified
engine_version: Three.js >=0.171.0 <0.172.0, WebGL 2
repo_url: https://github.com/lovisdotio/living-trees
demo_url: https://living-forest.vercel.app/
image_url: https://raw.githubusercontent.com/lovisdotio/living-trees/main/evidence/drift-maple.jpg
install_cmd: git clone https://github.com/lovisdotio/living-trees.git && cd living-trees && python3 -m http.server 8072 --bind 127.0.0.1
author:
  github: lovisdotio
  name: lovisdotio
  url: https://github.com/lovisdotio
verify_note: Reviewed lovisdotio/living-trees Three.js library (forest/, lib/tree.js), WebGL 2 studio demos, and Node test suite; noted no root repository LICENSE file (lib/LICENSE covers bundled Three.js only).
agent_prompt: |
  Help me evaluate or integrate lovisdotio/living-trees (Living Forest, https://github.com/lovisdotio/living-trees) for a Three.js / WebGL 2 project.

  1. Brief me first on the repository, its Three.js peer version (`>=0.171.0 <0.172.0`), and IMPORTANTLY flag that the repository currently has no root LICENSE file (`lib/LICENSE` only covers bundled Three.js under MIT)—ask me to confirm licensing with the author before copying or bundling code into a commercial game.
  2. Read `README.md`, `FOREST.md`, `GROWTH.md`, and `examples/minimal/main.js` before touching any project files.
  3. Before modifying scene or foliage code, check our scene's Three.js version, world units (SI meters, Y-up), draw-call/leaf-instance budget, and shared wind vector contract so integrating `forest/index.js` or headless `lib/tree.js` does not break our build or frame budget.
  4. Ask whether I want to run the local WebGL 2 studio (`python3 -m http.server 8072 --bind 127.0.0.1`) and Node tests (`npm install && npm test`), or wire the headless simulation module (`lib/tree.js`) into an existing scene.
  5. Verify determinism and performance by running `npm test` and checking frame times across species presets (red maple, English oak, silver birch, weeping willow).
capabilities:
  - foliage-vegetation
  - wind-simulation
  - procedural-trees
  - leaf-physics
search_terms:
  - realistic vegetation
  - wind blown trees
  - procedural trees
  - swaying leaves
  - forest wind simulation
technology:
  - Three.js
  - WebGL
  - JavaScript
threejs_integration: adaptation
feature_compat:
  threejs-webgl: native
  webgpu-tsl: requires-port
  headless-simulation: native
related:
  - ez-tree
  - procthreetree
  - directed-desert
  - threejs-skills
benchmarks: "Pure ES modules with worker-audited leaf contact resolution across 4 tree species."
---

> Open-source study and library by **[lovisdotio](https://github.com/lovisdotio)**. Listed in the Directed Games open-source toolkit with full upstream attribution. **License note:** The repository has no root `LICENSE` file (`lib/LICENSE` covers the bundled Three.js core under MIT); confirm licensing with the author before bundling code in commercial projects.

## What It Does

**Living Trees (Living Forest)** is a Three.js library and WebGL 2 interactive studio for physically grounded tree growth, wind response, branch bending stress, and individual leaf-to-leaf contact across four species presets: **red maple**, **English oak**, **silver birch**, and **weeping willow**.

Unlike static billboard trees or simple vertex-shader sine sway, Living Trees models articulated multi-order woody branches with real wood modulus/inertia, travelling wind gusts, 100-year geometric growth playback, and worker-verified blade contact resolution—while remaining pure ES modules with zero build step required to run locally.

## Key Features & Architecture

- **Four Species with Sculpted Bark & Foliage**: Red maple, English oak, silver birch, and weeping willow with procedural bark relief (from root flare to branch collars), individual folded blades with branching veins, backlight transmission, and alpha shadow-map casting.
- **100-Year Growth Playback & Bare-Branch Inspection**: Scrub through a century of self-organizing canopy growth while wind continues driving the leaves, or toggle **Bare** / **Stress** (MPa root bending stress) / **Wire** / **Contacts** views.
- **Leaf-to-Leaf Contact Solver**: Isolates contacting leaf pairs on a twig, computes angular hinge corrections, and runs background Web Worker intersection audits (`lib/check-worker.js`, `lib/surface-audit.js`).
- **Headless Simulation Core (`lib/tree.js`)**: Runs without a DOM or canvas using SI units and Three.js math classes, with TypeScript definitions (`forest/index.d.ts`), a minimal integration example (`examples/minimal/main.js`), and a full Node test suite (`npm test`).

## Quick Start

```sh
git clone https://github.com/lovisdotio/living-trees.git
cd living-trees
python3 -m http.server 8072 --bind 127.0.0.1
```

Then open `http://127.0.0.1:8072/forest.html?flight=growth`, `forest.html?flight=drift`, or `lamina.html`. Run `npm install && npm test` to execute the Node physics and contact verification suite.

## Links

- **Live Demo:** https://living-forest.vercel.app/
- **Source Repository:** https://github.com/lovisdotio/living-trees
