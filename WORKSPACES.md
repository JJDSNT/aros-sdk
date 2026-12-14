# Workspace registry

Registry for **the whole machine**: every AROS repository and directory, not only one project. Rules, including how to edit this file without overlapping another agent: [WORKFLOW.md](WORKFLOW.md). Update it **before** creating, switching branches, building, testing or deleting. Owner: `claude`, `codex` or `user`. A directory missing from this list has no known owner: do not use or delete it without asking the user.

Updated: 2026-12-13 (Claude), aros-agents SE1 A4.2 worktree and build.

## Central pairs (read-only once qualified)

| Path | Role | State |
|---|---|---|
| `~/aros-sdk/hosted-x86_64/2026-12-12-37ec9a91d0-image` (`current`) | the one active pair for hosted x86_64: building AROS and applications; `guest/` is the reference image | qualified and promoted 2026-12-13 |

## Base worktrees and builds

| Owner | Target | Worktree | Build | Current branch | Note |
|---|---|---|---|---|---|
| claude | linux-x86_64 | `~/AROS-sdk-37ec9a9` | `~/aros-build-sdk-37ec9a9` | detached at `upstream/master` `ac8f8469ba`; published: #2665 `ahi-alsa-volume-query` (`c4dd3a4afc`), #1848 `exec-mungwall-alignment` (`0ccc817328`), #2732 `review/netmidid-find` (`11fab5638f`), #2717 `review/arostcp-rx-recovery` (`43d3df28d0`), #2731 `review/arostcp-reass-bound` (`725b87b1a4`), #2709 `dd4396e386`; old #2717 tip kept locally as `review/arostcp-rx-recovery-v1` | Claude's working base (it produced the active pair); module targets only |
| claude | (task worktree, no build of its own) | `~/AROS-b90` | - | `review/intuition-monitor-pointer` (#2437, `2869646a0c`: Kal's 2026-12-13 review, release after MonitorListSem, rebased on `ac8f8469ba`, 50.30; built and tested in `~/aros-build-sdk-37ec9a9`) | Claude's per the user (2026-12-13); was unregistered |

## Temporary worktrees and builds

| Owner | Path | Work | Remove when |
|---|---|---|---|
| claude | `~/AROS-b32` | branch of #2451 (`review/arostcp-timers-test`, open here) | #2451 is merged or closed; also kept by the disk audit |
| codex | `~/AROS-*-codex`, `~/aros-build-*-codex` (and the `*-cache-*` links) | mDNS/DNS-SD, UDP6 | Codex or the user decides |
| claude | `~/aros-inference-e2-claude` (own `.inference-build/`, downloads hard-linked from `~/aros-inference`) | Passarela Express E2: model query in inference.library, branch `e2-model-query` from `main`; then branch `issue-0029-crt-context` (from `e2-model-query`): inference.library's own C runtime context (ISSUE-0029) | the branch is merged or dropped by the user |
| claude | `~/aros-inference-storage-claude` (no build of its own; checks use the storage-free overlay guests) | ISSUE-0030: test guests as overlays of the shared read-only image and models, removal of superseded work directories, free-space checks (POLICY section 6); branch `issue-0030-test-storage` from `origin/main` | the branch is merged or dropped by the user |
| claude | `~/aros-agents-se1-claude` (git worktree of `~/aros-agents`, branch `se1-a42` from `main`), `~/aros-build-agents-se1-claude` (agents.library v2, v3 and v4 with the D1/D2/D3/D4 clients, the SE1 session clients and the R1 and A4.4 fault clients, built with the `current` hosted x86_64 pair `2026-12-12-37ec9a91d0-image`; `genmodule` read from `~/aros-build-sdk-37ec9a9`, read-only; overlay test guests over the pair `guest/`, logs and upper layers only) | aros-agents ISSUE-0001 SE1 A4.4 (D3 storage, retention and multiple cognitive contexts): native hosted x86_64 qualification; inference.library v4 builds and models bound read-only from `~/aros-agents/.d3-work` and `~/aros-inference/.e4-work`; pinned aros-mcp D4 binaries bound read-only; tap only inside a private network namespace, no host TAP or fixed port | SE1 A4.4 is accepted or dropped by the user |
| claude | `~/aros-inference-passarela-claude`, `~/aros-sapience-passarela-claude` | documentation-only worktrees on branch `passarela-rename` (from `main`): references to ModelHub renamed to Passarela | the branches are merged or dropped by the user |

## Host resources in use

| Resource | Owner | Since | For |
|---|---|---|---|
| PulseAudio RDPSink / RDPSource (WSLg audio), and the temporary null sinks `aros_virtual_mic` (full-duplex route check) and `aros_test_sink` (voice regressions off the RDP route) | claude | 2026-12-13 | aros-inference hosted voice checks and owner mic sessions (steps B–D, hands-free and full duplex) |

## Not yet classified

The other `~/AROS-*`, `~/aros-build-*` and old prefixes will be classified by the audit in `/home/jaime/aros-matter/AI_context/research/2026-12-12-disk-audit-lean-workflow.md`. Until then, do not use or delete them.
