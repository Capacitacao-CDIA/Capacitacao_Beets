from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from .nodes import carregar, criar_extrair, decidir_proximo, perguntar, salvar, validar
from .state import EstadoReuniao


def construir_grafo(extrator=None):
    """carregar -> extrair -> validar -> (pendência? perguntar -> validar | salvar)."""
    extrair = criar_extrair(extrator) if extrator else criar_extrair()

    g = StateGraph(EstadoReuniao)
    g.add_node("carregar", carregar)
    g.add_node("extrair", extrair)
    g.add_node("validar", validar)
    g.add_node("perguntar", perguntar)
    g.add_node("salvar", salvar)

    g.add_edge(START, "carregar")
    g.add_edge("carregar", "extrair")
    g.add_edge("extrair", "validar")
    g.add_conditional_edges("validar", decidir_proximo, {"perguntar": "perguntar", "salvar": "salvar"})
    g.add_edge("perguntar", "validar")  # o loop
    g.add_edge("salvar", END)

    # O checkpointer é o que permite pausar no interrupt() e retomar depois.
    return g.compile(checkpointer=MemorySaver())
