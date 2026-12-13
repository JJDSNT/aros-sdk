# Fluxo de trabalho dos agentes (Claude e Codex)

Vale para todo agente (Claude, Codex) e para **todo trabalho de AROS nesta máquina**, não só para o aros-matter. Isso inclui a árvore do AROS e as worktrees (`~/AROS*`), as builds (`~/aros-build-*`), os pares centrais (`~/aros-sdk`), as imagens hosted e os repositórios ligados ao AROS: aros-midihub, aros-mcp, aros-websockets, aros-inference, aros-agents, aros-pestinha, aros-bluzing e os demais. As instruções globais dos agentes (`~/.claude/CLAUDE.md` e `~/.codex/AGENTS.md`) e os `AGENTS.md` dos repositórios apontam para este documento, versionado em `~/aros-sdk` junto com a política e o registro. Objetivos: não refazer builds grandes sem necessidade e evitar que o trabalho de um agente contamine o do outro. Toolchain e SDK seguem a [política de toolchains](POLICY.md).

## Registro de espaços de trabalho

[`WORKSPACES.md`](WORKSPACES.md) lista cada worktree, build, imagem e recurso compartilhado do host, com o dono e o uso de cada um. **Consulte e atualize o registro antes de criar, trocar de branch, compilar, testar ou apagar.** Um diretório que não está no registro não tem dono conhecido: não o use e não o apague. Pergunte ao usuário.

## Regras de convivência

1. **Cada agente trabalha só nos próprios diretórios.** Nunca troque de branch numa worktree de outro agente nem rode `make` na build dele. O make aproveita um `.o` mais novo e pula o seu fonte: dois trabalhos se misturam sem nenhum aviso, como aconteceu em 2026-10-30, quando um `.o` do Codex entrou numa validação do Claude.
2. **O par central em `~/aros-sdk/<alvo>/<versão>` é somente leitura para todos.** Um par qualificado não muda mais. Um par novo ganha um diretório versionado novo, e `current` só muda depois da qualificação, com evidência no repositório.
3. **A imagem de referência (`<par>/guest/`) também é somente leitura.** Teste sempre sobre uma cópia, por exemplo com `tools/hosted-run.sh WORKDIR ...`, num `WORKDIR` próprio. O boot escreve no disco da imagem.
4. **As worktrees compartilham o `.git` de `~/AROS`.** Não apague branches, worktrees ou refs de outro agente e não rode `git worktree prune` nem `git gc --prune` sem conferir o registro. Os nomes de branch são livres, porque aparecem no upstream: o dono de cada branch fica no registro.
5. **Os recursos do host são exclusivos enquanto estão em uso.** Isso vale para as TAPs `aros0`/`aros1`, as portas fixas e o Xvfb com display fixo. Marque o recurso no registro antes de usá-lo e libere ao terminar.
6. **Diretórios novos levam o sufixo do agente:** `~/AROS-<nome>-claude`, `~/aros-build-<nome>-codex` etc. Os diretórios antigos sem sufixo valem pelo registro.

## Receita de build (por agente e por alvo)

- **Um par central qualificado por alvo**, `current`, para construir o AROS e para aplicações, conforme a política. Até a promoção do par integrado do hosted x86_64, builds do AROS usam `~/aros-sdk/hosted-x86_64/current-image` (`crosstools/` e `guest/`), um alias transitório.
- **Uma worktree base e uma build base por agente e por alvo.** Configure a build com o par:

  ```
  <worktree>/configure --target=<alvo> --with-aros-toolchain=yes \
      --with-aros-toolchain-install=<par>/crosstools --disable-crosstools \
      --with-portssources=<cache de fontes>
  ```

  O toolchain nunca é recompilado numa build de trabalho.
- **Cada trabalho entra na worktree base como branch** (`git switch <branch>`). Compile só o alvo do módulo alterado (`make kernel-bluetooth`, `make workbench-devs-AHI-...`, o alvo do teste). O make é incremental e recompila só o que difere da branch anterior.
- **Branch criada sobre uma master antiga:** para testar, aplique os commits sobre a base atual numa branch temporária. Publique só os commits novos, sem rebase, a menos que haja conflito.
- **Teste:** use uma cópia de `guest/`, com os binários do módulo copiados por cima. Não gere uma imagem nova por PR.
- **Ao terminar:** volte a worktree base para a master. Atualizar a master é `git pull` + `make` incremental.
- **Worktree e build separadas só se justificam** para trabalho simultâneo no mesmo alvo pelo mesmo agente. Registre-as e apague-as quando o trabalho for mesclado.

## Antes de rebase, commit ou push: conferir onde se está

Toda operação git que muda o histórico ou publica algo (`rebase`, `commit`, `commit --amend`, `reset`, `push`) só roda depois de confirmar três coisas. Se uma etapa anterior falhou, as que dependem dela não rodam.

1. **A worktree** é a sua e a certa para o trabalho. Confira com `git rev-parse --show-toplevel`.
2. **A branch** é a esperada. Confira com `git branch --show-current`; vazio é HEAD destacada.
3. **A troca deu certo.** O `git switch` (ou `checkout`) precisa ter terminado com sucesso. Ele falha, por exemplo, quando a branch já está em outra worktree. Depois dele, a branch e o commit (`git rev-parse HEAD`) têm que ser os esperados.

Nos comandos, ligue as etapas com `&&` e nunca com `;` ou com uma quebra de linha, para que uma falha interrompa o resto. Num roteiro, use `set -e` e confira a branch antes de agir:

```
cd <worktree> && git switch <branch> &&
  [ "$(git branch --show-current)" = <branch> ] &&
  git rebase <base>
```

Uma branch que está aberta em outra worktree é trabalhada nessa worktree, se ela for sua, ou num checkout destacado do commit dela. Nunca se força a troca.

**Por quê (2026-12-12):** um `git switch` falhou porque a branch estava aberta em outra worktree, e o `git rebase` seguinte, separado por `;`, rebaseou a branch de outro PR. Só a cópia local foi afetada, e ela foi restaurada.

## Antes de abrir ou atualizar um PR no upstream do AROS

O upstream barra o PR no Codacy (cppcheck e flawfinder). Rode a verificação na worktree da branch, contra a base do PR, antes de **cada** push:

```
cd <worktree> && bash ~/aros-sdk/tools/precodacy.sh <base> HEAD
```

- **Saída vazia = limpo.** Leia a saída direto: filtrada por `grep`, o hook do rtk já engoliu as linhas dos achados.
- **Árvore certa.** O script analisa o repositório git do diretório atual (ou o de `AROS_SRC`), nunca outra árvore. Uma análise que demora minutos indica uma base errada, ou seja, um diff enorme.
- **Ferramentas:** cppcheck 2.22, compilado em `~/tools-src/cppcheck-2.22.0` (o 2.13 do Ubuntu deixa passar achados que o Codacy pega), e flawfinder (`apt install flawfinder`).
- **O que o Codacy barra:** `strcpy`/`strncpy`/`strlen` sem limite (use `snprintf(dst, size, "%.*s", n, src)` e `strnlen()`) e condições constantes. Os commits e o teste ficam como em [POLICY.md](POLICY.md).
- **Autoteste depois de mudar o script:** rode-o num commit que o Codacy já recusou e confira que ele reporta os mesmos achados.

## Quando algo ainda não existe: como criar

Siga a ordem. Cada passo só começa depois que o anterior existe e está registrado em [WORKSPACES.md](WORKSPACES.md).

### 1. Não há par qualificado para o alvo e o uso (imagem ou aplicações)

1. Escolha a revisão: a HEAD da `upstream/master`, depois de um `git fetch`. Crie uma worktree limpa nessa revisão, inicialize os submódulos (`git submodule update --init --recursive`) e registre-a.
2. Crie o diretório versionado do par, `~/aros-sdk/<alvo>/AAAA-MM-DD-<revisão curta>-<uso>/`, e a build que vai gerá-lo. O toolchain é compilado uma única vez, por essa build, e instalado no par:

   ```
   <worktree>/configure --target=<alvo> \
       --with-aros-toolchain-install=$HOME/aros-sdk/<alvo>/<versão>/crosstools \
       --with-portssources=<cache de fontes>
   make -j<n>
   ```

   **Não** passe `--with-aros-toolchain=yes` nesta build: essa opção supõe um toolchain já instalado e falha logo na sondagem de features ("C compiler cannot create executables").
3. Qualifique no diretório definitivo, porque o par embute caminhos absolutos. Para uso imagem, a imagem precisa inicializar (no hosted, em Xvfb). Para uso aplicações, siga os controles da [política](POLICY.md): compilação, link e execução, e os contratos C++.
4. Copie a imagem limpa e o Developer para `<par>/guest/`. A cópia é a imagem de referência, somente leitura.
5. Escreva `<par>/README.md` (fontes e revisões, usos qualificados, como usar) e guarde as evidências em `<par>/qualification/`, cobrindo todos os critérios da qualificação integrada da [política](POLICY.md). Apresente os resultados e peça aprovação ao usuário. Só depois dela aponte `current` para o par. Faça o commit em `~/aros-sdk`, atualize a tabela de pares no [README](README.md) e o registro, e avise os consumidores que mantêm caches ou builds ligados ao par anterior.
6. A build que gerou o par vira a build base do agente para esse alvo (passo 2 abaixo). Ela não deve ser apagada enquanto for a base.

### 2. O agente não tem worktree e build base para o alvo

Se a build que gerou o par existe e é do agente, ela é a base. Caso contrário:

```
git -C ~/AROS worktree add --detach ~/AROS-base-<alvo>-<agente> upstream/master
git -C ~/AROS-base-<alvo>-<agente> submodule update --init --recursive
mkdir ~/aros-build-base-<alvo>-<agente> && cd ~/aros-build-base-<alvo>-<agente>
~/AROS-base-<alvo>-<agente>/configure --target=<alvo> --with-aros-toolchain=yes \
    --with-aros-toolchain-install=$HOME/aros-sdk/<alvo>/current/crosstools \
    --disable-crosstools --with-portssources=<cache de fontes>
make -j<n>
```

Esse é o único build completo da base, e ele não recompila o toolchain. No hosted x86_64, até a promoção do par integrado, use `current-image/crosstools`. Registre a worktree e a build em [WORKSPACES.md](WORKSPACES.md).

### 3. Um repositório de AROS ainda não segue este fluxo

Crie ou complete o `AGENTS.md` na raiz do repositório com um parágrafo que aponte para cá, sem copiar as regras:

> AROS toolchains, SDKs and working rules live in `~/aros-sdk` (own git repository). Follow `~/aros-sdk/POLICY.md` and `~/aros-sdk/WORKFLOW.md`; read and update `~/aros-sdk/WORKSPACES.md` before creating, switching, building in, testing with or deleting any AROS worktree, build, image or shared host resource. Work only in directories your agent owns.

Se o repositório também tem `CLAUDE.md`, ele importa o `AGENTS.md` (`@AGENTS.md`). Regras próprias do projeto continuam no `AGENTS.md` dele, mas não podem contradizer este fluxo. Se houver conflito, por exemplo um prefixo de toolchain local ou builds dentro do repositório, avise o usuário e não escolha sozinho. O tracker operacional do projeto fica no `AI_context/` dele.

### 4. Não há imagem de referência para testar

Os testes usam uma cópia de `<par>/guest/`. Se o par ainda não tem `guest/`, ele não está qualificado para uso imagem: volte ao passo 1.

## Ao concluir um trabalho

Guarde as evidências e o que for preciso para reproduzir o trabalho no repositório do projeto (o `AI_context` dele); as de um par central ficam no próprio par (`qualification/`). Quando o PR for mesclado ou fechado, remova a branch local e os diretórios temporários do trabalho e atualize o registro. Plano de limpeza em andamento: `/home/jaime/aros-matter/AI_context/research/2026-12-12-disk-audit-lean-workflow.md`.
