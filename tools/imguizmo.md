---
title: ImGuizmo
tagline: Immediate-mode 3D transform gizmos with ray-picked handles, fixed drag planes, and cumulative snapping for game editors and web viewports.
kind: tool
category: cli-pipeline
platforms:
  - cpp
  - universal
tags:
  - gizmo
  - editor-tools
  - 3d-math
  - ray-picking
  - imgui
  - viewport
  - transform
license: MIT
repo_url: https://github.com/CedricGuillemet/ImGuizmo
demo_url: ""
image_url: https://raw.githubusercontent.com/CedricGuillemet/ImGuizmo/master/images/ImViewGizmo.gif
install_cmd: git clone https://github.com/CedricGuillemet/ImGuizmo.git
author:
  github: CedricGuillemet
  name: Cedric Guillemet
  url: https://github.com/CedricGuillemet
verify_note: Reviewed CedricGuillemet/ImGuizmo ray picking, screen-factor scaling, drag-plane solving, and snap threshold logic.
agent_prompt: |
  You are helping a game developer integrate CedricGuillemet/ImGuizmo (https://github.com/CedricGuillemet/ImGuizmo) or port its 3D transform gizmo math into an editor viewport (e.g., Three.js, WebGPU, or custom C++/Rust engine).
  1. Read the repository README and MIT LICENSE before copying or adapting code.
  2. Inspect the key source symbols in src/ImGuizmo.cpp and src/ImGuizmo.h:
     - Ray construction & context: ComputeMouseRay, ComputeContext, mGizmoSizeClipSpace, mScreenFactor
     - Hit testing & constraints: PointOnSegment, CanActivate, HandleTranslation, mTranslationPlanOrigin, mScale, ComputeAngleOnPlan, ComputeSnap
     - Public API: Manipulate, ComputeMouseRay in src/ImGuizmo.h
  3. Ask whether the user wants to embed ImGuizmo directly with Dear ImGui or write a clean TypeScript/Three.js or Rust port of the handle picker and constraint solver.
  4. Ask before adding dependencies or overwriting existing editor/viewport files.
  5. Preserve key invariants: freeze screen factor F during capture, solve drags against the press-time snapshot rather than accumulating per-frame deltas, reject near-parallel plane rays (|n·D| < 1e-6 or t < 0), and snap cumulative values before composing the absolute world matrix.
  6. Verify with a deterministic +X axis drag fixture, an 11.999 px vs 12.0 px segment hit test, a parallel-ray hold test, an X-scale ratio check, and a +pi/2 Z-rotation test.
capabilities:
  - cli-pipeline
  - webgpu-optimization
  - weather-precipitation
  - wind-simulation
  - procedural-cities
  - living-cities
  - lod-impostors
search_terms:
  - game engine architecture
  - profiling pipeline
  - realistic weather
  - dynamic weather
  - procedural cities
  - urban environments
  - WebGPU performance
  - draw call optimization
  - gizmo
  - editor tools
technology:
  - C++
threejs_integration: ready
related:
  - puffin
  - gltfjsx
  - offsetallocator
  - webgpu-inspector
---

> Open-source project by **[CedricGuillemet](https://github.com/CedricGuillemet)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Every 3D level editor, scene inspector, or AI-assisted authoring tool eventually needs responsive translate, rotate, and scale handles that feel steady from any camera angle. **ImGuizmo** is the gold-standard immediate-mode 3D manipulation widget for Dear ImGui—and just as importantly for browser and WebGPU builders, its single-file C++ core encodes clean, battle-tested geometric solutions for constant-screen-size handle projection, ray-plane constraint solving, and jitter-free snapping.

For Directed Games creators building custom Three.js/WebGPU editors or tooling alongside **Directed Workbench**, studying or porting ImGuizmo's solver avoids classic viewport-gizmo bugs: handles that explode near grazing camera angles, snapped transforms that drift when the pointer pauses, or undo stacks flooded with one entry per mouse-move event.

## Technical Architecture & Key Source Files

ImGuizmo decouples viewport camera projection from handle hit-testing and press-to-release constraint math inside `src/ImGuizmo.cpp` and `src/ImGuizmo.h`.

- **Pointer ray & screen-size normalization** ([ImGuizmo.cpp#L882-L938](https://github.com/CedricGuillemet/ImGuizmo/blob/5b473bc30438dc128520b90b688745bca85c4a91/src/ImGuizmo.cpp#L882-L938), [ImGuizmo.cpp#L1185-L1234](https://github.com/CedricGuillemet/ImGuizmo/blob/5b473bc30438dc128520b90b688745bca85c4a91/src/ImGuizmo.cpp#L1185-L1234), [ImGuizmo.cpp#L785-L800](https://github.com/CedricGuillemet/ImGuizmo/blob/5b473bc30438dc128520b90b688745bca85c4a91/src/ImGuizmo.cpp#L785-L800)): `ComputeMouseRay` unprojects finite/infinite clip endpoints into an origin and unit world ray, while `ComputeContext` and `mScreenFactor` compute a camera-distance scale factor `F` (driven by `mGizmoSizeClipSpace = 0.1`) so arrows, plane quads, and rings maintain consistent visual size across zoom levels.
- **Hover picking & activation gates** ([ImGuizmo.cpp#L1781-L1788](https://github.com/CedricGuillemet/ImGuizmo/blob/5b473bc30438dc128520b90b688745bca85c4a91/src/ImGuizmo.cpp#L1781-L1788), [ImGuizmo.cpp#L2292-L2334](https://github.com/CedricGuillemet/ImGuizmo/blob/5b473bc30438dc128520b90b688745bca85c4a91/src/ImGuizmo.cpp#L2292-L2334), [ImGuizmo.cpp#L1283-L1301](https://github.com/CedricGuillemet/ImGuizmo/blob/5b473bc30438dc128520b90b688745bca85c4a91/src/ImGuizmo.cpp#L1283-L1301)): Axis handles are picked by testing screen distance against the projected `[0.1F, F]` segment using a strict `< 12` pixel threshold (`PointOnSegment`), while plane handles intersect the handle plane and test normalized local dot products against quad bounds. `CanActivate` and `GetTripodState` bind capture to a single editing ID.
- **Constrained drag planes & snapping** ([ImGuizmo.cpp#L2336-L2458](https://github.com/CedricGuillemet/ImGuizmo/blob/5b473bc30438dc128520b90b688745bca85c4a91/src/ImGuizmo.cpp#L2336-L2458), [ImGuizmo.cpp#L2573-L2662](https://github.com/CedricGuillemet/ImGuizmo/blob/5b473bc30438dc128520b90b688745bca85c4a91/src/ImGuizmo.cpp#L2573-L2662), [ImGuizmo.cpp#L1340-L1357](https://github.com/CedricGuillemet/ImGuizmo/blob/5b473bc30438dc128520b90b688745bca85c4a91/src/ImGuizmo.cpp#L1340-L1357)):
  - *Axis translation* constructs a camera-facing plane containing axis `a` via double cross product `n = normalize(a × (a × c))` (where `c` runs from eye to pivot) and projects displacement onto `a` to strip lateral noise.
  - *Plane & screen translation* drag on the basis normal or negative camera forward direction.
  - *Axis scaling* uses fixed local plane normals (`Y`, `Z`, `X` for `X`, `Y`, `Z` handles respectively) and computes axial hit ratios clamped to `>= 0.001`; uniform scaling maps horizontal pointer motion at `0.01` per pixel.
  - *Rotation* measures signed angular progress on the axis plane via `ComputeAngleOnPlan` and converts snap steps from degrees to radians.
  - *Snapping* (`ComputeSnap`) rounds remainder `r = fmod(value, s)` toward the nearest multiple only when `|r| / s` crosses a threshold band (`< τ` or `> 1 - τ`).
- **Public API surface** ([ImGuizmo.h#L184-L223](https://github.com/CedricGuillemet/ImGuizmo/blob/5b473bc30438dc128520b90b688745bca85c4a91/src/ImGuizmo.h#L184-L223), [ImGuizmo.h#L263-L309](https://github.com/CedricGuillemet/ImGuizmo/blob/5b473bc30438dc128520b90b688745bca85c4a91/src/ImGuizmo.h#L263-L309)): Updates a caller-owned column-major 4x4 matrix in place and optionally writes a frame delta matrix.

## Integration & Implementation Playbook

When wiring ImGuizmo into a C++ editor or porting its solver to TypeScript/Three.js or Rust:

1. **Isolate camera conventions in a thin adapter**: Expose `project(worldPos) -> viewportPixel` and `ray(viewportPixel) -> (origin, unitDir)`. Derive screen factor `F` from `0.05 * viewportHeight / pixelDist(project(pivot), project(pivot + cameraRight))` and keep all picking comparisons in consistent viewport-relative CSS/device pixels.
2. **Generate visual handles and pick targets from the same geometry**: Use `[0.1F, F]` axis segments (12 px strict threshold), `[0.2F, 0.4F]` in-plane quads, and 48-segment rotation rings at radius `1.2F`. Only run hover picking while no handle is captured, breaking ties by closest pixel distance then deterministic handle order.
3. **Snapshot state on press and freeze `F`**: On primary pointer down over an active handle, store the node ID, starting world matrix, pivot, orthonormal basis, frozen `F`, press pixel, and initial ray-plane hit `H0`. Abort capture if `|n · D| < 1e-6` or hit distance `t < 0`.
4. **Solve cumulatively from the snapshot**: On every drag update, hold the previous preview whenever the ray becomes parallel or behind the camera (`t < 0`). Compute total displacement `(H - H0)` projected onto allowed axes, scale ratio `(a · (H - p)) / (a · (H0 - p))` (guarding `|denom| < 1e-6`), or unwrapped `atan2(n · (u × v), u · v)` rotation. Apply `ComputeSnap` (e.g., `τ = 0.375` with `0.5` unit / `15°` / `0.1` scale steps) to the cumulative value before composing the absolute world matrix.
5. **Commit clean undo transactions**: Multiply by `parentWorld⁻¹` for hierarchical scene graphs, publish live previews during drag, emit an optional frame delta `M_new * M_prev⁻¹`, and push exactly one undo record on release (or restore the press snapshot on Escape/cancel).

## Performance Budget, Trade-offs & Verification

- **Runtime footprint**: Idle hover picking for three 48-segment rotation rings costs 144 projections and up to 144 segment-distance tests (~1.15 KB of cached `vec2` screen coordinates). An active axis drag reduces to a single ray-plane intersection and dot-product projection—negligible even on mobile browsers.
- **Common pitfalls**:
  - *Viewport/DPI pick offset*: Mixing canvas-local pixels with window-space or HiDPI pointer coordinates shifts hit regions smoothly across the screen.
  - *Grazing-angle spikes*: Skipping the `|n · D| < 1e-6` or small scale-anchor denominator guard causes transforms to teleport to infinity.
  - *Stationary snap drift*: Snapping per-frame deltas instead of cumulative offset from the press snapshot causes objects to creep while holding the mouse still.
  - *Sheared parent hierarchies*: Guard non-invertible parent transforms and restrict minimal ports to clean TRS matrices rather than silently introducing skew.
- **Verification checklist**:
  - **Axis + snap fixture**: Capture `+X` at origin `(0, 0, 0)` with camera on `+Z` (`n = (0, 0, 1)`). Inject `-Z` rays from `(0.5, 0, 4)` and `(1.875, 0, 4)` with snap step `0.5` and `τ = 0.375`—assert raw delta `1.375` snaps to `1.5`, repeated drag samples emit identity delta, and release logs one undo entry.
  - **Threshold & safety checks**: Confirm an `11.999` px miss picks a segment while `12.0` px does not; confirm a parallel ray leaves the preview untouched; verify X-axis scale uses local `Y` as its drag plane and outputs ratio `2.0` when axial distance doubles; verify `+Z` rotation from `+X` to `+Y` equals `+π/2` within `1e-6` rad.

## Source & Licensing

- **Repository**: [https://github.com/CedricGuillemet/ImGuizmo](https://github.com/CedricGuillemet/ImGuizmo)
- **License**: MIT — permissive for commercial, indie, and web-based editors and games.
