from langgraph.types import Command

from src.agente.graph import construir_grafo
from src.agente.llm import Extracao, TarefaExtraida


def extrator_falso(_texto):
    return Extracao(
        decisoes=["Refazer o site da Beets"],
        tarefas=[
            TarefaExtraida(descricao="Fazer o layout", responsavel="Ana", prazo="sexta"),
            TarefaExtraida(descricao="Falar com o cliente da clínica"),
        ],
    )


def test_loop_pergunta_e_salva(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    arq = tmp_path / "r.txt"
    arq.write_text("texto qualquer", encoding="utf-8")
    app = construir_grafo(extrator_falso)
    cfg = {"configurable": {"thread_id": "t"}}

    r = app.invoke({"caminho_arquivo": str(arq)}, cfg)
    assert r["__interrupt__"][0].value[0]["indice"] == 1  # perguntou da tarefa 2

    r = app.invoke(Command(resume=[{"indice": 1, "responsavel": "Pedro", "prazo": "segunda"}]), cfg)
    assert "__interrupt__" not in r
    assert r["pendencias"] == []
    csv = (tmp_path / "saidas" / "r_tarefas.csv").read_text(encoding="utf-8-sig")
    assert "Pedro" in csv and "segunda" in csv


def test_resposta_vazia_repete_a_pergunta(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    arq = tmp_path / "r.txt"
    arq.write_text("x", encoding="utf-8")
    app = construir_grafo(extrator_falso)
    cfg = {"configurable": {"thread_id": "t"}}

    app.invoke({"caminho_arquivo": str(arq)}, cfg)
    r = app.invoke(Command(resume=[{"indice": 1, "responsavel": "", "prazo": ""}]), cfg)
    assert "__interrupt__" in r  # continua perguntando
