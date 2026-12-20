---
title: ComfyUI-MVAdapter
tagline: Official Apache-2.0 ComfyUI nodes for MV-Adapter generating multi-view character turnaround sheets with SDXL, LoRAs, ControlNet, and view selection.
kind: workflow
category: cli-pipeline
platforms:
  - universal
  - threejs
  - godot
  - unity
  - unreal
tags:
  - comfyui
  - mv-adapter
  - multi-view
  - character-turnaround
  - sdxl
  - lora
  - controlnet
  - python
license: Apache-2.0
repo_url: https://github.com/huanngzh/ComfyUI-MVAdapter
demo_url: ""
image_url: https://raw.githubusercontent.com/huanngzh/ComfyUI-MVAdapter/main/assets/comfyui_t2mv_controlnet.png
install_cmd: cd ComfyUI/custom_nodes && git clone https://github.com/huanngzh/ComfyUI-MVAdapter.git && cd ComfyUI-MVAdapter && pip install -r requirements.txt
author:
  github: huanngzh
  name: Zehuan Huang (huanngzh)
  url: https://github.com/huanngzh
verify_note: Reviewed huanngzh/ComfyUI-MVAdapter (Apache-2.0) diffusers/LDM loaders, multi-LoRA, ControlNet, view selection, and 13-14 GB SDXL VRAM settings.
agent_prompt: |
  Integrate ComfyUI-MVAdapter (huanngzh/ComfyUI-MVAdapter) into our local ComfyUI character-to-3D pipeline to generate consistent multi-view character turnaround sheets (front, side, back, three-quarter views) from prompts, concept art, or scribbles.

  Repository: https://github.com/huanngzh/ComfyUI-MVAdapter
  Core Library & Weights: https://github.com/huanngzh/MV-Adapter · https://huggingface.co/huanngzh/mv-adapter

  1. Read the repository README and Apache-2.0 LICENSE first, and inspect the bundled example graphs under `workflows/` (`t2mv_sdxl_*`, `i2mv_sdxl_*`, `*_lora.json`, `*_controlnet.json`, `*_view_selector.json`).
  2. Check our local ComfyUI version, `diffusers` dependency compatibility, and GPU VRAM (~13–14 GB required for SDXL; enable `madebyollin/sdxl-vae-fp16-fix`, `upcast_fp32=False` for LDM loaders, and `enable_vae_slicing=True` on 12–16 GB cards).
  3. Ask me before cloning into `ComfyUI/custom_nodes/`, installing `requirements.txt`, or triggering Hugging Face auto-downloads of SDXL and MV-Adapter safetensors weights.
  4. Wire a repeatable turnaround workflow using either Diffusers checkpoints (`stabilityai/stable-diffusion-xl-base-1.0`) or local LDM `.safetensors` checkpoints (`Ldm**Loader`) with optional style LoRAs, ControlNet guidance, and perspective selection (e.g., 2-view front/back or 4–6 view orthographic sheets).
  5. Feed the resulting consistent multi-view character renders into downstream 3D mesh generators (such as `ComfyUI-Hunyuan3DWrapper` MV mode or `ComfyUI-3D-Pack`) and verify view consistency and clean alpha backgrounds before reconstruction.
capabilities:
  - cli-pipeline
  - webgpu-optimization
  - hair-groom
  - character-realism
  - skeletal-rigging
  - image-to-3d
  - 3d-modeling
search_terms:
  - game engine architecture
  - profiling pipeline
  - realistic hair
  - character hair
  - realistic characters
  - 3D avatars
  - AI 3D asset generation
  - GLB pipeline
  - comfyui
  - mv adapter
technology:
  - Three.js
  - Godot
  - Unity
  - Unreal Engine
  - Python
  - ComfyUI
threejs_integration: ready
related:
  - comfyui-hunyuan3dwrapper
  - meshbarber
  - hullyeah
  - meshshears
---

> Open-source project by **[huanngzh](https://github.com/huanngzh)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Single-image 3D character generators struggle to infer consistent back designs—capes, backpacks, braided hair, asymmetric pauldrons, and weapon holsters frequently collapse into muddy guesses. **ComfyUI-MVAdapter** brings the official **[MV-Adapter](/tools/mv-adapter/)** (ICCV 2025) multi-view diffusion adapters natively into ComfyUI, letting game artists and technical pipelines generate **view-consistent character turnarounds** from text prompts, a single hero concept image, or rough ControlNet scribbles—all while reusing existing SDXL checkpoints and custom game-art LoRAs.

Inside a Directed Games local ComfyUI pipeline, ComfyUI-MVAdapter acts as the **2D-to-3D concept conditioning front-end**: lock your character's front, left, back, and right views in your game's exact visual style first, then pipe those consistent images straight into multi-view 3D reconstruction nodes like **[ComfyUI-Hunyuan3DWrapper](/tools/comfyui-hunyuan3dwrapper/)** (`Hunyuan3D-2mv`) or **[ComfyUI-3D-Pack](/tools/comfyui-3d-pack/)**.

## Key Capabilities & Technical Architecture

- **Both Diffusers & Local LDM Checkpoint Support:** Works with Hugging Face Diffusers pipelines (`stabilityai/stable-diffusion-xl-base-1.0`, auto-downloaded to the HF cache) *and* local single-file ComfyUI SDXL checkpoints via dedicated `Ldm**Loader` nodes (`*_ldm.json` workflows).
- **Full Stylistic Control (Multi-LoRA + ControlNet):** Supports stacking **multiple SDXL LoRAs** simultaneously for consistent game-franchise art direction, plus Diffusers-format **ControlNet** conditioning (e.g., scribble-to-multiview character poses).
- **Flexible View Selection (`mvadapter_i2mv_sdxl_beta.safetensors`):** Beyond fixed 6-view strips, supports selective perspective generation—such as generating only targeted front-and-back pairs or custom camera azimuth subsets tailored to what your downstream 3D reconstructor expects.
- **Built-In Memory-Saving Hooks:** Exposes `enable_vae_slicing` in the `Diffusers Model Makeup` node and supports `madebyollin/sdxl-vae-fp16-fix` with `upcast_fp32=False` to fit SDXL multi-view inference cleanly within ~13–14 GB VRAM.

## Integration & Implementation Playbook

1. **Install Custom Node & Check `diffusers` Alignment:** Clone `huanngzh/ComfyUI-MVAdapter` into `ComfyUI/custom_nodes/` and install `requirements.txt` inside ComfyUI's Python environment. Verify `diffusers` version compatibility with your existing ComfyUI nodes before restarting.
2. **Start From the Official `workflows/` Templates:**
   - Use `workflows/i2mv_sdxl_ldm_lora.json` when turning a single approved 2D hero character portrait/sheet into a consistent turnaround using your studio's local SDXL checkpoint and style LoRAs.
   - Use `workflows/t2mv_sdxl_ldm_controlnet.json` to block out character silhouettes directly from rough T-pose/A-pose scribbles.
   - Use `workflows/i2mv_sdxl_ldm_view_selector.json` with `mvadapter_i2mv_sdxl_beta.safetensors` when you only need specific front/back/side camera angles.
3. **Configure Low-VRAM Settings on 16 GB Consumer GPUs:** Load `madebyollin/sdxl-vae-fp16-fix` as the VAE, set `upcast_fp32` to `False` on LDM pipelines, and enable `enable_vae_slicing = True` in `Diffusers Model Makeup`.
4. **Chain Into Multi-View 3D Reconstruction & Rigging:**
   - Split the generated multi-view image batch into individual front, left, back, and right images, apply clean background removal, and connect them to **[ComfyUI-Hunyuan3DWrapper](/tools/comfyui-hunyuan3dwrapper/)** (`2mv`) or **[ComfyUI-3D-Pack](/tools/comfyui-3d-pack/)**.
   - Rig the resulting character `.glb` via **[ComfyUI-UniRig](/tools/comfyui-unirig/)** or **[Make-It-Animatable (MIA)](/tools/make-it-animatable/)** and optimize with **[glTF-Transform](/tools/gltf-transform/)**.

## Performance Budget, Trade-offs & Verification

- **VRAM Budget (~13–14 GB Minimum for SDXL):** Because ComfyUI-MVAdapter runs multi-view attention over SDXL latents simultaneously, plan for at least **13–14 GB VRAM** even with fp16 VAE and VAE slicing enabled. On 8–10 GB GPUs, use the standalone **[MV-Adapter](/tools/mv-adapter/)** SD2.1 geometry-conditioned adapters instead.
- **2D-Only Output Stage:** ComfyUI-MVAdapter produces 2D multi-view turnaround images rather than `.glb` meshes directly; pair it with a 3D reconstruction node pack to complete your character-to-3D graph.
- **Verification Checklist:**
  - Verify consistent eye height, shoulder width, belt line, and weapon/prop handedness across all generated views—horizontal alignment drift degrades downstream multi-view 3D reconstruction.
  - Check that character arms and legs stay clearly separated (A-pose/T-pose) across front and side views so downstream mesh generation does not fuse limbs together.
  - Confirm uniform neutral studio lighting across all views to prevent baked directional highlights on final 3D character textures.

## Source & Licensing

- **GitHub Repository:** https://github.com/huanngzh/ComfyUI-MVAdapter
- **Core Project & Weights:** https://github.com/huanngzh/MV-Adapter · https://huggingface.co/huanngzh/mv-adapter
- **License:** Apache-2.0 (for the ComfyUI-MVAdapter extension and MV-Adapter weights; third-party SDXL checkpoints, LoRAs, and ControlNets loaded inside your workflows remain governed by their respective licenses).
