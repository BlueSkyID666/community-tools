---
title: NVIDIA Warp
tagline: Apache-2.0 Python framework JIT-compiling differentiable GPU/CPU simulation kernels for physics, particles, geometry processing, and neural control.
kind: library
category: gameplay-physics
platforms:
  - universal
tags:
  - gpu-physics
  - differentiable-physics
  - simulation
  - cuda
  - python
  - geometry-processing
  - apache-2
  - nvidia-warp
license: Apache-2.0
repo_url: https://github.com/NVIDIA/warp
demo_url: https://nvidia.github.io/warp/stable/
image_url: https://raw.githubusercontent.com/NVIDIA/warp/main/docs/img/header.jpg
install_cmd: pip install warp-lang
author:
  github: NVIDIA
  name: NVIDIA
  url: https://github.com/NVIDIA
agent_prompt: |
  Use NVIDIA Warp (NVIDIA/warp / `warp-lang`) as an offline Python GPU simulation, procedural geometry/destruction baking, or differentiable physics training framework alongside this game project.

  Repository: https://github.com/NVIDIA/warp
  Docs: https://nvidia.github.io/warp/stable/

  1. Inspect the README, Apache-2.0 LICENSE, and Python/CUDA driver prerequisites (Python 3.11+, PyPI wheels target CUDA 13.4 / R580+ driver on Turing `sm_75`+ GPUs; use `+cu12` GitHub Release wheels for CUDA 12, or CPU execution on macOS/non-NVIDIA machines).
  2. Scope Warp appropriately for our target platform: Warp is a Python JIT kernel compiler for offline/server/robotics simulation—NOT a browser runtime. For Three.js/WebGPU or indie games, use Warp to author fast procedural terrain/fluid/cloth/destruction bakes, generate vertex-animation textures (VATs), compute SDF/BVH geometry queries, or train RL/neural locomotion controllers (coupled with PyTorch/JAX) before exporting lightweight assets/policies to our runtime physics engine (Rapier, Jolt, or PhysX).
  3. Ask me before installing `warp-lang` or `warp-lang[examples]` into a virtual environment.
  4. Verify installation with a minimal `@wp.kernel` launch + `wp.Tape()` gradient check on CPU or CUDA and confirm deterministic array outputs before scaling up simulations.
verify_note: Reviewed NVIDIA/warp README (Apache-2.0; Python 3.11+, `warp-lang` PyPI wheels, JIT-compiled differentiable GPU/CPU kernels, PyTorch/JAX interop, foundation for Newton Physics).
capabilities:
  - gameplay-physics
  - environmental-interaction
  - procedural-terrain
  - hydraulic-erosion
  - cloth-simulation
  - character-realism
  - destruction-fracture
search_terms:
  - game physics
  - gameplay systems
  - procedural terrain
  - erosion landscape
  - realistic cloth
  - garment simulation
  - destructible environments
  - real-time fracture
  - gpu physics
  - differentiable physics
technology:
  - Python
threejs_integration: adaptation
related:
  - bitecs
  - ecctrl
  - joltphysics-js
  - libtcod
---

> Open-source project by **[NVIDIA](https://github.com/NVIDIA)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Writing custom CUDA C++ kernels for cloth, destruction, erosion, signed distance fields, or million-particle simulations is slow and error-prone—yet pure Python is orders of magnitude too slow for interactive iteration. **NVIDIA Warp** (`warp-lang`, Apache-2.0) bridges the gap by **JIT-compiling standard typed Python functions (`@wp.kernel`) into blazing-fast native CUDA GPU and multi-threaded CPU kernels**—complete with automatic reverse-mode differentiation (`wp.Tape`) and zero-copy interop with PyTorch, JAX, and OpenUSD.

Warp is also the core compute substrate powering **[Newton Physics](/tools/newton/)**. For Directed Games developers across web and native engines:
- **Offline Simulation & Vertex Animation Texture (VAT) Baking:** Simulate 1M+ particles, granular sand, hydraulic erosion, destructible masonry, or soft-body cloth in seconds on your local GPU, then bake the motion into lightweight **Vertex Animation Textures**, **Alembic/glTF morph caches**, or **heightmaps** that play back at 60 FPS inside Three.js/WebGPU, Godot, Unity, or Unreal.
- **Differentiable Physics & AI NPC Control:** Backpropagate physics gradients straight into PyTorch or JAX policies to train physically grounded character locomotion, ragdoll recovery, or inverse-kinematics trajectories—then distill small ONNX/MLP controllers into your game.
- **Rapid Prototyping for WebGPU Compute Shaders:** Because Warp kernels follow explicit data-parallel SIMT indexing (`i = wp.tid()`, `wp.vec3`, spatial hash grids, triangle mesh BVH queries), prototyping an algorithm in Warp first gives you a clean, verified blueprint to translate into WGSL compute shaders later.

## Key Capabilities & Technical Architecture

- **Python-to-CUDA/CPU JIT Kernel Compiler:** Decorate typed Python functions with `@wp.kernel` or `@wp.func` and launch across millions of threads (`wp.launch`) with native vector/matrix/quaternion math (`wp.vec3`, `wp.mat33`, `wp.quat`) and zero Python interpreter overhead at runtime.
- **Built-In Spatial & Geometry Primitives:** Ships first-class GPU data structures essential for games—**triangle mesh BVHs (`wp.Mesh`)** for closest-point and raycast queries, **sparse NanoVDB volumes (`wp.Volume`)** for SDFs/fluids, and **spatial hash grids (`wp.HashGrid`)** for particle neighbor searches.
- **End-to-End Differentiability & ML Interop:** Record kernel launches on `wp.Tape()` to compute exact analytical gradients through collisions and dynamics, sharing GPU memory zero-copy with PyTorch (`wp.from_torch` / `wp.to_torch`) and JAX.
- **Broad Platform Wheels:** Publishes `warp-lang` on PyPI for Linux (x86-64, AArch64), Windows (x86-64 and experimental Arm64), and macOS Apple Silicon (CPU backend), with `+cu12` wheels available on GitHub Releases for CUDA 12 hosts.

## Integration & Implementation Playbook

1. **Install the Right Wheel for Your Driver:** Run `pip install warp-lang` (Python 3.11+; PyPI Linux/Windows wheels target CUDA 13.4 with NVIDIA R580+ drivers and Turing `sm_75`+ GPUs—grab `+cu12` wheels from GitHub Releases if running CUDA 12, or run seamlessly on CPU on macOS/CI). Add `[examples]` for OpenUSD and sample demos.
2. **Keep Warp Strictly Offline / Tool-Side for Games:** Use Warp inside your asset-pipeline CLI or ML training loop—never as a runtime dependency inside a browser or console client. For live in-game rigid-body physics, pair Warp bakes with **[Rapier](/tools/rapier/)** (Three.js/WebGPU/Rust) or **[Jolt Physics](/tools/joltphysics/)** (C++/Godot).
3. **Bake GPU Physics to Game-Friendly Formats:** Run a Warp cloth, fluid, or fracture kernel over 120–300 frames, pack vertex displacement/normal deltas into a 16-bit PNG/EXR/KTX2 Vertex Animation Texture (or sampled glTF keyframe tracks), and play it back with a 20-line TSL/WGSL vertex shader in Three.js.
4. **Combine with Newton for Multi-Solver Scenes:** If you need full articulated robots, rigid-body contact solvers, MPM snow/sand, or coupled cloth-rigid physics instead of hand-rolled kernels, step directly up to **[Newton Physics](/tools/newton/)** built on Warp.

## Performance Budget, Trade-offs & Verification

- **First-Launch JIT Warmup:** Warp compiles each `@wp.kernel` to PTX/C++ on first use and caches binaries on disk; expect a 1–5 second cold compile on first run followed by sub-millisecond GPU kernel launches.
- **No Metal GPU Backend on macOS:** macOS Apple Silicon wheels execute on CPU threads (still vectorized and handy for development/tests), while full GPU throughput requires an NVIDIA CUDA GPU (`sm_75`+).
- **Verification Checklist:**
  - Verify `wp.is_cuda_available()` (or intentionally test CPU fallback) and check finite-difference vs. `wp.Tape()` adjoint gradients when authoring custom differentiable physics losses.
  - Validate baked VAT/mesh outputs for NaN explosions, scale units (meters, Y-up), and bounding-box extents before importing into your game engine.

## Source & Licensing

- **GitHub Repository:** https://github.com/NVIDIA/warp
- **Documentation:** https://nvidia.github.io/warp/stable/
- **License:** Apache-2.0
