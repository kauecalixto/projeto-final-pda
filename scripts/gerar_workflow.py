"""Gera n8n/agente-perfis.workflow.json a partir das fontes unicas:
- data/perfis.json              (dados)
- n8n/tools/*.js                (regra de cada tool; __PERFIS__ vira o JSON dos dados)
- langchain/prompt.py           (system prompt, o mesmo da versao LangChain)
"""
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "langchain"))
from prompt import SYSTEM_PROMPT  # noqa: E402

PERFIS = json.dumps(json.loads((RAIZ / "data" / "perfis.json").read_text(encoding="utf-8")), ensure_ascii=False)

TOOLS = [
    ("filtrar_por_tecnologia", "Lista os alunos da PDA que dominam UMA tecnologia. Entrada: o nome da tecnologia, ex.: Python."),
    ("filtrar_por_todas_tecnologias", "Lista os alunos que dominam TODAS as tecnologias pedidas. Entrada: tecnologias separadas por virgula, ex.: python, react."),
    ("buscar_por_nome", "Busca alunos pelo nome, por qualquer trecho. Entrada: o trecho do nome, ex.: ana."),
    ("contar_por_tecnologia", "Conta quantos alunos dominam cada tecnologia. Entrada: pode ser vazia."),
]

nodes = [
    {"parameters": {"httpMethod": "POST", "path": "perfis-agent", "responseMode": "responseNode", "options": {}},
     "id": "n-webhook", "name": "Webhook", "type": "n8n-nodes-base.webhook", "typeVersion": 2,
     "position": [0, 0], "webhookId": "perfis-agent-webhook"},
    {"parameters": {"promptType": "define", "text": "={{ $json.body.pergunta }}",
                    "options": {"systemMessage": SYSTEM_PROMPT, "maxIterations": 6, "returnIntermediateSteps": True}},
     "id": "n-agent", "name": "Agente de Perfis", "type": "@n8n/n8n-nodes-langchain.agent", "typeVersion": 2.2,
     "position": [320, 0],
     # free tier do Groq: 8000 tokens/min (HTTP 429). Tenta de novo em vez de derrubar a requisicao.
     "retryOnFail": True, "maxTries": 3, "waitBetweenTries": 20000},
    {"parameters": {"model": "openai/gpt-oss-120b", "options": {"temperature": 0}},
     "id": "n-groq", "name": "Groq Chat Model", "type": "@n8n/n8n-nodes-langchain.lmChatGroq", "typeVersion": 1,
     "position": [220, 260], "credentials": {"groqApi": {"id": "groqcred01", "name": "Groq account"}}},
    {"parameters": {"respondWith": "json", "responseBody": "={{ { \"resposta\": $json.output, \"tools_chamadas\": ($json.intermediateSteps || []).map(s => s.action.tool) } }}", "options": {}},
     "id": "n-resp", "name": "Responder", "type": "n8n-nodes-base.respondToWebhook", "typeVersion": 1.4,
     "position": [680, 0]},
]
connections = {
    "Webhook": {"main": [[{"node": "Agente de Perfis", "type": "main", "index": 0}]]},
    "Groq Chat Model": {"ai_languageModel": [[{"node": "Agente de Perfis", "type": "ai_languageModel", "index": 0}]]},
    "Agente de Perfis": {"main": [[{"node": "Responder", "type": "main", "index": 0}]]},
}
for i, (nome, descricao) in enumerate(TOOLS):
    codigo = (RAIZ / "n8n" / "tools" / f"{nome}.js").read_text(encoding="utf-8").replace("__PERFIS__", PERFIS)
    titulo = nome
    nodes.append({
        "parameters": {"name": nome, "description": descricao, "language": "javaScript", "jsCode": codigo},
        "id": f"n-tool-{i}", "name": titulo, "type": "@n8n/n8n-nodes-langchain.toolCode", "typeVersion": 1.3,
        "position": [420 + i * 170, 300],
    })
    connections[titulo] = {"ai_tool": [[{"node": "Agente de Perfis", "type": "ai_tool", "index": 0}]]}

workflow = {"id": "perfisAgentWf01", "name": "Agente de Perfis PDA", "nodes": nodes, "connections": connections,
            "active": False, "settings": {"executionOrder": "v1"}, "pinData": {}}
destino = RAIZ / "n8n" / "agente-perfis.workflow.json"
destino.write_text(json.dumps([workflow], ensure_ascii=False, indent=2), encoding="utf-8", newline="\n")
print(f"gerado {destino.relative_to(RAIZ)}: {len(nodes)} nos ({len(TOOLS)} tools)")
