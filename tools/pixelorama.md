---
title: Pixelorama
tagline: Open-source pixel-art sprite editor featuring a constant-time pixel-perfect stroke filter that eliminates jagged L-corners while restoring underlying artwork.
kind: tool
category: cli-pipeline
platforms:
  - universal
  - godot
tags:
  - pixel-art
  - sprite-editor
  - drawing-tools
  - pixel-perfect
  - gdscript
  - godot
  - 2d-assets
license: MIT
repo_url: https://github.com/Orama-Interactive/Pixelorama
demo_url: ""
image_url: https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2779170/ss_54395040c25b243cb82a3bd68778e19e04b43ade.1920x1080.jpg?t=1719424898
install_cmd: git clone https://github.com/Orama-Interactive/Pixelorama.git
author:
  github: Orama-Interactive
  name: Orama Interactive
  url: https://github.com/Orama-Interactive
verify_note: Reviewed Orama-Interactive/Pixelorama pixel-perfect pencil stroke history filter and pre-write color restoration logic.
agent_prompt: |
  You are helping a game developer use Orama-Interactive/Pixelorama (https://github.com/Orama-Interactive/Pixelorama) or port its pixel-perfect stroke filter into a web/canvas sprite editor or in-game drawing tool.
  1. Read the repository README and MIT LICENSE before reusing or adapting code.
  2. Inspect the key GDScript source files:
     - Stroke filter & history: src/Classes/Drawers.gd (ColorOp, last_pixels, pixel_perfect_drawers)
     - Pencil tool & undo lifecycle: src/Tools/DesignTools/Pencil.gd (PencilOp, draw_start, draw_fill_gap, commit_undo)
  3. Ask whether the user wants to use Pixelorama directly in their 2D asset pipeline or port the 2-slot pixel-perfect rollback filter into TypeScript/HTML5 Canvas, WebGPU, or Godot/Rust.
  4. Ask before adding dependencies or overwriting existing canvas/tool files.
  5. Preserve key contracts: maintain two nullable pre-write records [A, B] per independent stream (e.g., symmetry mirrors), save the exact pre-write destination color before painting C, rollback B using its saved color *directly* (bypassing blend/alpha-lock) whenever |C.x - A.x| == 1 && |C.y - A.y| == 1 and |C.x - B.x| + |C.y - B.y| == 1, retain [A, C] on rollback, reject out-of-bounds dabs before mutating history, and reset history on stroke start or mode/target switches.
  6. Verify with the 4x4 L-corner fixture ((0,0) -> (1,0) seeded blue -> (1,1) rolling back (1,0) to blue and retaining [A, C]), straight-run no-rollback check, wider-turn (0,0)->(2,1)->(1,1) rollback check, and out-of-bounds isolation test.
capabilities:
  - cli-pipeline
  - webgpu-optimization
  - procedural-cities
  - living-cities
search_terms:
  - game engine architecture
  - profiling pipeline
  - procedural cities
  - urban environments
  - pixel art
  - sprite editor
  - drawing tools
  - pixel perfect
  - gdscript
  - godot
technology:
  - Godot
  - TypeScript
threejs_integration: ready
related:
  - comfyui-3d-pack
  - comfyui-hunyuan3dwrapper
  - comfyui-trellis2
  - enkits
---

> Open-source project by **[Orama-Interactive](https://github.com/Orama-Interactive)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Drawing crisp 1-pixel diagonal lines freehand is notoriously frustrating because mouse and stylus sampling constantly leaves extra "L-shaped" corner doubles (`(0,0) → (1,0) → (1,1)`) that pixel artists otherwise have to clean up manually. **Pixelorama** is a full-featured, MIT-licensed open-source sprite editor built in Godot—and tucked inside its brush engine is a remarkably clean, **O(1) pixel-perfect stroke filter** that detects and rolls back stray corner pixels in real time while faithfully restoring whatever artwork previously sat underneath.

For Directed Games creators, Pixelorama is both a zero-cost production tool for authoring retro 2D sprites, tilesets, and animated textures *and* a compact reference for anyone building an in-browser pixel-art editor, map painter, or tile-mask brush in TypeScript/Canvas or Godot.

## Technical Architecture & Key Source Files

Pixelorama separates per-pixel color compositing (`ColorOp` / `PencilOp`) from the two-slot history filter (`pixel_perfect_drawers`) and pointer gap-filling (`Pencil.gd`).

- **Two-slot rollback filter & mirror streams** ([Drawers.gd#L3-L84](https://github.com/Orama-Interactive/Pixelorama/blob/dd9699473c65f62cb40f0cc6594f97927cc862a6/src/Classes/Drawers.gd#L3-L84)):
  - Allocates 8 independent `pixel_perfect_drawers` (supporting up to 8 symmetry/mirror axes simultaneously), each storing two nullable pre-write records `[A, B]` (`last_pixels`), oldest first, containing integer pixel coordinates and the exact destination color read *before* painting.
  - When a new accepted sample `C` arrives, the filter saves `C`'s pre-write color, issues the immediate paint write via `ColorOp`, pops `A`, and shifts history to `[B, C]`. If both `A` and `B` were populated and `C - A` is a unit diagonal (`|dx| == 1 && |dy| == 1`) while `C - B` is a unit cardinal offset (`|dx| + |dy| == 1`), it immediately issues a direct rollback write restoring `B`'s saved pre-write color and replaces `B` with `A` so retained history becomes `[A, C]`.
- **Stroke lifecycle, gap filling & undo** ([Pencil.gd#L3-L27](https://github.com/Orama-Interactive/Pixelorama/blob/dd9699473c65f62cb40f0cc6594f97927cc862a6/src/Tools/DesignTools/Pencil.gd#L3-L27), [Pencil.gd#L96-L199](https://github.com/Orama-Interactive/Pixelorama/blob/dd9699473c65f62cb40f0cc6594f97927cc862a6/src/Tools/DesignTools/Pencil.gd#L96-L199)): `draw_start` initializes the undo mask, configures `PencilOp` (strength scaling + overwrite vs. alpha-blend), and resets all filtered stream histories before the first dab. `draw_fill_gap` interpolates consecutive pointer samples into contiguous grid cells, and `commit_undo` finalizes the stroke on release.

## Integration & Implementation Playbook

When porting Pixelorama's pixel-perfect filter into a web canvas editor or in-game paint tool:

1. **Decouple the filter from raster storage via a write-log adapter**: Distinguish `paint(pos, op(src, dst))` calls from `rollback(pos, savedColor)` calls. Rollbacks must write the exact saved pre-write RGBA directly back to the buffer—bypassing alpha blending, opacity strength, and alpha-lock checks—so translucent strokes restore underlying pixels cleanly instead of smudging or erasing to transparent.
2. **Enforce bounds and stream isolation before touching history**: Upstream assumes valid coordinates inside the filter; in a standalone port, reject out-of-bounds cells *before* reading pixels or advancing `[A, B]`, bind each stream strictly to one target image/layer, and clear all history slots on stroke start, mode toggles, or layer switches.
3. **Feed contiguous grid cells from a deterministic integer line sampler**: Drive each filtered stream from an ordered integer Bresenham/DDA gap-filler (excluding the already-emitted previous cell) so fast mouse sweeps produce consecutive cardinal/diagonal steps that the 2-slot filter can clean seamlessly.
4. **Know the intentional nuance of the two-offset rule**: The filter intentionally tests `C - A` (diagonal) and `C - B` (cardinal) without testing `B - A`. Consequently, a non-contiguous hop like `(0,0) → (2,1) → (1,1)` still rolls back `(2,1)`—preserve this behavior for upstream parity, or add an explicit `B - A` adjacency check only if you intentionally want disconnected hops to skip rollback.

## Performance Budget, Trade-offs & Verification

- **Constant-time overhead**: Every accepted pixel performs exactly `1` destination read, `1` color operation, `1` paint write, at most `2` integer offset tests, and at most `1` rollback write (at most `max(0, N - 2)` rollbacks over an `N`-dab stroke). Eight symmetry streams consume just `192` bytes of coordinate/RGBA8 payload (`8 × 2 × 12` bytes) before validity flags.
- **Common pitfalls**:
  - *Blended ghost pixels after rollback*: Caused by routing rollback writes through the brush's alpha-blend `ColorOp` instead of direct replacement.
  - *Cross-layer corruption*: Toggling pixel-perfect mode or switching target layers mid-stroke without resetting `last_pixels` restores stale colors from the previous image.
  - *Missed corners on fast drags*: Passing raw sparse mouse events directly to the filter without integer line gap-filling leaves multi-pixel jumps that never form unit offsets.
- **Verification checklist**:
  - **4×4 L-corner restoration fixture**: Seed `(1, 0)` with opaque blue `(0, 0, 255, 255)` and leave other cells transparent. Paint opaque red `(255, 0, 0, 255)` in overwrite mode at `(0, 0)`, `(1, 0)`, `(1, 1)`. Assert exact spy log `[paint(0,0,red), paint(1,0,red), paint(1,1,red), rollback(1,0,blue)]`, retained history `[(0,0), (1,1)]`, and final pixels red at `(0,0)` & `(1,1)` and blue restored at `(1,0)`.
  - **Sequence & bounds checks**: Verify straight run `(0,0) → (1,0) → (2,0)` issues 3 paints and 0 rollbacks; verify wider turn `(0,0) → (2,1) → (1,1)` rolls back `(2,1)`; verify extending the fixture with `(1,0)` yields no rollback and history `[(1,1), (1,0)]`; verify reset suppresses rollback for the next two dabs; verify out-of-bounds samples emit zero reads, writes, or history changes.

## Source & Licensing

- **Repository**: [https://github.com/Orama-Interactive/Pixelorama](https://github.com/Orama-Interactive/Pixelorama)
- **License**: MIT — permissive for commercial and indie games, editor plugins, and web-based art tools.
