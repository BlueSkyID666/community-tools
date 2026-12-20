---
title: Step1X-3D
tagline: Apache-2.0 VAE-DiT geometry and SDXL multi-view texture pipeline with 3D LoRA style control and open training code for game characters and props.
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
  - lora-control
  - texture-synthesis
  - glb
  - open-weights
  - apache-2
  - python
license: Apache-2.0
repo_url: https://github.com/stepfun-ai/Step1X-3D
demo_url: https://stepfun-ai.github.io/Step1X-3D
image_url: https://raw.githubusercontent.com/stepfun-ai/Step1X-3D/main/assets/step1x-3d-teaser.png
install_cmd: git clone --depth 1 --branch main https://github.com/stepfun-ai/Step1X-3D.git && cd Step1X-3D && pip install -r requirements.txt
author:
  github: stepfun-ai
  name: StepFun AI
  url: https://github.com/stepfun-ai
verify_note: Reviewed stepfun-ai/Step1X-3D 1.3B VAE-DiT + 3.5B SDXL texture pipeline, 27–29 GB VRAM benchmarks, LoRA training, and Apache-2.0 license.
agent_prompt: |
  Set up stepfun-ai/Step1X-3D (https://github.com/stepfun-ai/Step1X-3D) locally as an Apache-2.0 two-stage Image-to-3D geometry and texture pipeline for stylized or realistic game characters and props.

  1. Read the repository README and Apache-2.0 LICENSE first. Verify Python 3.10, PyTorch 2.5.1+cu124, CUDA 12.4, and GPU VRAM: full sequential inference (`Step1X-3D-Geometry-1300m` + `Step1X-3D-Texture`) uses ~27–29 GB VRAM when loaded together (or less if Stage 1 is unloaded before Stage 2 on 16–24 GB cards).
  2. Ask before creating the `step1x-3d` Conda environment, installing `torch-cluster`, `pytorch3d`, and `kaolin==0.17.0`, compiling `step1x3d_texture/custom_rasterizer` and `differentiable_renderer`, or downloading the multi-GB Hugging Face weights (`stepfun-ai/Step1X-3D`).
  3. Set up a clean two-stage script using `Step1X3DGeometryPipeline` -> `remove_degenerate_face` / `reduce_face` -> `Step1X3DTexturePipeline` exporting `.glb`, or run `python inference.py` / `python app.py`. Point out `Step1X-3D-Geometry-Label-1300m` and LoRA fine-tuning (`system.use_lora=True`) if the studio wants consistent stylized art direction across characters.
  4. Condition exported `.glb` assets through `glTF-Transform` / `meshoptimizer` (decimation, WebP/KTX2 texture compression, ground-plane pivot `minY = 0`, real-world meter scale) before loading into Three.js, Godot, Unity, or Unreal.
  5. Verify silhouette fidelity, geometry-to-texture alignment, UV seam cleanliness, scale, and triangle budget on one test character or prop.
capabilities:
  - 3d-modeling
  - procedural-geometry
  - weather-precipitation
  - wind-simulation
  - ocean-water
  - fluid-simulation
  - character-realism
  - skeletal-rigging
search_terms:
  - 3D asset creation
  - parametric modeling
  - realistic weather
  - dynamic weather
  - realistic water
  - ocean waves
  - realistic characters
  - 3D avatars
  - AI 3D asset generation
  - GLB pipeline
technology:
  - Three.js
  - Godot
  - Unity
  - Unreal Engine
  - Python
threejs_integration: ready
related:
  - instantmesh
  - manifold
  - pixal3d
  - sam-3d-objects
---

> Open-source project by **[stepfun-ai](https://github.com/stepfun-ai)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Studios shipping a cohesive game world rarely want generic stock-looking 3D outputs—they need **consistent art direction** (cartoon, cel-shaded, hand-painted sketch, or photorealistic) backed by a clean permissive license with zero territorial restrictions. **Step1X-3D** (StepFun AI) delivers an **Apache-2.0** end-to-end 3D generation stack—including inference weights, full training scripts, data curation recipes (800K filtered asset UIDs), and native **2D-to-3D LoRA controllability** so teams can lock a studio's visual style across characters and props.

In a Directed Games pipeline, Step1X-3D stands out for **tight geometry-to-texture alignment and controllable styling**. Its perceiver-based hybrid VAE-DiT preserves sharp edges on watertight TSDF meshes, while its SDXL-backed multi-view texture synthesizer maps stylized cartoon, sketch, or realistic surfaces cleanly onto the mesh—making it an attractive commercially permissive alternative to territorially restricted models.

## Key Capabilities & Technical Architecture

- **1.3B Hybrid VAE-DiT Geometry Generator**: Encodes watertight TSDF geometry via perceiver latent tokens trained with **sharp-edge sampling** (inspired by Dora/CraftsMan3D) to keep creases, armor bevels, and character silhouettes crisp rather than over-smoothed. Includes a label-conditioned variant (`Step1X-3D-Geometry-Label-1300m`).
- **3.5B SDXL Multi-View Texture Synthesizer**: Generates view-consistent textures via geometric conditioning and latent-space synchronization (`Step1X-3D-Texture`), handling cartoon, hand-drawn sketch, and photorealistic styles cleanly on top of decimated meshes.
- **2D-to-3D LoRA Fine-Tuning & Open Training Stack**: Directly transfers 2D control paradigms like LoRA into 3D synthesis (`train.py ... system.use_lora=True`), backed by full VAE, 3D DiT, multi-view (`train_ig2mv.py`), and watertight mesh preprocessing code (`data/watertight_and_sampling.py`).
- **Built-In Mesh Conditioning Helpers**: Ships with `remove_degenerate_face` and `reduce_face` utilities between Stage 1 and Stage 2 so textures bake onto cleaner, lower-poly surfaces automatically.

## Integration & Implementation Playbook

1. **Provision CUDA 12.4 Environment**: Shallow-clone `stepfun-ai/Step1X-3D` (`--depth 1 --branch main` to avoid pulling large `gh-pages` assets), create a Python 3.10 Conda env with `PyTorch 2.5.1+cu124`, install `requirements.txt`, `torch-cluster`, `pytorch3d`, and `kaolin==0.17.0`, and compile `step1x3d_texture/custom_rasterizer` plus `step1x3d_texture/differentiable_renderer`.
2. **Run Two-Stage Image-to-GLB Inference**:
   - Stage 1 runs `Step1X3DGeometryPipeline.from_pretrained("stepfun-ai/Step1X-3D", subfolder="Step1X-3D-Geometry-1300m")` to export `untexture_mesh.glb`.
   - Clean and reduce the mesh with `remove_degenerate_face` and `reduce_face`, unload Stage 1 on 16–24 GB GPUs, then run `Step1X3DTexturePipeline` (`subfolder="Step1X-3D-Texture"`) to bake and export `textured_mesh.glb`.
   - Use `python inference.py` for CLI batch runs or `python app.py` for local Gradio reviews.
3. **Train Studio Style LoRAs (Optional)**: Curate 20–100 consistent stylized character/prop renders and fine-tune with `train.py ... system.use_lora=True` so batch-generated assets share unified proportions and surface detail.
4. **Optimize for Browser & Native Engines**: Pass `textured_mesh.glb` through **[glTF-Transform](/tools/gltf-transform/)** (`dedup`, `prune`, `meshopt`, WebP/KTX2 texture compression), normalize meter scale and `minY = 0` pivot in Blender or script, and send A-pose characters to **[UniRig](/tools/unirig/)** for automatic rigging.

## Performance Budget, Trade-offs & Verification

- **VRAM & Runtime Profile**: Upstream benchmarks report **27 GB VRAM** (`Geometry-1300m + Texture`) to **29 GB VRAM** (`Geometry-Label-1300m + Texture`) and ~152 seconds for 50 denoising steps. Splitting Stage 1 and Stage 2 into separate Python processes reduces peak memory so 16–24 GB cards can execute both stages reliably.
- **Dependency & Material Notes**: Building `pytorch3d`, `kaolin`, and custom rasterizers makes Linux the smoothest host OS. Texture output is SDXL multi-view RGB (not full metallic/roughness PBR channels out of the box), so pair with **[Material Maker](/tools/material-maker/)** or roughness/metallic derivation passes in Blender when building physically shaded worlds.
- **Verification Checklist**:
  - Verify Stage 1 outputs a clean watertight mesh free of degenerate faces before launching Stage 2 texture synthesis.
  - Check texture-to-geometry alignment along sharp silhouettes (eyes, collars, weapon edges) in Three.js or Blender.
  - Confirm compressed `.glb` triangle count, single draw call, meter scale, and file size meet your target game budget.

## Source & Licensing

- **GitHub Repository**: [https://github.com/stepfun-ai/Step1X-3D](https://github.com/stepfun-ai/Step1X-3D)
- **Project Page**: [https://stepfun-ai.github.io/Step1X-3D](https://stepfun-ai.github.io/Step1X-3D)
- **Model Weights & Curated UIDs**: [https://huggingface.co/stepfun-ai/Step1X-3D](https://huggingface.co/stepfun-ai/Step1X-3D)
- **License**: **Apache-2.0** — permissive commercial license with patent grant across both code and Hugging Face model weights (note: verify `kaolin` terms if redistributing the build toolchain itself rather than your generated game `.glb` files).
