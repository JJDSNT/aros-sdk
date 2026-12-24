# aros-sdk: shared AROS engineering infrastructure

aros-sdk is a recipe for building, qualifying and operating a shared AROS development environment, reproducibly. Installed in `~/aros-sdk`, it is the one environment that every AROS project, developer and agent (Claude, Codex) on a machine builds and tests against. It is project-agnostic: no consumer project defines its rules, and no rule here makes a consumer mandatory.

It is responsible for:

- the toolchains and SDKs, and the reference images built with them;
- qualifying and updating that environment, and keeping builds and tests reproducible;
- governing shared workspaces and host resources, so that agents can work side by side safely;
- keeping processing and storage lean: incremental builds, no duplicate environments, responsible cleanup.

## Recipe and installation

This separation is an architectural principle of the repository:

- **The recipe is versioned and public:** policy, workflow, tools, each pair's README and metadata, wrappers and qualification evidence.
- **The state of an installation is local and never committed:** the registry `WORKSPACES.md` (who uses what, work in progress) and `local/` (coordination notes). `.gitignore` excludes both.

Binaries and images also stay out of git. The project will distribute already-built, qualified pairs through its own GitHub Releases so remote environments can restore them without rebuilding the SDK.

| Document | Content |
|---|---|
| [POLICY.md](POLICY.md) | The environment: one active pair per target, update triggers, toolchain evolution, integrated qualification, promotion and housekeeping |
| [WORKFLOW.md](WORKFLOW.md) | How agents work: isolation, incremental builds, git safety, PR checks, creating what does not exist yet |
| [AUTODOCS.md](AUTODOCS.md) | Public API documentation conventions, extractor-specific requirements and coverage qualification |
| [DISTRIBUTION.md](DISTRIBUTION.md) | Plan for publishing, verifying and restoring already-built SDK pairs as reusable release assets; hosted-x86_64 first |
| `WORKSPACES.md` (local) | Who uses each worktree, build, image and host resource. **Read and update it before acting.** Created from [WORKSPACES.example.md](WORKSPACES.example.md) by `tools/init-workspaces.sh` |
| [notes/](notes/) | Surveys and evaluations that inform the policy, such as the [toolchain survey](notes/2026-12-13-toolchain-survey.md) |

**Source ownership:** initiative repositories are self-contained and authoritative.
The `JJDSNT/AROS` fork and its branches are disposable integration/submission
infrastructure, never the sole home of initiative code or patches. See
[policy section 10](POLICY.md#10-initiative-repositories-are-self-contained-the-aros-fork-is-disposable)
and the [contribution workflow](WORKFLOW.md#initiative-source-of-truth-and-aros-fork-lifecycle).

## New installation

On a Linux host with the packages that AROS needs to build:

```
git clone https://github.com/JJDSNT/aros-sdk.git ~/aros-sdk
~/aros-sdk/tools/init-workspaces.sh     # creates an empty WORKSPACES.md; never changes an existing one
~/aros-sdk/tools/disk-check.sh
git clone --recursive https://github.com/aros-development-team/AROS.git ~/AROS
git -C ~/AROS remote rename origin upstream
```

A clone holds the records of the qualified pairs, not their binaries: `current` names the recommended pair, but its `crosstools/` and `guest/` are absent. No binary release has been published yet ([DISTRIBUTION.md](DISTRIBUTION.md)), so build your own pair as [WORKFLOW.md](WORKFLOW.md#1-a-target-has-no-qualified-pair-or-a-new-pair-is-due) describes. The AROS revision and configure options in the recommended pair's `pair.json` are a known good start; replace its absolute paths with yours. A pair built elsewhere is a new pair: its artifacts embed its own path, so its hashes differ and it needs its own qualification. Its records and your `current` then differ from this repository: keep them in a branch or fork of your own.

## Architecture

Each target has exactly **one active pair**, `current`. A pair is one integrated environment: a toolchain, the AROS revision it built, and the reference image and SDK (`Developer`) from that same build. The same pair builds AROS, generates the reference image, provides the SDK, compiles and runs applications, and supports the consumer projects' tests. Each of these uses has its own qualification criteria and evidence; none has its own reference.

```
~/aros-sdk/
  <target>/                    hosted-x86_64, amiga-m68k, emu68-m68k, raspi-aarch64, ...
    current -> <pair>          the one active pair; changes only by approved promotion
    <pair>/                    never modified once qualified; never moved (absolute paths)
      README.md                sources, revisions, qualified uses, how to use it
      pair.json                machine-readable identity (see POLICY.md)
      bin/                     compiler entry points: wrappers that bind the pair's SDK
      crosstools/              the toolchain, for configuring AROS builds
      guest/                   reference image and Developer SDK, read-only
      qualification/           evidence: logs, hashes, results
  WORKSPACES.md                local: the registry of this installation
  local/                       local: coordination notes
```

Consumers rely only on the contract `bin/`, `crosstools/` and `guest/`, and compile applications and libraries through `bin/`. New pairs are named `YYYY-MM-DD-<AROS revision, 10 hex digits>-gcc<major.minor>`, for example `2026-12-20-7cb8a16db5-gcc10.5`: the name identifies the environment, not a use. Existing pairs keep their names, because their artifacts embed their paths.

Principles: one shared infrastructure; immutable qualified pairs; read-only reference images, tested only through overlays; isolated agent workspaces; incremental builds; registered shared resources; git operations only after checking worktree and branch; checks before publishing upstream PRs; evidence preserved, regenerable artifacts removed.

## Pairs

This table lists the `current` pair of each target. A replaced pair is discarded after the promotion and lives only in git history; an exception would be listed here with its reason and end condition ([policy](POLICY.md#5-promotion-and-housekeeping)).

| Target | Pair | Role | Notes |
|---|---|---|---|
| hosted-x86_64 | `2026-12-22-d02e9b6ff6-gcc10.5` | `current` | AROS `d02e9b6ff6`, GCC 10.5.0, binutils 2.32 |
| amiga-m68k | `2026-12-22-5728b2fb7e-gcc6.5` | `current` | AROS `5728b2fb7e`, GCC 6.5.0, binutils 2.32. Use `-msoft-float` with `-m68020` and above ([limits](amiga-m68k/2026-12-22-5728b2fb7e-gcc6.5/README.md#limits)) |

Other targets have no pair yet.

## Future initiatives

- **Reusable binary distribution** (accepted 2026-12-18): publish existing qualified pairs from their immutable build directories as checksum-verified GitHub Release assets, with a remote restore/qualification workflow. Start with hosted-x86_64 and the current integrated pair; do not rebuild a pair merely to distribute it. See [DISTRIBUTION.md](DISTRIBUTION.md). Initial packaging/verification/restore/draft-upload tooling and fixture tests are implemented; actual binary publication and remote native qualification are pending.
- Toolchain modernization (GCC 16.2, binutils 2.47) and why upstream keeps GCC 10.5 for x86_64: registered, not started. See the [toolchain survey](notes/2026-12-13-toolchain-survey.md#future-initiative-toolchain-modernization-registered-2026-12-13-not-started).
- Known limits of the SDK and of the recipe and installation separation (registered 2026-12-22, not started):
  - `current` and the pairs table are versioned as the recommendation of this repository, so an installation with its own pair differs from it. A local `current` with a separate recommendation would avoid that.
  - Absolute paths remain in the pair: records and logs, the default SDK of the compilers in `crosstools/`, `libatomic.la`, `.gdbinit` and debug information. `bin/` does not depend on them. Making the SDK independent of its location would remove them.
  - The pair does not include `genmodule`, the host tool that generates AROS library code. A project that needs it outside the AROS tree takes it from an AROS build.
  - Building a pair from a new clone, on another machine, has not been tested end to end.

- **Common initiative repository layout and contribution organization**
  (idea registered 2026-12-24; to be elaborated, not approved). Evaluate
  whether a shared directory vocabulary would make our initiative repositories
  easier for people and agents to understand, maintain and audit.
  Candidate names include `upstream/` for contributions intended for upstream,
  `integration/` for integration-specific adaptations, `src/`, `tests/`,
  `docs/`, `docs/evidence/` and `AI_context/` where applicable. These are examples
  for discussion, not established conventions. Survey the existing initiatives
  (including aros-markdown_datatype's `upstream/` and aros-jst-chipset's
  `integration/`), consider overlapping roles and alternatives, and propose
  a clear distinction between canonical contribution sources, generated
  artifacts, operational tracking and evidence. Discuss benefits, exceptions,
  migration costs and whether incremental adoption is worthwhile. Present a
  proposal for the owner's decision before changing policy or reorganizing
  any repository. The existing self-containment requirement in
  [policy section 10](POLICY.md#10-initiative-repositories-are-self-contained-the-aros-fork-is-disposable)
  already applies independently of directory names.

## Cross-cutting AROS gaps

Gaps in AROS that affect several projects. Each is registered once here; the technical work stays where it is tracked.

### No secure entropy source on m68k (registered 2026-12-23, open)

- **What is missing:** the amiga-m68k image does not include `entropy.resource` (checked at `5728b2fb7e`; the PC, Raspberry Pi, RISC-V and hosted targets do). `getentropy()` fails with `EIO`.
- **Including the module is not enough.** m68k has no hardware back-end, so the resource would run on its software collector alone, which by its own description is not a strong source. `GetEntropy()` would still report success, and consumers that now refuse to start would accept it.
- **Impact:** TLS, WebSocket masks, keys, tokens and certificates. aros-websockets refuses to create a context, aros-mcp has no TLS there, and a Matter port needs secure entropy. The `arc4random()` family does not refuse: without the resource it silently falls back to xorshift, so programs that rely on it there get weak numbers.
- **To resolve:** a qualified source for the target, or an explicit way to provide a seed, and a contract that lets a consumer tell a strong source from a weak one. Projects keep failing closed until then; test-only seeds must not reach a delivered program.
- **Tracked in:** aros-matter ISSUE-0011 (resource contract, consumers and m68k), aros-mcp ISSUE-0020 and [aros-websockets](https://github.com/JJDSNT/aros-websockets/blob/main/AI_context/research/W1-evidence.md). No implementation is authorized by this entry.
