---
title: raylib (2D Platformer Camera)
tagline: Five switchable 2D platformer camera policies—direct, map-clamped, smooth pursuit, grounded vertical recenter, and dead-zone.
kind: library
category: gameplay-physics
platforms:
  - cpp
  - webgl
tags:
  - 2d-camera
  - platformer
  - follow-camera
  - dead-zone
  - raylib
  - c-library
  - camera-feel
license: Zlib
repo_url: https://github.com/raysan5/raylib
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/raysan5/raylib.git
author:
  github: raysan5
  name: Ramon Santamaria (raysan5)
  url: https://github.com/raysan5
agent_prompt: |
  First read the README and Zlib license in raysan5/raylib.
  Inspect the five switchable 2D platformer camera policies in `examples/core/core_2d_camera_platformer.c` (`PLAYER_HOR_SPD`, `cameraUpdaters`, `BeginMode2D`, `UpdatePlayer`, `GetWorldToScreen2D`, `minEffectLength`, `evenOutTarget`, `GetScreenToWorld2D`).
  Integrate raylib or port all five follow policies (direct follow, world-bounds clamp, distance-gated smooth pursuit, grounded horizontal-direct / vertical-even-out recentering, and 40%-60% screen dead-zone window) cleanly into the user's 2D game engine (HTML5 Canvas, PixiJS, Three.js orthographic, Godot, or C/Rust). In a hardened production port, seed map bounds from the first rectangle (avoiding the upstream +/-1000 sentinel bounds bug on translated maps) and cap smooth-follow step distance so long frame stalls never overshoot the player.
  Ask before modifying existing camera transforms or input handlers.
  Verify with deterministic unit tests: clamp policy stubbed projector fixture (`800x450`, player `(400,280)`, rect `(0,0,1000,600)` -> exact offset `(350,225)`), smooth follow dead-band (`L=10` unchanged, `L=20` moves to `(15,0)` at `dt=0.5`), landing latch strict passage snapping, and dead-zone inverse queries at `(320,180)` and `(480,270)` using incoming camera state.
verify_note: Reviewed raysan5/raylib examples/core/core_2d_camera_platformer.c five-policy 2D platformer camera implementation.
capabilities:
  - gameplay-physics
  - environmental-interaction
  - procedural-cities
  - living-cities
search_terms:
  - game physics
  - gameplay systems
  - procedural cities
  - urban environments
  - 2d camera
  - platformer
  - follow camera
  - dead zone
  - raylib
  - c library
technology:
  - C++
  - WebGL
threejs_integration: reference
related:
  - behaviortree-cpp
  - bevy-replicon
  - bitecs
  - box2d
---

> Open-source project by **[raysan5](https://github.com/raysan5)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Camera feel makes or breaks a 2D platformer: hard-locking the camera to the player's feet makes every tiny jump nauseating, while overly sluggish smoothing leaves players jumping blindly offscreen. **raylib's 2D platformer camera example** packs five classic, switchable 2D follow policies into a single 300-line C file so developers can compare direct tracking, map-edge clamping, smooth pursuit, grounded vertical recentering, and screen dead-zones side by side on the same persistent camera state.

For indie creators and coding agents prototyping 2D side-scrollers, Metroidvanias, or tactical pixel-art games in HTML5 Canvas, Three.js orthographic views, or native C/Rust, this example is a compact, crystal-clear behavioral spec for camera feel.

## Technical Architecture & Key Source Files

All five policies mutate a single persistent `Camera2D` struct (`target` in world space, `offset` in viewport pixels, `zoom`, `rotation = 0`) driven by the player's foot position, vertical velocity, and grounded flag:

- **Camera Policy Table & Frame Loop:** [`PLAYER_HOR_SPD`](https://github.com/raysan5/raylib/blob/1afdde72024e1baa55a7564c32ba140811d0188e/examples/core/core_2d_camera_platformer.c#L21-L38), [`cameraUpdaters`](https://github.com/raysan5/raylib/blob/1afdde72024e1baa55a7564c32ba140811d0188e/examples/core/core_2d_camera_platformer.c#L53-L102), [`BeginMode2D`](https://github.com/raysan5/raylib/blob/1afdde72024e1baa55a7564c32ba140811d0188e/examples/core/core_2d_camera_platformer.c#L105-L157), and [`UpdatePlayer`](https://github.com/raysan5/raylib/blob/1afdde72024e1baa55a7564c32ba140811d0188e/examples/core/core_2d_camera_platformer.c#L169-L210) step horizontal movement (`±200·dt`), gravity (`+400·dt`), jump impulse (`-350`), top-edge platform snapping, mouse-wheel zoom (`[0.25, 3.0]`), and live mode cycling before rendering world geometry inside the 2D camera and HUD overlays outside it.
- **Direct & Map-Clamped Follow:** [`GetWorldToScreen2D`](https://github.com/raysan5/raylib/blob/1afdde72024e1baa55a7564c32ba140811d0188e/examples/core/core_2d_camera_platformer.c#L212-L234) powers the map-clamping policy: starting from centered target/offset (`D/2`), it computes aggregate min/max corners across environment rectangles, projects both to screen space, and adjusts `offset` whenever the max corner falls short of `D` (`D + c - b`) or the min corner exceeds `0` (`c - a`, overriding on small maps).
- **Smooth Pursuit & Grounded Vertical Recentering:** [`minEffectLength`](https://github.com/raysan5/raylib/blob/1afdde72024e1baa55a7564c32ba140811d0188e/examples/core/core_2d_camera_platformer.c#L236-L251) implements distance-gated smooth follow—moving `target` toward `player` by $\max(30, 0.8L) \cdot dt$ only when Euclidean separation $L > 10$ world units. [`evenOutTarget`](https://github.com/raysan5/raylib/blob/1afdde72024e1baa55a7564c32ba140811d0188e/examples/core/core_2d_camera_platformer.c#L253-L293) tracks X directly while latching a persistent vertical goal whenever the player is grounded with zero vertical velocity at a new height, then gliding Y at `700·dt` until strictly crossing the goal.
- **Screen-Space Dead-Zone Window:** [`GetScreenToWorld2D`](https://github.com/raysan5/raylib/blob/1afdde72024e1baa55a7564c32ba140811d0188e/examples/core/core_2d_camera_platformer.c#L295-L307) unprojects the `40%` and `60%` viewport corners `(0.4W, 0.4H)` and `(0.6W, 0.6H)` using the *incoming* camera transform into world bounds $A$ and $B$, sets `offset` to the `40%` screen corner, and nudges each target axis only when the player leaves $[A, B]$ (`target = P` if `P < A`, `target = A + (P - B)` if `P > B`).

## Integration & Implementation Playbook

1. **Unify Your 2D Camera Transform Adapter:** Use a consistent screen-coordinate transform (e.g., X-right, Y-down: `screen = offset + (world - target) * zoom`, inverse `world = target + (screen - offset) / zoom`) shared identically across rendering, clamp projection queries, and dead-zone inverse queries.
2. **Preserve Policy Contracts While Hardening Edge Cases:**
   - Keep `Camera2D` persistent across frames and modes, and remember the landing-recenter state (`eveningOut` flag + latched `evenOutTarget`) persists unless explicitly cleared on mode change or room transitions.
   - In production builds (outside strict upstream parity tests), initialize clamp bounds from the *first* level rectangle instead of the example's hardcoded `+1000 / -1000` sentinels (which corrupt clamps on maps offset past `X = 1000`), fall back to direct follow on empty rooms, and cap smooth-follow travel distance to `min(step, L)` so a slow frame never overshoots past the player.
3. **Layer Policies for Production Platformers:** Many shipped 2D games combine raylib's ideas into one hybrid rig: dead-zone X tracking + grounded vertical even-out Y tracking + final level-bounds clamping + camera shake offset applied strictly post-policy.

## Performance Budget, Trade-offs & Verification

- **Runtime Cost:** Constant working memory with zero allocations per frame. Player platform collision scans $N$ rectangles; map clamping adds $4N$ min/max comparisons (precomputable once per static room) plus 2 forward projections; dead-zone adds 2 inverse projections; smooth pursuit adds 1 vector length and normalize.
- **Common Pitfalls:**
  - *Sentinel contamination in clamp mode:* Hardcoded `minX = 1000, maxX = -1000` silently pulls the left edge toward `1000` if a room starts at `X = 1200`.
  - *Uncapped smooth step overshoot:* With variable `dt`, `max(30, 0.8L) * dt` can exceed `L` on a frame spike, causing jitter around the player.
  - *Stale landing latch across teleports/mode swaps:* Because the example retains `evenOutTarget` across resets and mode switches, switching back into landing mode can suddenly pan Y toward an old platform unless reset on teleport.
- **Verification Checklist:**
  - *Clamp stub fixture:* `800×450` viewport, player `(400, 280)`, rect `(0,0,1000,600)`, stubbed projections `(700, 500)` for max and `(50, 0)` for min → assert both queries receive centered `(400,280)/(400,225)` and final offset is `(350, 225)` (min branch overrides max branch on X).
  - *Smooth dead-band check:* Target `(0,0)`, `dt = 0.5`: player at `(10,0)` must not move target; player at `(20,0)` must move target to `(15,0)`.
  - *Landing strict-cross check:* Latch `Y = 70` from `target.y = 0` while grounded and stationary; at `dt = 0.1` (`700 * 0.1 = 70`), the first tick reaches `70` while remaining active, and the following tick clears the flag at `70`.
  - *Dead-zone query order check:* Verify both inverse queries evaluate against the *incoming* camera at `(320, 180)` and `(480, 270)` before writing the new offset `(320, 180)` and updated target.

## Source & Licensing

- **Repository:** [https://github.com/raysan5/raylib](https://github.com/raysan5/raylib)
- **License:** Zlib
