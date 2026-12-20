---
title: Yarn Spinner
tagline: Screenplay-style branching dialogue language, compiler, and localization pipeline for narrative games across Unity, Godot, Unreal, and the web.
kind: tool
category: narrative-dialogue
platforms:
  - universal
  - unity
  - godot
  - unreal
  - threejs
tags:
  - narrative
  - dialogue
  - branching-story
  - localization
  - scripting
  - rpg
  - compiler
  - interactive-fiction
license: MIT
repo_url: https://github.com/YarnSpinnerTool/YarnSpinner
demo_url: https://yarnspinner.dev/
image_url: https://repository-images.githubusercontent.com/43618365/c22d4780-d94c-11e9-8d9f-39f133c1e1d1
install_cmd: git clone https://github.com/YarnSpinnerTool/YarnSpinner.git
author:
  github: YarnSpinnerTool
  name: Secret Lab (Yarn Spinner)
  url: https://github.com/YarnSpinnerTool
verify_note: Reviewed YarnSpinnerTool/YarnSpinner .yarn compiler (ysc), bytecode VM, variable storage, command dispatch, and localization string-table pipeline.
agent_prompt: |
  You are helping a game developer integrate Yarn Spinner (https://github.com/YarnSpinnerTool/YarnSpinner) branching dialogue into a Unity, Godot, Unreal, or Three.js/web game.
  1. Read the repository README, docs (https://docs.yarnspinner.dev/), and MIT LICENSE first.
  2. Ask the user about their target runtime and workflow: official C#/Unity, Godot, or Unreal integration vs. a browser/TypeScript Three.js runtime (such as `yarnbound` / `@mnbroatch/yarn-bound` or a compiled `.yarn` JSON/bytecode bridge), plus whether they need localization string tables (`#line:` tags), character portraits, or custom `<<command>>` gameplay hooks.
  3. Ask before installing NuGet/npm packages, adding `.yarnproject` build tooling, or modifying existing dialogue UI components.
  4. Keep narrative content strictly decoupled from engine code: author clean `.yarn` files with explicit node headers (`title:`, `tags:`), typed variables (`<<declare $has_key = false>>`), conditional choices (`-> Ask about the gate <<if $has_key>>`), and declarative game hooks (`<<play_sfx "door_open">>`, `<<set_camera "npc_closeup">>`) mapped to a vetted command registry in the game.
  5. Preserve save/load serialization by routing all dialogue flags through a single JSON-serializable `VariableStorage` object and validating unknown `<<command>>` invocations or broken `<<jump>>` targets during compilation/CI.
  6. Verify by compiling all `.yarn` scripts with zero warnings, stepping through every branch and conditional choice in a test harness, checking markup attributes (`[wave]`, `[color]`, speaker prefixes), and verifying save/reload restores `$variable` state accurately.
capabilities:
  - narrative-dialogue
  - crowd-npcs
  - foliage-vegetation
  - wind-simulation
  - procedural-cities
  - living-cities
  - destruction-fracture
  - environmental-interaction
search_terms:
  - branching dialogue
  - game narrative
  - realistic vegetation
  - procedural foliage
  - procedural cities
  - urban environments
  - destructible environments
  - real-time fracture
  - spatial audio
  - procedural SFX
technology:
  - Unity
  - Godot
  - Unreal Engine
  - Three.js
  - TypeScript
threejs_integration: ready
related:
  - ink
  - behaviortree-cpp
  - goap
  - limboai
---

> Open-source project by **[YarnSpinnerTool](https://github.com/YarnSpinnerTool)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Writers hate editing deeply nested JSON trees, and engineers hate hand-wiring one-off dialogue state machines that collapse the moment localization or voice-over IDs enter production. Worse, dialogue scripts written inside proprietary binary graphs break code review, Git merge workflows, and coding-agent edits.

**Yarn Spinner** (battle-tested in *Night in the Woods*, *A Short Hike*, *DREDGE*, *Lost in Random*, and *Frog Detective*) gives narrative teams a **clean, screenplay-like `.yarn` scripting language** backed by a real compiler (`ysc`), bytecode virtual machine, typed variable checking, and first-class localization/voice-over tagging. Writers author natural plain-text scenes that diff cleanly in Git, while engineers wire custom `<<commands>>` directly into Three.js camera cuts, quest states, animations, and audio cues—across Unity, Godot, Unreal, and browser TypeScript runtimes.

## Key Capabilities & Technical Architecture

- **Screenplay-First `.yarn` Syntax**: Plain-text dialogue nodes (`title: ... --- ... ===`) with speaker prefixes (`Mae: Hey!`), indented branching choices (`->`), shortcut options, inline conditionals (`<<if>>`/`<<elseif>>`/`<<else>>`), and clean Git diffs that both human writers and AI coding agents read effortlessly.
- **Static Compiler & Bytecode VM**: The core ANTLR-based compiler (`YarnSpinner.Compiler`) type-checks declared variables (`<<declare>>`), validates `<<jump>>` targets, resolves markup tags (`[speed=0.5]`, `[select]`), and emits compact bytecode + CSV string tables—catching broken narrative links at build time instead of 6 hours into a playtest.
- **Engine-Agnostic `<<command>>` & Function Bridge**: Invoke arbitrary game actions (`<<fade_out 1.5>>`, `<<give_item "relic" 1>>`, `<<focus_camera "mayor">>`) and synchronous/async engine queries (`<<if visited("Tavern") and has_gold(50)>>`) without polluting scripts with C#/TypeScript boilerplate.
- **Built-In Localization & Voice-Over Pipeline**: Automatically stamps stable `#line:0a1b2c` identifiers onto every line and exports/imports CSV string tables for translators and VO recording scripts—keeping audio clips synced even when writers rearrange paragraphs.
- **Cross-Engine & Web Ecosystem**: Ships official C# core libraries, Unity, Godot, and Unreal integrations, VS Code syntax/graph tooling (Yarn Spinner VS Code extension), and community JavaScript/TypeScript runners (e.g., `yarnbound`) for Three.js, React Three Fiber, and HTML5 web games.

## Integration & Implementation Playbook

1. **Author Clean `.yarn` Dialogue Scripts**:
   ```yarn
   title: Dockmaster_Intro
   tags: act1, harbor
   ---
   <<declare $bribed_dockmaster = false>>
   <<camera_focus "dockmaster">>
   Dockmaster: Harbor's closed past sundown. State your business. #line:04f91a
   -> Hand over 20 silver. <<if get_gold() >= 20>> #line:04f91b
       <<spend_gold 20>>
       <<set $bribed_dockmaster = true>>
       Dockmaster: ...Didn't see a thing. Pier 4 is unlocked. #line:04f91c
       <<unlock_door "pier_4">>
   -> Ask about the lighthouse. #line:04f91d
       <<jump Lighthouse_Lore>>
   ===
   ```
2. **Choose Your Engine / Web Integration Path**:
   - **Unity / Godot / Unreal / .NET**: Use the official `YarnSpinner` core NuGet / engine packages (or compile via `ysc` from `YarnSpinnerTool/YarnSpinner`) and implement a custom `DialogueView` + `VariableStorage`.
   - **Three.js / Browser TypeScript Games**: Bundle `.yarn` text files as raw Vite assets (`import introYarn from './dialogue/intro.yarn?raw'`) and execute them with a JS Yarn runner (such as `yarnbound` via `npm install yarnbound`), mapping `command` results to a typed async handler table:
   ```ts
   // Example typed command router for a Three.js / R3F dialogue controller
   const commands: Record<string, (...args: string[]) => Promise<void> | void> = {
     camera_focus: (targetId) => cameraRig.focusActor(targetId),
     unlock_door: (doorId) => worldState.unlockDoor(doorId),
     spend_gold: (amount) => inventory.spendGold(Number(amount)),
   };
   ```
3. **Wire Markup Attributes to Typewriter UI**:
   Parse inline Yarn markup attributes (pause tags, text shake, color spans) into your HUD typewriter renderer so dialogue pacing stays expressive without embedding raw HTML inside writer scripts.
4. **Automate Script Validation in CI**:
   Run the Yarn Spinner compiler (`ysc`) or a Node test script over every `.yarn` file in CI to verify zero syntax errors, zero undeclared variables, and zero dangling `<<jump>>` targets before every merge.

## Performance Budget, Trade-offs & Verification

- **Minimal Runtime Footprint**: Stepping a compiled Yarn dialogue VM consumes microseconds per line—virtually zero frame-time impact. The main engineering pitfall is blocking async `<<command>>` handlers (e.g., waiting on an animation or camera lerp that never resolves if a scene changes mid-dialogue); always attach `AbortSignal` / timeout cancellation to async commands.
- **JS Runtime Parity Check**: Because the canonical Yarn Spinner compiler and VM are written in C#, verify which Yarn Spinner language version (v2/v3 features like `<<detour>>`, smart variables, or saliency) your chosen JavaScript runner supports before writers rely on bleeding-edge syntax.
- **Save-Game Compatibility**: Never rename `#line:` tags or `$variable` keys casually once saves or translations exist; keep `$variable` state in a flat serializable dictionary (`Record<string, string | number | boolean>`) embedded cleanly inside your game's save payload.
- **Verification Checklist**:
  - Compile/parse every `.yarn` file in the project with strict error checking and verify zero warnings or orphaned nodes.
  - Play through a multi-branch node toggling `$variables` and verify conditional choices appear/hide accurately and `<<command>>` hooks fire in exact sequence with Three.js scene events.
  - Trigger dialogue interruption (e.g., player leaves trigger zone or loads a save mid-conversation) and verify UI closes cleanly with zero hanging promises or locked player input.

## Source & Licensing

- **Repository**: [https://github.com/YarnSpinnerTool/YarnSpinner](https://github.com/YarnSpinnerTool/YarnSpinner)
- **Website & Docs**: [https://yarnspinner.dev/](https://yarnspinner.dev/)
- **License**: MIT — permissive for commercial and indie games.
