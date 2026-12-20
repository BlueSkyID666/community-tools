---
title: ProceduralToolkit (Modular Buildings)
tagline: Footprint-driven C# procedural building generator with knapsack facade bay packing, architectural window modules, and pitched roofs.
kind: library
category: level-design
platforms:
  - unity
tags:
- procedural-buildings
- architecture
- procgen
- level-design
- mesh-generation
- csharp
- city-generation
license: MIT
repo_url: https://github.com/Syomus/ProceduralToolkit
demo_url: ""
image_url: https://syomus.com/ProceduralToolkit/screenshot-buildings.png
install_cmd: git clone https://github.com/Syomus/ProceduralToolkit.git
author:
  github: Syomus
  name: Daniil Basmanov (Syomus)
  url: https://github.com/Syomus
agent_prompt: |
  You are helping integrate Syomus/ProceduralToolkit (Unity/C#) or port its footprint-driven modular facade and roof generator into a Three.js/WebGPU, Godot, or native city-building pipeline.

  1. Read the upstream README and MIT license at https://github.com/Syomus/ProceduralToolkit first.
  2. Inspect these core C# source files and symbols:
     - Runtime/Buildings/BuildingGenerator.cs (`Generate`, `Config`)
     - Samples/Buildings/Runtime/ProceduralFacadePlanner.cs (`Plan`, `SetupConstructors`, `CreateNormalFacadeVertical`, `DivideFacade`, `Construct`)
     - Samples/Buildings/Runtime/ProceduralFacadeConstructor.cs (`Construct`, `ConstructLayout`)
     - Samples/Buildings/Runtime/ProceduralFacadeElements.cs (`WindowDepth`, `Window`, `Entrance`, `ProceduralWindow`)
     - Runtime/Buildings/ProceduralRoofs.cs (`ConstructRoofBase`, `ConstructGableDraft`, `ProceduralHippedRoof`, `ProceduralGabledRoof`)
  3. Ask the user before installing packages or overwriting existing procedural architecture generators.
  4. Preserve the geometry contracts: clockwise unclosed `(x, z)` footprints with Y-up; deduct `2` units per concave endpoint before packing `3`- and `2.5`-unit bays; transform facade `(u, v, d)` using edge basis `T = normalize(P_i - P_{i+1})`, `U = +Y`, inward normal `T x U`; batch submeshes strictly by material tag (`Wall`, `Glass`, `Roof`); and attach the roof child at `Y = facadeHeight`.
  5. Verify with a clockwise `9x6` rectangle `(0,0),(0,6),(9,6),(9,0)` with 2 floors, entrance interval 12, attic on, and flat roof (`thickness=0.2, overhang=0.2`): assert 6-unit edge 0 gets two 3-unit bays, `E=1`, bay 0 is entrance running `(0,0,6)->(0,0,3)`, stack height = `7.0` on all edges, and flat roof top sits at `Y=7.2` spanning `X=[-0.2, 9.2], Z=[-0.2, 6.2]` within `1e-5`. Also verify a `2x2` footprint falls back cleanly to full-width walls and reversed CCW winding fails validation.
verify_note: Reviewed Syomus/ProceduralToolkit building generator, facade planner/constructor/elements, and roof constructors.
capabilities:
  - level-design
  - procedural-cities
  - living-cities
  - spatial-audio
  - procedural-audio
search_terms:
  - level design
  - procedural worlds
  - procedural cities
  - urban environments
  - spatial audio
  - procedural SFX
  - procedural buildings
  - architecture
  - procgen
  - mesh generation
technology:
  - Unity
  - TypeScript
threejs_integration: reference
related:
  - hauberk
  - howler-js
  - kira
  - littlejs
---

> Open-source project by **[Syomus](https://github.com/Syomus)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Populating city blocks, villages, or desert outposts by hand consumes weeks of modeling time, yet naive box extrusions instantly break immersion. **ProceduralToolkit's Building Generator** takes any clockwise 2D ground footprint polygon and turns each edge into an architecturally structured facade—deducting concave corner margins, knapsack-packing window and balcony bays, placing evenly spaced street entrances, batching recessed glass/wall geometry by material, and crowning the structure with an overhanging flat, hipped, or gabled roof.

For indie builders and AI agents assembling 3D towns in Three.js, WebGPU, or **Directed Workbench** alongside tools like Sculta, ProceduralToolkit's clean separation of **layout planning**, **module geometry**, and **roof construction** makes it easy to port into TypeScript or Rust with custom art styles.

## Technical Architecture & Key Source Files

ProceduralToolkit splits building synthesis into four modular stages:

- **Top-Level Orchestration & Configuration:** [`BuildingGenerator.cs`](https://github.com/Syomus/ProceduralToolkit/blob/7817fc51e43917c4a66ced39d7c6b0208e9924e2/Runtime/Buildings/BuildingGenerator.cs#L35-L68) (`Generate`, [`Config`](https://github.com/Syomus/ProceduralToolkit/blob/7817fc51e43917c4a66ced39d7c6b0208e9924e2/Runtime/Buildings/BuildingGenerator.cs#L70-L111)) accepts a footprint polygon, floor count (default `5`), entrance interval (`12`), attic flag (default `on`), and roof config (default flat roof, thickness `0.2`, overhang `0.2`), emitting a facade mesh plus an optional child roof mesh attached at the facade top.
- **Knapsack Bay Packing & Vertical Stack Planning:** [`ProceduralFacadePlanner.cs`](https://github.com/Syomus/ProceduralToolkit/blob/7817fc51e43917c4a66ced39d7c6b0208e9924e2/Samples/Buildings/Runtime/ProceduralFacadePlanner.cs#L11-L50) (`Plan`, [`SetupConstructors`](https://github.com/Syomus/ProceduralToolkit/blob/7817fc51e43917c4a66ced39d7c6b0208e9924e2/Samples/Buildings/Runtime/ProceduralFacadePlanner.cs#L52-L91), [`DivideFacade`](https://github.com/Syomus/ProceduralToolkit/blob/7817fc51e43917c4a66ced39d7c6b0208e9924e2/Samples/Buildings/Runtime/ProceduralFacadePlanner.cs#L208-L233), [`CreateNormalFacadeVertical`](https://github.com/Syomus/ProceduralToolkit/blob/7817fc51e43917c4a66ced39d7c6b0208e9924e2/Samples/Buildings/Runtime/ProceduralFacadePlanner.cs#L155-L206), [`Construct`](https://github.com/Syomus/ProceduralToolkit/blob/7817fc51e43917c4a66ced39d7c6b0208e9924e2/Samples/Buildings/Runtime/ProceduralFacadePlanner.cs#L235-L272)) assigns edge `0` as the entrance facade and deducts `2` units per reflex (concave) endpoint before knapsack-packing nominal `2.5`- and `3.0`-unit bays, shuffling them, and splitting any residual width into symmetric wall end buffers. Ordinary stacks comprise a `1`-unit socle, `2.5`-unit floors (windows on floor 1, optional 50%-chance balconies above), and an optional `1`-unit attic; entrance columns stack a street door, entrance windows, a `1`-unit strip, and the attic so every stack reaches the exact same roof height.
- **2D Layout Flattening & Recessed Architectural Modules:** [`ProceduralFacadeConstructor.cs`](https://github.com/Syomus/ProceduralToolkit/blob/7817fc51e43917c4a66ced39d7c6b0208e9924e2/Samples/Buildings/Runtime/ProceduralFacadeConstructor.cs#L19-L67) (`Construct`, [`ConstructLayout`](https://github.com/Syomus/ProceduralToolkit/blob/7817fc51e43917c4a66ced39d7c6b0208e9924e2/Samples/Buildings/Runtime/ProceduralFacadeConstructor.cs#L69-L90)) recursively accumulates 2D origins and invokes module builders in [`ProceduralFacadeElements.cs`](https://github.com/Syomus/ProceduralToolkit/blob/7817fc51e43917c4a66ced39d7c6b0208e9924e2/Samples/Buildings/Runtime/ProceduralFacadeElements.cs#L102-L150) (`Window`, [`WindowDepth`](https://github.com/Syomus/ProceduralToolkit/blob/7817fc51e43917c4a66ced39d7c6b0208e9924e2/Samples/Buildings/Runtime/ProceduralFacadeElements.cs#L22-L57), [`Entrance`](https://github.com/Syomus/ProceduralToolkit/blob/7817fc51e43917c4a66ced39d7c6b0208e9924e2/Samples/Buildings/Runtime/ProceduralFacadeElements.cs#L402-L440), [`ProceduralWindow`](https://github.com/Syomus/ProceduralToolkit/blob/7817fc51e43917c4a66ced39d7c6b0208e9924e2/Samples/Buildings/Runtime/ProceduralFacadeElements.cs#L542-L559)). Standard windows cut margins (`0.5` sides, `1.0` sill, `0.3` header), bridge four perimeter quads, extrude `0.1`-deep reveals, inset `0.025` frames, and distribute $\lfloor \text{apertureWidth} / 0.9 \rfloor$ interior mullions.
- **Overhanging Flat, Hipped & Gabled Roofs:** [`ProceduralRoofs.cs`](https://github.com/Syomus/ProceduralToolkit/blob/7817fc51e43917c4a66ced39d7c6b0208e9924e2/Runtime/Buildings/ProceduralRoofs.cs#L7-L49) (`ConstructRoofBase`, [`ConstructGableDraft`](https://github.com/Syomus/ProceduralToolkit/blob/7817fc51e43917c4a66ced39d7c6b0208e9924e2/Runtime/Buildings/ProceduralRoofs.cs#L51-L103), [`ProceduralHippedRoof`](https://github.com/Syomus/ProceduralToolkit/blob/7817fc51e43917c4a66ced39d7c6b0208e9924e2/Runtime/Buildings/ProceduralRoofs.cs#L106-L157), [`ProceduralGabledRoof`](https://github.com/Syomus/ProceduralToolkit/blob/7817fc51e43917c4a66ced39d7c6b0208e9924e2/Runtime/Buildings/ProceduralRoofs.cs#L160-L194)) offsets the footprint outward by `overhang`, builds fascia and soffit bands, and either triangulates flat roofs or lifts straight-skeleton faces by $\text{distance} \cdot \tan(25^\circ)$ (projecting triangular hip faces onto eaves to synthesize vertical gables).

## Integration & Implementation Playbook

1. **Validate Clockwise Planar Footprints First:** Accept an unclosed cyclic list of finite `(x, z)` vertices (Y-up) with $\ge 3$ distinct points, non-zero edges, no self-intersections, and strictly negative signed area (clockwise in `(x, z)`). Flag positive incoming-to-outgoing cross products as concave corners so bay packing leaves `2`-unit clearance there.
2. **Implement Deterministic Bay & Entrance Packing:** Enumerate `3`-unit bay counts $k \in [0, \lfloor C/3 \rfloor]$, fill the remainder with `2.5`-unit bays, pick the widest sum (preferring more `3`-unit bays on ties), and shuffle with a seeded PRNG. Compute entrance count $E = \min(N, \max(\lfloor W_{\text{edge}} / \text{interval} \rfloor - 1, 1))$ and place entrances at indices $(j + 1) \cdot \lfloor (N - E)/(E + 1) \rfloor + j$ for $j \in [0, E - 1]$. If $N = 0$ (tiny edge), emit a full-width solid wall stack.
3. **Preserve Facade-to-World Winding:** For edge $i$ from $A = P_{i+1}$ to $B = P_i$ with unit tangent $T = (B - A)/|B - A|$ and $U = (0, 1, 0)$, map facade coordinates $(u, v, d)$ to $A + uT + vU + d(T \times U)$ (positive $d$ inward) in right-handed engines like Three.js/glTF, rotating normals by the same basis and verifying outward winding with backface culling on.
4. **Batch Submeshes by Material Tag & Fallback Cleanly on Roofs:** Group triangles by sorted tag (`Wall`, `Glass`, `Roof`) into one draw call per material. Start with ear-clipped flat roofs plus analytic rectangular hip/gable ridges before plugging in a general straight-skeleton library, falling back to flat or zero-overhang roofs on degenerate polygons.

## Performance Budget, Trade-offs & Verification

- **Mesh & Layout Cost:** With $B$ bays, $F$ floors, and $M$ emitted triangles, planning allocates $O((B + \text{edges})(F + 2))$ leaf nodes and a non-welded indexed stream (`vec3 pos`, `vec3 norm`, `rgba8`, `u32 idx`) consumes **~$96M$ bytes** before buffer overhead. Because facade layouts are pure 2D rectangles, generating an entire city block runs in milliseconds on CPU/WebWorker and exports cleanly to `.glb`.
- **Common Pitfalls:**
  - *Inside-out walls or popping-out window recesses:* Basis handedness or triangle winding mismatch—test a single edge with backface culling enabled.
  - *Out-of-bounds entrance index on narrow buildings:* Always clamp $E \le N$ and fall back to wall stacks when $N = 0$.
  - *Floating or gapped roofs:* Ensure entrance and ordinary column stacks produce identical total height before attaching the roof at `Y = height`.
- **Verification Harness:**
  - *9×6 clockwise fixture:* Points `(0,0), (0,6), (9,6), (9,0)`, 2 floors, interval `12`, attic `on`, default flat roof (`thickness = 0.2, overhang = 0.2`). Assert edge `0` (length 6) packs two `3`-unit bays with zero residual, $E = 1$, entrance is bay `0` spanning `(0,0,6) → (0,0,3)`, every edge reaches height `7.0` (`2.5 + 2.5 + 1 + 1` vs `1 + 2×2.5 + 1`), roof root sits at `Y = 7.0`, and flat roof top sits at `Y = 7.2` spanning `X = [-0.2, 9.2], Z = [-0.2, 6.2]` within `1e-5`.
  - *Boundary & safety checks:* Run a clockwise `2×2` square (must emit 0 bays, full-width wall stacks, valid roof); reverse footprint winding (must reject); regenerate twice with the same seed (bit-identical buffers); disable roof and verify prior roof child is cleanly removed.

## Source & Licensing

- **Repository:** [https://github.com/Syomus/ProceduralToolkit](https://github.com/Syomus/ProceduralToolkit)
- **License:** MIT — permissive for indie and commercial games, city generators, and cross-engine ports.
