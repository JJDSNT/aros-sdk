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

## 5. Promotion, migration and rollback

1. **Approval.** Present the results; promote only with the user's explicit approval.
2. **Atomic promotion.** Replace the link in one rename: `ln -s <pair> current.new && mv -T current.new current`. Never remove and recreate it.
3. **Pinned paths.** A build or qualification resolves `current` once, when it is configured or started, and keeps the versioned path. A promotion therefore never changes a build in progress.
4. **Consumers.** Inventory the consumers, generated configurations, links, scripts and dependencies of the previous pair. Notify those that keep caches or builds tied to it. Caches that depend on the toolchain are keyed on the pair's identity; a consumer whose keys do not cover the toolchain must clear them.
5. **Reconfiguration.** Reconfigure each consumer with its original options and the new pair; rerun its relevant checks before resuming work.
6. **Rollback.** Point `current` back at the previous pair with the same atomic rename, record why in the registry and in the failed pair's README, and notify consumers as for a promotion.
7. **Retention and cleanup.** Keep a previous pair while it is the rollback target, while a consumer still uses it, or while evidence depends on reproducing it. Then remove the binaries and regenerable intermediates; git keeps the README, metadata, recipes, hashes and evidence. Temporary retention needs a verifiable reason.

Inventory and regularization state up to 2026-12-12: `/home/jaime/aros-matter/AI_context/evidence/sdk-maintenance/README.md`. The C++ control that rejected the incompatible pair behind this policy is `/home/jaime/aros-matter/tests/sdk-cxx/`.
