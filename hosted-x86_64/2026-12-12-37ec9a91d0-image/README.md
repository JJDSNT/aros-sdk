# AROS hosted x86_64, image build, GCC 10.5.0

- AROS source: 37ec9a91d0019d6b86d0e383377b3b87d8c6763e (upstream master, 2026-12-12),
  GCC 10.5.0 with the tree's patch set (includes the LRA loop fix b1b7371686), binutils 2.32.
- Toolchain: `crosstools/` (built once by the image build that produced `guest/`).
- Reference image and Developer SDK: `guest/` (read-only; test on a copy).
- Qualified for: generating linux-x86_64 images and modules (boot in Xvfb passed);
  compiling test programs against `guest/Developer`.
- Selected by `../current-image`. Applications keep using `../current` until this pair
  is qualified for that use too (C++ contracts, see ../../POLICY.md).

Configure a work build with:

    <worktree>/configure --target=linux-x86_64 --with-aros-toolchain=yes \
        --with-aros-toolchain-install=$HOME/aros-sdk/hosted-x86_64/current-image/crosstools \
        --disable-crosstools --with-portssources=<sources cache>

Evidence: qualification/. Absolute paths are embedded: keep this directory in place.
