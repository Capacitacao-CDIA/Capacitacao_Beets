"""Nós do grafo. Cada função recebe o state e devolve só o que mudou."""
from langgraph.types import interrupt

from .llm import extrair_com_gemini
from .state import EstadoReuniao
from .tools import ler_arquivo, salvar_planilha

MAX_TENTATIVAS = 3


def carregar(state: EstadoReuniao) -> dict:
    return {"transcricao": ler_arquivo.invoke({"caminho": state["caminho_arquivo"]}), "tentativas": 0}


def criar_extrair(extrator=extrair_com_gemini):
    """Fábrica para poder trocar a IA (ex.: por um falso nos testes)."""

    def extrair(state: EstadoReuniao) -> dict:
        resultado = extrator(state["transcricao"])
        return {
            "decisoes": resultado.decisoes,
            "tarefas": [t.model_dump() for t in resultado.tarefas],
        }

    return extrair


def validar(state: EstadoReuniao) -> dict:
    pendencias = [
        i for i, t in enumerate(state["tarefas"]) if not t.get("responsavel") or not t.get("prazo")
    ]
    return {"pendencias": pendencias}


def perguntar(state: EstadoReuniao) -> dict:
    """Pausa o grafo e espera a resposta de uma pessoa (human-in-the-loop)."""
    perguntas = [
        {
            "indice": i,
            "tarefa": state["tarefas"][i]["descricao"],
            "falta_responsavel": not state["tarefas"][i].get("responsavel"),
            "falta_prazo": not state["tarefas"][i].get("prazo"),
        }
        for i in state["pendencias"]
    ]
    respostas = interrupt(perguntas)  # [{"indice": 1, "responsavel": ..., "prazo": ...}]

    tarefas = [dict(t) for t in state["tarefas"]]
    for resposta in respostas:
        for campo in ("responsavel", "prazo"):
            valor = (resposta.get(campo) or "").strip()
            if valor:
                tarefas[resposta["indice"]][campo] = valor
    return {"tarefas": tarefas, "tentativas": state.get("tentativas", 0) + 1}


def salvar(state: EstadoReuniao) -> dict:
    caminho_csv = salvar_planilha.invoke(
        {
            "caminho_base": _caminho_base(state["caminho_arquivo"]),
            "tarefas": state["tarefas"],
            "decisoes": state["decisoes"],
        }
    )
    return {"arquivo_saida": caminho_csv}


def _caminho_base(caminho_arquivo: str) -> str:
    from pathlib import Path

    return str(Path("saidas") / Path(caminho_arquivo).stem)


def decidir_proximo(state: EstadoReuniao) -> str:
    """Aresta condicional: pergunta se ainda falta algo; senão salva."""
    if state["pendencias"] and state.get("tentativas", 0) < MAX_TENTATIVAS:
        return "perguntar"
    return "salvar"
