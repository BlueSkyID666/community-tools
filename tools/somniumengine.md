---
title: SomniumEngine (Terrain Clipmaps)
tagline: Rust dual-stack toroidal terrain material clipmap system caching nested 1024x1024 shading rings around the camera.
kind: library
category: worlds-terrain
tags:
- terrain-lod
- clipmaps
- virtual-texturing
- rust
- open-world
- shaders
- terrain
license: Apache-2.0
repo_url: https://github.com/ReanSchwarzer1/SomniumEngine
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/ReanSchwarzer1/SomniumEngine.git
author:
  github: ReanSchwarzer1
  name: ReanSchwarzer1
  url: https://github.com/ReanSchwarzer1
agent_prompt: |
  You are helping study or port SomniumEngine's dual-stack terrain material clipmap architecture into a WebGPU/Three.js or native open-world terrain renderer.

  1. Read the upstream README and Apache-2.0 license at https://github.com/ReanSchwarzer1/SomniumEngine first.
  2. Inspect crates/somnium_renderer/src/terrain/clipmap.rs (`DETAIL_SIZE`, `DETAIL_COLD_ORDER`) for exact stack dimensions, densities, and update prioritization orders.
  3. Ask the user before adding dependencies or refactoring existing terrain splatting/displacement pipelines.
  4. Preserve the key contracts: keep material clipmaps decoupled from height/collision; use 1024x1024 toroidal pages snapped to 16-texel multiples with a 2-texel margin; roll physical offsets modulo 1024 to repaint only newly exposed L-shaped strips (splitting across texture wrap seams); bind distinct per-job uniform slots for every queued dirty rectangle; and enforce a shared per-frame texel budget (~1,048,576 texels, max 32 jobs/stack) with coarser-level fallback while finer levels stream in.
  5. Verify with a deterministic clipmap fixture: at detail level 3, confirm density = 64 texels/m and span = 16 m; shifting by 16 texels on both X and Z must expose exactly 32,512 unique texels before margin padding; verify seamless wrapping across negative world coordinates (0 crossing) and full-level invalidation on page-sized teleports.
verify_note: Reviewed ReanSchwarzer1/SomniumEngine terrain clipmap stack definitions and cold/warm update orders.
---

> Open-source project by **[ReanSchwarzer1](https://github.com/ReanSchwarzer1)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Open-world terrains with multi-layer triplanar rock, sand ripples, wetness, decals, and height-blended biomes become prohibitively expensive if every screen pixel evaluates all material layers every frame. **SomniumEngine's Terrain Material Clipmaps** solve this by baking complex terrain shading into **two toroidal stacks of nested 1024×1024 texture rings** centered around the camera—updating only the narrow L-shaped strips exposed as the player moves.

For expansive browser or native landscapes such as **Directed Desert**, caching terrain albedo, normals, and roughness in toroidal WebGPU texture arrays turns an expensive 12-layer material shader into a single clipped lookup per pixel while maintaining razor-sharp detail right under the player's feet.

## Technical Architecture & Key Source Files

SomniumEngine's clipmap layout in [`crates/somnium_renderer/src/terrain/clipmap.rs`](https://github.com/ReanSchwarzer1/SomniumEngine/blob/0824386c63f70545228995265961c05db218afaf/crates/somnium_renderer/src/terrain/clipmap.rs#L13-L37) separates near-field micro-detail from kilometer-scale macro terrain into two complementary stacks:

- **Dual Nested Stacks (`DETAIL_SIZE`):** Both stacks allocate `1024×1024` RGBA8 texture pages with density halving at each coarser level ([`DETAIL_SIZE`](https://github.com/ReanSchwarzer1/SomniumEngine/blob/0824386c63f70545228995265961c05db218afaf/crates/somnium_renderer/src/terrain/clipmap.rs#L13-L37)):
  - **8 Detail Levels:** Start at `512 texels/m` at level 0 down to `4 texels/m` at level 7, covering world spans from **2 m to 256 m** around the camera.
  - **4 Macro Levels:** Start at `4 texels/m` down to `0.5 texels/m`, covering **256 m to 2,048 m**.
- **Cold vs. Warm Update Ordering (`DETAIL_COLD_ORDER`):** [`DETAIL_COLD_ORDER`](https://github.com/ReanSchwarzer1/SomniumEngine/blob/0824386c63f70545228995265961c05db218afaf/crates/somnium_renderer/src/terrain/clipmap.rs#L42-L68) prioritizes coarse-to-fine fills (`7 → 0`) on cold start or teleport so the whole vista has valid fallback textures quickly. During normal camera movement, warm detail updates follow **`[3, 2, 1, 0, 4, 5, 6, 7]`**—sharpening mid-to-near slopes immediately without starving the mid-range transition rings.
- **Toroidal Strip Invalidation:** Each level stores its integer world-texel origin, density, wrapped physical offset (`mod 1024`), valid generation counter, and queued dirty rectangles snapped to multiples of **16 texels** with a **2-texel margin**. Moving the camera enqueues only the newly uncovered horizontal strip plus the non-overlapping vertical strip, split wherever a dirty rectangle crosses the `1024` wrap boundary.

## Integration & Implementation Playbook

1. **Decouple Material Caches From Geometry & Collision:** Keep clipmaps purely for shaded surface attributes (albedo, normal, ORM/roughness); drive vertex displacement and physics collision from your canonical heightfield so clipmap streaming stalls never affect gameplay.
2. **Snap World Origins & Wrap Toroidally:** Convert the camera's XZ ground focus into level-local texels, floor to a multiple of `16`, and center the `1024×1024` ring there. Shift physical addressing modulo `1024` using unsigned/Euclidean modulo so crossing `0` into negative world coordinates stays seamless.
3. **Budget Dirty Rectangles & Isolate Uniform Slots:** Cap total texel baking across both stacks to **1,048,576 texels/frame** (and at most 32 rect jobs per stack), splitting oversized dirty strips and carrying unfinished rectangles into the next frame. On a full-page teleport, invalidate the entire ring and fall back to a ready coarser ring until updates finish. Crucially, allocate a **dedicated uniform buffer slot for every submitted rect job**—never overwrite a shared uniform struct between back-to-back detail and macro passes in the same command buffer.
4. **Select & Blend Rings in the Terrain Fragment Shader:** Choose the finest valid clipmap level matching the surface's screen-space footprint, smoothly cross-fading across ring overlap margins to eliminate visible resolution seams.

## Performance Budget, Trade-offs & Verification

- **VRAM & Baking Allowance:** One RGBA8 plane across all 12 levels (8 detail + 4 macro, each `1024²`) uses exactly **48 MiB** (so a typical 3-plane PBR cache—albedo, normal, ORM—takes ~144 MiB before compression). The 1M-texel per-frame bake cap prevents camera rotation or sprints from blowing frame budgets, though rapid teleports will briefly display coarser macro levels while rings refill.
- **Common Pitfalls:**
  - *Dark bands when detail and macro update in the same frame:* Classic symptom of reusing one uniform buffer offset across queued compute/render passes before GPU submission.
  - *Seam tearing across negative X/Z axes:* Caused by C/JS `%` returning negative remainders instead of Euclidean modulo `((x % 1024) + 1024) % 1024`.
  - *Misleading job-count profiling:* Always track pending *texel area* and percentage coverage alongside job counts—two giant strips cost far more than ten tiny ones.
- **Verification Harness:**
  - *Level-3 geometry & strip fixture:* Confirm detail level 3 has density `64 texels/m` and world span `16 m`. Shift camera origin by `16 texels` on both X and Z and assert the two non-overlapping L-strips expose exactly **`32,512` unique texels** (`16 × 1024 + 16 × 1008`) before margin padding.
  - *Edge-case checks:* Walk smoothly across `X = 0` and `Z = 0` verifying continuous wrapped sampling; teleport by $\ge 1024$ texels and assert zero stale texels report as valid; trigger simultaneous detail + macro updates in one frame and inspect for uniform-aliasing dark bands.

## Source & Licensing

- **Repository:** [https://github.com/ReanSchwarzer1/SomniumEngine](https://github.com/ReanSchwarzer1/SomniumEngine)
- **License:** Apache-2.0 — permissive for open-source and commercial games with patent grant and standard attribution.
