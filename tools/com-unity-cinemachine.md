---
title: Unity Cinemachine (Impulse Camera Shake)
tagline: World-space propagating camera-shake impulse system with speed-of-sound delay, distance falloff, and channel mixing.
kind: library
category: gameplay-physics
tags:
  - camera-shake
  - impulse-system
  - cinemachine
  - game-feel
  - camera-rig
  - csharp
  - spatial-fx
license: ""
repo_url: https://github.com/Unity-Technologies/com.unity.cinemachine
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/Unity-Technologies/com.unity.cinemachine.git
author:
  github: Unity-Technologies
  name: Unity Technologies
  url: https://github.com/Unity-Technologies
agent_prompt: |
  First read the README and LICENSE files inside Unity-Technologies/com.unity.cinemachine carefully (note: Unity packages often use the Unity Companion License rather than MIT/Apache, so verify license compatibility before copying or porting any code).
  Inspect the world-space propagating impulse architecture in `com.unity.cinemachine/Runtime/Impulse/CinemachineImpulseDefinition.cs` (`ImpulseChannel`, `ImpulseType`, `PropagationSpeed`, `CreateAndReturnEvent`, `GetSignal`), `CinemachineImpulseManager.cs` (`GetValueAt`, `EvaluateDissipationScale`, `DistanceDecay`, `GetDecayedSignal`, `GetImpulseAt`, `GetStrongestImpulseAt`, `CurrentTime`), and `CinemachineImpulseListener.cs` (`ApplyAfter`, `GetReaction`, `Reset`, `PostPipelineStageCallback`).
  Implement an original, clean-room port of this propagating spatial impulse concept into the user's game engine (e.g. Three.js/WebGPU TypeScript, Godot, or Rust) with timestamped world origins, retarded local age `a = now - start - d / max(1, v)`, channel bitmasks, smooth cubic distance falloff, additive vs strongest mixing, and transient per-frame pose deltas that never feed back into the base camera transform.
  Ask before modifying existing camera controllers or adding dependencies.
  Verify with the fake-clock fixture (origin `(0,0,0)`, start `10s`, `T=1s`, `R=0`, `D=8m`, `v=8m/s`, spread `0.5`, linear curve `1-u`, vector `(4,0,0)`, listener `(4,0,0)`): assert miss at `10.49s`, hit at `10.5s`, exact delta `(1.5,0,0)` at `10.75s` (`(3,0,0)` with gain `2`), miss at `11.5s`, pruning at `12s`, 2D-vs-3D distance checks, and additive vs largest mixing rules.
verify_note: Reviewed Unity-Technologies/com.unity.cinemachine C# ImpulseDefinition, ImpulseManager, and ImpulseListener scripts; verify Unity Companion License terms upstream before use.
---

> Open-source project by **[Unity-Technologies](https://github.com/Unity-Technologies)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Hard-coded global screen-shake timers feel flat in 3D worlds: a distant mortar strike shouldn't rattle the camera the exact millisecond it explodes or hit with the same jolt as a footstep right beneath the player. **Cinemachine's Impulse System** solves this by treating camera shake as **propagating physical shockwaves in world space**—emitting timestamped signals from any gameplay event and sampling them at every active camera with travel-time delay, smooth distance attenuation, and bitmask channel filtering.

For Directed Games developers designing punchy combat, explosions, earthquakes, or vehicle impacts in Three.js, WebGPU, Godot, or native engines, Cinemachine's impulse manager is a clean, physics-free architecture that keeps emitters completely decoupled from camera rigs.

## Technical Architecture & Key Source Files

The system separates **event emission** (world origin, start timestamp, envelope, waveform), **centralized event management & mixing**, and **per-camera listener application**:

- **Impulse Definitions & Signal Samplers:** [`ImpulseChannel`](https://github.com/Unity-Technologies/com.unity.cinemachine/blob/d4eb4f2b90295cdd615a49d5cbbc89f9f0fa46d5/com.unity.cinemachine/Runtime/Impulse/CinemachineImpulseDefinition.cs#L26-L70), [`ImpulseType`](https://github.com/Unity-Technologies/com.unity.cinemachine/blob/d4eb4f2b90295cdd615a49d5cbbc89f9f0fa46d5/com.unity.cinemachine/Runtime/Impulse/CinemachineImpulseDefinition.cs#L95-L110), [`PropagationSpeed`](https://github.com/Unity-Technologies/com.unity.cinemachine/blob/d4eb4f2b90295cdd615a49d5cbbc89f9f0fa46d5/com.unity.cinemachine/Runtime/Impulse/CinemachineImpulseDefinition.cs#L190-L221), [`CreateAndReturnEvent`](https://github.com/Unity-Technologies/com.unity.cinemachine/blob/d4eb4f2b90295cdd615a49d5cbbc89f9f0fa46d5/com.unity.cinemachine/Runtime/Impulse/CinemachineImpulseDefinition.cs#L323-L354), and [`GetSignal`](https://github.com/Unity-Technologies/com.unity.cinemachine/blob/d4eb4f2b90295cdd615a49d5cbbc89f9f0fa46d5/com.unity.cinemachine/Runtime/Impulse/CinemachineImpulseDefinition.cs#L383-L402) configure channel bitmasks, propagation modes (`Propagating` at speed `v`, default `343 m/s`; `Dissipating` with instantaneous speed `9,999,999`; `Uniform` global shake), sustain duration $T$, dissipation width $D$, and spread $s \in [0, 1]$.
- **Retarded Age, Distance Falloff & Multi-Event Mixing:** [`GetValueAt`](https://github.com/Unity-Technologies/com.unity.cinemachine/blob/d4eb4f2b90295cdd615a49d5cbbc89f9f0fa46d5/com.unity.cinemachine/Runtime/Impulse/CinemachineImpulseManager.cs#L96-L128), [`EvaluateDissipationScale`](https://github.com/Unity-Technologies/com.unity.cinemachine/blob/d4eb4f2b90295cdd615a49d5cbbc89f9f0fa46d5/com.unity.cinemachine/Runtime/Impulse/CinemachineImpulseManager.cs#L168-L176), [`DistanceDecay`](https://github.com/Unity-Technologies/com.unity.cinemachine/blob/d4eb4f2b90295cdd615a49d5cbbc89f9f0fa46d5/com.unity.cinemachine/Runtime/Impulse/CinemachineImpulseManager.cs#L234-L286), [`GetDecayedSignal`](https://github.com/Unity-Technologies/com.unity.cinemachine/blob/d4eb4f2b90295cdd615a49d5cbbc89f9f0fa46d5/com.unity.cinemachine/Runtime/Impulse/CinemachineImpulseManager.cs#L294-L340), [`GetImpulseAt`](https://github.com/Unity-Technologies/com.unity.cinemachine/blob/d4eb4f2b90295cdd615a49d5cbbc89f9f0fa46d5/com.unity.cinemachine/Runtime/Impulse/CinemachineImpulseManager.cs#L357-L393), [`GetStrongestImpulseAt`](https://github.com/Unity-Technologies/com.unity.cinemachine/blob/d4eb4f2b90295cdd615a49d5cbbc89f9f0fa46d5/com.unity.cinemachine/Runtime/Impulse/CinemachineImpulseManager.cs#L403-L449), and [`CurrentTime`](https://github.com/Unity-Technologies/com.unity.cinemachine/blob/d4eb4f2b90295cdd615a49d5cbbc89f9f0fa46d5/com.unity.cinemachine/Runtime/Impulse/CinemachineImpulseManager.cs#L451-L485) evaluate both the waveform and envelope at the listener's **retarded local age** $a = t_{\text{now}} - t_{\text{start}} - d / \max(1, v)$, shifting the whole wave cleanly across distance. Spatial attenuation stays `1` inside radius $R$, drops to `0` at $d - R \ge D$, and curves smoothly via $1 - 3t^2 + 2t^3$ with bias $b = 0.1 + 0.8s$ in between. Active events are walked newest-first (pruning expired events when $t_{\text{now}} \ge t_{\text{start}} + T + (R + D)/\max(1, v)$) in either **Additive** mode (sum displacements, post-multiply rotation deltas) or **Strongest** mode (keep the event with strictly greatest squared weighted displacement, breaking ties to the newest).
- **Camera Pipeline Listener:** [`ApplyAfter`](https://github.com/Unity-Technologies/com.unity.cinemachine/blob/d4eb4f2b90295cdd615a49d5cbbc89f9f0fa46d5/com.unity.cinemachine/Runtime/Impulse/CinemachineImpulseListener.cs#L18-L25), [`GetReaction`](https://github.com/Unity-Technologies/com.unity.cinemachine/blob/d4eb4f2b90295cdd615a49d5cbbc89f9f0fa46d5/com.unity.cinemachine/Runtime/Impulse/CinemachineImpulseListener.cs#L150-L192), [`Reset`](https://github.com/Unity-Technologies/com.unity.cinemachine/blob/d4eb4f2b90295cdd615a49d5cbbc89f9f0fa46d5/com.unity.cinemachine/Runtime/Impulse/CinemachineImpulseListener.cs#L210-L224), and [`PostPipelineStageCallback`](https://github.com/Unity-Technologies/com.unity.cinemachine/blob/d4eb4f2b90295cdd615a49d5cbbc89f9f0fa46d5/com.unity.cinemachine/Runtime/Impulse/CinemachineImpulseListener.cs#L231-L277) sample the unshaken camera position, scale displacement by listener gain and rotation via unclamped quaternion slerp from identity, optionally rotate translation into camera space, and add the transient correction after the chosen rig stage (e.g., Aim/Noise).

## Integration & Implementation Playbook

1. **Keep Shake Purely Transient:** Query the impulse manager using the camera's *unshaken* base world position each frame and apply the resulting `(translation, quaternion)` delta once at the end of your camera rig stage—never feed shaken output back into next frame's base pose or distance query, or the camera will drift.
2. **Use Channel Masks for Intentional Design:** Reserve bitmask channels for distinct shock categories (e.g., bit 0 footsteps/impacts, bit 1 explosions, bit 2 ambient rumble/quakes) so sniper scopes, UI cameras, or cutscene rigs can listen selectively with custom gain multipliers.
3. **Recycle Records Safely:** Pool event structs to avoid GC churn during combat bursts, but overwrite *every* field on checkout (the upstream clear path leaves some fields untouched), and never hold onto a pooled event reference as a long-lived handle.
4. **Compact Expired Events Cleanly:** Prune expired events during queries—or via a dedicated maintenance pass if cameras can go dormant—using order-preserving compaction instead of repeated middle-of-array shifts so newest-first rotation composition stays deterministic and $O(N)$.
5. **Start Minimal:** For a clean port, implement `Propagating` mode with a normalized descending curve (`1 - u`), validate finite inputs and positive duration/width, and return neutral `(zero, identity)` with `contributed = false` on misses before adding optional secondary reaction noise.

## Performance Budget, Trade-offs & Verification

- **Runtime Cost:** With $L$ active camera listeners and $N$ live impulse events, worst-case work is $L \cdot N$ lifetime, bitmask, distance, and waveform checks per frame (e.g., 4 split-screen cameras × 256 concurrent explosions = 1,024 lightweight evaluations). Memory scales linearly with pool capacity.
- **Common Pitfalls:**
  - *Missing shake:* Check channel bitmask overlap, 3D vs. 2D XY distance mode, retarded arrival time `start + d/v`, and dissipation cutoff `R + D` before debugging the waveform curve.
  - *Order-sensitive rotation composition:* Changing traversal order from newest-first or flipping pre-/post-quaternion multiplication alters combined rotational shake.
  - *Unpruned events:* Because pruning happens inside queries, emitting impulses while zero listeners are active lets expired records linger until the next query; positive duration is also required for automatic expiry.
- **Verification Checklist:**
  - *Fake-clock propagation fixture:* Linear curve `1 - u`, origin `(0,0,0)`, `start = 10 s`, `T = 1 s`, `R = 0`, `D = 8 m`, `v = 8 m/s`, `spread = 0.5`, vector `(4,0,0)`, mask `1`, listener at `(4,0,0)`: assert miss at `10.49 s`, hit at `10.5 s`, exact displacement `(1.5,0,0)` at `10.75 s` (`(3,0,0)` with listener gain `2`), miss at `11.5 s`, and event pruning at `12.0 s` (`1e-6` tolerance).
  - *Mask, 2D/3D & mixing checks:* Verify mask `2` misses; verify listener `(4,0,8)` misses in 3D mode but hits in 2D XY mode; mix two equal-length perpendicular impulses and verify `Additive` sums them while `Strongest` selects the newer one; verify a rotation-only signal preserves weighted rotation in `Additive` mode and returns neutral with `true` in `Strongest` mode.

## Source & Licensing

- **Repository:** [https://github.com/Unity-Technologies/com.unity.cinemachine](https://github.com/Unity-Technologies/com.unity.cinemachine)
- **License:** No SPDX license string was detected in the repository metadata for this listing (Unity packages frequently use the Unity Companion License). **Verify the upstream repository's `LICENSE.md` and redistribution terms directly on GitHub before using or porting code in commercial or non-Unity games.**
