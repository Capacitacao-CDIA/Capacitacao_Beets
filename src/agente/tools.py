"""Tools do agente: ler a transcrição e salvar a planilha/resumo."""
from pathlib import Path

import pandas as pd
from langchain_core.tools import tool


def _ler_docx(caminho: Path) -> str:
    from docx import Document

    return "\n".join(p.text for p in Document(str(caminho)).paragraphs)


def _ler_pdf(caminho: Path) -> str:
    from pypdf import PdfReader

    return "\n".join(pagina.extract_text() or "" for pagina in PdfReader(str(caminho)).pages)


@tool
def ler_arquivo(caminho: str) -> str:
    """Lê o texto de uma transcrição de reunião (.txt, .docx ou .pdf)."""
    arquivo = Path(caminho)
    if not arquivo.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho}")
    leitores = {".txt": lambda p: p.read_text(encoding="utf-8"), ".docx": _ler_docx, ".pdf": _ler_pdf}
    leitor = leitores.get(arquivo.suffix.lower())
    if leitor is None:
        raise ValueError(f"Formato não suportado: {arquivo.suffix} (use txt, docx ou pdf)")
    return leitor(arquivo)


@tool
def salvar_planilha(caminho_base: str, tarefas: list[dict], decisoes: list[str]) -> str:
    """Salva a lista de tarefas em CSV e o resumo da reunião em Markdown.

    Retorna o caminho do CSV gerado.
    """
    base = Path(caminho_base)
    base.parent.mkdir(parents=True, exist_ok=True)

    csv = base.with_name(base.name + "_tarefas.csv")
    pd.DataFrame(tarefas, columns=["descricao", "responsavel", "prazo"]).rename(
        columns={"descricao": "Tarefa", "responsavel": "Responsável", "prazo": "Prazo"}
    ).to_csv(csv, index=False, encoding="utf-8-sig")

    linhas = ["# Resumo da reunião", "", "## Decisões"]
    linhas += [f"- {d}" for d in decisoes] or ["- (nenhuma decisão registrada)"]
    linhas += ["", "## Tarefas"]
    for t in tarefas:
        linhas.append(f"- {t['descricao']} — **{t.get('responsavel') or 'sem responsável'}**, prazo: {t.get('prazo') or 'sem prazo'}")
    base.with_name(base.name + "_resumo.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")

    return str(csv)
