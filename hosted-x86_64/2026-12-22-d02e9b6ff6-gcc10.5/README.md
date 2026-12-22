# hosted x86_64 pair: AROS d02e9b6ff6, GCC 10.5.0

Prepared 2026-12-22 (Claude). Promoted to `current` 2026-12-22 with the user's approval.

- AROS source: `d02e9b6ff6995d89244e7621ce4c677b41a05307` (head of upstream master on 2026-12-22), unmodified.
- Toolchain: GCC 10.5.0 and binutils 2.32, the upstream default for x86_64 at that revision. The AROS crosstools patches did not change since `37ec9a91d0`. Built once by the AROS build that produces `guest/`, because the toolchain embeds its installation path.
- Predecessor: `2026-12-12-37ec9a91d0-image`, 144 upstream commits earlier.

## Why this pair (triggers, POLICY section 2)

Priority triggers:

- Memory corruption and C runtime: upstream #2587 (`240d16aa2f`) restores the program's stdc/stdcio bindings of a retained posixc base and gives random state and path storage owners of their own. Programs with absolute startup must be relinked to get it, so the image and the SDK must come from the same build.
- C runtime: inherited descriptors stay valid across child exits (`75ad41e574`), `stat()` reports ENOTDIR (`6a232e7ab9`), `link()` and Unix paths from `readlink()` (`c034bfe2f2`), EOWNERDEAD and ENOTRECOVERABLE (`e6ee678d71`).
- Stability: lddemon no longer initialises a resident Exec would add to another list (`95565b22b6`), task.resource unwinding and iterator release (`d37cc41d9d`, `71e4c1f507`), FreeType memory pool safe for several threads (`72eef5d734`), Mesa emulated allocator bounds (`95fc679d65`).

Planned-update triggers: AROSTCP routing, DHCP and select fixes; new Zune classes (Linktext, Status, PatternGrid); AHI ALSA volume guard (`e6ff56cd37`).

Expected benefits: consumers stop building against a C runtime with known binding and lifetime defects; one coherent image and SDK for work on current upstream.

## Reference policy

The local `aros-sdk` clone could not be fast-forwarded to the published repository on 2026-12-22: 125 local commits are not published and 5 published commits (up to `aa8fefa`) are not in the clone. No history was changed. This candidate follows the published POLICY.md; its sections 1 to 6 are identical to the local copy.

## Qualification

| Criterion | Evidence | Result, 2026-12-22 |
|---|---|---|
| AROS build with the pair's toolchain | `qualification/image-qualification.txt` | pass |
| Image boots | `qualification/boot.log` | pass |
| Applications, C and C++ contracts | `qualification/qualified-pair.json`, `applications-*.txt` | pass |
| Artifact coherence | `qualification/*.sha256`, `pair.json` | recorded |
| Consumer regressions | `qualification/consumers.txt`, `consumer-*.log` | pass for Inference language, admission and reuse, and aros-kitt; voice, AVX2 and smoke-all **not run** |

Known defect, not a regression: a retained posixc base is still given to later commands, exactly as with the previous pair (upstream #2100; aros-crt `docs/r0-results.md`).

Absolute paths are embedded: keep this directory in place.
