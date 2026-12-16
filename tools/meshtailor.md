---
title: MeshTailor
tagline: 'Clothe and fit 3D characters in your browser: turn cut pieces into clean garments, fit boots/belts/gear, drape cloth, and export GLB.'
kind: tool
category: clothing
platforms:
  - universal
  - threejs
  - godot
  - unity
  - unreal
tags:
- 3d
- glb
- clothing
- cloth-sim
- characters
- browser
- offline
license: MIT
repo_url: https://github.com/khelevaster-ship-it/MeshTailor
demo_url: https://khelevaster-ship-it.github.io/MeshTailor/
image_url: https://raw.githubusercontent.com/khelevaster-ship-it/MeshTailor/main/docs/img/before_after.jpg
install_cmd: git clone https://github.com/khelevaster-ship-it/MeshTailor.git
author:
  github: khelevaster-ship-it
  name: khelevaster-ship-it (@ParadigmFoundry)
  url: https://github.com/khelevaster-ship-it/
verify_note: Reviewed repository; listed with @ParadigmFoundry / khelevaster-ship-it permission.
capabilities:
  - cloth-simulation
  - garment-draping
  - character-realism
  - mesh-processing
search_terms:
  - fit clothing to character
  - garment fitting
  - outfit rigging
  - character wardrobe
technology:
  - Python
  - Blender
  - Three.js
threejs_integration: ready
related:
  - nedo
  - humanoit
  - meshshears
  - meshgrip
---

> Created by **[@ParadigmFoundry](https://x.com/ParadigmFoundry)** ([github.com/khelevaster-ship-it](https://github.com/khelevaster-ship-it/)). Listed on Directed Games with the author's permission — this is a community tool, not built by Directed Games.

## What it is for (and when you need it)

Once you have a clean, rigged game character body (for example from MakeHuman/MPFB) and either a bunch of clothing/gear pieces cut out of an AI model—or no clothes at all—getting garments to actually **fit** without poking through the skin, leaving holes, or looking crumpled is one of the hardest parts of 3D character art.

**MeshTailor** lets you dress and fit 3D characters right inside your browser with zero software install and zero cloud uploads. It turns rough cut pieces into clean single-layer garments, fits boots, belts, straps, and shoulder pads onto your character's proportions, simulates real cloth drape, and exports a dressed `.glb` ready for game engines.

## How it is used (step by step)

1. **Load a body and gear:** Open the browser app (or run `index.html` offline). Drop in a character body plus pieces (`.glb`, `.gltf`, `.obj`, `.fbx`, `.stl`, `.ply`, or a `.zip` directly exported from **MeshShears**), or click **Load the test model** to try it immediately on Tobb.
2. **Dress automatically or from real patterns:** Press `H` on a piece to snap it where it belongs, or hit **Clothe** to generate a properly graded garment (**Tunic**, **Dress**, **Long Robe**, or **Toga**) measured from real patterns and scaled to your body's exact proportions.
3. **Clean up, drape, and pin:** Use **One layer** to strip away messy double-sided linings and rough cut interiors while preserving textures, fringes, and tassels; drape cloth interactively; fix texture spots with the **Clone brush (`K`)**; or drop numbered **Pin notes** on the garment to hand exact visual fixes to your AI coding agent.
4. **Export dressed `.glb`:** Download the complete dressed model ready for rigging, animation, or handing off to **MeshGrip** and **MeshBarber**.

## How it fits with other tools

MeshTailor is **Step 2** of the browser character pipeline: start by splitting a fused AI character in **[MeshShears](https://directedgames.com/tools/meshshears/)**, dress and fit your game body here in **MeshTailor**, add held weapons/props in **[MeshGrip](https://directedgames.com/tools/meshgrip/)**, and add hair/beards in **[MeshBarber](https://directedgames.com/tools/meshbarber/)**.

## Quick start & links

- **Try right now in your browser (no install):** https://khelevaster-ship-it.github.io/MeshTailor/
- **Source & offline copy:** https://github.com/khelevaster-ship-it/MeshTailor
