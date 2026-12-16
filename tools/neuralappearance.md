---
title: Neural Appearance Models
tagline: Apache-2.0 Slang/SlangPy/falcor2 pipeline compressing MaterialX and MDL PBR materials into compact neural BSDFs, latent textures, and importance samplers.
kind: library
category: textures-materials
platforms:
  - universal
  - cpp
tags:
  - neural-materials
  - materialx
  - mdl
  - bsdf
  - slang
  - neural-shading
  - pbr-materials
  - apache-2
license: Apache-2.0
repo_url: https://github.com/NVlabs/neuralappearance
demo_url: ""
image_url: ""
install_cmd: git clone --recursive https://github.com/NVlabs/neuralappearance.git
author:
  github: NVlabs
  name: NVIDIA Research (NVlabs)
  url: https://github.com/NVlabs
agent_prompt: |
  Set up NVIDIA Neural Appearance Models (NVlabs/neuralappearance) to compress complex offline MaterialX or MDL materials into compact neural BSDF + latent-texture representations, or study its SIGGRAPH 2024/2026 multi-instance small-MLP training techniques.

  Repository: https://github.com/NVlabs/neuralappearance

  1. Inspect the repository README, Apache-2.0 LICENSE, and prerequisites first: Python 3.12+, Git with Git LFS enabled (for recursive SlangPy data submodule), C++ build tools (VS 2022 on Windows), and a Vulkan-capable NVIDIA GPU with Cooperative Vector (CoopVec) support + current driver.
  2. Clarify our workflow:
     - For native Slang / DX12 / Vulkan neural-shading engines (paired with RTXNS), run `neuralappearance/train.py` against our `.mtlx`/MDL hero materials using multi-instance small-decoder configs (`configs/multi_instance_training_small.json`) to train reliable compact decoders + importance samplers.
     - For Three.js/WebGPU games, treat Neural Appearance Models as an offline look-dev & research benchmark—or export tiny multi-instance-trained MLP weights + latent maps into experimental WGSL/TSL shaders, while shipping standard MaterialX-baked PBR KTX2 maps for universal browser compatibility.
  3. Ask me before creating `.venv` or running `setup.bat` / `./setup.sh` (which prepares `falcor2` and `SlangPy`), and verify training on the bundled `assets/materials/FauxLeather.mtlx` sample with `-v` visualizer inspection.
verify_note: Reviewed NVlabs/neuralappearance README (Apache-2.0; SIGGRAPH 2024 Real-Time Neural Appearance Models & SIGGRAPH 2026 Taming Optimization Variance; Slang/SlangPy/falcor2 MaterialX & MDL training pipeline).
capabilities:
  - textures-materials
  - pbr-materials
  - global-illumination
  - ray-tracing
  - reflections
  - cloth-simulation
  - character-realism
search_terms:
  - PBR textures
  - procedural materials
  - global illumination
  - photorealistic lighting
  - realistic cloth
  - garment simulation
  - neural materials
  - materialx
  - mdl
  - bsdf
technology:
  - C++
threejs_integration: reference
related:
  - kajiya
  - tinybvh
  - zetaray
  - mv-adapter
---

> Open-source project by **[NVlabs](https://github.com/NVlabs)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Film-grade **MaterialX** and **NVIDIA MDL** shaders—layered stitched leather, woven anisotropic fabrics, iridescent car paint, or multi-lobe coated stone—stack dozens of procedural nodes and layered BSDFs that are far too heavy for real-time path tracing or 60 FPS game shaders. **Neural Appearance Models** (`NVlabs/neuralappearance`, **Apache-2.0**) solves this by automatically distilling spatially varying MaterialX and MDL graphs into **compact latent feature textures paired with tiny neural networks** for BSDF evaluation, importance sampling, and auxiliary material signals—delivering offline-cinema material complexity at real-time neural-shading speeds.

Backed by both **SIGGRAPH 2024** (*Real-Time Neural Appearance Models*) and **SIGGRAPH 2026** (*Taming Optimization Variance in Compact Neural Shading Networks*), this repo is uniquely practical for Directed Games teams:
- **Permissive Apache-2.0 License:** Unlike several closed-license research repos, `NVlabs/neuralappearance` is Apache-2.0, making its Slang/SlangPy training methodology and multi-instance optimization tricks safe for commercial material pipelines.
- **Native Slang / RTXNS Integration:** Built directly on **[Slang](/tools/slang/)**, `SlangPy`, and `falcor2`, it bridges smoothly with **[NVIDIA RTX Neural Shading (RTXNS)](/tools/rtxns/)** via Vulkan Cooperative Vectors (`CoopVec`).
- **Lessons for WebGPU / Three.js Material Pipelines:** Even if you ship standard PBR textures to browsers today, the SIGGRAPH 2026 **multi-instance training** trick (`multi_instance_training_small.json`) solves a notorious problem for tiny shaders: getting ultra-small MLPs (tiny enough to run in real-time shaders—or even experimental WebGPU/TSL fragment shaders) to converge reliably without seed collapse.

## Key Capabilities & Technical Architecture

- **GPU BSDF Sampling & Neural Compression:** Generates physically based reference BSDF samples directly on the GPU from spatially varying **MaterialX (`.mtlx`)** and **MDL** definitions, then jointly optimizes 2D latent textures and compact neural decoders.
- **Evaluation + Importance Sampling + Auxiliary Signals:** Learns not just the forward BRDF/BSDF evaluation lobe, but also a matching **neural importance sampler** (vital for low-noise Monte Carlo path tracing) and optional auxiliary guide signals (albedo/normals/roughness for denoisers like **[NRD](/tools/nrd/)**).
- **Multi-Instance Compact Network Training (SIGGRAPH 2026):** Ships explicit paper configs comparing overparameterized single decoders (`single_instance_training_large.json`), fragile undersized decoders (`single_instance_training_small.json`), and **multi-instance training (`multi_instance_training_small.json`)**—demonstrating how to train tiny, fast runtime decoders consistently across random seeds.
- **Slang + SlangPy + `falcor2` Orchestration:** Uses Python (`neuralappearance/train.py`) to orchestrate GPU training, custom asset roots (`-a`), config presets (`-c`), and an interactive post-training visualizer (`-v`).

## Integration & Implementation Playbook

1. **Provision Prerequisites with Git LFS:** Ensure Python 3.12+, Git with **Git LFS** enabled (required by the recursive `SlangPy` data submodule), C++ build tools (Visual Studio 2022 on Windows), and a Vulkan-capable NVIDIA GPU supporting **Cooperative Vectors (`CoopVec`)** with current drivers.
2. **Validate Setup on the Bundled Material:** Create a `.venv`, run `setup.bat` (Windows) or `./setup.sh` (Linux) to bootstrap `falcor2` and `SlangPy`, and verify end-to-end training on `assets/materials/FauxLeather.mtlx` via `python neuralappearance/train.py -c configs/default.json -o .jobs/example -v`.
3. **Use Multi-Instance Configs for Production Tiny Decoders:** When targeting strict real-time frame budgets, start from `configs/multi_instance_training_small.json` instead of bloating decoder neuron counts—preserving small runtime MLP footprints without seed-lottery artifacts.
4. **Bridging to Native & Browser Game Engines:**
   - *Native Slang / RTXNS engines:* Export trained latent maps and quantized decoder weights straight into Cooperative Vector Slang shaders.
   - *Three.js / WebGPU games:* Use Neural Appearance Models for look-dev R&D or experimental `shader-f16` WGSL neural-material showcases; for broad mobile/desktop browser shipping, continue baking MaterialX assets into standard glTF PBR extensions (`clearcoat`, `sheen`, `anisotropy`, `iridescence`) plus KTX2 maps via **[Material Maker](/tools/material-maker/)** and **[glTF-Transform](/tools/gltf-transform/)**.

## Performance Budget, Trade-offs & Verification

- **Training Hardware Floor:** Requires a Vulkan Cooperative-Vector-capable NVIDIA GPU and local C++ toolchain (`falcor2`/`SlangPy`); training runs offline per material asset rather than inside the player's game client.
- **Seed Sensitivity in Undersized Decoders:** Tiny single-instance neural material decoders can miss grazing specular lobes or stitched micro-glints on unlucky random seeds—always use multi-instance training configs and inspect grazing/backlit angles in the `-v` visualizer.
- **Verification Checklist:**
  - Compare the neural material side by side against the reference MaterialX/MDL BSDF under point lights, grazing HDRI reflections, and animated camera orbits.
  - Verify importance-sampling PDF energy conservation (no bright firefly spikes at grazing angles) and confirm latent texture VRAM + decoder ALU cost beat evaluating the raw layered MaterialX node graph.

## Source & Licensing

- **GitHub Repository:** https://github.com/NVlabs/neuralappearance
- **Papers:** *Taming Optimization Variance in Compact Neural Shading Networks* (SIGGRAPH 2026) · *Real-Time Neural Appearance Models* (SIGGRAPH 2024)
- **License:** Apache-2.0
