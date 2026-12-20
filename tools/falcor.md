---
title: NVIDIA Falcor
tagline: Modular C++ and Python real-time rendering framework for DX12 and Vulkan featuring render graphs, unbiased path tracing, ReSTIR PT, RTXDI, and NRD.
kind: tool
category: rendering-lighting
platforms:
  - cpp
  - universal
tags:
  - rendering-framework
  - path-tracing
  - render-graph
  - directx12
  - vulkan
  - slang
  - restir
  - research
license: ""
repo_url: https://github.com/NVIDIAGameWorks/Falcor
demo_url: https://developer.nvidia.com/falcor
image_url: https://raw.githubusercontent.com/NVIDIAGameWorks/Falcor/master/docs/usage/images/example-scene.png
install_cmd: git clone https://github.com/NVIDIAGameWorks/Falcor.git
author:
  github: NVIDIAGameWorks
  name: NVIDIA GameWorks
  url: https://github.com/NVIDIAGameWorks
agent_prompt: |
  Use NVIDIA Falcor (NVIDIAGameWorks/Falcor) as a real-time rendering R&D testbed, ground-truth path tracer, or render-graph prototyping framework alongside this project.

  Repository: https://github.com/NVIDIAGameWorks/Falcor
  Docs: https://developer.nvidia.com/falcor

  1. Inspect the repository README, docs/development/cmake.md, and upstream LICENSE file first—confirm licensing terms before incorporating any Falcor source code into commercial products.
  2. Clarify our workflow role: Falcor is a heavyweight C++/DX12/Vulkan/Python research framework (not a lightweight game engine or browser runtime). Use it to prototype new Slang shaders, validate ReSTIR PT Enhanced / NRD / RTXDI passes, or generate unbiased offline reference renders and training data for WebGPU/Three.js look-dev parity.
  3. Ask me before running `setup_vs2022.bat` / `setup.bat` / `setup.sh`, installing system packages (`xorg-dev`, `libgtk-3-dev` on Linux), or configuring CUDA/OptiX dependencies. Note: on Windows, never launch VS Code from Git Bash due to PATH conflicts with CMake.
  4. Verify using `cmake --list-presets` (`windows-vs2022`, `windows-ninja-msvc`, `linux-clang`, or `linux-gcc`) and run a minimal Python render-graph script to confirm headless/interactive path-traced output.
verify_note: Reviewed NVIDIAGameWorks/Falcor README (DX12 & Vulkan, Slang shaders, Python render graphs, ReSTIR PT Enhanced, RTXDI/NRD/DLSS integration); verify upstream BSD/NVIDIA license files.
capabilities:
  - lighting-post-processing
  - global-illumination
  - ray-tracing
  - reflections
  - procedural-cities
  - living-cities
search_terms:
  - photorealistic lighting
  - real-time rendering
  - global illumination
  - procedural cities
  - urban environments
  - rendering framework
  - path tracing
  - render graph
  - directx12
  - vulkan
technology:
  - C++
  - Python
  - Vulkan
  - DirectX 12
threejs_integration: ready
related:
  - kajiya
  - rtxpt
  - wickedengine
  - zetaray
---

> Open-source project by **[NVIDIAGameWorks](https://github.com/NVIDIAGameWorks)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Before an algorithm lands in Unreal Engine, Unity, or a custom WebGPU renderer, it is very often invented and benchmarked inside **NVIDIA Falcor**. Falcor is NVIDIA's flagship C++ and Python real-time rendering research framework for **DirectX 12 and Vulkan**, built around a composable **Render Graph** architecture, **[Slang](/tools/slang/)** shader compilation, scene loading, and production-quality implementations of unbiased path tracing, **ReSTIR PT Enhanced**, **RTXDI**, **NRD**, and **DLSS**.

Why Falcor matters to Directed Games studios—including browser and indie teams:
- **Ground-Truth Reference Oracle:** Load your game's scenes and materials into Falcor's unbiased path tracer to generate exact physical reference images—giving your Three.js/WebGPU, Godot, or custom C++ renderer an objective visual target to measure energy conservation, roughness matching, and lighting parity against.
- **Fast Graphics R&D Lab:** Instead of spending weeks writing DX12/Vulkan boilerplate, descriptor heaps, and BVH builders, compose passes in Python scripts (`RenderGraph`), iterate on Slang shaders live, and port only the proven, pared-down algorithm into your shipping engine (just as NVIDIA ported Falcor's path tracer into **[RTXPT](/tools/rtxpt/)**).
- **Neural Dataset Generation:** Combine Falcor's Python scripting and optional CUDA/OptiX interop to render synthetic G-buffers, BSDF training sets, and radiance ground truth for neural shaders and material models (its successor `falcor2` powers **[Neural Appearance Models](/tools/neuralappearance/)**).

## Key Capabilities & Technical Architecture

- **Composable Render Graph System:** Assemble modular rendering pipelines (G-buffer, path tracer, ReSTIR PT Enhanced, RTXDI, NRD denoiser, TAA, tone mapper) dynamically via Python scripts or visual graph editing without recompiling C++ boilerplate.
- **DX12 & Vulkan Ray Tracing Abstraction:** Abstracts shader compilation (Slang), ray-tracing acceleration structures, scene animation, and resource state transitions cleanly across Windows (VS 2022 / Ninja) and experimental Linux (Ubuntu 22.04+ Clang/GCC) targets.
- **Reference Unbiased Path Tracer & Variance Reduction:** Ships a mathematically clean unbiased path tracer alongside advanced real-time variance reduction (ReSTIR PT Enhanced), letting you toggle between biased real-time techniques and exact ground truth on the same frame.
- **Python Automation & CUDA/OptiX Interop:** Script camera trajectories, batch sweeps, frame dumps, and error metrics (MSE/FLIP/PSNR) from Python—ideal for automated visual regression testing and ML training data pipelines.

## Integration & Implementation Playbook

1. **Choose the Right CMake Preset:** After cloning, run `setup_vs2022.bat` (Visual Studio), `setup.bat` (VS Code + Ninja), or `setup.sh` on Linux (after installing `xorg-dev libgtk-3-dev`). Inspect presets via `cmake --list-presets` (`windows-vs2022`, `windows-ninja-msvc`, `linux-clang`, `linux-gcc`). On Windows, avoid launching VS Code from Git Bash—its modified `PATH` breaks CMake configuration.
2. **Author Custom Passes as Standalone Render Graph Nodes:** Implement new lighting, post-processing, or neural-shader experiments as isolated `RenderPass` plugins wired via Python scripts so your experiments stay cleanly decoupled from Falcor core upgrades.
3. **Build a Dual-Renderer Look-Dev Pipeline for WebGPU / Three.js:** Keep Falcor strictly as an offline R&D and ground-truth validation tool—export shared glTF scenes, render unbiased PNG/EXR references via Falcor Python scripts, and diff them against your browser renderer's output.

## Performance Budget, Trade-offs & Verification

- **Research Framework, Not a Shipping Game Engine:** Falcor intentionally prioritizes rapid iteration, clean abstractions, and reference clarity over tiny binary size, multi-platform console shipping, or browser execution. Do not attempt to embed Falcor directly as a player-facing game runtime.
- **Hardware & OS Prerequisites:** Requires a DXR/Vulkan Ray Tracing GPU (Titan V / GeForce RTX+), NVIDIA driver 535+, Windows 10 20H2+ / VS 2022 (primary platform) or Ubuntu 22.04+ (experimental Linux support).
- **Verification Checklist:**
  - Verify `cmake --preset <preset>` configures and builds `Mogwai` (Falcor's host app) cleanly with zero missing SDK dependencies.
  - Run a scripted headless render pass comparing your custom shader or real-time technique against Falcor's unbiased `PathTracer` pass to confirm energy conservation and visual convergence.

## Source & Licensing

- **GitHub Repository:** https://github.com/NVIDIAGameWorks/Falcor
- **Developer Portal & Docs:** https://developer.nvidia.com/falcor
- **License:** Review the upstream `LICENSE` file in `NVIDIAGameWorks/Falcor` (and third-party submodule licenses for DLSS, RTXDI, NRD, OptiX) carefully before incorporating code or binaries into commercial products.
