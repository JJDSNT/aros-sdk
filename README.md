# ~/aros-sdk: toolchains, SDKs e regras de trabalho do AROS

Pasta central e agnóstica de projeto. Todo trabalho de AROS nesta máquina, em qualquer repositório e por qualquer agente (Claude, Codex) ou pessoa, usa os compiladores e SDKs daqui e segue as regras daqui. Este repositório git versiona só texto: regras, receitas, READMEs, wrappers e evidências de qualificação. Binários e imagens ficam fora (`.gitignore`).

| Arquivo | Conteúdo |
|---|---|
| [POLICY.md](POLICY.md) | política de toolchains e SDKs: um conjunto ativo por alvo, qualificação, migração e descarte |
| [WORKFLOW.md](WORKFLOW.md) | fluxo de trabalho: build incremental, uma base por agente e alvo, convivência entre agentes |
| [WORKSPACES.md](WORKSPACES.md) | registro de quem usa cada worktree, build, imagem e recurso do host. **Consulte e atualize antes de agir.** |

## Estrutura

```
~/aros-sdk/
  <alvo>/                      hosted-x86_64, amiga-m68k, emu68-m68k, raspi-aarch64, ...
    current -> <versão>        o único par ativo: constrói o AROS e serve às aplicações
                               (muda só depois da qualificação integrada e da aprovação)
    <versão>/                  AAAA-MM-DD-<revisão>[-<sufixo>], nunca alterado depois de qualificado
      README.md                fontes (revisões), usos qualificados e como usar
      crosstools/              o toolchain (fora do git); o par 2026-12-10 usa gcc/ + binutils/
      bin/                     entradas do compilador; wrappers que fixam o SDK (no git)
      guest/                   imagem de referência e Developer (SDK) do par (fora do git; somente leitura)
      qualification/           evidências: logs, hashes, qualified-pair.json (texto no git)
```

O caminho tem caminhos absolutos embutidos: um par é qualificado no diretório definitivo e nunca é movido.

## Pares

| Alvo | Versão | Uso | Estado |
|---|---|---|---|
| hosted-x86_64 | `2026-12-10-gcc10.5` (`current`) | aplicações | qualificado |
| hosted-x86_64 | `2026-12-12-37ec9a91d0-image` (`current-image`) | geração de imagem e testes contra `guest/`; candidato a `current` | imagem qualificada 2026-12-12; qualificação integrada em andamento (contratos C++ passaram 2026-12-13) |

`current-image` é transitório: aponta para o par que gera imagem enquanto o par integrado não é promovido a `current` (ver [POLICY.md](POLICY.md)). Pares anteriores ficam para reprodução e rollback.

Antes de 2026-12-12 o histórico da regularização ficava no aros-matter (`AI_context/evidence/sdk-maintenance/`).
