# Distribution of qualified AROS SDK pairs

Status (2026-12-18): direction accepted; initial packaging, verification, draft publication and restore tooling implemented and tested against synthetic Linux fixtures. First binary release and remote native qualification remain pending.

## Objective

Enable development and native hosted testing from Linux hosts and CI without depending on the primary workstation or repeating the costly toolchain/SDK build. **Upload what has already been built and qualified.** The SDK repository remains independent of all consumer projects. Source, policy, wrappers, records and evidence stay in git; large binaries live in this repository's GitHub Releases, with checksums and a reproducible restore contract.

This extends [POLICY.md](POLICY.md#8-distribution-of-already-built-qualified-pairs) and [WORKFLOW.md](WORKFLOW.md). It does not change the meaning of an active pair, require a new AROS revision, alter a qualified directory, or authorize promotion. A release of an existing pair is a distribution operation, not a rebuild.

## First target and baseline

Start with hosted-x86_64, using the already qualified pair recorded in the [pair metadata](hosted-x86_64/2026-12-12-37ec9a91d0-image/pair.json), **if it is still current and physically available when packaging begins**:

- Pair: `2026-12-12-37ec9a91d0-image`.
- AROS: `37ec9a91d0019d6b86d0e383377b3b87d8c6763e`.
- GCC 10.5.0, binutils 2.32.
- SDK and runnable hosted image from the same build; existing C/C++ and consumer qualifications are recorded in the pair.
- Actual package sizes, host dependencies, relocation behavior and remote execution results are unknown until the binaries are available.

If a newer pair has been promoted in the meantime, use the then-current qualified pair, or explicitly justify exporting the earlier one. Do not build a new pair merely to publish one. Other targets (including m68k/big-endian) are a later expansion when their pairs are qualified.

## Distribution contract

Use a dedicated, immutable release identified by target, pair and packaging revision (e.g. `sdk-hosted-x86_64-2026-12-12-37ec9a91d0-image-r1`, a proposed tag, not an existing release). One release contains a **coherent set**, not interchangeable toolchains and SDKs.

Proposed initial assets (archive format `.tar.xz`, chosen for compatibility with existing Linux tooling; measure compression time/size before finalizing):

| Asset | Contents |
|---|---|
| `<pair>-toolchain.tar.xz` | `crosstools/`, including compiler, linker, collect-aros and runtime objects |
| `<pair>-guest.tar.xz` | Read-only reference `guest/`, including `guest/Developer` SDK, hosted kernel/bootstrap and other qualified runtime components |
| `<pair>-metadata.tar.xz` or text assets | `bin/` wrappers/links, `README.md`, `pair.json`, relevant qualification evidence; record any additional required files |
| `manifest.json` and `SHA256SUMS` | Exact asset filenames, sizes, SHA-256, identities and restore requirements |

The packaging revision identifies the exported representation; it must not conceal changes to the original qualified files. Assets may be split into indexed, checksum-verified parts if practical upload limits require it. Keep the guest and SDK from the same build together. Toolchain cache reuse across distinct releases requires matching complete identity/digests and successful coherence verification, never merely equal GCC version strings.

The manifest shall include:

- Target, pair name, source revision and metadata commit, configure parameters, toolchain component versions and patch hashes.
- Original installation prefix, supported restore prefix(es), host architecture/OS, tested glibc/other dynamic dependencies and minimum requirements where actually verified.
- Compressed asset names, sizes and hashes, archive layout, expected executable permissions and link targets; per-file hashes for the driver-selected and reference-image components (existing `pair.json` plus a complete payload integrity manifest).
- Qualification/evidence index, distinction between originating workstation and remote restore results, publication timestamp, distribution version, licensing and source provenance.
- Required host packages and reproducible commands for restore, boot and native smoke tests.

Verify checksums before extraction. Validate archive entries and symlinks against the permitted layout and staging/installation root; reject unexpected absolute paths, traversal, unsafe links, unexpected payloads and missing files. Preserve executable permissions and required links; never publish credentials, private configuration, local secrets, working overlays, temporary caches, model files or unrelated workstation files. Review license notices and corresponding source availability for GCC/binutils, AROS and distributed third-party dependencies. A sanitizer/exclusion is not allowed to silently change a qualified guest; if excluded data is necessary to reproduce execution, prepare and qualify a clean export instead.

## Operational workflow

### 1. Export and publish once (manual, when binaries are available)

1. Select/pin the approved pair by resolving `current` once. Check registry and disk budget; run in an independent packaging directory. Do not mutate the reference pair, build or switch another agent's worktree.
2. Check pair identity, existing qualification, file hashes, available disk, binary dependencies and embedded paths. Confirm that the reference guest and SDK came from the same build. If the corresponding payload is no longer present, stop and report; do not silently rebuild.
3. Package existing directories, generate manifest/checksums, and inspect archives (including licenses, unexpected files and links). Keep package staging outside git, and remove temporary artifacts after successful verification/publication.
4. Restore the archives to an isolated test host in the correct installation layout; verify hashes and run the remote smoke tests below. Candidate assets may be transferred privately or staged in a draft release for qualification; draft access must not be confused with publicly qualified availability.
5. Present evidence and asset identity, then publish the approved immutable release with the binary archives, checksum and provenance. Do not overwrite published assets or reuse an identity for different bytes. Use a new packaging revision if needed; keep expected checksums pinned in versioned release metadata.

The local publication command stages an existing verified export as a draft via GitHub CLI, with explicit redistribution review. It does not publish automatically. The publication path **must not run a full AROS/GCC build** simply because packages are missing. The source of the first release is the existing workstation pair, not a fresh CI build.

### 2. Restore many times (Linux hosted CI or remote developer)

1. Take a target, exact pair and release manifest as input. Default to the approved pair recorded for this job; never infer a compatible SDK solely from the newest release or a compiler version.
2. Verify host preconditions and free disk. Use a cache keyed on the pair's complete release/manifest identity plus host/path compatibility. If missing, download the release assets and checksums; verify and stage them, then install atomically into an isolated, appropriate prefix. Reverify cache hits. Never try to build by default if assets are absent.
3. The current pair's artifacts may embed paths under `/home/jaime/aros-sdk/hosted-x86_64/2026-12-12-37ec9a91d0-image`. Preserve the required paths in an isolated, authorized environment where practical, or demonstrate relocatability by deliberate qualification; **do not assume moving the tarball is sufficient**. Do not overwrite another pair or create unsafe global symlinks on a shared host. Validate selected compiler, linker, sysroot and library paths; fail clearly if unsupported.
4. Use `bin/` wrappers and `guest/Developer` from that same pair. Boot only from an isolated writable overlay/copy of the read-only `guest/`. Keep logs and the exact pair identity. Register persistent shared resources; ephemeral CI jobs are isolated and record their identity in job evidence rather than occupying the workstation registry.
5. On a cache miss or new runner, restore the durable release again. On checksum/path/ABI failure, fail and report the cause; do not silently mix files, fall back to unverified binaries or rebuild the SDK.

### 3. Remote smoke/qualification job

The initial [GitHub Actions workflow](.github/workflows/sdk-distribution.yml) runs fixture tests on relevant changes. Its manual restore job pins the release tag, pair and reviewed manifest hash, downloads/verifies/restores the pair at its recorded prefix on an isolated Ubuntu 24.04 runner, and attempts C/C++ compile/link smoke tests against `guest/Developer`. The workflow is read-only and does not build the SDK. Actual hosted boot and execution using an isolated writable layer remain a subsequent native qualification step. It should upload logs and manifest as CI evidence, not rely on expiring CI artifacts for the binary distribution itself. Pin the actual runner OS/architecture and host dependency versions once verified. Do not grant publication credentials to ordinary consumer test jobs. Allow consuming projects to pin/use the release without rebuilding it or depending on one another.

The packaging/publishing and restore/test entry points are intentionally separated: only the former can publish the already-built binaries; the latter consumes, verifies and tests them. A later on-demand build workflow for genuinely new pairs is a separate initiative subject to the ordinary approval and qualification rules, not required for the first release.

## Implemented local commands (Linux x86-64, Python 3.11+ and GitHub CLI for remote operations)

The scripts are small entry points to one shared Python implementation, `tools/sdk_distribution.py`. The first export expects the existing hosted-x86_64 pair format (including the required hashed compiler/runtime/image artifacts). No binary is fetched or rebuilt when packaging.

On the workstation after the qualified pair becomes accessible again, use a separate registered packaging workspace (set `export_dir` to its canonical path; the parent must already exist):

```sh
cd ~/aros-sdk
pair=$(realpath hosted-x86_64/current)
./tools/disk-check.sh
# Set this to a new, non-existent directory outside the immutable pair.
export_dir="$HOME/aros-sdk-exports/$(basename "$pair")-r1"
./tools/pack-sdk.sh --pair "$pair" --output "$export_dir"
# Keep this digest through an independent trusted channel / review record.
pin=$(sha256sum "$export_dir/manifest.json" | cut -d' ' -f1)
./tools/verify-sdk.sh --bundle "$export_dir" --manifest-sha256 "$pin"
./tools/publish-sdk.sh --bundle "$export_dir" --manifest-sha256 "$pin"
```

The last command is a dry run. After reviewing the actual archive contents, provenance, licenses, secret exclusions and digest, an authorized operator can stage a draft release with:

```sh
./tools/publish-sdk.sh --bundle "$export_dir" --manifest-sha256 "$pin" \
    --upload-draft --reviewed-redistribution
```

No overwrite/clobber is requested; an existing release must be inspected rather than reused. The metadata commit is inferred from the local git checkout or explicitly supplied with `--metadata-revision <full-sha>` (an operator provenance assertion, not a proof of clean git state). Ensure the tracked pair metadata is clean and current before export. The source pair is not mutated. The archive supports regular files, directories and links that resolve inside the pair, including absolute links inside the exact recorded prefix; reject special files, escaping/dangling/ambiguous links, unsafe modes and different paths rather than silently rewriting them. Hardlinked file contents are archived separately as ordinary files. Extracted reference payload permissions are preserved; immutability remains an operational contract (use a read-only lower layer, never boot it in place).

To qualify on an independent Linux host with the exact prefix prepared, use a separately obtained and reviewed digest. A draft may require an authorized GitHub session; alternatively transfer the candidate export privately for the restore check.

```sh
# On an independent host, the required parent must already be prepared.
./tools/restore-sdk.sh --release "$release_tag" --manifest-sha256 "$pin" \
    --download-dir "$registered_workspace" --destination "$required_prefix"
# Alternatively: replace --release and --download-dir with --bundle "$export_dir".
# For a local retained bundle:
./tools/verify-sdk.sh --bundle "$export_dir" --manifest-sha256 "$pin" \
    --installed "$required_prefix"
```

The restore tool rejects a different canonical prefix, an existing destination, a mismatched manifest/archive/file hash, invalid members and an incompatible Linux/glibc packaging-host baseline. The observed packaging glibc version is a conservative lower bound, not a proven minimal ABI. It verifies the exact payload, not dynamic library availability or execution. It has no rebuild fallback and does not create/change `current`. Archive SHA-256 pins authenticate nothing by themselves unless the manifest digest was obtained independently from a trusted review record.

Only after the candidate restore and native smoke/qualification evidence is accepted and the user approves publication should an authorized operator publish the draft (e.g. `gh release edit "$release_tag" --repo JJDSNT/aros-sdk --draft=false`). Record its manifest digest with the pair. Ordinary CI jobs have read-only permissions and cannot publish.

### Local test evidence (2026-12-18)

`python3 tests/test_sdk_distribution.py` passed **15 synthetic tests** on Linux x86-64 / Python 3.12.16. Tests include round-trip packaging, verification and exact-prefix restoration; relative/internal absolute symlinks; corruption of manifest/archive/payload; archive traversal, mismatched symlink and symlink-parent refusal; qualified hash drift; no overwrite or relocation; simulated GitHub release download and dry-run/explicit draft upload (fake `gh`, no network writes). Workflow YAML was parsed and shell entry points passed syntax validation. The automatically triggered [GitHub Actions run 50253981822](https://github.com/JJDSNT/aros-sdk/actions/runs/50253981822) for implementation commit 7b70e3427959efd1ceef012980a1dd04516c7c09 also passed the fixture-tests job on the hosted Ubuntu 24.04 runner. Its manual restore-and-link job was skipped as designed. These are fixture-level tests only: no real AROS SDK pair was available, no packages were uploaded, and no target binary was built or booted.

## Acceptance and delivery roadmap

| Gate | Deliverable | Status |
|---|---|---|
| D0 | Direction, initial target and independent distribution contract recorded in SDK policy/workflow; no binary payload yet | Documented |
| D1 | Implement reusable pack/export tooling; verify payload consistency, manifest/checksums, license/source provenance, sanitized layout and required host/prefix | Initial tooling and synthetic fixture tests passed; real payload/provenance review pending |
| D2 | Export the physically available, qualified hosted-x86_64 pair, create candidate release assets from existing binaries (no rebuild) | Blocked on access to the already-built pair |
| D3 | Implement restore tooling and run on an independent Linux host/CI: fresh download (optional exact-key cache later), fail-closed checksum/ABI/path checks, compiler/SDK/smoke build and hosted boot plus native execution | Initial tooling + manual compile/link workflow implemented; real SDK restore, cache acceleration and native runtime pending |
| D4 | Publish verified versioned release and durable manifest, document consumer workflow; demonstrate two independent restore/test runs without rebuilding toolchain or SDK; preserve source and qualification evidence | Open |
| D5 | Examine distributing other qualified targets and an explicitly approved new-pair build workflow, only when needed | Deferred |

D1 and D3's tooling/fixture tests may proceed without the primary workstation; the actual export/remote target qualification needs the binaries. Use existing native project-specific qualification harnesses where appropriate, but retain a small project-agnostic smoke gate. Evidence must include SDK/toolchain/guest hashes, release identity and runner/runtime details. A host-only compile, successful upload or archive extraction is not native runtime qualification.

Releasing a pair never changes `current` or the integrated qualification policy. Earlier binary releases are retained as durable reproducibility inputs while needed, with any remote download/storage caches treated as disposable. Record and approve any release-retention policy separately; do not remove releases needed by consumers.
