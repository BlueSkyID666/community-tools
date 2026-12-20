---
title: ComfyUI-UniRig
tagline: ComfyUI nodes wrapping UniRig (SIGGRAPH 2025) and Make-It-Animatable (CVPR 2025) with bundled Blender for automatic character rigging and pose export.
kind: workflow
category: rigging-animation
platforms:
  - universal
  - threejs
  - godot
  - unity
  - unreal
tags:
  - comfyui
  - auto-rigging
  - unirig
  - make-it-animatable
  - skinning-weights
  - blender
  - glb
  - fbx
license: GPL-3.0
repo_url: https://github.com/PozzettiAndrea/ComfyUI-UniRig
demo_url: ""
image_url: https://raw.githubusercontent.com/PozzettiAndrea/ComfyUI-UniRig/main/docs/rigging_and_skinning.png
install_cmd: cd ComfyUI/custom_nodes && git clone https://github.com/PozzettiAndrea/ComfyUI-UniRig.git && cd ComfyUI-UniRig && pip install -r requirements.txt && python install.py
author:
  github: PozzettiAndrea
  name: Andrea Pozzetti (PozzettiAndrea)
  url: https://github.com/PozzettiAndrea
verify_note: Reviewed PozzettiAndrea/ComfyUI-UniRig (GPL-3.0 wrapper) combining UniRig + MIA backends, bundled Blender, pose manipulation, and GLB/FBX export.
agent_prompt: |
  Integrate ComfyUI-UniRig (PozzettiAndrea/ComfyUI-UniRig) into our local ComfyUI character-to-3D game pipeline for automated skeleton extraction, skinning-weight prediction, interactive pose testing, and rigged GLB/FBX export.

  Repository: https://github.com/PozzettiAndrea/ComfyUI-UniRig
  Upstream Models: VAST-AI-Research/UniRig & jasongzy/Make-It-Animatable (MIA)

  1. Read the repository README and GPL-3.0 LICENSE first. Note clearly to the user: GPL-3.0 governs modifying or redistributing the ComfyUI custom-node wrapper code itself—it does NOT apply to the `.glb`/`.fbx` game character assets you generate and export with the workflow.
  2. Inspect our ComfyUI version, Python/PyTorch/CUDA environment, and note that `install.py` uses `comfy-env` / `pixi` with bundled Blender and UniRig/MIA code.
  3. Ask me before cloning into `ComfyUI/custom_nodes/`, running `python install.py`, or downloading multi-GB UniRig/MIA model checkpoints.
  4. Wire a ComfyUI workflow connecting our 3D mesh generator (e.g., `ComfyUI-TRELLIS2` or `ComfyUI-Hunyuan3DWrapper`) into `ComfyUI-UniRig`: default to the **MIA backend for humanoid characters** (fast Mixamo rigs) and **UniRig for non-humanoid creatures/props**.
  5. Verify the exported rigged `.glb`/`.fbx` by testing pose manipulation inside the graph, then inspecting bone hierarchy, skinning deformation, root transform, and max 4 bone influences per vertex in Blender and our target game engine.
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
  - comfyui
  - auto rigging
  - unirig
  - make it animatable
technology:
  - Three.js
  - Godot
  - Unity
  - Unreal Engine
  - Blender
  - ComfyUI
threejs_integration: ready
related:
  - make-it-animatable
  - meshgrip
  - unirig
  - magicarticulate
---

> Open-source project by **[PozzettiAndrea](https://github.com/PozzettiAndrea)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Manually exporting a freshly generated `.glb` out of ComfyUI, importing it into a standalone rigging environment, rigging it, and re-importing it back into Blender breaks rapid character iteration. **ComfyUI-UniRig** closes the loop directly inside ComfyUI by packaging both **[UniRig](/tools/unirig/)** (SIGGRAPH 2025, universal arbitrary-topology rigging) and **[Make-It-Animatable (MIA)](/tools/make-it-animatable/)** (CVPR 2025, sub-second Mixamo humanoid rigging)—complete with a **bundled Blender runtime** and interactive pose-manipulation nodes.

This turns ComfyUI into a true **concept-to-rigged-character factory** for Directed Games creators: chain **[ComfyUI-TRELLIS2](/tools/comfyui-trellis2/)** or **[ComfyUI-Hunyuan3DWrapper](/tools/comfyui-hunyuan3dwrapper/)** directly into ComfyUI-UniRig, pick **MIA** for humanoids (as explicitly recommended upstream) or **UniRig** for monsters, quadrupeds, and articulated props, test poses right inside the node graph, and export animation-ready `.glb` or `.fbx` files for Three.js, Godot, Unity, or Unreal.

## Key Capabilities & Technical Architecture

- **Dual Rigging Backends in One Graph:**
  - **Make-It-Animatable (MIA):** Recommended upstream for **humanoid characters**—predicts standard Mixamo skeletal hierarchies, canonical rest poses, and smooth LBS skinning weights rapidly so characters immediately accept Mixamo and standard humanoid mocap animations.
  - **UniRig (SIGGRAPH 2025):** Autoregressive skeleton-tree and bone-point-cross-attention skinning model for **arbitrary non-humanoid topologies** (creatures, dragons, mechs, multi-limbed bosses, and articulated assets).
- **Self-Contained Bundled Blender + Isolated `comfy-env`:** Eliminates brittle system Blender path configuration by bundling Blender alongside UniRig/MIA inside an isolated `comfy-env` / `pixi` runtime provisioned by `install.py`.
- **In-Graph Rig Manipulation & Re-Posing:** Includes dedicated nodes not only for skeleton extraction and skinning, but also for **posing rigged characters and exporting newly posed meshes or rigged `.glb`/`.fbx` outputs** straight from ComfyUI.
- **Public Visual Benchmark Gallery:** Maintains an automated live test gallery (`pozzettiandrea.github.io/ComfyUI-UniRig`) verifying skeleton and skinning quality across varied meshes.

## Integration & Implementation Playbook

1. **Install Into `ComfyUI/custom_nodes/`:** Install through ComfyUI Manager (search `UniRig`) or clone manually into `ComfyUI/custom_nodes/ComfyUI-UniRig`, run `pip install -r requirements.txt --upgrade`, and execute `python install.py`. Confirm `comfy-env` / `pixi` can download the isolated runtime and bundled Blender cleanly.
2. **Route Meshes to the Right Backend:**
   - Feed a clean, decimated character `.glb` (ideally 10k–35k triangles in an upright T-pose or A-pose) from **[ComfyUI-TRELLIS2](/tools/comfyui-trellis2/)**, **[ComfyUI-Hunyuan3DWrapper](/tools/comfyui-hunyuan3dwrapper/)**, or disk.
   - Select **MIA** for all bipedal humanoid characters so bone names and orientations align with Mixamo / Unity Humanoid / Godot `SkeletonProfileHumanoid`.
   - Select **UniRig** for quadrupeds, flying creatures, and non-humanoid articulated enemies.
3. **Validate Deformation Before Leaving ComfyUI:** Connect the pose-manipulation node to bend arms, knees, and spine—catching fused limbs or skinning leaks immediately inside the workflow before exporting.
4. **Condition Final `.glb` / `.fbx` for Runtime Engines:**
   - Export rigged `.glb` for Three.js / WebGPU / Godot or `.fbx` for Unity / Unreal.
   - Run **[glTF-Transform](/tools/gltf-transform/)** (`prune`, `meshopt`, KTX2/WebP textures) on browser `.glb` exports and verify bone influences per vertex do not exceed 4 (`JOINTS_0` / `WEIGHTS_0`) for single-pass GPU skinning.

## Performance Budget, Trade-offs & Verification

- **Workstation VRAM & Runtime:** Offline local NVIDIA CUDA GPU workflow (8–16 GB VRAM is typically sufficient for MIA/UniRig inference; if running image-to-3D + auto-rigging in one ComfyUI graph, enable ComfyUI VRAM offloading so generation weights free up before rigging weights load).
- **Mesh Density Directly Impacts Skinning Speed & Quality:** Feeding a raw 200k-triangle diffusion sculpt into skinning wastes compute and creates noisy per-vertex weights. Decimate and weld meshes *before* the rigging node.
- **Verification Checklist:**
  - Verify shoulder, elbow, hip, and knee pivot alignment in Blender or **[Directed GLB & glTF 3D Viewer](/viewer/)** before binding production animation clips.
  - Check that textures and PBR materials survive the bundled Blender rigging/export round-trip without losing roughness/metallic maps.
  - Confirm root bone scale is `(1, 1, 1)` with no unapplied `90°` X-axis FBX rotation quirks when importing into Three.js or Godot.

## Source & Licensing

- **GitHub Repository:** https://github.com/PozzettiAndrea/ComfyUI-UniRig
- **Live Workflow Test Gallery:** https://pozzettiandrea.github.io/ComfyUI-UniRig/
- **Upstream Projects:** UniRig (https://github.com/VAST-AI-Research/UniRig, MIT) · Make-It-Animatable (https://github.com/jasongzy/Make-It-Animatable, MIT)
- **License:** **GPL-3.0 (for the `ComfyUI-UniRig` custom-node code and bundled Blender wrapper).** Importantly, GPL-3.0 governs distributing or modifying the ComfyUI plugin code itself—it is an offline authoring tool and **does not copyleft or restrict the `.glb`/`.fbx` game character meshes, skeletons, or textures you generate and ship** in your game. Do not embed GPL-3.0 plugin code into a proprietary game binary or closed-source editor distribution.
