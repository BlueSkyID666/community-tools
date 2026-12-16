---
title: MeshShears
tagline: Paint on a fused 3D character model in your browser to split body, clothes, and props into separate textured GLB pieces. Works offline.
kind: tool
category: mesh-processing
platforms:
  - universal
  - threejs
  - godot
  - unity
  - unreal
tags:
- 3d
- glb
- mesh-splitting
- characters
- browser
- offline
- meshtailor
license: MIT
repo_url: https://github.com/khelevaster-ship-it/Meshshears
demo_url: https://khelevaster-ship-it.github.io/Meshshears/
image_url: https://raw.githubusercontent.com/khelevaster-ship-it/Meshshears/main/docs/img/video_poster.jpg
install_cmd: git clone https://github.com/khelevaster-ship-it/Meshshears.git
author:
  github: khelevaster-ship-it
  name: khelevaster-ship-it (@ParadigmFoundry)
  url: https://github.com/khelevaster-ship-it/
verify_note: Reviewed repository; listed with @ParadigmFoundry / khelevaster-ship-it permission.
capabilities:
  - mesh-processing
  - webgpu-optimization
  - cloth-simulation
  - character-realism
  - skeletal-rigging
  - image-to-3d
  - 3d-modeling
search_terms:
  - mesh repair
  - LOD decimation
  - realistic cloth
  - garment simulation
  - realistic characters
  - 3D avatars
  - AI 3D asset generation
  - GLB pipeline
  - glb
  - mesh splitting
technology:
  - Three.js
  - Godot
  - Unity
  - Unreal Engine
  - Blender
  - ComfyUI
threejs_integration: ready
related:
  - hullyeah
  - partcrafter
  - hunyuan3d-part
  - comfyui-hunyuan3dwrapper
---

> Created by **[@ParadigmFoundry](https://x.com/ParadigmFoundry)** ([github.com/khelevaster-ship-it](https://github.com/khelevaster-ship-it/)). Listed on Directed Games with the author's permission — this is a community tool, not built by Directed Games.

## What it is for (and when you need it)

When you generate a 3D character with AI tools (like Meshy, Tripo, or ComfyUI) or grab a single-piece sculpt, the character usually arrives as **one solid fused statue**: the shirt, belt, boots, sword pouch, and skin are all welded together into a single mesh. That means you cannot swap outfits, animate cloth separately, or put that character's gear onto a properly rigged game body.

Normally, separating those pieces in Blender requires manually selecting thousands of tiny triangles by hand. **MeshShears** replaces that tedious work with a simple paint brush in your browser: paint the tunic one colour, the boots another, the belt another, click Export, and get each piece back as its own clean, textured `.glb` file.

## How it is used (step by step)

1. **Open your model in the browser:** Launch the live web app (or download the repo and double-click `index.html` offline — your files are never uploaded anywhere). Load `.glb`, `.gltf`, `.obj`, `.fbx`, `.stl`, or `.ply`.
2. **Let the piece finder help (optional):** MeshShears automatically photographs your model from 40 angles in the background to find colour edges and folds, pre-splitting sleeves, boots, and accessories so one click of the **Fill** tool grabs an entire garment.
3. **Paint and name each piece:** Paint a colour per part and pick a standard label (`Tunic`, `Shirt`, `Dress`, `Robe`, `Toga`, `Belt`, `Footwear`, `Strap`, `Knife`, `Pouch`, etc.). Use **Fuse** to merge two colours into one piece, **Keep joined** for connected gear (like a bag and its strap), or the **Clone brush** (Alt-click) to paint over texture blemishes.
4. **Export one ZIP of separate `.glb` files:** Every piece exports at its exact original size, upright orientation, and texture—ready to drop straight into your game or into **MeshTailor**.

## How it fits with other tools

MeshShears is **Step 1** of @ParadigmFoundry's 4-tool browser character pipeline:
1. **MeshShears** — Cut a fused 3D model apart into separate pieces.
2. **[MeshTailor](https://directedgames.com/tools/meshtailor/)** — Turn those cut clothes into clean garments and fit them onto a rigged game body.
3. **[MeshGrip](https://directedgames.com/tools/meshgrip/)** — Put weapons and props into the character's hands with realistic finger poses.
4. **[MeshBarber](https://directedgames.com/tools/meshbarber/)** — Grow game-ready hair and beards tied to the character's head bone.

## Quick start & links

- **Try right now in your browser (no install):** https://khelevaster-ship-it.github.io/Meshshears/
- **Hugging Face Space:** https://huggingface.co/spaces/Khelevaster/Meshshears
- **Source & offline copy:** https://github.com/khelevaster-ship-it/Meshshears
