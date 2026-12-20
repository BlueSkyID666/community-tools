---
title: Gameplay Ability System for Unity
tagline: Unreal-inspired C# gameplay ability system with tag-gated effects, ordered reversible attribute aggregation, and periodic effect ticking.
kind: library
category: gameplay-physics
platforms:
  - unity
tags:
  - gas
  - gameplay-abilities
  - attributes
  - status-effects
  - unity
  - c-sharp
  - rpg-systems
license: MIT
repo_url: https://github.com/No78Vino/gameplay-ability-system-for-unity
demo_url: ""
image_url: https://raw.githubusercontent.com/No78Vino/gameplay-ability-system-for-unity/EX-GAS-1.0/Wiki%2FQQ20240313152015.png
install_cmd: git clone https://github.com/No78Vino/gameplay-ability-system-for-unity.git
author:
  github: No78Vino
  name: No78Vino
  url: https://github.com/No78Vino
verify_note: Reviewed No78Vino/gameplay-ability-system-for-unity attribute aggregators, tag-gated gameplay effect container, and periodic ticker.
agent_prompt: |
  You are helping a game developer integrate No78Vino/gameplay-ability-system-for-unity (https://github.com/No78Vino/gameplay-ability-system-for-unity) or port its Unreal-style Gameplay Ability System (GAS) architecture into TypeScript, Rust, Godot, or Unity.
  1. Read the repository README and MIT LICENSE before reusing or adapting code.
  2. Inspect the key runtime files:
     - Component & instant execution: Assets/GAS/Runtime/Component/AbilitySystemComponent.cs (TryActivateAbility, ApplyModFromInstantGameplayEffect)
     - Effect container & spec lifecycle: Assets/GAS/Runtime/Effects/GameplayEffectContainer.cs, Assets/GAS/Runtime/Effects/GameplayEffectSpec.cs (DurationRemaining, CanRunning, TriggerOnExecute, CaptureAttributesSnapshot)
     - Attribute aggregation: Assets/GAS/Runtime/Attribute/AttributeAggregator.cs (RefreshModifierCache, CalculateNewValue, UpdateCurrentValueWhenBaseValueIsDirty, OnAttributeChanged)
     - Periodic ticks: Assets/GAS/Runtime/Effects/GameplayEffectPeriodTicker.cs (UpdatePeriod, _periodRemaining)
  3. Ask whether the user is integrating directly into Unity or building a clean engine-agnostic TypeScript/Rust/C# port of the attribute, tag, and effect container model.
  4. Ask before adding dependencies or overwriting existing gameplay stat/combat files.
  5. Preserve key contracts: separate durable Base from derived reversible Current values, preserve deterministic effect-list and modifier-list fold order, detach dependency listeners on cache rebuild/destroy, snapshot active lists before ticking, run periodic ticks before expiration, and queue structural mutations triggered by tag/effect hooks.
  6. Verify with the stacking-order fixture (base 10 -> instant +2 -> gated +3 -> x2 = 30 with Ready, 24 without; reversed order = 27), min/max infinity bounds, periodic strict-negative countdown boundary (t = 1.0 vs t = 1.25), and cooldown precedence (longest positive remaining vs infinite sentinel -1).
capabilities:
  - gameplay-physics
  - environmental-interaction
  - procedural-cities
  - living-cities
  - destruction-fracture
search_terms:
  - game physics
  - gameplay systems
  - procedural cities
  - urban environments
  - destructible environments
  - real-time fracture
  - gas
  - gameplay abilities
  - attributes
  - status effects
technology:
  - Unity
  - TypeScript
threejs_integration: reference
related:
  - ggrs
  - goap
  - netfox
  - phantom-camera
---

> Open-source project by **[No78Vino](https://github.com/No78Vino)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

RPGs, roguelikes, MOBAs, and survival games rapidly descend into spaghetti code when buffs, debuffs, damage-over-time ticks, immunities, and cooldowns mutate raw stat floats directly. **Gameplay Ability System for Unity** brings Unreal Engine's proven **GAS architecture** to clean, readable C#—separating permanent *base* stat mutations from ordered, reversible *current* attribute modifiers, gating ongoing effects dynamically through gameplay tags, and driving periodic effects and cooldowns off a single unified effect container.

For Directed Games teams building combat or survival systems in Unity, TypeScript/Three.js, or Rust, this repo works either as a ready-to-use Unity package or as a concise architectural reference for an engine-agnostic, testable attribute/effect core.

## Technical Architecture & Key Source Files

The runtime splits cleanly into four cooperating classes under `Assets/GAS/Runtime/`:

- **Ability component & instant execution** ([AbilitySystemComponent.cs#L243-L330](https://github.com/No78Vino/gameplay-ability-system-for-unity/blob/801735292820a6de9dd1abbac0e2139025840a61/Assets/GAS/Runtime/Component/AbilitySystemComponent.cs#L243-L330)): Routes ability activation (`TryActivateAbility`) and applies instant gameplay effects (`ApplyModFromInstantGameplayEffect`) directly to durable attribute `Base` values (`+`, `-`, `*`, `/`, or override) in descriptor order without retaining a persistent effect handle.
- **Effect container & spec lifecycle** ([GameplayEffectContainer.cs#L19-L266](https://github.com/No78Vino/gameplay-ability-system-for-unity/blob/801735292820a6de9dd1abbac0e2139025840a61/Assets/GAS/Runtime/Effects/GameplayEffectContainer.cs#L19-L266), [GameplayEffectSpec.cs#L24-L295](https://github.com/No78Vino/gameplay-ability-system-for-unity/blob/801735292820a6de9dd1abbac0e2139025840a61/Assets/GAS/Runtime/Effects/GameplayEffectSpec.cs#L24-L295)): Checks application eligibility and tag immunity before inserting a spec. Instant effects clear tag-matched effects (`RemoveGameplayEffectWithAnyTags`) and mutate `Base`; persistent effects capture source/target attribute snapshots (`CaptureAttributesSnapshot`), remain applied even while temporarily paused by `CanRunning`, apply/remove dynamic granted tags on activation transitions, and re-evaluate running gates on `RefreshGameplayEffectState`.
- **Ordered attribute aggregation** ([AttributeAggregator.cs#L15-L253](https://github.com/No78Vino/gameplay-ability-system-for-unity/blob/801735292820a6de9dd1abbac0e2139025840a61/Assets/GAS/Runtime/Attribute/AttributeAggregator.cs#L15-L253)): On container dirtiness, drops prior attribute-dependency listeners (`RefreshModifierCache`), gathers all active modifiers matching the attribute in deterministic effect-list then modifier-list order, subscribes to source/target current values for attribute-backed magnitudes (`OnAttributeChanged`), and folds from `Base` (`CalculateNewValue`). Supports `Stacking` (`+`, `-`, `*`, `/`, override) as well as override-only `Min` and `Max` modes initialized from `±FLT_MAX`.
- **Periodic ticker & cooldown queries** ([GameplayEffectPeriodTicker.cs#L7-L97](https://github.com/No78Vino/gameplay-ability-system-for-unity/blob/801735292820a6de9dd1abbac0e2139025840a61/Assets/GAS/Runtime/Effects/GameplayEffectPeriodTicker.cs#L7-L97)): Counts down `_periodRemaining` from period `P`, triggering child instant effects whenever the countdown crosses strictly below zero (`< 0`), running periodic execution *before* removing expired timed specs. Cooldown queries scan active specs for exact granted-tag matches, returning `(-1, 0)` for any infinite policy or the strictly greatest positive remaining time.

## Integration & Implementation Playbook

1. **Keep `Base` durable and `Current` strictly derived**: Only instant effects (damage, healing, permanent upgrades) or explicit initialization should write `Base`. All temporary buffs, equipment bonuses, and status debuffs should live as persistent specs folded into `Current` so removing or suppressing any effect cleanly restores prior stats without floating-point drift.
2. **Wire tag mutations explicitly to refresh & queue structural changes**: Whenever an actor's tag set changes, trigger `RefreshGameplayEffectState` so effects whose `CanRunning` predicate depends on tags toggle cleanly. In custom ports, serialize any effect additions/removals triggered inside activation hooks into a deferred queue and reject cyclic attribute-to-attribute modifier dependencies.
3. **Follow the canonical tick sequence**: Tick abilities first, then snapshot the persistent effect list and tick active specs (re-checking `IsActive` per entry so earlier removals don't crash or double-fire). Execute periodic children before checking duration expiry, and drain dirty tag/attribute recomputations before gameplay reads.
4. **Guard arithmetic edge cases in custom ports**: Add explicit zero-divisor protection for `/` modifiers (upstream does not guard division by zero), check `durationPolicy` before applying final-frame age clamping in the period ticker, and document exact equality vs. approximate float comparison on `Base` writes.

## Performance Budget, Trade-offs & Verification

- **Recomputation complexity**: For `A` attribute aggregators, `E` persistent effects, `M` active modifiers, and `K` cached entries, a full dirty rebuild visits `O(A * (E + M))` descriptors plus `O(K)` listener churn and fold evaluations, with `O(A + E + K)` storage. Batch multiple tag or effect edits before flushing dirty notifications during mass-dispel or AoE events.
- **Common pitfalls**:
  - *Stale stats after tag changes*: Adding or removing a tag without invoking container refresh leaves gated effects stuck in their old active state.
  - *Order-dependent buff surprises*: Because `Stacking` folds `(base + 3) * 2` vs. `base * 2 + 3` strictly in effect-list order, verify whether your game wants arrival order or bucketed `add → mul → override` order.
  - *Re-entrant collection modification*: An effect's `OnActivate` hook removing another effect mid-iteration throws if you iterate the live effect list directly—always snapshot before ticking.
  - *Late periodic tick on exact multiples*: Because the ticker triggers on strictly negative `_periodRemaining`, an effect with `P = 1.0 s` activated at `t = 0` sits at `0.0` at `t = 1.0` and fires on the next positive delta.
- **Verification checklist**:
  - **Tag-gated stacking fixture**: Start at `base = 10`. Apply instant `+2` (`base = current = 12`). Append a `+3` effect gated on tag `Ready`, then an always-active `×2` effect. Verify `current = 24` without `Ready`, `30` after adding `Ready` + refresh, `24` after removing `Ready` + refresh (`base` still `12`), and `12` after removing both. Repeat with persistent order reversed (`×2` then `+3`) and assert `current = 27` with `Ready`.
  - **Min/Max & periodic boundaries**: With `base = 7`, assert empty `Min`/`Max` return `7`, sole `+∞` in `Min` returns `+FLT_MAX`, sole `-∞` in `Max` returns `-FLT_MAX`, and non-override modifiers fail. With `P = 1 s, duration = 4 s`, assert `t = 1.0 s (dt = 1.0)` gives countdown `0` with `0` executions, and `t = 1.25 s (dt = 0.25)` triggers `1` execution with countdown `0.75 s`. Verify cooldown selection picks `3 s` over `2 s`, and `(-1, 0)` beats any finite remaining time.

## Source & Licensing

- **Repository**: [https://github.com/No78Vino/gameplay-ability-system-for-unity](https://github.com/No78Vino/gameplay-ability-system-for-unity)
- **License**: MIT — permissive for commercial and indie games in Unity or engine-agnostic ports.
