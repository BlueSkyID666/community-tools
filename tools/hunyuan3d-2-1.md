---
title: Hunyuan3D-2.1
tagline: Tencent's open-weights 3.3B shape and 2B PBR texture diffusion pipeline generating physically-based metallic/roughness GLB game assets from images.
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
  - texture-synthesis
  - glb
  - diffusion
  - open-weights
  - python
license: ""
repo_url: https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1
demo_url: ""
image_url: https://raw.githubusercontent.com/Tencent-Hunyuan/Hunyuan3D-2.1/main/assets/images/teaser.jpg
install_cmd: git clone https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1.git && cd Hunyuan3D-2.1 && pip install -r requirements.txt
author:
  github: Tencent-Hunyuan
  name: Tencent Hunyuan
  url: https://github.com/Tencent-Hunyuan
verify_note: Reviewed Tencent-Hunyuan/Hunyuan3D-2.1 3.3B DiT + 2B PBR Paint pipeline, 10/21/29 GB VRAM tiers, and Tencent Hunyuan 3D 2.1 Community License.
agent_prompt: |
  Set up Tencent-Hunyuan/Hunyuan3D-2.1 (https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1) locally for offline image-to-3D character and prop generation with PBR material synthesis.

  1. IMPORTANT: Read the upstream README and `LICENSE` (Tencent Hunyuan 3D 2.1 Community License) FIRST. Flag to the user that this license explicitly EXCLUDES the European Union, United Kingdom, and South Korea, and carries custom commercial/distribution terms—confirm compliance before downloading weights or using outputs in a commercial game.
  2. Verify Python 3.10, PyTorch 2.5.1+cu124, and GPU VRAM: shape generation (`Hunyuan3D-Shape-v2-1`, 3.3B) needs ~10 GB VRAM, PBR texture painting (`Hunyuan3D-Paint-v2-1`, 2B) needs ~21 GB VRAM, and running both simultaneously needs ~29 GB VRAM (use `--low_vram_mode` or sequential stage unloading on 16–24 GB cards).
  3. Ask before creating virtual environments, building `hy3dpaint/custom_rasterizer` and `hy3dpaint/DifferentiableRenderer`, or downloading multi-GB Hugging Face weights (`tencent/Hunyuan3D-2.1`) and `RealESRGAN_x4plus.pth`.
  4. Wire a two-stage Python CLI script (`Hunyuan3DDiTFlowMatchingPipeline` -> `Hunyuan3DPaintPipeline` with `max_num_view=6, resolution=512`) or launch `gradio_app.py --low_vram_mode` to output a textured `.glb`. Note that `Hunyuan3DPaintPipeline` can also PBR-paint existing artist-made untextured meshes.
  5. Post-process the `.glb` through Blender or `glTF-Transform` (decimate dense triangles, compress PBR textures to WebP/KTX2, normalize bottom-center pivot and meter scale) and verify silhouette, metallic/roughness response, seams, and triangle budget in Three.js or Godot.
capabilities:
  - 3d-modeling
  - procedural-geometry
  - volumetric-clouds
  - cloud-shadows
  - weather-precipitation
  - wind-simulation
  - lighting-post-processing
  - reflections
search_terms:
  - 3D asset creation
  - parametric modeling
  - realistic weather
  - moving cloud cover
  - dynamic weather
  - cinematic lighting
  - post-processing
  - realistic characters
  - 3D avatars
  - procedural cities
technology:
  - Three.js
  - Godot
  - Unity
  - Unreal Engine
  - Python
  - Blender
threejs_integration: ready
related:
  - trellis-2
  - three-quarks
  - charactergen
  - hi3dgen
---

> Open-source project by **[Tencent-Hunyuan](https://github.com/Tencent-Hunyuan)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

While **[Hunyuan3D-2](/tools/hunyuan3d-2/)** delivered strong untextured geometry and RGB textures, baked albedo lighting still broke down under real-time game PBR shaders whenever a character walked from sunlight into shadow. **Hunyuan3D-2.1** upgrades the pipeline with a **3.3B-parameter shape flow-matching DiT** (`Hunyuan3D-Shape-v2-1`), a dedicated **2B-parameter PBR material synthesis model** (`Hunyuan3D-Paint-v2-1`), and full training code—generating albedo, metallic, and roughness maps that respond accurately to engine lighting.

For Directed Games teams building stylized characters, armored NPCs, weapons, and hero props (outside restricted territories), Hunyuan3D-2.1 bridges the quality gap with proprietary cloud generators while running fully locally. Because geometry and PBR painting are decoupled into two diffusers-style pipelines, studios can also skip Stage 1 and feed clean hand-modeled or retopologized Blender/Sculta meshes directly into `Hunyuan3DPaintPipeline` to synthesize multi-view consistent PBR materials.

## Key Capabilities & Technical Architecture

- **Decoupled 3.3B Shape + 2B PBR Paint Architecture**:
  - **Stage 1 (`Hunyuan3D-Shape-v2-1`)**: 3.3B flow-matching Diffusion Transformer producing sharp, watertight high-detail meshes from single concept images, outperforming prior open baselines on ULIP and Uni3D alignment benchmarks.
  - **Stage 2 (`Hunyuan3D-Paint-v2-1`)**: 2B physics-grounded multi-view PBR texture diffusion pipeline (`max_num_view=6`, `512`–`1024` bake with Real-ESRGAN 4× upscaling) producing separated diffuse/albedo, metallic, and roughness maps rather than baked RGB illumination.
- **Full Open-Weights & Training Code Release**: Unlike earlier weights-only drops, Hunyuan3D-2.1 publishes full training code alongside checkpoints (`tencent/Hunyuan3D-2.1`), enabling studios to fine-tune custom art styles or stylized character proportions.
- **Cross-Platform & Ecosystem Support**: Tested on Linux, Windows, and macOS (CUDA recommended for practical speed), with a built-in `--low_vram_mode` Gradio server (`gradio_app.py`) plus active ComfyUI (`ComfyUI-Hunyuan3d-2-1`) and Unity community integrations.

## Integration & Implementation Playbook

1. **Confirm License Eligibility First**: Verify your team and deployment regions comply with the **Tencent Hunyuan 3D 2.1 Community License** before pulling weights.
2. **Install Core Stack & Custom Paint Extensions**:
   - Use Python 3.10 and `PyTorch 2.5.1+cu124`, install `requirements.txt`, build `hy3dpaint/custom_rasterizer` (`pip install -e .`), compile `hy3dpaint/DifferentiableRenderer` (`bash compile_mesh_painter.sh`), and place `RealESRGAN_x4plus.pth` into `hy3dpaint/ckpt/`.
3. **Run Two-Stage Inference or Re-Texture Existing Meshes**:
   - Generate geometry via `Hunyuan3DDiTFlowMatchingPipeline.from_pretrained('tencent/Hunyuan3D-2.1')`, unload the shape model on <= 24 GB GPUs, then run `Hunyuan3DPaintPipeline(Hunyuan3DPaintConfig(max_num_view=6, resolution=512))` to paint PBR maps onto the mesh.
   - Alternatively, launch the local studio with `python3 gradio_app.py --model_path tencent/Hunyuan3D-2.1 --subfolder hunyuan3d-dit-v2-1 --texgen_model_path tencent/Hunyuan3D-2.1 --low_vram_mode`.
4. **Handoff to Blender, Three.js & Engine Pipelines**:
   - Raw Stage 1 meshes are dense sculpts; decimate and quad-retopologize characters in Blender (or bake high-poly normals onto a 10k–25k triangle game cage) before rigging with **[UniRig](/tools/unirig/)**.
   - Run **[glTF-Transform](/tools/gltf-transform/)** (`weld`, `simplify`, `textureCompress` to WebP/KTX2, `meshopt`) and normalize scale/pivot (`minY = 0`) so Three.js, Godot, Unity, and Unreal load compact single-draw-call `.glb` assets.

## Performance Budget, Trade-offs & Verification

- **VRAM Budget**: Upstream specifies **10 GB VRAM** for shape generation alone, **21 GB VRAM** for PBR texture painting alone, and **29 GB VRAM** when both models stay resident together. On 16–24 GB consumer cards, run stages sequentially or enable `--low_vram_mode`.
- **Retopology & UV Seam Trade-offs**: Auto-unwrapped UVs from `custom_rasterizer` are optimized for static props and quick prototypes; for hero characters with skeletal deformation, retopologize the untextured Stage 1 mesh cleanly in Blender first, then pass your clean UV-mapped low-poly mesh into `Hunyuan3DPaintPipeline`.
- **Verification Checklist**:
  - Test single-image character or prop generation end-to-end and confirm separate albedo, metallic, and roughness maps export cleanly inside the `.glb`.
  - Inspect back faces, armpits/under-chin occlusions, and UV seams under a neutral HDRI skybox in Three.js or Blender.
  - Validate final triangle budget, single-material draw call, meter scale, and compressed payload size with `gltf-transform inspect`.

## Source & Licensing

- **GitHub Repository**: [https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1](https://github.com/Tencent-Hunyuan/Hunyuan3D-2.1)
- **Model Weights**: [https://huggingface.co/tencent/Hunyuan3D-2.1](https://huggingface.co/tencent/Hunyuan3D-2.1)
- **License**: **Tencent Hunyuan 3D 2.1 Community License** (custom open-weights license; SPDX field intentionally left empty). **Important restrictions:** The license expressly **does not apply in the European Union, United Kingdom, or South Korea** ("Territory" excludes EU, UK, and South Korea), requires compliance with Tencent's Acceptable Use Policy and distribution/notice rules, and restricts certain derivative model training and large-scale commercial deployments. Always review the upstream `LICENSE` file in full with legal counsel before commercial production.
