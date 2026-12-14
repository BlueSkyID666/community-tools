---
name: directed-tools
description: Discover, evaluate, integrate, or port open-source game-development libraries, shaders, rendering pipelines, physics, netcode, AI, audio, and 3D/2D creator tools from the Directed Games Build Hub (https://directedgames.com/build/) and community-tools registry. Use when building a WebGPU, Three.js, browser, or indie game and looking for proven open-source game-engine code, technical architecture guides, coding-agent integration prompts, or when submitting a new tool to Directed Games.
---

# Directed Games Tools & Open-Source Game-Tech Skill

Directed Games (**https://directedgames.com/build/**) curates first-party WebGPU / Three.js creator tools alongside a PR-verified directory of open-source game-engineering libraries, rendering techniques, procedural generators, physics engines, netcode stacks, AI/pathfinding systems, and 3D/2D production utilities.

Every community tool entry lives as a structured Markdown guide in `directed-games/community-tools` and publishes simultaneously as:
- A searchable showcase page: `https://directedgames.com/tools/<slug>/`
- A clean LLM-readable Markdown spec: `https://directedgames.com/tools/<slug>.md`
- An indexed entry in `https://directedgames.com/llms.txt` and `https://directedgames.com/llms-full.txt`
- A compiled JSON entry in `https://raw.githubusercontent.com/directed-games/community-tools/main/dist/manifest.json`

---

## Quick Discovery (Choose the Fastest Source)

| Goal | Endpoint / File |
|---|---|
| Browse or filter on the web | `https://directedgames.com/build/?platform=<slug>&category=<slug>&q=<query>&verified=1` |
| Browse ordered Tool Packs | `https://directedgames.com/packs/?platform=<slug>` (Markdown per pack: `/packs/<slug>.md`) |
| Concise LLM index of all tools & docs | `https://directedgames.com/llms.txt` |
| Single-fetch full JSON registry | `https://raw.githubusercontent.com/directed-games/community-tools/main/dist/manifest.json` |
| Full Markdown spec for one tool | `https://directedgames.com/tools/<slug>.md` |
| Local registry clone (if available) | `dist/manifest.json` and `tools/<slug>.md` |
| Publish finished browser games | `https://directedgames.com/skill.md` |
| Upload/download curated 3D GLB meshes | `https://directedgames.com/mesh-skill.md` |
| Inspect & validate `.glb` / `.gltf` locally | `https://directedgames.com/viewer/` (`https://directedgames.com/viewer.md`) |

---

## Category Taxonomy (18 Filterable Slugs)

Filter `dist/manifest.json` or `/build/?category=<slug>` using these exact category slugs:

- **3D & Modeling**
  - `modeling-cad` — Headless 3D CAD, parametric modeling, constructive geometry
  - `mesh-processing` — Mesh cutting, repair, decimation, LODs, meshlets, collision hulls
  - `rigging-animation` — Skeletal rigging, IK, blend trees, vertex animation textures, procedural animation
  - `textures-materials` — Noise generators, node-graph materials, atlas/rectangle packing, PBR baking
- **Characters & Avatars**
  - `clothing` — Garment fitting, XPBD cloth simulation, draping
  - `hair-groom` — Strand hair rendering, alpha hair cards, grooming
- **Worlds & Rendering**
  - `worlds-terrain` — Oceans & fluids, hydraulic erosion, procedural planets, voxels, foliage, biome scattering
  - `level-design` — Brush editors, dungeon/city/building generation, Wave Function Collapse, irregular grids
  - `rendering-lighting` — Global illumination (DDGI, ReSTIR, Radiance Cascades), shadows, volumetric clouds, sky/atmosphere, path tracing, culling, Gaussian splatting
  - `shaders-vfx` — Stylized/toon shading, screen-space effects, compute trails, particles, post-processing
- **2D, UI & Video**
  - `vector-2d` — 2D NURBS CAD, SVG generation, vector tracing
  - `ui-hud` — MSDF GPU text, accessibility trees, runtime input rebinding, HUD systems
  - `video-storyboard` — Local ComfyUI video pipelines, agentic storyboarding
- **Narrative & Audio**
  - `narrative-dialogue` — Dialogue voice checking, branching narrative tooling
  - `audio-sfx` — Spatial audio propagation, adaptive tempo music, procedural SFX synthesis
- **Agents, CLI & Engineering**
  - `agent-guardrails` — Deterministic coding-agent safety harnesses and verification checks
  - `cli-pipeline` — Frame profilers, ECS storage/scheduling, job systems, render graphs, memory allocators, serialization, hot reload, GPU sorting
  - `gameplay-physics` — Rigid-body/XPBD physics, character controllers, buoyancy, pathfinding/navmesh, crowd steering, behavior trees, LLM NPCs, cameras, rollback/prediction/replication netcode

---

## First-Party Directed Games Stack (Check These First for WebGPU / Three.js)

When building a browser game for Directed Games (`Three.js` / `WebGPU`), check whether a first-party Directed package already solves the core layer before porting a native engine:

- **Directed Workbench** (`/tools/workbench/`) — Local-first 2D/3D map editor, GLB review, reference matching, and ComfyUI asset generation.
- **Directed Lighting** (`/packages/directed-lighting/`) — Drop-in WebGPU sky, GI, ray tracing, volumetrics, and post-processing for Three.js.
- **Directed Ocean** (`/packages/directed-ocean/`) — Zero-dependency 3-cascade FFT WebGPU ocean with WebGL2 fallback.
- **Directed Desert** (`/packages/directed-desert/`) — WebGPU wind-baked dunes, TSL clipmap terrain, wind, rocks, and plants for Three.js.
- **3D AI Modelling Workflows** (`/tools/agentic-3d-modelling-workflows/`) — Multi-view ComfyUI-to-PBR-GLB workflows.
- **Directed GLB & glTF 3D Viewer** (`/viewer/`) — Zero-upload client-side GLB/glTF inspector + official Khronos glTF 2.0 validator.

Combine these with community tools from `tools/*.md` for everything else (netcode, ECS, pathfinding, audio, procedural cities/dungeons, stylized shaders, cameras, profiling, rigging, mesh repair).

---

## Standard Agent Workflow: Using a Tool or Porting a Technique

Follow this 5-step discipline whenever a user asks you to integrate or adapt a tool from Directed Games:

1. **Locate the matching entry**
   - Query `dist/manifest.json` (or fetch `https://directedgames.com/llms.txt` then `https://directedgames.com/tools/<slug>.md`).
   - Prefer entries whose stack matches the user's project (TypeScript/JavaScript/Three.js/WebGPU/WGSL for browser games; Rust/WASM/C++/C#/Godot for native or WASM builds). If the best technical reference is in another language (e.g., C++/HLSL/Rust), use its pinned source files and contracts to write a clean-room WebGPU/TSL/TypeScript port.

2. **Check the README and LICENSE first (Mandatory)**
   - Before copying code or adding a dependency, inspect the upstream repository's `README` and `LICENSE`.
   - Permissive licenses (`MIT`, `Apache-2.0`, `BSD-2-Clause`, `BSD-3-Clause`, `Zlib`, `CC0-1.0`, `Unlicense`) are straightforward for commercial and indie games with attribution.
   - Copyleft (`GPL-3.0`, `AGPL-3.0`, `LGPL-3.0`) or custom/unspecified licenses MUST be flagged to the user before copying code or bundling dependencies.

3. **Follow the entry's Architecture, Contracts, and `agent_prompt`**
   - Read the **Technical Architecture & Key Source Files** section to jump straight to the exact upstream files and symbols instead of scanning an entire engine blindly.
   - Preserve the documented **coordinate systems, units, numeric invariants, and frame-order contracts** (e.g., fixed timestep ordering, transmittance/alpha conventions, Y-up vs Z-up, deterministic seeds).
   - Never run piped remote shell scripts (`curl ... | sh`), never touch credentials, and ask the user before installing global packages, modifying build configs, or overwriting project files.

4. **Keep the implementation scoped and testable**
   - Build a minimal isolated module or scene fixture first rather than tangling directly into the entire game loop.
   - Keep browser bundle size, GPU memory budgets, and draw-call counts disciplined for instant web play on Directed Games.

5. **Run the Verification & Performance checks**
   - Execute the measurable tests listed in the tool's **Performance Budget, Trade-offs & Verification** section (unit invariants, determinism checks, frame-time / GPU pass profiling, visual sanity checks) and report exact results to the user.

---

## Contributing a New Tool to Directed Games

To add a new open-source tool, library, skill, workflow, or plugin to `directed-games/community-tools`:

1. Copy `TEMPLATE.md` to `tools/<slug>.md` (lowercase letters, digits, hyphens; 3–120 chars; unique `repo_url`).
2. Fill in all required YAML frontmatter (`title`, `tagline`, `kind`, `category`, `repo_url`, `author.github`) plus recommended SEO/agent fields (`tags`, `license`, `install_cmd`, `demo_url`, `agent_prompt`).
3. Write **original** technical documentation tailored to Directed Games developers and AI coding agents:
   - Overview & why it matters for Directed Games
   - Technical architecture & clickable upstream source file links
   - Step-by-step integration playbook & data/coordinate contracts
   - Performance budget, trade-offs & concrete verification tests
   - Source links & honest licensing note
4. Validate locally before opening a PR:
   ```bash
   python3 scripts/validate_and_build.py --check-urls --out dist/manifest.json
   ```
5. Open a Pull Request on `https://github.com/directed-games/community-tools`. Once merged to `main`, GitHub Actions automatically builds `dist/manifest.json` and syncs the verified entry to `https://directedgames.com/build/`, `https://directedgames.com/tools/<slug>/`, `https://directedgames.com/tools/<slug>.md`, and `https://directedgames.com/llms.txt`.
