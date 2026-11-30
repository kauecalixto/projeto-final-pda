# Agente de Perfis da PDA — Projeto Final

Agente que responde perguntas sobre perfis de alunos da PDA, com 4 tools, em **n8n** e em **LangChain**.
É também a demonstração integrada de 4 estágios de maturidade (Assisted Developer → Context Orchestrator → Agentic Orchestrator → Harness/Loop Engineer):
**leia [`docs/ESCOPO-PROJETO-FINAL.md`](docs/ESCOPO-PROJETO-FINAL.md)** e as provas em [`docs/EVIDENCIAS.md`](docs/EVIDENCIAS.md).

> Os 10 perfis de `data/perfis.json` são **fictícios**.

## As 4 tools
`filtrar_por_tecnologia` · `filtrar_por_todas_tecnologias` · `buscar_por_nome` · `contar_por_tecnologia`

## Rodar
```bash
# testes (sem chave, sem rede)
python -m venv .venv && .venv/Scripts/python -m pip install -r requirements.txt   # Linux/macOS: .venv/bin/python
python -m pytest -q langchain/tests
node scripts/testar_tools_js.mjs

# n8n (Docker) com o agente pronto — precisa de uma chave gratuita do Groq
GROQ_API_KEY=... bash scripts/subir_n8n.sh
curl -X POST http://localhost:5678/webhook/perfis-agent -H 'Content-Type: application/json' -d '{"pergunta":"Quem sabe Python e React?"}'

# versão LangChain com o modelo real
GROQ_API_KEY=... python langchain/agente.py "Quem sabe Python e React?"

# avaliar o agente real (6 perguntas)
GROQ_API_KEY=... python scripts/avaliar.py --alvo langchain
python scripts/avaliar.py --alvo n8n
```

## Estrutura
- `data/` perfis fictícios, contrato das tools (`casos-de-teste.json`) e perguntas de avaliação
- `n8n/` workflow gerado e o código das tools; `scripts/gerar_workflow.py` o regenera
- `langchain/` agente, tools, prompt e testes
- `AGENTS.md` regras do projeto (R1 a R6); `.claude/agents/revisor-projeto.md` subagent revisor
