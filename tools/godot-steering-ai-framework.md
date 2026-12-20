---
title: Godot Steering AI Framework
tagline: Predictive crowd collision-avoidance and priority/blended steering arbitration architecture in GDScript.
kind: plugin
category: gameplay-physics
platforms:
  - godot
tags:
  - steering-behaviors
  - crowd-avoidance
  - game-ai
  - godot
  - gdscript
  - locomotion
  - arbitration
license: MIT
repo_url: https://github.com/GDQuest/godot-steering-ai-framework
demo_url: ""
image_url: https://repository-images.githubusercontent.com/226368168/be26d100-4a77-11ea-8c3e-1b89f6a4b90b
install_cmd: git clone https://github.com/GDQuest/godot-steering-ai-framework.git
author:
  github: GDQuest
  name: GDQuest
  url: https://github.com/GDQuest
agent_prompt: |
  Read the README and MIT license in GDQuest/godot-steering-ai-framework first.
  Inspect the predictive collision-avoidance, radius proximity, and steering arbitration behaviors in `godot/addons/com.gdquest.godot-steering-ai-framework/Behaviors/GSAIAvoidCollisions.gd` (`_calculate_steering`, `_report_neighbor`), `Proximities/GSAIRadiusProximity.gd` (`_find_neighbors`), `Behaviors/GSAIPriority.gd` (`last_selected_index`), `Behaviors/GSAIBlend.gd` (`_accel`), and `GSAITargetAcceleration.gd` (`get_magnitude_squared`).
  Either install the addon in Godot or port the constant-velocity closest-approach avoidance, priority arbitration, and weighted blending pipeline into the user's game engine (e.g. TypeScript/Three.js, Rust/Bevy, or Unity C#). Note: if porting outside Godot or sharing agent lists concurrently, prefer uncached radius scans (or spatial hashing) over per-agent mutable tag caching unless exact single-threaded frame-cache parity is needed.
  Ask before modifying existing movement controllers or adding dependencies.
  Verify against the analytical fixture (owner at origin moving `(2,0,0)` with radius `0.5`, query radius `8`, linear limit `4`, stationary neighbors at `(8,0,0)` and `(6,0.5,0)`): assert avoidance selects the second neighbor (`t=3`) yielding `(0,-4,0)`, priority picks index 0, and unit-weighted blend with goal `(3,0,0)` clamps to `(2.4,-3.2,0)` within `1e-6`.
verify_note: Reviewed GDQuest/godot-steering-ai-framework GDScript collision avoidance, radius proximity, priority, and blend behaviors.
capabilities:
  - gameplay-physics
  - environmental-interaction
  - procedural-cities
  - living-cities
  - crowd-npcs
  - navmesh-pathfinding
search_terms:
  - game physics
  - gameplay systems
  - procedural cities
  - urban environments
  - ambient NPCs
  - crowd simulation
  - steering behaviors
  - crowd avoidance
  - game ai
  - godot
technology:
  - Godot
  - TypeScript
threejs_integration: reference
related:
  - behaviortree-cpp
  - goap
  - mirror
  - polyanya
---

> Open-source project by **[GDQuest](https://github.com/GDQuest)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

When multiple NPCs, drones, or wildlife share a corridor or courtyard, naive goal-seeking sends them straight through one another. **Godot Steering AI Framework** (created by GDQuest) implements Craig Reynolds / Ian Millington steering architecture cleanly in GDScript, spotlighting predictive closest-approach collision avoidance combined with composable **Priority** and **Blend** arbitrators.

Whether you build directly in Godot or port lightweight crowd AI to a TypeScript/Three.js or Rust browser game, the repository gives you a crystal-clear, dependency-free model for turning neighbor snapshots into bounded linear and angular steering accelerations.

## Technical Architecture & Key Source Files

The framework separates neighbor discovery, individual steering behaviors, and multi-behavior arbitration into small composable classes:

- **Predictive Collision Avoidance:** [`_calculate_steering`](https://github.com/GDQuest/godot-steering-ai-framework/blob/9d7cf0deff805d8f2a5316c33f3c85cffa3376a7/godot/addons/com.gdquest.godot-steering-ai-framework/Behaviors/GSAIAvoidCollisions.gd#L15-L42) and [`_report_neighbor`](https://github.com/GDQuest/godot-steering-ai-framework/blob/9d7cf0deff805d8f2a5316c33f3c85cffa3376a7/godot/addons/com.gdquest.godot-steering-ai-framework/Behaviors/GSAIAvoidCollisions.gd#L48-L75) evaluate relative position $\mathbf{p} = \mathbf{x}_n - \mathbf{x}_o$ and relative velocity $\mathbf{v} = \mathbf{v}_n - \mathbf{v}_o$ for each nearby agent. Skipping zero relative speed, it computes the closest-approach time $t = -(\mathbf{p} \cdot \mathbf{v}) / |\mathbf{v}|^2$, rejects $t \le 0$ or $t \ge t_{\text{best}}$, and checks scalar separation $s = |\mathbf{p}| - |\mathbf{v}|t \le r_o + r_n$. The earliest qualifying neighbor wins; avoidance then steers directly away from the current offset (if already overlapping or $s \le 0$) or the projected offset $\mathbf{p} + \mathbf{v}t$ at full maximum linear acceleration.
- **Radius Proximity & Same-Frame Tag Cache:** [`_find_neighbors`](https://github.com/GDQuest/godot-steering-ai-framework/blob/9d7cf0deff805d8f2a5316c33f3c85cffa3376a7/godot/addons/com.gdquest.godot-steering-ai-framework/Proximities/GSAIRadiusProximity.gd#L8-L58) scans the ordered agent list on a new frame, skips self, and invokes the behavior callback whenever squared center distance is strictly less than $(R_{\text{query}} + r_{\text{neighbor}})^2$ (note: owner radius is omitted from the proximity gate). Accepted neighbors are tagged so repeated queries within the same frame reuse tagged candidates without redoing distance tests.
- **Priority & Weighted Blend Arbitration:** [`last_selected_index`](https://github.com/GDQuest/godot-steering-ai-framework/blob/9d7cf0deff805d8f2a5316c33f3c85cffa3376a7/godot/addons/com.gdquest.godot-steering-ai-framework/Behaviors/GSAIPriority.gd#L16-L51) walks child behaviors in order and returns the first acceleration whose squared metric $|\mathbf{a}_{\text{lin}}|^2 + a_{\text{ang}}^2$ strictly exceeds `threshold²` (default threshold `0.001`), falling back to the final child's output if none passes. [`_accel`](https://github.com/GDQuest/godot-steering-ai-framework/blob/9d7cf0deff805d8f2a5316c33f3c85cffa3376a7/godot/addons/com.gdquest.godot-steering-ai-framework/Behaviors/GSAIBlend.gd#L13-L48) sums weighted child linear and angular accelerations without weight normalization and clamps both to the owner's maximum linear magnitude and symmetric angular limit.
- **Acceleration Value Type:** [`get_magnitude_squared`](https://github.com/GDQuest/godot-steering-ai-framework/blob/9d7cf0deff805d8f2a5316c33f3c85cffa3376a7/godot/addons/com.gdquest.godot-steering-ai-framework/GSAITargetAcceleration.gd#L6-L33) defines the shared linear + scalar angular steering metric consumed by priority arbitration.

## Integration & Implementation Playbook

1. **Snapshot Agent State Per Tick:** Represent every agent in a shared 3D world frame (or embedded 2D plane) with position, linear velocity, nonnegative bounding radius, and linear/angular acceleration caps. Evaluate all agents against one immutable tick snapshot so update order does not bias crowd symmetry.
2. **Require Complete Output Writes:** Pass a reusable mutable `TargetAcceleration` struct into behaviors and ensure every behavior overwrites *both* linear and angular fields—`Priority` passes the output buffer straight through, and `Blend` reuses a scratch buffer across children.
3. **Wire Avoidance with Explicit Arbitration:**
   - Use **Priority** (`[AvoidCollisions, Seek/FollowPath]`, threshold `0.001`) when imminent collisions should hard-override goal movement.
   - Use **Blend** (starting with unit weights and query radius `8` world units) when smooth simultaneous goal pursuit and gentle sidestepping are preferred, clamping the summed vector by magnitude and safely normalizing zero vectors to zero.
4. **Decide on Proximity Caching vs. Spatial Partitioning:** Preserve per-frame tag caching only if porting for exact single-threaded Godot parity (and watch for frame-zero initialization). For multi-agent ports or large crowds, replace the linear scan with an uncached spatial grid or BVH query each tick.
5. **Feed Output to Your Locomotion Motor:** Integrate velocity ($\mathbf{v}' = \mathbf{v} + \mathbf{a}\Delta t$, clamped to max speed) and position ($\mathbf{x}' = \mathbf{x} + \mathbf{v}'\Delta t$), then layer hard physics separation or navmesh clamping on top—steering arbitration alone does not guarantee collision-free trajectories.

## Performance Budget, Trade-offs & Verification

- **Complexity:** Scanning $N$ agents with $K$ candidates passing the radius gate costs $N - 1$ squared-distance checks plus up to $2K$ square roots per agent; across $A$ agents sharing one flat list, a full pass scales as $O(A^2)$. Per-agent persistent scratch is $O(1)$ outside the agent list and neighbor tags.
- **Trade-offs & Pitfalls:**
  - *Conservative near-miss braking:* The scalar estimate $s = |\mathbf{p}| - |\mathbf{v}|t$ underestimates true closest separation $|\mathbf{p} + \mathbf{v}t|$, occasionally triggering avoidance on glancing passes.
  - *Parallel/overlapping blind spot:* Zero relative velocity ($|\mathbf{v}|^2 = 0$) or nonpositive $t$ is rejected even if two agents already overlap—pair predictive avoidance with a dedicated separation behavior for dense crowds.
  - *Shared tag corruption:* Because `GSAIRadiusProximity` mutates tags on candidate agents directly, overlapping same-frame queries across different owners sharing tags will interfere unless each query uses fresh uncached scans or owner-local buffers.
- **Verification Checklist:**
  - Run the analytical fixture at frame 1: owner at `(0,0,0)`, velocity `(2,0,0)`, radius `0.5`, query radius `8`, linear limit `4`; stationary neighbors at `(8,0,0)` and `(6,0.5,0)` (radius `0.5`). Assert count = `2`, winner = second neighbor (`t = 3`), avoidance output = `(0,-4,0)` with angular `0`, priority selects index `0`, and a unit-weighted blend with goal `(3,0,0)` clamps `(3,-4,0)` to `(2.4,-3.2,0)` within `1e-6`.
  - Test strict boundary conditions: candidate at exact distance `query_radius + neighbor_radius` emits zero callbacks; equal relative velocities and `t = 0` are rejected; equal qualifying positive times preserve the first accepted neighbor; priority with threshold `1` and child magnitudes `1.0` then `0.5` returns index `1` with the second child's exact acceleration.

## Source & Licensing

- **Repository:** [https://github.com/GDQuest/godot-steering-ai-framework](https://github.com/GDQuest/godot-steering-ai-framework)
- **License:** MIT
