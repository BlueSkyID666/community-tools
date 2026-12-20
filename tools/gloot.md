---
title: "GLoot"
tagline: "Composable Godot inventory constraint engine for rotatable spatial grids, stack merging/splitting, weights, and item prototype inheritance."
kind: library
category: gameplay-physics
platforms:
  - godot
tags:
  - inventory
  - grid-inventory
  - godot
  - gdscript
  - rpg
  - constraints
  - ui-systems
license: "MIT"
repo_url: "https://github.com/peter-kish/gloot"
demo_url: ""
image_url: https://raw.githubusercontent.com/peter-kish/gloot/master/images/screenshots/ss_inventory_grid_stacked_transfer.png
install_cmd: "git clone https://github.com/peter-kish/gloot.git"
author:
  github: "peter-kish"
  name: "Peter Kish (peter-kish)"
  url: "https://github.com/peter-kish"
agent_prompt: |
  Before integrating or porting spatial grid inventory constraints from `peter-kish/gloot`, read the upstream `README.md` and `LICENSE` (MIT).

  Inspect these key GDScript source files:
  - `addons/gloot/core/constraints/grid_constraint.gd` (`DEFAULT_SIZE`, `_refresh_occupancy_map`, `get_item_size`, `move_item_to_free_spot`, `find_free_place`, `find_free_space`)
  - `addons/gloot/core/constraints/occupancy_map.gd` (`get_first`, `remove`)
  - `addons/gloot/core/constraints/constraint_manager.gd` (`has_space_for`)
  - `addons/gloot/core/stack_manager.gd` (`DEFAULT_STACK_SIZE`, `stacks_compatible`, `get_free_stack_space`, `inv_split_stack`, `_inv_merge_stack_split_source`)
  - `addons/gloot/core/prototree/proto_tree.gd` (`get_prototype_property`, `base_pending`)

  Then integrate GLoot into Godot or port its composable constraint engine to TypeScript / Rust / C#:
  1. Ask the user before adding dependencies or overwriting existing inventory/UI files.
  2. Keep query methods (`has_space_for`, capacity estimation, `find_free_place`) strictly read-only, separate authoritative membership/positions from the derived cell-occupancy cache, and stage repacks/mutations atomically before committing.
  3. Refresh occupancy on *both* `size` and `rotated` changes (and validate projected transposed dimensions before resizing a rotated item), and require strictly positive split quantities.
  4. Verify with the `4x3` grid fixture (2x2 blocker at `(0,0)`, compatible `1x2` stack `3/5` at `(2,0)`, incoming `4/5` at `2 g/unit`, `6 g` mass budget, 1 free record slot -> combined bound `3`, merges `2` into `(2,0)`, places `1` at `(3,0)`, leaves `1` at source), plus vertical/horizontal first-fit order, rotation occupancy update, and failed-split rollback checks.
verify_note: "Reviewed peter-kish/gloot grid constraint, occupancy map, constraint manager, stack manager, and prototree at commit 6b09b87."
capabilities:
  - gameplay-physics
  - environmental-interaction
  - weather-precipitation
  - wind-simulation
  - procedural-cities
  - living-cities
search_terms:
  - game physics
  - gameplay systems
  - realistic weather
  - dynamic weather
  - procedural cities
  - urban environments
  - inventory
  - grid inventory
  - godot
  - gdscript
technology:
  - Godot
  - TypeScript
threejs_integration: reference
related:
  - mirror
  - netfox
  - behaviortree-cpp
  - limboai
---

> Open-source project by **[peter-kish](https://github.com/peter-kish)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Spatial "Tetris-style" inventories (like *Resident Evil*, *Diablo*, or *Escape from Tarkov*) turn into bug magnets fast once you mix rotatable rectangular footprints, partial stack merging, carrying-weight limits, slot-count caps, and inherited item prototypes. Even worse, naive "can this fit?" checks often mutate live state mid-probe and corrupt bags on failed transfers. **GLoot** solves this in clean GDScript by composing independent **read-only constraint evaluators** (grid occupancy, stack compatibility, mass, and item count) behind a unified constraint manager.

For Directed Games creators building RPGs, survival crafting games, or extraction shooters in Godot, TypeScript/Three.js, or Unity, GLoot's architecture separates authoritative item data from transient occupancy caches—making inventory logic trivial to unit-test, serialize cleanly, and drive from both mouse drag-and-drop UI and AI agent tooling.

## Technical Architecture & Key Source Files

GLoot structures inventory logic around four collaborating subsystems: prototype inheritance, spatial grid placement, stack arithmetic, and composable constraint aggregation.

- **Rotatable spatial grid & derived occupancy map**: [`grid_constraint.gd#L13-L197`](https://github.com/peter-kish/gloot/blob/6b09b87ac07a8536779ef1ab0fafc7e99830f948/addons/gloot/core/constraints/grid_constraint.gd#L13-L197) (`DEFAULT_SIZE`, `_refresh_occupancy_map`, `get_item_size`) defaults to a `10 x 10` grid with vertical insertion priority (x-outermost; horizontal uses y-outermost). Footprints default to `1 x 1` and swap width/height when `rotated` is true. [`grid_constraint.gd#L317-L500`](https://github.com/peter-kish/gloot/blob/6b09b87ac07a8536779ef1ab0fafc7e99830f948/addons/gloot/core/constraints/grid_constraint.gd#L317-L500) (`move_item_to_free_spot`, `find_free_place`, `find_free_space`) and [`occupancy_map.gd#L5-L82`](https://github.com/peter-kish/gloot/blob/6b09b87ac07a8536779ef1ab0fafc7e99830f948/addons/gloot/core/constraints/occupancy_map.gd#L5-L82) (`get_first`, `remove`) probe candidate anchors without mutating live state. For capacity estimation, `find_free_space` runs a greedy x-major pass reserving temporary non-overlapping footprints, multiplying placements by `maxStackSize`, and adding remaining space across compatible partial stacks.
- **Composable constraint aggregation**: [`constraint_manager.gd#L67-L85`](https://github.com/peter-kish/gloot/blob/6b09b87ac07a8536779ef1ab0fafc7e99830f948/addons/gloot/core/constraints/constraint_manager.gd#L67-L85) (`has_space_for`) combines any number of attached constraints by taking the minimum reported scalar capacity across all policies (`infinity` when unconstrained) and requiring every boolean feasibility check to pass (`true` when unconstrained).
- **Stack compatibility, merging & splitting**: [`stack_manager.gd#L3-L238`](https://github.com/peter-kish/gloot/blob/6b09b87ac07a8536779ef1ab0fafc7e99830f948/addons/gloot/core/stack_manager.gd#L3-L238) (`DEFAULT_STACK_SIZE`, `stacks_compatible`, `get_free_stack_space`, `inv_split_stack`, `_inv_merge_stack_split_source`) defines stackable compatibility as identical prototype IDs plus identical instance override keys/values (excluding current and maximum stack counts). Whole merges require full room, partial transfers clamp to the lesser of destination room and aggregate receivable capacity, splits duplicate the item and deduct quantity (restoring the source if placement fails), and zero-count stacks are removed automatically.
- **Prototype inheritance tree**: [`proto_tree.gd#L37-L114`](https://github.com/peter-kish/gloot/blob/6b09b87ac07a8536779ef1ab0fafc7e99830f948/addons/gloot/core/prototree/proto_tree.gd#L37-L114) (`get_prototype_property`, `base_pending`) resolves `inherits` parent links—deferring children whose parent has not yet loaded—so item instances inherit default footprint, weight, and stack limits cleanly while overriding only changed fields.

## Integration & Implementation Playbook

Core invariants to enforce when integrating GLoot or porting it to TypeScript/Rust/C#:

- **Authoritative vs. derived state**: The inventory owns item membership; the grid owns per-item `(x, y)` anchors; the `W x H` cell occupancy array is strictly a derived lookup cache (never serialize it as save data—always rebuild it from validated items on load).
- **Half-open cell bounds**: An item at `(x, y)` with effective footprint `(w, h)` occupies `[x, x + w) x [y, y + h)`. Reject negative anchors, `w <= 0` or `h <= 0`, and right/bottom edges exceeding `W` or `H`. Touching neighbor rectangles are always legal.
- **Hardening upstream edge cases**: In a fresh port, topologically sort prototypes to reject inheritance cycles, require strictly positive split counts (`0 < splitQty < sourceQty`), refresh occupancy on *both* `size` and `rotated` property mutations (not `size` alone), validate projected effective dimensions when resizing rotated items, and stage auto-sort repacks into a scratch grid before replacing live state so a failed repack never drops items.

Implementation steps:

1. **Load prototypes & instance overrides**: Resolve prototype parent chains topologically and look up properties in order: instance override → prototype → parent chain → explicit default (`1x1` footprint, `1` stack size).
2. **Allocate the occupancy cache & placement search**: Maintain a flat `W * H` item-ID array. Implement `findFreePlace` scanning `0..W-w` and `0..H-h` in configured priority order (ignoring an optional self-exception ID for in-place moves/rotations) and a separate x-major greedy reservation loop for capacity queries.
3. **Implement stack & policy checks**: Wire grid, integer-gram mass (`floor(remainingGrams / unitGrams)`, unbounded if `unitGrams == 0`), and resident-record-count policies (`freeSlots * maxStackSize + compatibleMergeRoom`) behind read-only `canAccept` and `capacityFor` queries.
4. **Execute atomic transfers**: When adding or merging an item, plan transfers into compatible existing stacks in inventory order first, place any remainder via first-fit if a new record fits, commit membership, quantities, anchors, and occupancy together, and emit a single change notification (retaining prior state untouched on failure).

## Performance Budget, Trade-offs & Verification

- **Search & cache complexity**: For item area `A = w * h` and `P = max(0, W - w + 1) * max(0, H - h + 1)` candidate anchors, first-fit inspects at most `P * A` cells. Full occupancy rebuilds cost `W * H` writes plus occupied cell stamps (a `10 x 10` 32-bit ID grid occupies just `400 bytes`). Greedy capacity simulation with `K` reservations takes at most `P * ((K + 1)*A + K*(K + 1)/2)` cell checks and rectangle overlap tests.
- **Trade-offs**:
  - *Greedy vs. optimal packing*: `find_free_space` estimates capacity greedily without rotating items or solving NP-hard 2D bin packing; treat scalar capacity as a fast planning upper bound rather than a commit guarantee when moving mixed shapes.
  - *Stale occupancy cache*: Any mutation to rotation or footprint that bypasses cache refresh produces phantom overlaps or ghost cells; write a debug invariant checker that compares cached cells against recomputed item rectangles.
- **Verification checks**:
  - *Multi-constraint `4 x 3` fixture*: Place a `2 x 2` blocker at `(0, 0)` and a compatible `1 x 2` stack (`qty = 3 / 5`) at `(2, 0)`. Introduce an unrotated `1 x 2` stack (`qty = 4 / 5`, `2 g/unit`) with `6 g` remaining weight allowance and `1` free record slot. Greedy grid capacity is `1*5 + (5 - 3) = 7`, record capacity is `7`, mass capacity is `3` -> combined bound `3`. Commit transfer and assert destination at `(2, 0)` holds `5`, new stack at `(3, 0)` holds `1`, source retains `1`, remaining weight is `0 g`, and `0` free record slots remain.
  - *Priority, rotation & rollback tests*: On a `3 x 3` grid with only `(0, 0)` occupied, verify `1 x 1` first-fit picks `(0, 1)` under vertical priority and `(1, 0)` under horizontal priority. Rotate a `2 x 1` item at `(0, 0)` on a `2 x 2` grid and verify `(1, 0)` clears while `(0, 1)` populates; block `(0, 1)` and confirm state remains untouched. Attempt an in-inventory split when full and verify zero mutation to source quantity, membership, or occupancy cells.

## Source & Licensing

- **Repository**: [https://github.com/peter-kish/gloot](https://github.com/peter-kish/gloot)
- **License**: `MIT` — permissive open-source license allowing direct Godot addon use or cross-engine porting with attribution.
