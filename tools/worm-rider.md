---
title: Worm Rider
tagline: Lightweight Three.js desert worm game featuring a clean last-writer free-camera override for inspecting live gameplay scenes.
kind: library
category: gameplay-physics
tags:
  - camera
  - threejs
  - webgl
  - debug-camera
  - javascript
  - scene-inspection
  - game-camera
license: MIT
repo_url: https://github.com/amirmushichge/worm-rider
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/amirmushichge/worm-rider.git
author:
  github: amirmushichge
  name: Amir Mushich
  url: https://github.com/amirmushichge
agent_prompt: |
  Study `amirmushichge/worm-rider` before modifying any files in the user's project.
  1. Read the repository README and confirm the MIT license terms.
  2. Inspect the camera override and focus logic in `src/game.js` (`camera` around lines 182–192 and `focus` around lines 193–201).
  3. Ask the user whether they want to port this free-camera override into their existing Three.js/WebGPU camera controller or wrap it as a standalone debug inspection rig, and confirm before overwriting files or adding packages.
  4. Implement an optional atomic `(eye, target)` override stage that runs after all chase, shake, collision, and easing modifiers but before view-matrix, frustum, and post-processing uniform updates—keeping lens ownership (FOV, focus distance) explicit and converting world coordinates to local space if the camera is parented.
  5. Verify with an automated check: lock `eye = (0, 2, 10)` and `target = (0, 2, 0)` while applying 120 frames of gameplay camera shake, confirm the rendered eye never drifts and `(0, 2, 0)` stays centered, toggle gameplay FOV to verify your chosen lens policy, clear the override to confirm smooth chase handover, and ensure zero gameplay input leaks during free-fly mode.
verify_note: Reviewed amirmushichge/worm-rider camera override and focus implementation in src/game.js.
---

> Open-source project by **[amirmushichge](https://github.com/amirmushichge)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Debugging dynamic 3D gameplay—especially fast-moving vehicles, creature rigs, or sand-dune traversal—gets painful when your only viewport is bolted to a shaking chase camera. If you pause the world to inspect a shader or collision boundary, motion-driven bugs vanish; if you replace the chase rig entirely, you risk breaking camera-dependent gameplay logic when you toggle back.

**Worm Rider** demonstrates a surgical JavaScript/Three.js pattern for a **free-camera override** that detaches visual inspection from player tracking without disturbing the underlying simulation. For Directed Games builders working in **Directed Desert** or capturing deterministic review frames inside **Directed Workbench**, this pattern makes it trivial to orbit a live scene, verify lighting or depth-of-field behavior, and snap straight back into active play with zero state corruption.

## Technical Architecture & Key Source Files

Instead of branching early and skipping the player camera pipeline, Worm Rider lets the standard rig execute end-to-end every frame and wins authority at the final transform write:

- **Last-writer pose replacement** ([`camera` in `src/game.js`](https://github.com/amirmushichge/worm-rider/blob/fe0dc1a532ecbe130bae7e96efbc6d6ccb915907/src/game.js#L182-L192)): The normal chase and cinematic logic still computes target tracking, push-out offsets, trauma shake, and FOV easing. Just prior to updating the camera's world matrix, an active override replaces the camera position and orients it toward an explicit world target. Because the gameplay rig stays warm in the background, exiting inspection mode never produces a stale-pose teleport.
- **Decoupled focus and lens evaluation** ([`focus` in `src/game.js`](https://github.com/amirmushichge/worm-rider/blob/fe0dc1a532ecbe130bae7e96efbc6d6ccb915907/src/game.js#L193-L201)): Focus distance is computed from the *final* camera eye position, while the focal subject still comes from regular gameplay selection rules. That separation explains a subtle visual nuance: even when the inspection eye is locked still, depth-of-field blur or FOV shifts can continue tracking the moving gameplay subject unless lens ownership is also overridden.

## Integration & Implementation Playbook

When porting this inspection pattern into a Three.js, WebGPU, or native camera stack, preserve these data contracts and stage boundaries:

1. **Model the override as an atomic world-space pair:** Store the override as an optional struct containing finite `eye` and `target` vectors in world coordinates, adhering to your engine's up-axis convention (Y-up in Three.js).
2. **Handle parented cameras and zenith singularities:** If your render camera is mounted under a scene-graph parent (such as a vehicle or character root), transform both `eye` and `target` from world space into the parent's local space before assignment. Whenever `(target - eye)` becomes collinear with world up, preserve the previous orthogonal right axis so the view never flips roll.
3. **Gate input cleanly on entry:** Snapshot the live gameplay pose to seed the inspection rig, then route movement and look inputs exclusively to the free camera so player movement, firing, or steering actions never consume debug keystrokes.
4. **Insert the override at the exact pipeline seam:** Apply the override *after* all gameplay rig modifiers (chase damping, collision spring-arms, screen shake) and *before* building view matrices, frustum culling planes, chunk streaming queries, and shader uniforms.
5. **Keep lens ownership explicit:** Decide per mode whether gameplay FOV and focus distance stay live or freeze to fixed studio values. For visual regression diffs or golden-frame captures, lock FOV and focus distance, mute shake-driven post-effects, and reset TAA / motion-vector history on both entry and exit.
6. **Restore smoothly on exit:** Clear the atomic override and hand input focus back to gameplay; because the chase rig kept ticking, camera easing resumes naturally without a single-frame snap.

## Performance Budget, Trade-offs & Verification

- **Runtime cost:** Writing one override transform and rebuilding an orthonormal basis is O(1) and negligible on CPU. The real frame-time hazard is downstream: flying far away from the player can force shadow cascades, reflection probes, or LOD/streaming managers to rebuild around the distant inspection eye. Always keep visibility and streaming origins explicit—and profile stationary review frames separately from long-range teleports.
- **Common pitfalls:** Running frustum culling from the player's camera while rendering from the override camera will mysteriously drop visible meshes. Likewise, because collision push-out runs *before* the override, manually flying the debug eye into solid geometry will clip through walls by design.
- **Verification checklist:**
  - Lock the override to `eye = (0, 2, 10)` and `target = (0, 2, 0)`, then inject 120 frames of aggressive gameplay camera shake; assert the final render eye stays invariant and a marker at `(0, 2, 0)` projects dead center.
  - Mutate gameplay FOV while overridden and confirm your lens policy (passthrough vs. locked) behaves deterministically.
  - Fly completely outside the player's view frustum, return, and clear the override; verify zero gameplay inputs were triggered during inspection and all culled or streamed geometry recovers cleanly.

## Source & Licensing

- **Repository:** [amirmushichge/worm-rider](https://github.com/amirmushichge/worm-rider)
- **License:** MIT — permissive for commercial and open-source games with upstream copyright and license notice preserved.
