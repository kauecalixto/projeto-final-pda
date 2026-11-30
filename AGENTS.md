# AGENTS.md — projeto-final-pda

Agente de perfis de alunos da PDA, em duas versões (n8n e LangChain) que seguem o mesmo contrato.
Estas regras são o **guia** (feedforward). Os **sensores** estão listados em cada regra.

## Comandos
- `cd langchain && ../.venv/Scripts/python -m pytest -q tests` (Windows) ou `python -m pytest -q tests`
- `node scripts/testar_tools_js.mjs` — contrato das tools do n8n
- `python scripts/gerar_workflow.py` — regenera o workflow do n8n (nunca edite o JSON à mão)
- `GROQ_API_KEY=... bash scripts/subir_n8n.sh` — sobe o n8n em Docker com credencial e workflow
- `python scripts/avaliar.py --alvo n8n|langchain` — avalia o agente real (precisa de chave Groq)

## Regras (o que o lint não pega)
- **R1 — Paridade.** A regra de cada tool nasce em `data/casos-de-teste.json`. Mudar o código de uma
  versão (`langchain/perfis_tools.py` ou `n8n/tools/*.js`) sem a outra, ou sem o caso de teste, **bloqueia**.
  Sensores: `test_tools.py`, `scripts/testar_tools_js.mjs`.
- **R2 — Fonte única.** O system prompt vive só em `langchain/prompt.py` e os dados só em `data/perfis.json`.
  O workflow do n8n é **gerado** por `scripts/gerar_workflow.py`. Sensor: `test_workflow_versionado_nao_divergiu_das_fontes`.
- **R3 — Segredo nunca no repositório.** Chaves só em variável de ambiente ou no cofre do n8n (credencial
  referenciada por id). Sensor: `test_nenhum_segredo_no_arquivo_versionado`.
- **R4 — O agente não inventa.** Alunos só vêm da saída de uma tool. Pergunta fora do tema não chama tool.
  Sensor: `scripts/avaliar.py` (critério "citou aluno fora do esperado").
- **R5 — Teste prova comportamento.** Teste afirma valor, não "não lançou". Toda regra nova passa por mutação:
  quebre a regra de propósito e confirme que algum teste fica vermelho.
- **R6 — Falha vira regra.** Todo incidente real entra em `docs/EVIDENCIAS.md` com o guia ou sensor que passou a existir.

## Como classificar achados de revisão
**BLOQUEIA** viola R1 a R5. **SUGESTÃO** melhora sem violar regra. **DÚVIDA** o diff não permite concluir.
