---
title: NeDO (Neural Deformable Optimizer)
tagline: Self-supervised neural deformable solver for fast multi-layer cloth, garment, and elastic simulation in Python and Newton physics pipelines.
kind: tool
category: clothing
platforms:
  - universal
tags:
  - cloth-simulation
  - neural-solver
  - garments
  - physics
  - deformables
  - python
  - animation-baking
license: Apache-2.0
repo_url: https://github.com/zhojyu/nedo
demo_url: https://zhoujingyu.com/nedo/
image_url: https://raw.githubusercontent.com/zhojyu/nedo/main/assets/teaser.jpg
install_cmd: git clone https://github.com/zhojyu/nedo.git && cd nedo && conda env create -f environment.yml
author:
  github: zhojyu
  name: Jingyu Zhou et al. (zhojyu)
  url: https://github.com/zhojyu
verify_note: Reviewed zhojyu/nedo repository, pretrained checkpoint workflow, and Newton SolverNeDO roadmap.
agent_prompt: |
  You are helping a game developer set up NeDO (Neural Deformable Optimizer) from https://github.com/zhojyu/nedo for an offline cloth or deformable asset pipeline.
  1. Read the repository README and Apache-2.0 LICENSE before cloning or configuring environments.
  2. Check hardware prerequisites: NeDO is tested on Linux with an NVIDIA GPU (CUDA 12) and Conda (`environment.yml`), plus optional `pyvista` and `imageio-ffmpeg` for preview video rendering.
  3. Ask the user whether they want to run inference with the pretrained checkpoint (`checkpoints/2026-12-05.pt`) on garment configs, train a custom checkpoint, or bake simulated vertex caches (e.g., Alembic, glTF morph targets, or vertex animation textures) for Three.js / WebGPU playback.
  4. Ask before creating Conda environments, modifying existing asset build scripts, or overwriting project files.
  5. Wire a reproducible export script that keeps garment rest topology, unit scale, and frame rate aligned with the target character rig.
  6. Verify the setup by running one bundled example config (such as `examples/configs/two-layers.yaml`) with `infer.py`, confirming clean non-divergent vertex output across all frames and checking exported mesh bounds.
capabilities:
  - cloth-simulation
  - garment-draping
  - character-realism
search_terms:
  - realistic clothing
  - neural cloth simulation
  - garment draping
  - wrinkle deformation
technology:
  - Python
  - PyTorch
  - CUDA
threejs_integration: reference
feature_compat:
  cloth-simulation: requires-port
related:
  - meshtailor
  - humanoit
  - pages
  - newton
---

> Open-source project by **[zhojyu](https://github.com/zhojyu)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Realistic multi-layer clothing—jackets over shirts, layered dresses, or fluttering capes—is notoriously hard to ship in browser and indie games. Real-time WebGL and WebGPU cloth solvers struggle with multi-layer self-collision stability within tight frame budgets, while traditional offline implicit FEM or XPBD solvers can bottleneck character animation iterations.

**NeDO (Neural Deformable Optimizer)** offers a practical alternative for local asset pipelines: a generic, self-supervised neural solver that predicts deformation steps directly from physical energy formulations without needing ground-truth simulation datasets. Trained in under an hour on a single RTX 4090 across 15 single-layer garments and 56 motion sequences, the standalone checkpoint generalizes to unseen multi-layer outfits, panel-stitched dresses, and even volumetric elastic bodies.

For Directed Games teams building Three.js or WebGPU titles, NeDO fits best as an **offline cloth-cache and secondary-motion generator**: run fast multi-layer garment simulations in Python, then bake the resulting vertex trajectories into glTF morph targets, quantized Vertex Animation Textures (VATs), or bone-driven corrective rigs for lightweight browser playback. With active integration underway into [Newton](https://github.com/newton-physics/newton-neural) as `SolverNeDO` (expanding from deformables to rigid bodies and articulations), it also provides a forward-looking path toward unified neural dynamics.

## Key Capabilities & Technical Architecture

- **Self-Supervised Energy Minimization**: Rather than mimicking precomputed trajectories, NeDO learns to optimize physical potential energies directly. This lets a single pretrained model (`checkpoints/2026-12-05.pt`) generalize beyond its training garments to unseen energy terms such as multi-panel garment stitching and volumetric elasticity.
- **Multi-Layer Garment Robustness**: Demonstrated across demanding motion clips—two-layer stair climbing, three-layer basketball and breakdancing, ballet, high kicks, and multi-sheet rotating spheres—handling layered contacts that typically explode under naive spring-mass solvers.
- **Standalone PyTorch/CUDA Pipeline & Training Code**: Ships with both inference (`infer.py`), PyVista/FFmpeg preview rendering (`render.py`), and full training code so technical artists can specialize checkpoints for stylized silhouettes or custom cloth stiffness profiles.
- **Newton Physics Integration Roadmap**: Ongoing work in `newton-physics/newton-neural` (`SolverNeDO`) extends the architecture toward coupled rigid bodies, articulations, and broader robotics/character dynamics.

## Integration & Implementation Playbook

Because NeDO runs on Linux + CUDA 12, integrate it as an offline asset stage alongside your web game repository rather than in browser runtime code:

1. **Provision the Solver Environment**: Clone `zhojyu/nedo`, build the Conda environment from `environment.yml`, and install `pyvista` and `imageio-ffmpeg` if your team wants automated turntable/playback previews during CI or art reviews.
2. **Align Character Skeleton & Rest Pose**: Export your character body animation (e.g., from Blender, Mixamo, or UniRig) as a watertight collider sequence in matching meter-scale coordinates and fixed frame rate (30 or 60 fps) before authoring a NeDO YAML config.
3. **Run Garment Inference**: Execute `python infer.py --config <your-config.yaml> --weights checkpoints/2026-12-05.pt --output outputs/<clip>` and inspect visual collisions via `render.py`.
4. **Bake for Three.js / WebGPU Runtime**:
   - **Short hero loops (idle, victory, cape flourish)**: Encode frame deltas into a 16-bit half-float Vertex Animation Texture (VAT) or compressed glTF morph targets and sample them in a Three.js `ShaderMaterial` or TSL node material.
   - **Longer cutscenes or shop previews**: Decimate high-frequency cloth folds with `meshoptimizer` and stream quantized delta frames or baked skeletal proxy weights.
5. **Automate Regression Previews**: Keep YAML configs and garment rest meshes under version control so coding agents can re-bake cloth caches automatically whenever character animations change.

## Performance Budget, Trade-offs & Verification

- **Hardware & Runtime Scope**: Requires an NVIDIA GPU with CUDA 12 on Linux; it is not a browser-native runtime library. Plan to run inference on developer workstations or GPU build runners and commit only the compact baked caches or VAT assets to your game bundle.
- **Runtime Delivery Budget**: A 5,000-vertex garment baked to a 120-frame RGB16F VAT occupies roughly `5000 * 120 * 6` bytes (~3.6 MB uncompressed, significantly less with temporal subsampling at 20–30 fps plus linear interpolation in the vertex shader).
- **Trade-offs**: Baked cloth caches give guaranteed zero-cost collision stability at 60+ fps on mobile WebGL/WebGPU, at the expense of interactive wind or arbitrary runtime pose blending. For interactive gameplay cloth, reserve NeDO for cutscenes, character select screens, or training compact runtime surrogate rigs.
- **Verification Checklist**:
  - Run a baseline example (`examples/configs/two-layers.yaml`) against `checkpoints/2026-12-05.pt` and confirm zero NaN/Inf vertices across all output frames.
  - Inspect inter-layer penetration visually via `render.py` on high-velocity frames (jumps, kicks, rapid torso twists).
  - After baking to VAT or glTF morph targets, verify frame-0 matches the rest-pose bind mesh within sub-millimeter tolerance and confirm bounding spheres prevent unwanted frustum culling in Three.js.

## Source & Licensing

- **Repository**: [https://github.com/zhojyu/nedo](https://github.com/zhojyu/nedo)
- **Project Page & Paper**: [https://zhoujingyu.com/nedo/](https://zhoujingyu.com/nedo/)
- **License**: Apache-2.0 — permissive for commercial and indie pipelines; retain upstream attribution and license notices when redistributing code or derivative tooling.
