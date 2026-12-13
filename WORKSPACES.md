# Registro de espaços de trabalho

Registro **de toda a máquina**, para todos os repositórios e diretórios do AROS, não só o aros-matter. Regras: [WORKFLOW.md](WORKFLOW.md). Atualize este registro **antes** de criar, trocar de branch, compilar, testar ou apagar. Dono: `claude`, `codex` ou `usuário`. Um diretório fora desta lista não tem dono conhecido: não use nem apague sem perguntar ao usuário.

Atualizado: 2026-12-13 (Claude).

## Pares centrais (somente leitura depois de qualificados)

| Caminho | Uso | Estado |
|---|---|---|
| `~/aros-sdk/hosted-x86_64/2026-12-10-gcc10.5` (`current`) | aplicações hosted x86_64 | qualificado |
| `~/aros-sdk/hosted-x86_64/2026-12-12-37ec9a91d0-image` (`current-image`) | imagem hosted x86_64, HEAD `37ec9a91d0`; `guest/` = imagem de referência | qualificado 2026-12-12 para imagem; Claude qualifica o uso aplicações (2026-12-13): só acrescenta `bin/` com wrappers e `qualification/applications/`, sem alterar binários; `current` não muda sem o usuário |

## Worktrees e builds base

| Dono | Alvo | Worktree | Build | Branch agora | Observação |
|---|---|---|---|---|---|
| claude | linux-x86_64 | `~/AROS-sdk-37ec9a9` | `~/aros-build-sdk-37ec9a9` | `review/arostcp-rx-recovery` (B3, publicada no PR #2717; sobre `upstream/master` `bf15aedc01`); as branches do #2709 e do #2712 estão publicadas | base de trabalho do Claude (gerou o par `current-image`); só `make` de alvos de módulo |

## Worktrees e builds temporárias

| Dono | Caminho | Trabalho | Remover quando |
|---|---|---|---|
| claude | `~/AROS-b32` | branch do #2451 (`review/arostcp-timers-test`, aberta aqui) | o #2451 ser mesclado ou fechado; preservada também pela auditoria de disco |
| codex | `~/AROS-*-codex`, `~/aros-build-*-codex` (e os symlinks `*-cache-*`) | mDNS/DNS-SD, UDP6 | o Codex ou o usuário decidir |

## Recursos do host em uso

| Recurso | Dono | Desde | Para quê |
|---|---|---|---|

## Ainda sem classificação

Os demais `~/AROS-*`, `~/aros-build-*` e prefixos antigos serão classificados pela auditoria em `/home/jaime/aros-matter/AI_context/research/2026-12-12-disk-audit-lean-workflow.md`. Até lá, não use nem apague esses diretórios.

## Removidos (2026-12-12, auditoria de disco, grupo G1: PR mesclado)

Worktrees removidas (as branches ficam em `~/AROS`): AROS-b46, -b79, -b80, -b81, -build, -pr2218, -pr2258, -b29, -reopen, -tw13, -dnsans, -net, -ipv6, aros-xstate. Builds removidas: aros-build-b46-*, -b79-*, -b80-m68k, -b81-hosted, -nomesa-hosted, -b30*, -pr2218-hosted, -pr2258-hosted, -ipv6-m68k-claude, aros-xstate-build. De `aros-build-ipv6-hosted` e `aros-build-ipv6-hosted-claude` resta só `bin/Sources`, um link para `~/aros-sdk/ports-sources`, porque outras configurações ainda citam esse caminho.
