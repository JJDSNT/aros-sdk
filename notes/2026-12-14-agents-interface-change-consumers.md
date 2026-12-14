# Coordination: agents.library interface change after SE1 R1 (consumers in aros-inference and aros-pestinha)

Status: informational (closed), recorded 2026-12-14 by Claude (aros-agents SE1 session) at the
owner's request. **No other agent's workspace was modified.** Owner policy:
API and ABI are not frozen; affected consumers are rebuilt and requalified,
and historical pinned qualification sets stay intact as evidence.

## Change

aros-agents `main` (SE1 R1) appends `AgentCogAccounting` to the D3 vector
table at offset 32. In the optional D4 build the MCP vectors move from 32–37
to 33–38. Versions: v3 build 3.1, v4 build 4.1. Clients built against
headers generated before this change must be rebuilt to use a library built
after it. The pinned D4/E5 set (aros-agents `4e9bdb9`, agents.library v4
`554114248ce0…`) is unchanged and stays reproducible as it is.

## Consumers checked by aros-agents (read-only exports, own build directory)

| Consumer | Done in aros-agents | Downstream (own cycle, not a blocker) |
|---|---|---|
| aros-inference `tests/e5/overlap.c` (`e5overlap`) at `cb054ee` | rebuilt with `tests/e5/build-clients.sh` against the 4.1 SDK; ran with the pinned mcp.library and server; `verify-logs.py` passed | when E5 is next reproduced against a current agents.library, rebuild with the current SDK; the closed E5 record stays valid for its pins |
| aros-pestinha `tests/cognition/native.c` (P3) at `36c6bbb` | compiles with `-Wall -Wextra -Werror` against the 4.1 headers; uses D3 vectors only, offsets unchanged | runtime check with its private prepared data, by its owner |
| aros-mcp local `build/d4-*`, `build/e5-run` (untracked) | pinned binaries bound read-only; not modified | none required; historical material |

Record and evidence: aros-agents `docs/d4-qualification.md`
(post-acceptance section) and `AI_context/evidence/se1/d4-requal/`.

Owner clarification (2026-12-14): each consuming project adapts to and
qualifies against evolving Agents interfaces during its own next
development iteration. This note is information, not a follow-up or a
blocker for any project.

## Later change: SE1 A4.4 (accepted 2026-12-14)

aros-agents `main` (`3748b19`, accepted with SE1 at `310199b`) appends
`AgentCogSize` (33) and `AgentCogConsume` (34); in the D4 build the MCP
vectors move to 35–40. Versions: v2 2.1, v3 3.2, v4 4.2.
`AgentAsyncLimits`, `AgentCognitiveResult` and `AgentCognitiveAccounting`
changed layout. Agents-owned D4 clients were rebuilt and requalified;
aros-inference E5 and aros-pestinha were not rebuilt or run and adapt in
their own next iteration. Information only, not a follow-up or blocker.
