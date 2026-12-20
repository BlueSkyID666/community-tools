---
title: rectpack2D
tagline: Fast header-only C++ 2D rectangle packing library using flat-list guillotine splits and binary bin-size search for sprite sheets and glyph atlases.
kind: library
category: textures-materials
platforms:
  - universal
  - cpp
tags:
  - texture-atlas
  - bin-packing
  - sprites
  - font-atlas
  - guillotine-packing
  - cpp
  - tools
license: MIT
repo_url: https://github.com/TeamHypersomnia/rectpack2D
demo_url: ""
image_url: https://raw.githubusercontent.com/TeamHypersomnia/rectpack2D/master/images/atlas_tiny.png
install_cmd: git clone https://github.com/TeamHypersomnia/rectpack2D.git
author:
  github: TeamHypersomnia
  name: TeamHypersomnia
  url: https://github.com/TeamHypersomnia
agent_prompt: |
  Study `TeamHypersomnia/rectpack2D` before modifying files in the user's project.
  1. Read the repository README and verify the MIT license terms.
  2. Inspect the flat-list guillotine placer and binary bin-search headers:
     - `src/rectpack2D/empty_spaces.h` (`insert`, `current_aabb`, `flipping_mode`)
     - `src/rectpack2D/insert_and_split.h` (`insert_and_split`, `lesser_split`)
     - `src/rectpack2D/empty_space_allocators.h` (`default_empty_spaces`)
     - `src/rectpack2D/best_bin_finder.h` (`best_packing_for_ordering_impl`, `tries_before_discarding`, `best_packing_for_ordering`, `best_order`, `get_rects_aabb`)
     - `src/rectpack2D/finders_interface.h` (`find_best_packing_dont_sort`, `count_valid_subjects`, `make_order`, `find_best_packing`)
  3. Ask the user whether they want to integrate `rectpack2D` in C++/WASM or port its compact flat-list guillotine packer + multi-order bin search into TypeScript/Rust for build-time or runtime glyph/sprite atlases, and confirm before editing files or adding packages.
  4. Preserve exact packing contracts: reserve `N + 1` free-space slots for `N` items, scan free spaces backward (visiting the smaller residual strip first), swap-remove on fit and push full-span strip first / short strip last (`dx > dy` splits vertically vs. `dx <= dy` horizontally), evaluate both orientations when rotation is enabled (fewer splits wins, ties keep original), keep trial runs non-mutating and only write placements during final replay, and check area conservation + non-overlap.
  5. Verify with deterministic checks: pack `A = 2×3, B = 2×1` (input order, max side `8`, discard step `1`, rotation enabled) and assert `3×3` bin with `A = (0, 0, 2, 3, unrotated)` and `B = (2, 0, 1, 2, rotated)`; verify `4×2` inside `5×4` rotates to leave 1 residual instead of 2; test exact `4×3` fit leaving 0 residuals; and assert pairwise disjointness + exact area sum across randomized batches.
verify_note: Reviewed TeamHypersomnia/rectpack2D empty_spaces.h, insert_and_split.h, best_bin_finder.h, and finders_interface.h headers.
capabilities:
  - textures-materials
  - pbr-materials
  - foliage-vegetation
  - wind-simulation
  - procedural-cities
  - living-cities
search_terms:
  - PBR textures
  - procedural materials
  - realistic vegetation
  - procedural foliage
  - procedural cities
  - urban environments
  - texture atlas
  - bin packing
  - sprites
  - font atlas
technology:
  - C++
  - TypeScript
threejs_integration: reference
related:
  - material-maker
  - behaviortree-cpp
  - drei
  - ink
---

> Open-source project by **[TeamHypersomnia](https://github.com/TeamHypersomnia)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Whether you are baking UI icons, font glyph caches, lightmap charts, or 2D pixel-art sprite sheets, sloppy bin packing wastes GPU texture memory and forces extra draw-call switches. Yet heavyweight maximal-rectangles packers often spend too much time maintaining overlap lists for dynamic runtime atlases.

**rectpack2D** delivers an extraordinarily fast, cache-friendly **flat-list guillotine rectangle packer** in header-only C++. Instead of building pointer-heavy split trees or merging overlapping free rects, it stores disjoint free strips in a flat array, scans backward to pack tight corners first, and runs a quick binary search over candidate atlas dimensions across five heuristic sort orders. For Directed Games asset pipelines, WebGPU glyph caches, or TypeScript/Rust build tools, its core algorithm fits in a couple hundred lines and packs thousands of textures in milliseconds.

## Technical Architecture & Key Source Files

`rectpack2D` splits geometric guillotine placement from multi-order bin-size optimization across five small headers:

- **Flat-list free-space scanner & swap-remove** ([`insert`](https://github.com/TeamHypersomnia/rectpack2D/blob/7dde22ed7a707b952b9f8fb263bf3c94f4cef898/src/rectpack2D/empty_spaces.h#L13-L61), [`current_aabb`](https://github.com/TeamHypersomnia/rectpack2D/blob/7dde22ed7a707b952b9f8fb263bf3c94f4cef898/src/rectpack2D/empty_spaces.h#L63-L92), [`flipping_mode`](https://github.com/TeamHypersomnia/rectpack2D/blob/7dde22ed7a707b952b9f8fb263bf3c94f4cef898/src/rectpack2D/empty_spaces.h#L94-L144), [`default_empty_spaces`](https://github.com/TeamHypersomnia/rectpack2D/blob/7dde22ed7a707b952b9f8fb263bf3c94f4cef898/src/rectpack2D/empty_space_allocators.h#L7-L54)): Seeds a flat array with the candidate bin `(0, 0, W, H)` and scans from the *end* toward `0`, accepting the first free rect where the item fits. When 90° rotation is enabled, evaluates *both* orientations on that candidate—picking whichever yields fewer residual splits (ties favor unrotated).
- **Disjoint guillotine splitting** ([`insert_and_split`](https://github.com/TeamHypersomnia/rectpack2D/blob/7dde22ed7a707b952b9f8fb263bf3c94f4cef898/src/rectpack2D/insert_and_split.h#L25-L78), [`lesser_split`](https://github.com/TeamHypersomnia/rectpack2D/blob/7dde22ed7a707b952b9f8fb263bf3c94f4cef898/src/rectpack2D/insert_and_split.h#L101-L134)): Given leftovers `dx = W - w` and `dy = H - h`, emits 0, 1, or 2 non-overlapping residuals. When both are positive, pushes the full-span strip first and the short strip last (`dx > dy` → `(x+w, y, dx, H)` then `(x, y+h, w, dy)`; `dx <= dy` → `(x, y+h, W, dy)` then `(x+w, y, dx, h)`). Because the next insertion scans backward, it naturally tries the tighter short strip first without sorting free spaces.
- **3-stage binary bin-size refinement** ([`best_packing_for_ordering_impl`](https://github.com/TeamHypersomnia/rectpack2D/blob/7dde22ed7a707b952b9f8fb263bf3c94f4cef898/src/rectpack2D/best_bin_finder.h#L64-L119), [`tries_before_discarding`](https://github.com/TeamHypersomnia/rectpack2D/blob/7dde22ed7a707b952b9f8fb263bf3c94f4cef898/src/rectpack2D/best_bin_finder.h#L121-L174), [`best_packing_for_ordering`](https://github.com/TeamHypersomnia/rectpack2D/blob/7dde22ed7a707b952b9f8fb263bf3c94f4cef898/src/rectpack2D/best_bin_finder.h#L177-L217), [`best_order`](https://github.com/TeamHypersomnia/rectpack2D/blob/7dde22ed7a707b952b9f8fb263bf3c94f4cef898/src/rectpack2D/best_bin_finder.h#L232-L275)): Starts from a maximum square and binary-searches `BOTH` dimensions simultaneously (halving step down to `discard_step`), then independently tightens `WIDTH` and `HEIGHT` once a fit succeeds. Trial runs stop immediately on the first miss and never mutate caller data; only the winning order/bin is replayed to emit placements and invoke callbacks.
- **Multi-order search interface** ([`find_best_packing_dont_sort`](https://github.com/TeamHypersomnia/rectpack2D/blob/7dde22ed7a707b952b9f8fb263bf3c94f4cef898/src/rectpack2D/finders_interface.h#L42-L55), [`count_valid_subjects`](https://github.com/TeamHypersomnia/rectpack2D/blob/7dde22ed7a707b952b9f8fb263bf3c94f4cef898/src/rectpack2D/finders_interface.h#L77-L99), [`make_order`](https://github.com/TeamHypersomnia/rectpack2D/blob/7dde22ed7a707b952b9f8fb263bf3c94f4cef898/src/rectpack2D/finders_interface.h#L106-L137), [`find_best_packing`](https://github.com/TeamHypersomnia/rectpack2D/blob/7dde22ed7a707b952b9f8fb263bf3c94f4cef898/src/rectpack2D/finders_interface.h#L145-L172)): Evaluates five descending orderings (area, perimeter, max side, width, height) or raw input order, replacing the best full fit on equal or smaller bin area.

## Integration & Implementation Playbook

1. **Sanitize dimensions and pre-reserve exact scratch:** Reject negative dimensions and non-positive max-side limits; filter zero-area rectangles cleanly in both sorted and unsorted paths. Because each placement removes 1 free rect and appends at most 2, pre-reserve `N + 1` free-space entries for `N` items so fixed-capacity buffers can never overflow mid-split.
2. **Keep inputs immutable and replay once:** Score trial orders over index arrays (breaking sort ties by stable input ID for cross-platform determinism), keep occupied AABB extents distinct from the trial bin size, and only commit `(x, y, width, height, rotated)` records + upload atlas pixels after the final winning replay finishes.
3. **Start with practical atlas defaults:** Begin with `maxSide = 2048 px`, `discardStep = 1 px`, and 90° rotation disabled until your shader/UV pipeline supports rotated sprites. When enabling rotation, standardize one exact quarter-turn convention for both pixel blitting and UV generation.
4. **Watch the all-fail fallback contract:** If no ordering fits inside `maxSide`, upstream replays the *first* failed order inside the maximum square and invokes miss callbacks (continuing past oversized misses unless a callback aborts). Handle partial atlases explicitly by spilling rejected items into a second texture page.
5. **Pad textures outside the packer:** Add 1–2 px extrusion or mip-bleed margins to each input rectangle *before* packing, then subtract the padding when computing normalized sprite UVs.

## Performance Budget, Trade-offs & Verification

- **Time & memory profile:** With at most `k` free entries before the `k`-th insertion, a single trial of `N` rects visits at most `N(N + 1) / 2` candidates (usually far fewer in practice thanks to backward scanning), multiplied by `T` binary-search trials plus `O(K·N log N)` for `K = 5` sort orders. Four 32-bit integers per free space consume just **`16(N + 1)` bytes** of scratch (~16 KiB for 1,000 sprites).
- **Common pitfalls:** Splitting fragmentation causing misses even when total free area looks sufficient; fixed-capacity allocator failing halfway through swap-remove + append if capacity is below `N + 1`; integer overflow on large area products (use 64-bit area math); and UV rotation mismatch flipping sprites sideways.
- **Verification checks:**
  - *Exact search & rotation fixture:* Pack input-order `A = 2×3`, `B = 2×1` with `maxSide = 8`, `discardStep = 1`, rotation enabled: assert binary search converges to `3×3`, replaying `A = (0, 0, 2, 3, unrotated)` and `B = (2, 0, 1, 2, rotated)` with final residual `(2, 2, 1, 1)` and occupied extents `3×3`.
  - *Split preference & zero-residual bounds:* Assert `4×2` inside `5×4` rotates to `2×4` (1 residual vs. 2); assert `4×3` into `4×3` leaves zero residuals and a following `1×1` fails without changing bounds.
  - *Conservation & fallback:* On randomized positive-dimension batches, assert after every insertion that all placed rects and remaining free rects are pairwise disjoint and their summed area equals `binW * binH` exactly; test `[5×5, 1×1]` in `maxSide = 4` to confirm oversized miss reporting and callback abort behavior.

## Source & Licensing

- **Repository:** [TeamHypersomnia/rectpack2D](https://github.com/TeamHypersomnia/rectpack2D)
- **License:** MIT — permissive for commercial and open-source build tools, font engines, and game runtimes.
