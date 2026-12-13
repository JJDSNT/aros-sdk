# Política de manutenção de toolchains e SDKs AROS

## Um conjunto ativo por arquitetura e target

A pasta dedicada é a fonte compartilhada de compiladores e SDKs para toda a engenharia AROS desta estação, não só para um projeto. Na estação atual ela é `~/aros-sdk`. Cada target tem um único `current`, o par ativo, qualificado ao mesmo tempo para construir o AROS e para desenvolver e executar aplicações. A distinção entre esses usos fica nos critérios e nas evidências de qualificação, não em referências correntes separadas. Pares anteriores ficam disponíveis para reproduzir evidências e para rollback, mas não são ambientes paralelos de desenvolvimento corrente. Pares candidatos existem só durante a qualificação.

Os consumidores usam o contrato do par: `bin/` (entradas do compilador, que fixam o SDK), `crosstools/` (o toolchain, para configurar builds do AROS) e `guest/` (imagem de referência e Developer). Não dependem de outros caminhos internos.

`current-image` é uma condição transitória (2026-12): existiu porque o par de aplicações (`2026-12-10-gcc10.5`) não gerava imagem. Na promoção do par integrado ele passa a apontar para o mesmo par que `current`, e é removido quando nenhum consumidor o citar. Registre a revisão do AROS e da toolchain, as versões, os hashes, os comandos de construção, os caminhos efetivamente selecionados pelo driver e o resultado dos controles. Use o diretório da revisão para identificar cada build.

Acompanhe a master upstream. Prepare cada substituição com upstream confirmado e fontes verificadas. Qualifique no destino definitivo antes de promover, pois GCC, collect-aros e SDK podem conter caminhos absolutos. A qualificação é integrada: um par só vira `current` depois de demonstrar, com evidência em `<par>/qualification/`:

1. Construção do próprio AROS com o toolchain do par, gerando headers, runtimes e a imagem de `guest/`.
2. Inicialização da imagem gerada.
3. Compilação, link e execução de aplicações no alvo, com os contratos C e C++ disponíveis.
4. Coerência entre toolchain, SDK, headers e runtimes (hashes dos artefatos que o driver seleciona).
5. Regressões representativas dos projetos consumidores. São evidência complementar: nenhum projeto vira dependência obrigatória da política.
6. Aprovação explícita do usuário para a promoção, depois de apresentados os resultados.

Cada uso tem critérios e evidências próprios mesmo quando os binários são os mesmos. Os targets `amiga-m68k` e `emu68-m68k` têm critérios de execução diferentes.

## Migração e descarte

1. Levante consumidores, configurações geradas, symlinks, scripts e dependências do prefixo anterior.
2. Reconfigure cada consumidor que tenha substituto qualificado. Use as opções originais de configuração e o prefixo novo. Refaça a análise de dependências e os controles relevantes antes de retomar trabalho.
3. Atualize `current` após validação e aprovação. Use o caminho versionado na configuração da build. Um refresh de headers deve ser acompanhado dos runtimes correspondentes.
4. Quando não houver consumidores ou dependências técnicas, remova as cópias substituídas e os intermediários regeneráveis. Preserve em Git as referências, receitas, hashes e evidências. Uma retenção temporária requer motivo verificável, como dependência ativa ou substituição ainda sem qualificação.

O perfil de aplicação hosted x86_64 está em `~/aros-sdk/hosted-x86_64/current`. O controle em `/home/jaime/aros-matter/tests/sdk-cxx/` rejeita o par incompatível que motivou esta política. Os demais targets seguem o mesmo procedimento de promoção. Inventário e estado da regularização até 2026-12-12: `/home/jaime/aros-matter/AI_context/evidence/sdk-maintenance/README.md`. Fluxo de trabalho dos agentes: [WORKFLOW.md](WORKFLOW.md).
