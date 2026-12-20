---
title: Handcraft
tagline: 64 MIT-licensed 60 fps hand animations for both hands with an interactive 3D retargeting viewer and Blender, glTF, and Unreal Engine 5.9 libraries.
kind: library
category: rigging-animation
platforms:
  - universal
  - threejs
  - webgpu
  - webgl
  - unreal
  - godot
  - unity
tags:
  - hand-animation
  - finger-rigging
  - retargeting
  - gltf
  - glb
  - blender
  - unreal
  - threejs
license: MIT
engine_version: Three.js 0.187.0 (browser viewer/retargeter), Blender 5.2, Unreal Engine 5.9, Node >=22.12
repo_url: https://github.com/kevintngo/handcraft
demo_url: https://kevintngo.github.io/handcraft/
image_url: https://raw.githubusercontent.com/kevintngo/handcraft/main/preview/cover.jpg
install_cmd: git clone https://github.com/kevintngo/handcraft.git && cd handcraft && npm ci && npm test
author:
  github: kevintngo
  name: Kevin Ngo
  url: https://kevintngo.com/
verify_note: "Reviewed kevintngo/handcraft (v1.0.0): MIT license (NOTICE attributes bundled Three.js under MIT), library/catalog.json (64 takes across 8 groups at 60 fps), library/bindings.json (canonical wrist frame and finger masks), library/hands.glb, retarget/{adapter,fit,glb}.js browser GLB retargeter, blender/{Handcraft,Interactions}.blend, unreal/Plugins/Handcraft (UE 5.9 content plugin), and tools/audit.mjs contact verification."
agent_prompt: |
  Help me browse, retarget, or integrate hand animations from Kevin Ngo's Handcraft library (https://kevintngo.github.io/handcraft/ · https://github.com/kevintngo/handcraft) into this game project.

  1. Brief me first on licensing and prerequisites: read `LICENSE` (MIT), `NOTICE` (bundled Three.js under MIT), `README.md`, `library/interactions.md`, and `unreal/README.md` before installing packages or copying assets.
  2. Ask which delivery mode fits my character rig and gameplay loop:
     - **Finger layer (+ optional wrist layer):** Use `library/hands.glb`, `blender/Handcraft.blend`, or the Unreal `Fingers`/`Wrist` sequences when my character's own arm IK drives reach and I only want layered finger/wrist clips (`<Action>_l`, `<Action>_r`, `<Action>_l_wrist`, `<Action>_r_wrist`).
     - **Full interaction:** Use `blender/Interactions.blend`, the Unreal `Interactions` (`HC_*`) sequences, or per-clip GLB exports (**Export clip → Reference hands → Full interaction**) when I want synchronized forearms, wrists, fingers, two-hand partners, and prop motion (`rope_000`–`rope_096`, `prop_ball`, `prop_case`, `prop_stylus`, `prop_lever`, `prop_crossbar`, `prop_jug`).
  3. Preserve the documented rig and coordinate contracts:
     - `library/bindings.json` uses meters, local `xyzw` quaternions, and canonical wrist axes (`+X` toward fingertips, `+Y` toward thumb, `+Z` toward palm on left / dorsal on right) with finger order `index`, `middle`, `ring`, `pinky`, `thumb` (`01` proximal → `03` distal).
     - `library/catalog.json` uses 60 fps zero-based inclusive source frames and millimeter contact coordinates in the wrist frame; `library/objects.json` defines reference prop dimensions in millimeters.
     - Keep local scale keys on distal finger bones (e.g. `index_03_r`) to preserve fingertip pad compression under load, or remap them to a corrective shape when retargeting to rigs with different bone axes.
     - For Three.js / custom GLB rigs, use `retarget/adapter.js`, `retarget/fit.js`, and `retarget/glb.js` (or the local browser demo fitter) to map finger chains and measure shaft clearances without uploading character models.
  4. Ask me before installing packages (`npm ci`), modifying character skeletons or build scripts, or overwriting existing animation clips. Verify a local checkout with `npm test` and `npm run audit`.
capabilities:
  - skeletal-rigging
  - animation-export
  - hand-animation
  - character-realism
  - retargeting
  - environmental-interaction
search_terms:
  - hand animations library
  - finger rigging animations
  - 60 fps hand motions
  - glTF GLB hand animations
  - Three.js hand retargeting
  - Unreal Engine 5 hand animations
  - Blender hand animation library
  - prop grip hand animations
  - climbing rope stylus hand clips
  - MIT licensed animation library
technology:
  - Three.js
  - glTF
  - JavaScript
  - Blender
  - Unreal Engine
  - Python
  - Node.js
threejs_integration: ready
feature_compat:
  glb-export: native
  webgpu-tsl: native
  browser-retargeting: native
  blender-library: native
  unreal-plugin: native
related:
  - meshgrip
  - three-vrm
  - unirig
  - ozz-animation
  - gltf-transform
benchmarks: "64 sided hand animations (128 clips + climbing recovery) at 60 fps across 8 groups with millimeter-audited contact gaps and browser GLB retargeting."
---

> Open-source 60 fps hand animation library by **[Kevin Ngo](https://kevintngo.com/)** ([github.com/kevintngo/handcraft](https://github.com/kevintngo/handcraft)). Listed in the Directed Games open-source toolkit with full upstream attribution under the MIT License.

## Overview & Why It Matters for Directed Games

Animating believable fingers and wrists—where fingers tighten before a lift, wrists yield under weight, fingertips flatten slightly against props, and two hands coordinate on a bar or climbing rope—is notoriously tedious to author from scratch. **Handcraft** provides **64 MIT-licensed hand animations at 60 fps** for both left and right hands (**128 sided clips** plus left/right versions of a five-part climbing recovery), spanning **8 behavioral groups**:

- **Presence (8):** `Rest`, `Stretch`, `Fatigue`, `Chill`, `Flinch`, `Hesitate`, `Fidget`, `Resolve`
- **Signals (8):** `Point`, `Halt`, `Beckon`, `Wave`, `Two`, `Circle`, `Approve`, `Easy`
- **Dexterity (8):** `Oppose`, `Ripple`, `Gather`, `Countdown`, `Quotation`, `Articulate`, `Fan`, `Flick`
- **Touch (8):** `Tap`, `DoubleTap`, `Press`, `Swipe`, `ZoomIn`, `ZoomOut`, `Drum`, `ThumbSlide`
- **Grips (8):** `Rail`, `Handle`, `Loop`, `Line`, `Cup`, `Pinch`, `Card`, `Case`
- **Manipulation (8):** `Dial`, `Token`, `Stylus`, `Feed`, `Catch`, `Toss`, `Cover`, `RollGrip`
- **Climbing (8):** `TakeHold`, `BearWeight`, `Slip`, `Recover`, `LeaveHold`, `Crimp`, `Sloper`, `Nub`
- **Exchange (8):** `OfferRing`, `ReceiveRing`, `CarryBar`, `HelpLift`, `AdvanceLine`, `FollowLine`, `SteadyTube`, `TwistCap`

For Three.js, WebGPU, Blender, Godot, Unity, and Unreal Engine creators, Handcraft bridges both quick prototyping and production integration: you can inspect contact timing frame-by-frame in the interactive **Three.js 0.187.0** browser viewer, fit clips locally onto your own skinned `.glb` character without uploading assets, or pull directly from the supplied glTF, Blender 5.2, and Unreal Engine 5.9 libraries.

## Technical Architecture & Key Source Files

- **Core glTF Bank & Metadata Schemas:** [`library/hands.glb`](https://github.com/kevintngo/handcraft/blob/main/library/hands.glb), [`library/neutral.glb`](https://github.com/kevintngo/handcraft/blob/main/library/neutral.glb), [`library/catalog.json`](https://github.com/kevintngo/handcraft/blob/main/library/catalog.json) (`hand-motion/1`, 60 fps zero-based inclusive frames, event markers, and contact windows), [`library/bindings.json`](https://github.com/kevintngo/handcraft/blob/main/library/bindings.json) (`hand-bindings/1`, meters, local `xyzw` quaternions, canonical wrist frame, joint masks, and segment lengths), and [`library/objects.json`](https://github.com/kevintngo/handcraft/blob/main/library/objects.json) (prop dimensions in millimeters).
- **Client-Side GLB Retargeting & Finger Clearance Fitter:** [`retarget/adapter.js`](https://github.com/kevintngo/handcraft/blob/main/retarget/adapter.js), [`retarget/fit.js`](https://github.com/kevintngo/handcraft/blob/main/retarget/fit.js), and [`retarget/glb.js`](https://github.com/kevintngo/handcraft/blob/main/retarget/glb.js) auto-resolve left/right hand and phalanx bone naming variants on arbitrary skinned GLBs, sample vertex weights to measure per-phalanx radii and fingertip lengths, and retarget finger/wrist tracks cleanly in-browser using Three.js math (`Matrix4`, `Quaternion`, `Vector3`).
- **Full-Interaction Rig, Pressure & Contact Solver:** [`library/interactions.md`](https://github.com/kevintngo/handcraft/blob/main/library/interactions.md), [`library/seat.json`](https://github.com/kevintngo/handcraft/blob/main/library/seat.json), [`library/pressure.json`](https://github.com/kevintngo/handcraft/blob/main/library/pressure.json), [`library/tripod.json`](https://github.com/kevintngo/handcraft/blob/main/library/tripod.json), and build scripts [`tools/seat.mjs`](https://github.com/kevintngo/handcraft/blob/main/tools/seat.mjs), [`tools/pressure.mjs`](https://github.com/kevintngo/handcraft/blob/main/tools/pressure.mjs), [`tools/bake.mjs`](https://github.com/kevintngo/handcraft/blob/main/tools/bake.mjs), and [`tools/audit.mjs`](https://github.com/kevintngo/handcraft/blob/main/tools/audit.mjs) generate synchronized forearm, wrist, finger, distal pad compression scale, and prop-bone animation tracks (`rope_000`–`rope_096`, `prop_ball`, `prop_case`, `prop_stylus`, `prop_lever`, `prop_crossbar`, `prop_jug`).
- **Native Blender 5.2 & Unreal Engine 5.9 Libraries:** [`blender/Handcraft.blend`](https://github.com/kevintngo/handcraft/blob/main/blender/Handcraft.blend) (layered finger/wrist actions), [`blender/Interactions.blend`](https://github.com/kevintngo/handcraft/blob/main/blender/Interactions.blend) (full `HC_*` interactions with props), [`tools/interactions.py`](https://github.com/kevintngo/handcraft/blob/main/tools/interactions.py), and [`unreal/Plugins/Handcraft`](https://github.com/kevintngo/handcraft/tree/main/unreal/Plugins/Handcraft) (ready-to-enable UE 5.9 content plugin with `InteractionHands` skeletal mesh, `Fingers`, `Wrist`, and `Interactions` Anim Sequences plus Python import/verify scripts in [`unreal/Scripts/`](https://github.com/kevintngo/handcraft/tree/main/unreal/Scripts)).

## Quick Start & Integration Playbook

1. **Preview & Export a Clip in the Browser:** Open [kevintngo.github.io/handcraft](https://kevintngo.github.io/handcraft/) (for example `#Line`, `#Stylus`, `#Toss`, or `#CarryBar`), scrub the contact event markers, and choose either **Finger layer** (to fit onto your own skinned GLB character locally) or **Export clip → Reference hands → Full interaction** for a self-contained GLB with only the relevant hand and prop meshes.
2. **Clone, Test & Audit Locally:** Requires Node.js `>=22.12.0`:
   ```sh
   git clone https://github.com/kevintngo/handcraft.git
   cd handcraft
   npm ci
   npm test
   npm run audit
   npm run build
   ```
3. **Wire Clips into Three.js / WebGPU / glTF:** Load exported GLBs or `library/hands.glb` with `GLTFLoader` and `THREE.AnimationMixer` (works identically in WebGL and WebGPU renderers). Keep one clock for hands and props; for live physics handoffs (such as `HC_Toss_r`), release the simulated object at the end of the held phase using `60 × (current − previous)` for world velocity and disable the prop's animation driver.
4. **Integrate in Blender 5.2 or Unreal Engine 5.9:**
   - **Blender:** Set scene frame rate to **60 fps** before importing GLBs, or open `blender/Interactions.blend` and switch `HC_*` actions on `Armature` in the Action Editor.
   - **Unreal Engine 5.9:** Copy `unreal/Plugins/Handcraft` into your project's `Plugins/` folder, enable **Handcraft** under **Edit → Plugins**, and either play `HC_*` sequences on `InteractionHands` or layer `Fingers` (`index_01_*`–`thumb_01_*`) and `Wrist` (`hand_*`) sequences via **Layered Blend per Bone** in an Animation Blueprint.

## Performance Budget, Trade-offs & Verification

- **Baked Load & Retargeting Scope:** Weight response and fingertip pad flattening are baked into distal finger bone scale keys (e.g. `index_03_r`) rather than live soft-body simulation. When retargeting to rigs with different bone axes or proportions, verify fingertip clearances against `library/objects.json` and remap the compression scale axis or drive a corrective blendshape.
- **Built-in Verification & Contact Audits:**
  - `npm test` runs Node's built-in test runner across `tests/interactions.test.mjs`, `tests/library.test.mjs`, `tests/loads.test.mjs`, and `tests/preview.test.mjs`.
  - `npm run audit` (`tools/audit.mjs`) samples every frame (and quarter-frame intervals on ropes) on both hands, verifying finite joint matrices, hand-to-prop surface gaps in millimeters, and designated fingertip pinch pairs.
  - `unreal/Scripts/verify_library.py` and `unreal/Scripts/verify_interactions.py` validate UE 5.9 sync markers, positions, and scales against browser samples.

## Source & Licensing

- **Live 3D Demo & Browser Retargeter:** https://kevintngo.github.io/handcraft/
- **Repository:** https://github.com/kevintngo/handcraft
- **Guides & Schemas:** [`library/interactions.md`](https://github.com/kevintngo/handcraft/blob/main/library/interactions.md) · [`unreal/README.md`](https://github.com/kevintngo/handcraft/blob/main/unreal/README.md) · [`library/catalog.json`](https://github.com/kevintngo/handcraft/blob/main/library/catalog.json) · [`library/bindings.json`](https://github.com/kevintngo/handcraft/blob/main/library/bindings.json)
- **License:** [MIT License](https://github.com/kevintngo/handcraft/blob/main/LICENSE) (Copyright © 2026 Kevin Ngo; bundled Three.js attributed in [`NOTICE`](https://github.com/kevintngo/handcraft/blob/main/NOTICE) under MIT).
