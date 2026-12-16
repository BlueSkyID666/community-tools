---
title: Tracery
tagline: Stack-scoped generative context-free grammar engine in JavaScript for procedural NPC names, dialogue barks, lore snippets, and item descriptions.
kind: library
category: narrative-dialogue
platforms:
  - universal
  - threejs
tags:
  - procgen
  - grammar
  - narrative
  - dialogue
  - name-generator
  - javascript
  - text-generation
license: Apache-2.0
repo_url: https://github.com/galaxykate/tracery
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/galaxykate/tracery.git
author:
  github: galaxykate
  name: Kate Compton
  url: https://github.com/galaxykate
verify_note: Reviewed galaxykate/tracery grammar expansion tree, stack-scoped pre-actions, weighted rule sampling, and string modifier pipeline.
agent_prompt: |
  You are helping a game developer integrate galaxykate/tracery (https://github.com/galaxykate/tracery) or build a clean, deterministic TypeScript/Rust/C# port of its stack-scoped grammar engine for procedural dialogue, lore, or names.
  1. Read the repository README and Apache-2.0 LICENSE before copying or adapting code.
  2. Inspect the key source files:
     - Grammar & lookup: js/tracery/grammar.js (loadFrom, getRule, flatten)
     - Tree expansion & actions: js/tracery/node.js (preActions, TextNode), js/tracery/action.js (subactions)
     - Sampling & modifiers: js/tracery/rule/ruleset.js (totalUses, getRandomIndex), js/tracery/modifiers.js (isConsonant, inQuotes)
  3. Ask whether the user wants to embed Tracery directly in JS/TS or write an isolated, seeded-RNG port (using an expansion-local overlay stack instead of mutating shared grammar objects).
  4. Ask before adding dependencies or overwriting existing dialogue/localization files.
  5. Preserve key contracts: select a tag's rule *before* running its pre-actions, push/pop scoped action frames cleanly (fixing double-pop hazards on nested actions), unwind stacks on failure/cancellation, enforce depth and node-visit budgets, and apply modifiers left-to-right after child concatenation.
  6. Verify with deterministic seeded fixtures: `#[chosen:#name#]pair.inQuotes#` producing `"Lin meets Lin"`, lookup-order test `#[x:new]x#/#x#` yielding `old/old`, and stack-cleanup checks on nested actions and recursive depth exhaustion.
capabilities:
  - narrative-dialogue
  - crowd-npcs
  - character-realism
  - skeletal-rigging
  - procedural-cities
  - living-cities
  - navmesh-pathfinding
search_terms:
  - branching dialogue
  - game narrative
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
  - ambient NPCs
  - crowd simulation
  - procgen
  - grammar
technology:
  - Three.js
  - JavaScript
threejs_integration: ready
related:
  - ink
  - recastnavigation
  - clipen
  - characterguard
---

> Open-source project by **[galaxykate](https://github.com/galaxykate)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Procedural worlds quickly feel repetitive when every tavern keeper, quest bulletin, weapon tooltip, or radio bark pulls from flat arrays of strings. **Tracery**, created by Kate Compton, solves this with an expressive, lightweight context-free grammar engine that supports **temporarily scoped symbol bindings** (`#[hero:#name#]story#`) and **composable text modifiers** (`.capitalize`, `.a`, `.inQuotes`), enabling coherent multi-sentence procedural text where a randomly rolled character name, faction, or material stays consistent throughout a generated passage.

For Directed Games creators and AI coding agents, Tracery is a zero-latency, 100% deterministic alternative (or companion) to runtime LLM calls: designers or agents can author compact JSON grammars at build time, then expand thousands of seeded, inspectable dialogue lines, town names, and mission briefings offline or at 60 FPS in browser and native games.

## Technical Architecture & Key Source Files

Tracery expands a template string into an ordered syntax tree where each tag resolves rules, optionally pushes temporary symbol overrides, expands children left-to-right, cleans up its overrides, and pipes the concatenated text through string modifiers.

- **Grammar registry & entry points** ([grammar.js#L8-L51](https://github.com/galaxykate/tracery/blob/11db07cb8e3564477de7b9d1eef0b5bb5bd6f391/js/tracery/grammar.js#L8-L51), [grammar.js#L114-L185](https://github.com/galaxykate/tracery/blob/11db07cb8e3564477de7b9d1eef0b5bb5bd6f391/js/tracery/grammar.js#L114-L185)): `loadFrom` ingests a symbol dictionary (top-level or nested under `symbols`), initializes built-in English modifiers, and exposes `getRule` and `flatten`. Missing keys emit `{{key}}` diagnostics while empty/undefined selections emit `[key]`.
- **Ordered tree expansion & pre-actions** ([node.js#L94-L162](https://github.com/galaxykate/tracery/blob/11db07cb8e3564477de7b9d1eef0b5bb5bd6f391/js/tracery/node.js#L94-L162), [action.js#L15-L67](https://github.com/galaxykate/tracery/blob/11db07cb8e3564477de7b9d1eef0b5bb5bd6f391/js/tracery/action.js#L15-L67)): `TextNode` holds literal slices while tag nodes select their active rule and build child nodes *before* executing bracketed `preActions`. Each action flattens its own payload against the live grammar, parses `key:val1,val2`, pushes the comma-split rule list onto `key`'s stack, and activates nested `subactions`. After children finish expanding, pushed frames pop and modifiers run left-to-right.
- **Anti-repeat sampling & modifiers** ([ruleset.js#L12-L41](https://github.com/galaxykate/tracery/blob/11db07cb8e3564477de7b9d1eef0b5bb5bd6f391/js/tracery/rule/ruleset.js#L12-L41), [ruleset.js#L70-L125](https://github.com/galaxykate/tracery/blob/11db07cb8e3564477de7b9d1eef0b5bb5bd6f391/js/tracery/rule/ruleset.js#L70-L125), [modifiers.js#L7-L73](https://github.com/galaxykate/tracery/blob/11db07cb8e3564477de7b9d1eef0b5bb5bd6f391/js/tracery/modifiers.js#L7-L73)): `RuleSet.getRandomIndex` supports usage-balanced redraws (up to 20 redraws when a candidate's count exceeds `totalUses / N`), and `modifiers.js` implements lightweight inflection helpers (`capitalize`, `inQuotes`, `a`/`an`, `s`, `ed`).

## Integration & Implementation Playbook

When embedding Tracery or porting it into TypeScript, Rust, or C# for a production game:

1. **Isolate per-expansion state with an immutable base + overlay stack**: Upstream Tracery mutates the shared grammar object during expansion. In a game runtime (especially with concurrent dialogue or async UI), keep the loaded symbol map immutable and allocate a per-run overlay stack (`Map<string, string[][]>`) alongside an injectable seeded PRNG (`() => [0, 1)`).
2. **Build a strict balanced-delimiter scanner**: Parse bare text, paired `#...#` tags, leading `[...]` bracketed actions (tracking bracket nesting depth so `#` and `.` inside action payloads do not split the outer tag), and `.modifier` chains. Reject unbalanced delimiters or unknown modifiers explicitly with structured diagnostics rather than silently mangling dialogue.
3. **Preserve rule-selection-before-action semantics—and fix nested pop hygiene**: Select the tag's own rule before pushing its `preActions`, so `#[x:new]x#` expands the outer `x` while its children see `new`. Track frame ownership explicitly and pop each successful push *exactly once* in reverse order on completion, error, or cancellation (avoiding the upstream double-pop hazard when nested subactions register in the same cleanup list).
4. **Add hard traversal budgets and optional stepping**: Cap expansion depth (e.g., `64` edges) and total visited nodes (e.g., `10,000`, counting action subtrees) so accidental cycles in designer-authored grammars emit clean diagnostics instead of freezing the frame. Implement expansion over an explicit resumable work stack if you want step-by-step provenance debugging in a narrative editor.

## Performance Budget, Trade-offs & Verification

- **Complexity & memory**: Expanding `V` nodes with `A` scoped pushes and `T` tags allocates `V` tree records, at most `A` push/pop frames, and at most `21 * T` RNG draws when usage-balanced redraws are active. Note that retaining intermediate strings on every ancestor node scales as `O(L * D)` characters for output length `L` and depth `D`—disable tree provenance retention in shipping release builds if only `flatten()` output is needed.
- **Common pitfalls**:
  - *Inconsistent repeated references*: Pushing a multi-item list (`[chosen:Ada,Lin]`) re-rolls on every `#chosen#` lookup; expand a single choice first (`[chosen:#name#]`) so the pushed singleton list guarantees agreement.
  - *Same-key pre-action surprise*: Because rule selection precedes pre-actions, `#[x:new]x#` expands the old `x` rule rather than `new`.
  - *Leaked bindings across turns*: Missing reverse-order unwind on exceptions or cancelled expansions leaves shadowed symbols stuck for subsequent NPC lines.
- **Verification checklist**:
  - **Scoped agreement fixture**: With `name: ["Ada", "Lin"]` and `pair: ["#chosen# meets #chosen#"]`, expand `#[chosen:#name#]pair.inQuotes#` using fixed draws `[0.00, 0.75, 0.00, 0.00]`—assert exact output `"Lin meets Lin"`, one `name` roll, two `chosen` rolls, and an empty overlay stack afterward.
  - **Lookup-order & isolation checks**: Expand `#[x:new]x#/#x#` with `x: ["old"]` and assert exact output `old/old`.
  - **Safety boundaries**: Verify empty input yields empty output, missing keys vs. empty rule arrays emit distinct diagnostics, unconditional recursion halts cleanly at the depth/visit cap, and nested actions targeting the same key restore the original binding after cancellation or completion.

## Source & Licensing

- **Repository**: [https://github.com/galaxykate/tracery](https://github.com/galaxykate/tracery)
- **License**: Apache-2.0 — permissive for commercial, indie, and web-based games.
