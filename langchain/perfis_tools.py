"""Regras das tools do agente de perfis (versao Python, usada pelo LangChain).

A MESMA regra existe em JavaScript em n8n/tools/*.js (usada pelo n8n). O contrato
comum esta em data/casos-de-teste.json e e verificado pelos dois lados.
"""
from __future__ import annotations

import json
from pathlib import Path

from langchain_core.tools import tool

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "perfis.json"


def carregar_perfis(caminho: Path = DATA_PATH) -> list[dict]:
    with open(caminho, encoding="utf-8") as arquivo:
        return json.load(arquivo)


def _norm(texto: str) -> str:
    return str(texto).strip().lower()


def _resposta_lista(perfis: list[dict]) -> str:
    ordenados = sorted(perfis, key=lambda p: p["nome"])
    return json.dumps(
        {
            "total": len(ordenados),
            "nomes": [p["nome"] for p in ordenados],
            "perfis": ordenados,
        },
        ensure_ascii=False,
    )


def filtrar_por_tecnologia_impl(tecnologia: str, perfis: list[dict] | None = None) -> str:
    base = perfis if perfis is not None else carregar_perfis()
    alvo = _norm(tecnologia)
    if not alvo:
        return json.dumps({"erro": "Informe uma tecnologia."}, ensure_ascii=False)
    return _resposta_lista([p for p in base if any(_norm(t) == alvo for t in p["tecnologias"])])


def filtrar_por_todas_tecnologias_impl(tecnologias: str, perfis: list[dict] | None = None) -> str:
    base = perfis if perfis is not None else carregar_perfis()
    alvos = [_norm(t) for t in str(tecnologias).split(",") if _norm(t)]
    if not alvos:
        return json.dumps({"erro": "Informe tecnologias separadas por virgula."}, ensure_ascii=False)
    return _resposta_lista(
        [p for p in base if all(a in [_norm(t) for t in p["tecnologias"]] for a in alvos)]
    )


def buscar_por_nome_impl(trecho: str, perfis: list[dict] | None = None) -> str:
    base = perfis if perfis is not None else carregar_perfis()
    alvo = _norm(trecho)
    if not alvo:
        return json.dumps({"erro": "Informe um trecho do nome."}, ensure_ascii=False)
    return _resposta_lista([p for p in base if alvo in _norm(p["nome"])])


def contar_por_tecnologia_impl(perfis: list[dict] | None = None) -> str:
    base = perfis if perfis is not None else carregar_perfis()
    contagem: dict[str, int] = {}
    for perfil in base:
        for tec in {_norm(t) for t in perfil["tecnologias"]}:
            contagem[tec] = contagem.get(tec, 0) + 1
    return json.dumps({"contagem": contagem}, ensure_ascii=False)


@tool
def filtrar_por_tecnologia(tecnologia: str) -> str:
    """Lista os alunos da PDA que dominam UMA tecnologia (ex.: 'Python'). Ignora maiusculas e espacos."""
    return filtrar_por_tecnologia_impl(tecnologia)


@tool
def filtrar_por_todas_tecnologias(tecnologias: str) -> str:
    """Lista os alunos que dominam TODAS as tecnologias pedidas, separadas por virgula (ex.: 'python, react')."""
    return filtrar_por_todas_tecnologias_impl(tecnologias)


@tool
def buscar_por_nome(trecho: str) -> str:
    """Busca alunos pelo nome, por qualquer trecho (ex.: 'ana'). Ignora maiusculas."""
    return buscar_por_nome_impl(trecho)


@tool
def contar_por_tecnologia() -> str:
    """Conta quantos alunos dominam cada tecnologia. Nao precisa de argumento."""
    return contar_por_tecnologia_impl()


TOOLS = [
    filtrar_por_tecnologia,
    filtrar_por_todas_tecnologias,
    buscar_por_nome,
    contar_por_tecnologia,
]
