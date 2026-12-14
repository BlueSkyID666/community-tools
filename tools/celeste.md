---
title: "Celeste (Player Controller)"
tagline: "Iconic C# 2D platformer game-feel patterns: coyote time, jump input buffering, variable jump height, and corner correction."
kind: library
category: gameplay-physics
tags:
  - platformer
  - game-feel
  - coyote-time
  - input-buffering
  - corner-correction
  - csharp
  - 2d-physics
license: "MIT"
repo_url: "https://github.com/NoelFB/Celeste"
demo_url: ""
image_url: ""
install_cmd: "git clone https://github.com/NoelFB/Celeste.git"
author:
  github: "NoelFB"
  name: "Noel Berry (NoelFB)"
  url: "https://github.com/NoelFB"
agent_prompt: |
  Before studying or porting platformer game-feel mechanics from `NoelFB/Celeste`, read the upstream `README.md` and `LICENSE` (MIT).

  Inspect these key sections of `Source/Player/Player.cs`:
  - `Source/Player/Player.cs#L23-L33` (`Gravity`)
  - `Source/Player/Player.cs#L48-L54` (`JumpGraceTime`)
  - `Source/Player/Player.cs#L68-L84` (`DashHJumpThruNudge`)
  - `Source/Player/Player.cs#L263-L268` (`normalHitbox`)
  - `Source/Player/Player.cs#L1784-L1796` (`SuperWallJump`)
  - `Source/Player/Player.cs#L2583-L2606` (`UpwardCornerCorrection`)
  - `Source/Player/Player.cs#L3861-L3890` (`RedDashUpdate`)
  - `Source/Player/Player.cs#L3950-L3959` (`ConsumeBuffer`)

  Then port a clean, forgiving platformer controller into the target game repo (TypeScript, C#, Rust, Godot, etc.):
  1. Ask the user before altering existing player movement or collision modules.
  2. Implement independent X/Y AABB sweeps with positive-area overlap (touching edges are clear), separate last-supported-tick (coyote grace) and pending-press-tick (jump buffer) timestamps, variable jump release clamping, and bounded 1–4 unit upward corner-correction probes.
  3. Clear both timing slots immediately upon jump launch (preventing coyote double-jumps) and emit animation/audio triggers strictly from committed launches rather than raw button edges.
  4. Verify with fixed-tick replay tests: 6-tick coyote/buffer boundary checks (tick 105 vs 106, landing on 204 vs 205), held vs early-release apex height, exact rising corner-correction fixture (`anchor=(20,30)`, solid `X=[22,30], Y=[12,19]` snapping to `(18,29)` retaining velocity), and zero-velocity left-first tie-breaking.
verify_note: "Reviewed NoelFB/Celeste Source/Player/Player.cs gravity, grace, hitbox, corner correction, and dash nudge constants at commit 1b0ce45."
---

> Open-source project by **[NoelFB](https://github.com/NoelFB)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

The difference between a stiff, frustrating platformer and an unforgettable one rarely comes down to art—it comes down to a handful of invisible millisecond and sub-pixel forgiveness rules. **Celeste's** open-sourced `Player.cs` (published by Noel Berry) is the industry's canonical reference for **forgiving platformer game feel**: decoupling jump intent from exact floor contact via coyote grace and input buffering, shaping jump arcs on early button release, and automatically nudging a rising player around ceiling corners by a few pixels instead of slamming them to a dead stop.

For Directed Games teams and coding agents crafting 2D action platformers, metroidvanias, or tight precision browser games in TypeScript, Godot, Rust, or Unity, porting these bounded timing and collision-probe primitives turns raw AABB physics into crisp, responsive movement within a single afternoon.

## Technical Architecture & Key Source Files

Celeste encodes its movement tuning as explicit physical constants and local geometric recovery probes inside `Player.cs`.

- **Core tuning & hitbox constants**: [`Player.cs#L23-L54`](https://github.com/NoelFB/Celeste/blob/1b0ce45c75e05649ae91b44a8bb6b196684e4352/Source/Player/Player.cs#L23-L54) (`Gravity`, `JumpGraceTime`) and [`Player.cs#L263-L268`](https://github.com/NoelFB/Celeste/blob/1b0ce45c75e05649ae91b44a8bb6b196684e4352/Source/Player/Player.cs#L263-L268) (`normalHitbox`) establish the `8 x 11` standing collision box, `0.10 s` coyote jump grace window, `-105` launch velocity constant, and `0.20 s` variable jump hold duration.
- **Upward ceiling corner correction**: [`Player.cs#L2583-L2606`](https://github.com/NoelFB/Celeste/blob/1b0ce45c75e05649ae91b44a8bb6b196684e4352/Source/Player/Player.cs#L2583-L2606) (`UpwardCornerCorrection`) fires when an upward sweep hits a solid ceiling. For non-positive horizontal speed (`vx <= 0`), it probes `1..4` units left and `1` unit up; for non-negative speed (`vx >= 0`), it probes `1..4` units right (trying left first when `vx == 0`). The first solid-free probe shifts the player around the ledge corner while preserving full upward velocity instead of killing momentum.
- **Buffer consumption & horizontal dash one-way nudge**: [`Player.cs#L68-L84`](https://github.com/NoelFB/Celeste/blob/1b0ce45c75e05649ae91b44a8bb6b196684e4352/Source/Player/Player.cs#L68-L84) (`DashHJumpThruNudge`), [`Player.cs#L1784-L1796`](https://github.com/NoelFB/Celeste/blob/1b0ce45c75e05649ae91b44a8bb6b196684e4352/Source/Player/Player.cs#L1784-L1796) (`SuperWallJump`), and [`Player.cs#L3861-L3959`](https://github.com/NoelFB/Celeste/blob/1b0ce45c75e05649ae91b44a8bb6b196684e4352/Source/Player/Player.cs#L3861-L3959) (`RedDashUpdate`, `ConsumeBuffer`) show how special-move branches clear grace and consume buffered jump presses cleanly, and how horizontal red dashes check overlapping one-way platforms within `<= 6` units of penetration, nudging the player upward by the integer-truncated overlap so clipping the lip of a platform never breaks flow.

## Integration & Implementation Playbook

Coordinate and state contracts for a clean, standalone 60 Hz port:

- **Coordinate & overlap convention**: Use world units with `+X` right, `+Y` down, bottom-center player anchor, and an `8 x 11` standing AABB. Define overlap strictly by positive intersection area so touching edges never trigger false collisions. One-way platforms block only downward crossings from above.
- **Independent timing slots**: Track `lastSupportedTick` (coyote grace), `pendingJumpPressTick` (input buffer), and `jumpHoldDeadlineTick` separately. Clear all three on spawn/respawn, and clear *both* grace and buffer slots immediately on any jump launch so a player can never double-jump off a ledge.

Step-by-step build sequence:

1. **Build independent X/Y sweeps & support checks**: Sweep X then Y against static solids (and one-way tops on downward motion), snapping contacts cleanly to blocking faces. Refresh `lastSupportedTick = currentTick` only when `vy >= 0`, horizontally overlapping a blocking top face, and resting directly on it.
2. **Wire fixed-tick update order (`60 Hz`)**: Each tick, sample inputs (`axis in [-1, 1]`, rising `jumpPressed` edge, current `jumpHeld` bit) → refresh support → check jump eligibility → apply variable-jump release clamp and gravity (`+900 / 60` per tick, terminal velocity `+160`) → sweep X then Y → publish pose and committed jump events.
3. **Implement grace, buffering & variable height**: Record `pendingJumpPressTick` on each fresh button press edge (never while held). Authorize launch when both press age `< 6` ticks (`0..5`) and support age `< 6` ticks (`0..5`). On launch, set `vy = -105`, clear both timing slots, set `jumpHoldDeadlineTick = tick + 12`, and emit a one-tick jump event for audio/VFX. Before that deadline, the first tick where `jumpHeld` is false clamps `vy = max(vy, -45)` and ends the hold window.
4. **Add bounded upward corner correction**: Whenever a rising Y sweep stops against a solid ceiling, probe `1..4` units horizontally (left for `vx <= 0`, right for `vx >= 0`, left first at `vx == 0`) at `y - 1` against solids only. On the first clear slot, commit the offset, retain `vy`, and end vertical movement for that tick; if all probes fail, keep the contact anchor and zero `vy`.
5. **Optional horizontal dash platform nudge**: If implementing horizontal dashes, check one-way platforms in deterministic level order before normal movement, requesting `trunc(platformTop - playerBottom)` when penetration is `<= 6` units through a solid-blocked vertical sweep.

## Performance Budget, Trade-offs & Verification

- **Per-player cost**: Timing and input buffering take `O(1)` memory and work. Against a flat list of `S` solids and `P` one-way platforms, upward corner correction runs at most `8 * S` AABB tests *only* on ticks where a rising jump hits a ceiling (negligible with spatial hashing or grid broadphase). Instrument corner-correction hit rates, probe counts, and nudge deltas during playtesting to verify level geometry isn't secretly fighting the player.
- **Common pitfalls**:
  - *Accidental ledge double-jumps*: Happen when walking off a ledge refreshes or fails to clear `lastSupportedTick` or `pendingJumpPressTick` upon jumping.
  - *Off-by-one landing drops*: A jump buffered right before touchdown fails if expiry runs before landing or if `age <= 6` vs `age < 6` drifts by a frame; inspect tick ordering carefully.
  - *Asymmetric corner nudging*: Caused by touching-edge overlap bugs or omitting the symmetric right-hand probe completion.
- **Verification checks**:
  - *Timing window boundaries*: With last support at tick `100`, verify a press at `105` launches once and a press at `106` does not. With a jump press at `200` and landing on the sweep at `204`, assert launch triggers on `205`; shift landing to `205` and verify no launch at `206`. Confirm releasing jump one tick after takeoff yields a strictly lower apex than holding through the window.
  - *Exact upward corner-correction fixture*: Place contact-resolved anchor at `(20, 30)` with `v = (-20, -90)` and a single solid spanning `X = [22, 30], Y = [12, 19]`. Probe 1 at `(19, 29)` (`X = [15, 23]`) overlaps by 1 unit; probe 2 at `(18, 29)` touches `X = 22` cleanly and must commit `(18, 29)` while retaining `v = (-20, -90)`. Block all probes and verify zero offset with `vy = 0`; set `vx = 0` with both sides open and assert the left probe wins. For red-dash overlap with bottom `30` and platform top `25.25`, confirm truncated nudge `-4` leaves `0.75` overlap; confirm penetration `6` requests `-6` while `6.25` requests nothing.

## Source & Licensing

- **Repository**: [https://github.com/NoelFB/Celeste](https://github.com/NoelFB/Celeste)
- **License**: `MIT` — permissive open-source license allowing educational study and clean-room or direct integration with attribution.
