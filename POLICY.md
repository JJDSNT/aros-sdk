# AROS environment policy

Applies to every target, project and agent of an installation. How agents carry it out: [WORKFLOW.md](WORKFLOW.md).

## 1. One active pair per target

This repository keeps our initiatives converging with AROS master through a single qualified pair per target. It does not manage several versions of the environment, or a history of which initiative used which pair.

Each target has one `current`: the active pair, qualified both to build AROS and to develop and run applications. The difference between those uses lies in the qualification criteria and evidence, never in separate current references. A promotion makes the replaced pair obsolete, and it is discarded (section 5).

A pair is integrated: its toolchain built the AROS revision whose image and SDK it ships. Consumers use only its contract:

- `bin/` — the compiler entry points for applications and libraries: wrappers that fix `--sysroot` to the pair's own SDK. The compilers in `crosstools/` default to the SDK of the build that produced them, which may no longer exist;
- `crosstools/` — the toolchain, to configure AROS builds (`--with-aros-toolchain-install`);
- `guest/` — the reference image and its `Developer` SDK, read-only.

Track upstream continuously; update the environment selectively (section 2).

### Identity

New pairs are named `YYYY-MM-DD-<AROS revision, 10 hex>-gcc<major.minor>` and carry a `pair.json` with:

- target; AROS upstream revision; configure command and options;
- toolchain: GCC and binutils versions, the AROS crosstools patches applied (file names and SHA-256), collect-aros;
- relevant component versions (GMP, MPFR, MPC, ISL; runtimes libgcc and libstdc++);
- SHA-256 of the artifacts the driver selects: compilers, assembler, linker, collect-aros, libgcc, libstdc++, libpthread, libautoinit, key headers, kernel and bootstrap;
- the reference image identity and the qualification evidence index.

Existing pairs keep their names and layout; never rename or move a pair whose artifacts embed absolute paths.

## 2. When to prepare a new pair

Following upstream is continuous; preparing a pair is a decision driven by technical impact.

Priority triggers:

- relevant security fixes;
- fixes for memory or data corruption, or for system instability;
- changes to the ABI or to system contracts;
- relevant toolchain updates; changes in the CRT, libm or the C/C++ runtimes;
- kernel fixes that affect how applications run;
- relevant changes to public headers and interfaces;
- new libraries, APIs or features that consumers need;
- fixes and improvements in drivers that projects use.

Planned-update triggers:

- significant performance improvements;
- an accumulation of relevant upstream changes;
- new official AROS releases;
- upstream merges of fixes that were previously tested as overlays;
- evolving technical needs of consumer projects;
- obsolescence of toolchain components.

A trigger does not imply an immediate update. Weigh the relevance to the target, the expected benefits, the risk of staying on the current pair, the cost of rebuilding and qualifying, and the work in progress. Documentation, cosmetic or otherwise environment-neutral changes never justify a new pair on their own. Group non-urgent changes into one update.

Before starting a qualification, record in the candidate's README the selected revision, the triggering events and the expected benefits.

## 3. Toolchain evolution

Prefer modern, maintained toolchain versions when the target has adequate upstream support and compatibility is demonstrated. Do not stay on an old version by inertia, and do not adopt an experimental or incompatible toolchain only to be newer. Each pair uses the toolchain that the selected upstream revision configures by default for the target (`arch/<cpu>-all/gcc_def`, `config/gcc_def`, `config/binutils_def`). The environment modernizes when upstream moves that default. Departing from it needs a concrete technical need, a separate evaluation (benefits, dependencies, risks, qualification effort), the user's approval and a separate candidate, never a change folded into another qualification. Current state: [toolchain survey](notes/2026-12-13-toolchain-survey.md).

## 4. Integrated qualification

Qualify in the definitive directory, because GCC, collect-aros and the SDK embed absolute paths. A candidate becomes `current` only after it demonstrates, with evidence in `<pair>/qualification/`:

1. AROS builds with the pair's toolchain, producing headers, runtimes and the image in `guest/`;
2. the produced image boots;
3. applications compile, link and run on the target, including the available C and C++ contracts;
4. toolchain, SDK, headers and runtimes are coherent (hashes of the artifacts the driver selects);
5. representative regressions of consumer projects pass. These are supporting evidence: no specific consumer becomes a permanent or mandatory part of this policy.

Keep testing proportional to the changes that motivated the update. Each use keeps its own criteria and evidence even when the binaries are shared. Targets differ in how they execute (for example `amiga-m68k` and `emu68-m68k`); their criteria are defined when they are qualified.

## 5. Promotion and housekeeping

Building, qualifying, promoting and cleaning up are one operation. It ends when `current` points to the new pair and nothing obsolete is left behind, or when it is abandoned and its own artifacts are removed.

1. **Until it is qualified, everything is temporary and reusable:** source tree, build, toolchain and pair directory. If the intended revision changes, continue in the same infrastructure instead of starting a second one. Rebuild the toolchain only if its inputs changed. The AROS objects and the image are built clean from the final revision, never mixed with those of another one, and the whole qualification is run on the final artifacts. A qualified pair is immutable. The directory keeps its name, which the toolchain embeds; `pair.json` states the revision.
2. **Approval.** Present the results; promote only with the user's explicit approval.
3. **Atomic promotion.** Replace the link in one rename: `ln -s <pair> current.new && mv -T current.new current`. Never remove and recreate it.
4. **Housekeeping.** Discard the replaced pair and what existed only for it, as described below.
5. **Defects found later** are fixed forward with a new pair. Rebuild an earlier revision from its records in git only if an investigation needs it.

### Adoption by the initiatives

Each initiative adopts the `current` in force when it is started or resumed, going straight to it however many pairs were promoted meanwhile. An initiative from before this policy also brings its recipes, scripts, SDK references and use of images into line with it then, as far as the work needs; there is no parallel arrangement for older initiatives. That is part of resuming the work, not of the promotion: a promotion triggers no builds, reconfigurations or migrations of consumers, and housekeeping does not wait for them.

A build resolves `current` once, when it is configured, and keeps the versioned path. To adopt another pair, build what is needed again with it, clear caches that are not keyed on the pair, and rerun the initiative's relevant checks. An overlay with system components must come from the AROS revision of the image it covers: rebuild it, or show that the two are compatible.

### AROS builds as an auxiliary base

The pair is the central, shared infrastructure. An AROS build only speeds up work inside the AROS tree: applications and independent libraries do not need one. The build that produced a pair may be kept as such a base when there is concrete work on that target, never automatically, and there is no need for a base per target or agent. Without one, an initiative builds the targets it needs with the pair's toolchain.

### Discarding the replaced pair

This is the default, right after the promotion. It covers the pair's directory and the source trees, builds, images, copies and test artifacts that existed only for it. Keep shared dependencies, working source code, local changes and qualification evidence.

1. Check that nothing running uses it: processes, open files, mounts and overlays whose lower layer is its `guest/`. Let a running build or qualification finish first.
2. Check that git holds its README, `pair.json`, wrappers and evidence, and that no work or data that cannot be rebuilt would be lost with the artifacts.
3. Remove the directory and the associated artifacts, its tracked files (`git rm`) and its rows in the README and the local registry.

Keeping a replaced pair is exceptional: it needs a concrete technical reason, such as a regression under investigation, and an end condition, both written in its README row. An initiative that has not adopted `current` yet is not a reason.

### What the current documentation shows

The README lists, per target, the `current` pair and any exception. A pair in preparation is local work, tracked in its own directory and in the registry; its records are committed when the qualification is presented. The registry lists only workspaces and resources that exist. Git history keeps the rest.

## 6. Storage

Applies to every project, agent and target. Storage is a shared host resource: one project's growth stops every other project and makes WSL unstable.

**Why (2026-12-13):** every aros-inference check copied a whole guest (the 524 MB reference image plus a model of up to 1.1 GB) into `work/checks/<run>/guest/` and never removed it. 250 runs held 277 GiB, and with stale builds the WSL disk ran out. The Windows volume holding the WSL disk (`ext4.vhdx`, not sparse, so it never shrinks) filled up too. Searching by modification time did not find it, because copies keep the source's mtime; use `ctime` (`find -cmin`) or sizes.

1. **Build directories can be regenerated, which does not make them disposable.** An initiative's build is kept and reused incrementally, also between sessions, while it uses the same pair. A new pair starts a new base, incremental again from there. Housekeeping weighs disk space against compilation time: it removes builds that are obsolete or no longer bring a concrete incremental benefit, not every build that could be regenerated. What must survive in any case goes into git or into a directory that no clean target touches; a committed document never cites a file inside a build directory as evidence.
2. **Shared inputs are never copied per run.** Reference images (`<pair>/guest/`), built stages and models are read-only layers shared by all runs. A run's guest is a composed view: the read-only lower layers plus a writable upper layer of its own, with overlayfs in a user mount namespace (`unshare -rm`, then `mount -t overlay`; no root needed). Each run has its own upper layer and nothing it writes reaches a lower layer, so runs stay independent. The lower layers are immutable while the run lasts: pairs never change, and stages and models are keyed by content. Where overlay is unavailable, fall back to a full copy and say so in the run's log. Never hard-link shared files into a guest: a guest that writes in place would change the shared inode.
3. **Models live once.** One read-only store per machine, keyed by SHA-256. Guests reach models through a lower layer, never through a copy.
4. **A run keeps only what it produced.** That is its logs, the harness outputs, its upper layer (exactly what the guest wrote) and a manifest naming each lower layer (pair, stage key, model SHA-256). This is enough to recompose the guest exactly. The composed view is unmounted when the run ends, pass or fail.
5. **A full guest is kept only on request** (`--keep-guest`, for diagnosis). The run's log records this, and the guest expires after 7 days unless the user extends it.
6. **Content-keyed builds are garbage-collected.** A tool that publishes a new key removes unpublished keys of the same profile, keeping the published one and its predecessor.
7. **Preventive checks.** Before a build or a test run, `tools/disk-check.sh` must pass. It refuses below 50 GiB free on the WSL filesystem or below 20 GiB free on the Windows volume holding the WSL disk. Each project's build directory has a budget (default 50 GiB): exceeding it fails the run at its start instead of growing silently.
8. **Host.** Keep the WSL disk sparse (`wsl --manage <distro> --set-sparse true`) so that space freed in Linux returns to Windows. Without it, freed space can be reused inside WSL but is never given back to the Windows volume.

## 7. Endianness independence

Owner decision (2026-12-16). Applies to the projects in the `JJDSNT/aros-*` repositories; it does not impose policy on upstream AROS or complementary projects outside that scope.

**Endianness independence is a mandatory architectural requirement.** New and modified code must not assume the host byte order, and portable components must be designed to work on both little-endian and big-endian targets. Hardware- or protocol-specific byte order is legitimate but must be explicit at the boundary. Declaring the requirement is not evidence of platform qualification.

- Define wire, persistent-file, shared-memory and binary-format byte order from the relevant specification or documented contract. Decode/encode multibyte values explicitly, using existing appropriate helpers; do not cast raw bytes to native structs or persist native structs as a portable format. Native in-process ABI objects may use native order where the ABI defines it.
- Audit integer and floating-point representation, arrays of multibyte values, bitfields, unaligned accesses, byte swaps and architecture-conditioned paths where relevant. Alignment, word size and ABI are related but separate properties; this policy does not declare them resolved.
- For ports, inspect the pinned upstream implementation, configurations, dependencies and AROS adaptations. Preserve upstream formats and API semantics; prefer minimal evidence-driven corrections, not speculative swaps or rewrites.
- Maintain one explicit endianness audit work item per project (or reuse an existing one). Inventory relevant boundaries and dependencies, document findings and open issues, correct confirmed defects in the appropriate workstream, and preserve reproducible byte-vector and interoperability tests. Record the source revision, SDK, commands, results and limitations. Distinguish requirement declared, audit performed, and runtime qualification on little-endian and big-endian targets. Cross-compilation and vectors run on a little-endian host alone do not qualify a big-endian runtime.
- Prioritize the active WebSockets, Matter, Inference and Passarela projects. Other `aros-*` projects apply the policy to new/changed work and schedule the retrospective audit at their next relevant development or research cycle. Research-only projects review the design and proposed dependencies before implementation; they are not authorized to start implementation by this policy.
- Integrate into existing roadmaps and trackers without reopening accepted checkpoints, changing Express scope, or blocking current deliveries on an unavailable target. Record deferred qualification with its actual blocker; use the qualified central SDK when available. The complete audit and appropriate dual-endian qualification are required before claiming endian-agnostic support. Do not claim a target or dependency is supported without evidence.

## 8. Distribution of already-built qualified pairs

Owner direction (2026-12-18): make the shared SDK available to remote Linux hosts and CI **without rebuilding an already-qualified toolchain, SDK or image for every use**. Keep binaries outside git history, but publish reusable release assets in this repository. The first target is hosted-x86_64; other targets follow when their own pairs are qualified and there is a consumer need.

- Distribution is an export of a specific existing immutable pair, not a new toolchain build, a new promotion or a separate SDK assembled from unrelated revisions. All exported parts identify the same qualified pair and source. Preserve the existing `bin/`, `crosstools/`, `guest/` and `guest/Developer` contract, provenance, hashes and matching evidence. Review redistribution rights and corresponding sources before publication.
- A release is a durable, versioned snapshot outside git history. Record asset and payload checksums, host ABI requirements, absolute-path constraints and a manifest; never overwrite an identical release identity with different content. Do not use an expiring CI cache or a mutable `latest` alias as the sole source of truth. Consumers pin the qualified pair and verify assets on restore. Caching is an optional acceleration, not an independent authority.
- Before publishing a verified binary pair as remotely usable, restore it into an isolated host, verify its hashes and runtime dependencies, and run target-appropriate build/link/boot/application smoke checks. Preserve original qualification separately from restore qualification. Paths must be preserved or a relocation method must be explicitly qualified; do not edit a qualified pair in place. Leave remote support unclaimed until evidence exists.
- Publishing a release does not change `current`, create another active pair or authorize a consumer migration; explicit promotion remains governed by section 5. Remote copies are read-only reference inputs with isolated writable run layers. An asset missing or incompatible with the host is a clear failure or a reason to request a separately approved new pair, not a trigger to silently build GCC or AROS.

See [DISTRIBUTION.md](DISTRIBUTION.md) for the first release plan, manifest contract, workflow and acceptance checks. This is a planned distribution facility, not evidence that the existing binaries have been uploaded.

## 9. Defects are corrected at their root cause

Owner decision (2026-12-23). A permanent principle for the projects in the `JJDSNT/aros-*` repositories; it does not impose policy on upstream AROS or on complementary projects outside that scope.

**Engineering effort goes first to the layer responsible for a defect.** A correction in the stack, the C runtime or a driver serves every consumer; a workaround serves one and has to be maintained.

- **Attribute with evidence.** Separate defects of AROS infrastructure, of the upstream component, of our own code and of the test environment. Without conclusive evidence the origin is recorded as undetermined.
- **A workaround is an exception.** It is justified when a delivery needs it, and stays small, in proportion to its benefit, qualified and separate from the rest. Record with it the root cause, the affected revision, the evidence and the condition for its removal. When it starts to need refinement, compare that effort with correcting the cause.
- **Register the root cause where it will be corrected:** the tracker or roadmap of the project that owns that layer (for AROSTCP, `docs/arostcp/roadmap.md` in aros-mdns), or the [cross-cutting AROS gaps](README.md#cross-cutting-aros-gaps) when none does. Include a reproduction and the acceptance criteria. The consumer links to it instead of keeping a second description.
- **After the correction** is available and qualified, the consumer is qualified again and the workaround removed. That happens when the consumer adopts the corrected environment (section 5) and triggers nothing by itself.
- **A delivery does not depend on correcting everything upstream.** A proven defect in another layer does not block a port when its consequences and limits are documented. It is no excuse for a regression of our own, a hidden failure, or weaker integrity or security.

This principle sets direction, not priorities or authorization: changes to AROS or to another repository, and submissions upstream, are still authorized separately.

## 10. Initiative repositories are self-contained; the AROS fork is disposable

Owner decision (2026-12-24). Applies to the `JJDSNT/aros-*` initiatives and
their contributions to AROS.

**The initiative repository is the source of truth for its work. The
`JJDSNT/AROS` fork, its branches and local AROS worktrees are disposable
integration and upstream-submission infrastructure, not project repositories.**
An initiative must remain recoverable and reproducible if the fork is
deleted and freshly recreated from official AROS upstream.

- Keep the initiative's original code, changes to upstream components, patch
  series or patch-generation recipes, tests, documentation, decisions and
  qualification evidence in its own versioned repository, using its existing
  tracking conventions. Valuable unfinished work belongs in a durable
  branch of that repository, not exclusively in the AROS fork or a worktree.
- Self-contained does not mean vendoring AROS or its dependencies. Use the
  central qualified SDK and official upstream dependencies with explicit
  revisions and reproducible acquisition/build instructions. A branch in
  our disposable fork is never the sole source of required source code,
  an unreleased fix, a dependency or a test. A commit hash, PR link or
  GitHub compare URL pointing to that fork is useful evidence, not a
  substitute for preserving the contribution in the initiative.
- For changes intended for upstream AROS, keep the complete, applicable
  changes in the responsible initiative repository, including necessary
  build integration, tests and documentation. Record the upstream base
  revision, ordered patch application (or equivalent reproducible generation)
  and qualification. Derive the local AROS branch and the remote PR branch
  from that source. Fixes, rebases and review-driven changes made in an
  AROS working branch must be reflected back in the originating repository
  before the work is considered durable or published again.
- If a cross-cutting change has no existing initiative owner, identify a
  responsible initiative or a dedicated versioned project repository before
  leaving it as durable work. Register the gap in the
  [cross-cutting inventory](README.md#cross-cutting-aros-gaps) if applicable.
  The SDK is the shared environment/policy repository, not a dumping ground
  for unrelated source patches.
- Existing initiatives must audit fork-only work when resumed: preserve any
  unique code, tests and pending review changes at their origin; replace
  fork-only dependencies with reproducible inputs. Do not mark the audit
  complete until a fresh upstream checkout can reconstruct the contribution
  using the initiative repository and documented dependencies, without
  fetching our fork branches. Record any unverified reconstruction as pending.
- Keep active PR branches as long as needed for upstream review and preserve
  review history and authorization requirements. Disposability is a
  recovery requirement, not authorization to delete an active fork, worktree
  or branch. Never delete unique work or disrupt open PRs. Upstream submissions
  remain individually authorized.

This rule complements sections 5, 6 and 9: the fork is a replaceable means of
integration, not a second authority for initiative source code. See
[WORKFLOW.md](WORKFLOW.md#initiative-source-of-truth-and-aros-fork-lifecycle)
for the operational steps.
