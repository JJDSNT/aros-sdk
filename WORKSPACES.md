# Workspace registry

Registry for **the whole machine**: every AROS repository and directory, not only one project. Rules, including how to edit this file without overlapping another agent: [WORKFLOW.md](WORKFLOW.md). Update it **before** creating, switching branches, building, testing or deleting. Owner: `claude`, `codex` or `user`. A directory missing from this list has no known owner: do not use or delete it without asking the user.

Updated: 2026-12-13 (Claude), after the hosted x86_64 promotion.

## Central pairs (read-only once qualified)

| Path | Role | State |
|---|---|---|
| `~/aros-sdk/hosted-x86_64/2026-12-12-37ec9a91d0-image` (`current`) | the one active pair for hosted x86_64: building AROS and applications; `guest/` is the reference image | qualified and promoted 2026-12-13 |
| `~/aros-sdk/hosted-x86_64/2026-12-10-gcc10.5` | legacy | no new work. Active consumers verified on the new pair (aros-inference full matrix, aros-kitt); no build is configured against it; removal of its binaries proposed to the user (2026-12-13) |

## Base worktrees and builds

| Owner | Target | Worktree | Build | Current branch | Note |
|---|---|---|---|---|---|
| claude | linux-x86_64 | `~/AROS-sdk-37ec9a9` | `~/aros-build-sdk-37ec9a9` | `review/arostcp-rx-recovery` (B3, published as PR #2717; on `upstream/master` `bf15aedc01`); the #2709 and #2712 branches are published | Claude's working base (it produced the active pair); module targets only |

## Temporary worktrees and builds

| Owner | Path | Work | Remove when |
|---|---|---|---|
| claude | `~/AROS-b32` | branch of #2451 (`review/arostcp-timers-test`, open here) | #2451 is merged or closed; also kept by the disk audit |
| codex | `~/AROS-*-codex`, `~/aros-build-*-codex` (and the `*-cache-*` links) | mDNS/DNS-SD, UDP6 | Codex or the user decides |

## Notices

- **2026-12-13: hosted x86_64 `current` changed** from `2026-12-10-gcc10.5` to `2026-12-12-37ec9a91d0-image` (AROS `37ec9a91d0`, same GCC 10.5.0 and binutils 2.32, new SDK and runtimes). `current-image` was removed; use `current`. Consumers: reconfigure builds and clear caches that are not keyed on the pair's identity; the kernel XSAVE (#2659) and AHI ALSA (#2620) overlays are no longer needed. The previous pair is legacy and will be removed when no need remains (POLICY.md section 5).

## Host resources in use

| Resource | Owner | Since | For |
|---|---|---|---|

## Not yet classified

The other `~/AROS-*`, `~/aros-build-*` and old prefixes will be classified by the audit in `/home/jaime/aros-matter/AI_context/research/2026-12-12-disk-audit-lean-workflow.md`. Until then, do not use or delete them.

## Removed (2026-12-12, disk audit, group G1: PR merged)

Removed worktrees (their branches remain in `~/AROS`): AROS-b46, -b79, -b80, -b81, -build, -pr2218, -pr2258, -b29, -reopen, -tw13, -dnsans, -net, -ipv6, aros-xstate. Removed builds: aros-build-b46-*, -b79-*, -b80-m68k, -b81-hosted, -nomesa-hosted, -b30*, -pr2218-hosted, -pr2258-hosted, -ipv6-m68k-claude, aros-xstate-build. Of `aros-build-ipv6-hosted` and `aros-build-ipv6-hosted-claude` only `bin/Sources` remains, a link to `~/aros-sdk/ports-sources`, because other configurations still refer to that path.
