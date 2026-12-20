---
title: enkiTS
tagline: Lightweight C/C++ task scheduler using range-splitting work stealing, priority deques, and thread-affine pinned tasks.
kind: library
category: cli-pipeline
platforms:
  - cpp
tags:
  - job-system
  - work-stealing
  - multithreading
  - cpp
  - task-scheduler
  - engine-architecture
  - performance
license: Zlib
repo_url: https://github.com/dougbinks/enkiTS
demo_url: ""
image_url: https://raw.githubusercontent.com/juliettef/Media/main/Avoyd_2019-06-22_enkiTS_microprofile.jpg
install_cmd: git clone https://github.com/dougbinks/enkiTS.git
author:
  github: dougbinks
  name: Doug Binks
  url: https://github.com/dougbinks
agent_prompt: |
  Integrate dougbinks/enkiTS or port its range-splitting work-stealing job scheduler into this game engine or native tooling pipeline.
  1. First read the upstream README and Zlib LICENSE at https://github.com/dougbinks/enkiTS.
  2. Inspect the key scheduler files: `src/TaskScheduler.cpp` (`SplitTask`, `SplitAndAddTask`, `AddTaskSetToPipeInt`, `AddPinnedTaskInt`, `TaskComplete`, `WaitforTask`, `WaitForNewTasks`, `Hash32`), `src/LockLessMultiReadPipe.h` (`ReaderTryReadBack`, `WriterTryReadFront`, `WriterTryWriteFront`, `LocklessMultiWriteIntrusiveList`), and `src/TaskScheduler.h` (`TaskSetPartition`, `RunPinnedTasks`, `OnDependenciesComplete`).
  3. Ask the user before adding dependencies or overwriting files; clarify whether to compile `enkiTS` directly in C/C++ or implement a clean mutex-backed equivalent in Rust/C++/WASM worker pools.
  4. Preserve half-open range intervals `[start, end)`, reserve completion counts strictly *before* publishing batches, keep thread-affine pinned tasks isolated from steal pipes, and ensure waiting threads help execute eligible tasks at or above target priority.
  5. Verify with deterministic concurrency tests: replay a 4-slot, 120-item, `minRange=5` split fixture (`G=10`, `A=40`) checking exact single visitation per item, race owner vs. thief on a single record, test inline fallback on full deque push, and verify two-parent dependency join dispatches the child exactly once.
verify_note: Reviewed dougbinks/enkiTS range-splitting scheduler, lock-free multi-read pipe, pinned queues, and dependency dispatch.
capabilities:
  - cli-pipeline
  - webgpu-optimization
  - procedural-terrain
  - hydraulic-erosion
  - procedural-cities
  - living-cities
search_terms:
  - game engine architecture
  - profiling pipeline
  - procedural terrain
  - erosion landscape
  - procedural cities
  - urban environments
  - job system
  - work stealing
  - multithreading
  - cpp
technology:
  - C++
  - WebAssembly
threejs_integration: ready
related:
  - tiled
  - comfyui-3d-pack
  - comfyui-hunyuan3dwrapper
  - comfyui-trellis2
---

> Open-source project by **[dougbinks](https://github.com/dougbinks)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Modern game loops, mesh processors, voxel bakers, and headless asset pipelines need to saturate every CPU core without drowning in per-item heap allocations or scheduling overhead. **enkiTS** is a battle-tested, tiny C/C++ task scheduler engineered specifically for games. Instead of allocating thousands of tiny jobs, it publishes **coarse index ranges** into fixed-size 256-slot per-thread deques, lets idle workers steal and lazily split oversized chunks on demand, and routes thread-affine work (such as main-thread GPU command recording or file I/O) through dedicated **pinned task queues** that thieves never touch.

For native Directed Games tooling, C++/Rust/WASM asset pipelines, or multi-threaded gameplay and physics engines, enkiTS provides a remarkably clean, low-overhead job architecture with helping waits and dependency graphs built right in.

## Technical Architecture & Key Source Files

enkiTS combines bounded per-priority range pipes, lazy range subdivision, atomic completion tracking, and intrusive pinned lists:

- **Bounded owner/thief range pipes:** [`LockLessMultiReadPipe.h`](https://github.com/dougbinks/enkiTS/blob/c947c2c4acfc1af535a28ab0bc9af0081242305c/src/LockLessMultiReadPipe.h#L57-L222) (`m_Flags`, `WriterTryWriteFront`, `WriterTryReadFront`, `ReaderTryReadBack`) gives each `(thread, priority)` pair a 256-slot circular buffer (`gc_PipeSizeLog2` in [`TaskScheduler.cpp`](https://github.com/dougbinks/enkiTS/blob/c947c2c4acfc1af535a28ab0bc9af0081242305c/src/TaskScheduler.cpp#L62-L111)). Owners push and pop the newest (front) end for cache locality, while thieves claim slots from the oldest (back) end via acquire-release CAS on per-slot flags so coarse chunks are stolen first.
- **Pinned thread-affine queues:** [`LocklessMultiWriteIntrusiveList`](https://github.com/dougbinks/enkiTS/blob/c947c2c4acfc1af535a28ab0bc9af0081242305c/src/LockLessMultiReadPipe.h#L225-L281), [`AddPinnedTaskInt`](https://github.com/dougbinks/enkiTS/blob/c947c2c4acfc1af535a28ab0bc9af0081242305c/src/TaskScheduler.cpp#L900-L940), and [`RunPinnedTasks`](https://github.com/dougbinks/enkiTS/blob/c947c2c4acfc1af535a28ab0bc9af0081242305c/src/TaskScheduler.h#L334-L354) guarantee that graphics, audio, or main-thread callbacks execute exclusively on their target thread slot.
- **Two-tier range splitting & victim probing:** [`SplitTask`](https://github.com/dougbinks/enkiTS/blob/c947c2c4acfc1af535a28ab0bc9af0081242305c/src/TaskScheduler.cpp#L151-L181), [`SplitAndAddTask`](https://github.com/dougbinks/enkiTS/blob/c947c2c4acfc1af535a28ab0bc9af0081242305c/src/TaskScheduler.cpp#L812-L855), and [`AddTaskSetToPipeInt`](https://github.com/dougbinks/enkiTS/blob/c947c2c4acfc1af535a28ab0bc9af0081242305c/src/TaskScheduler.cpp#L862-L898) partition sets into coarse initial chunks (`m_NumInitialPartitions`) and finer execution grains (`m_MinRange` in [`TaskScheduler.h`](https://github.com/dougbinks/enkiTS/blob/c947c2c4acfc1af535a28ab0bc9af0081242305c/src/TaskScheduler.h#L146-L203)). When a worker acquires a chunk larger than execution grain $G$, it redistributes the remainder (capped via [`gc_MaxStolenPartitions`](https://github.com/dougbinks/enkiTS/blob/c947c2c4acfc1af535a28ab0bc9af0081242305c/src/TaskScheduler.cpp#L591-L625)) before running its own prefix—falling back to inline execution if a pipe is full. Victim sweeps use a saved hint and [`Hash32`](https://github.com/dougbinks/enkiTS/blob/c947c2c4acfc1af535a28ab0bc9af0081242305c/src/TaskScheduler.cpp#L515-L550) ([`hintPipeToCheck_io_`](https://github.com/dougbinks/enkiTS/blob/c947c2c4acfc1af535a28ab0bc9af0081242305c/src/TaskScheduler.cpp#L552-L590)).
- **Completion accounting, helping waits & dependencies:** [`TaskComplete`](https://github.com/dougbinks/enkiTS/blob/c947c2c4acfc1af535a28ab0bc9af0081242305c/src/TaskScheduler.cpp#L628-L666) reserves completion counts *prior* to publishing batches, publishes `0` with release semantics on the final decrement, and fires downstream edges via [`OnDependenciesComplete`](https://github.com/dougbinks/enkiTS/blob/c947c2c4acfc1af535a28ab0bc9af0081242305c/src/TaskScheduler.h#L496-L524). [`WaitforTask`](https://github.com/dougbinks/enkiTS/blob/c947c2c4acfc1af535a28ab0bc9af0081242305c/src/TaskScheduler.cpp#L957-L1006) keeps callers productive by running eligible work at or above the waited task's priority, while [`WaitForNewTasks`](https://github.com/dougbinks/enkiTS/blob/c947c2c4acfc1af535a28ab0bc9af0081242305c/src/TaskScheduler.cpp#L668-L718) and [`WaitForNewPinnedTasks`](https://github.com/dougbinks/enkiTS/blob/c947c2c4acfc1af535a28ab0bc9af0081242305c/src/TaskScheduler.cpp#L1142-L1189) handle backoff spinning and semaphore parking.

## Integration & Implementation Playbook

1. **Assign stable scheduler thread slots:** Reserve slot `0` for the main thread, allocate any external registered thread slots, and pre-allocate per-priority (default 3 priorities via [`ENKITS_TASK_PRIORITIES_NUM`](https://github.com/dougbinks/enkiTS/blob/c947c2c4acfc1af535a28ab0bc9af0081242305c/src/TaskScheduler.h#L27-L31)) 256-slot range deques and pinned FIFOs before spawning workers.
2. **Respect range and lifetime contracts:** Express every parallel loop as unsigned half-open `[start, end)` intervals (`TaskSetPartition` in [`TaskScheduler.h`](https://github.com/dougbinks/enkiTS/blob/c947c2c4acfc1af535a28ab0bc9af0081242305c/src/TaskScheduler.h#L69-L114)). Keep task objects, backing arrays, and outgoing dependency descriptors alive until completion and dependency fan-out finish.
3. **Compute coarse and fine grains cleanly:** With $T$ total slots and $q = \min(T, \text{hwThreads})$, size execution grain $G = \max(\text{minGrain}, \lfloor N / \max(1, q(q-1)) \rfloor)$ and initial publish grain $A = \max(\text{minGrain}, \lfloor N / \min(8, \max(1, q-1)) \rfloor)$ (using divisor `1` when $T = 1$).
4. **Reserve completion before publication:** Always increment the running count by the upper bound of slots to be pushed *before* exposing any chunk to thieves, then adjust down for failed pushes—executing a grain inline on push failure and re-queuing the suffix so no items are dropped.
5. **Pump pinned tasks and merge thread-local outputs:** Service slot `0` pinned tasks inside your main engine loop or helping wait, and accumulate per-slot write buffers (indexed by executing thread slot ID) to merge deterministically after `WaitforTask` returns.

## Performance Budget, Trade-offs & Verification

- **Memory & polling cost:** Each upstream 256-slot range pipe holds ~5,132 bytes before padding (16-byte records + 4-byte flags + 3 atomic counters), totaling ~123 KiB for 8 thread slots across 3 priorities. An idle miss sweep across $L$ priorities performs at most $L(T + 2)$ range queue probes before spinning 10 backoff cycles and parking.
- **Common pitfalls:** Reserving completion counts *after* pushing lets fast thieves finish and zero the counter mid-submission. Dropping a suffix after a failed deque push silently skips array elements. Forgetting to pump pinned queues on slot `0` or an external thread deadlocks dependencies waiting on those pins. Starving low-priority work happens if high-priority jobs continuously flood the queue—track queue age per priority.
- **Verification checks:**
  - *Deterministic range split fixture:* With 4 slots, 4 hardware threads, set size `120`, and `minRange = 5`, verify divisors `12` and `3` produce $G = 10$ and $A = 40$, slot `0` publishes `[0,40)`, `[40,80)`, `[80,120)`, a thief on `[0,40)` executes `[0,10)` and republishes `[10,20)`, `[20,30)`, `[30,40)`, and all 120 items are visited exactly once.
  - *Edge & contention tests:* Verify `N = 0` triggers zero callbacks and `N = 3` (`minRange = 5`) runs `[0, 3)`. Force a failed push of a 40-item prefix to confirm inline `[0, 10)` execution plus full coverage of `[10, 40)`. Race an owner pop against a thief steal on one slot and require exactly one winner.
  - *Pinned & dependency checks:* Park a pinned-only thread, submit one pin, and assert timely single execution; complete two parent tasks feeding one child and verify the child runs only after the second parent completes.

## Source & Licensing

- **Repository:** [dougbinks/enkiTS](https://github.com/dougbinks/enkiTS)
- **License:** Zlib — ultra-permissive for commercial and indie games with no binary attribution mandate.
