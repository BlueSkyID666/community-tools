---
title: Animation Compression Library (ACL)
tagline: Production C++ skeletal animation compressor using clip segmentation, padded range normalization, and object-space error-bounded variable-bitrate quantization.
kind: library
category: rigging-animation
platforms:
  - universal
  - unreal
  - cpp
tags:
- animation-compression
- skeletal-animation
- quantization
- rigging
- cpp
- wasm-port
- gltf
- performance
license: MIT
repo_url: https://github.com/nfrechette/acl
demo_url: ""
image_url: https://raw.githubusercontent.com/nfrechette/acl/develop/docs/images/acl_banner.jpg
install_cmd: git clone https://github.com/nfrechette/acl.git
author:
  github: nfrechette
  name: Nicholas Frechette
  url: https://github.com/nfrechette
agent_prompt: |
  Integrate Animation Compression Library (ACL) or port its segmented variable-bitrate skeletal compression pipeline from https://github.com/nfrechette/acl into my asset pipeline or runtime.
  1. Read the upstream README and MIT LICENSE first.
  2. Inspect the core compression headers: `includes/acl/compression/impl/segment.transform.h` (`split_samples_per_segment`, `segment_streams`, `constant_translation`), `normalize.transform.h` (`extract_clip_bone_ranges`, `fixup_range`, `normalize_sample`, `normalize_segment_streams`), `quantize.transform.h` (`set_segment`, `max_error_sq`, `initialize_bone_bit_rates_v2`, `quantize_all_streams`), and `bit_rate_policies.transform.h` (`local_to_object_space`, `measure_chain`).
  3. Ask before adding dependencies/submodules or modifying my animation loader/runtime, and clarify whether we are binding ACL natively (C++/WASM) or writing a clean-room offline encoder/decoder for my browser/Three.js engine.
  4. Preserve clip-level then padded segment-level normalization, inverse decode order (undo segment range then clip range), and object-space 6-point shell-radius error evaluation across ancestor-to-descendant bone chains.
  5. Verify with the single-root 30 Hz fixture (`X = 0..8`, `ideal=4`, `max=5`): assert segment split `[5, 4]` with starts `[0, 5]`, clip-normalized segment-0 range `[0, 0.5]` padded to `(min=0, extent=128)`, 2-bit failure at `X=2` (`1024/765` vs tol `0.5`), 4-bit passing codes `[0,4,7,11,15]`, and a hierarchy test confirming a 1-unit parent translation produces a 1-unit child object-space error.
verify_note: Reviewed nfrechette/acl segmentation, range normalization/padding, and object-space variable-bitrate quantization headers at commit a4ef589.
capabilities:
  - skeletal-rigging
  - animation-export
  - character-realism
  - procedural-cities
  - living-cities
search_terms:
  - character animation
  - skeletal rigging
  - realistic characters
  - 3D avatars
  - procedural cities
  - urban environments
  - animation compression
  - skeletal animation
  - quantization
  - rigging
technology:
  - Unreal Engine
  - C++
  - WebAssembly
threejs_integration: ready
related:
  - magicarticulate
  - ozz-animation
  - three-vrm
  - theatre-js
---

> Open-source project by **[nfrechette](https://github.com/nfrechette)**. Listed in the Directed Games open-source toolkit with full upstream attribution.

## Overview & Why It Matters for Directed Games

Raw 30–60 Hz skeletal animation clips quickly balloon download payloads and RAM budgets—especially for browser-delivered Three.js/WebGPU games and large character rosters. **Animation Compression Library (ACL)** is an industry-standard C++ library (used across AAA and indie engines alike) that shrinks keyframed bone tracks by an order of magnitude while guaranteeing bounded **object-space** visual error—so subtle root-bone quantization never causes feet to slide or hands to miss weapons down the kinematic chain.

Whether you compile ACL natively/to WASM or have a coding agent implement a compact segmented quantizer for your Directed Workbench glTF build step, ACL's two-stage normalization (clip range + padded segment range) and hierarchy-aware bit-rate search represent the gold standard for real-time character animation.

## Technical Architecture & Key Source Files

ACL compresses uniformly sampled local-space `TRS` tracks through four tightly coupled stages:

- **Adaptive Clip Segmentation:** [`segment.transform.h`](https://github.com/nfrechette/acl/blob/a4ef5899d69e924b33029af4ff9abdb4e3115c7e/includes/acl/compression/impl/segment.transform.h#L65-L260) (`split_samples_per_segment`, `segment_streams`, `constant_translation`) leaves short clips intact below the maximum segment length (`24` keys) and splits longer clips into `ideal`-sized segments (`16` keys), evenly absorbing a small remainder across earlier segments whenever slack allows. Constant tracks are separated and stored once per clip.
- **Two-Stage Normalization & Padded 8-Bit Segment Ranges:** [`normalize.transform.h`](https://github.com/nfrechette/acl/blob/a4ef5899d69e924b33029af4ff9abdb4e3115c7e/includes/acl/compression/impl/normalize.transform.h#L106-L439) (`extract_clip_bone_ranges`, `fixup_range`, `normalize_sample`, `normalized_rotation`, `normalize_translation_streams`, `normalize_scale_streams`, `normalize_segment_streams`) first normalizes each animated component across the whole clip via `(x - min) / extent` (returning `0` if `extent < 1e-9`). For multi-segment clips, each segment's sub-range is quantized onto an 8-bit grid (`Q = 255`) with conservative padding: flooring the min code (decrementing if decoded min exceeds true min) and ceiling the required extent `origMax - paddedMin` (incrementing only if the decoded extent falls short of required extent).
- **Variable-Bitrate Search & Object-Space Error Metric:** [`quantize.transform.h`](https://github.com/nfrechette/acl/blob/a4ef5899d69e924b33029af4ff9abdb4e3115c7e/includes/acl/compression/impl/quantize.transform.h#L302-L3682) (`set_segment`, `local_query`, `max_error_sq`, `initialize_bone_bit_rates_v2`, `quantize_all_streams`) and [`bit_rate_policies.transform.h`](https://github.com/nfrechette/acl/blob/a4ef5899d69e924b33029af4ff9abdb4e3115c7e/includes/acl/compression/impl/bit_rate_policies.transform.h#L327-L410) (`local_to_object_space`, `measure_chain`) bind one segment at a time and pick separate bit rates per bone for rotation, translation, and scale. Candidate bit rates are validated by composing the full ancestor-to-descendant chain into object space and early-exiting whenever any squared shell-point error meets or exceeds the joint's tolerance.

## Integration & Implementation Playbook

1. **Validate & Topologically Sort the Skeleton:** Require finite local-space `TRS` keys, normalized quaternions, a positive sample rate (Hz), an acyclic parent array, and per-joint shell radii plus error tolerances in engine length units. Strip exact constant tracks up front and retain an immutable reference clip.
2. **Apply Two-Stage Range Normalization:** Extract clip-level minima and extents, normalize animated channels into `[0, 1]`, partition keys into segments (`ideal = 16`, `max = 24`), and—when more than one segment exists—compute padded 8-bit segment ranges and re-normalize within each segment.
3. **Implement Exact Inverse Decoding:** Quantize normalized scalar `u` at `b` bits (`L = 2^b - 1`) via `floor(u * L + 0.5)`. On decode, divide by `L`, undo segment normalization first (`x = segMin + u * segExtent`), then undo clip normalization (`x = clipMin + u * clipExtent`), and renormalize reconstructed 4-component quaternions (rejecting any candidate that collapses to zero length).
4. **Search Bit Rates Leaves-First Against Object Space:** Cache reference object-space poses (`O = O_parent * T * R * S`). Initialize animated channels to raw float32 bypass, traverse joints leaves-first across `(rotation, translation, scale)`, and test ascending bit widths (e.g., `2, 4, 8, 12, 16` bits). For each trial, transform the six local shell points `±radius` along `X, Y, Z` into object space and accept the smallest bit rate that reduces total stored bytes (including range metadata) while keeping every squared error strictly below `tolerance²`.
5. **Playback Across Segment Boundaries:** Clamp sample time to `[0, (N - 1) / Hz]`, look up the two surrounding global keys independently (handling cross-segment pairs transparently), linearly interpolate translation/scale, shortest-path `slerp` rotation, and forward local poses to your runtime animation blender.

## Performance Budget, Trade-offs & Verification

- **Encoding Complexity & Memory:** For `B` bones and `S` keys per segment, testing 5 bit rates across 3 channels yields up to `15B` candidate scans—at most `15SB²` joint evaluations per segment, each checking 6 shell points. Caching reference `3 × 4` float32 affine matrices for one segment takes `48SB` bytes. Decompression at runtime is `O(B)` with tiny cache-friendly segment reads, making it ideal for mobile and WebGPU/WASM runtimes.
- **Common Pitfalls:**
  - *Clipped extreme poses:* Checking upper endpoints instead of comparing decoded extent against `origMax - paddedMin` can clip peak values during segment normalization.
  - *Segment-boundary pops:* Confusing segment-local key indices with global clip indices creates visible hitches when interpolating across a split.
  - *Subframe interpolation drift:* Key-only error bounds do not automatically guarantee midpoint interpolation error on sparse/fast rotations—add subframe checks for high-velocity combat clips if needed.
- **Verification Checklist:**
  - *Exact Arithmetic Fixture:* Encode a single 30 Hz root bone with identity rotation/scale and `X = 0..8` (`ideal = 4`, `max = 5`): verify `[4, 4, 1]` rebalances to `[5, 4]` (starts `[0, 5]`), segment 0's clip-normalized range `[0, 0.5]` encodes to `min = 0, extent = 128`, 2-bit quantization at `X = 2` decodes to `1024 / 765` (failing `tol = 0.5`), and 4-bit produces exact codes `[0, 4, 7, 11, 15]` (max error `482 / 3825`, passing within `1e-6`).
  - *Boundary & Hierarchy Checks:* Confirm `N = 5` stays single-segment, `N = 7` splits `[4, 3]`, zero extent normalizes cleanly to `0`, an error *equal* to tolerance rejects, and translating only a parent by `1.0` unit yields `1.0` object-space error on a fixed child.

## Source & Licensing

- **Repository:** [nfrechette/acl](https://github.com/nfrechette/acl)
- **License:** MIT — permissive for commercial and indie games; preserve the upstream copyright and license notice.
