# Toolchain survey, 2026-12-13

Source findings from the AROS tree (`~/AROS`, `upstream/master` at `7cb8a16db5`, fetched 2026-12-13) and from the installed pairs. Nothing here was built or qualified.

## Versions in use

| | Host | Pair `2026-12-10-gcc10.5` | Candidate `2026-12-12-37ec9a91d0-image` |
|---|---|---|---|
| GCC | 13.3.0 (Ubuntu 24.04) | 10.5.0 (`x86_64-aros`) | 10.5.0 (`x86_64-aros`) |
| binutils | 2.42 | 2.32 | 2.32 |
| AROS revision | — | toolchain `79f9976d5b`, SDK and image `cf305037ad` | `37ec9a91d0` for toolchain, SDK and image |
| AROS patches | — | `gcc-10.5.0-aros.diff` `bf28b86c…`, `binutils-2.32-aros.diff` `6f4896dc…` | identical files |
| GMP / MPFR / MPC / ISL | — | — | 6.3.0 / 4.2.2 / 1.4.1 / 0.27 |
| C++ runtime | — | libstdc++ and libgcc from GCC 10.5.0 (static) | same |
| C runtime, libm | — | AROS `stdc`/`posixc`/`libm` from `cf305037ad` | same libraries from `37ec9a91d0` |

The host compiler builds only host tools (genmodule, collect-aros in cross mode, the AROS hosted bootstrap); it does not produce AROS code.

## Where GCC 10.5 comes from

The current upstream default for x86_64. AROS stores defaults in `config/gcc_def` (6.5.0, the generic default), `config/binutils_def` (2.32), and per-CPU overrides in `arch/<cpu>-all/gcc_def`. `arch/x86_64-all/gcc_def` is `10.5.0` (overrides allowed since `925a29576b`, 2025-10; versions aligned in `777debf3f8`, 2026-08). So GCC 10.5 is neither a choice of ours nor specific to the earlier pair: both pairs used what upstream configures for the target. Other CPUs differ: `riscv-all` and `riscv64-all` default to GCC 16.2.0 with binutils 2.47, and `aarch64-all` to binutils 2.40.

## Alternatives upstream already carries

`tools/crosstools/gnu/` has AROS patches for GCC 6.5, 8.3, 9.5, 10.5, 11.2, 12.2, 13.5, 15.2 and 16.2, and for binutils 2.32, 2.35, 2.38, 2.40, 2.45 and 2.47. `config/gcc_exp` names 16.2.0 and `config/binutils_exp` 2.40 as the experimental versions; configure accepts `--with-gcc-version` and `--with-binutils-version`. Recent upstream activity is on the newer lines: the GCC 13 patch moved to 13.5.0 (`52bab89955`, 2026-09), GCC 16.2 build and miscompile fixes for aarch64 and riscv (`b344b66a0f`, `7a03905e7a`), and a libstdc++ `std::filesystem` fix for AROS volume names (`b8226000e3`, 2026-12-04).

Since `37ec9a91d0`, upstream changed nothing in crosstools, the C runtime or the x86_64 code; the relevant commits are hosted display fullscreen options. That is not a trigger for a new pair.

## Assessment of a modernization (separate from the current qualification)

**Benefits.** GCC 10 is out of upstream GCC maintenance (10.5, 2023, was the last release), as is binutils 2.32 (2019). A maintained line (15.x or 16.x) brings complete C++20, most of C++23, better vectorization and diagnostics, and current fixes. Consumers that port modern C++ code (ONNX Runtime, llama.cpp, whisper-type engines) currently need workarounds for GCC 10's partial C++20 support.

**Dependencies.** For x86_64, upstream's own builds still use 10.5, so a newer compiler is a path upstream supports (patches exist and are maintained) but does not exercise as its default. The whole tree, including its C runtime and the SDK in `guest/`, would be built with the new compiler; applications link libstdc++ and libgcc statically, so there is no shared C++ runtime to keep compatible across pairs, but objects and static libraries built by consumers with GCC 10 must be rebuilt.

**Risks.** Code generation differences in the kernel and libraries (the riscv 16.2 miscompile shows such fixes are still landing); stricter warnings breaking `-Werror` builds in the tree or in consumers; the earlier C++ contract failures (constructor bounds, unwind) are exactly the class of defect a new compiler and runtime can reintroduce.

**Qualification effort.** A full candidate pair: one toolchain and AROS build (hours), boot, the C and C++ contracts, the AROS hosted test suite where available, and consumer regressions, for example the inference matrix (which rebuilds ONNX Runtime and llama.cpp, about an hour). Any failure needs triage between upstream defect, AROS patch and consumer code.

**Decision (user, 2026-12-13).** Keep the toolchain that upstream HEAD configures by default for the target, currently GCC 10.5.0 and binutils 2.32 for x86_64. The environment moves to a newer GCC when upstream changes that default. The assessment above stays as reference for that moment, or for a concrete need that would justify a separate candidate.

## Future initiative: toolchain modernization (registered 2026-12-13, not started)

Independent of any pair qualification in progress; it adds no variable to one. When it is taken up:

1. Find out why x86_64 stays on GCC 10.5 upstream: the history of `arch/x86_64-all/gcc_def` (`925a29576b`, `777debf3f8`), related issues, PRs and mailing-list threads, and the maintainers' view; whether known x86_64 or hosted problems with newer GCC exist.
2. Start from the newest versions upstream already patches: GCC 16.2.0 and binutils 2.47 (then 2.45 or 15.2 as fallbacks). Build in a scratch build, outside the central pairs; the hosted image must boot and pass the C and C++ contracts.
3. Report the findings and the assessment above (benefits, dependencies, risks, effort) to the user, and propose upstream discussion of the x86_64 default if the results justify it.
4. Only with the user's approval, prepare a separate candidate pair under the policy.
