---
title: Newton Physics
tagline: Linux Foundation Apache-2.0 GPU-accelerated multi-solver physics engine on NVIDIA Warp uniting MuJoCo Warp, Kamino, Steel, VBD, implicit MPM, and Style3D cloth.
kind: library
category: gameplay-physics
platforms:
  - universal
tags:
  - physics-engine
  - gpu-physics
  - nvidia-warp
  - differentiable-physics
  - mujoco
  - cloth-simulation
  - mpm
  - apache-2
license: Apache-2.0
repo_url: https://github.com/newton-physics/newton
demo_url: https://newton-physics.github.io/newton/stable/
image_url: https://raw.githubusercontent.com/newton-physics/newton/main/docs/images/examples/example_basic_conveyor.jpg
install_cmd: git clone https://github.com/newton-physics/newton.git && cd newton && pip install -e .
author:
  github: newton-physics
  name: Newton Physics
  url: https://github.com/newton-physics
agent_prompt: |
  Set up Newton Physics (newton-physics/newton) for GPU-accelerated multi-physics simulation, articulated character/robot RL training, or coupled cloth/soft-body/granular offline baking built on NVIDIA Warp.

  Repository: https://github.com/newton-physics/newton
  Docs: https://newton-physics.github.io/newton/stable/

  1. Inspect the repository README, Apache-2.0 LICENSE.md (and `newton/licenses` for third-party solver notices), and NVIDIA Warp / CUDA prerequisites first.
  2. Clarify our use case and pick the matching solver in `newton.solvers` over the shared `Model`/`State` scene graph:
     - **MuJoCo (`SolverMuJoCo`)** for articulated characters/robots in generalized coordinates (MJCF/URDF, GPU via MuJoCo Warp or CPU fallback).
     - **Kamino** (Disney Research) or **Steel** (Skild AI) for constrained rigid mechanisms with hard frictional contacts.
     - **VBD / XPBD / Implicit MPM / Style3D Cloth / Featherstone** for coupled cables, sand/snow/granular media, soft bodies, and garments.
  3. Note that Newton is a Python/Warp GPU simulation engine for offline baking, RL policy training, and research—NOT a browser runtime. For live Three.js/WebGPU gameplay physics, use Rapier or Jolt while exporting Newton-trained locomotion policies or baked cloth/granular caches.
  4. Ask me before installing `newton` / `warp-lang` dependencies, and verify with a minimal OpenUSD/URDF/MJCF rollout checking energy stability, contact penetration, and throughput.
verify_note: Reviewed newton-physics/newton README (Linux Foundation Apache-2.0; initiated by Disney Research, Google DeepMind, and NVIDIA; multi-solver GPU physics on NVIDIA Warp).
capabilities:
  - gameplay-physics
  - environmental-interaction
  - weather-precipitation
  - wind-simulation
  - cloth-simulation
  - character-realism
  - skeletal-rigging
search_terms:
  - game physics
  - gameplay systems
  - realistic weather
  - dynamic weather
  - realistic cloth
  - garment simulation
  - realistic characters
  - 3D avatars
  - physics engine
  - gpu physics
threejs_integration: adaptation
related:
  - ecctrl
  - joltphysics-js
  - limboai
  - pages
---

> Open-source project by **[newton-physics](https://github.com/newton-physics)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Physics engines normally force a painful silo: use one engine for articulated characters/robots, a completely different tool for cloth, and a third research codebase for granular sand or soft bodies—making coupled interactions nearly impossible. **Newton Physics**—a **Linux Foundation** open-source project initiated by **Disney Research, Google DeepMind, and NVIDIA** and built on **[NVIDIA Warp](/tools/warp/)**—unifies best-in-class GPU physics solvers behind a **single shared `Model` / `State` / `SolverBase` scene description**. You can swap solvers on the exact same OpenUSD/URDF/MJCF scene or couple them together (for example, a MuJoCo articulated character handling a VBD cable or rigid crates tumbling into implicit MPM sand).

How Directed Games studios and AI-native game developers leverage Newton:
- **Neural Character Locomotion & Physically-Driven Animation:** Run thousands of parallel GPU rollouts with `SolverMuJoCo` (MuJoCo Warp) or `Kamino` to train reinforcement-learning locomotion, climbing, sword-fighting, or ragdoll-recovery policies—then export lightweight neural weights or retargeted animations into Three.js, Godot, Unity, or Unreal.
- **High-Fidelity Coupled Asset Bakes:** Simulate realistic Style3D garment drapes, VBD ropes/chains, and implicit MPM snow/mud/debris interacting with animated character skeletons, baking the results into clean glTF animation caches or Vertex Animation Textures for browser/desktop playback.
- **Clear Runtime Boundary:** Newton is an offline/server Python + Warp GPU simulator (not a JavaScript browser library). Keep **[Rapier](/tools/rapier/)** or **[Jolt Physics](/tools/joltphysics/)** handling live client-side collisions while Newton powers offline pre-simulation and AI physics training.

## Key Capabilities & Technical Architecture

- **Unified Multi-Solver Architecture (`newton.solvers`):**
  - **MuJoCo (`SolverMuJoCo`):** Generalized-coordinate articulated bodies via GPU MuJoCo Warp (with CPU MuJoCo C fallback).
  - **Kamino (Disney Research):** Maximal-coordinate constrained mechanisms with kinematic loops and crisp frictional impacts.
  - **Steel (Skild AI) & Featherstone:** Articulated rigid-body dynamics tuned for robotics and active ragdolls.
  - **VBD, XPBD, Implicit MPM & Style3D Cloth:** Vertex Block Descent cables/deformables, granular/continuum MPM materials (sand, snow, mud), and production-grade cloth simulation—all able to couple inside one scene.
- **Modular Simulation Toolbox:** Provides standardized GPU collision pipelines, OpenUSD / MJCF / URDF importers, inverse kinematics, sensors, actuators, controllers, and interactive viewers—every component replaceable or extensible via clean Python/Warp interfaces.
- **GPU-Native & Differentiable:** Inherits NVIDIA Warp's JIT CUDA compilation and differentiability, scaling cleanly to thousands of parallel simulation environments on a single workstation GPU.

## Integration & Implementation Playbook

1. **Author Scenes Once in OpenUSD, URDF, or MJCF:** Define your articulated character rig, vehicle suspension, or interactive prop assembly using standard OpenUSD or MJCF/URDF assets so you can benchmark `SolverMuJoCo`, `Kamino`, and `Featherstone` side by side without rewriting geometry.
2. **Couple Solvers Only Where Needed:** Keep rigid-only RL training environments on a single specialized solver (`SolverMuJoCo` or `Kamino`) for peak parallel throughput; enable coupled MPM/VBD/Style3D cloth passes for hero cinematics, cloth draping, or manipulation tasks that genuinely require deformable contact.
3. **Bridge Outputs to Real-Time Game Engines:**
   - *For AI movement policies:* Export trained PyTorch actor networks to compact ONNX / FP16 weights and run them at 30–60 Hz inside your game loop (even in WebGPU/ONNX Runtime Web for Three.js).
   - *For cloth & destructibles:* Sample simulated mesh states into glTF morph targets, skeletal bone tracks, or Vertex Animation Textures and compress via **[glTF-Transform](/tools/gltf-transform/)**.

## Performance Budget, Trade-offs & Verification

- **CUDA GPU Needed for Parallel Scale:** While MuJoCo offers a CPU fallback and Warp supports CPU execution, Newton's core strength—thousands of parallel environments and real-time MPM/Style3D cloth—requires an NVIDIA CUDA GPU matching Warp's driver requirements.
- **Solver Substepping & Contact Tuning:** Coupled solvers (e.g., rigid bodies + MPM sand or VBD cloth) require careful substep alignment and mass-ratio tuning so stiff contacts do not inject energy or jitter.
- **Verification Checklist:**
  - Validate joint limits, inertia tensors, and collision meshes in Newton's interactive viewer before launching multi-hour RL training sweeps.
  - Confirm unit scale (meters, kilograms, seconds) and coordinate-frame conventions match your target game engine when exporting animations or trained control policies.

## Source & Licensing

- **GitHub Repository:** https://github.com/newton-physics/newton
- **Documentation:** https://newton-physics.github.io/newton/stable/
- **License:** Apache-2.0 for code (`LICENSE.md`), CC-BY-4.0 for documentation (check `newton/licenses` for bundled third-party solver notices).
