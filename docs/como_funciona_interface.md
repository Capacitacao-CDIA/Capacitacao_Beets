# Como a interface funciona (app.py)

## A ideia

O `app.py` faz o mesmo que o `main.py`, só que no navegador. O agente (o grafo) não muda nada: a interface só chama o grafo e mostra o resultado.

| | main.py (terminal) | app.py (navegador) |
|---|---|---|
| Escolher a reunião | caminho no comando | upload do arquivo ou botão de exemplo |
| Responder o que falta | `input()` | formulário com caixas de texto |
| Ver o resultado | caminho do CSV no terminal | tabela na tela + botões de download |

## O detalhe mais importante: o Streamlit roda tudo de novo a cada clique

Toda vez que alguém clica num botão, o Streamlit executa o `app.py` inteiro do começo. Se o grafo fosse criado numa variável normal, ele seria recriado a cada clique e perderia a memória (o checkpointer), e aí não daria pra retomar depois do `interrupt`.

Por isso o grafo, o `config` (com o `thread_id`) e o último resultado ficam no `st.session_state`, que é um dicionário que o Streamlit guarda entre um clique e outro.

## As 3 telas

O arquivo é um `if / elif / else` olhando o último resultado do grafo:

1. **`resultado is None`**: ainda não rodou nada. Mostra o upload. Ao clicar em "Ler reunião", salva o arquivo em `saidas/` (a tool `ler_arquivo` recebe um caminho) e chama `rodar({"caminho_arquivo": ...})`.
2. **`"__interrupt__" in resultado`**: o grafo pausou no nó `perguntar`. Mostra um formulário com uma caixa pra cada coisa que falta. Ao enviar, chama `rodar(Command(resume=respostas))`, igual ao `main.py`.
3. **senão**: o grafo chegou no `salvar`. Mostra as decisões, a tabela (lida do CSV que a tool salvou) e os botões de baixar a planilha e o resumo.

Depois de cada `rodar(...)` vem `st.rerun()`, que redesenha a tela já com o resultado novo.

## Funções

- `comecar_de_novo()`: cria um grafo novo e um `thread_id` novo (um `uuid`), e zera o resultado. É chamada na primeira vez e no botão "Ler outra reunião".
- `rodar(entrada)`: chama `app.invoke(entrada, config)` e guarda o resultado. Roda até terminar ou até o próximo `interrupt`.

## Funções de visual

- `cabecalho(etapa_atual, rotulo, valor)`: monta o topo em HTML: o título, o "ticket" amarelo com um resumo da etapa (ex.: "Tarefas incompletas: 2") e as 3 etapas em pílulas. A etapa atual fica amarela, as anteriores ficam cinza.
- `cards_de_tarefas(tarefas)`: monta um card por tarefa, com número, descrição, a inicial e o nome de quem faz, e o prazo. Se o agente teve que perguntar sobre aquela tarefa (guardada em `perguntadas`), aparece o selo "completada por vocês".
- O `escape()` evita que um texto da reunião quebre o HTML.

Essas funções usam `st.markdown(..., unsafe_allow_html=True)`, que deixa colocar HTML na página. O HTML vai sem espaço no começo das linhas porque o markdown trata linha indentada como bloco de código.

## Onde fica o visual

- `.streamlit/config.toml`: as cores base do Streamlit.
- `estilo.css`: o resto. O `app.py` lê esse arquivo e coloca na página dentro de uma tag `<style>`.
  - As cores ficam no topo do CSS (`--tinta`, `--destaque` etc.). Pra trocar uma cor, muda só ali.
  - O estilo usa bordas grossas e uma sombra "dura" (`box-shadow: 4px 4px 0`), sem desfoque.
  - As caixas: cada `st.container` tem uma `key` começando com `caixa`. O Streamlit transforma isso numa classe `st-key-caixa...`, e o CSS desenha a borda e a sombra nelas.
  - As fontes (Bricolage Grotesque nos títulos e DM Sans no texto) vêm do Google Fonts. Sem internet, o navegador usa a fonte padrão e o resto continua igual.
