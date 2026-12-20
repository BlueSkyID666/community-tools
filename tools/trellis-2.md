---
title: TRELLIS.2
tagline: Microsoft's MIT-licensed 4B O-Voxel 3D foundation model turning single images into high-resolution PBR GLB meshes with open surfaces and opacity.
kind: tool
category: modeling-cad
platforms:
  - universal
  - threejs
  - godot
  - unity
  - unreal
tags:
  - 3d-generation
  - image-to-3d
  - pbr-materials
  - o-voxel
  - glb
  - open-weights
  - python
  - game-characters
license: MIT
repo_url: https://github.com/microsoft/TRELLIS.2
demo_url: ""
image_url: https://raw.githubusercontent.com/microsoft/TRELLIS.2/main/assets/teaser.webp
install_cmd: git clone -b main --recursive https://github.com/microsoft/TRELLIS.2.git && cd TRELLIS.2
author:
  github: microsoft
  name: Microsoft Research
  url: https://github.com/microsoft
verify_note: Reviewed microsoft/TRELLIS.2 O-Voxel 4B architecture, 512/1024/1536 PBR GLB pipeline, Linux 24 GB VRAM CUDA 12.4 setup, and MIT license.
agent_prompt: |
  Set up microsoft/TRELLIS.2 (https://github.com/microsoft/TRELLIS.2) locally as an offline Image-to-3D and PBR texturing pipeline for game characters and hero props.

  1. Read the repository README and MIT LICENSE first. Verify the workstation runs Linux with an NVIDIA GPU (>= 24 GB VRAM), CUDA Toolkit 12.4 (`CUDA_HOME` explicitly set if multiple CUDA versions exist), PyTorch 2.6.0, and either `flash-attn` or `xformers` (`ATTN_BACKEND=xformers` on older GPUs).
  2. Ask before creating the `trellis2` Conda environment, compiling CUDA extensions (`o-voxel`, `cumesh`, `flexgemm`, `nvdiffrast`, `nvdiffrec`), or downloading the multi-GB `microsoft/TRELLIS.2-4B` Hugging Face checkpoint.
  3. Build a repeatable Python inference script around `Trellis2ImageTo3DPipeline.from_pretrained("microsoft/TRELLIS.2-4B")` (or `example_texturing.py` for re-texturing existing blockout meshes), setting `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True` and exporting via `o_voxel.postprocess.to_glb(..., extension_webp=True)` with a sensible `decimation_target` and `texture_size` (`1024`–`2048` for game props/characters).
  4. Note that `to_glb` exports materials in `OPAQUE` alpha mode by default even when opacity data is baked into the texture alpha channel—wire `alphaMode: "MASK"` or `"BLEND"` only on transparent parts (capes, glass, foliage) during post-processing.
  5. Pipe the exported `.glb` through `glTF-Transform` / `meshoptimizer` (decimation, KTX2/WebP texture compression, bottom-center pivot normalization to real-world meters) and inspect silhouette fidelity, Base Color/Roughness/Metallic PBR channels, scale, and triangle budget in Three.js or Blender before committing to the game repo.
capabilities:
  - 3d-modeling
  - procedural-geometry
  - volumetric-clouds
  - cloud-shadows
  - procedural-terrain
  - hydraulic-erosion
  - foliage-vegetation
  - wind-simulation
search_terms:
  - 3D asset creation
  - parametric modeling
  - realistic weather
  - moving cloud cover
  - procedural terrain
  - erosion landscape
  - realistic vegetation
  - procedural foliage
  - realistic cloth
  - garment simulation
technology:
  - Three.js
  - Godot
  - Unity
  - Unreal Engine
  - Python
threejs_integration: ready
related:
  - hunyuan3d-2-1
  - manifold
  - draco
  - blockbench
---

> Open-source project by **[microsoft](https://github.com/microsoft)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

First-generation neural 3D models struggled with real game character outfits and intricate props: iso-surface extractors (Marching Cubes / FlexiCubes) sealed open cloth hems into solid blobs, fused thin straps, and baked directional lighting directly into flat RGB albedo maps. **TRELLIS.2** (Microsoft Research) solves both bottlenecks with a 4-billion-parameter MIT-licensed foundation model built on **O-Voxel**, a field-free sparse voxel representation that outputs full **PBR materials (Base Color, Roughness, Metallic, and Opacity)** and natively preserves open surfaces, thin cloth, foliage leaves, and internal geometry.

Compared to closed cloud 3D generators with per-credit fees and opaque queues, TRELLIS.2 gives Directed Games studios a fast, fully local workstation pipeline (as low as ~3s at `512³` or ~17s at `1024³` on H100) with both Image-to-3D generation and shape-conditioned PBR texture synthesis (`example_texturing.py`). For stylized or realistic characters in clean A-pose/T-pose concept art, its ability to keep cloaks, armor plates, belts, and hair cards structurally distinct makes downstream retopology and auto-rigging via **[UniRig](/tools/unirig/)** far cleaner than blob-like SDF meshes.

## Key Capabilities & Technical Architecture

- **Field-Free O-Voxel Representation**: Replaces watertight iso-surface fields with an explicit sparse voxel structure supporting **open surfaces** (capes, jackets, leaves), **non-manifold edges**, and **enclosed internal structures**, with optimization-free conversion (<100 ms on CUDA from O-Voxel to textured mesh).
- **4B Sparse 3D VAE + Vanilla DiT Pipeline**: Uses a Sparse 3D VAE (`SC-VAE`) with 16× spatial downsampling into compact structured latents, paired with vanilla Diffusion Transformers scaling cleanly across `512³`, `1024³`, and `1536³` resolutions.
- **Native Physically-Based Rendering (PBR) Channels**: Models **Base Color, Roughness, Metallic, and Opacity** directly on the surface volume rather than view-baked RGB, so generated armor, weapons, and characters react accurately to Three.js / WebGPU / Godot / Unreal IBL environment maps and dynamic lights.
- **Standalone Shape-Conditioned Texturing & Open Training Code**: Includes `example_texturing.py` / `app_texturing.py` to generate full PBR maps for existing artist-built or **[Sculta](/tools/sculta/)** meshes, alongside complete `train.py` and data-prep scripts under the MIT license.

## Integration & Implementation Playbook

1. **Provision a Linux CUDA 12.4 Workstation**: Clone recursively (`git clone -b main --recursive https://github.com/microsoft/TRELLIS.2.git`) and run `. ./setup.sh --new-env --basic --flash-attn --nvdiffrast --nvdiffrec --cumesh --o-voxel --flexgemm` inside a Linux environment with >= 24 GB VRAM. Set `CUDA_HOME` explicitly if multiple CUDA toolkits are installed, or switch to `ATTN_BACKEND=xformers` on older GPUs.
2. **Prepare Clean Concept Art Inputs**: Feed unoccluded, evenly lit character sheets (A-pose or T-pose) or three-quarter prop renders on neutral backgrounds into `Trellis2ImageTo3DPipeline.from_pretrained("microsoft/TRELLIS.2-4B")`. Set `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True` to reduce VRAM fragmentation.
3. **Export Game-Sized PBR GLBs via `o_voxel.postprocess.to_glb`**:
   - Override the README's high-res default (`decimation_target=1000000`, `texture_size=4096`) down to game-friendly targets (`decimation_target=15000`–`40000` for hero characters, `3000`–`12000` for props; `texture_size=1024` or `2048`) and export with `glb.export("asset.glb", extension_webp=True)`.
   - Remember that exported materials default to `OPAQUE`; if your character or foliage uses transparency, enable alpha mask/blend on the exported material in Blender or via script.
4. **Condition for Runtime Engines**: Pass raw exports through **[glTF-Transform](/tools/gltf-transform/)** (`dedup`, `prune`, `meshopt` or **[Draco](/tools/draco/)**, KTX2/WebP texture packing) and **[Hullyeah](/tools/hullyeah/)** for collision hulls and meter-scale pivot normalization (`minY = 0`). Route clean A-pose characters directly into **[UniRig](/tools/unirig/)** for skeletal skinning.

## Performance Budget, Trade-offs & Verification

- **VRAM & OS Constraints**: Strictly an offline Linux NVIDIA CUDA workstation tool requiring **>= 24 GB VRAM** (verified on A100/H100; 24 GB RTX 3090/4090 cards work best at `512³`–`1024³` with expandable CUDA segments). Never ship any Python dependency to browser runtimes.
- **Topology & Material Caveats**: Even with O-Voxel remeshing, raw outputs use dense unstructured triangles unsuitable for deformation-heavy facial blendshapes without Blender quad retopology. High `1536³` runs (~60s on H100) are best reserved for hero sculpts destined for normal-map baking onto low-poly game meshes.
- **Verification Checklist**:
  - Confirm single-image inference completes without CUDA OOM and exports a valid `.glb` containing Base Color, Metallic-Roughness, and normal/geometry fidelity.
  - Inspect under rotating HDRI studio lighting in Three.js or Blender to verify metallic and roughness contrast is physically plausible (no plastic sheen on bare metal or matte glass).
  - Verify triangle count, draw-call count, meter scale, ground-plane pivot, and compressed `.glb` file size fit your scene budget.

## Source & Licensing

- **GitHub Repository**: [https://github.com/microsoft/TRELLIS.2](https://github.com/microsoft/TRELLIS.2)
- **Model Weights**: [https://huggingface.co/microsoft/TRELLIS.2-4B](https://huggingface.co/microsoft/TRELLIS.2-4B)
- **License**: **MIT** — permissive for commercial games, studio pipelines, and custom fine-tuning (verify third-party CUDA extension licenses such as `nvdiffrast` for non-commercial vs. commercial redistribution if packaging an external tool rather than shipping exported `.glb` game assets).
