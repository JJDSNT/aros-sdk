# Registro de espaços de trabalho

Registro **de toda a máquina**, para todos os repositórios e diretórios do AROS, não só o aros-matter. Regras: [WORKFLOW.md](WORKFLOW.md). Atualize este registro **antes** de criar, trocar de branch, compilar, testar ou apagar. Dono: `claude`, `codex` ou `usuário`. Um diretório fora desta lista não tem dono conhecido: não use nem apague sem perguntar ao usuário.

Atualizado: 2026-12-12 (Claude).

## Pares centrais (somente leitura depois de qualificados)

| Caminho | Uso | Estado |
|---|---|---|
| `~/aros-sdk/hosted-x86_64/2026-12-10-gcc10.5` (`current`) | aplicações hosted x86_64 | qualificado |
| `~/aros-sdk/hosted-x86_64/2026-12-12-37ec9a91d0-image` (`current-image`) | imagem hosted x86_64, HEAD `37ec9a91d0`; `guest/` = imagem de referência | qualificado 2026-12-12 |

## Worktrees e builds base

| Dono | Alvo | Worktree | Build | Branch agora | Observação |
|---|---|---|---|---|---|
| claude | linux-x86_64 | `~/AROS-sdk-37ec9a9` | `~/aros-build-sdk-37ec9a9` | `review/bluetooth-hostname` | base de trabalho do Claude (gerou o par `current-image`); só `make` de alvos de módulo |

## Worktrees e builds temporárias

| Dono | Caminho | Trabalho | Remover quando |
|---|---|---|---|
| codex | `~/AROS-*-codex`, `~/aros-build-*-codex` (e os symlinks `*-cache-*`) | mDNS/DNS-SD, UDP6 | o Codex ou o usuário decidir |

## Recursos do host em uso

| Recurso | Dono | Desde | Para quê |
|---|---|---|---|
| (nenhum) | | | |

## Ainda sem classificação

Os demais `~/AROS-*`, `~/aros-build-*` e prefixos antigos serão classificados pela auditoria em `/home/jaime/aros-matter/AI_context/research/2026-12-12-disk-audit-lean-workflow.md`. Até lá, não use nem apague esses diretórios.
