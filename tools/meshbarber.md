---
title: MeshBarber
tagline: Browser tool that grows game-ready hair and beards tied directly to a 3D character's head and scalp skeleton. Works offline with no uploads.
kind: tool
category: hair-groom
platforms:
  - universal
  - threejs
  - godot
  - unity
  - unreal
tags:
- 3d
- glb
- hair
- characters
- makehuman
- browser
- offline
license: MIT
repo_url: https://github.com/khelevaster-ship-it/MeshBarber
demo_url: ''
image_url: https://raw.githubusercontent.com/khelevaster-ship-it/MeshBarber/claude/project-thread-gbx85q/docs/img/stage2_hair.png
install_cmd: git clone https://github.com/khelevaster-ship-it/MeshBarber.git
author:
  github: khelevaster-ship-it
  name: khelevaster-ship-it (@ParadigmFoundry)
  url: https://github.com/khelevaster-ship-it/
verify_note: Reviewed repository; listed with @ParadigmFoundry / khelevaster-ship-it permission.
capabilities:
  - hair-groom
  - strand-hair
  - character-realism
  - skeletal-rigging
  - webgpu-optimization
  - lod-impostors
  - image-to-3d
  - 3d-modeling
search_terms:
  - realistic hair
  - hair grooming
  - character hair
  - realistic characters
  - 3D avatars
  - WebGPU performance
  - draw call optimization
  - AI 3D asset generation
  - GLB pipeline
  - glb
technology:
  - Three.js
  - Godot
  - Unity
  - Unreal Engine
threejs_integration: ready
related:
  - comfyui-mvadapter
  - hullyeah
  - comfyui-hunyuan3dwrapper
  - meshshears
---

> Created by **[@ParadigmFoundry](https://x.com/ParadigmFoundry)** ([github.com/khelevaster-ship-it](https://github.com/khelevaster-ship-it/)). Listed on Directed Games with the author's permission — this is a community tool, not built by Directed Games.

## What it is for (and when you need it)

Hair is notoriously one of the hardest parts of making believable 3D game characters. Sculpted clay hair often looks blocky or clips through the head when the character turns, while high-end strand simulations explode your triangle budget and kill browser/indie frame rates.

**MeshBarber** runs offline in your browser (zero uploads) and grows **game-ready hair and beards** directly onto your character's head, automatically anchored to the head bone and scalp landmarks so the hair follows every head turn while staying within a strict **12,000-triangle** game budget.

## How it is used (step by step)

1. **Open MeshBarber locally:** Clone or download the repo, unzip, and double-click `index.html`.
2. **Load a dressed character:** Drop a `dressed.glb` from **MeshTailor** (or a MakeHuman / MPFB body on the game skeleton), or click **Load the test model** to try it on Tobb.
3. **Pick a hairline & style:** Choose the scalp hairline (**Full**, **High**, **Receded**, or **Horseshoe**) and select from the built-in styles (**Long and loose with a side braid**, **Two buns and braids**, **Top knot and tail**, or **Thinning with long locks with beard**).
4. **Automatic fit verification:** MeshBarber builds solid hair forms + alpha strand cards, measures scalp coverage, temple standoff, and triangle counts, and rebuilds from the same seed until the fit passes—reporting what it checked in plain English. If your file has an unsupported rig or Draco compression, it tells you clearly what needs fixing instead of failing silently.

## How it fits with other tools

MeshBarber is **Step 4** of @ParadigmFoundry's character suite: **[MeshShears](https://directedgames.com/tools/meshshears/)** (cut) → **[MeshTailor](https://directedgames.com/tools/meshtailor/)** (dress) → **[MeshGrip](https://directedgames.com/tools/meshgrip/)** (hold props) → **MeshBarber** (hair & beards).

## Quick start & links

- **Source & offline copy:** https://github.com/khelevaster-ship-it/MeshBarber
