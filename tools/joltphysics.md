---
title: Jolt Physics (Vehicle Suspension)
tagline: Production C++ rigid-body physics engine featuring effective-mass suspension springs, bump-stop constraints, and anti-roll coupling.
kind: library
category: gameplay-physics
platforms:
  - universal
  - cpp
tags:
- physics
- vehicle-suspension
- jolt-physics
- cpp
- anti-roll-bar
- constraints
- gameplay
license: MIT
repo_url: https://github.com/jrouwe/JoltPhysics
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/jrouwe/JoltPhysics.git
author:
  github: jrouwe
  name: Jorrit Rouwe
  url: https://github.com/jrouwe
agent_prompt: |
  You are helping integrate jrouwe/JoltPhysics or port its vehicle suspension, effective-mass spring tuning, and anti-roll bar constraint math into this game's physics engine (native C++ or JS/WASM/Three.js).

  1. Read the upstream README and MIT license at https://github.com/jrouwe/JoltPhysics first.
  2. Inspect these core vehicle constraint files and symbols:
     - Jolt/Physics/Vehicle/VehicleConstraint.cpp (`mSuspensionLength`, `mAntiRollBarImpulse`, `effective_mass`, `mSuspensionMinLength`)
     - Jolt/Physics/Vehicle/WheeledVehicleController.cpp (`GetSuspensionLambda`)
     - Jolt/Physics/Vehicle/VehicleAntiRollBar.cpp (`mStiffness`)
  3. Ask the user before adding JoltPhysics/Jolt.js dependencies or replacing an existing vehicle controller.
  4. Preserve SI units (meters, kg, seconds, N*s), compute stiffness and damping from per-wheel effective mass (`k = m_eff * omega^2`, `c = 2 * m_eff * zeta * omega`), separate minimum-length bump-stop constraints from the suspension spring, and apply anti-roll impulses only when both paired wheels are in ground contact.
  5. Verify with Jolt's quantitative fixture: for `m_eff = 250 kg`, `f = 2 Hz`, `zeta = 0.7`, confirm `k ≈ 39,478 N/m` and `c ≈ 4,398 N*s/m`; for a `0.02 m` left/right travel delta with `3000 N/m` bar stiffness at `60 Hz`, confirm equal-and-opposite `1 N*s` impulses that clear to `0` the instant either wheel lifts off the ground.
verify_note: Reviewed jrouwe/JoltPhysics VehicleConstraint, WheeledVehicleController, and VehicleAntiRollBar sources.
capabilities:
  - gameplay-physics
  - physics-vehicles
  - character-controller
  - environmental-interaction
search_terms:
  - AAA physics engine
  - Jolt WASM vehicles
  - character controller physics
  - rigid body simulation
technology:
  - C++
  - WebAssembly
threejs_integration: ready
feature_compat:
  wasm-compat: native
  vehicles: native
  character-virtual: native
related:
  - threejs-skills
  - rapier
  - newton
  - box2d
---

> Open-source project by **[jrouwe](https://github.com/jrouwe)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Arcade and sim-cade driving games fall apart when suspension springs either explode on stiff bumps or sag wildly whenever designers tweak chassis mass or wheelbase. **Jolt Physics** (used in *Horizon Forbidden West* and widely available natively and via WebAssembly for browser 3D games) solves vehicle stability by deriving suspension stiffness and damping directly from each wheel's **chassis effective mass**, enforcing hard travel limits through dedicated solver constraints, and stabilizing body roll with paired **anti-roll bars**.

Whether you run Jolt directly (via C++ or its official WASM bindings in Three.js/WebGPU scenes such as off-road desert driving) or port its suspension math into a custom rigid-body solver, Jolt's vehicle constraint implementation is an exemplary reference for predictable, designer-friendly handling.

## Technical Architecture & Key Source Files

Jolt's wheeled vehicle architecture splits contact detection, frequency-tuned spring solving, anti-roll coupling, and tire friction across three core files:

- **Effective-Mass Spring & Damping Derivation:** Inside [`VehicleConstraint.cpp`](https://github.com/jrouwe/JoltPhysics/blob/c7e6431b4af59fddd451d00f927eef6886bd75b5/Jolt/Physics/Vehicle/VehicleConstraint.cpp#L444-L460) (`effective_mass`), Jolt avoids raw stiffness guesswork by measuring the chassis's inertial resistance at each wheel's force application point (either explicit or at the midpoint of min/max suspension travel). Letting $a = r \times (-\hat{u})$ be the cross product of the center-of-mass lever arm with negative up, effective mass is:
  $$m_{\text{eff}} = \frac{1}{m^{-1} + a \cdot I^{-1} a}$$
  Given designer-friendly natural frequency $f$ (Hz) and damping ratio $\zeta$, angular frequency $\omega = 2\pi f$ directly yields spring stiffness $k = m_{\text{eff}} \omega^2$ and damping $c = 2 m_{\text{eff}} \zeta \omega$.
- **Travel Tracking & Hard Bump Stops:** [`VehicleConstraint.cpp`](https://github.com/jrouwe/JoltPhysics/blob/c7e6431b4af59fddd451d00f927eef6886bd75b5/Jolt/Physics/Vehicle/VehicleConstraint.cpp#L231-L251) tracks current [`mSuspensionLength`](https://github.com/jrouwe/JoltPhysics/blob/c7e6431b4af59fddd451d00f927eef6886bd75b5/Jolt/Physics/Vehicle/VehicleConstraint.cpp#L231-L251) against max length plus preload (`error = length - maxLength - preload`), while bottoming out below [`mSuspensionMinLength`](https://github.com/jrouwe/JoltPhysics/blob/c7e6431b4af59fddd451d00f927eef6886bd75b5/Jolt/Physics/Vehicle/VehicleConstraint.cpp#L504-L524) engages a separate rigid contact constraint instead of cranking spring stiffness to unstable values.
- **Anti-Roll Bar Coupling:** Defined in [`VehicleAntiRollBar.cpp`](https://github.com/jrouwe/JoltPhysics/blob/c7e6431b4af59fddd451d00f927eef6886bd75b5/Jolt/Physics/Vehicle/VehicleAntiRollBar.cpp#L12-L23) (`mStiffness`) and evaluated in [`VehicleConstraint.cpp`](https://github.com/jrouwe/JoltPhysics/blob/c7e6431b4af59fddd451d00f927eef6886bd75b5/Jolt/Physics/Vehicle/VehicleConstraint.cpp#L280-L300) (`mAntiRollBarImpulse`), each bar couples a left/right wheel pair *only when both wheels have ground contact*. The roll impulse $(\text{length}_R - \text{length}_L) \cdot k_{\text{bar}} \cdot \Delta t$ is applied negatively to the left wheel and positively to the right wheel, and immediately zeroed if either wheel becomes airborne.
- **Normal-Load-Capped Tire Response:** [`WheeledVehicleController.cpp`](https://github.com/jrouwe/JoltPhysics/blob/c7e6431b4af59fddd451d00f927eef6886bd75b5/Jolt/Physics/Vehicle/WheeledVehicleController.cpp#L668-L678) reads solved normal support impulses via `GetSuspensionLambda` to bound longitudinal drive/brake forces and lateral tire friction realistically.

## Integration & Implementation Playbook

1. **Standardize Wheel Contracts in SI Units:** Per wheel, store chassis-local attachment point, unit suspension axis, min/max travel (m), preload, contact hit point, normal, contacted body reference, and accumulated impulse ($\text{N}\cdot\text{s}$). Always include angular velocity terms ($\omega \times r$) for both chassis and moving ground platforms, and invalidate cached contacts on a miss.
2. **Trace Wheels, Then Couple Anti-Roll Before Solving:** Cast rays or swept cylinders/spheres along each wheel's suspension axis to record length and ground body velocity. Immediately compute anti-roll bar impulses for every grounded axle pair (zeroing pairs with an airborne wheel).
3. **Prefer Compliant Constraints Over Explicit Forces:** Inside Jolt (or any sequential-impulse solver), express suspension as a soft unilateral constraint so stiff springs remain unconditionally stable at 60 Hz. If building a minimal explicit-force prototype, compute $\max(0, -k \cdot \text{error} - c \cdot \dot{L})\Delta t + J_{\text{bar}}$ clamped non-negative—and never apply both an explicit force and a solver spring to the same wheel.
4. **Drive Tires & Visuals From Solved State:** Pass solved normal loads to your tire friction circle, feed steering/engine/brake torques into the controller, and drive visual wheel meshes strictly from measured suspension travel (keeping render-frame interpolation decoupled from fixed physics ticks).

## Performance Budget, Trade-offs & Verification

- **Solver Stability vs. Cost:** Swept wheel shapes (cylinder/sphere casts) cost more broadphase/narrowphase work than single rays but prevent abrupt snagging on curbs and sharp terrain creases. Profile contact queries separately from constraint solver iterations, and monitor bump-stop engagement frequency—frequent minimum-travel hits indicate under-damped springs or excessive vehicle weight.
- **Common Pitfalls:**
  - *Visual levelness masking wheel lift:* Excessive anti-roll stiffness keeps the chassis flat in turns while silently lifting the inside tire and killing traction; graph left/right contact flags and normal loads during cornering tests.
  - *Moving-platform drift:* Failing to cache the hit rigid body prevents applying equal-and-opposite reaction impulses to bridges, ferries, or elevators.
- **Verification Harness:**
  - *Effective-mass & anti-roll fixture:* For $m_{\text{eff}} = 250\text{ kg}$, $f = 2\text{ Hz}$, $\zeta = 0.7$, verify $k \approx 39{,}478\text{ N/m}$ and $c \approx 4{,}398\text{ N}\cdot\text{s/m}$. With left/right length difference `0.02 m`, bar stiffness `3000 N/m`, and `60 Hz` step, verify equal-and-opposite bar impulses of `1.0 N·s`; lift one wheel and confirm both impulses reset to `0`.
  - *Dynamic driving tests:* Roll one wheel over a curb step, repeat across both front wheels simultaneously, then hold a fixed-speed steady turn—logging contact loss, peak roll angle, and settling time.

## Source & Licensing

- **Repository:** [https://github.com/jrouwe/JoltPhysics](https://github.com/jrouwe/JoltPhysics)
- **License:** MIT — permissive for native and WebAssembly commercial and indie games.
