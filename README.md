# Agente: reunião → tarefas

Projeto de validação da capacitação da EJ (Beets). Um agente em **LangGraph** que lê a transcrição de uma reunião e devolve a lista de tarefas com responsável e prazo. Se faltar algo, ele **pergunta pra gente** antes de fechar a lista.

## O problema
Combinamos muita coisa nas reuniões, mas depois ninguém lembra quem ia fazer o quê, ou fica tarefa sem dono e sem prazo.

## Como funciona
```
carregar → extrair → validar ─┬─ tem pendência → perguntar ─┐
                 ▲            │                             │
                 │            └─ sem pendência → salvar → fim
                 └──────────────────────────────────────────┘ (loop)
```

| Nó | O que faz | Usa |
|---|---|---|
| `carregar` | abre a transcrição (txt, docx ou pdf) | tool `ler_arquivo` |
| `extrair` | separa decisões e tarefas | IA (Gemini) |
| `validar` | marca tarefas sem responsável ou prazo | Python |
| `perguntar` | pausa e pergunta o que falta | human-in-the-loop (`interrupt`) |
| `salvar` | gera o CSV e o resumo em Markdown | tool `salvar_planilha` |

**State** (`src/agente/state.py`): `transcricao`, `decisoes`, `tarefas`, `pendencias`, `tentativas`, `arquivo_saida`.
**Aresta condicional**: depois de `validar`, se há pendência vai para `perguntar` (e volta a `validar`); senão vai para `salvar`. Depois de 3 rodadas sem resposta, salva mesmo assim e avisa quantas tarefas ficaram em aberto (evita loop infinito).

Requisitos atendidos: state próprio, 5 nós, aresta condicional, 2 tools. Bônus: loop e human-in-the-loop.

## Como rodar
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # coloque sua GOOGLE_API_KEY (gratuita)
python main.py transcricoes/teste1.txt
```
Ou, pela interface no navegador:
```bash
streamlit run app.py
```
Lá você envia a transcrição, responde o que faltar e baixa a planilha e o resumo.

Os resultados saem em `saidas/<nome>_tarefas.csv` e `saidas/<nome>_resumo.md`.

Testes (não precisam de chave, usam uma IA falsa):
```bash
pytest
```

## Estrutura
```
main.py              CLI (terminal)
app.py               interface no navegador (Streamlit)
src/agente/          state, nós, tools, llm e grafo
transcricoes/        reuniões de exemplo
tests/               testes do grafo
docs/                entrega parcial (PDF)
```

## Ideias futuras
- Puxar a transcrição direto do Google Meet (depende do e-mail da Beets).
