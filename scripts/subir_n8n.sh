#!/usr/bin/env bash
# Sobe o n8n em Docker, importa a credencial do Groq e o workflow, e publica.
# Uso:  GROQ_API_KEY=... bash scripts/subir_n8n.sh
# A chave NUNCA e gravada em arquivo: vai por stdin para dentro do container (cofre criptografado do n8n).
set -euo pipefail
export MSYS_NO_PATHCONV=1
: "${GROQ_API_KEY:?Defina GROQ_API_KEY no ambiente}"
NOME=${N8N_CONTAINER:-n8n-perfis}
RAIZ="$(cd "$(dirname "$0")/.." && (pwd -W 2>/dev/null || pwd))"   # pwd -W: caminho do Windows (Git Bash), pwd no Linux/macOS

docker rm -f "$NOME" >/dev/null 2>&1 || true
docker run -d --name "$NOME" -p 5678:5678 -e N8N_SECURE_COOKIE=false -e GENERIC_TIMEZONE=America/Sao_Paulo \
  -e N8N_RUNNERS_ENABLED=true -v "${NOME}_data:/home/node/.n8n" docker.n8n.io/n8nio/n8n:latest >/dev/null
espera() { for _ in $(seq 1 40); do [ "$(curl -s -o /dev/null -w '%{http_code}' http://localhost:5678/healthz)" = 200 ] && return 0; sleep 3; done; return 1; }
espera || { echo "n8n nao subiu"; exit 1; }

python -c "import json,os; print(json.dumps([{'id':'groqcred01','name':'Groq account','type':'groqApi','data':{'apiKey':os.environ['GROQ_API_KEY']}}]))" \
  | docker exec -i "$NOME" sh -c 'cat > /tmp/cred.json'
docker exec "$NOME" n8n import:credentials --input=/tmp/cred.json
docker exec "$NOME" rm -f /tmp/cred.json
docker cp "$RAIZ/n8n/agente-perfis.workflow.json" "$NOME":/tmp/wf.json
docker exec "$NOME" n8n import:workflow --input=/tmp/wf.json
docker exec "$NOME" n8n publish:workflow --id=perfisAgentWf01
docker restart "$NOME" >/dev/null
espera || { echo "n8n nao voltou"; exit 1; }
sleep 4
echo "Pronto: curl -X POST http://localhost:5678/webhook/perfis-agent -H 'Content-Type: application/json' -d '{\"pergunta\":\"Quem sabe Python?\"}'"
