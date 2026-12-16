---
title: Motion Matching (Learned)
tagline: Daniel Holden's Learned Motion Matching (LMM) C++ runtime and PyTorch training scripts for neural locomotion without massive clip databases.
kind: library
category: rigging-animation
platforms:
  - universal
  - cpp
tags:
  - motion-matching
  - character-animation
  - locomotion
  - neural-animation
  - inertialization
  - rigging
  - cpp
license: MIT
repo_url: https://github.com/orangeduck/Motion-Matching
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/orangeduck/Motion-Matching.git
author:
  github: orangeduck
  name: Daniel Holden (orangeduck)
  url: https://github.com/orangeduck
agent_prompt: |
  Integrate or port Daniel Holden's Learned Motion Matching (Projector, Stepper, Decompressor + inertialized transitions) from orangeduck/Motion-Matching into this character animation system.
  1. Read the upstream README and MIT LICENSE at https://github.com/orangeduck/Motion-Matching first.
  2. Inspect the runtime and training reference files: `lmm.h` (`decompressor_evaluate`, `stepper_evaluate`, `projector_evaluate`, `trns_dist_squared`), `controller.cpp` (`lmm_enabled`, `inertialize_pose_transition`, `world_space_position`, `curr_bone_contacts`, `forward_kinematics_full`, `deform_character_mesh`), and `resources/train_projector.py`, `resources/train_stepper.py`, `resources/train_decompressor.py`.
  3. Ask before adding dependencies or overwriting files; clarify whether to bring up the C++ runtime directly or port the MLP evaluator + pose unpacker to TypeScript/WASM/WebGPU (with ONNX or lightweight float32 matmul kernels) for Three.js skinned meshes.
  4. Preserve separate active vs. candidate `[features, latent]` buffers (never leak candidate latents after a rejected gate), keep database query standardization distinct from MLP input standardization, preserve interleaved 2-column rotation unpacking `(0,2,4)` & `(1,3,5)`, and anchor root integration strictly on the persistent raw root rather than the candidate decode.
  5. Verify with a deterministic constant-evaluator fixture (`F=2, L=1, B=2, dt=1/60`): confirm gate acceptance at `T=1` (cost `2*sqrt(2)+1`), rejection at `T=2` (cost `sqrt(20)`, active latent unchanged at `9`), root-frame angular velocity multiplication order (`+90° Z` root + local `+90° X` rate maps local `+Y` to world `+Z`), and two decode calls with only one root advance on accepted ticks.
verify_note: Reviewed orangeduck/Motion-Matching Learned Motion Matching runtime (lmm.h, controller.cpp) and PyTorch training pipeline.
capabilities:
  - skeletal-rigging
  - animation-export
  - weather-precipitation
  - wind-simulation
  - ocean-water
  - fluid-simulation
  - foliage-vegetation
  - character-realism
search_terms:
  - character animation
  - skeletal rigging
  - realistic weather
  - dynamic weather
  - realistic water
  - ocean waves
  - realistic vegetation
  - procedural foliage
  - realistic characters
  - 3D avatars
technology:
  - C++
  - Python
threejs_integration: reference
related:
  - bonedry
  - puppeteer-3d
  - step1x-3d
  - magicarticulate
---

> Open-source project by **[orangeduck](https://github.com/orangeduck)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Classic Motion Matching gives characters ultra-responsive, natural locomotion—but shipping gigabytes of raw mocap poses and nearest-neighbor search trees is out of reach for web builds and lean indie titles. **orangeduck/Motion-Matching** (by Daniel Holden) provides both the reference C++ runtime and PyTorch training pipeline for **Learned Motion Matching (LMM)**, replacing the giant pose database and search index with three tiny MLPs: a **Projector** (turns a locomotion query into a feature-latent jump target), a **Stepper** (advances the compact state forward in time), and a **Decompressor** (reconstructs full skeletal joint poses, root velocities, and foot contacts), smoothed across transitions via **inertialization**.

For Directed Games teams pairing rigged characters (e.g., from **BoneDry** or glTF skeletons in Three.js/WebGPU) with responsive player locomotion, LMM compresses minutes of fluid motion capture into a few megabytes of float32 weights that run smoothly even in browser WASM or WebGPU compute.

## Technical Architecture & Key Source Files

The runtime architecture separates neural state prediction (`lmm.h`), transition smoothing and world-space remapping (`controller.cpp`), and offline model training (`resources/train_*.py`):

- **Projector & feature-distance transition gate:** [`projector_evaluate`](https://github.com/orangeduck/Motion-Matching/blob/57b7250e0d34a4e456a34d47e24c2f05fdcc711e/lmm.h#L173-L220) normalizes the raw query $q$ into database feature space via $(q - \text{offset}) / \text{scale}$, runs a 4-hidden-layer 512-wide ReLU MLP ([`Projector`](https://github.com/orangeduck/Motion-Matching/blob/57b7250e0d34a4e456a34d47e24c2f05fdcc711e/resources/train_projector.py#L23-L39), trained on nearest database features/latents in [`nearest`](https://github.com/orangeduck/Motion-Matching/blob/57b7250e0d34a4e456a34d47e24c2f05fdcc711e/resources/train_projector.py#L185-L220)), and outputs a candidate feature vector $p$ plus latent vector $z$. Acceptance ([`trns_dist_squared`](https://github.com/orangeduck/Motion-Matching/blob/57b7250e0d34a4e456a34d47e24c2f05fdcc711e/lmm.h#L221-L257)) fires strictly when $\|c - p\|_2^2 > T^2$, reporting cost $\|q - p\|_2 + T$ on accept or resetting features to $c$ with cost $\|q - c\|_2$ on reject (leaving the candidate latent buffer untouched).
- **Explicit-Euler latent stepper:** [`stepper_evaluate`](https://github.com/orangeduck/Motion-Matching/blob/57b7250e0d34a4e456a34d47e24c2f05fdcc711e/lmm.h#L127-L164) evaluates a 2-hidden-layer 512-wide MLP ([`Stepper`](https://github.com/orangeduck/Motion-Matching/blob/57b7250e0d34a4e456a34d47e24c2f05fdcc711e/resources/train_stepper.py#L21-L60), trained over 20-frame Euler rollouts) on the active `[features, latent]` vector $s$ to predict derivative $r(s)$ and advance $s \leftarrow s + dt \cdot r(s)$.
- **Pose decompression & root velocity integration:** [`decompressor_evaluate`](https://github.com/orangeduck/Motion-Matching/blob/57b7250e0d34a4e456a34d47e24c2f05fdcc711e/lmm.h#L14-L123) (`root_angular_velocity`, trained via [`Decompressor`](https://github.com/orangeduck/Motion-Matching/blob/57b7250e0d34a4e456a34d47e24c2f05fdcc711e/resources/train_decompressor.py#L41-L54)) runs a 1-hidden-layer 512-wide MLP outputting $15(B - 1) + 8$ floats: parent-relative non-root positions, interleaved two-column rotations (`(0,2,4)` and `(1,3,5)`), linear/angular joint velocities, root-frame linear/angular velocities, and two foot-contact scores (`> 0.5` is grounded; `== 0.5` is false). Root velocities rotate by incoming root orientation $R$ to integrate $P' = P + dt \cdot v_{\text{world}}$ and $R' = \text{axisAngle}(dt \cdot \omega_{\text{world}}) \cdot R$.
- **Inertialized controller loop:** [`controller.cpp`](https://github.com/orangeduck/Motion-Matching/blob/57b7250e0d34a4e456a34d47e24c2f05fdcc711e/controller.cpp#L1472-L2177) (`lmm_enabled`, `inertialize_pose_transition`, `curr_bone_contacts`, `forward_kinematics_full`, `deform_character_mesh`) runs at fixed `dt = 1/60 s` with `32` latents and `0.1 s` inertialization half-life. On an accepted transition, it decodes the candidate into a separate transition pose anchored to the *current* raw root to seed the inertializer, commits the candidate state, and then runs the normal step-and-decode pass that actually advances the persistent root.

## Integration & Implementation Playbook

1. **Pre-allocate persistent vs. scratch character state:** Per character, keep active `[features, latent]`, raw pose, inertializer offsets, and persistent raw root transform separate from candidate state, transition pose, and MLP scratch buffers. Never overwrite active latents when the projector gate rejects.
2. **Build a clean portable MLP evaluator:** Implement per-channel input standardization `(x - mean) / std`, dense affine layers with ReLU on hidden layers, and output de-standardization `y * std + mean`. Keep the projector's *database* query normalization `(q - offset) / scale` strictly separate from the neural network's own input standardization.
3. **Unpack two-axis rotations safely:** For each non-root bone, extract column 0 from indices `(0, 2, 4)` and column 1 from `(1, 3, 5)`. Gram-Schmidt orthonormalize (normalize column 0, project it out of column 1 and normalize, cross for column 2) and retain the previous valid bone rotation if a column degenerates.
4. **Keep display smoothing out of raw root integration:** Run `stepper_evaluate` and `decompressor_evaluate` strictly on the unsmoothed raw animation root, then remap and inertialize into world space for foot-locking IK, forward kinematics, and GPU skinning. Start with a query cadence of every 6 ticks and threshold `T = 0`, raising `T` gradually to balance responsiveness vs. transition chatter.
5. **Validate with deterministic stub models before training:** Bring up the full pipeline using constant-output mock evaluators against the numeric fixture below before loading trained binary weights or fitting your own locomotion clips.

## Performance Budget, Trade-offs & Verification

- **Inference & weight budget:** With $S = F + L$, $D = 15(B - 1) + 8$, and hidden width $H = 512$, dense float32 inference costs approximately:
  - *Projector:* $H(F + S) + 3H^2$ MACs (~820k MACs, ~3.3 MB weights; runs only on query ticks, e.g. 10 Hz)
  - *Stepper:* $2HS + H^2$ MACs (~320k MACs, ~1.3 MB weights; every tick)
  - *Decompressor:* $H(S + D)$ MACs (~220k MACs for 22 bones, ~0.9 MB weights; once per tick, twice on transition ticks)
  That totals roughly ~5.5 MB of float32 weights (halved with fp16) and sub-millisecond SIMD/WASM evaluation per hero character.
- **Common pitfalls:** Leaking candidate latents into the active state after a rejected query causes sudden pose pops. Using normalized query coordinates inside the reported cost breaks diagnostics and gate audits. Advancing the persistent root during the candidate inertialization decode doubles root displacement on transition frames. Reversing quaternion multiplication order (`R * delta` vs. `delta * R`) twists character turns off-axis.
- **Verification checks:**
  - *Stub-evaluator numeric fixture:* With $F = 2, L = 1, B = 2, dt = 1/60$, $q = (3, 4)$, `offset = (1, 0)`, `scale = (2, 2)`, active $c = (1, 0)$, `latent = 9`, projector stub returning $p = (1, 2), z = 7$:
    - At $T = 1$, squared gate distance is `4 > 1`, so accept with cost $2\sqrt{2} + 1$.
    - Stubbing stepper rates `(60, -60, 120)` advances state to `(2, 1, 9)`; stubbing root velocity `(60, 0, 0)`, zero angular velocity, child pos `(0, 1, 0)`, rotation `(1,0,0,1,0,0)`, and contacts `(0.5, 0.75)` from root `(10, 0, 0)` must yield root `(11, 0, 0)`, identity rotations, and contacts `(false, true)`.
  - *Gate rejection & multiplication-order tests:* Repeat at $T = 2$: gate must reject at equality (`4 == 4`), return features `(1, 0)` and cost $\sqrt{20}$, and feed active latent `9` (not `7`) to the stepper. Start with a `+90° Z` root and local `+90° X` angular step: world angular velocity must align with `+Y` and the resulting root must map local `+Y` to world `+Z`. Confirm accepted ticks invoke the decoder twice while advancing the persistent root exactly once.

## Source & Licensing

- **Repository:** [orangeduck/Motion-Matching](https://github.com/orangeduck/Motion-Matching)
- **License:** MIT — permissive for commercial and indie games, both for the C++ reference runtime and custom TypeScript/WASM/WebGPU ports.
