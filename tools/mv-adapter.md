---
title: MV-Adapter
tagline: Apache-2.0 multi-view diffusion adapter for SDXL/SD2.1 generating consistent 768px character turnaround sheets and geometry-guided 3D textures.
kind: tool
category: textures-materials
platforms:
  - universal
  - threejs
  - godot
  - unity
  - unreal
tags:
  - multi-view
  - character-turnaround
  - texture-generation
  - sdxl
  - diffusers
  - controlnet
  - lora
  - python
license: Apache-2.0
repo_url: https://github.com/huanngzh/MV-Adapter
demo_url: https://huanngzh.github.io/MV-Adapter-Page/
image_url: https://raw.githubusercontent.com/huanngzh/MV-Adapter/main/assets/doc/teaser.jpg
install_cmd: git clone https://github.com/huanngzh/MV-Adapter.git && cd MV-Adapter && pip install -r requirements.txt
author:
  github: huanngzh
  name: Zehuan Huang (huanngzh)
  url: https://github.com/huanngzh
verify_note: Reviewed huanngzh/MV-Adapter (ICCV 2025, Apache-2.0) SDXL/SD2.1 multi-view turnaround & geometry-guided texture synthesis scripts and VRAM specs.
agent_prompt: |
  Integrate MV-Adapter (huanngzh/MV-Adapter) into our local character-to-3D game pipeline for generating multi-view consistent character turnaround sheets (front/side/back/45-degree views) and geometry-guided UV textures on 3D meshes.

  Repository: https://github.com/huanngzh/MV-Adapter
  Weights: https://huggingface.co/huanngzh/mv-adapter

  1. Read the repository README and Apache-2.0 LICENSE first, and verify our Python 3.10+, PyTorch 2.x, CUDA toolkit, and GPU VRAM (~14 GB for SDXL I2MV, or <10 GB with the SD2.1 geometry-conditioned adapters).
  2. Ask me before creating a Conda/venv environment, installing optional `CV-CUDA` (required for the full UV texture projection pipeline), or downloading multi-GB SDXL/MV-Adapter weights from Hugging Face.
  3. Confirm which stage we are wiring: (a) text/image-to-multiview turnaround generation (`scripts.inference_t2mv_sdxl` / `scripts.inference_i2mv_sdxl`) to feed multi-view 3D reconstructors like Hunyuan3D-2mv, or (b) geometry-guided text/image-to-texture synthesis onto an existing `.glb`/`.obj` character mesh.
  4. Wire a reproducible CLI wrapper supporting our chosen base checkpoint (e.g., SDXL, Animagine XL 3.1, DreamShaper XL, or custom LoRAs/ControlNets) and clean alpha/background matting.
  5. Verify multi-view consistency across front/side/back renders—or inspect baked UV texture seams and texel density on the textured `.glb` in Blender / Directed's GLB Viewer before game integration.
capabilities:
  - textures-materials
  - pbr-materials
  - hair-groom
  - character-realism
  - skeletal-rigging
  - image-to-3d
  - 3d-modeling
search_terms:
  - PBR textures
  - procedural materials
  - realistic hair
  - character hair
  - realistic characters
  - 3D avatars
  - AI 3D asset generation
  - GLB pipeline
  - multi view
  - character turnaround
technology:
  - Three.js
  - Godot
  - Unity
  - Unreal Engine
  - Python
threejs_integration: ready
related:
  - comfyui-mvadapter
  - meshbarber
  - comfyui-hunyuan3dwrapper
  - comfyui-unirig
---

> Open-source project by **[huanngzh](https://github.com/huanngzh)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

The biggest failure mode in single-image character-to-3D generation is the unseen back and side profile: neural 3D generators guess what a character's cape, backpack, hair silhouette, or armor straps look like from behind, often producing symmetrical mirror artifacts or mushy limbs. **MV-Adapter** (ICCV 2025) solves this at the 2D-to-3D bridge by turning any **SDXL** (or SD2.1) checkpoint, LoRA, LCM distiller, or ControlNet into a **768px multi-view consistent turnaround generator**—and also supports **geometry-guided multi-view UV texture painting** directly onto existing 3D meshes.

For Directed Games teams, MV-Adapter slots into two high-leverage places in a local character pipeline:
1. **Concept-to-Turnaround Conditioning:** Expand a single hero character illustration or text prompt into locked, consistent front/left/back/right/three-quarter orthographic sheets to feed multi-view 3D generators like **[Hunyuan3D-2](/tools/hunyuan3d-2/)** (`Hunyuan3D-2mv`).
2. **Style-Locked Character Texturing:** Paint coherent stylized, anime (e.g., Animagine XL 3.1), or painterly (DreamShaper XL) textures onto already-clean, rigged-ready character topology without breaking your game's art direction.

## Key Capabilities & Technical Architecture

- **Plug-and-Play Multi-View Adapter:** Rather than retraining a brittle standalone 3D diffusion backbone, MV-Adapter injects decoupled spatial/multi-view attention layers into pretrained text-to-image backbones (SDXL at `768×768` per view, plus low-VRAM `<10 GB` SD2.1 geometry-conditioned adapters).
- **Drop-In Style Ecosystem Compatibility:** Preserves compatibility with personalized SDXL checkpoints, multiple simultaneous LoRAs, distilled fast samplers (LCM-SDXL), and ControlNet guidance (such as scribble-to-multiview character layouts).
- **Four Core Generation Modes:**
  - *Text-to-Multiview (T2MV):* Generates consistent 6-view character/prop sheets directly from prompts.
  - *Image-to-Multiview (I2MV):* Synthesizes matched surrounding views from a single character concept portrait or full-body sheet.
  - *Geometry-Guided Multiview (TG2MV / IG2MV):* Conditions multi-view synthesis on rendered depth and surface-normal maps from an input 3D mesh, including partial-image conditioning for multi-object scenes.
  - *End-to-End Text/Image-to-Texture:* Back-projects consistent generated multi-view images onto UV-unwrapped character meshes to produce complete textured `.glb`/`.obj` assets.
- **Open Training Stack & ComfyUI Sister Package:** Releases Apache-2.0 inference/training code, Objaverse multi-view datasets, Gradio demos, and official ComfyUI nodes via **[ComfyUI-MVAdapter](/tools/comfyui-mvadapter/)**.

## Integration & Implementation Playbook

1. **Set Up a Dedicated PyTorch 2.x CUDA Environment:** Clone `huanngzh/MV-Adapter`, create a Python 3.10 virtual environment, install PyTorch 2.x matching your CUDA runtime, and run `pip install -r requirements.txt`. If you need the full mesh UV texture projection pipeline, also install NVIDIA `CV-CUDA` following the upstream README.
2. **Generate Consistent Character Turnarounds:**
   - Launch `python -m scripts.gradio_demo_i2mv` (or the scripted inference CLI in `scripts/`) on a clean A-pose or T-pose character concept image with background removed.
   - Swap `--base_model` to match your game's aesthetic (e.g., `stabilityai/stable-diffusion-xl-base-1.0`, `cagliostrolab/animagine-xl-3.1`, or `Lykon/dreamshaper-xl-1-0` with `--scheduler ddpm`), optionally stacking style LoRAs.
3. **Feed Turnarounds Into 3D Geometry or Paint Existing Meshes:**
   - Pass generated front/left/back/right views directly into multi-view 3D mesh generators (`Hunyuan3D-2mv`, **[ComfyUI-Hunyuan3DWrapper](/tools/comfyui-hunyuan3dwrapper/)**, or **[ComfyUI-3D-Pack](/tools/comfyui-3d-pack/)**).
   - Alternatively, run MV-Adapter's geometry-guided texture pipeline on clean retopologized character meshes from Blender or **[Hullyeah](/tools/hullyeah/)** to project crisp albedo maps onto clean game UVs.
4. **Optimize Textures for WebGL / WebGPU & Engines:** Downscale/pack baked textures into power-of-two `1024×1024` or `2048×2048` maps and compress `.glb` assets with **[glTF-Transform](/tools/gltf-transform/)** (KTX2/WebP + Meshopt) before importing into Three.js, Godot, Unity, or Unreal.

## Performance Budget, Trade-offs & Verification

- **GPU VRAM Profile:** SDXL image-to-multiview (I2MV) is the heaviest mode and requires roughly **14 GB VRAM**; teams on 8–10 GB GPUs can use the SD2.1 geometry-conditioned adapters (`<10 GB VRAM`) or enable fp16 VAE + slicing via **[ComfyUI-MVAdapter](/tools/comfyui-mvadapter/)**.
- **Delighting & PBR Caveat:** Because MV-Adapter builds on 2D T2I backbones, output views reflect albedo-plus-baked-lighting unless prompted for flat/neutral studio lighting. For PBR metallic/roughness workflows in Three.js or Unreal, prompt for even diffuse lighting and derive roughness/metallic masks per material region in Blender or **[Material Maker](/tools/material-maker/)**.
- **Verification Checklist:**
  - Check silhouette and limb-length alignment across front, side, and back views before running 3D reconstruction—mismatched arm angles cause ghost limbs in multi-view reconstruction.
  - Inspect UV seam continuity along shoulders, neck, and inner thighs on textured `.glb` exports in **[Directed GLB & glTF 3D Viewer](/viewer/)**.
  - Confirm `CV-CUDA` / rasterizer projection leaves no uncolored black holes under chins or arms.

## Source & Licensing

- **GitHub Repository:** https://github.com/huanngzh/MV-Adapter
- **Project Page & Paper:** https://huanngzh.github.io/MV-Adapter-Page/ · https://arxiv.org/abs/2412.03632
- **Model Weights:** https://huggingface.co/huanngzh/mv-adapter
- **License:** Apache-2.0 (note that third-party SDXL checkpoints or community LoRAs you load as `--base_model` carry their own respective upstream model licenses).
