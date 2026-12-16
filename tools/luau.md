---
title: Luau
tagline: Fast, sandboxable embeddable scripting VM in C++ with computed-goto dispatch, inline table-slot caching, and PI-paced incremental garbage collection.
kind: library
category: cli-pipeline
platforms:
  - universal
  - cpp
tags:
  - scripting-vm
  - luau
  - lua
  - garbage-collector
  - inline-caching
  - c-plus-plus
  - modding
license: MIT
repo_url: https://github.com/luau-lang/luau
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/luau-lang/luau.git
author:
  github: luau-lang
  name: Luau Language Team
  url: https://github.com/luau-lang
verify_note: Reviewed luau-lang/luau register VM dispatch, self-patching table-slot cache hints, and PI-controlled incremental GC pacer.
agent_prompt: |
  You are helping a game developer embed luau-lang/luau (https://github.com/luau-lang/luau) or port its register VM inline-caching and PI-paced incremental GC patterns into a custom scripting runtime.
  1. Read the repository README and MIT LICENSE before integrating or porting code.
  2. Inspect the key source files:
     - Bytecode & dispatch: Common/include/Luau/Bytecode.h (LOP_GETTABLEKS, LUAU_INSN_C), VM/src/lvmexecute.cpp (VM_PATCH_C, VM_USE_CGOTO, kDispatchTable, SingleStep, LOP_GETTABLEKS, LOP_SETTABLEKS, luaC_checkGC)
     - Slot-addressable hash tables: VM/src/ltable.cpp (nodemask8, reinsertkey, luaH_getstr, luaH_setstr)
     - Incremental GC & PI pacer: VM/src/lgc.cpp (gcstate, GC_SWEEPPAGESTEPCOST, propagatemark, currentwhite, sweeppageset, gcstep, GCSpause, getheaptriggererroroffset, getheaptrigger, luaC_step, GCthreshold, luaC_barriertable)
  3. Ask whether the user wants to embed Luau directly as a sandboxed scripting/modding layer (native or WASM) or study/port its inline slot caching and incremental GC pacer into a custom language VM.
  4. Ask before adding dependencies or modifying existing engine runtime files.
  5. Preserve key invariants: validate string identity and non-nil value on every cached slot probe, apply table GC write barriers on writes, reacquire stack pointers after fallbacks/callbacks, root newly allocated objects before GC safe points, and honor ordered threshold clamping (B then G) in the pacer.
  6. Verify with bytecode parity across switch vs. computed-goto and cached vs. uncached paths, table relocation/read-only-write tests, the exact 17,289-byte PI-pacer fixture, and tri-color barrier survival tests during mark and sweep.
capabilities:
  - cli-pipeline
  - webgpu-optimization
  - procedural-cities
  - living-cities
  - destruction-fracture
  - environmental-interaction
search_terms:
  - game engine architecture
  - profiling pipeline
  - procedural cities
  - urban environments
  - destructible environments
  - real-time fracture
  - scripting vm
  - luau
  - lua
  - garbage collector
technology:
  - C++
  - WebAssembly
threejs_integration: ready
related:
  - comfyui-trellis2
  - sokol
  - spector-js
  - bgfx
---

> Open-source project by **[luau-lang](https://github.com/luau-lang)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Moddable indie games, live-authored gameplay scripts, and sandboxed AI-generated behaviors demand a scripting VM that runs fast without stalling frames on garbage-collection pauses. **Luau**—derived from Lua 5.1 and engineered for high-throughput game worlds—pairs a clean, gradually typed language with a **register VM using computed-goto dispatch**, **zero-overhead inline table-slot caching**, and an **incremental tri-color garbage collector paced by a proportional-integral (PI) controller**.

For Directed Games engineers embedding a safe scripting runtime (natively or via WASM) or building custom DSL/behavior VMs, Luau's VM source code is a masterclass in keeping property access single-probe fast and keeping GC frame times smooth under bursty gameplay allocations.

## Technical Architecture & Key Source Files

Luau's execution and memory-management core centers on three tightly coordinated subsystems across `Common/` and `VM/src/`.

- **Computed-goto dispatch & self-patching inline slot cache** ([Bytecode.h#L133-L157](https://github.com/luau-lang/luau/blob/d87dca357ec377579c12e68651356f7d08fbedfb/Common/include/Luau/Bytecode.h#L133-L157), [Bytecode.h#L511-L524](https://github.com/luau-lang/luau/blob/d87dca357ec377579c12e68651356f7d08fbedfb/Common/include/Luau/Bytecode.h#L511-L524), [lvmexecute.cpp#L53-L924](https://github.com/luau-lang/luau/blob/d87dca357ec377579c12e68651356f7d08fbedfb/VM/src/lvmexecute.cpp#L53-L924)):
  - On Clang/GCC builds, `VM_USE_CGOTO` dispatches opcodes directly through a 256-entry label table (`kDispatchTable`), falling back cleanly to a `switch` loop elsewhere and routing `SingleStep` hooks through the debug path.
  - Constant-string field instructions (`LOP_GETTABLEKS`, `LOP_SETTABLEKS`) consume a 32-bit ABC header plus an `AUX` constant-string word. The unused `C` byte stores a persistent 8-bit slot hint masked with the table's `nodemask8` (`(N - 1) & 0xFF`). A hit checks exact interned string identity and non-nil value (plus writability and `luaC_barriertable` on stores) in a single probe. On an ordinary miss without metatables, fallback lookup (`luaH_getstr` / `luaH_setstr` in [ltable.cpp#L561-L1146](https://github.com/luau-lang/luau/blob/d87dca357ec377579c12e68651356f7d08fbedfb/VM/src/ltable.cpp#L561-L1146)) patches `C` in place via `VM_PATCH_C`.
- **Tri-color incremental GC & PI heap pacer** ([lgc.cpp#L26-L1562](https://github.com/luau-lang/luau/blob/d87dca357ec377579c12e68651356f7d08fbedfb/VM/src/lgc.cpp#L26-L1562)):
  - Cycles through `GCSpause → mark → remark → atomic → sweep` using two white epochs (`currentwhite`). During mark, mutating a black table re-grays it (`luaC_barriertable`); during remark, white referents are shaded directly. `atomic` completes tracing, flips white epochs, and arms page-wise sweeping (`sweeppageset`, charging `GC_SWEEPPAGESTEPCOST = 16` units per block step).
  - Between cycles, `getheaptrigger` and `getheaptriggererroroffset` predict heap growth over the cycle window (`tA - tS` vs `tA - tE`, skipping controller updates below `1 ms`) and apply a PI error ring (`Kp = 0.405`, `Ki = 0.243` on whole-KiB error against the previous goal) before enforcing ordered bounds (`if R < B return B; else if R > G return G; else return R`).

## Integration & Implementation Playbook

1. **Validate bytecode & maintain identical switch/cgoto semantics**: Build and verify your VM or embedding harness with standard `switch` dispatch first, validating register bounds and `AUX` indices at load time, then enable computed-goto as a pure optimization over the exact same handlers.
2. **Treat `C` strictly as a verified hint, never a trusted pointer**: Because tables resize and rehash dynamically (and slots `> 255` alias under an 8-bit mask), every cached access must re-verify interned string pointer identity and non-nil value before accepting the hit, and reacquire frame/stack pointers after any fallback or host callback that might reallocate the Lua stack.
3. **Root allocations before triggering `luaC_checkGC`**: At every allocation safe point, save the next `PC`, ensure the newly allocated object is rooted, compute allocation debt `D = bytes - GCthreshold`, budget `max(floor(S * M / 100), floor(D * M / 100))`, and convert executed work `W` back into allocation allowance `floor(W * 100 / M)`.
4. **Start with conservative pacer defaults when porting**: Initialize paused at `goal = 200%`, `multiplier = 200%`, `stepSize = 4,096` bytes, an 8-entry zeroed KiB error ring, and `threshold = max(initialBytes, firstGoal)`, using the non-negative heap-shrink growth clamp and checked wide integer math.

## Performance Budget, Trade-offs & Verification

- **Per-op & memory footprint**: An inline cache hit takes one table-node probe, zero extra bytecode bytes (reusing the `C` field), and one branch for the write barrier on stores. The 256-entry computed-goto table occupies `2,048` bytes on 64-bit targets. At default pacer settings, a zero-debt GC step budgets `8,192` work units (~512 sweep block steps before page-granularity overshoot).
- **Common pitfalls**:
  - *Stale values after table resize*: Missing either the string-identity check or non-nil guard turns relocated slots into silent corruption.
  - *Dangling register pointers after metamethods*: Calling host functions or fallbacks can grow and relocate the VM stack; always reload base pointers after fallbacks.
  - *Premature object collection*: Forgetting to fire the table write barrier when writing a newly allocated white object into a black table during `mark`.
  - *Unexpected threshold below post-sweep bytes*: Because the trigger clamps `R < B` *before* `R > G`, whenever `B > G` and `R >= B` the pacer returns the lower goal `G`—log both comparisons before assuming a bug.
- **Verification checklist**:
  - **Slot cache & relocation fixture**: Read key `x` with `C = 13`, `N = 8` (`mask = 7` → probe node `5` holding `y`), resolve `x = 42` at node `6`, assert `C` patches to `6`, `AUX` stays intact, next `PC` is word `2`, and the next read hits directly; then relocate `x`, nil it out, and test read-only write rejection across switch/cgoto and cached/uncached modes.
  - **PI pacer arithmetic fixture**: With previous end `(0 s, 13,312 B)`, cycle start `0.010 s`, atomic entry `(0.020 s, 17,408 B)`, previous goal `16,384 B`, zeroed ring, post-sweep `B = 10,000`, `goal = 200%` (`G = 20,000`), verify predicted growth `2,048 B`, PI offset `663 B`, and exact next threshold `17,289 B`. Also verify inverted bounds `(B = 10,000, G = 9,000)` on raw triggers `9,999 / 10,000 / 10,001 → 10,000 / 9,000 / 9,000` and `< 1 ms` early return `G`.
  - **Tri-color barrier check**: Attach a white object to a black table during `mark`, drop all other roots, verify survival through `sweep`, then detach it and verify reclamation on the next cycle.

## Source & Licensing

- **Repository**: [https://github.com/luau-lang/luau](https://github.com/luau-lang/luau)
- **License**: MIT — permissive for commercial, indie, native, and WebAssembly games.
