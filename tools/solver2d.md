---
title: Solver2D
tagline: Erin Catto's C benchmark suite comparing PGS, Sticky TGS, SoftStep, and XPBD 2D rigid-body constraint solvers side by side.
kind: library
category: gameplay-physics
tags:
  - physics
  - rigid-body
  - xpbd
  - tgs
  - pgs
  - box2d
  - constraint-solver
license: MIT
repo_url: https://github.com/erincatto/solver2d
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/erincatto/solver2d.git
author:
  github: erincatto
  name: Erin Catto
  url: https://github.com/erincatto
agent_prompt: |
  Study or port one or more 2D rigid-body contact constraint solvers from erincatto/solver2d (PGS, Sticky TGS, SoftStep, or XPBD) into this game project.
  1. Read the upstream README and MIT LICENSE at https://github.com/erincatto/solver2d first.
  2. Inspect the solver reference files: `src/solve_common.c` (`s2IntegrateVelocities`, `s2FinalizePositions`, `s2StoreContactImpulses`), `src/solve_pgs.c` (`s2Solve_PGS`), `src/solve_tgs_sticky.c` (`s2SolveContacts_TGS_Sticky`, `frictionPersisted`), `src/solve_soft_step.c` (`s2WarmStartContacts_Fixed`, `contactHertz`), and `src/solve_xpbd.c` (`s2Solve_XPBD`, `s2ComputeAngularVelocity`).
  3. Ask before adding dependencies or overwriting project files, and confirm whether the user wants a side-by-side comparison harness or a single production solver (typically SoftStep or XPBD) ported to TypeScript/WASM/C/Rust.
  4. Keep each solver's caches, step schedule, and units strictly isolated (meters, kilograms, seconds, radians; velocity impulses in `kg*m/s` vs. XPBD position multipliers in `kg*m`), and compute lever arms relative to body centers of mass.
  5. Verify against an analytic single-contact fixture (static A, unit-mass B with zero inverse inertia, `n=(0,1)`, `mu=0.5`, `s0=0`, `vB=(2,-1)`, `h=dt=0.125`, `V=2`): confirm PGS yields normal impulse `1`, tangent impulse `-0.5`, `vB=(1.5,0)`, displacement `(0.1875,0)`, while XPBD yields `lambda_n=0.125`, corrected displacement `(0.25,0)`, and final `vB=(1.5,0)` within `1e-6`.
verify_note: Reviewed erincatto/solver2d PGS, Sticky TGS, SoftStep, and XPBD contact solver implementations.
---

> Open-source project by **[erincatto](https://github.com/erincatto)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Picking a rigid-body constraint solver by reading papers alone is treacherous: stacking stability, friction creep, high mass-ratio jitter, and speculative contact behavior depend heavily on small implementation choices like Baumgarte bias, relaxation sweeps, and warm-starting order. **Solver2D** (created by Box2D author Erin Catto while designing Box2D v3) puts **PGS**, **Sticky TGS**, **SoftStep**, and **XPBD** into a clean, readable C codebase fed by identical contact manifolds so you can compare them apples-to-apples—or extract the exact solver that fits your game.

For Directed Games developers building 2D platformers, physics puzzlers, vehicle suspensions, or custom WebGPU/TypeScript physics engines, Solver2D is an unmatched engineering reference for turning raw contact manifolds into rock-solid stacks and responsive friction.

## Technical Architecture & Key Source Files

All four solvers share a common effective-mass formulation—$K(d) = m_A + m_B + i_A (r_A \times d)^2 + i_B (r_B \times d)^2$—and common velocity/position integration in [`src/solve_common.c`](https://github.com/erincatto/solver2d/blob/1e0492d81f68c7831cfa549699dd98bcb8454060/src/solve_common.c#L10-L91) (`s2IntegrateVelocities`, `s2FinalizePositions`, [`massCoefficient`](https://github.com/erincatto/solver2d/blob/1e0492d81f68c7831cfa549699dd98bcb8454060/src/solve_common.c#L219-L272), [`s2StoreContactImpulses`](https://github.com/erincatto/solver2d/blob/1e0492d81f68c7831cfa549699dd98bcb8454060/src/solve_common.c#L396-L410)), while diverging cleanly in how they schedule substeps, bias, and friction:

- **Projected Gauss-Seidel (PGS):** [`src/solve_pgs.c`](https://github.com/erincatto/solver2d/blob/1e0492d81f68c7831cfa549699dd98bcb8454060/src/solve_pgs.c#L39-L170) (`normalImpulse`, `maxFriction`, `s2Solve_PGS`) integrates velocities once per outer frame $dt$, runs sequential velocity-impulse sweeps clamping accumulated normal impulses to $[0, \infty)$ and tangent impulses to $\pm \mu \lambda_n$ with Baumgarte overlap bias and speculative positive-gap velocity limits, then drifts positions once.
- **Sticky Temporal Gauss-Seidel (Sticky TGS):** [`src/solve_tgs_sticky.c`](https://github.com/erincatto/solver2d/blob/1e0492d81f68c7831cfa549699dd98bcb8454060/src/solve_tgs_sticky.c#L54-L415) (`frictionPersisted`, `frictionConfirmed`, `adjustedSeparation`, `totalNormalImpulse`, `s2SolveContacts_TGS_Sticky`) substeps integration, updates rotated lever arms per substep, and persists world-matched friction anchors (invalidating when normal dot `< 0.98`, anchor gap `> 2 * slop`, or strict friction clipping occurs) to eliminate slow sliding on slopes, followed by unbiased relaxation sweeps.
- **SoftStep (Box2D v3 lineage):** [`src/solve_soft_step.c`](https://github.com/erincatto/solver2d/blob/1e0492d81f68c7831cfa549699dd98bcb8454060/src/solve_soft_step.c#L16-L310) (`s2WarmStartContacts_Fixed`, `massScale`, `contactHertz`, `extraIterations`) models contacts as damped springs parameterized by `contactHertz` (doubled against static bodies and capped at $0.25/h$). Each substep integrates, optionally warm-starts, solves soft-biased rows using updated gaps with fixed lever arms, drifts, and runs a single unbiased relaxation pass when `extraIterations > 0`.
- **Extended Position-Based Dynamics (XPBD):** [`src/solve_xpbd.c`](https://github.com/erincatto/solver2d/blob/1e0492d81f68c7831cfa549699dd98bcb8454060/src/solve_xpbd.c#L88-L529) (`baseCompliance`, `maxLambda`, `Cdot`, `maxFrictionImpulse`, `s2Solve_XPBD`, `s2ComputeAngularVelocity`) predicts substep poses, resolves penetration and static-friction displacement directly in position space with recomputed lever arms, reconstructs velocities from corrected motion divided by $h$, and applies a post-step velocity pass for restitution/kinetic friction.

## Integration & Implementation Playbook

1. **Freeze world units and manifold layout per outer step:** Keep positions, masses, times, and angles in consistent SI units (m, kg, s, rad). Supply 1–2 contact points per manifold with body ordering `A -> B`, unit normal `n`, right tangent `t = (ny, -nx)`, friction $\mu$, signed gap $s_0$, and body-local anchors (subtracting local centers of mass before rotating into world lever arms).
2. **Isolate solver state and caches:** Store persistent bodies and manifolds in the world, but give each solver independent scratch constraints and sticky-friction caches so switching solvers at runtime never leaks stale impulses or anchors across modes.
3. **Solve normals before tangents within each manifold:** Compute effective masses $M = 1/K$ (zeroing singular rows where $K \le 0$), track accumulated translations $\Delta c$ from zero each step so updated gaps evaluate accurately without floating-point drift, and commit $\Delta c$ into world centers only at the end of the step.
4. **Start with a clean baseline profile before tuning:** Bring up your port at `dt = 1/60 s`, `4` iterations/substeps, `1` extra relaxation sweep, Baumgarte $\beta = 0.2$, `slop = 0.005 m`, correction cap `V = 2 m/s`, `contactHz = 30`, and cold starts. Only enable PGS warm-starting after fixing the initialization order to read the live manifold separation before checking scratch values.
5. **Respect unit differences in diagnostics:** Velocity solvers report impulses in $\text{kg}\cdot\text{m/s}$, whereas XPBD position multipliers are in $\text{kg}\cdot\text{m}$; note that XPBD's tangent report divides by $h$ even after kinetic friction overwrites it with a velocity impulse, so treat XPBD tangent telemetry carefully.

## Performance Budget, Trade-offs & Verification

- **Per-step row complexity:** For $P$ active contact points, $I$ PGS iterations, $S$ substeps, and $R$ sticky relaxation sweeps, worst-case constraint row visits are $2PI$ (PGS), $2P(S + R)$ (Sticky TGS), $2PS(1 + [\text{extra} > 0])$ (SoftStep, plus $PS$ if warm-started), and $4PS$ (XPBD: position + velocity passes). SoftStep and Sticky TGS deliver noticeably stiffer tall stacks per millisecond than vanilla PGS without XPBD's extra velocity-reconstruction pass.
- **Common pitfalls:** Flipped moment signs or unsubtracted center-of-mass offsets cause phantom angular spin. Sticky TGS divides total normal impulse by `0.5 * mu` per point even for single-point contacts—confusing that with per-point bounds causes unexpected slip. Forgetting to clear $\Delta c$ or capping separation speed causes explosive pop-out on deep overlaps.
- **Verification checks:**
  - *Analytic single-contact fixture:* Static body A, unit-mass body B with zero inverse inertia and zero lever arms, $n = (0, 1)$, $\mu = 0.5$, $s_0 = 0$, $v_B = (2, -1)\text{ m/s}$, $h = dt = 0.125\text{ s}$, $V = 2\text{ m/s}$, 1 sweep/substep, cold start:
    - PGS must produce normal impulse `1`, tangent impulse `-0.5`, final $v_B = (1.5, 0)$, and displacement `(0.1875, 0)`.
    - XPBD must produce $\lambda_n = 0.125$, corrected displacement `(0.25, 0)`, kinetic impulse `-0.5`, and final $v_B = (1.5, 0)`.
    - Sticky TGS must produce tangent impulse `-0.25` and set friction persistence to `false`.
  - *Speculative & friction-free bounds:* At $\mu = 0$, assert zero tangential velocity change; in PGS with $s_0 = h$, assert zero normal impulse at $v_n = -1$ and impulse `1` at $v_n = -2$.
  - *SoftStep relaxation invariance:* Confirm `extraIterations = 1` and `3` execute the same single relaxation pass per substep and match final state within `1e-6`.

## Source & Licensing

- **Repository:** [erincatto/solver2d](https://github.com/erincatto/solver2d)
- **License:** MIT — permissive for commercial and indie games, both as a C reference library and for ports into TypeScript, Rust, or WASM.
