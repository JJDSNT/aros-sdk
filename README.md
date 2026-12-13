# aros-sdk: shared AROS engineering infrastructure

`~/aros-sdk` is the central AROS engineering infrastructure of this workstation. Every AROS project, developer and agent (Claude, Codex) on this machine builds and tests against it. It is project-agnostic: no consumer project defines its rules, and no rule here makes a consumer mandatory.

It is responsible for:

- the toolchains and SDKs, and the reference images built with them;
- qualifying and updating that environment, and keeping builds and tests reproducible;
- governing shared workspaces and host resources, so that agents can work side by side safely;
- keeping processing and storage lean: incremental builds, no duplicate environments, responsible cleanup.

This git repository versions text only: policy, workflow, the registry, each pair's README and metadata, wrappers and qualification evidence. Binaries and images stay out of git (`.gitignore`).

| Document | Content |
|---|---|
| [POLICY.md](POLICY.md) | The environment: one active pair per target, update triggers, toolchain evolution, integrated qualification, promotion, migration and rollback |
| [WORKFLOW.md](WORKFLOW.md) | How agents work: isolation, incremental builds, git safety, PR checks, creating what does not exist yet |
| [WORKSPACES.md](WORKSPACES.md) | Who uses each worktree, build, image and host resource. **Read and update it before acting.** |
| [notes/](notes/) | Surveys and evaluations that inform the policy, such as the [toolchain survey](notes/2026-12-13-toolchain-survey.md) |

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
```

Consumers rely only on the contract `bin/`, `crosstools/` and `guest/`. New pairs are named `YYYY-MM-DD-<AROS revision, 10 hex digits>-gcc<major.minor>`, for example `2026-12-20-7cb8a16db5-gcc10.5`: the name identifies the environment, not a use. Existing pairs keep their names, because their artifacts embed their paths.

Principles: one shared infrastructure; immutable qualified pairs; read-only reference images, tested only through copies; isolated agent workspaces; incremental builds; registered shared resources; git operations only after checking worktree and branch; checks before publishing upstream PRs; evidence preserved, regenerable artifacts removed.

## Pairs

| Target | Pair | Role | State |
|---|---|---|---|
| hosted-x86_64 | `2026-12-10-gcc10.5` | `current` | Qualified for applications only: toolchain from AROS `79f9976d5b`, SDK and image from `cf305037ad`. Older internal layout (`gcc/` + `binutils/`) |
| hosted-x86_64 | `2026-12-12-37ec9a91d0-image` | candidate for `current` | AROS `37ec9a91d0`, GCC 10.5.0, binutils 2.32. Built AROS and its image (2026-12-12); integrated qualification in progress (C++ contracts passed 2026-12-13) |

Other targets have no qualified pair yet; hosted x86_64 is the operational priority.

### Migration in progress (hosted x86_64)

Until the candidate is promoted, `current-image` points at it, so that AROS builds have a pair with `crosstools/`. This alias is a migration condition, not part of the architecture. After promotion it points at the same pair as `current`, and it is removed once no consumer refers to it.

## Future initiatives

- Toolchain modernization (GCC 16.2, binutils 2.47) and why upstream keeps GCC 10.5 for x86_64: registered, not started. See the [toolchain survey](notes/2026-12-13-toolchain-survey.md#future-initiative-toolchain-modernization-registered-2026-12-13-not-started).

Before 2026-12-12 the regularization history lived in aros-matter (`AI_context/evidence/sdk-maintenance/`).
