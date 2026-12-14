from typing import Optional, TypedDict


class Tarefa(TypedDict):
    descricao: str
    responsavel: Optional[str]
    prazo: Optional[str]


class EstadoReuniao(TypedDict, total=False):
    caminho_arquivo: str  # entrada: onde está a transcrição
    transcricao: str  # o texto da reunião
    decisoes: list[str]  # o que foi decidido
    tarefas: list[Tarefa]  # descrição, responsável e prazo
    pendencias: list[int]  # índices das tarefas sem responsável ou prazo
    tentativas: int  # quantas rodadas de perguntas já foram feitas
    arquivo_saida: str  # onde a lista final foi salva
