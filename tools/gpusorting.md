---
title: GPUSorting
tagline: High-throughput GPU OneSweep radix sort in HLSL and CUDA using upfront histograms and decoupled look-back.
kind: library
category: cli-pipeline
platforms:
  - cpp
  - unity
tags:
  - gpu-sorting
  - radix-sort
  - onesweep
  - hlsl
  - cuda
  - compute-shaders
  - webgpu
license: ""
repo_url: https://github.com/b0nes164/GPUSorting
demo_url: ""
image_url: https://github.com/b0nes164/GPUSorting/assets/68340554/421ac4a3-6077-45af-b4cf-d27395b4d9b1
install_cmd: git clone https://github.com/b0nes164/GPUSorting.git
author:
  github: b0nes164
  name: b0nes164
  url: https://github.com/b0nes164
agent_prompt: |
  First read the README and inspect the repository root of b0nes164/GPUSorting to check its current license terms before copying or porting any code.
  Examine the OneSweep D3D12/HLSL and CUDA kernels in `GPUSortingD3D12/Shaders/SweepCommon.hlsl` (`InitSweep`, `GlobalHistogram`, `GlobalHistExclusiveScanWGE16`, `AssignPartitionTile`, `Lookback`, `LookbackWithFallback`), `GPUSortingD3D12/Shaders/OneSweep.hlsl` (`ScatterDevicePartial`), `GPUSortingD3D12/Shaders/SortCommon.hlsl` (`WarpLevelMultiSplitWGE16`, `RankKeysWLT16`), and `GPUSortingCUDA/Sort/OneSweep.cu`.
  Port the 4-pass 8-bit LSD radix sort (uint32 keys with optional 32-bit payloads) to the user's target compute stack (e.g. WebGPU/WGSL, D3D12, Vulkan, or CUDA). IMPORTANT: If targeting WebGPU or any GPU backend without a guaranteed workgroup forward-progress model, implement the non-spinning 3-step reduce/prefix-scan/scatter fallback instead of spinning decoupled look-back to avoid GPU hangs.
  Ask before adding build dependencies or modifying existing compute pipelines.
  Verify against a stable CPU reference sort across N=0, 1, P-1, P, P+1, all-equal keys, 0xffffffff tails, and a small P=2 fixture (`[257/A, 2/B, 1/C, 257/D, 0/E]`), checking exact key+payload stability after every byte pass and verifying zero out-of-bounds writes.
verify_note: Reviewed b0nes164/GPUSorting HLSL and CUDA OneSweep radix sort shaders; upstream license not declared in metadata so manual license verification is required.
capabilities:
  - webgpu-optimization
  - gpu-compute
  - particle-sorting
search_terms:
  - GPU radix sort
  - WebGPU compute sorting
  - Gaussian splat sorting
  - transparency sorting
technology:
  - HLSL
  - WGSL
  - WebGPU
  - DirectX 12
threejs_integration: reference
feature_compat:
  radix-sort-compute: requires-port
related:
  - instanced-mesh
  - meshoptimizer
  - brush
  - three-quarks
---

> Open-source project by **[b0nes164](https://github.com/b0nes164)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Fast GPU sorting is a foundational primitive for modern game rendering and simulation: depth-sorting transparent particles or Gaussian splats, building Morton-coded spatial hashes and light BVHs, compacting indirect draw lists, and organizing rigid-body broadphase pairs. **GPUSorting** provides battle-tested HLSL (D3D12) and CUDA implementations of **OneSweep**—a single-dispatch-per-byte least-significant-digit (LSD) GPU radix sort powered by upfront multi-pass histograms and decoupled look-back.

For teams building high-density WebGPU, D3D12, or Vulkan scenes—including particle pipelines and spatial acceleration structures in Directed Games projects—studying GPUSorting shows how to cut global memory traffic down to one upfront read plus four scatter passes, while also highlighting the exact workgroup forward-progress constraints required before enabling spinning look-back on a given GPU API.

## Technical Architecture & Key Source Files

GPUSorting sorts 32-bit unsigned keys (with optional 32-bit payloads) in four 8-bit passes (`digit = (x >> (8 * p)) & 0xFF`). Because earlier passes only permute elements, all four 256-bin global histograms can be computed in a single upfront sweep over the input buffer and exclusively scanned into global base offsets $B[p, d]$ before any scatter begins.

- **Initialization, Upfront Histograms & Exclusive Scan:** [`InitSweep`](https://github.com/b0nes164/GPUSorting/blob/09a6081d964b682bbb58838b83ab75aebe7f4e05/GPUSortingD3D12/Shaders/SweepCommon.hlsl#L18-L63), [`GlobalHistogram`](https://github.com/b0nes164/GPUSorting/blob/09a6081d964b682bbb58838b83ab75aebe7f4e05/GPUSortingD3D12/Shaders/SweepCommon.hlsl#L69-L117), and [`GlobalHistExclusiveScanWGE16`](https://github.com/b0nes164/GPUSorting/blob/09a6081d964b682bbb58838b83ab75aebe7f4e05/GPUSortingD3D12/Shaders/SweepCommon.hlsl#L122-L143) clear scratch tables, accumulate all four byte histograms in one pass, and scan each 256-bin row into global starting positions.
- **Logical Tile Tickets & Decoupled Look-back:** [`AssignPartitionTile`](https://github.com/b0nes164/GPUSorting/blob/09a6081d964b682bbb58838b83ab75aebe7f4e05/GPUSortingD3D12/Shaders/SweepCommon.hlsl#L200-L244), [`Lookback`](https://github.com/b0nes164/GPUSorting/blob/09a6081d964b682bbb58838b83ab75aebe7f4e05/GPUSortingD3D12/Shaders/SweepCommon.hlsl#L268-L295), and [`LookbackWithFallback`](https://github.com/b0nes164/GPUSorting/blob/09a6081d964b682bbb58838b83ab75aebe7f4e05/GPUSortingD3D12/Shaders/SweepCommon.hlsl#L317-L368) decouple execution order from dispatch ID via an atomic ticket counter. Each tile publishes its per-digit count to its successor row with two low status bits (`0` empty, `1` local reduction, `2` complete inclusive prefix), then walks backward across earlier rows until hitting a complete prefix to compute $A[t, d] = B[p, d] + \sum_{u < t} C[u, d]$.
- **Warp-Level Ranking & Coalesced Scatter:** [`WarpLevelMultiSplitWGE16`](https://github.com/b0nes164/GPUSorting/blob/09a6081d964b682bbb58838b83ab75aebe7f4e05/GPUSortingD3D12/Shaders/SortCommon.hlsl#L337-L375), [`RankKeysWLT16`](https://github.com/b0nes164/GPUSorting/blob/09a6081d964b682bbb58838b83ab75aebe7f4e05/GPUSortingD3D12/Shaders/SortCommon.hlsl#L400-L457), and [`ScatterDevicePartial`](https://github.com/b0nes164/GPUSorting/blob/09a6081d964b682bbb58838b83ab75aebe7f4e05/GPUSortingD3D12/Shaders/OneSweep.hlsl#L77-L130) group equal-digit lanes with 8-bit subgroup ballots (with a packed 16-bit fallback for narrow waves below 16 lanes), stage keys stably in shared memory at local slot $s = L[t, d] + r$, and scatter to global destination $A[t, d] - L[t, d] + s$.
- **CUDA Reference Tuning:** [`BIN_PART_SIZE`](https://github.com/b0nes164/GPUSorting/blob/09a6081d964b682bbb58838b83ab75aebe7f4e05/GPUSortingCUDA/Sort/OneSweep.cu#L17-L42), [`G_HIST_VEC_SIZE`](https://github.com/b0nes164/GPUSorting/blob/09a6081d964b682bbb58838b83ab75aebe7f4e05/GPUSortingCUDA/Sort/OneSweep.cu#L64-L110), [`s_localHistogram`](https://github.com/b0nes164/GPUSorting/blob/09a6081d964b682bbb58838b83ab75aebe7f4e05/GPUSortingCUDA/Sort/OneSweep.cu#L256-L304), [`passHistogram`](https://github.com/b0nes164/GPUSorting/blob/09a6081d964b682bbb58838b83ab75aebe7f4e05/GPUSortingCUDA/Sort/OneSweep.cu#L305-L344), and [`altPayload`](https://github.com/b0nes164/GPUSorting/blob/09a6081d964b682bbb58838b83ab75aebe7f4e05/GPUSortingCUDA/Sort/OneSweep.cu#L522-L556) illustrate high-occupancy tuning (16 warps, 15 keys/thread, 7,680-key binning tiles, and 65,536-key histogram tiles).

## Integration & Implementation Playbook

1. **Preallocate Ping-Pong & Scratch Buffers:** Provide two non-aliasing key buffers (plus matching payload buffers if sorting key-value pairs), four 256-bin global histogram rows, four zero-initialized pass-state tables, and per-pass atomic ticket counters. Treat all offsets and counts in record indices rather than bytes, and short-circuit immediately when $N = 0$.
2. **Choose Progress-Safe Synchronization Up Front:** Decoupled look-back requires device-scope coherent atomics and a documented workgroup forward-progress guarantee. On WebGPU or mobile/integrated GPUs without guaranteed forward progress, select a classic three-dispatch pipeline per byte (per-tile count → global tile-prefix scan → stable scatter) *before* dispatch—never rely on recovery from a hung spin loop.
3. **Run the Upfront Histogram & Seed Row 0:** Count all four bytes of every input key in one pass, exclusively scan each 256-bin row into $B[p, d]$, and seed row 0 of each pass table with $B$ tagged as a complete prefix (`tag = 2`) so look-back always terminates cleanly.
4. **Claim Tiles & Stage Stable Local Order:** Launch one workgroup per tile of $P$ records (start with $P = 256$ for a portable baseline before tuning toward larger tile sizes). Have one lane fetch-add the pass ticket and broadcast it, count digits and assign same-digit ranks in strict input order, publish tile counts $C[t, d]$ with `tag = 1` to row $t + 1$ (skipping the last tile unless extra storage is allocated), scan local counts into $L[t, d]$, and stage records in shared memory at $L[t, d] + r$.
5. **Resolve Global Offsets & Scatter:** For each digit, read row $t$ with device-coherent atomics—spin on empty (`0`), accumulate and step backward on reduction (`1`), and stop upon adding a complete prefix (`2`). Atomically add $A[t, d]$ plus a tag increment of `1` into row $t + 1$ to promote it to a complete prefix, synchronize the workgroup, scatter keys and payloads to $A[t, d] - L[t, d] + s$ (using unsigned modular arithmetic or $A + r$ when $A < L$), insert a device barrier, swap input/output buffers, and advance to the next byte.

## Performance Budget, Trade-offs & Verification

- **Bandwidth & Footprint:** For $N$ uint32 keys and $T = \lceil N / P \rceil$ tiles, minimum key traffic is $36N$ bytes (one upfront read + four read/write passes), with 32-bit payloads adding $32N$ bytes. Packed pass-state tables require $4{,}096 T$ bytes across all four passes, plus 4 KiB for global histograms and 16 bytes for ticket counters. Because two low bits carry status tags, packed counts safely support $N \le 2^{30} - 1$.
- **Trade-offs & Failure Modes:**
  - *GPU hangs:* A stall at row 0 signals missing initialization or dispatch barriers; a stall above row 0 signals an unscheduled predecessor on a backend lacking forward progress.
  - *Stability regressions:* Ranking equal keys by execution order instead of input order silently corrupts multi-pass LSD sorting and payload ordering.
  - *Unsigned underflow:* Computing `A - L + s` with checked unsigned arithmetic can trap when $A < L$; use explicit wrapping unsigned math or direct $A + r$ addressing.
  - *Skewed inputs:* All-equal keys maximize atomic contention and look-back chain depth; profile uniform, skewed, and constant-key distributions separately.
- **Verification Checklist:**
  - Validate the $P = 2$ trace `[257/A, 2/B, 1/C, 257/D, 0/E]` pass-by-pass: byte 0 yields `[0/E, 257/A, 1/C, 257/D, 2/B]`, byte 1 yields `[0/E, 1/C, 2/B, 257/A, 257/D]`, and passes 2–3 leave order unchanged.
  - Compare seeded random arrays tagged with original-index payloads against a stable CPU sort across $N \in \{0, 1, P-1, P, P+1\}$, all-equal keys, and `0xffffffff` tails, asserting exact key/payload equality, one write per output slot, and untouched buffer canaries.
  - Simulate delayed publication in a unit state-machine test to exercise empty retries, multi-hop reductions, and complete-prefix termination, and run the same suite against the non-spinning fallback path.

## Source & Licensing

- **Repository:** [https://github.com/b0nes164/GPUSorting](https://github.com/b0nes164/GPUSorting)
- **License:** No SPDX license string was detected in the repository metadata for this listing. **Verify the upstream repository's license file and redistribution terms directly on GitHub before using or porting code in commercial or redistributed games.**
