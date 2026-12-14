---
title: Procedural IK Wall-Walking Spider
tagline: Multi-legged procedural gait scheduler and 6-direction surface foothold prober for wall-climbing creatures in Unity C#.
kind: library
category: rigging-animation
tags:
  - procedural-animation
  - inverse-kinematics
  - gait-scheduling
  - wall-walking
  - spider-ik
  - locomotion
  - csharp
license: ""
repo_url: https://github.com/PhilS94/Unity-Procedural-IK-Wall-Walking-Spider
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/PhilS94/Unity-Procedural-IK-Wall-Walking-Spider.git
author:
  github: PhilS94
  name: PhilS94
  url: https://github.com/PhilS94
agent_prompt: |
  Before copying or porting any code, read the README and check the repository root of PhilS94/Unity-Procedural-IK-Wall-Walking-Spider to verify its licensing terms.
  Inspect the decoupled step demand, queue/tetrapod gait scheduler, and 6-probe surface foothold finder in `Assets/Scripts/IKStepper.cs` (`updateCasts`, `getCast`, `allowedToStep`, `Step`, `calculateDesiredPosition`, `findTargetOnSurface`, `getLastResortTarget`) and `Assets/Scripts/IKStepManager.cs` (`DefaultExecutionOrder`, `LateUpdate`, `QueueStepMode`, `AlternatingTetrapodGait`, `calculateAverageStepTime`).
  Port this predictive foothold and gait-scheduling layer cleanly into the user's creature rig (Three.js/WebGPU, Godot, Bevy, or Unity) sitting above any analytical or FABRIK/CCDIK solver. In custom ports, use a fixed ordered probe array (rather than relying on dictionary iteration order), validate unique leg IDs and positive frame deltas, skip zero-direction probes explicitly, and double-check the upstream frontal slope-key mismatch if slope rejection is desired.
  Ask before modifying existing IK solvers or physics collision masks.
  Verify with the identity-transform fixture (`L=2.5`, collider bottom `(0,-1,0)`, effector `(0.5,-0.8,0)`, velocity `(1,0,0)`, `M=1.5`, `T=0.25`, `dt=0.125`, `stepHeight=10`): confirm predicted `x=2.25`, airborne midpoint `(1.375,-0.9,0)`, grounded landing reset of cooldown, Wait vs NoWait queue blocking, latched requests, alternating group deadline switching, and visibility-ray occlusion gating.
verify_note: Reviewed PhilS94/Unity-Procedural-IK-Wall-Walking-Spider C# IKStepper and IKStepManager scripts; upstream license not declared in metadata so manual verification is required.
---

> Open-source project by **[PhilS94](https://github.com/PhilS94)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Animating multi-legged insects, mechs, or wall-crawling bosses over arbitrary rocks, arches, and ceilings with hand-authored clips quickly breaks down on uneven terrain. **Unity-Procedural-IK-Wall-Walking-Spider** cleanly decouples **when a leg should lift** (gait scheduling) from **where the foot should land** (six-direction surface probing around a velocity-overshot stance anchor) and **how it travels there** (timed arc swing publishing targets to any IK solver).

Because the scheduler only communicates through an abstract per-leg target interface `(position, normal, grounded)` plus ray/sphere-sweep queries, Directed Games builders can port it straight on top of any Three.js, WebGPU, Godot, or native FABRIK/two-bone IK chain to bring multi-legged creatures to life on arbitrary 3D meshes.

## Technical Architecture & Key Source Files

The system divides responsibility cleanly between per-leg foothold logic (`IKStepper`) and multi-leg coordination (`IKStepManager`):

- **Demand, Admission & Coordinated Gaits:** [`allowedToStep`](https://github.com/PhilS94/Unity-Procedural-IK-Wall-Walking-Spider/blob/047de61354d955454437ee6304af018ac63341da/Assets/Scripts/IKStepper.cs#L293-L345), [`DefaultExecutionOrder`](https://github.com/PhilS94/Unity-Procedural-IK-Wall-Walking-Spider/blob/047de61354d955454437ee6304af018ac63341da/Assets/Scripts/IKStepManager.cs#L17-L23), [`LateUpdate`](https://github.com/PhilS94/Unity-Procedural-IK-Wall-Walking-Spider/blob/047de61354d955454437ee6304af018ac63341da/Assets/Scripts/IKStepManager.cs#L66-L117), [`QueueStepMode`](https://github.com/PhilS94/Unity-Procedural-IK-Wall-Walking-Spider/blob/047de61354d955454437ee6304af018ac63341da/Assets/Scripts/IKStepManager.cs#L119-L172), [`AlternatingTetrapodGait`](https://github.com/PhilS94/Unity-Procedural-IK-Wall-Walking-Spider/blob/047de61354d955454437ee6304af018ac63341da/Assets/Scripts/IKStepManager.cs#L174-L215), and [`calculateAverageStepTime`](https://github.com/PhilS94/Unity-Procedural-IK-Wall-Walking-Spider/blob/047de61354d955454437ee6304af018ac63341da/Assets/Scripts/IKStepManager.cs#L217-L235) support both **Queue mode** (Wait blocking at the head vs. NoWait scanning past blocked legs, checking cooldown and neighbor-swing exclusion for grounded legs while immediately admitting airborne legs) and **Alternating Group Gait** (switching between configured leg groups A and B on fixed or speed-scaled dynamic deadlines).
- **Velocity-Adjusted Stance Prediction:** [`calculateDesiredPosition`](https://github.com/PhilS94/Unity-Procedural-IK-Wall-Walking-Spider/blob/047de61354d955454437ee6304af018ac63341da/Assets/Scripts/IKStepper.cs#L399-L430) projects the live world end-effector onto the body-up plane at the cached local stance height $S$, then computes a lead foothold $P = S + M(D - S) + \mathbf{v}_{\text{eff}} \cdot T$ using stance anchor $D$, overshoot factor $M$ (default `1.5`), measured end-effector velocity, and swing duration $T$.
- **Six-Direction Surface Probing & Fallback:** [`updateCasts`](https://github.com/PhilS94/Unity-Procedural-IK-Wall-Walking-Spider/blob/047de61354d955454437ee6304af018ac63341da/Assets/Scripts/IKStepper.cs#L197-L243), [`getCast`](https://github.com/PhilS94/Unity-Procedural-IK-Wall-Walking-Spider/blob/047de61354d955454437ee6304af018ac63341da/Assets/Scripts/IKStepper.cs#L244-L280), [`findTargetOnSurface`](https://github.com/PhilS94/Unity-Procedural-IK-Wall-Walking-Spider/blob/047de61354d955454437ee6304af018ac63341da/Assets/Scripts/IKStepper.cs#L437-L474), and [`getLastResortTarget`](https://github.com/PhilS94/Unity-Procedural-IK-Wall-Walking-Spider/blob/047de61354d955454437ee6304af018ac63341da/Assets/Scripts/IKStepper.cs#L476-L511) construct six probe segments for $P$ followed by six backup segments for $D$ (`frontal`, `outward`, `downward`, `inward-far`, `inward-mid`, `inward-close`) so legs wrap cleanly onto walls, outer ledges, and undercuts. Every probe first passes a visibility ray from the body origin to the probe start before running its ray or sphere sweep; if nothing hits, the leg falls back to an ungrounded recovery anchor.
- **Arc Swing Interpolation:** [`Step`](https://github.com/PhilS94/Unity-Procedural-IK-Wall-Walking-Spider/blob/047de61354d955454437ee6304af018ac63341da/Assets/Scripts/IKStepper.cs#L352-L392) interpolates start-to-landing position and normal across normalized time $u \in [0, 1)$, adding body-up lift `0.01 * stepHeight * bodyScale * curve(u)` while flagging the foot airborne, then snaps to the exact grounded target and resets cooldown upon completion.

## Integration & Implementation Playbook

1. **Precompute Body-Local Stance & Focal Anchors:** For each leg with chain length $L$, minimum reach $m = 0.2L$, body-up $U$, and root hinge axis $A$, project the rest vector onto the plane normal to $U$, rotate by hinge-limit stride offset, extend to $m + (1 + \text{lengthOffset})(L - m)/2$, and cache stance, recovery (`+4r * recoveryHeight`), and frontal (`+4r * frontalHeight`) anchors in body-local space.
2. **Enforce Per-Frame Execution Order:** Each frame, snapshot IK end-effector positions/velocities/errors, tick stationary and cooldown timers, run serial scheduling so a newly dispatched leg immediately marks itself swinging for subsequent neighbor checks in the same tick, advance active swings by `dt`, and feed published targets into your IK solver.
3. **Use an Explicit Ordered Probe Array:** Instead of relying on dictionary iteration order, store the 12 probes (6 around $P$, 6 around $D$) in a fixed array, skip zero-direction segments safely, gate every landing sweep with a body-origin-to-probe-start visibility raycast, and short-circuit on the first hit. Note that if both old and new targets are airborne, publish the recovery target immediately without launching a swing or resetting cooldown.
4. **Watch Upstream Quirks When Porting:** The upstream frontal slope check compares against the literal `"Frontal"`, which doesn't match the configured frontal key names—decide explicitly whether your port wants strict parity or real slope rejection. Likewise, guard dynamic gait group averages against empty leg lists and zero-speed division (falling back to `maxStepTime`).

## Performance Budget, Trade-offs & Verification

- **Physics Query Budget:** Each dispatched step issues at most 1 root-centered overlap test + 12 visibility rays + 12 landing sweeps (short-circuiting on the first hit, usually within the first 1–3 probes on flat or mildly curved surfaces). Per-frame scheduling across $N$ legs, $Q$ queued entries, and $E$ neighbor edges is $O(N + Q + E)$ with $O(N + E)$ persistent memory plus 12 probe descriptors per leg.
- **Common Pitfalls:**
  - *Frozen follower legs:* In `Wait` queue mode, a single blocked head leg pauses every waiting leg behind it—inspect paused-solver flags and neighbor exclusions, or switch to `NoWait` / alternating groups.
  - *Repeated airborne recovery:* Visibility rays colliding with the spider's own body collider or wrong layer masks reject every valid foothold—exclude the creature's own layers from the step mask.
  - *Abrupt-stop overshoot:* Landing points are sampled once at dispatch using instantaneous end-effector velocity; sharp sudden braking mid-swing can briefly overextend a foot until the next step triggers.
- **Verification Checklist:**
  - *Analytical swing fixture:* Identity body (`+Y` up, scale `1`, collider bottom `(0,-1,0)`, root at origin, `L = 2.5`, zero stance offsets), effector `(0.5,-0.8,0)`, velocity `(1,0,0)`, `M = 1.5`, `T = 0.25`, `dt = 0.125`, `stepHeight = 10`, `curve(0.5) = 1`: assert `D = (1.5,-1,0)`, `S = (0.5,-1,0)`, predicted `x = 2.25`, one airborne midpoint `(1.375,-0.9,0)`, then exact grounded landing `(2.25,-1,0)` with cooldown reset (`1e-6` tolerance).
  - *Scheduler edge cases:* Test strict threshold comparisons (`error > tolerance`, `dist < 0.2L`, `stillTime > limit`), `Wait` vs `NoWait` blocking with a blocked head and eligible follower, latched queue requests surviving demand clears, visibility-ray occlusion blocking a probe's landing cast, and dual-airborne targets publishing immediately without resetting cooldown.

## Source & Licensing

- **Repository:** [https://github.com/PhilS94/Unity-Procedural-IK-Wall-Walking-Spider](https://github.com/PhilS94/Unity-Procedural-IK-Wall-Walking-Spider)
- **License:** No SPDX license string was detected in the repository metadata for this listing. **Verify the upstream repository's license file and redistribution terms directly on GitHub before using or porting code in commercial or redistributed games.**
