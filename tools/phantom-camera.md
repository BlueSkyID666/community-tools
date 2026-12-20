---
title: "Phantom Camera"
tagline: "Cinemachine-style virtual camera rig director for Godot with layer-masked priority selection and rule-driven live pose blends."
kind: library
category: gameplay-physics
platforms:
  - godot
tags:
  - virtual-camera
  - camera-rig
  - cinemachine
  - godot
  - gdscript
  - camera-blending
  - cutscenes
license: "MIT"
repo_url: "https://github.com/ramokz/phantom-camera"
demo_url: ""
image_url: https://repository-images.githubusercontent.com/559228411/be7b048a-0587-476f-8fc8-f25fd2e2125f
install_cmd: "git clone https://github.com/ramokz/phantom-camera.git"
author:
  github: "ramokz"
  name: "ramokz"
  url: "https://github.com/ramokz"
agent_prompt: |
  Before integrating or porting virtual camera direction from `ramokz/phantom-camera`, read the upstream `README.md` and `LICENSE` (MIT).

  Inspect these key GDScript source files:
  - `addons/phantom_camera/scripts/phantom_camera_host/phantom_camera_host.gd` (`host_layers`, `_enter_tree`, `_assign_new_active_pcam`, `_tween_value_checker`, `_camera_zoom`, `_tween_director_resource_checker`, `to_phantom_cameras`, `_tween_follow_checker`, `_pcam_follow`, `_pcam_tween`, `_cam_fov_changed`, `_tween_interpolate_value`, `_pcam_visibility_changed`, `_set_layer`, `pcam_priority_updated`, `set_interpolation_mode`)
  - `addons/phantom_camera/scripts/resources/tween_director_resource.gd` (`from_type`)
  - `addons/phantom_camera/scripts/resources/tween_resource.gd` (`duration`)

  Then integrate Phantom Camera in Godot or port its priority host and tween-director rules to Three.js / WebGPU / Unity / Rust:
  1. Ask the user before installing addons or overwriting existing camera controllers.
  2. Bind one host per render camera, disable competing camera smoothing, select the last highest-priority visible rig matching the host's layer mask on any topology/priority/visibility change, and capture the *actual rendered camera pose* as the blend origin on mid-blend interruptions so handoffs never snap.
  3. Resolve transition parameters from the incoming rig first, then apply matching directional `(from -> to)` director rules in list order (last match wins), always interpolating toward the incoming rig's *live* updated pose each tick.
  4. Verify with the 2D fixture (mask `1`, active `A` at `(2,0)` prio `2`, eligible `B` at `(10,4)` zoom `(2,2)` prio `4`, ignored prio-99 on mask `2`, wildcard `0.5s` linear overridden by `A->B` `2s` quad ease-in: at `t=1s`, `u=0.5, w=0.25` -> exact `(4,1)` zoom `(1.25,1.25)`; at `t=2s` -> `(10,4)` zoom `(2,2)` with 1 completion), plus mid-blend interruption (`dt=0` stays `(4,1)`), zero-duration cut, and moving-target tracking tests.
verify_note: "Reviewed ramokz/phantom-camera host priority selection, live tween blending, and tween director resources at commit 83f3b1a."
capabilities:
  - gameplay-physics
  - environmental-interaction
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
  - destruction-fracture
search_terms:
  - game physics
  - gameplay systems
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
  - destructible environments
  - real-time fracture
  - virtual camera
  - camera rig
technology:
  - Godot
threejs_integration: reference
related:
  - bitecs
  - camera-controls
  - limboai
  - recastnavigation
---

> Open-source project by **[ramokz](https://github.com/ramokz)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Hard-coding camera states inside player scripts falls apart the moment a game mixes exploration follow-cams, boss-arena framing, dialogue close-ups, and mid-cutscene interruptions. **Phantom Camera** brings a clean Cinemachine-inspired **virtual camera rig & director** architecture to Godot: scenes declare any number of lightweight virtual rigs with visibility, layer masks, and integer priorities, while a single camera host smoothly blends the real render camera from its actual current pose toward whichever rig currently wins—applying pair-specific transition overrides (`from -> to`) on handoffs.

For Directed Games teams building cinematic 2D or 3D games in Godot—or porting a declarative camera director into **Three.js / WebGPU** for browser experiences—Phantom Camera cleanly decouples *where shots want to be* from *how the render camera transitions between them*, guaranteeing seamless interrupted blends even when targets are actively moving.

## Technical Architecture & Key Source Files

A single `PhantomCameraHost` owns the real render camera, watches registered rigs on matching layers, resolves tween overrides through ordered `TweenDirectorResource` lists, and ticks blends deterministically.

- **Layer-masked priority election**: [`phantom_camera_host.gd#L53-L85`](https://github.com/ramokz/phantom-camera/blob/83f3b1a780460bb484e0732dfede9a1f9f6f1e9f/addons/phantom_camera/scripts/phantom_camera_host/phantom_camera_host.gd#L53-L85) (`host_layers`), [`phantom_camera_host.gd#L1235-L1362`](https://github.com/ramokz/phantom-camera/blob/83f3b1a780460bb484e0732dfede9a1f9f6f1e9f/addons/phantom_camera/scripts/phantom_camera_host/phantom_camera_host.gd#L1235-L1362) (`_pcam_visibility_changed`, `_set_layer`, `pcam_priority_updated`), and [`phantom_camera_host.gd#L265-L282`](https://github.com/ramokz/phantom-camera/blob/83f3b1a780460bb484e0732dfede9a1f9f6f1e9f/addons/phantom_camera/scripts/phantom_camera_host/phantom_camera_host.gd#L265-L282) (`_enter_tree`) filter rigs by dimension (2D vs. 3D), visibility, and a 20-bit layer mask (default bit 1). Full scans start at priority `-1` and replace on `>=`, so the last tied rig in registry order wins.
- **Interruption-safe origin capture & active handoff**: [`phantom_camera_host.gd#L414-L558`](https://github.com/ramokz/phantom-camera/blob/83f3b1a780460bb484e0732dfede9a1f9f6f1e9f/addons/phantom_camera/scripts/phantom_camera_host/phantom_camera_host.gd#L414-L558) (`_assign_new_active_pcam`, `_tween_value_checker`) and [`phantom_camera_host.gd#L640-L688`](https://github.com/ramokz/phantom-camera/blob/83f3b1a780460bb484e0732dfede9a1f9f6f1e9f/addons/phantom_camera/scripts/phantom_camera_host/phantom_camera_host.gd#L640-L688) (`_camera_zoom`) immediately promote the winning rig and—whenever a valid outgoing rig existed—snapshot the **real render camera's current world transform** as the blend origin. Interrupting an in-progress blend therefore continues smoothly from where the camera physically sits rather than snapping to the outgoing rig. Without a prior rig, the host seeds its start pose from the incoming rig (keeping 2D zoom sourced from the real camera).
- **Ordered directional tween-director overrides**: [`phantom_camera_host.gd#L690-L764`](https://github.com/ramokz/phantom-camera/blob/83f3b1a780460bb484e0732dfede9a1f9f6f1e9f/addons/phantom_camera/scripts/phantom_camera_host/phantom_camera_host.gd#L690-L764) (`_tween_director_resource_checker`, `to_phantom_cameras`), [`tween_director_resource.gd#L15-L68`](https://github.com/ramokz/phantom-camera/blob/83f3b1a780460bb484e0732dfede9a1f9f6f1e9f/addons/phantom_camera/scripts/resources/tween_director_resource.gd#L15-L68) (`from_type`), and [`tween_resource.gd#L11-L41`](https://github.com/ramokz/phantom-camera/blob/83f3b1a780460bb484e0732dfede9a1f9f6f1e9f/addons/phantom_camera/scripts/resources/tween_resource.gd#L11-L41) (`duration`, defaulting to `1.0 s`, linear, ease-in-out) inspect every director rule in order. When both `from` and `to` selectors match (via wildcard, rig ID, or assigned tween-resource ID, forbidding explicit self-matches to the outgoing rig), all three tween parameters are replaced—meaning the **last matching rule wins**, not the most specific.
- **Live-destination pose interpolation**: [`phantom_camera_host.gd#L806-L1191`](https://github.com/ramokz/phantom-camera/blob/83f3b1a780460bb484e0732dfede9a1f9f6f1e9f/addons/phantom_camera/scripts/phantom_camera_host/phantom_camera_host.gd#L806-L1191) (`_tween_follow_checker`, `_pcam_follow`, `_pcam_tween`, `_cam_fov_changed`, `_tween_interpolate_value`) and [`phantom_camera_host.gd#L1417-L1433`](https://github.com/ramokz/phantom-camera/blob/83f3b1a780460bb484e0732dfede9a1f9f6f1e9f/addons/phantom_camera/scripts/phantom_camera_host/phantom_camera_host.gd#L1417-L1433) (`set_interpolation_mode`) update the active rig *before* reading its destination each tick, blending from the frozen start state toward the live moving target across position, 2D angle/zoom (with optional pixel rounding), 3D orthonormalized quaternion orientation, and lens FOV.

## Integration & Implementation Playbook

Key contracts to uphold when porting this director to Three.js/WebGPU or another engine:

- **Single camera writer**: The host owns active-rig state, captured start pose, resolved tween parameters, and elapsed timer; the render camera is purely an output sink. Disable built-in camera smoothing and never let lifecycle callbacks (`active`, `interrupted`, `completed`) directly mutate camera transforms.
- **Consistent rescan policy**: Upstream's incremental event branches have subtle edge cases (e.g., skipping visibility on one non-active priority update). In a clean port, run a full deterministic scan on every add, remove, visibility, priority, or mask change, skipping reassignment if the winning rig ID did not change, and freezing the camera output cleanly if zero rigs qualify.
- **Units & 3D rotation**: Use world units for positions, radians for 2D angles, dimensionless vectors for 2D zoom, and unit quaternions with shortest-arc `slerp` for 3D camera rotations.

Implementation steps:

1. **Bind host & register rigs**: Attach one host per render camera, maintain a stable dimension-partitioned registry, and ensure every rig exposes world-space pose plus its default `(duration, curve, ease)` configuration.
2. **Elect active rig & resolve director overrides**: On any eligibility change, pick the last highest-priority visible rig sharing a layer bit with the host. When the winner changes, capture the render camera's current world pose (or seed from the incoming rig if no outgoing rig existed), emit `interrupted` if a prior blend was mid-flight, copy the incoming rig's tween defaults, and scan ordered director rules (last matching rule overwrites all three parameters).
3. **Tick once after gameplay transforms**: Execute the camera tick *after* player/target transforms update and *before* rendering (physics cadence for 2D, idle/render frame for 3D, or explicit manual tick). Update the active rig first so its destination reflects the current frame.
4. **Evaluate blend & emit completion once**: For `D > 0`, advance `elapsed = min(D, elapsed + dt)` and `u = elapsed / D` (for instant cuts `D == 0` or skip, set `u = 1`). Map `u` through the selected easing curve (`w = u` linear, `w = u^2` quad ease-in, etc.), write `start + w * (liveDest - start)` (and shortest-arc slerp in 3D, with optional 2D position rounding), and fire `completed` exactly once when `elapsed == D`. On subsequent ticks, track the active rig directly.

## Performance Budget, Trade-offs & Verification

- **Per-switch & per-tick cost**: With `N` registered rigs, `R` director rules, and `M` selector entries, a dirty election costs `O(N)` and a handoff rule scan costs `O(R + M)` (e.g., `100` rigs and `20` rules with up to 4 entries/side checks `100` rigs and `<= 160` entries only on switches). Steady tracking and active blending run in `O(1)` time and space—updating one rig and interpolating a fixed set of channels.
- **Common pitfalls**:
  - *Wildcard override surprises*: Because last match wins, placing a catch-all wildcard rule *after* a specific `A -> B` rule silently clobbers the specific transition; always order broad defaults first and specific overrides last.
  - *Interruption snaps*: Almost always caused by seeding the blend origin from the outgoing rig's target pose instead of the real render camera's live interpolated pose, or by a second script writing the camera.
  - *2D angle wrap spin*: Pure scalar angle interpolation across `-pi / +pi` takes the long way around unless endpoints are unwrapped intentionally.
- **Verification checks**:
  - *Priority & director rule fixture (2D)*: Configure host mask `1`, active rig `A` at `(2, 0)`, angle `0`, zoom `(1, 1)`, priority `2`. Make visible rig `B` eligible at `(10, 4)`, zoom `(2, 2)`, priority `4` (`1 s` linear default), plus a decoy visible priority-99 rig on mask `2`. Add a wildcard rule (`0.5 s` linear) followed by an `A -> B` rule (`2 s` quadratic ease-in). Assert `B` wins and selects `2 s` quad ease-in. Tick `dt = 1 s` (`u = 0.5, w = 0.25`): assert exact output `(4, 1)`, angle `0`, zoom `(1.25, 1.25)`. Tick another `1 s`: assert `(10, 4)`, zoom `(2, 2)`, and `completed` count `1`.
  - *Interruption, zero-cut & moving-target checks*: Interrupt at the fixture midpoint (`(4, 1)`) with a 3rd rig and tick `dt = 0`: assert pose stays `(4, 1)` and exactly 1 `interrupted` event fires. Test `duration = 0` and verify the very first tick snaps to destination and completes once. Move `B` to `(14, 4)` before the second fixture tick and verify the blend arrives at `(14, 4)` rather than a stale cached endpoint.

## Source & Licensing

- **Repository**: [https://github.com/ramokz/phantom-camera](https://github.com/ramokz/phantom-camera)
- **License**: `MIT` — permissive open-source license suitable for indie and commercial games with attribution.
