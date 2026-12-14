---
title: OpenFrontIO
tagline: Open-source TypeScript multiplayer strategy engine demonstrating non-blocking deterministic lockstep turns with delayed modal-hash desync consensus.
kind: library
category: gameplay-physics
tags:
  - lockstep
  - netcode
  - multiplayer
  - typescript
  - desync-detection
  - strategy-game
  - deterministic
license: AGPL-3.0
repo_url: https://github.com/openfrontio/OpenFrontIO
demo_url: ""
image_url: ""
install_cmd: git clone https://github.com/openfrontio/OpenFrontIO.git
author:
  github: openfrontio
  name: OpenFrontIO
  url: https://github.com/openfrontio
agent_prompt: |
  Study `openfrontio/OpenFrontIO` before modifying the user's project.
  1. Read the repository README and prominently note its **AGPL-3.0** copyleft license before reusing or linking any upstream code (especially for network-deployed servers/games).
  2. Inspect the lockstep turn sequencer and delayed turn-hash desync detector:
     - `src/server/GameServer.ts` (`turnIntervalMs`, `endTurn`, `handleSynchronization`, `isDesynced`, `handleLiveStats`)
     - `packages/engine/src/GameRunner.ts` (`executeNextTick`)
     - `src/client/ClientGameRunner.ts` (`SendHashEvent`, `showErrorModal`)
     - `src/server/DesyncDetector.ts` (`findOutOfSyncClients`, `DesyncDetector`)
  3. Ask the user whether they are contributing to an AGPL-compatible project or cleanly implementing the turn-hash consensus pattern from scratch in their own codebase, and confirm before editing files or adding packages.
  4. Preserve core protocol contracts: server-sequenced zero-based turns committed even when empty (and paused cleanly when timer pauses), non-reentrant client turn draining, delayed lookback sampling (`C >= 10 && C % 10 == 0` sampling turn `C - 10`), distinction between absent report vs. numeric hash `0`, insertion-ordered modal tie-breaking, escalation to all active clients when mismatches exceed `floor(A / 2)`, and excluding classified desynced IDs from winner/stats votes.
  5. Verify with deterministic fake-clock tests: at `C = 10` with five active clients reporting turn-0 hashes `[11, 11, 22, 33, 44]`, assert mode `11`, escalation to all 5 clients (`clientsWithCorrectHash = 0`), zero historical turn hash overwrite, deduplicated notices at `C = 20`, and `[0, 0, absent]` recording hash `0` with no notice.
verify_note: Reviewed openfrontio/OpenFrontIO GameServer.ts, GameRunner.ts, ClientGameRunner.ts, and DesyncDetector.ts lockstep consensus logic.
---

> Open-source project by **[openfrontio](https://github.com/openfrontio)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Large-scale browser strategy and grand-RTS games cannot stream thousands of unit positions per second over WebSockets—they rely on **deterministic lockstep**, where the server sequences tiny player intents into numbered turns and every client runs the exact same simulation locally. The classic catch is detecting desyncs without stalling the whole match while waiting for slow clients to report state checksums.

**OpenFrontIO** shows a clean TypeScript solution: **non-blocking turn commitment paired with delayed modal-hash consensus**. Turns keep marching on a steady server timer, while a lookback detector samples client hashes 10 turns behind the frontier, isolates out-of-sync clients, escalates mass splits, and blocks desynced peers from corrupting match outcomes or live stats. For Directed Games builders engineering browser RTS, tactics, or simulation multiplayer games, this is an illuminating real-world study in pragmatic lockstep netcode.

## Technical Architecture & Key Source Files

OpenFrontIO divides turn sequencing, deterministic client stepping, and asynchronous desync detection across four TypeScript files:

- **Server turn sequencer & pause gate** ([`turnIntervalMs`](https://github.com/openfrontio/OpenFrontIO/blob/c2452ed24238ede7525fd623bdb33a49562eefbd/src/server/GameServer.ts#L1531-L1546), [`endTurn` in `GameServer.ts`](https://github.com/openfrontio/OpenFrontIO/blob/c2452ed24238ede7525fd623bdb33a49562eefbd/src/server/GameServer.ts#L1994-L2027)): Buffers incoming player intents, commits them atomically under the next zero-based turn index (including empty turns) unless paused, swaps in a fresh pending buffer, runs synchronization checks, and broadcasts the committed turn to all open sockets.
- **Non-reentrant deterministic replica runner** ([`executeNextTick` in `GameRunner.ts`](https://github.com/openfrontio/OpenFrontIO/blob/c2452ed24238ede7525fd623bdb33a49562eefbd/packages/engine/src/GameRunner.ts#L304-L353), [`SendHashEvent`](https://github.com/openfrontio/OpenFrontIO/blob/c2452ed24238ede7525fd623bdb33a49562eefbd/src/client/ClientGameRunner.ts#L1313-L1338), [`showErrorModal` in `ClientGameRunner.ts`](https://github.com/openfrontio/OpenFrontIO/blob/c2452ed24238ede7525fd623bdb33a49562eefbd/src/client/ClientGameRunner.ts#L1417-L1430)): Consumes queued turns strictly in append order—never stepping on an empty queue or reentering mid-tick—and forwards tick-tagged numeric state hashes from the worker to the server before updating visuals.
- **Delayed modal-hash consensus & escalation** ([`findOutOfSyncClients`](https://github.com/openfrontio/OpenFrontIO/blob/c2452ed24238ede7525fd623bdb33a49562eefbd/src/server/DesyncDetector.ts#L19-L65), [`DesyncDetector` in `DesyncDetector.ts`](https://github.com/openfrontio/OpenFrontIO/blob/c2452ed24238ede7525fd623bdb33a49562eefbd/src/server/DesyncDetector.ts#L72-L119)): Whenever committed count `C >= 10` is divisible by 10 and more than one client is active, evaluates historical turn `C - 10` (so at `C = 10`, latest turn is `9` and sampled turn is `0`). Counts present hashes into an insertion-ordered histogram (first seen breaks ties), collects active clients whose *present* report disagrees with the mode, and if mismatches exceed `floor(A / 2)` (over full active roster `A`), escalates the mismatch list to *all* active clients.
- **Notice deduplication & vote isolation** ([`handleSynchronization`](https://github.com/openfrontio/OpenFrontIO/blob/c2452ed24238ede7525fd623bdb33a49562eefbd/src/server/GameServer.ts#L2816-L2855), [`isDesynced`](https://github.com/openfrontio/OpenFrontIO/blob/c2452ed24238ede7525fd623bdb33a49562eefbd/src/server/GameServer.ts#L2857-L2876), [`handleLiveStats` in `GameServer.ts`](https://github.com/openfrontio/OpenFrontIO/blob/c2452ed24238ede7525fd623bdb33a49562eefbd/src/server/GameServer.ts#L2926-L2942)): On zero mismatches, records the modal hash onto the historical turn; on mismatches, validates a single notice payload, adds affected IDs to the match's classified/notified sets, alerts newly flagged open sockets once, and excludes classified IDs from winner voting and live stats.

## Integration & Implementation Playbook

1. **Sequence turns unconditionally on the server:** Append intents to a pending array and commit under `turnNumber = log.length` on every unpaused timer tick (e.g., 100 ms baseline). Commit empty turns too so every replica shares one unambiguous tick clock. If a client detects a turn gap, request the missing suffix and pause stepping rather than fabricating commands.
2. **Hash canonical post-turn simulation state:** Run every replica from identical initial state and deterministic integer/fixed-point arithmetic. After finishing turn `k`, report `(turn = k, digest)` keyed strictly by the committed turn index—accept only the first report per known client per sampled turn and discard reports after the check window passes.
3. **Keep absent reports distinct from hash `0`:** Never coerce missing map entries to `0` (`0` is a valid numeric hash). Note that `clientsWithCorrectHash = A - mismatchList.length` counts non-reporters as non-mismatched unless escalation replaces the whole list—log actual reporter count separately in telemetry so sparse reporting never masks hidden divergence.
4. **Decouple classification from simulation progress:** Flag desynced clients out-of-band (showing a desync modal and filtering their end-of-match votes) without halting healthy peers, and clear all match-scoped turn logs and classification sets on teardown.
5. **Respect AGPL-3.0 licensing:** Because upstream is AGPL-3.0, use OpenFrontIO directly only in AGPL-3.0-compatible deployments, or author a clean-room implementation of delayed turn-hash consensus for proprietary games.

## Performance Budget, Trade-offs & Verification

- **Server complexity:** For `A` active clients and `U` unique reported hashes, a scheduled check (once every 10 turns) performs `2A` map reads + `U` bucket checks, rising to at most `5A + U` linear passes during a first-time full escalation (`O(A + U)` transient scratch). Turn commitment itself remains O(1) aside from broadcasting pending intents.
- **Common pitfalls:** Persistent false desyncs caused by off-by-one tick-to-turn labeling or nondeterministic floating-point/map-iteration order; roster-order bias on tied hashes (remember a modal hash is consensus, not cryptographic ground truth); and silent missing notices when payload schema validation fails or a client socket is transiently closed on first selection.
- **Verification checks:**
  - *Escalation fixture:* At `C = 10` with 5 active clients `a..e` reporting turn-0 hashes `[11, 11, 22, 33, 44]`: assert mode `11`, 3 mismatches `> floor(5/2) = 2` escalating to `[a, b, c, d, e]`, 5 notices sent with `turn = 0, correctHash = 11, clientsWithCorrectHash = 0, totalActiveClients = 5`, all 5 classified, and historical turn `0` left unwritten. Re-run at `C = 20` with the same IDs and verify zero duplicate notices.
  - *Cadence & sparsity checks:* Assert no check runs at `C = 9`, `C = 11`, or with 1 active client; assert `[0, 0, absent]` writes historical hash `0` with no notice; `[absent, absent]` writes `null` with no notice; `[7, 9, absent, absent]` yields mode `7`, 1 mismatch, and `clientsWithCorrectHash = 3`; and a paused timer emits no turn or check.

## Source & Licensing

- **Repository:** [openfrontio/OpenFrontIO](https://github.com/openfrontio/OpenFrontIO)
- **License:** **AGPL-3.0** — strong network copyleft; any modified server or derivative distributed or hosted over a network must disclose full source under AGPL-3.0. Verify legal compliance before integrating upstream code into commercial games.
