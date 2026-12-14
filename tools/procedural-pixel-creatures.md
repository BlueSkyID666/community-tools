---
title: Procedural Pixel Creatures
tagline: C# genome-driven procedural pixel-art creature generator with parametric quadruped skeletons, analytic ellipsoid SDF rasterization, and deterministic mutation.
kind: library
category: vector-2d
tags:
  - pixel-art
  - procedural-generation
  - sprites
  - sdf
  - csharp
  - genetics
  - 2d-rendering
license: MIT
repo_url: https://github.com/idlerunner00/procedural-pixel-creatures
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/idlerunner00/procedural-pixel-creatures.git
author:
  github: idlerunner00
  name: idlerunner00
  url: https://github.com/idlerunner00
agent_prompt: |
  Study `idlerunner00/procedural-pixel-creatures` before modifying the user's project.
  1. Read the repository README and verify the MIT license terms.
  2. Inspect the genome, skeleton, and analytic rasterizer files:
     - `addons/procedural_creatures/Core/Families/QuadrupedFamily.cs` (`CreateSchema`, `Horns`, `SampleAnatomy`, `BuildAnatomy`, `HornSpec`, `LegSpec`, `Limbs`)
     - `addons/procedural_creatures/Core/Genetics/GenomeOps.cs` (`IsStreamTouched`, `Mutate`, `MutateValue`)
     - `addons/procedural_creatures/Core/Anatomy/Skeleton.cs` (`Skeleton`, `Solve`)
     - `addons/procedural_creatures/Core/Rendering/CreatureRenderer.cs` (`Profile`, `Render`, `PrepareBones`, `PreparePrimitives`, `PrepareEllipsoid`, `Sd2D`, `Front`, `RasterGroups`, `PixelsTested`, `Compose`)
  3. Ask the user whether they want to use the C# Godot addon directly or port the seeded anatomy + quadratic ellipsoid pixel-sprite rasterizer into TypeScript/Canvas/WebGPU or Unity, and confirm before overwriting files or adding dependencies.
  4. Preserve exact coordinate and rendering contracts: `+X` forward, `+Y` up, `+Z` right with ground at `Y=0`, logical pixel units, separate immutable anatomy vs. mutable pose vs. reusable scratch buffers, analytic quadratic elimination `M = Qxy - u*u^T / Qzz` with front-surface root and gradient normal, and stream-preserving mutation draws (even on locked genes).
  5. Verify with deterministic checks: render a unit sphere at view origin into a 6×6 frame centered at `(3,3)` with `+Z` light and confirm pixels `(2,2),(3,2),(2,3),(3,3)` receive index 3 and all others 0; test left overflow when `originX = 0`; and verify circular vs. ordinary float mutation plus locked-gene invariance.
verify_note: Reviewed idlerunner00/procedural-pixel-creatures C# quadruped schema, genome mutation ops, skeleton solver, and analytic ellipsoid rasterizer.
---

> Open-source project by **[idlerunner00](https://github.com/idlerunner00)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Generating hundreds of readable, multi-angle pixel-art monsters—complete with breeding, evolution, or faction mutations—is nearly impossible with hand-drawn sprite sheets alone, and naive 3D mesh downsampling usually produces muddy sub-pixel noise.

**Procedural Pixel Creatures** solves this with a pure CPU **genome → articulated skeleton → analytic 3D ellipsoid SDF → indexed pixel sprite** pipeline in C#. Instead of triangulating meshes or requiring a GPU, it projects 3D bone-bound ellipsoids analytically onto a logical pixel grid, smooth-blends overlapping body volumes, and outputs crisp palette-indexed sprites from any yaw and camera elevation. For Directed Games builders crafting creature collectors, roguelikes, or AI-directed 2D/2.5D worlds, this is a zero-GPU blueprint you can run in C# or port straight to TypeScript/WASM for browser sprite synthesis.

## Technical Architecture & Key Source Files

The pipeline decouples genetics, rest anatomy, per-frame pose solving, and indexed rasterization:

- **Archetype schema & quadruped anatomy** ([`CreateSchema`](https://github.com/idlerunner00/procedural-pixel-creatures/blob/a2207c4bd6f1be51d426684cf58f11668def7579/addons/procedural_creatures/Core/Families/QuadrupedFamily.cs#L48-L101), [`SampleAnatomy`](https://github.com/idlerunner00/procedural-pixel-creatures/blob/a2207c4bd6f1be51d426684cf58f11668def7579/addons/procedural_creatures/Core/Families/QuadrupedFamily.cs#L243-L298), [`BuildAnatomy`](https://github.com/idlerunner00/procedural-pixel-creatures/blob/a2207c4bd6f1be51d426684cf58f11668def7579/addons/procedural_creatures/Core/Families/QuadrupedFamily.cs#L393-L451), [`HornSpec`](https://github.com/idlerunner00/procedural-pixel-creatures/blob/a2207c4bd6f1be51d426684cf58f11668def7579/addons/procedural_creatures/Core/Families/QuadrupedFamily.cs#L509-L543), [`LegSpec`](https://github.com/idlerunner00/procedural-pixel-creatures/blob/a2207c4bd6f1be51d426684cf58f11668def7579/addons/procedural_creatures/Core/Families/QuadrupedFamily.cs#L574-L630)): Samples dimensionless `[0, 1]` sliders around archetype centers (e.g., canine vs. bovine proportions, weighted horn choices, digitigrade/hoofed/flat-footed stances) and builds a parent-first torso, head, horn, and limb skeleton with logical-pixel radii (`B = lerp(11, 40, size^1.05)`).
- **Stream-stable genome mutation** ([`IsStreamTouched`](https://github.com/idlerunner00/procedural-pixel-creatures/blob/a2207c4bd6f1be51d426684cf58f11668def7579/addons/procedural_creatures/Core/Genetics/GenomeOps.cs#L27-L64), [`Mutate`](https://github.com/idlerunner00/procedural-pixel-creatures/blob/a2207c4bd6f1be51d426684cf58f11668def7579/addons/procedural_creatures/Core/Genetics/GenomeOps.cs#L92-L125), [`MutateValue`](https://github.com/idlerunner00/procedural-pixel-creatures/blob/a2207c4bd6f1be51d426684cf58f11668def7579/addons/procedural_creatures/Core/Genetics/GenomeOps.cs#L127-L166)): Seeds mutation from `(suppliedSeed, parentContentHash)` and always draws `(uniform a, Gaussian b, uniform c)` per gene *before* checking lock flags—guaranteeing that locking one trait never perturbs downstream random draws for other traits. Supports quantized linear floats, wrapping circular floats (hue), integer steps, choice swaps, and booleans.
- **Hierarchical skeleton pose solver** ([`Skeleton`](https://github.com/idlerunner00/procedural-pixel-creatures/blob/a2207c4bd6f1be51d426684cf58f11668def7579/addons/procedural_creatures/Core/Anatomy/Skeleton.cs#L3-L40), [`Solve`](https://github.com/idlerunner00/procedural-pixel-creatures/blob/a2207c4bd6f1be51d426684cf58f11668def7579/addons/procedural_creatures/Core/Anatomy/Skeleton.cs#L81-L124)): Composes rest rotation, local rotation, column scaling, and translated rest offsets down the bone hierarchy, while supporting per-bone world overrides that still propagate to children.
- **Analytic ellipsoid projection & soft-union rasterizer** ([`Render`](https://github.com/idlerunner00/procedural-pixel-creatures/blob/a2207c4bd6f1be51d426684cf58f11668def7579/addons/procedural_creatures/Core/Rendering/CreatureRenderer.cs#L147-L200), [`PrepareEllipsoid`](https://github.com/idlerunner00/procedural-pixel-creatures/blob/a2207c4bd6f1be51d426684cf58f11668def7579/addons/procedural_creatures/Core/Rendering/CreatureRenderer.cs#L331-L360), [`Sd2D`](https://github.com/idlerunner00/procedural-pixel-creatures/blob/a2207c4bd6f1be51d426684cf58f11668def7579/addons/procedural_creatures/Core/Rendering/CreatureRenderer.cs#L414-L440), [`Front`](https://github.com/idlerunner00/procedural-pixel-creatures/blob/a2207c4bd6f1be51d426684cf58f11668def7579/addons/procedural_creatures/Core/Rendering/CreatureRenderer.cs#L487-L510), [`RasterGroups`](https://github.com/idlerunner00/procedural-pixel-creatures/blob/a2207c4bd6f1be51d426684cf58f11668def7579/addons/procedural_creatures/Core/Rendering/CreatureRenderer.cs#L669-L697), [`Compose`](https://github.com/idlerunner00/procedural-pixel-creatures/blob/a2207c4bd6f1be51d426684cf58f11668def7579/addons/procedural_creatures/Core/Rendering/CreatureRenderer.cs#L1322-L1335)): Eliminates view-space depth `z` from each ellipsoid's quadratic `Q = A⁻ᵀA⁻¹` to obtain an exact 2D coverage ellipse `M = Qxy - u·uᵀ / Qzz` (`u = (Qxz, Qyz)`), solves the larger depth root for the front surface, takes `normalize(Q * hit)` as the normal, smooth-blends overlapping primitives within each body group (`k = clamp(0.32R, 1.6, 4.5)` px), and quantizes into a caller-owned indexed `PixelFrame` (index `0` = background).

## Integration & Implementation Playbook

1. **Persist schemas by ID, not positional slot:** Runtime genomes index numeric arrays directly against the active schema, so serialize `(schemaVersion, geneID, choiceID)` on disk and remap on load to prevent silent trait scrambling across updates.
2. **Keep coordinate space and ownership strict:** Use `+X` forward, `+Y` up, `+Z` right with ground at `Y = 0`, measuring bone lengths and view depth in logical pixels. Keep immutable anatomy, mutable per-instance pose, and reusable renderer scratch buffers completely separate; render directly into a caller-owned `PixelFrame` returning `RenderStats`.
3. **Implement exact ellipsoid projection math:** For each view-transformed ellipsoid basis+radius matrix `A`, reject singular/nonfinite inputs (`|det A| < 1e-9`, `Qzz < 1e-12`, nonpositive radii). Compute bounding half-extents from the Euclidean norms of `A`'s rows, test canvas-clamped pixel centers `(x + 0.5 - originX, originY - y - 0.5)`, check `q = dᵀ M d <= 1`, solve `z_rel = (-b + sqrt(max(0, b² - Qzz * c))) / Qzz` with `b = u·d` and `c = dᵀ Qxy d - 1`, and shade using normal-light dot bands (e.g., indices `1/2/3` at thresholds `0.35` and `0.70`).
4. **Layer soft body blending cleanly:** Start with hard greater-depth replacement (earlier primitive wins ties) to verify silhouettes, then enable quadratic smooth union `h = clamp(0.5 + 0.5 * (z - oldZ) / k, 0, 1)`, `depth = lerp(oldZ, z, h) + k * h * (1 - h)` and interpolated normals for organic joints.
5. **Preserve deterministic mutation streams:** Always consume the exact same RNG draws per gene and per stream slot regardless of locks or toggles, and pin a portable PRNG if porting to TypeScript/JS so creature seeds reproduce identically across browsers.

## Performance Budget, Trade-offs & Verification

- **CPU & memory profile:** Work scales strictly with the sum of clipped 2D bounding-box areas across primitives—a 24-ellipsoid creature averaging 12×12 boxes executes only **~3,456 pixel tests** per frame, making real-time animated multi-angle sprite baking effortless on CPU. Frame scratch uses ~25 bytes per pixel (**100 KiB** at 64×64) excluding group/shadow scratch.
- **Common pitfalls:** Schema index drift scrambling saved creatures; popping joints caused by unstable primitive sort order on depth ties; clipped feet/horns when canvas origin isn't centered (inspect `RenderStats` padded overflow counters); and degenerate matrices when a radius mutates to zero.
- **Verification checks:**
  - *Unit-sphere fixture:* Render a unit sphere at view origin into a 6×6 `PixelFrame` with origin `(3, 3)` and `+Z` light (`A = Q = I`, `M = I₂`): assert pixels `(2,2), (3,2), (2,3), (3,3)` equal palette index `3` (`q = 0.5`, depth `√0.5`), all other pixels equal `0`, and overflow is `0`.
  - *Clipping & reset check:* Shift `originX` to `0` and assert only `(0, 2)` and `(0, 3)` remain lit with `2 px` left overflow; render an empty scene into the same buffer and confirm full zeroing.
  - *Mutation determinism:* With `a=0.75, b=1, c=0.05, e=0.5, sigma=0.1, v=0.95` on `[0, 1]` quantized to `0.01`, assert linear float clamps to `1.00` while circular float wraps `1.1125 -> 0.11`. Lock that gene and verify it stays unchanged without shifting subsequent genes' RNG outcomes.

## Source & Licensing

- **Repository:** [idlerunner00/procedural-pixel-creatures](https://github.com/idlerunner00/procedural-pixel-creatures)
- **License:** MIT — free to integrate, port to TypeScript/WASM/Rust, or ship in commercial games with attribution.
