# amiga-m68k candidate pair: AROS 5728b2fb7e, GCC 6.5.0

**Qualified 2026-12-22 (Claude), not `current`.** First pair for this target. Promotion needs the user's explicit approval (POLICY section 5).

- AROS source: `5728b2fb7e2f2468d5ab8e29432a964015e9c0c7` (head of upstream master on 2026-12-22), unmodified.
- Toolchain: AROS defaults for m68k, GCC 6.5.0 and binutils 2.32 (`config/gcc_def`, `config/binutils_def`).

## Why this revision (triggers, POLICY section 2)

- Memory corruption: upstream #2437 (`0b8579c120`, merged while the first candidate was being built) keeps a reference to the pointer a monitor shows. Without it, an Amiga with the ECS chipset writes to freed memory.
- #1848 (`d1d7983f5d`): mungwall keeps the block alignment when it frees.
- A reproducible big-endian, 32-bit reference for C runtime and application work.

## Qualification

| Criterion | Evidence | Result, 2026-12-22 |
|---|---|---|
| AROS build with the pair's toolchain | `qualification/image-qualification.txt` | pass |
| Image boots, ECS and AGA | `qualification/applications.txt`, `boot.log` | pass: 10 of 10 on ECS, 6 of 6 on AGA |
| Applications, C and C++ contracts | `qualification/applications.txt` | pass on 68020, 68030 and 68040 |
| Artifact coherence | `qualification/artifacts.sha256`, `pair.json` | recorded |
| Consumer regressions | `qualification/consumers.txt` | pass: aros-mcp, library lifecycle and asynchronous calls over loopback |

## Limits

- **Floating point:** use the default (68000) code or add `-msoft-float` to `-m68020`, `-m68040` or `-m68060`. Without it, the compiler expects `double` results in the FPU register, but the AROS libraries return them in `d0/d1`: `strtod`, `sin` and `pow` give wrong values.
- **Emulator only:** tested in Amiberry, not on real hardware. 68060 and plain 68000 machines, and network boards, were not tested; TCP was tested over loopback.
- **Consumers:** Inference, WebSockets and Matter were not built with this pair. aros-kitt, never qualified on m68k, builds and runs; its own check does not pass there. Complementary evidence: `qualification/complementary-aros-kitt.txt`.
- Absolute paths are embedded: keep this directory in place.
