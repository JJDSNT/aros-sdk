# hosted x86_64 pair: AROS 37ec9a91d0, GCC 10.5.0

Candidate for `current` (integrated pair); qualification complete 2026-12-13, awaiting the user's approval for promotion. The directory name keeps the `-image` suffix of the earlier convention because its artifacts embed this path; it is not an image-only pair.

- AROS source: `37ec9a91d0019d6b86d0e383377b3b87d8c6763e` (upstream master, 2026-12-12).
- Toolchain: GCC 10.5.0 and binutils 2.32, the upstream default for x86_64, with the tree's crosstools patches; built once by the AROS build that produced `guest/`. Identity and hashes: `pair.json`.
- Reference image and Developer SDK: `guest/` (read-only; test on a copy).
- Entry points: `bin/x86_64-aros-gcc`, `bin/x86_64-aros-g++` (bind `--sysroot` to `guest/Developer`), the other `bin/` tools link to `crosstools/`.

## Why this pair (triggers)

- Kernel fix: hosted XSAVE task state (upstream PR #2659). Without it, AVX state is not preserved across task switches, corrupting vector computation in applications; consumers had been testing it as a kernel overlay.
- Driver fix: AHI ALSA audio (upstream PR #2620), used by voice consumers, also tested as an overlay.
- Integration: one pair that both builds AROS and serves applications, replacing the split between `2026-12-10-gcc10.5` (applications, SDK from `cf305037ad`) and image-only use.

Expected benefits: consumers drop the kernel and AHI overlays; one environment for building AROS and for applications.

## Qualification

| Criterion | Evidence | Result |
|---|---|---|
| AROS build with the pair's toolchain | `qualification/image-qualification.txt` | pass, 2026-12-12 (`make -j8`, rc 0) |
| Image boots | `qualification/boot.log` | pass, Xvfb |
| Applications, C and C++ contracts | `qualification/qualified-pair.json`, `applications-*.txt` (aros-matter `tests/sdk-cxx/check-pair.py`) | pass, 2026-12-13: constructor bounds 264/264, join and destruction, cross-function unwind and RAII |
| Artifact coherence | `qualification/applications.sha256`, `pair.json` | recorded |
| Consumer regressions | `qualification/consumers.txt`, `consumer-*.log` | pass, 2026-12-13, no overrides: aros-inference full matrix (16 steps: build and smoke, STT, TTS, scalar and AVX2 language, admission and KV reuse, text, pt-BR, spoken, stop, live, automatic dialogue, worker control); aros-kitt class, pixel check and demo |

Promotion to `current` needs the user's explicit approval. Absolute paths are embedded: keep this directory in place.

Configure an AROS build with:

    <worktree>/configure --target=linux-x86_64 --with-aros-toolchain=yes \
        --with-aros-toolchain-install=$HOME/aros-sdk/hosted-x86_64/2026-12-12-37ec9a91d0-image/crosstools \
        --disable-crosstools --with-portssources=<sources cache>
