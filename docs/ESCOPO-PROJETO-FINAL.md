# Escopo do Projeto Final — Agente de Perfis da PDA

> **Este projeto é uma demonstração integrada de quatro estágios de maturidade no trabalho com IA, não só uma entrega técnica.**
> O agente é o veículo; o que se avalia é se o estágio de cada decisão (assistir, contextualizar, orquestrar, controlar) está **provado por evidência verificável**.

## 1. Resumo
Um agente que responde perguntas sobre perfis de alunos da PDA (por tecnologia, por nome, estatísticas), com **4 tools**, em **duas versões**
que seguem o mesmo contrato: **n8n** (Webhook → AI Agent com Groq → 4 Code Tools) e **LangChain** (`create_agent`, com teste).
Os dados são fictícios. Um conjunto de avaliação mede o agente real; um conjunto de sensores vigia o código; um subagent revisa mudanças.

## 2. Problema e público
Quem procura um aluno para uma vaga ou um projeto hoje abre perfil por perfil. O agente responde em linguagem natural,
**só com o que vem das ferramentas**, e diz quando não achou ninguém. Público: quem recruta ou monta equipe a partir da base de alunos da PDA.

## 3. Os quatro estágios, e a prova de cada um

Definições de trabalho usadas aqui (a confirmar com a professora, ver §9):

| Estágio | A pergunta que responde | O que este projeto demonstra | Evidência verificável | Status |
|---|---|---|---|---|
| **1. Assisted Developer** | Eu uso a IA para ir mais rápido **e continuo dono de cada linha**? | O código das tools foi escrito com assistência, mas só vale o que passa por **contrato de teste** e por **mutação** (quebrar a regra de propósito e ver o teste falhar). Dois erros (do assistente e de comparação) foram pegos por conferência e por teste. | `data/casos-de-teste.json`; mutações 3 de 3 e incidentes #1 e #2 em `docs/EVIDENCIAS.md` §2 e §3 | feito |
| **2. Context Orchestrator** | Eu **projeto o contexto** que o agente lê, em vez de improvisar no chat? | Regras escritas e versionadas (R1 a R6), spec em EARS com número e sensor (§4), **fonte única** para prompt, dados e casos; o workflow do n8n é **gerado** dessas fontes. | `AGENTS.md`, `CLAUDE.md`, §4 deste documento, `scripts/gerar_workflow.py`, teste de "sem deriva das fontes" | feito |
| **3. Agentic Orchestrator** | Eu **componho agentes e ferramentas** e escolho o padrão certo? | Dois agentes com as mesmas 4 tools (n8n e LangChain). Padrão escolhido e justificado: **agente único**, porque as 4 tools são de leitura, rápidas e independentes entre si; paralelo ou supervisor teriam custo de coordenação sem ganho. Subagent `revisor-projeto` com `Write` e `Edit` bloqueados. | `n8n/agente-perfis.workflow.json` (8 nós, 4 tools), `langchain/agente.py`, `.claude/agents/revisor-projeto.md` | feito |
| **4. Harness / Loop Engineer** | Eu construo o **sistema** que verifica o agente e transforma cada falha em regra? | **Guias** (AGENTS.md, system prompt) + **sensores** (21 testes Python, 8 casos JS, estrutura do workflow, avaliação com 6 perguntas, mutação) + **limites** (6 voltas, 3 tentativas) + **loop**: 6 incidentes reais viraram regra ou sensor. | `docs/EVIDENCIAS.md` §1 a §3, `scripts/avaliar.py`, testes de limite de passos e de retry | **feito**: CI executado no GitHub (2 checks verdes) e ruleset `proteger-main` exigindo PR e os 2 checks; push direto recusado |

**Por que um estágio não se prova só dizendo "usei IA".** Cada linha acima aponta para um arquivo ou comando que qualquer pessoa pode rodar.
O que não tem prova na coluna de evidência não conta como demonstrado.

### 3.1 Roteiro de demonstração (4 atos, cerca de 10 minutos)
1. **Assistência com dono** — mostrar a mutação: quebrar `buscar_por_nome` (`includes` → `startsWith`) e o teste ficar vermelho; restaurar.
2. **Contexto** — abrir `AGENTS.md` e a §4; mostrar que o prompt do n8n é idêntico ao do LangChain (teste de paridade).
3. **Agentes** — `curl` no webhook do n8n e `python langchain/agente.py "..."`, mostrando a tool chamada em cada resposta.
4. **Harness e loop** — rodar `python scripts/avaliar.py --alvo n8n`, depois abrir um incidente real (ex.: o 429 do Groq) e mostrar o sensor que ele gerou.

## 4. Requisitos (EARS, com número e sensor)

Requisito sem número é desejo; requisito sem sensor é promessa. Tudo abaixo tem os dois.

| Id | Requisito | Sensor | Resultado medido |
|---|---|---|---|
| RF-1 | **QUANDO** o usuário perguntar por uma tecnologia, o agente **DEVE** chamar `filtrar_por_tecnologia` e listar exatamente os alunos retornados. | `avaliar.py` P1, `test_tools` | passou |
| RF-2 | **QUANDO** perguntar por duas ou mais tecnologias ao mesmo tempo, **DEVE** chamar `filtrar_por_todas_tecnologias`. | `avaliar.py` P2 | passou |
| RF-3 | **QUANDO** buscar por trecho de nome, **DEVE** chamar `buscar_por_nome`. | `avaliar.py` P3 | passou |
| RF-4 | **QUANDO** pedir estatística por tecnologia, **DEVE** chamar `contar_por_tecnologia`. | `avaliar.py` P4 | passou |
| RF-5 | **SE** a tool devolver lista vazia, **ENTÃO** o agente **DEVE** dizer que nenhum aluno foi encontrado e **NÃO DEVE** citar nomes. | `avaliar.py` P5 | passou |
| RF-6 | **SE** a pergunta for fora do tema, **ENTÃO** o agente **NÃO DEVE** chamar tool e **DEVE** dizer que só ajuda com perfis. | `avaliar.py` P6 | passou |
| RNF-1 | O agente **NUNCA DEVE** citar aluno que não veio de uma tool (0 ocorrências). | critério 3 de `avaliar.py` | 0 em 6 perguntas |
| RNF-2 | **QUANDO** uma pergunta chegar, o agente **DEVE** responder em até **10 s** no free tier. | `avaliar.py` (tempo máx) | máx 1,9 s (n8n) e 1,7 s (LangChain); 9,2 s numa rodada com cota pressionada. Amostra de 6, **não é p95** |
| RNF-3 | **QUANDO** o provedor responder 429, o agente **DEVE** repetir até **3 vezes**, esperando **20 s**. | `test_agente_tenta_de_novo...` | passou |
| RNF-4 | O agente **NÃO DEVE** passar de **6 voltas** de tool (n8n: `maxIterations`; LangChain: 12 passos). | `test_limite_de_iteracoes...`, `test_agente_em_loop...` | passou |
| RNF-5 | As duas versões **DEVEM** produzir o mesmo resultado nos **8** casos do contrato. | `test_tools.py`, `testar_tools_js.mjs` | 8 de 8 nos dois lados |
| RNF-6 | **NENHUM** segredo no repositório. | `test_nenhum_segredo...` | passou |

## 5. Arquitetura
```
data/perfis.json ─┐                        ┌─ n8n: Webhook ─▶ AI Agent (Groq) ─▶ Responder
data/casos-de-teste.json ──▶ contrato ─────┤                      ├─ filtrar_por_tecnologia
langchain/prompt.py ─▶ scripts/gerar_workflow.py ─▶ workflow.json  ├─ filtrar_por_todas_tecnologias
n8n/tools/*.js ───────┘                    │                      ├─ buscar_por_nome
langchain/perfis_tools.py ─▶ create_agent ─┘                      └─ contar_por_tecnologia
                                   sensores: pytest · parity JS · workflow · avaliar.py · CI
```

## 6. Entregáveis e critérios de aceite

| Entregável | Critério de aceite | Status |
|---|---|---|
| Agente funcional no n8n com 2+ tools | 4 tools; `curl` no webhook responde certo e devolve `tools_chamadas`; sobe do zero com `scripts/subir_n8n.sh` | **feito** |
| Versão portada em LangChain com teste básico | mesmas 4 tools; `pytest` verde, incluindo agente com modelo falso (sem token) | **feito** |
| Documento de escopo reforçando os 4 estágios | este arquivo, com evidência por estágio | **feito** |
| CI bloqueando merge | workflow executado no GitHub e ruleset exigindo os checks | **feito** |
| Avaliação com o modelo real | `avaliar.py` 6 de 6 nos dois alvos | **feito** (amostra pequena) |

## 7. Marcos (em ordem, sem datas, a combinar)
1. Publicar o repositório e rodar o CI. 2. Configurar a proteção do `main` exigindo os 2 checks. 3. Abrir uma PR real e passar pelo `revisor-projeto`.
4. Ampliar a avaliação (mais perguntas, incluindo ambiguidades e erros de digitação). 5. Ensaiar a demonstração dos 4 atos.

## 8. Riscos
| Risco | Mitigação |
|---|---|
| Limite de 8000 tokens/min do Groq derruba respostas | retry no agente (RNF-3); avaliação espaçada; modelo alternativo no `.env` |
| O modelo não é determinístico: a avaliação pode variar | temperatura 0, avaliação repetida antes da demonstração, relatar variação em vez de esconder |
| Dados fictícios podem parecer "reais" | rótulo explícito em `data/` e no README; nenhum dado pessoal |
| Subagent revisor ainda tem `Bash` | tratar como limitação conhecida; revisar diffs só com `git diff` |

## 9. Decisões em aberto (a confirmar com a professora)
- Formato e data de entrega do Projeto Final e a rubrica; este documento não presume nenhuma.
- Se as definições dos quatro estágios acima batem com as usadas no curso.
- Se a versão em LangChain basta ou se Google ADK é esperado em paralelo.

## 10. Glossário
**Tool**: função que o agente pode chamar. **Harness**: tudo em volta do modelo (guias, sensores, limites). **Guia**: o que age antes de gerar (AGENTS.md, prompt).
**Sensor**: o que mede depois (teste, avaliação, CI). **Mutação**: quebrar uma regra de propósito para provar que um teste vigia. **Contrato**: casos que as duas versões precisam cumprir.
