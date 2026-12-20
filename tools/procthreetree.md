---
title: "ProcThreeTree"
tagline: "Three.js procedural tree growth engine with stable quasi-random limb emergence and octahedral hemisphere impostor atlas capture."
kind: library
category: worlds-terrain
platforms:
  - threejs
  - webgl
  - webgpu
tags:
  - threejs
  - procedural-trees
  - foliage
  - impostors
  - lod
  - vegetation
  - webgl
license: "MIT"
repo_url: "https://github.com/SamG-Coder/ProcThreeTree"
demo_url: ""
image_url: https://raw.githubusercontent.com/SamG-Coder/ProcThreeTree/main/docs/images/scene-designer.webp
install_cmd: "git clone https://github.com/SamG-Coder/ProcThreeTree.git && cd ProcThreeTree && npm install"
author:
  github: "SamG-Coder"
  name: "SamG-Coder"
  url: "https://github.com/SamG-Coder"
agent_prompt: |
  Before integrating or porting procedural vegetation and impostors from `SamG-Coder/ProcThreeTree`, read the upstream `README.md` and `LICENSE` (MIT).

  Inspect both core modules:
  1. **Procedural tree growth**:
     - `src/grow.js#L132-L172` (`leafRand`)
     - `src/grow.js#L1303-L1332` (`rank`)
  2. **Hemisphere impostor atlas capture**:
     - `src/impostor.js#L12-L38` (`captureDirection`)
     - `src/impostor.js#L39-L64` (`atlasInfo`)
     - `src/impostor.js#L138-L184` (`cursor`)

  Then integrate or port these Three.js vegetation systems into the target game repo:
  1. Ask the user before adding packages or overwriting existing environment/foliage files.
  2. Keep wood-structure RNG streams strictly isolated from foliage RNG streams (`leafSeed = structureSeed + 893`) and seed each candidate branch `i` independently (`base + 104729 * (i + 1)`) using rank `fract(0.754877666 * i) <= 0.22 + 1.6 * development` so growing trees or tuning leaf density never mutates existing branch geometry.
  3. Capture hemisphere octahedral impostor atlases (`g in 3..13`, tiles `32..1024 px`) incrementally across frames via a persistent cursor, restoring renderer target, clear state, and XR flags inside `try/finally` even on cancellation, and padding tile borders for bleed-free mipmaps.
  4. Verify with deterministic fixtures: at `development = 0` candidate `0` opens while `1` stays closed, at `0.5` both open with identical candidate-0 RNG sequences, doubling leaf density leaves branch transforms byte-identical, and a `3x3` zero-yaw impostor capture places the center tile straight up (`+Y`), corners on the horizon, and leaves renderer state spotless after mid-capture cancellation.
verify_note: "Reviewed SamG-Coder/ProcThreeTree src/grow.js deterministic branch/leaf seeding and src/impostor.js hemisphere atlas capture at commit b50623b."
capabilities:
  - foliage-vegetation
  - procedural-trees
  - wind-simulation
search_terms:
  - procedural trees
  - forest generation
  - tree meshes Three.js
technology:
  - Three.js
  - TypeScript
threejs_integration: ready
related:
  - ez-tree
  - living-trees
  - directed-desert
---

> Open-source project by **[SamG-Coder](https://github.com/SamG-Coder)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Forests in browser 3D games break down in two predictable ways: tweaking leaf density or animating tree growth accidentally shifts PRNG calls and causes entire limbs to pop into different shapes, and rendering thousands of high-poly crowns crushes WebGL/WebGPU fill rate beyond mid-range. **ProcThreeTree** addresses both in clean Three.js JavaScript—pairing a **growth-stable procedural tree builder** (where every candidate limb owns an isolated seed) with an **incremental octahedral hemisphere impostor baker** that turns distant trees into crisp directional billboard atlases without stalling frames.

For Directed Games creators populating **Directed Workbench** landscapes, **Directed Desert** oases, or sprawling Three.js/WebGPU open worlds, ProcThreeTree delivers deterministic botanical silhouettes up close and lightweight multi-angle impostors toward the horizon.

## Technical Architecture & Key Source Files

### 1. Deterministic Growth-Stable Procedural Tree Generation

ProcThreeTree treats branch candidates as fixed-index slots rather than a sequential stream of active limbs, ensuring temporal growth and foliage LOD changes never perturb existing trunks or boughs.

- **Isolated structure vs. foliage RNG streams**: [`src/grow.js#L132-L172`](https://github.com/SamG-Coder/ProcThreeTree/blob/b50623b6e55085abba9e2a9d97c7e3e65eb26c4c/src/grow.js#L132-L172) (`leafRand`) bifurcates every woody specimen into a structure PRNG initialized from `specimenSeed` and an independent foliage PRNG offset by `+893`. Adjusting leaf cluster counts, skipping leaves for winter/LOD variants, or changing shader density never consumes a single sample from the branch skeleton stream.
- **Quasi-random candidate emergence & phyllotaxis azimuth**: [`src/grow.js#L1303-L1332`](https://github.com/SamG-Coder/ProcThreeTree/blob/b50623b6e55085abba9e2a9d97c7e3e65eb26c4c/src/grow.js#L1303-L1332) (`rank`) evaluates each candidate branch `i` against the quasi-random threshold `fract(0.754877666 * i) <= 0.22 + 1.6 * development`, deriving its local structure seed directly as `base + 104729 * (i + 1)` (and local leaf seed `+ 893`). Because candidate `i`'s seed depends only on `i` rather than how many earlier buds opened, trees grow smoothly over time without limb popping. Untiered branch azimuths advance by the golden angle (`2.39996 rad`) plus a shared offset and `+/-0.44 rad` jitter to eliminate artificial ring stacking.

### 2. Octahedral Hemisphere Tree Impostor Capture

To render dense forests at 60+ FPS, ProcThreeTree bakes directional color and surface-attribute atlases around the exact same tree crown and spreads render passes across frames.

- **Hemisphere octahedral view mapping**: [`src/impostor.js#L12-L38`](https://github.com/SamG-Coder/ProcThreeTree/blob/b50623b6e55085abba9e2a9d97c7e3e65eb26c4c/src/impostor.js#L12-L38) (`captureDirection`) maps atlas tile `(i, j)` in a `g x g` grid (`g in [3, 13]`, tile sizes `32..1024 px`, plus single-view billboard exception) onto hemisphere coordinates `x = (i + j) / (g - 1) - 1`, `z = (i - j) / (g - 1)`, `y = max(0, 1 - |x| - |z|)`, normalizes the direction, and applies configured yaw. Each capture camera orbits at `2 * boundingRadius` from the crown center, switching camera `up` to signed `Z` near straight-down zenith views to prevent basis degeneracy.
- **Atlas metadata & amortized incremental baking**: [`src/impostor.js#L39-L64`](https://github.com/SamG-Coder/ProcThreeTree/blob/b50623b6e55085abba9e2a9d97c7e3e65eb26c4c/src/impostor.js#L39-L64) (`atlasInfo`) and [`src/impostor.js#L138-L184`](https://github.com/SamG-Coder/ProcThreeTree/blob/b50623b6e55085abba9e2a9d97c7e3e65eb26c4c/src/impostor.js#L138-L184) (`cursor`) track persistent capture state (`center`, `radius`, `grid`, `tileSize`, `yaw`, alpha convention, and paired color/surface atlas handles) so capturing `g^2` orthographic tiles can advance one or a few views per frame via a cursor and publish the completed atlas atomically.

## Integration & Implementation Playbook

Key contracts to preserve when integrating into Three.js or porting to WebGPU/custom engines:

- **Fixed candidate capacity vs. live count**: Keep candidate count constant across growth levels so `u = (i + 0.5 + 0.32 * j) / count` and candidate seeds remain invariant. Separate bark and leaf vertex buffers, preserving per-branch wind pivot anchors and bounding spheres through buffer packing.
- **Impostor capture state hygiene**: Capture every tile of an atlas from the exact same static tree pose and bounding radius. Always restore the renderer's active render target, cube face, mip level, clear color/alpha, and WebXR flag inside a `try/finally` block—even if a progressive bake is cancelled mid-way.

Implementation steps:

1. **Generate trunk & recursively attached tapered limbs**: Trace a trunk centerline, transport parallel-transported ring frames along arc length, place candidate limbs along parent curves using golden-angle azimuths blended upward, connect adjacent ring vertices with consistent winding, and attach instanced leaf cards in local branch space strictly from `leafRand`.
2. **Pack reusable typed geometry buffers**: Write bark and foliage into separate `BufferGeometry` streams, tapering radial segment counts on twigs while keeping total segment budgets capped.
3. **Bake hemisphere impostor atlases progressively**: For view `k` (`col = k % g`, `row = floor(k / g)`), clear the offscreen target to transparent alpha, render a bounds-fitting orthographic projection of unlit/lighting-independent albedo + normal/surface channels, and blit into the atlas cell. Generate tile-padded mipmaps to stop neighboring silhouettes from bleeding across UV borders.
4. **Shade & crossfade distant proxies**: Transform the camera view vector into tree-local space, select the nearest stored capture direction(s) via maximum dot product (sampling with half-texel inset), and crossfade from full geometry to impostor only where bounding silhouettes and depth agree.

## Performance Budget, Trade-offs & Verification

- **Geometry & VRAM budget**: A single limb with `S` longitudinal segments and `R` radial sides uses `(S + 1) * R` ring vertices (before UV seam splits) and `2 * S * R` triangles; budget forests by capping total segments per species and sharing leaf card geometry. For impostors, `ProcThreeTree` estimates `8` persistent bytes per atlas pixel (paired color + surface maps): a `5 x 5` grid of `256 x 256` tiles uses **12.5 MiB** before mipmaps and temporary capture targets—budget atlas count per species carefully before increasing grid size `g`.
- **Common pitfalls**:
  - *Inter-cell alpha bleed*: Standard hardware mipmapping averages across tile edges; generate tile-aware padded mip chains and inset UV lookups by half a texel.
  - *Lighting mismatch at LOD swap*: Baking directional sunlight into the albedo atlas clashes when the scene sun rotates; store albedo + view-space/world-space normals and shade impostors dynamically with the live sun vector.
  - *Synchronized wind sway*: Over-quantized per-branch wind phase attributes make neighboring limbs move in lockstep; keep sufficient phase precision across packed buffers.
- **Verification checks**:
  - *Growth & foliage-isolation fixture*: At `development = 0`, verify candidate `0` opens (`rank = 0 <= 0.22`) while candidate `1` (`rank = 0.754877666`) stays closed; at `development = 0.5` (`threshold = 1.02`), verify both open and confirm candidate `0` receives the exact same local random sequence. Double leaf density with the same seed and assert a byte-identical hash of all branch attachment transforms.
  - *Impostor `3 x 3` capture fixture*: With `g = 3` and `yaw = 0`, assert tile `(1, 1)` points straight up (`(0, 1, 0)`) and the four corners lie on the horizon (`y = 0`). Bake 1 view per frame vs. all 9 in one batch and verify identical atlas contents and bounds; cancel a progressive bake halfway through and assert renderer target, clear color, and XR mode remain completely unchanged.

## Source & Licensing

- **Repository**: [https://github.com/SamG-Coder/ProcThreeTree](https://github.com/SamG-Coder/ProcThreeTree)
- **License**: `MIT` — permissive open-source license allowing direct Three.js integration and WebGPU shader porting with attribution.
