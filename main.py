"""CLI: python main.py transcricoes/reuniao_site.txt"""
import sys
from pathlib import Path

from dotenv import load_dotenv
from langgraph.types import Command

from src.agente.graph import construir_grafo


def perguntar_no_terminal(perguntas: list[dict]) -> list[dict]:
    print("\nFaltam informações. Responda (Enter deixa em branco):")
    respostas = []
    for p in perguntas:
        print(f"\n→ {p['tarefa']}")
        resposta = {"indice": p["indice"]}
        if p["falta_responsavel"]:
            resposta["responsavel"] = input("  Quem faz? ")
        if p["falta_prazo"]:
            resposta["prazo"] = input("  Até quando? ")
        respostas.append(resposta)
    return respostas


def main(caminho: str) -> None:
    load_dotenv()
    if not Path(caminho).exists():
        sys.exit(f"Arquivo não encontrado: {caminho}\nColoque a transcrição em transcricoes/ e use o caminho a partir da pasta do projeto.")
    app = construir_grafo()
    config = {"configurable": {"thread_id": caminho}}

    resultado = app.invoke({"caminho_arquivo": caminho}, config)
    while "__interrupt__" in resultado:
        perguntas = resultado["__interrupt__"][0].value
        resultado = app.invoke(Command(resume=perguntar_no_terminal(perguntas)), config)

    print(f"\nPronto! Planilha salva em: {resultado['arquivo_saida']}")
    ainda_pendentes = resultado.get("pendencias")
    if ainda_pendentes:
        print(f"Atenção: {len(ainda_pendentes)} tarefa(s) seguem sem responsável ou prazo.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Uso: python main.py <arquivo_da_transcricao>")
    main(sys.argv[1])
