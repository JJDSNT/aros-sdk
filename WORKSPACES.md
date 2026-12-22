# Workspace registry

Registry for **the whole machine**: every AROS repository and directory, not only one project. Rules, including how to edit this file without overlapping another agent: [WORKFLOW.md](WORKFLOW.md). Update it **before** creating, switching branches, building, testing or deleting. Owner: `claude`, `codex` or `user`. A directory missing from this list has no known owner: do not use or delete it without asking the user.

Updated: 2026-12-22 (Claude), hosted x86_64 pair promoted. Other workspace rows date from 2026-12-15; the machine's local copy is newer.

## Central pairs (read-only once qualified)

| Path | Role | State |
|---|---|---|
| `~/aros-sdk/hosted-x86_64/2026-12-22-d02e9b6ff6-gcc10.5` (`current`) | the one active pair for hosted x86_64: building AROS and applications; `guest/` is the reference image | qualified 2026-12-22, promoted 2026-12-22 with the user's approval |
| `~/aros-sdk/hosted-x86_64/2026-12-12-37ec9a91d0-image` | earlier pair | kept until the active consumers are verified on `current` |

**Notice to consumers, 2026-12-22 (all agents).** `hosted-x86_64/current` now points to `2026-12-22-d02e9b6ff6-gcc10.5`. Work in progress may finish on `2026-12-12-37ec9a91d0-image` by its versioned path; new builds and qualifications use `current`. To migrate, reconfigure with the original options, clear caches that are not keyed on the pair, relink, and rerun your checks. Inference voice, AVX2 and smoke-all have not been run on the new pair yet.

## Base worktrees and builds

| Owner | Target | Worktree | Build | Current branch | Note |
|---|---|---|---|---|---|
| claude | linux-x86_64 | `~/AROS-sdk-37ec9a9` | `~/aros-build-sdk-37ec9a9` | detached at `upstream/master` `ac8f8469ba`; published: #2665 `ahi-alsa-volume-query` (`c4dd3a4afc`), #1848 `exec-mungwall-alignment` (`0ccc817328`), #2732 `review/netmidid-find` (`11fab5638f`), #2717 `review/arostcp-rx-recovery` (`43d3df28d0`), #2731 `review/arostcp-reass-bound` (`725b87b1a4`), #2709 `dd4396e386`; old #2717 tip kept locally as `review/arostcp-rx-recovery-v1` | Claude's working base (it produced the active pair); module targets only |
| claude | (task worktree, no build of its own) | `~/AROS-b90` | - | `review/intuition-monitor-pointer` (#2437, `2869646a0c`: Kal's 2026-12-13 review, release after MonitorListSem, rebased on `ac8f8469ba`, 50.30; built and tested in `~/aros-build-sdk-37ec9a9`) | Claude's per the user (2026-12-13); was unregistered |

| codex | linux-x86_64 | ~/AROS-base-linux-x86_64-codex | ~/aros-build-base-linux-x86_64-codex | codex/hosted-overlay-open | BUG-0002 platform validation from active pair revision 37ec9a91d0 |

## Temporary worktrees and builds

| Owner | Path | Work | Remove when |
|---|---|---|---|
| claude | `~/AROS-b32` | branch of #2451 (`review/arostcp-timers-test`, open here) | #2451 is merged or closed; also kept by the disk audit |
| codex | `~/AROS-*-codex`, `~/aros-build-*-codex` (and the `*-cache-*` links) | mDNS/DNS-SD, UDP6 | Codex or the user decides |
| claude | `~/aros-inference-e2-claude` (own `.inference-build/`, downloads hard-linked from `~/aros-inference`) | Passarela Express E2: model query in inference.library, branch `e2-model-query` from `main`; then branch `issue-0029-crt-context` (from `e2-model-query`): inference.library's own C runtime context (ISSUE-0029) | the branch is merged or dropped by the user |
| claude | `~/aros-inference-storage-claude` (no build of its own; checks use the storage-free overlay guests) | ISSUE-0030: test guests as overlays of the shared read-only image and models, removal of superseded work directories, free-space checks (POLICY section 6); branch `issue-0030-test-storage` from `origin/main` | the branch is merged or dropped by the user |
| claude | `~/aros-websockets-w0-claude` (worktree of `~/aros-websockets`; upstream sources and builds in its ignored `.work/`, hosted-x86_64 `current` pair) | aros-websockets W0/W1 (ISSUE-0001): libwebsockets port; W0 accepted (hosted x86_64, m68k pending); **W1 in progress** (authorized 2026-12-15) on branch `w1-static-sdk` from `main`, merged step by step; next task branches and will branch from `main` here; guests are overlays in `.work/runs/` | the port work is handed over or dropped by the user |
| claude | `~/aros-inference-passarela-claude`, `~/aros-sapience-passarela-claude` | documentation-only worktrees on branch `passarela-rename` (from `main`): references to ModelHub renamed to Passarela | the branches are merged or dropped by the user |
| claude | `~/AROS-sdk-d02e9b6-claude` (clean worktree, detached at `upstream/master` `d02e9b6ff6`), build `~/aros-build-sdk-d02e9b6-claude` | produced the current hosted x86_64 pair; keep clean | Claude's base moves here (WORKFLOW) or the user drops it |
| codex | /home/jaime/aros-modelhub/.express-work/passarela (build in .passarela-build/) | Passarela Express II E4–E7, follows Passarela main; temporary codex/e7-resident-qualification branch preserves the unqualified test checkpoint; hosted x86_64 current pair | when Express II qualification is finished |

| codex | /home/jaime/aros-modelhub/.express-work/inference (build in .inference-build/) | Express II E5–E7 contract synchronization and native integration; branch codex/passarela-express-ii from b381995; hosted x86_64 current pair | when the convergence work is merged or dropped |

## Host resources in use

| Resource | Owner | Since | For |
|---|---|---|---|
| PulseAudio RDPSink / RDPSource (WSLg audio), and the temporary null sinks `aros_virtual_mic` (full-duplex route check) and `aros_test_sink` (voice regressions off the RDP route) | claude | 2026-12-13 | aros-inference hosted voice checks and owner mic sessions (steps B–D, hands-free and full duplex) |

## Not yet classified

The other `~/AROS-*`, `~/aros-build-*` and old prefixes will be classified by the audit in `/home/jaime/aros-matter/AI_context/research/2026-12-12-disk-audit-lean-workflow.md`. Until then, do not use or delete them.
