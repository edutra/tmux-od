# tmux-od

Abra o explorador de arquivos gráfico no diretório atual do painel do tmux.

Pressione **prefix → o → d**, em sequência. Por padrão, o prefix é `Ctrl+b`
e o explorador é o **Thunar**. A pasta acompanha as mudanças feitas com `cd`
no painel ativo, em vez de usar a pasta inicial da sessão.

## Requisitos

- Linux com sessão gráfica acessível pelo servidor tmux.
- tmux 3.2 ou superior e Bash.
- Thunar instalado ou outro explorador configurado que aceite `-- DIRETÓRIO`.

O explorador executa na máquina do servidor tmux. Em uma sessão SSH, ele não
abre automaticamente uma janela no computador cliente.

## Instalação com TPM

Adicione antes da linha que inicializa o [TPM](https://github.com/tmux-plugins/tpm):

```tmux
set -g @plugin 'edutra/tmux-od'
```

Recarregue sua configuração e pressione **prefix → I** (i maiúsculo) para instalar.

## Instalação manual

```sh
git clone https://github.com/edutra/tmux-od.git ~/.config/tmux/plugins/tmux-od
```

Adicione ao final da configuração do tmux:

```tmux
run-shell '~/.config/tmux/plugins/tmux-od/od.tmux'
```

Recarregue usando o caminho do seu arquivo, por exemplo:

```sh
tmux source-file ~/.config/tmux/tmux.conf
```

## Configuração

Para escolher outro executável, configure uma opção global:

```tmux
set -g @od-explorer 'dolphin'
```

A opção aceita um nome no `PATH` ou o caminho completo de um executável,
inclusive com espaços. Não aceita argumentos adicionais nem comandos shell.
Sem configuração, ou com valor vazio, usa `thunar`. A opção é consultada
a cada abertura. Falhas são informadas na linha de mensagens do tmux.

## Atalhos

| Sequência | Ação |
| --- | --- |
| prefix → o → d | Abre a pasta do painel ativo no explorador |
| prefix → o → o | Seleciona o próximo painel |
| prefix → o → Escape | Cancela |
| prefix → o → outra tecla | Cancela e descarta a tecla |

O plugin substitui o atalho padrão `prefix → o` por uma sequência. A troca
de painel passa a ser `prefix → o → o`. `prefix → E` continua com sua função
original. Depois da ação ou cancelamento, as teclas voltam ao modo normal.

## Remoção

Remova a declaração do plugin (ou o `run-shell` da instalação manual).
Para remover os atalhos da sessão atual e restaurar o padrão:

```sh
tmux unbind-key -a -T tmux-od
tmux bind-key o select-pane -t :.+
tmux set-option -gu @od-explorer
```

## Verificação

```sh
bash -n od.tmux scripts/open-directory.sh
python3 -B tests/test_plugin.py
```

Os testes usam um servidor tmux isolado e um explorador simulado; não abrem
janelas nem alteram os atalhos do servidor em uso.

## Licença

MIT.
