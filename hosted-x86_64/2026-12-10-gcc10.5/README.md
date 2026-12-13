# AROS hosted x86_64, GCC 10.5.0 (legacy)

**Legacy pair, not active.** Replaced as `current` on 2026-12-13 by `2026-12-12-37ec9a91d0-image`. Its binaries are removed under POLICY.md section 5 when no consumer, technical dependency or justified reproduction need remains; this README, the wrappers and `qualification/` stay in git. Do not start new work on it. It was qualified for applications only; it never built AROS.

- Toolchain source base: 79f9976d5b1ae5303d9dc292329456253b0acae1
- Guest image and Developer SDK source: cf305037adbc34dbe47cc1777f2a560eda58232d
- Compiler entry points: bin/x86_64-aros-gcc and bin/x86_64-aros-g++
- Matching SDK: guest/Developer

This installation has an absolute linker prefix. Keep this directory in place.
Configure fresh builds using the entry points under bin. The wrappers bind the
driver to the installed Developer SDK. Copy guest to a separate directory for
normal hosted test runs. Keep the same SDK instance for compilation.

Qualification and checksums are in qualification/. When adopting a new
compiler, runtime, SDK or image, install a new versioned pair and qualify it
before changing the current link. Keep previous pairs for existing builds.
