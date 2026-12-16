---
title: Box2D
tagline: Industry-standard C99 2D rigid-body physics engine featuring multithreaded bitset contact commits and cross-platform deterministic trigonometry.
kind: library
category: gameplay-physics
platforms:
  - universal
  - cpp
tags:
  - physics
  - 2d
  - deterministic
  - rollback
  - c
  - multithreading
  - math
license: MIT
repo_url: https://github.com/erincatto/box2d
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/erincatto/box2d.git
author:
  github: erincatto
  name: Erin Catto
  url: https://github.com/erincatto
verify_note: Reviewed erincatto/box2d v3 per-worker contact bitset reduction, denormal-flush checks, and deterministic polynomial cos/sin/atan2 kernels.
agent_prompt: |
  You are helping a game developer integrate erincatto/box2d (https://github.com/erincatto/box2d) or port its cross-platform determinism patterns (ordered bitset reductions and library-free trig math) into a physics or rollback-netcode engine.
  1. Read the repository README and MIT LICENSE before reusing or porting code.
  2. Inspect the key source files:
     - Parallel contact reduction & determinism checks: src/physics_world.c (contactStateBitSet, b2IsDenormalFlushEnabled, b2BeginCollide, b2RunTaskBatch, b2ValidateContacts), src/bitset.c (b2SetBitCountAndClear, b2InPlaceUnion)
     - Deterministic rotation math: src/math_functions.c (b2Atan2, b2ComputeCosSin), include/box2d/math_functions.h (b2MakeRot, b2Rot_GetAngle, b2UnwindAngle)
  3. Ask whether the user wants to embed Box2D v3 (native C or WASM) or port the per-worker bitset commit pattern and deterministic binary32 trig formulas into their own TypeScript/Rust/C++ simulation.
  4. Ask before adding dependencies or modifying existing simulation files.
  5. Preserve strict IEEE-754 binary32/binary64 semantics (round-to-nearest-even, no FMA contraction, no fast-math reassociation, gradual underflow / no FTZ on any worker thread) and canonical low-to-high bitset scanning after joining workers.
  6. Verify with a 70-slot multi-worker contact-event fixture (confirming identical Begin/End ordering across 1, 2, and 4 workers in reversed completion order) and bitwise binary32 checks for b2ComputeCosSin(2*pi) and b2Atan2(1, 0).
capabilities:
  - gameplay-physics
  - environmental-interaction
  - procedural-cities
  - living-cities
  - netcode-multiplayer
search_terms:
  - game physics
  - gameplay systems
  - procedural cities
  - urban environments
  - multiplayer netcode
  - rollback sync
  - physics
  - deterministic
  - rollback
  - multithreading
technology:
  - C++
  - WebAssembly
threejs_integration: ready
related:
  - bevy-replicon
  - colyseus
  - geckos-io
  - ggpo
---

> Open-source project by **[erincatto](https://github.com/erincatto)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Cross-platform replays, lockstep multiplayer, rollback netcode, and automated headless simulation tests all fail if two CPUs—or two worker-thread schedules—produce slightly different physics outcomes. **Box2D** (v3, rewritten in modern C) tackles both sources of nondeterminism head-on: it decouples multithreaded contact evaluation from canonical, order-independent state commits via per-worker bitsets, and it replaces platform `libm` trigonometry (`sinf`, `cosf`, `atan2f`) with deterministic fixed-formula IEEE-754 floating-point approximations.

For Directed Games developers building 2D action games, deterministic puzzle sandboxes, or WASM-compiled multiplayer simulations, Box2D is both a drop-in physics engine and a crisp blueprint for making *any* parallel game simulation bitwise reproducible across x86, ARM, and browser WASM runtimes.

## Technical Architecture & Key Source Files

Box2D's determinism design rests on two orthogonal mechanisms: **commutative/idempotent parallel reduction** for state transitions and **self-contained arithmetic kernels** for angular math.

- **Per-worker contact bitsets & ordered commit** ([physics_world.c#L101-L161](https://github.com/erincatto/box2d/blob/1b7aa84014e40caeb90cd80523d08f1473a2ebbc/src/physics_world.c#L101-L161), [physics_world.c#L1057-L1375](https://github.com/erincatto/box2d/blob/1b7aa84014e40caeb90cd80523d08f1473a2ebbc/src/physics_world.c#L1057-L1375), [bitset.c#L8-L67](https://github.com/erincatto/box2d/blob/1b7aa84014e40caeb90cd80523d08f1473a2ebbc/src/bitset.c#L8-L67)): Each worker thread owns a 64-bit-word `contactStateBitSet` (initialized with 1024-bit capacity, dynamically growing with 1.5× headroom on `b2SetBitCountAndClear`). During parallel narrowphase (`b2RunTaskBatch`), workers never push events or mutate solver graphs—they only mark changed contact slot IDs in their private bitset. After the worker barrier, `b2InPlaceUnion` bitwise-ORs worker masks together (associative, commutative, idempotent), and a deterministic low-to-high word and LSB-first bit scan drives graph updates and Begin/End events.
- **Contact state validation & denormal guard** ([physics_world.c#L144-L161](https://github.com/erincatto/box2d/blob/1b7aa84014e40caeb90cd80523d08f1473a2ebbc/src/physics_world.c#L144-L161), [physics_world.c#L3947-L4185](https://github.com/erincatto/box2d/blob/1b7aa84014e40caeb90cd80523d08f1473a2ebbc/src/physics_world.c#L3947-L4185)): `b2IsDenormalFlushEnabled` detects flush-to-zero (FTZ/DAZ) floating-point modes at world creation and warns when determinism is compromised. `b2ValidateContacts` enforces strict invariants across awake touching graph-colored contacts and transient start/stop flags.
- **Library-free deterministic trigonometry** ([math_functions.c#L96-L183](https://github.com/erincatto/box2d/blob/1b7aa84014e40caeb90cd80523d08f1473a2ebbc/src/math_functions.c#L96-L183), [math_functions.h#L316-L457](https://github.com/erincatto/box2d/blob/1b7aa84014e40caeb90cd80523d08f1473a2ebbc/include/box2d/math_functions.h#L316-L457)):
  - `b2Atan2`: Returns `+0.0f` for `(0, 0)`, otherwise evaluates a binary32 rational/polynomial approximation on `a = min(|x|,|y|) / max(|x|,|y|)` using fixed binary32 coefficients `(0.024840285, 0.18681418)` and `(-0.094097948, -0.33213072)` followed by explicit quadrant reflections (`1.57079637`, `3.14159274`).
  - `b2UnwindAngle` & `b2ComputeCosSin`: Unwinds finite angles (`|angle| < 10,000` rad validated, clamped to `±1,000,000`) via binary64 period reduction with rounding bias `6755399441055744.0`, evaluates Bhaskara-style rational cosine `(π² - 4t²) / (π² + t²)` and left-to-right sine `16t(π - t) / (5π² - 4t(π - t))`, and normalizes the resulting `(c, s)` pair by its binary32 Euclidean norm.

## Integration & Implementation Playbook

1. **Assign stable slot IDs at step boundaries**: Sort newly discovered shape pairs canonically before assigning contact slot IDs, and freeze the slot table until commit finishes so workers never race on recycled slots.
2. **Adopt the snapshot → parallel mark → union → canonical scan pipeline**:
   - Clear `ceil(maxSlot / 64)` active 64-bit words per worker (`slot i → word i >> 6, bit i & 63`).
   - Run narrowphase across workers against read-only snapshots, writing pending contact state per slot and setting the worker's bit only when `oldTouching != newTouching`.
   - Join all workers, union masks into worker `0`, and iterate words low-to-high using `ctz` (count trailing zeros) to emit `Begin` / `End` events and mutate solver constraints in strict slot order.
3. **Lock down floating-point compiler & runtime flags**: Disable `-ffast-math` and FMA contraction (`-ffp-contract=off`), enforce round-to-nearest-even and gradual underflow (no FTZ/DAZ) on *every* worker thread as well as the main thread, and verify single-threaded fallback executes the exact same commit path.
4. **Route all rotation boundaries through the deterministic math kernels**: Funnel angle-to-rotation through `b2ComputeCosSin`, angle extraction through `b2Atan2(s, c)`, and relative angles through `b2Atan2(cross(a, b), dot(a, b))`, rejecting nonfinite inputs and `|angle| >= 10,000` rad in deterministic mode.

## Performance Budget, Trade-offs & Verification

- **Memory & merge overhead**: For `N` addressable contact slots and `W` workers (`B = ceil(N / 64)` words), active bitset memory is `8 * W * B` bytes (just `2,048` bytes for `4,096` slots across `4` workers). Per-step coordination requires `W * B` word clears, `(W - 1) * B` bitwise ORs (192 ORs at 4096/4), `B` nonzero word checks, and `K` trailing-zero bit extractions for `K` transitions.
- **Common pitfalls**:
  - *Reordered events despite identical bitsets*: Indicates a worker emitted events directly during narrowphase or the final scan iterated out of canonical slot order.
  - *Missing events at slot 64*: Classic off-by-one bug in active word count (`ceil(N / 64)`) or bit-shift indexing across 64-bit word boundaries.
  - *Cross-platform bit drift*: Usually caused by compiler FMA contraction (`a * b + c` fused on ARM/AVX2 but not WASM), excess x87 precision, or worker threads inheriting FTZ/DAZ control registers.
  - *Stale padding bits*: Shrinking then regrowing active bitsets without zeroing trailing words can resurrect old contact transitions.
- **Verification checklist**:
  - **70-slot multi-worker fixture**: Mark slot `1` (Begin), slot `63` (End), and slot `64` (Begin) across two workers (`worker 0 → (0x0, 0x1)`, `worker 1 → (0x8000000000000002, 0x0)`). Assert merged words `(0x8000000000000002, 0x1)` and exact event sequence `Begin(1), End(63), Begin(64)` across 1, 2, and 4 workers with shuffled job completion and repartitioned ranges.
  - **Bitwise trig checks**: Confirm `b2ComputeCosSin(2 * π_f32)` yields exact IEEE binary32 words `(0x3f800000, 0x00000000)`, `b2Atan2(1.0f, 0.0f)` returns `0x3fc90fdb`, `(0, 0)` returns `+0.0f`, and all nonzero rotations keep squared norm within `0.0006` of `1.0`.
  - **Cross-build trace diffing**: Record step-by-step scalar and event byte traces from a strict reference build and fail CI on the first divergent bit across Linux/macOS/Windows/WASM targets.

## Source & Licensing

- **Repository**: [https://github.com/erincatto/box2d](https://github.com/erincatto/box2d)
- **License**: MIT — permissive for commercial, indie, native, and WebAssembly games.
