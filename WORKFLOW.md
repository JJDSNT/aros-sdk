# Agent workflow (Claude and Codex)

Applies to every agent (Claude, Codex) and to **all AROS work on the machine**: the AROS tree and its worktrees (`~/AROS*`), builds (`~/aros-build-*`), the central pairs (`~/aros-sdk`), hosted images and the AROS-related repositories (aros-matter, aros-midihub, aros-mcp, aros-websockets, aros-inference, aros-agents, aros-kitt, aros-pestinha, aros-bluzing and the others). The agents' global instructions (`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`) and each repository's `AGENTS.md` point here instead of copying these rules. Goals: never redo large builds without need, and never let one agent's work contaminate another's. The environment itself follows the [policy](POLICY.md).

## Workspace registry

`WORKSPACES.md` lists each worktree, build, image and shared host resource of this installation, with its owner and use. **Read and update it before creating, switching branches, building, testing or deleting.** A directory that is not in the registry has no known owner: do not use or delete it; ask the user.

It is local state: git ignores it and it is never committed or published. `tools/init-workspaces.sh` creates it from [WORKSPACES.example.md](WORKSPACES.example.md) and never changes an existing one.

All agents edit the same file, so registry edits must not overlap. Edit only under the lock, in one step, from the file's content at that moment. The previous version stays in `WORKSPACES.md.bak`:

```
flock ~/aros-sdk/.git/workspaces.lock sh -c 'cd ~/aros-sdk &&
    cp -p WORKSPACES.md WORKSPACES.md.bak && <edit WORKSPACES.md>'
```

## Coexistence rules

1. **Each agent works only in its own directories.** Never switch branches in another agent's worktree or run `make` in its build. Make reuses a newer `.o` and skips your source, so two pieces of work mix without warning, as on 2026-10-30, when a Codex `.o` entered a Claude validation.
2. **Qualified pairs in `~/aros-sdk/<target>/<pair>` are read-only for everyone.** A new pair gets a new versioned directory, which only the agent preparing it changes until it is qualified. `current` changes only by approved promotion, with evidence in this repository.
3. **The reference image (`<pair>/guest/`) is read-only too.** Booting writes to the image's disk, so always test through an overlay in a working directory of your own ([Storage](#storage-policy-section-6)).
4. **Worktrees share the `.git` of `~/AROS`.** Do not delete another agent's branches, worktrees or refs, and do not run `git worktree prune` or `git gc --prune` without checking the registry. Branch names are free, because they appear upstream; the registry records each branch's owner.
5. **Host resources are exclusive while in use.** This covers the TAPs `aros0`/`aros1`, fixed ports and an Xvfb on a fixed display. Mark the resource in the registry before using it and release it when done. `xvfb-run -a` picks a free display and needs no entry.
6. **New directories carry the agent suffix:** `~/AROS-<name>-claude`, `~/aros-build-<name>-codex` and so on. Older directories without a suffix are owned as the registry says.

## Build recipe (per agent and target)

- **One active pair per target**, `current`, used both to build AROS and for applications. Resolve it once when configuring: builds record the versioned path, not the link. When you start or resume work, use the `current` in force ([policy](POLICY.md#adoption-by-the-initiatives)). Work in the AROS tree starts from a clean build with the new pair.
- **At most one base worktree and one base build per agent and target**, only while the agent has work in the AROS tree for that target. Configure the build with the pair:

  ```
  pair=$(realpath ~/aros-sdk/<target>/current)
  <worktree>/configure --target=<target> --with-aros-toolchain=yes \
      --with-aros-toolchain-install=$pair/crosstools --disable-crosstools \
      --with-portssources=<sources cache>
  ```

  A working build never rebuilds the toolchain.
- **Each piece of work enters the base worktree as a branch** (`git switch <branch>`). Build only the changed module's targets (`make kernel-bluetooth`, `make workbench-devs-AHI-...`, the test's target). Make is incremental and rebuilds only what differs from the previous branch.
- **A branch based on an old master:** to test it, apply its commits onto the current base in a temporary branch. Publish only the new commits, without rebasing, unless there is a conflict.
- **Testing:** use an overlay on `guest/` with the module's binaries on top. Do not generate a new image per PR.
- **When done:** return the base worktree to master. Updating master is `git pull` plus `make`. If upstream changed system structures or the ABI, remove the old AROS objects first: an incremental build mixes incompatible ones.
- **A separate worktree and build are justified only** for simultaneous work on the same target by the same agent. Register them, and delete them when the work is merged.

## Reusing an already-built pair on remote hosts

Follow [DISTRIBUTION.md](DISTRIBUTION.md) and [policy section 8](POLICY.md#8-distribution-of-already-built-qualified-pairs). Resolve/pin the exact approved pair and release manifest before starting a job. Restore verified assets (optionally using an exact-key local cache), preserve the required installation path, and validate the compiler/SDK/guest combination. Make the reference read-only, and use a registered isolated worktree and build plus a separate writable run layer. A cache miss must lead to the durable release asset, not an automatic full SDK/toolchain rebuild. Missing or incompatible assets are reported; rebuilding or promoting a new pair remains a separate decision under the existing policy. Use the documented `tools/pack-sdk.sh`, `tools/verify-sdk.sh`, `tools/publish-sdk.sh` (dry run or explicit draft), and `tools/restore-sdk.sh` commands. The manual restore-and-link CI job is read-only; compile/link smoke checks are not hosted execution. No remote binary is publicly released or treated as qualified until the distribution gates have been met.

## Storage (policy section 6)

- Run `~/aros-sdk/tools/disk-check.sh <project build dir>` before every build and test run, and stop if it fails.
- Test guests are overlays: the pair's `guest/`, the stage and the models are read-only lower layers; the run writes only to its own upper layer. Never `cp -a` a guest or a model per run.
- A run keeps its logs, its upper layer and a manifest of its lower layers. The composed view goes away when the run ends. Keep a full guest only with `--keep-guest`, for 7 days.
- Anything a `clean` target removes can be regenerated, but delete a build only when it is obsolete or no longer brings a concrete incremental benefit ([policy](POLICY.md#6-storage), rule 1). Before deleting, also check that nothing is uncommitted or unpushed in the repositories involved.
- To find what grew, use sizes or `find -cmin`, not `-mmin`: copies keep the source's mtime.

## Persistent workspace and recovery

- Never use `/tmp`, `/var/tmp` or other volatile directories as the sole storage for source changes, patches, test scripts, diagnostic logs, qualification evidence or artifacts needed to resume work. Temporary directories are fine for disposable, reproducible intermediates.
- Keep recoverable work in agent-owned, registered persistent workspaces. Store evidence and non-regenerable files outside directories removed by clean targets, following [POLICY.md](POLICY.md#6-storage).
- Commit and push meaningful checkpoints to the appropriate initiative repository branches regularly, especially before quota exhaustion, session interruption or environment restart. Preserve experimental work separately from qualified mainline changes. An AROS fork ref is not a substitute for a recoverable project checkpoint.
- Record the current state, successful and failed experiments, reproduction commands, relevant revisions, outstanding tasks and the next step in the project's operational tracker. Recovery must not depend on conversation history or temporary files.
- Keep large generated artifacts and useful build caches in persistent local storage within the storage budget; record their paths, identities and rebuild recipes rather than committing binaries unnecessarily.

## Initiative source of truth and AROS fork lifecycle

Follow [POLICY.md section 10](POLICY.md#10-initiative-repositories-are-self-contained-the-aros-fork-is-disposable).
The ability to reconstruct a contribution without the AROS fork is mandatory.

1. **At the origin:** locate the responsible initiative and its existing
   tracker, patches/source and generation conventions. Record the official
   upstream base, dependencies, purpose, test and acceptance criteria.
   Commit and publish recoverable source/checkpoints to that initiative's
   authorized repository/branches; do not use a fork branch as project storage.
2. **At integration:** derive the AROS work branch by applying the initiative's
   versioned patch series or reproducible generation procedure to the specified
   upstream base. Register and use the agent-owned worktree and qualify with
   the approved SDK. Preserve test evidence in the initiative.
3. **Before submitting or updating a PR:** compare the contribution with
   its originating repository. Any correction or review change first becomes
   durable there (including tests and docs), and is then propagated to the
   AROS branch. Verify the resulting changes are equivalent to the intended
   source and run the appropriate checks. Ask separately for upstream
   submission authorization. Do not silently rewrite active PR branches.
4. **Recovery gate:** from a clean official upstream checkout and a clone of
   the initiative, reconstruct the change without requiring `JJDSNT/AROS`
   refs, using pinned dependencies and recorded commands. Verify the patch
   applies, compare the resulting changed files, and run relevant qualification.
   Record any limitation that prevents completing this gate. No new full SDK
   build is implied; reuse the qualified pair and registered isolated resources.
5. **On resuming older work:** inspect relevant local and remote AROS branches
   for unique code or review changes; recover them to the origin before
   advancing or cleaning up. Don't assume that a published fork commit is
   backed up in the initiative.
6. **On closure:** retain the contribution and evidence at its origin, and
   record upstream acceptance or remaining differences. Once no longer
   needed and safe to remove, clean up integration branches/worktrees under
   the existing registry rules. Preserve active PR refs and do not delete
   the fork itself without explicit authorization.

**Motivating counterexample (owner's audit, 2026-12-24):** the text.datatype
contribution (`TDTM_GETMARKED`, branch `text-marked-text`, PR 2900) originated
from aros-markdown_datatype, but the contribution code existed only in the
AROS fork, not in the initiative repository. This is precisely the failure
mode that section 10 prohibits; the existence of a fork branch and an open
PR did not make the initiative self-contained.

The required remediation is to recover and version the complete contribution
at its origin in aros-markdown_datatype, including its tests, documentation
and reconstruction instructions, and then derive the AROS integration branch
from that source. Verify recovery from official upstream without the fork.
This example records the audit finding and the required future workflow; it
does not claim the remediation has been performed. Preserve the active PR
and obtain separate authorization before updating it.

## Before rebase, commit or push: check where you are

Every git operation that rewrites history or publishes (`rebase`, `commit`, `commit --amend`, `reset`, `push`) runs only after confirming three things. If an earlier step failed, the steps that depend on it do not run.

1. **The worktree** is yours and the right one for the work: `git rev-parse --show-toplevel`.
2. **The branch** is the expected one: `git branch --show-current` (empty means a detached HEAD).
3. **The switch succeeded.** `git switch` (or `checkout`) must have finished successfully; it fails, for example, when the branch is open in another worktree. Afterwards the branch and commit (`git rev-parse HEAD`) must be the expected ones.

Chain the steps with `&&`, never with `;` or a line break, so that a failure stops the rest. In a script, use `set -e` and check the branch before acting:

```
cd <worktree> && git switch <branch> &&
  [ "$(git branch --show-current)" = <branch> ] &&
  git rebase <base>
```

A branch open in another worktree is worked on in that worktree, if it is yours, or in a detached checkout of its commit. Never force the switch.

**Why (2026-12-12):** a `git switch` failed because the branch was open in another worktree, and the following `git rebase`, separated by `;`, rebased another PR's branch. Only the local copy was affected, and it was restored.

## Public interface documentation

For new or changed public interfaces and retrospective documentation audits,
follow [AUTODOCS.md](AUTODOCS.md). Verify the generated documentation against
the actual public contract, rather than counting source comments. Use the
project's existing tracker for gaps; no upstream changes are implied.

## Before opening or updating an upstream AROS PR

Upstream gates PRs on Codacy (cppcheck and flawfinder). Run the check in the branch's worktree, against the PR base, before **every** push:

```
cd <worktree> && bash ~/aros-sdk/tools/precodacy.sh <base> HEAD
```

- **Empty output means clean.** Read the output directly: filtered through `grep`, the rtk hook has already swallowed the finding lines.
- **The right tree.** The script analyses the git repository of the current directory (or `AROS_SRC`), never another tree. An analysis that takes minutes means a wrong base, that is, a huge diff.
- **Tools:** cppcheck 2.22, built in `~/tools-src/cppcheck-2.22.0` (Ubuntu's 2.13 misses findings that Codacy reports), and flawfinder (`apt install flawfinder`).
- **What Codacy rejects:** unbounded `strcpy`/`strncpy`/`strlen` (use `snprintf(dst, size, "%.*s", n, src)` and `strnlen()`) and constant conditions.
- **Self-test after changing the script:** run it on a commit Codacy already rejected and confirm it reports the same findings.

## When something does not exist yet

Follow the order. Each step starts only after the previous one exists and is recorded in the registry. If there is no registry, run `tools/init-workspaces.sh` first.

### 1. A target has no qualified pair, or a new pair is due

1. Decide that a pair is due (policy, section 2) and choose the revision: the head of `upstream/master` after a `git fetch`, unless a specific revision is justified. Create a clean worktree at that revision, initialize submodules (`git submodule update --init --recursive`) and register it. If the revision changes before the promotion, update this worktree and continue ([policy](POLICY.md#5-promotion-and-housekeeping)).
2. Create the pair directory `~/aros-sdk/<target>/YYYY-MM-DD-<revision>-gcc<major.minor>/` with a README that records the revision, the triggering events and the expected benefits. Create the build that will produce it. The toolchain is built once, by this build, and installed into the pair:

   ```
   <worktree>/configure --target=<target> \
       --with-aros-toolchain-install=$HOME/aros-sdk/<target>/<pair>/crosstools \
       --with-portssources=<sources cache>
   make -j<n>
   ```

   **Do not** pass `--with-aros-toolchain=yes` to this build: it assumes an installed toolchain and fails at the feature probe ("C compiler cannot create executables").
3. Put the clean image, with the Developer SDK, in `<pair>/guest/` (the read-only reference image): move it, or copy it if the build will be kept as a base, which needs its own. Add the `bin/` wrappers that bind the compiler to `guest/Developer`.
4. Qualify in the definitive directory against every criterion of the integrated qualification in the [policy](POLICY.md): AROS build, boot, applications with the C and C++ contracts, artifact coherence, and representative consumer regressions. Write `pair.json` and keep the evidence in `<pair>/qualification/`.
5. Present the results and ask the user for approval. Only then promote `current` atomically, commit in `~/aros-sdk`, update the pairs table in the [README](README.md) and the local registry, and discard the replaced pair and its artifacts as the [policy](POLICY.md#discarding-the-replaced-pair) says.
6. Remove the build and the source tree that produced the pair, unless they are kept as a base for concrete work on that target ([policy](POLICY.md#aros-builds-as-an-auxiliary-base)).

### 2. Work in the AROS tree needs a base that the agent does not have

```
pair=$(realpath ~/aros-sdk/<target>/current)
git -C ~/AROS worktree add --detach ~/AROS-base-<target>-<agent> upstream/master
git -C ~/AROS-base-<target>-<agent> submodule update --init --recursive
mkdir ~/aros-build-base-<target>-<agent> && cd ~/aros-build-base-<target>-<agent>
~/AROS-base-<target>-<agent>/configure --target=<target> --with-aros-toolchain=yes \
    --with-aros-toolchain-install=$pair/crosstools \
    --disable-crosstools --with-portssources=<sources cache>
make -j<n> <targets>
```

Build only the targets the work needs; a full `make` is for changes that reach the whole system. The toolchain is not rebuilt. Register the worktree and the build.

### 3. An AROS repository does not follow this workflow yet

Create or complete the `AGENTS.md` at the repository root with a paragraph that points here, without copying the rules:

> AROS toolchains, SDKs and working rules live in `~/aros-sdk` (own git repository). Follow `~/aros-sdk/POLICY.md` and `~/aros-sdk/WORKFLOW.md`; read and update `~/aros-sdk/WORKSPACES.md` before creating, switching, building in, testing with or deleting any AROS worktree, build, image or shared host resource. Work only in directories your agent owns.

If the repository also has a `CLAUDE.md`, it imports `AGENTS.md` (`@AGENTS.md`). Project rules stay in the project's `AGENTS.md` but must not contradict this workflow. Replace older arrangements, such as a local toolchain prefix or full copies of the image, when the work resumes ([policy](POLICY.md#adoption-by-the-initiatives)). If a project rule conflicts for a reason of its own, tell the user instead of choosing alone. The project's operational tracker lives in its own `AI_context/`.

### 4. There is no reference image to test with

Tests use an overlay on `<pair>/guest/`. A pair without `guest/` is not integrated and cannot be qualified: go back to step 1.

## When a piece of work is finished

Keep the contribution itself, evidence and everything needed to reproduce the work in the initiative's own repository and existing tracker (such as `AI_context/` where present); a central pair's evidence stays in the pair (`qualification/`). Check the [recovery gate](#initiative-source-of-truth-and-aros-fork-lifecycle) before cleaning up. When the PR is merged or closed, remove the local branch and the work's temporary directories, and remove their rows from the registry: it lists only what exists.
