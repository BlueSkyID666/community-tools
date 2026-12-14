---
title: Unity InputSystem (Runtime Rebinding)
tagline: Reference C# interactive input rebinding architecture with scored capture windows, override layering, conflict swaps, and JSON persistence.
kind: library
category: ui-hud
tags:
- input-rebinding
- controls
- gamepad
- accessibility
- ui-ux
- csharp
- json-serialization
license: ""
repo_url: https://github.com/Unity-Technologies/InputSystem
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/Unity-Technologies/InputSystem.git
author:
  github: Unity-Technologies
  name: Unity Technologies
  url: https://github.com/Unity-Technologies
agent_prompt: |
  You are helping study Unity-Technologies/InputSystem's runtime rebinding architecture or implement an engine-agnostic interactive input rebinding system (e.g. for browser Gamepad/Keyboard APIs or native games) modeled on its override and conflict-swap patterns.

  1. IMPORTANT LICENSING CHECK: Inspect the upstream repository and Unity Companion License / license files at https://github.com/Unity-Technologies/InputSystem first. No SPDX identifier is recorded in metadata; verify exact license restrictions (Unity Companion License often restricts direct code use outside Unity) and perform a clean-room implementation when targeting non-Unity engines!
  2. Study these reference C# files and symbols:
     - Packages/com.unity.inputsystem/InputSystem/Runtime/Actions/InputActionRebindingExtensions.cs (`PerformInteractiveRebinding`, `WithAction`, `WithoutGeneralizingPathOfSelectedControl`, `m_StartingActuations`, `newPath`, `effectivePath`, `WithTimeout`, `LogWarning`)
     - Assets/Samples/RebindingUI/RebindActionUI.cs (`ResolveActionAndBinding`, `SwapBinding`, `CleanUp`, `WithActionEventNotificationsBeingSuppressed`, `m_RebindStartEvent`)
     - Assets/Samples/RebindingUI/RebindSaveLoad.cs (`SaveBindingOverridesAsJson`)
  3. Ask the user before modifying existing input layers or persistence formats.
  4. Preserve the clean architectural contracts: keep authored default bindings immutable with nullable per-binding-ID overrides (`null` inherits default, `""` disables), persist strictly by stable binding ID (never array index), baseline starting actuations to prevent held sticks/triggers from winning immediately, apply a 50 ms scored capture window (`m - b >= 0.25`) while gating gameplay dispatch, and stage atomic two-slot conflict swaps.
  5. Verify with a fake-clock fixture: Jump defaults to `<Gamepad>/south` and Dash to `<Gamepad>/east`; `south` reaches 0.5 at 100 ms (opening window to 150 ms) and `east` reaches 1.0 at 125 ms -> assert no write before 150 ms, single atomic swap at 150 ms (`Jump -> east`, `Dash -> south`, defaults intact), and clean JSON round-trip even after reordering bindings or reconnecting a new gamepad runtime ID.
verify_note: Reviewed Unity-Technologies/InputSystem interactive rebinding extensions and UI save/load samples; upstream license not declared in metadata.
---

> Open-source project by **[Unity-Technologies](https://github.com/Unity-Technologies)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Player-friendly control remapping is both an accessibility requirement and a notoriously subtle UI/input state problem: drifting analog sticks hijack capture prompts, pressing an already-bound button creates duplicate conflicts, pausing gameplay dispatch without breaking the cancel button is tricky, and saving array indices breaks players' keybinds the moment a patch reorders actions. **Unity's InputSystem** rebinding subsystem and sample UI illustrate a clean production pattern—**immutable authored defaults**, **stable-ID override layers**, **scored capture windows with starting-actuation baselines**, and **JSON override persistence**.

For browser games using the Web Gamepad & Keyboard APIs (as well as native engines), studying these design contracts lets engineers and coding agents build rock-solid, conflict-swapping rebind menus that survive controller reconnects and game updates.

## Technical Architecture & Key Source Files

Unity's rebinding flow separates core override/capture orchestration from UI lifecycle management and persistence:

- **Interactive Rebinding Operation & Baselines:** [`InputActionRebindingExtensions.cs`](https://github.com/Unity-Technologies/InputSystem/blob/2fdaceac36f14640cfd84705f6a1066ea8fcc1a8/Packages/com.unity.inputsystem/InputSystem/Runtime/Actions/InputActionRebindingExtensions.cs#L2820-L2858) (`PerformInteractiveRebinding`, [`WithAction`](https://github.com/Unity-Technologies/InputSystem/blob/2fdaceac36f14640cfd84705f6a1066ea8fcc1a8/Packages/com.unity.inputsystem/InputSystem/Runtime/Actions/InputActionRebindingExtensions.cs#L1545-L1565), [`WithTimeout`](https://github.com/Unity-Technologies/InputSystem/blob/2fdaceac36f14640cfd84705f6a1066ea8fcc1a8/Packages/com.unity.inputsystem/InputSystem/Runtime/Actions/InputActionRebindingExtensions.cs#L1938-L1957)) requires the target action to be disabled, snapshots initial control positions via [`m_StartingActuations`](https://github.com/Unity-Technologies/InputSystem/blob/2fdaceac36f14640cfd84705f6a1066ea8fcc1a8/Packages/com.unity.inputsystem/InputSystem/Runtime/Actions/InputActionRebindingExtensions.cs#L2735-L2766) so held triggers or resting sticks cannot trigger false captures, excludes noisy controls like pointer/touch delta and click counts, and waits `0.05 s` after the first qualifying match to let the strongest intentional actuation win. By default, paths are generalized to portable device-family tokens (unless opted out via [`WithoutGeneralizingPathOfSelectedControl`](https://github.com/Unity-Technologies/InputSystem/blob/2fdaceac36f14640cfd84705f6a1066ea8fcc1a8/Packages/com.unity.inputsystem/InputSystem/Runtime/Actions/InputActionRebindingExtensions.cs#L1769-L1790)), applying [`newPath`](https://github.com/Unity-Technologies/InputSystem/blob/2fdaceac36f14640cfd84705f6a1066ea8fcc1a8/Packages/com.unity.inputsystem/InputSystem/Runtime/Actions/InputActionRebindingExtensions.cs#L542-L550) as an override over [`effectivePath`](https://github.com/Unity-Technologies/InputSystem/blob/2fdaceac36f14640cfd84705f6a1066ea8fcc1a8/Packages/com.unity.inputsystem/InputSystem/Runtime/Actions/InputActionRebindingExtensions.cs#L577-L602) without mutating authored defaults.
- **UI Prompt Lifecycle, Composites & Swapping:** [`RebindActionUI.cs`](https://github.com/Unity-Technologies/InputSystem/blob/2fdaceac36f14640cfd84705f6a1066ea8fcc1a8/Assets/Samples/RebindingUI/RebindActionUI.cs#L176-L220) (`ResolveActionAndBinding`, [`WithActionEventNotificationsBeingSuppressed`](https://github.com/Unity-Technologies/InputSystem/blob/2fdaceac36f14640cfd84705f6a1066ea8fcc1a8/Assets/Samples/RebindingUI/RebindActionUI.cs#L334-L393), [`m_RebindStartEvent`](https://github.com/Unity-Technologies/InputSystem/blob/2fdaceac36f14640cfd84705f6a1066ea8fcc1a8/Assets/Samples/RebindingUI/RebindActionUI.cs#L394-L398), [`CleanUp`](https://github.com/Unity-Technologies/InputSystem/blob/2fdaceac36f14640cfd84705f6a1066ea8fcc1a8/Assets/Samples/RebindingUI/RebindActionUI.cs#L289-L333)) resolves a persistent binding GUID into a current action-local index, walks multi-part composites sequentially (advancing only on completion, not cancellation), restores prior action-map enabled states on exit, and demonstrates guarded two-slot path swaps in [`SwapBinding`](https://github.com/Unity-Technologies/InputSystem/blob/2fdaceac36f14640cfd84705f6a1066ea8fcc1a8/Assets/Samples/RebindingUI/RebindActionUI.cs#L243-L287).
- **ID-Keyed JSON Persistence:** [`RebindSaveLoad.cs`](https://github.com/Unity-Technologies/InputSystem/blob/2fdaceac36f14640cfd84705f6a1066ea8fcc1a8/Assets/Samples/RebindingUI/RebindSaveLoad.cs#L18-L61) (`SaveBindingOverridesAsJson`, alongside missing-ID warnings via [`LogWarning`](https://github.com/Unity-Technologies/InputSystem/blob/2fdaceac36f14640cfd84705f6a1066ea8fcc1a8/Packages/com.unity.inputsystem/InputSystem/Runtime/Actions/InputActionRebindingExtensions.cs#L1295-L1298)) serializes only overridden binding rows keyed by stable binding ID so reordered actions and missing/deleted legacy bindings load gracefully.

## Integration & Implementation Playbook

To build an engine-agnostic, clean-room rebinding module for a browser or native game:

1. **Separate Authored Defaults From Nullable Overrides:** Give every binding a stable UUID/string ID. Store runtime overrides as `{ path, processors, interactions }` where `null` inherits the authored default and `""` explicitly disables the binding. Persist portable device-family paths (e.g., `<Gamepad>/south`, `<Keyboard>/space`)—never volatile OS/browser device handles—and treat currently unplugged device families as unresolved rather than invalid.
2. **Gate Gameplay Dispatch & Snapshot Baselines at Capture Start:** Validate that the target ID is not a composite root. Record each control's starting normalized magnitude $b \in [0, 1]$ (resetting $b \to 0$ if the control later returns to neutral $m \le 0.05$). Suppress gameplay action dispatch while keeping raw device polling and a dedicated cancel shortcut active.
3. **Score Candidates Over a Fixed 50 ms Match Window:** Process events in monotonic millisecond timestamp order. Filter by allowed device families, layout, and exclusions; admit controls with $m - b \ge 0.25$. Open a `50 ms` deadline at the first qualifying event (inclusive of events at the exact deadline), ranking survivors by peak $m - b$, earliest peak timestamp, and deterministic control key. Reject without mutation if the winning device disconnects prior to commit.
4. **Commit Automatic Conflict Swaps Atomically:** Before writing, scan the target's active profile/group for matching canonical effective paths. If zero conflicts exist, commit the override; if *exactly one* compatible slot holds that path, validate that swapping the target's previous effective path into the displaced slot causes no third collision and publish both edits in one transaction (preserving each slot's processors/interactions). Reject ambiguous multi-slot conflicts without partial writes.
5. **Validate JSON Saves Before Mutating State:** Serialize only non-default overrides in a versioned JSON map keyed by binding ID. On load, parse and validate the entire payload first—skipping unknown IDs with a warning and leaving current bindings untouched on missing or malformed JSON.

## Performance Budget, Trade-offs & Verification

- **Runtime & Storage Footprint:** Even a noisy burst of 100 input events touching 8 controls each inspects at most 800 control records and maintains ~128 small baseline/peak entries. Scanning 200 bindings for conflict swaps takes at most 400 linear visits, and JSON overrides typically occupy under a few kilobytes in `localStorage` or user config files.
- **Common Pitfalls:**
  - *Drifting thumbstick winning immediately:* Missing `b` baseline snapshot or neutral-return threshold.
  - *Player jumping/shooting when binding a key:* Dispatch gate sits downstream of gameplay listeners instead of upstream.
  - *Half-swapped controls:* Validation and writes were split instead of staged into a single atomic commit.
- **Verification Harness:**
  - *50 ms scored swap fixture:* `Jump` defaults to `<Gamepad>/south`, `Dash` defaults to `<Gamepad>/east`, both idle (`b = 0`). On `pad-1`, `south` hits `0.5` at `100 ms` (opening window through `150 ms`) and `east` hits `1.0` at `125 ms`. Using a fake clock, assert **zero writes before `150 ms`** and one atomic commit at `150 ms` setting overrides `Jump → <Gamepad>/east` and `Dash → <Gamepad>/south`, keeping defaults intact, and reporting `pad-1` / `Gamepad`.
  - *Boundary & serialization checks:* Confirm score `0.25` qualifies while an unchanged held control does not; confirm a better match at `150 ms` wins while one at `151 ms` is ignored; cancel mid-window and assert zero writes + restored dispatch; inject two conflicting slots and require atomic rejection; reorder action arrays and reconnect a gamepad under a new runtime ID, confirming JSON reload restores both overrides and malformed JSON leaves state intact.

## Source & Licensing

- **Repository:** [https://github.com/Unity-Technologies/InputSystem](https://github.com/Unity-Technologies/InputSystem)
- **License:** Not specified in SPDX metadata. **Check the upstream `LICENSE.md` carefully before using or copying code** (Unity Technologies packages frequently use the Unity Companion License, which restricts code reuse outside the Unity Editor/Runtime). When targeting WebGPU, Three.js, Godot, or custom engines, use the architectural contracts above for a clean-room implementation.
