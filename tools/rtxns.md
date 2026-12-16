---
title: NVIDIA RTX Neural Shading SDK (RTXNS)
tagline: C++ and Slang SDK for GPU neural shader inference and training using DirectX Cooperative Vectors and Vulkan VK_NV_cooperative_vector.
kind: library
category: shaders-vfx
platforms:
  - cpp
  - universal
tags:
  - neural-shading
  - slang
  - cooperative-vectors
  - rtx-kit
  - directx12
  - vulkan
  - ml-graphics
  - shaders
license: ""
repo_url: https://github.com/NVIDIA-RTX/RTXNS
demo_url: ""
image_url: ""
install_cmd: git clone --recursive https://github.com/NVIDIA-RTX/RTXNS.git
author:
  github: NVIDIA-RTX
  name: NVIDIA RTX
  url: https://github.com/NVIDIA-RTX
agent_prompt: |
  Evaluate NVIDIA RTX Neural Shading SDK (NVIDIA-RTX/RTXNS) for this project—either for native DX12/Vulkan neural shader integration or as a Slang/WGSL architectural reference for neural shading.

  Repository: https://github.com/NVIDIA-RTX/RTXNS

  1. Inspect the repository README, docs/QuickStart.md, and upstream NVIDIA SDK LICENSE files first—do not assume a permissive open-source license before commercial shipping.
  2. Determine whether our target is a native C++ DX12/Vulkan renderer (requiring Slang 2026.20+, DirectX Preview Agility SDK / DXC, or Vulkan SDK with VK_NV_cooperative_vector and RTX 20-series+ drivers) or a browser/Three.js WebGPU project (where RTXNS serves as an offline Slang/SlangPy prototype and architectural reference for small-MLP shader porting to WGSL/TSL).
  3. Ask me before installing CMake, Ninja, Vulkan SDK, Agility SDK, or Python SlangPy dependencies, and before modifying existing shader build pipelines.
  4. Verify by compiling a clean CMake preset (clearing bin/<platform>/<configuration>/shaders after Slang/DXC updates) or documenting the exact MLP weight layout, quantization, and Slang-to-WebGPU parity constraints.
verify_note: Reviewed NVIDIA-RTX/RTXNS README (Slang 2026.20+, DX12 Cooperative Vectors & Vulkan VK_NV_cooperative_vector, SlangPy workflows); upstream NVIDIA SDK license applies.
capabilities:
  - shader-vfx
  - lighting-post-processing
  - weather-precipitation
  - wind-simulation
  - destruction-fracture
  - environmental-interaction
search_terms:
  - real-time shaders
  - visual effects
  - realistic weather
  - dynamic weather
  - destructible environments
  - real-time fracture
  - neural shading
  - slang
  - cooperative vectors
  - rtx kit
technology:
  - C++
  - JavaScript
  - Python
  - Vulkan
  - DirectX 12
threejs_integration: reference
related:
  - gsplat
  - lygia
  - three-quarks
  - threejs-conference
---

> Open-source project by **[NVIDIA-RTX](https://github.com/NVIDIA-RTX)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

**NVIDIA RTX Neural Shading SDK (RTXNS)**—also referred to as RTX Neural Shaders—is NVIDIA's official starting point for embedding real-time machine learning inference and training directly inside graphics shaders on Windows and Linux. Instead of bouncing buffers out to an external PyTorch/CUDA runtime, RTXNS executes small neural networks inline inside graphics and compute pipelines via **[Slang](/tools/slang/)** and hardware-accelerated **Cooperative Vectors** (`CoopVec`) on DirectX 12 and Vulkan.

For Directed Games teams, it is essential to separate **native execution** from **browser/WebGPU applicability**:
- **Native C++ (DX12 / Vulkan) engines:** Integrate RTXNS directly to compress complex procedural shaders, BRDFs, or neural textures into compact MLPs accelerated by Tensor Cores across x64 and Arm64 Windows/Linux targets.
- **Three.js / WebGPU developers:** RTXNS is not a drop-in JavaScript library—WebGPU does not yet ship hardware Cooperative Vectors universally—but its **SlangPy** training samples and compact MLP architectures are an invaluable blueprint. You can prototype a neural material or lookup approximation in SlangPy, inspect quantized weight layouts, and either bake results offline or port tiny fixed-width MLPs into WGSL/TSL compute or fragment shaders.

## Key Capabilities & Technical Architecture

- **Hardware-Accelerated Shader Inference (`CoopVec`):** Uses Slang's `CoopVec` operators targeting either the **DirectX Preview Agility SDK** (DXC) on Windows or Vulkan's **`VK_NV_cooperative_vector`** extension on Windows and Linux (NVIDIA RTX 20-series and newer).
- **Progressive Sample Ladder:** Walks engineers step-by-step from minimal neural inference inside a shader up to training neural networks that represent full procedural shaders or material textures, paired with reusable helper libraries for custom network topologies.
- **SlangPy Rapid Prototyping:** Bridges Python-based ML iteration with production shader code—letting researchers train and differentiate Slang shader modules via Slang's autodiff (`IDifferentiablePtrType`) and move the exact network definition straight into C++/Slang runtime inference.
- **Cross-Platform CMake + Donut Build System:** Ships `CMakePresets.json` Ninja presets for Debug/Release on Windows (x64 & Windows on Arm64) and Linux, automatically fetching architecture-matched Slang, DXC, NVAPI, and Agility SDK packages while detecting `VULKAN_SDK` cleanly.

## Integration & Implementation Playbook

1. **Confirm Toolchain & Driver Floor:** Native builds require CMake 3.24+, Slang `2026.20` or newer (earlier Slang versions fail to compile `CoopVec.mul` derivatives for DirectX), Visual Studio 2022+ on Windows or Ninja on Linux, NVIDIA R615+ drivers for DirectX Preview Cooperative Vectors, or R570+ drivers with Vulkan SDK 1.3.296.0+ for Vulkan.
2. **Start with SlangPy Before Engine Wiring:** Use the bundled SlangPy samples to validate network capacity, activation functions, and FP16/INT8 precision loss on your target shader or texture before wiring descriptor tables into a custom DX12/Vulkan render graph.
3. **Wire Native Inference Passes:** Include the RTXNS Slang headers and helper modules in your engine's shader compiler pipeline, bind trained weight buffers as read-only structured/byte-address buffers, and keep hidden layer widths aligned to hardware cooperative vector matrix tiles.
4. **Adapt Patterns for WebGPU / Three.js:** If targeting browsers, treat RTXNS as a reference design—use tiny 2–3 hidden-layer MLPs (16–32 neurons) unrolled in WGSL/TSL with `f16` (`shader-f16`) storage buffers, or bake complex neural outputs into standard KTX2 textures for zero shader-ALU overhead.

## Performance Budget, Trade-offs & Verification

- **Hardware & API Lock-In:** Vulkan execution explicitly requires `VK_NV_cooperative_vector` (RTX 20XX+), and DirectX requires preview Agility SDK + R615+ drivers. Always maintain an analytical shader or texture fallback for non-CoopVec GPUs and browser targets.
- **Shader Compiler Cache Hygiene:** Upstream notes that `ShaderMake` does not track compiler versions—whenever upgrading Slang or DXC, delete `bin/<platform>/<configuration>/shaders` (or run a clean build) to prevent stale bytecode mismatches. Also watch Slang `2026.20` autodiff caveats around `[BackwardDerivative]` combined with `[Differentiable]` on interface implementations.
- **Verification Checklist:**
  - Verify CMake configures both DX12 and Vulkan (or intentionally disables Vulkan with `-DDONUT_WITH_VULKAN=OFF`) without cache artifacts from prior versions.
  - Profile frame time and VGPR pressure of the neural shader pass against the analytical baseline at target resolution (e.g., 1440p/4K) and confirm visual PSNR/FLICP parity.

## Source & Licensing

- **GitHub Repository:** https://github.com/NVIDIA-RTX/RTXNS
- **License:** Custom NVIDIA SDK / Source Code License (not a standard SPDX license). Carefully review the upstream `LICENSE` file in `NVIDIA-RTX/RTXNS` and any third-party/Donut notices before redistributing binaries or shipping commercially.
