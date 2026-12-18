# AROS environment policy

Applies to every target, project and agent on this workstation. How agents carry it out: [WORKFLOW.md](WORKFLOW.md).

## 1. One active pair per target

Each target has one `current`: the active pair, qualified both to build AROS and to develop and run applications. The difference between those uses lies in the qualification criteria and evidence, never in separate current references. Earlier pairs stay available to reproduce evidence and to roll back; they are not parallel development environments. Candidate pairs exist only while being qualified.

A pair is integrated: its toolchain built the AROS revision whose image and SDK it ships. Consumers use only its contract:

- `bin/` — compiler entry points, wrappers that fix `--sysroot` to the pair's own SDK;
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

## 5. Promotion, rollback and migration

1. **Approval.** Present the results; promote only with the user's explicit approval.
2. **Atomic promotion.** Replace the link in one rename: `ln -s <pair> current.new && mv -T current.new current`. Never remove and recreate it.
3. **Pinned paths.** A build or qualification resolves `current` once, when it is configured or started, and keeps the versioned path. A promotion therefore never changes a build in progress.
4. **Consumers.** Inventory the consumers, generated configurations, links, scripts and dependencies of the previous pair, and notify them (a notice in the registry). Caches that depend on the toolchain are keyed on the pair's identity; a consumer whose keys do not cover the toolchain must clear them.
5. **Rollback.** If the new pair proves defective, point `current` back at the previous pair with the same atomic rename while it still exists, record why in the registry and in the defective pair's README, and notify consumers as for a promotion. If it no longer exists, fix forward with a new pair.

### Migration of consumers

A promotion triggers the migration of every consumer of that target:

- **Work in progress** — builds, qualifications and development cycles already started — may finish on the versioned pair it started with.
- **New work** — every new development cycle, build or qualification — uses the `current` in force when it starts.
- **Inactive projects** are not rebuilt because of a promotion; they adopt `current` when they resume.
- **Exceptions** need a verifiable technical justification and an objective condition that ends them, both recorded in the registry. "Not migrated yet" is not a justification.

To migrate, reconfigure with the original options and the new pair, and rerun the consumer's relevant checks before resuming work.

### Retention and removal of earlier pairs

Removal follows from migration. An earlier pair is kept only while a concrete need exists: a consumer still on it (work in progress or a registered exception), a technical dependency, or a justified need to reproduce evidence with its binaries. Being a rollback target is not a reason on its own; it is a need only while the active consumers have not yet been verified on the new pair. When no need remains, dispose of the pair completely:

1. Check its dependencies a last time: consumers, configurations, links, open files, registered exceptions.
2. Make sure git holds its README, `pair.json`, wrappers, recipes, hashes and evidence.
3. Remove the directory, binaries and regenerable intermediates included, and remove its tracked files with `git rm` in the same commit.
4. Remove its rows and notices from the README and the registry.

Git history keeps everything needed to know what the pair was and to rebuild it; the current documentation describes only what exists.

### What the current documentation shows

The README lists, per target, only the `current` pair and the earlier pairs not yet removed, each with the technical reason it is kept. Candidates in preparation or qualification are tracked in their own records (their README and `qualification/`, and the registry while they occupy resources). The registry lists only workspaces and resources that exist. Nothing deactivated accumulates in the current documents.

Inventory and regularization state up to 2026-12-12: `/home/jaime/aros-matter/AI_context/evidence/sdk-maintenance/README.md`. The C++ control that rejected the incompatible pair behind this policy is `/home/jaime/aros-matter/tests/sdk-cxx/`.

## 6. Storage

Applies to every project, agent and target. Storage is a shared host resource: one project's growth stops every other project and makes WSL unstable.

**Why (2026-12-13):** every aros-inference check copied a whole guest (the 524 MB reference image plus a model of up to 1.1 GB) into `work/checks/<run>/guest/` and never removed it. 250 runs held 277 GiB, and with stale builds the WSL disk ran out. The Windows volume holding the WSL disk (`ext4.vhdx`, not sparse, so it never shrinks) filled up too. Searching by modification time did not find it, because copies keep the source's mtime; use `ctime` (`find -cmin`) or sizes.

1. **Build directories are disposable.** Anything a `clean` target removes may be deleted at any time. What must survive goes into git or into a directory that no clean target touches; a committed document never cites a file inside a build directory as evidence.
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
