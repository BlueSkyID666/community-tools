---
title: tiny-cuda-nn
tagline: Ultra-fast C++/CUDA neural network library powering multiresolution hash encodings, fully fused Tensor-Core MLPs, and v2.0 JIT fusion for neural graphics.
kind: library
category: shaders-vfx
platforms:
  - cpp
  - universal
tags:
  - neural-rendering
  - cuda
  - hash-grid
  - fully-fused-mlp
  - nerf
  - pytorch
  - neural-shading
  - cpp
license: ""
repo_url: https://github.com/NVlabs/tiny-cuda-nn
demo_url: ""
image_url: https://raw.githubusercontent.com/NVlabs/tiny-cuda-nn/master/data/readme/fully-fused-vs-tensorflow.png
install_cmd: git clone --recursive https://github.com/NVlabs/tiny-cuda-nn.git
author:
  github: NVlabs
  name: NVIDIA Research (NVlabs)
  url: https://github.com/NVlabs
agent_prompt: |
  Evaluate tiny-cuda-nn (NVlabs/tiny-cuda-nn) for high-speed CUDA/PyTorch training of neural graphics primitives (hash grids, neural SDFs, neural textures, radiance fields) or as a reference for compact MLP architectures.

  Repository: https://github.com/NVlabs/tiny-cuda-nn

  1. Inspect the repository README and upstream LICENSE file first—confirm licensing terms before shipping compiled binaries or trained pipelines commercially.
  2. Decide our integration boundary: tiny-cuda-nn is a native C++/CUDA library (with PyTorch bindings in `bindings/torch`) for offline/local-GPU training and native CUDA inference—it does NOT run in the browser. For Three.js/WebGPU games, use tiny-cuda-nn offline to train neural SDFs, neural heightfields, or compact MLP texture/material decoders, then export meshes, textures, or quantized tiny-MLP weights for WGSL/TSL inference.
  3. Ask me before compiling CUDA extensions or installing PyTorch/CUDA toolchains. Note batch sizes must be multiples of `tcnn::BATCH_SIZE_GRANULARITY`, and benchmark v2.0 `set_jit_fusion(true)` separately for training vs. inference (especially on RTX 30-series or models >128 neurons / >20M hash params).
  4. Verify installation and throughput using the bundled `benchmarks/bench_ours.cu` or a minimal PyTorch `tcnn.NetworkWithInputEncoding` forward/backward test.
verify_note: Reviewed NVlabs/tiny-cuda-nn README (FullyFusedMLP, HashGrid multiresolution hash encoding, v2.0 automatic JIT fusion 1.5x-2.5x speedup, C++/CUDA + PyTorch bindings); check upstream LICENSE file.
capabilities:
  - shader-vfx
  - lighting-post-processing
  - weather-precipitation
  - wind-simulation
  - procedural-terrain
  - hydraulic-erosion
  - foliage-vegetation
  - gaussian-splatting
search_terms:
  - real-time shaders
  - visual effects
  - realistic weather
  - dynamic weather
  - procedural terrain
  - erosion landscape
  - realistic vegetation
  - procedural foliage
  - photorealistic 3D scenes
  - Gaussian splatting
technology:
  - C++
  - Python
threejs_integration: reference
related:
  - lygia
  - libtcod
  - godot-voxel
  - mapgen4
---

> Open-source project by **[NVlabs](https://github.com/NVlabs)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Standard deep-learning frameworks like PyTorch or TensorFlow incur massive memory-bandwidth and kernel-launch overhead when running the tiny, wide-batch MLPs (2–4 hidden layers, 32–128 neurons) used in real-time neural graphics. **tiny-cuda-nn** eliminates that bottleneck by fusing the entire MLP forward and backward pass into a single CUDA kernel (**FullyFusedMLP**) kept inside GPU shared memory and Tensor Cores, paired with the groundbreaking **Multiresolution Hash Encoding (`HashGrid`)** that powers **[Instant NGP](/tools/instant-ngp/)**, neural radiance caches, and neural signed distance fields.

How Directed Games teams use tiny-cuda-nn in practice:
- **Offline Neural Asset & Material Training:** Train neural SDFs, implicit terrain/foliage fields, neural BRDFs, or radiance fields up to **10× faster** than vanilla PyTorch—either via the clean C++/CUDA API or `bindings/torch` inside Python pipelines.
- **Native CUDA / C++ Engines:** Embed tiny-cuda-nn directly for real-time online neural radiance caching (the original SIGGRAPH 2021 paper behind `FullyFusedMLP`) or high-throughput neural inference.
- **Three.js / WebGPU Developers:** tiny-cuda-nn is strictly CUDA-only, so it never ships to browsers. Instead, use it as your fast offline training engine—then either bake learned fields into glTF meshes / KTX2 maps, or export tiny 2-layer 32–64-neuron FP16 MLP weights plus compact hash-table textures to run custom WGSL fragment/compute decoders in WebGPU.

## Key Capabilities & Technical Architecture

- **Fully Fused MLPs (`FullyFusedMLP`):** Executes multi-layer perceptrons (up to 128 neurons wide) in a single fused Tensor-Core kernel without round-tripping intermediate activations to global VRAM—delivering order-of-magnitude speedups over unfused PyTorch/TF layers.
- **Multiresolution Hash Encoding (`HashGrid`):** Maps 2D/3D spatial coordinates across configurable resolution levels (`n_levels`, `n_features_per_level`, `log2_hashmap_size`, `per_level_scale`) into compact trainable feature tables, giving tiny 2-layer MLPs extraordinary high-frequency detail with constant O(1) lookup time.
- **Automatic JIT Fusion (v2.0+):** Enabling `model->set_jit_fusion(tcnn::supports_jit_fusion())` fuses encodings and networks at runtime for an additional **1.5×–2.5× speedup** on modern RTX GPUs, automatically falling back to the 1.x path if JIT compilation encounters an error.
- **Self-Contained JSON-Configured C++ & PyTorch API:** Define loss (`L2`, `RelativeL2`, etc.), optimizer (`Adam`, `Shampoo`, etc.), input encoding (`HashGrid`, `OneBlob`, `SphericalHarmonics`, `Frequency`), and network topology via a single `nlohmann::json` config—identical across C++ and Python bindings.

## Integration & Implementation Playbook

1. **Choose C++ Native vs. PyTorch Bindings:** For asset pipelines, inverse rendering, or pairing with **[Nvdiffrast](/tools/nvdiffrast/)** and **[gsplat](/tools/gsplat/)**, install the PyTorch extension (`bindings/torch`). For real-time C++ engines or custom CUDA renderers, link the CMake static library directly (`#include <tiny-cuda-nn/common.h>`).
2. **Respect Hardware Alignment Rules:** Ensure training and inference `batch_size` is always a multiple of `tcnn::BATCH_SIZE_GRANULARITY` (128), and keep `n_neurons` at Tensor-Core-friendly widths (16, 32, 64, or 128) so `FullyFusedMLP` stays active instead of falling back to `CutlassMLP`.
3. **Benchmark JIT Fusion Carefully:** Enable v2.0 `jit_fusion` by default on RTX 40/50-series GPUs, but test training and inference independently if your hash grid exceeds ~20M parameters, layers exceed 128 neurons, or you train on RTX 30-series or older hardware.
4. **Exporting to Game Engines & WebGPU:** Once trained, dump the raw `float16` weight matrices and hash tables—or march cubes / bake UV atlases directly from `network->inference(...)`—and pass resulting geometry through **[Hullyeah](/tools/hullyeah/)** and **[glTF-Transform](/tools/gltf-transform/)**.

## Performance Budget, Trade-offs & Verification

- **NVIDIA CUDA Requirement:** Requires an NVIDIA GPU with CUDA toolkit and compatible C++ compiler; `FullyFusedMLP` relies on Tensor Cores (Volta/Turing+ architecture, with peak performance on Ampere/Ada/Blackwell).
- **Network Width Ceiling:** `FullyFusedMLP` is engineered specifically for compact neural graphics networks (≤128 neurons wide). Larger MLPs automatically switch to `CutlassMLP`, which is still fast but loses the shared-memory fusion advantage.
- **Verification Checklist:**
  - Verify `tcnn::supports_jit_fusion()` and benchmark steps/sec with and without JIT fusion on your exact GPU and `HashGrid` size.
  - Check exported FP16 weights for NaN/Inf overflow after training (especially under aggressive learning rates or `RelativeL2` loss) before loading them into a game shader.

## Source & Licensing

- **GitHub Repository:** https://github.com/NVlabs/tiny-cuda-nn
- **Papers:** *Real-Time Neural Radiance Caching for Path Tracing* (SIGGRAPH 2021) · *Instant Neural Graphics Primitives* (SIGGRAPH 2022)
- **License:** Review the upstream `LICENSE.txt` file in `NVlabs/tiny-cuda-nn` (and bundled submodules such as CUTLASS / fmt / json) before commercial shipping or redistribution.
