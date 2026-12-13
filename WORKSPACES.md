# Workspace registry

Registry for **the whole machine**: every AROS repository and directory, not only one project. Rules, including how to edit this file without overlapping another agent: [WORKFLOW.md](WORKFLOW.md). Update it **before** creating, switching branches, building, testing or deleting. Owner: `claude`, `codex` or `user`. A directory missing from this list has no known owner: do not use or delete it without asking the user.

Updated: 2026-12-13 (Claude), after the hosted x86_64 promotion.

## Central pairs (read-only once qualified)

| Path | Role | State |
|---|---|---|
| `~/aros-sdk/hosted-x86_64/2026-12-12-37ec9a91d0-image` (`current`) | the one active pair for hosted x86_64: building AROS and applications; `guest/` is the reference image | qualified and promoted 2026-12-13 |

## Base worktrees and builds

| Owner | Target | Worktree | Build | Current branch | Note |
|---|---|---|---|---|---|
| claude | linux-x86_64 | `~/AROS-sdk-37ec9a9` | `~/aros-build-sdk-37ec9a9` | `review/arostcp-rx-recovery` (B3, published as PR #2717; on `upstream/master` `bf15aedc01`); the #2709 and #2712 branches are published | Claude's working base (it produced the active pair); module targets only |

## Temporary worktrees and builds

| Owner | Path | Work | Remove when |
|---|---|---|---|
| claude | `~/AROS-b32` | branch of #2451 (`review/arostcp-timers-test`, open here) | #2451 is merged or closed; also kept by the disk audit |
| codex | `~/AROS-*-codex`, `~/aros-build-*-codex` (and the `*-cache-*` links) | mDNS/DNS-SD, UDP6 | Codex or the user decides |
| claude | `~/aros-inference-passarela-claude`, `~/aros-sapience-passarela-claude` | documentation-only worktrees on branch `passarela-rename` (from `main`): references to ModelHub renamed to Passarela | the branches are merged or dropped by the user |

## Host resources in use

| Resource | Owner | Since | For |
|---|---|---|---|
| PulseAudio RDPSink / RDPSource (WSLg audio), and the temporary null sinks `aros_virtual_mic` (full-duplex route check) and `aros_test_sink` (voice regressions off the RDP route) | claude | 2026-12-13 | aros-inference hosted voice checks and owner mic sessions (steps B–D, hands-free and full duplex) |

## Not yet classified

The other `~/AROS-*`, `~/aros-build-*` and old prefixes will be classified by the audit in `/home/jaime/aros-matter/AI_context/research/2026-12-12-disk-audit-lean-workflow.md`. Until then, do not use or delete them.
