---
title: "AI Town"
tagline: "Async TypeScript architecture for LLM-driven NPCs with semantic memory retrieval, recency-importance reranking, and reflection."
kind: library
category: narrative-dialogue
platforms:
  - universal
tags:
  - llm-npcs
  - ai-agents
  - conversational-memory
  - typescript
  - simulation
  - rpg
  - web-games
license: "MIT"
repo_url: "https://github.com/a16z-infra/ai-town"
demo_url: ""
image_url: https://github.com/a16z-infra/ai-town/assets/3489963/a4c91f17-23ed-47ec-8c4e-9f9a8505057d
install_cmd: "git clone https://github.com/a16z-infra/ai-town.git && cd ai-town && npm install"
author:
  github: "a16z-infra"
  name: "a16z-infra"
  url: "https://github.com/a16z-infra"
agent_prompt: |
  Before integrating or porting patterns from `a16z-infra/ai-town`, read the upstream `README.md` and `LICENSE` (MIT) to confirm terms and project layout.

  Inspect these key source files to understand the simulation loop, memory pipeline, and prompt assembly:
  - `convex/aiTown/agent.ts` (`toRemember`, `AWKWARD_CONVERSATION_TIMEOUT`, `startOperation`, `runAgentOperation`)
  - `convex/aiTown/agentOperations.ts` (`agentRememberConversation`, `agentSendMessage`)
  - `convex/aiTown/agentInputs.ts` (`agentFinishSendingMessage`)
  - `convex/agent/memory.ts` (`rememberConversation`, `searchMemories`, `rankAndTouchMemories`, `calculateImportance`, `reflectOnMemories`, `insertReflectionMemories`)
  - `convex/agent/conversation.ts` (`memoryWithOtherPlayer`, `continueConversationMessage`, `leaveConversationMessage`, `relatedMemoriesMessages`)

  Then integrate or port the async NPC memory and dialogue architecture into the target game repository (such as a TypeScript / Three.js / browser simulation):
  1. Ask the user before installing dependencies or overwriting existing simulation/dialogue files.
  2. Keep LLM calls strictly off the simulation tick using single-flight operation tokens and completion draining before ticking.
  3. Implement player-keyed memory and vector storage, 10n semantic candidate overfetch, min-max normalized reranking across relevance/importance/recency (0.99^elapsedHours), and threshold-gated reflection (>500 accumulated importance).
  4. Wrap retrieved memories in a separate untrusted data envelope for dialogue prompts and guard message publication against stale operation tokens.
  5. Add deterministic unit tests using a fake clock and stub LLM/embedding adapters to verify ranking math, touch cooldowns (300,000 ms), reflection trigger boundaries (500 vs 501), and stale-completion rejection.
verify_note: "Reviewed a16z-infra/ai-town agent loop, memory ranking, reflection, and conversation prompt modules at commit 9a1bd4c."
capabilities:
  - crowd-npcs
  - living-cities
  - llm-npcs
  - narrative-dialogue
search_terms:
  - ambient NPCs
  - AI town simulation
  - autonomous villagers
  - living city agents
technology:
  - TypeScript
  - Convex
  - JavaScript
threejs_integration: adaptation
related:
  - rvo2
  - recast-navigation-js
  - littlecity-io
  - tracery
---

> Open-source project by **[a16z-infra](https://github.com/a16z-infra)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Dropping raw LLM calls directly into a game loop freezes frames, leaks stale dialogue across state changes, and bloats prompt context until characters forget who they met five minutes ago. **AI Town** provides a battle-tested TypeScript blueprint for autonomous social agents whose dialogue, summarization, and higher-order reflections run asynchronously outside the simulation tick.

For Directed Games builders and coding agents creating living browser towns, RPG hubs, or AI-directed sandboxes, AI Town solves two hard engineering problems simultaneously: keeping frame ticks deterministic and responsive while background workers wait on inference, and selecting the right handful of past experiences through a transparent relevance-recency-importance reranker rather than naive sliding-window chat logs. Because its core logic is written in clean TypeScript, the memory store, operation-token dispatch, and reflection trigger can be ported cleanly into client/server web games or decoupled from Convex onto local IndexedDB, SQLite, or custom game servers.

## Technical Architecture & Key Source Files

AI Town separates real-time agent simulation from slow language-model work using an explicit single-operation token lifecycle and a three-stage memory pipeline (episodic summarization, multi-factor retrieval, and periodic reflection).

- **Tick-safe operation scheduling**: Each agent holds at most one active operation token at a time in [`agent.ts#L49-L102`](https://github.com/a16z-infra/ai-town/blob/9a1bd4c5896a93cba8192b82c887ac1138f60294/convex/aiTown/agent.ts#L49-L102) (`toRemember`) and [`agent.ts#L217-L254`](https://github.com/a16z-infra/ai-town/blob/9a1bd4c5896a93cba8192b82c887ac1138f60294/convex/aiTown/agent.ts#L217-L254) (`startOperation`). During each tick, the agent checks busy/timeout gates, prioritizes idle actions ahead of pending conversation summaries, and enforces peer typing locks, awkward-silence deadlines ([`agent.ts#L158-L216`](https://github.com/a16z-infra/ai-town/blob/9a1bd4c5896a93cba8192b82c887ac1138f60294/convex/aiTown/agent.ts#L158-L216)), and conversation duration/turn limits before invoking workers via [`agent.ts#L284-L302`](https://github.com/a16z-infra/ai-town/blob/9a1bd4c5896a93cba8192b82c887ac1138f60294/convex/aiTown/agent.ts#L284-L302) (`runAgentOperation`).
- **Off-tick conversation summarization & poignancy scoring**: When a dialogue concludes, [`agentOperations.ts#L25-L51`](https://github.com/a16z-infra/ai-town/blob/9a1bd4c5896a93cba8192b82c887ac1138f60294/convex/aiTown/agentOperations.ts#L25-L51) (`agentRememberConversation`) dispatches [`memory.ts#L24-L83`](https://github.com/a16z-infra/ai-town/blob/9a1bd4c5896a93cba8192b82c887ac1138f60294/convex/agent/memory.ts#L24-L83) (`rememberConversation`), which loads participants and transcripts ([`memory.ts#L84-L156`](https://github.com/a16z-infra/ai-town/blob/9a1bd4c5896a93cba8192b82c887ac1138f60294/convex/agent/memory.ts#L84-L156)), prompts for a first-person memory capped at 500 output tokens, scores emotional importance on a 0–9 scale at temperature 0 ([`memory.ts#L233-L272`](https://github.com/a16z-infra/ai-town/blob/9a1bd4c5896a93cba8192b82c887ac1138f60294/convex/agent/memory.ts#L233-L272) `calculateImportance`), generates an embedding, and commits both records.
- **Semantic overfetch and multi-factor reranking**: [`memory.ts#L11-L16`](https://github.com/a16z-infra/ai-town/blob/9a1bd4c5896a93cba8192b82c887ac1138f60294/convex/agent/memory.ts#L11-L16) (`MEMORY_OVERFETCH`) and [`memory.ts#L158-L231`](https://github.com/a16z-infra/ai-town/blob/9a1bd4c5896a93cba8192b82c887ac1138f60294/convex/agent/memory.ts#L158-L231) (`searchMemories`, `rankAndTouchMemories`) pull `10 * n` semantic candidates (default `n = 3`), compute exponential hourly recency decay `0.99 ^ floor((now - lastAccess) / 3_600_000)`, independently min-max normalize relevance, importance, and recency across the candidate pool (zeroing constant columns), sum the three normalized signals, and refresh `lastAccess` only for winning memories untouched for more than 5 minutes (`300_000 ms`).
- **Cumulative-importance reflection synthesis**: After storing a conversation memory, [`memory.ts#L276-L439`](https://github.com/a16z-infra/ai-town/blob/9a1bd4c5896a93cba8192b82c887ac1138f60294/convex/agent/memory.ts#L276-L439) (`reflectOnMemories`, `insertReflectionMemories`, `statementIds`, `getReflectionMemories`) reads the latest 100 memories and sums importance strictly after the previous reflection timestamp. Once that total exceeds 500, it prompts the model for three synthesized insights citing zero-based source statement indices, maps those indices back to provenance memory IDs, and embeds each insight back into the searchable store.
- **Prompt isolation & turn generation**: [`conversation.ts#L20-L186`](https://github.com/a16z-infra/ai-town/blob/9a1bd4c5896a93cba8192b82c887ac1138f60294/convex/agent/conversation.ts#L20-L186) (`memoryWithOtherPlayer`, `continueConversationMessage`, `leaveConversationMessage`) and [`conversation.ts#L226-L269`](https://github.com/a16z-infra/ai-town/blob/9a1bd4c5896a93cba8192b82c887ac1138f60294/convex/agent/conversation.ts#L226-L269) (`relatedMemoriesMessages`) tailor retrieval queries per conversation phase (greeting, continuation, farewell), cap generated dialogue at 300 tokens, strip echoed speaker prefixes, and place retrieved memory text inside a dedicated user-role JSON block marked as untrusted data. Message dispatch and completion handling live in [`agentOperations.ts#L189-L216`](https://github.com/a16z-infra/ai-town/blob/9a1bd4c5896a93cba8192b82c887ac1138f60294/convex/aiTown/agentOperations.ts#L189-L216) and [`agentInputs.ts#L77-L118`](https://github.com/a16z-infra/ai-town/blob/9a1bd4c5896a93cba8192b82c887ac1138f60294/convex/aiTown/agentInputs.ts#L77-L118).

## Integration & Implementation Playbook

Preserve these data contracts when wiring AI Town's architecture into your own engine or web game:

- **Ownership & keys**: Memories belong to player identities (not ephemeral agent handles). If your game runs multiple worlds or shards, qualify vector-filter keys by `(worldId, playerId)` so embeddings never leak across realms.
- **Shared clock & vector invariants**: Store `createdAt` and `lastAccess` in milliseconds on a single monotonic/simulation clock, and ensure every stored `embeddingId` resolves to a valid memory record so joins cannot fail mid-ranking. Keep all embeddings in one consistent model vector space.
- **Typed payloads**: Distinguish conversation memories (referencing `conversationId` and non-owner participant IDs) from reflection memories (storing provenance `relatedMemoryIds`).

Recommended port sequence:

1. **Stand up indexed stores and deterministic adapters**: Implement player, archived transcript, memory, and float64 embedding stores indexed by owner, `(owner, memoryType)`, and `embeddingId`. Abstract chat and embedding calls behind interfaces with offline deterministic stubs so you can test locally without API spend.
2. **Wire non-blocking operation tokens**: Allocate a unique operation ID when dispatching background inference and drain completed jobs at the start of each simulation tick. Validate both the active operation token and ongoing conversation membership *before* writing message text to the transcript (hardening upstream's store-before-verify ordering).
3. **Implement summarization and poignant rating**: Archive transcripts in strict chronological order before queuing summary work. Initialize `lastAccess` to the final message's timestamp, parse importance ratings defensively (leading float, fallback to first digit run, fallback to `5`, optionally clamped to `[0, 9]`), and commit memory plus embedding atomically.
4. **Build transactional retrieval and reranking**: Pull up to `10 * n` candidates via exact cosine similarity (or ANN index) scoped to the owner, carry each candidate's similarity score through the memory lookup, evaluate all recency scores from one frozen `now` snapshot, rank with deterministic tie-breaking, and touch only selected winners older than `now - 300_000 ms`.
5. **Attach reflection and structured prompt assembly**: Trigger reflection strictly when post-cutoff importance exceeds `500`, validating every returned statement index before persisting insights so malformed LLM output fails safely without rolling back the conversation memory. Inject retrieved memories only on greetings and continuations (skipping retrieval on farewells) inside an untrusted JSON data envelope separated from persona rules.

## Performance Budget, Trade-offs & Verification

- **Compute & memory footprint**: A brute-force exact cosine scan across `M` memories of dimension `D` scales at `O(M * D)` plus `O(M log K)` for top-`K` selection (`K = 10n`, typically 30). At `D = 384` in float64, each embedding consumes ~3 KB of raw payload before index overhead. Reranking executes at most `K` indexed reads, `O(K log K)` sorting, and at most `n` database writes.
- **Inference fan-out**: Every non-empty conversation summary costs 2 chat completions (summary + importance) and 1 embedding call. When reflection fires and generates `r` insights, add 1 reflection completion plus `r` importance ratings and `r` embeddings. Measure queue wait, model latency, vector lookup, and touch writes independently on fixed transcripts.
- **Pitfalls to monitor**:
  - *Touch-feedback lock-in*: Frequently recalled old memories refresh `lastAccess` and can crowd out newer events; log raw vs. normalized component scores and touch timestamps.
  - *Candidate-pool blind spots*: A high-importance or brand-new memory cannot rank if semantic search never includes it in the top `10n` pool; audit recall before tweaking weights.
  - *Lost summaries & prompt injection*: Deduplicate summary jobs with an idempotent `(ownerId, conversationId)` key so timeouts do not silently drop memories, and never wire dialogue model outputs directly to privileged game commands despite untrusted-data prompt labels.
- **Verification checks**:
  - *Exact rerank fixture*: At `now = 7_200_000 ms` with `n = 2`, supply candidates `A, B, C` with relevance `(1, 0, 0.5)`, importance `(0, 9, 0)`, and `lastAccess = (0, 6_900_000, 0)`. Raw recency equals `(0.9801, 1, 0.9801)`, normalized recency `(0, 1, 0)`, and combined totals `(1, 2, 0.5)`. Assert the exact returned order `[B, A]` and confirm only `A` gets touched (`B` sits exactly on the 300,000 ms boundary and `C` was not selected).
  - *Boundary & safety suite*: Assert empty pools return empty results with zero writes, constant score columns yield finite `0` scores rather than `NaN`, reflection triggers at cumulative importance `501` but not `500`, out-of-range reflection statement indices abort insight writes cleanly, stale operation completions cannot clear newer tokens or store text, and reflected insights surface in continuation untrusted envelopes but never in system instructions or farewell prompts.

## Source & Licensing

- **Repository**: [https://github.com/a16z-infra/ai-town](https://github.com/a16z-infra/ai-town)
- **License**: `MIT` — permissive open-source license allowing commercial and indie game integration with copyright and license notice attribution.
