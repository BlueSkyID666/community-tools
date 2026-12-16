---
title: ozz-animation
tagline: High-performance C++ skeletal animation library with analytic soft-reach two-bone IK, offset aim IK, and grounded foot-IK pipelines.
kind: library
category: rigging-animation
platforms:
  - universal
  - cpp
tags:
  - animation
  - inverse-kinematics
  - skeletal-rigging
  - foot-ik
  - c-plus-plus
  - quaternions
  - character-rig
license: ""
repo_url: https://github.com/guillaumeblanc/ozz-animation
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/guillaumeblanc/ozz-animation.git
author:
  github: guillaumeblanc
  name: Guillaume Blanc
  url: https://github.com/guillaumeblanc
verify_note: Reviewed guillaumeblanc/ozz-animation analytic two-bone IK, offset aim IK, and grounded foot-IK sample sources.
agent_prompt: |
  You are helping a game developer integrate guillaumeblanc/ozz-animation (https://github.com/guillaumeblanc/ozz-animation) or port its analytic two-bone and offset-aim IK solvers into a game engine (C++, Rust, or TypeScript/Three.js).
  1. Read the repository README and check the upstream LICENSE file first to confirm license terms before copying or redistributing code.
  2. Inspect the key source files:
     - Two-bone IK: src/animation/runtime/ik_two_bone_job.cc (IKConstantSetup, SoftenTarget, ComputeMidJoint, FromVectors, rotate_plane_ss, WeightOutput)
     - Offset aim IK: src/animation/runtime/ik_aim_job.cc (ComputeOffsettedForward, FromVectors, rotate_plane_js, twisted_fu)
     - Grounded foot IK workflow: samples/foot_ik/sample_foot_ik.cc (UpdateCharacterHeight, RaycastLegs, ApplyAnkleAimIK, MultiplySoATransformQuaternion)
  3. Ask whether the user wants to embed ozz-animation natively/via WASM or port the stateless two-bone and aim quaternion correction jobs onto their existing Three.js SkinnedMesh / custom skeleton.
  4. Ask before adding dependencies or modifying existing animation/rigging files.
  5. Preserve key contracts: return joint-frame quaternion corrections without mutating model matrices in place, refresh FK between dependent solves (hip/knee -> ankle aim), distinguish raw vs. sign-fixed partial-weight blending between aim and two-bone jobs, and invalidate zero-denominator ray-plane hits (g = 0).
  6. Verify with the analytic soft-reach fixture (a = b = 5, soften = 0.8, target (10, 0, 0) -> rho = 1199/128, reached = false), offset-aim line-intersection fixture (f = +X, o = (1, 3, 0), t = (4, 3, 0) -> identity, reached = true), and full-chain FK round-trip within 1e-5.
capabilities:
  - skeletal-rigging
  - animation-export
  - character-realism
  - procedural-cities
  - living-cities
search_terms:
  - character animation
  - skeletal rigging
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
  - animation
  - inverse kinematics
  - foot ik
  - c plus plus
technology:
  - C++
  - TypeScript
  - WebAssembly
threejs_integration: ready
related:
  - acl
  - magicarticulate
  - three-vrm
  - theatre-js
---

> Open-source project by **[guillaumeblanc](https://github.com/guillaumeblanc)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Iterative IK solvers like FABRIK or CCD are great for tentacles and multi-link chains, but for bipedal legs, weapon aiming, and look-at heads, games need **constant-time, jitter-free analytic IK** that avoids knee snapping at full extension. **ozz-animation** is a production-proven, SIMD-friendly C++ skeletal animation library whose stateless `IKTwoBoneJob` and `IKAimJob` kernels—combined with its complete grounded `foot_ik` sample—deliver crisp soft-reach limb solving and offset aiming in microseconds.

For Directed Games teams animating characters over sloped dunes (**Directed Desert**), stairs, or modular props rigged with **BoneDry**, ozz-animation's analytic solvers can either run natively/in WASM or be ported cleanly into a ~200-line TypeScript/Three.js module operating directly on `Bone` quaternions.

## Technical Architecture & Key Source Files

Both solvers consume an immutable snapshot of joint-to-model transforms and emit joint-local `xyzw` rotation corrections—keeping IK cleanly separated from forward kinematics (FK) and pose blending.

- **Two-bone soft-reach IK** ([ik_two_bone_job.cc#L41-L378](https://github.com/guillaumeblanc/ozz-animation/blob/744eb9d99f606eda849acb0b1204f7a3dc20bca1/src/animation/runtime/ik_two_bone_job.cc#L41-L378)):
  - `IKConstantSetup` & `SoftenTarget`: Transforms start, mid, and end positions into local frames, computes bone lengths `a, b` and total reach `L = a + b`, and smoothly compresses targets beyond `A = L * clamp(soften, 0, 1)` along `ρ = L - D * (3 / (3 + (r - A) / D))⁴` (`D = L - A`) so knees ease softly toward full extension instead of popping. Reachability checks the *unsoftened* target radius (`|a - b| < r <= A` and `weight >= 1`).
  - `ComputeMidJoint`, `FromVectors`, `rotate_plane_ss` & `WeightOutput`: Solves the law-of-cosines hinge delta in mid-joint space (signed against `(start_to_mid × hinge) · mid_to_end`), predicts the updated end-effector in start space, swings it onto the target, aligns the hinge plane toward `target × pole`, applies optional twist, and blends from identity when `weight < 1` using shortest-arc sign-fixed quaternions.
- **Offset aim IK** ([ik_aim_job.cc#L40-L208](https://github.com/guillaumeblanc/ozz-animation/blob/744eb9d99f606eda849acb0b1204f7a3dc20bca1/src/animation/runtime/ik_aim_job.cc#L40-L208)):
  - `ComputeOffsettedForward`: Solves for an aim point offset by `o` from the joint pivot (such as a rifle muzzle or eyeball offset) along unit forward `f` toward local target `t`. Rejects unreachable targets inside the offset cylinder (`h² = |o|² - (f · o)² > |t|²`) and intersects the target sphere at `v = o + f * (sqrt(|t|² - h²) - f · o)`.
  - `FromVectors`, `rotate_plane_js` & `twisted_fu`: Swings `v` onto `t`, rolls local `up` toward the model-space `pole` (skipping degenerate zero-cross normals), applies optional axial twist, and blends partial weights from identity.
- **Grounded foot-IK pipeline** ([sample_foot_ik.cc#L73-L461](https://github.com/guillaumeblanc/ozz-animation/blob/744eb9d99f606eda849acb0b1204f7a3dc20bca1/samples/foot_ik/sample_foot_ik.cc#L73-L461), [sample_foot_ik.cc#L686-L758](https://github.com/guillaumeblanc/ozz-animation/blob/744eb9d99f606eda849acb0b1204f7a3dc20bca1/samples/foot_ik/sample_foot_ik.cc#L686-L758)): Demonstrates the exact frame order—sample base animation, run FK, cast root and per-ankle downward rays (`ankle + 0.5Y`), compute sloped ankle contact `C = I + (S - I) * (footHeight / ((S - I) · n))`, adjust pelvis height by the largest downward projection among hit legs, solve hip/knee two-bone IK, refresh FK, then run `ApplyAnkleAimIK` aiming ankle-local `-X` at `C + n`.

## Integration & Implementation Playbook

1. **Always start from a freshly sampled base pose**: Regenerate local-to-model matrices via FK each frame before invoking IK so corrections never accumulate or drift across frames.
2. **Compose corrections in the correct local order**: For active column-vector rigid transforms, compose each joint-frame correction so vectors are rotated by the IK delta before the sampled local transform—and verify end-effector placement via FK on a non-identity pose.
3. **Refresh FK between chained solvers**: Update hip and knee model matrices immediately after `IKTwoBoneJob` so the downstream ankle `IKAimJob` sees the solved ankle origin and orientation.
4. **Harden edge cases in custom ports**:
   - Use a deterministic perpendicular axis for antiparallel `FromVectors` swings and return identity (`reached = false`) for zero-length bones or singular matrices.
   - Skip plane-roll normalization when `u × t` or `P × t` vanishes.
   - Guard grazing floor rays where `g = (S - I) · n == 0` by invalidating that foot contact for both pelvis shifting and leg IK (preventing divide-by-zero targets).
   - Start with `soften = 1.0` for exact reach parity, then tune around `0.9` to smooth knee lock-out on uneven terrain.

## Performance Budget, Trade-offs & Verification

- **Constant-time compute & memory**: Each hit leg performs two matrix inversions and two `acos` calls for two-bone IK plus one inversion for ankle aim—zero iterative loops. Share a single inverted root matrix across both legs. For a `J`-joint rig, float32 local TRS (10 floats) plus 4x4 model matrices (16 floats) takes `104 * J` bytes. On uneven worlds, floor raycasts (3 rays per biped) dominate cost, not the IK math.
- **Common pitfalls**:
  - *Noticeable velocity kink at soft onset*: The quartic soften curve has right derivative `4/3` (not `1`) at `r = A`; inspect `ρ(r)` rather than assuming frame-time stutter.
  - *Knee flipping*: Log hinge sign, bone lengths, and `target × pole` alignment whenever a leg hyperextends past the pole plane.
  - *Ankle roll mismatch*: If the leg could not physically reach target `C`, aiming at `C + n` points off-normal—verify leg reach before blaming the aim solver.
  - *Partial-weight aim divergence*: Upstream `IKAimJob` blends `weight < 1` against the *unflipped* correction quaternion (`max(weight, 0)`), whereas `IKTwoBoneJob` flips `w < 0` before blending—preserve or explicitly standardize shortest-arc behavior in your port.
- **Verification checklist**:
  - **Soft-reach fixture**: With `a = b = 5`, `soften = 0.8`, `weight = 1`, and start-space target `(10, 0, 0)`, assert `ρ = 1199 / 128`, effective target `(1199/128, 0, 0)`, and `reached = false` within `1e-5`.
  - **Offset-aim fixture**: With `f = (1, 0, 0)`, `o = (1, 3, 0)`, `t = (4, 3, 0)`, `up = pole = (0, 0, 1)`, and identity joint transform, assert line parameter `3`, `v = t`, `reached = true`, and identity rotation (comparing rotations by vector action rather than quaternion sign).
  - **Reachability & FK checks**: Test unit bones `(0,0,0) → (1,0,0) → (1,-1,0)` reaching `(2,0,0)` within `1e-5` with both bone lengths preserved at `1.0`; verify `r = A` is reached while `r > A` and `r = |a - b|` are not; verify aim tangency (`o = (0,3,0), t = (0,3,0)` reachable vs. `(0,2,0)` unreachable) and zero-hit frames leave local poses untouched.

## Source & Licensing

- **Repository**: [https://github.com/guillaumeblanc/ozz-animation](https://github.com/guillaumeblanc/ozz-animation)
- **License**: Not specified in catalog metadata — **verify the upstream repository's `LICENSE` file** before integrating or redistributing `ozz-animation` code in commercial or indie games.
