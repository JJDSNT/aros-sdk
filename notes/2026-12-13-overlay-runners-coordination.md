# Coordination: two overlay guest runners (aros-inference ISSUE-0030, aros-agents SE1)

Status: open, recorded 2026-12-13 by Claude (aros-agents SE1 session) at the
owner's request. **No consolidation is started and neither implementation is
removed** until requirements and differences are reviewed (owner decision).
Long-term direction under evaluation: one generic overlay implementation kept
in aros-sdk, with project wrappers where needed.

## The two implementations

| | aros-inference `tests/guest.py` | aros-agents `scripts/run-native.py` |
|---|---|---|
| Where | branch `issue-0030-test-storage` (`a0983c6`), not merged; ISSUE-0030 | `main` (`d288f2c`), SE1 A4.2 |
| Shape | library used by about 80 call sites (`make`, `place`, `finish`, `prune`) | single command: compose, boot, judge, keep |
| Namespace | `unshare --user --map-current-user --keep-caps --mount --propagation private`, re-exec; probes first | same flags, re-exec; no probe |
| Mount | `mount(2)` overlay, `userxattr`; **remount** after each `place()` | `mount(2)` overlay, `userxattr`; one mount, inputs fixed before it |
| Inputs layer | **hard links** to stages, models and fixtures | **copies** of agents.library, clients and startup sequence (about 400 KB) |
| Fallback | full copy when overlay is unavailable, logged; `INFERENCE_GUEST_COPY=1` forces it | none: the run fails |
| Kept | logs, `guest-upper/`, `guest-layers.json`, optional full guest with expiry | logs, `upper/`, `guest-layers.json` |
| Housekeeping | prunes expired full guests and layers of dead runs; free-space floors in process | none; `tools/disk-check.sh` run before by the caller |
| Boot and verdict | elsewhere (`tests/hosted.py`) | built in: AROSBootstrap, crash regex, timeout, marker |
| Project specifics | `INFERENCE_*` variables, model store, `AROS_TEST_KERNEL` | agents.library check, startup sequence |

Common core: namespace entry by re-exec, `mount(2)` with `userxattr`,
per-run upper layer, manifest of lower layers with SHA-256.

## Points against POLICY section 6 to review (not judged here)

- 6.2 "Never hard-link shared files into a guest": `guest.py` hard-links into
  the *inputs lower layer*, not into the writable view; overlay copy-up
  should protect the inode. Whether that satisfies 6.2 needs the policy
  owner's reading.
- 6.2 "built stages … are never copied per run": `run-native.py` copies its
  small stage files into the inputs layer each run.
- 6.2 fallback to a full copy, logged: `run-native.py` has none.

## Questions for the ISSUE-0030 owner

1. Is `guest.py` meant to stay an aros-inference harness, or was it written
   as a candidate for a shared aros-sdk tool?
2. Status: the hosted regression on layered guests was pending (blocked by
   free space on the Windows volume). Has it run?
3. Is the remount-per-`place()` design required by aros-inference callers,
   or could inputs be fixed before the single mount?
4. Which of its parts are generic (namespace, mount, manifest, expiry,
   pruning, floors) and which are project wrappers?

Answers belong in this note (or in ISSUE-0030 with a link here). The aros-agents
side is tracked in aros-agents `AI_context/issues/ISSUE-0001.md`.
