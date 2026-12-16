---
title: MeshGrip
tagline: Put weapons and props into a 3D character's hand in your browser with measured Open, Relaxed, and Fist hand shapes ready for game engines.
kind: tool
category: rigging-animation
platforms:
  - universal
  - threejs
  - godot
  - unity
  - unreal
tags:
- 3d
- glb
- rigging
- hands
- props
- characters
- browser
license: MIT
repo_url: https://github.com/khelevaster-ship-it/MeshGrip
demo_url: ''
image_url: https://raw.githubusercontent.com/khelevaster-ship-it/MeshGrip/claude/project-thread-knu95t/docs/img/stage1_hand_closeup.png
install_cmd: git clone https://github.com/khelevaster-ship-it/MeshGrip.git
author:
  github: khelevaster-ship-it
  name: khelevaster-ship-it (@ParadigmFoundry)
  url: https://github.com/khelevaster-ship-it/
verify_note: Reviewed repository; listed with @ParadigmFoundry / khelevaster-ship-it permission.
capabilities:
  - skeletal-rigging
  - animation-export
  - character-realism
  - image-to-3d
  - 3d-modeling
search_terms:
  - character animation
  - skeletal rigging
  - realistic characters
  - 3D avatars
  - AI 3D asset generation
  - GLB pipeline
  - glb
  - rigging
  - hands
  - props
technology:
  - Three.js
  - Godot
  - Unity
  - Unreal Engine
threejs_integration: ready
related:
  - comfyui-unirig
  - make-it-animatable
  - unirig
  - magicarticulate
---

> Created by **[@ParadigmFoundry](https://x.com/ParadigmFoundry)** ([github.com/khelevaster-ship-it](https://github.com/khelevaster-ship-it/)). Listed on Directed Games with the author's permission — this is a community tool, not built by Directed Games.

## What it is for (and when you need it)

In 3D games, getting a character to actually **hold** a sword, torch, tool, or item without floating handles or mangled rubber fingers is surprisingly painful. You have to pose 30 individual finger bones, line up the prop's pivot point to the palm, and export clean hand-socket data that Unreal, Unity, Godot, or Three.js won't choke on.

**MeshGrip** solves that in your browser—offline, with zero uploads. You load a rigged character and a prop, place the prop in the left or right hand, apply anatomically measured hand poses (**Open**, **Relaxed**, **Fist**), and export game-engine-ready files without breaking any of your character's existing skeleton or skin weights.

## How it is used (step by step)

1. **Open MeshGrip locally:** Download or clone the repo, unzip, and double-click `index.html`.
2. **Drop in your character and prop:** Load a `dressed.glb` from MeshTailor (or any `.glb` on the 121-bone / 54-bone game skeleton) alongside a prop (`.glb`, `.gltf`, `.obj`, `.stl`, `.ply`, `.fbx`), or click **Load the test model** to test with Tobb and a sword.
3. **Inspect hands & place the prop:** MeshGrip highlights each finger's skin in its own colour (and automatically warns you if an AI model fused the fingers into a "mitten" or has broken finger chains). Click the prop to pick it up, click a hand to seat it, and pick **Open**, **Relaxed**, or **Fist** (derived from real motion-capture and ContactPose grasp data).
4. **Export engine-ready ZIP:** You get back your original untouched character with a `grip` finger animation clip, the standalone prop with its origin centered at the grip point, a `grip.json` socket transform for game engines, and a combined preview `.glb` for Blender/viewers.

## How it fits with other tools

MeshGrip is **Step 3** of the browser character pipeline—right after cutting in **[MeshShears](https://directedgames.com/tools/meshshears/)** and dressing in **[MeshTailor](https://directedgames.com/tools/meshtailor/)**, and before growing hair in **[MeshBarber](https://directedgames.com/tools/meshbarber/)**.

## Quick start & links

- **Source & offline copy:** https://github.com/khelevaster-ship-it/MeshGrip
