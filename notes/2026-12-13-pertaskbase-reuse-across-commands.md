# Pending (platform): a retained per-task C runtime base passes to the next Shell command

Status: open, recorded 2026-12-13 by Claude at the owner's request. Independent
initiative: a future upstream fix will be evaluated; it is **not** a dependency
of aros-inference (its ISSUE-0029 is fixed on its own side) nor of Passarela
Express. Pair: `2026-12-12-37ec9a91d0-image` (AROS `37ec9a91d0`).

## Observation

When a library opens posixc/stdc/stdcio (`pertaskbase` libraries) during its
init from a Shell command and keeps them open, the **next commands in the same
Shell** receive the first command's posixc base, after that program has ended
its C runtime. Commands started with `Run` (new process) are not affected.

Evidence ([`evidence/2026-12-13-pertaskbase-reuse/`](evidence/2026-12-13-pertaskbase-reuse/)):
- `pbase.c` prints its C runtime bases through dos.library and the `umask`
  of its posixc base, then marks the base with `umask(0123)`. `pbase-b5.log`:
  after command A used inference.library, commands B1 and B2 find `0123`
  (A's base, same address); a fresh base shows the default `022`.
  `pbase-b6.log`: with the library initialised in a `Run` process, Shell
  commands get fresh bases.
- `holder.c`, `first.c`, `second.c`, `holder-h2..h4.log`: the failure
  (lost stdio, trap in posixc `__strtoll_StdCBase_relwrapper`, hangs) needs
  the two programs to run in the same task.

## Source analysis (pair)

- `rom/dos/runcommand.c`: saves and restores `pr_ReturnAddr` around a command,
  not task storage. The official documentation (exec, Task Storage) states that
  RunCommand() reuses the caller's task storage and that changes stay visible
  after the command, while CreateNewProc() copies the slots.
- genmodule `writestart.c`, `CloseLib` of a `pertaskbase` library: decrements
  `taskopencount` and returns while it is not zero; only at zero is the slot
  rewound to `oldpertaskbase`. A library's open made in the program's task
  keeps the count above zero after the program closes its own.
- genmodule `OpenLib`: accepts the slot's base when `task` and `pr_ReturnAddr`
  match; consecutive Shell commands match both.
- `compiler/crt/posixc/posixc_startup.c`: rebinds `PosixCBase->StdCBase` /
  `StdCIOBase` to the starting program's bases and restores the previous ones
  at program end; its comment already anticipates a task base outliving the
  program when a library retains it. With the base shared by successive
  programs (and the library), those fields can name a stdc base that was
  already closed; posixc reaches stdc through them.
- `compiler/crt/stdc/malloc.c`: the malloc pool is keyed the same way (task
  plus return address) and reference counted.

## Questions not yet explained

- In `pbase-b5.log`, B3 (a Shell command after a `Run` process) got a fresh
  base although the Shell slot should still name A's base.
- In aros-inference's probes, a first command that read a GGUF and then an
  ORT file did not leave later commands failing (ISSUE-0029, boots x6, x8).
- Whether the right platform fix is in RunCommand (save/restore task storage
  per command), in genmodule's program identity for `pertaskbase`, or in
  posixc/stdc (refusing to hand a base whose program ended to a new program).

## References

- aros-inference ISSUE-0029 (branch `e2-model-query`), with the full
  reproduction set and the evaluation of relbase/rellib for that library.
- Historical: Wikibooks "Aros/Developer/BuildSystem" (per-task C runtime
  linked into global libraries made them use freed memory).
