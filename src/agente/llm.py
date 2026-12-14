"""Extração com IA (Gemini, camada gratuita). Isolada aqui para ser fácil de trocar/mockar."""
import os
from typing import Optional

from pydantic import BaseModel, Field

PROMPT = """Você analisa transcrições de reuniões de uma empresa júnior.
Extraia:
- decisoes: o que foi decidido na reunião.
- tarefas: cada ação que alguém precisa fazer, com descricao, responsavel e prazo.

Regras:
- Se o responsável ou o prazo NÃO foram ditos, deixe o campo vazio (null). Nunca invente.
- Use o nome da pessoa como aparece no texto. Mantenha o prazo como foi dito ("sexta", "dia 10"). Se a pessoa disser "amanhã" e logo depois corrigir com um dia da semana ou data, use o dia da semana/data.

Transcrição:
{transcricao}
"""


class TarefaExtraida(BaseModel):
    descricao: str
    responsavel: Optional[str] = Field(default=None, description="Quem faz; null se não foi dito")
    prazo: Optional[str] = Field(default=None, description="Até quando; null se não foi dito")


class Extracao(BaseModel):
    decisoes: list[str]
    tarefas: list[TarefaExtraida]


def extrair_com_gemini(transcricao: str) -> Extracao:
    from langchain_google_genai import ChatGoogleGenerativeAI

    modelo = ChatGoogleGenerativeAI(model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"))
    return modelo.with_structured_output(Extracao).invoke(PROMPT.format(transcricao=transcricao))
