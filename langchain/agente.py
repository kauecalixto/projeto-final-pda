"""Agente de perfis da PDA em LangChain (versao portada do workflow do n8n)."""
from __future__ import annotations

import os

from langchain.agents import create_agent

from perfis_tools import TOOLS
from prompt import SYSTEM_PROMPT

MODELO_PADRAO = "openai/gpt-oss-120b"
# Cada volta (modelo + tool) gasta 2 passos do grafo: 12 passos = no maximo 6 voltas, igual ao maxIterations=6 do n8n.
LIMITE_DE_PASSOS = 12


def criar_modelo_groq(nome: str | None = None):
    """Modelo real (Groq free tier). Exige GROQ_API_KEY no ambiente."""
    if not os.environ.get("GROQ_API_KEY"):
        raise RuntimeError("Defina GROQ_API_KEY no ambiente para usar o modelo real.")
    from langchain_groq import ChatGroq

    return ChatGroq(model=nome or os.environ.get("AI_MODEL") or MODELO_PADRAO, temperature=0)


def criar_agente(modelo=None):
    """Monta o agente. Em teste, passe um modelo falso; em producao, o ChatGroq."""
    return create_agent(model=modelo or criar_modelo_groq(), tools=TOOLS, system_prompt=SYSTEM_PROMPT)


def perguntar(agente, pergunta: str) -> dict:
    """Roda uma pergunta e devolve a resposta final e as tools chamadas (para auditoria)."""
    resultado = agente.invoke(
        {"messages": [{"role": "user", "content": pergunta}]},
        config={"recursion_limit": LIMITE_DE_PASSOS},
    )
    mensagens = resultado["messages"]
    chamadas = [c["name"] for m in mensagens for c in (getattr(m, "tool_calls", None) or [])]
    return {"resposta": mensagens[-1].content, "tools_chamadas": chamadas}


if __name__ == "__main__":
    import sys

    pergunta = " ".join(sys.argv[1:]) or "Quem sabe Python e React ao mesmo tempo?"
    saida = perguntar(criar_agente(), pergunta)
    print("Tools:", saida["tools_chamadas"])
    print(saida["resposta"])
