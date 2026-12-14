"""Interface do agente: streamlit run app.py

A tela faz o mesmo que o main.py, só que no navegador:
1. a pessoa envia a transcrição
2. o grafo roda até terminar ou até pausar no nó perguntar
3. se pausou, mostramos um formulário com as perguntas
4. as respostas voltam pro grafo com Command(resume=...)
5. no fim, mostramos as tarefas e os botões de download

O visual (cores, bordas, cards) fica no estilo.css.
"""
import os
import uuid
from html import escape
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from langgraph.types import Command

from src.agente.graph import construir_grafo

load_dotenv()
st.set_page_config(page_title="Reunião em tarefas", layout="wide")
st.markdown(f"<style>{Path('estilo.css').read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

PASTA = Path("saidas")
EXEMPLO = Path("transcricoes/teste1.txt")


# O Streamlit roda o arquivo inteiro de novo a cada clique.
# Por isso o grafo e o resultado ficam guardados no session_state,
# senão a memória do grafo (o checkpointer) seria perdida.
def comecar_de_novo():
    st.session_state.app = construir_grafo()
    st.session_state.config = {"configurable": {"thread_id": str(uuid.uuid4())}}
    st.session_state.resultado = None
    st.session_state.perguntadas = set()  # tarefas que o agente teve que perguntar


def rodar(entrada):
    """Roda o grafo até terminar ou até o próximo interrupt."""
    with st.spinner("Lendo a reunião..."):
        st.session_state.resultado = st.session_state.app.invoke(entrada, st.session_state.config)


def cabecalho(etapa_atual, rotulo, valor):
    """Desenha o topo: título, o "ticket" com o resumo da etapa e as 3 etapas."""
    nomes = ["Enviar a reunião", "Completar o que falta", "Lista pronta"]
    etapas = ""
    for numero, nome in enumerate(nomes, start=1):
        if numero < etapa_atual:
            classe = "etapa feita"
        elif numero == etapa_atual:
            classe = "etapa atual"
        else:
            classe = "etapa"
        etapas += f'<div class="{classe}"><span class="numero">{numero}</span>{nome}</div>'

    # O HTML vai sem espaços no começo das linhas: o markdown trataria linhas indentadas como código
    st.markdown(
        '<div class="cabecalho">'
        '<div class="cabecalho-linha">'
        '<div><span class="marca">Beets Jr</span><h1>Da reunião para a lista de tarefas</h1></div>'
        f'<div class="ticket"><div class="rotulo">{rotulo}</div><div class="valor">{valor}</div></div>'
        '</div>'
        f'<div class="etapas">{etapas}</div>'
        '</div>',
        unsafe_allow_html=True,
    )


def iniciais(nome):
    return escape(nome.strip()[:1].upper() or "?")


def cards_de_tarefas(tarefas):
    """Mostra cada tarefa num card: número, descrição, quem faz e o prazo."""
    cards = ""
    for i, t in enumerate(tarefas):
        selo = '<span class="selo">completada por vocês</span>' if i in st.session_state.perguntadas else ""
        pessoa = t.get("responsavel")
        prazo = t.get("prazo")
        if pessoa:
            quem = f'<span class="inicial">{iniciais(pessoa)}</span><span class="pessoa">{escape(pessoa)}</span>'
        else:
            quem = '<span class="inicial">?</span><span class="pessoa vazio">sem responsável</span>'
        quando = f'<span class="prazo">até {escape(prazo)}</span>' if prazo else '<span class="prazo vazio">sem prazo</span>'
        cards += (
            '<article class="cartao">'
            f'<div class="cartao-topo"><span class="num">#{i + 1:02d}</span>{selo}</div>'
            f'<p class="desc">{escape(t["descricao"])}</p>'
            f'<div class="cartao-pe">{quem}{quando}</div>'
            '</article>'
        )
    st.markdown(f'<div class="grade">{cards}</div>', unsafe_allow_html=True)


if "app" not in st.session_state:
    comecar_de_novo()

if not os.getenv("GOOGLE_API_KEY"):
    cabecalho(1, "Antes de começar", "Falta a chave")
    st.error("Falta a chave do Gemini. Copie o .env.example para .env e coloque sua GOOGLE_API_KEY.")
    st.stop()

resultado = st.session_state.resultado

# Etapa 1: escolher a transcrição
if resultado is None:
    cabecalho(1, "Formatos aceitos", "txt, docx, pdf")
    with st.container(border=True, key="caixa_envio"):
        st.subheader("Enviar a reunião", anchor=False)
        arquivo = st.file_uploader("Transcrição da reunião (txt, docx ou pdf)", type=["txt", "docx", "pdf"])
        col1, col2 = st.columns([1, 3])

        if col1.button("Ler reunião", type="primary", disabled=arquivo is None):
            # A tool ler_arquivo recebe um caminho, então salvamos o upload numa pasta
            PASTA.mkdir(exist_ok=True)
            caminho = PASTA / arquivo.name
            caminho.write_bytes(arquivo.getvalue())
            rodar({"caminho_arquivo": str(caminho)})
            st.rerun()

        if col2.button("Usar reunião de exemplo"):
            rodar({"caminho_arquivo": str(EXEMPLO)})
            st.rerun()

# Etapa 2: o grafo pausou no nó perguntar (human-in-the-loop)
elif "__interrupt__" in resultado:
    perguntas = resultado["__interrupt__"][0].value
    cabecalho(2, "Tarefas incompletas", len(perguntas))

    with st.form("respostas"):
        st.subheader("Completar o que falta", anchor=False)
        st.caption("Deixe em branco o que ninguém souber. O agente pergunta de novo depois.")

        respostas = []
        for p in perguntas:
            st.session_state.perguntadas.add(p["indice"])
            faltando = []
            if p["falta_responsavel"]:
                faltando.append("responsável")
            if p["falta_prazo"]:
                faltando.append("prazo")

            st.divider()
            st.markdown(
                '<div class="pergunta">'
                f'<span class="num">#{p["indice"] + 1:02d}</span>'
                f'<span class="desc">{escape(p["tarefa"])}</span>'
                f'<span class="falta">falta {" e ".join(faltando)}</span>'
                '</div>',
                unsafe_allow_html=True,
            )
            resposta = {"indice": p["indice"]}
            col1, col2 = st.columns(2)
            if p["falta_responsavel"]:
                resposta["responsavel"] = col1.text_input("Quem faz?", key=f"resp_{p['indice']}")
            if p["falta_prazo"]:
                resposta["prazo"] = col2.text_input("Até quando?", key=f"prazo_{p['indice']}")
            respostas.append(resposta)

        if st.form_submit_button("Enviar respostas", type="primary"):
            rodar(Command(resume=respostas))
            st.rerun()

# Etapa 3: terminou, mostrar o resultado
else:
    tarefas = resultado["tarefas"]
    cabecalho(3, "Tarefas na lista", len(tarefas))
    csv = Path(resultado["arquivo_saida"])
    resumo = csv.with_name(csv.name.replace("_tarefas.csv", "_resumo.md"))

    col1, col2, col3, _ = st.columns([1, 1, 1, 2])
    col1.download_button("Baixar planilha", csv.read_bytes(), file_name=csv.name, mime="text/csv", type="primary")
    col2.download_button("Baixar resumo", resumo.read_bytes(), file_name=resumo.name, mime="text/markdown")
    if col3.button("Ler outra reunião"):
        comecar_de_novo()
        st.rerun()

    if resultado.get("pendencias"):
        st.warning(f"{len(resultado['pendencias'])} tarefa(s) ficaram sem responsável ou prazo.")

    st.subheader("Tarefas", anchor=False)
    cards_de_tarefas(tarefas)

    st.write("")
    with st.container(border=True, key="caixa_decisoes"):
        st.subheader("Decisões da reunião", anchor=False)
        decisoes = resultado.get("decisoes") or ["Nenhuma decisão registrada."]
        st.markdown("\n".join(f"- {d}" for d in decisoes))
