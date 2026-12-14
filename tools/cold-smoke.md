---
title: Cold Smoke
tagline: Floating-origin camera rebasing and terrain-tangent skier alignment for vast procedural WebGL/WebGPU mountain slopes.
kind: library
category: gameplay-physics
tags:
  - floating-origin
  - ski-camera
  - terrain-tangent
  - javascript
  - procedural-terrain
  - camera-system
  - webgl
license: MIT
repo_url: https://github.com/huiskylabs/cold-smoke
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/huiskylabs/cold-smoke.git
author:
  github: huiskylabs
  name: Huisky Labs
  url: https://github.com/huiskylabs
agent_prompt: |
  Read the README and MIT license in huiskylabs/cold-smoke first.
  Inspect the floating-origin rebase and terrain-tangent placement hook in `src/99_main.js` (`updateOrigin`, `Course`).
  Adapt or port the camera-relative floating-origin pipeline (rebasing world coordinates around the active camera pose, rebuilding visible terrain/foliage/course patches around horizontal XZ, and projecting actor yaw onto the terrain tangent normal) into the user's Three.js/WebGPU or JavaScript terrain game. Extend the reference camera hook with terrain-clearance boom ray/height sampling so fast downhill chase cameras never clip crests.
  Ask before modifying existing camera rigs or terrain streaming chunk managers.
  Verify by testing yaw=0 tangent alignment on flat ground (expecting forward -Z), placing a ridge between target and desired eye to assert positive terrain clearance at every sampled point, and shifting both player and camera across an origin rebase boundary while confirming projected screen coordinates stay within 1 pixel of an unre-based reference.
verify_note: Reviewed huiskylabs/cold-smoke src/99_main.js camera origin rebasing and terrain-tangent alignment hooks.
---

> Open-source project by **[huiskylabs](https://github.com/huiskylabs)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Large procedural outdoor worlds—whether snow-covered mountain runs, endless dunes in **Directed Desert**, or high-speed coastal descents—quickly suffer from 32-bit float jitter when players travel kilometers from the origin, and teleporting cameras to showcase vistas or replay shots breaks streamed terrain chunks unless every visible system rebases atomically. **Cold Smoke** provides a lean, zero-bloat JavaScript pattern for camera-relative floating-origin rebasing paired with terrain-normal tangent projection.

For Directed Games creators building expansive Three.js or WebGPU outdoor experiences, Cold Smoke's camera-rebase hook is directly useful both for jitter-free open-world rendering and for deterministic automated camera capture (e.g., scripted visual QA shots or replay flybys across distant mountain patches).

## Technical Architecture & Key Source Files

Cold Smoke keeps simulation coordinates in absolute world space (Y-up, XZ horizontal travel) while shifting every rendered subsystem into a camera-centered local frame before drawing:

- **Floating-Origin Rebase & Deterministic Capture Hook:** [`updateOrigin`](https://github.com/huiskylabs/cold-smoke/blob/1922bb2eb0f00df6ed637e1859d02686875d6096/src/99_main.js#L407-L416) rebases the render origin directly to a requested camera pose before configuring lens FOV and roll, refreshes surrounding procedural terrain patches around the camera's XZ footprint, resubmits the skier relative to the new origin, updates trees with current aspect ratio, refreshes course gates, and steps render globals at a nominal `1/60 s` interval with zero simulation delta for a coherent snapshot frame.
- **Terrain-Tangent Heading Alignment:** [`Course`](https://github.com/huiskylabs/cold-smoke/blob/1922bb2eb0f00df6ed637e1859d02686875d6096/src/99_main.js#L417-L424) demonstrates sampling ground elevation and projecting a yaw-derived horizontal heading $\mathbf{h} = (\sin\theta, 0, -\cos\theta)$ onto the local slope plane via $\mathbf{t} = \operatorname{normalize}(\mathbf{h} - (\mathbf{h} \cdot \hat{\mathbf{n}})\hat{\mathbf{n}})$, retaining the previous valid tangent whenever the projection length approaches zero on sheer vertical walls.

## Integration & Implementation Playbook

1. **Separate Simulation Space from Render Space:** Store authoritative player, gate, and camera coordinates in double-precision (JS `number` / `f64`) absolute world space, and subtract the active render origin before writing vertex uniforms, instance matrices, or frustum-culling bounds—applying the exact same origin shift across terrain, characters, foliage, and props so nothing drifts apart.
2. **Order Teleport & Replay Rebuilds Properly:** When jumping the camera to a distant vista or benchmark pose, place the camera and rebase the origin *first*, derive the required XZ terrain footprint from that pose, stream or regenerate surrounding patches until near-surface geometry stabilizes, capture the view or replay segment, and discard stale patch updates before returning control to the live chase camera.
3. **Extend the Hook with a Crest-Safe Chase Boom:** Because the upstream hook establishes coherent static/cut views rather than a full chase solver, build your live follow camera behind the projected slope tangent at your chosen boom length $L$ and height clearance. Sample the segment from look-target to desired eye at terrain-cell spacing $d$, raising or shortening the boom whenever terrain breaches clearance, and retest clearance after temporal smoothing so damping never dips through a ridge.
4. **Guard Tangent Degeneracies:** Always cache the last normalized tangent vector so steep cliffs where $\mathbf{h} \parallel \hat{\mathbf{n}}$ never emit `NaN` camera bases or inverted roll.

## Performance Budget, Trade-offs & Verification

- **Sampling & Streaming Cost:** Checking terrain clearance along a boom of length $L$ over cell spacing $d$ requires $\lceil L / d \rceil + 1$ height evaluations per frame. On coarse heightfields, sample conservative cell maxima first and refine only obstructed intervals so sharp crests cannot slip between sparse sample points.
- **Common Pitfalls:**
  - *Partial origin rebasing:* Forgetting to apply the same origin offset to instanced trees, gates, or shadow-map frustums causes sudden visual pop or missing shadows at rebase boundaries.
  - *Unloaded slopes on teleport:* Jumping far down the mountain without awaiting terrain patch regeneration briefly exposes void or low-LOD skirts.
  - *Static-only camera tests:* Testing only stationary viewpoints misses ridge clipping that happens as a damped chase camera crests a hill at speed.
- **Verification Checklist:**
  - Verify flat-patch yaw `0` produces forward tangent `(0, 0, -1)` and that extreme vertical slopes fall back cleanly to the last valid tangent.
  - Place a ridge halfway between the skier look-target and desired camera eye and assert strictly positive terrain clearance at every sampled boom point before and after smoothing.
  - Shift both skier and camera together across an origin rebase threshold and confirm the skier's projected screen pixel stays within `1 px` of an equivalent unre-based render.
  - Alternate teleports between two distant mountain poses, inspecting patch seams, peak memory residency, near-ground clearance, and the first few frames of resumed downhill motion.

## Source & Licensing

- **Repository:** [https://github.com/huiskylabs/cold-smoke](https://github.com/huiskylabs/cold-smoke)
- **License:** MIT
