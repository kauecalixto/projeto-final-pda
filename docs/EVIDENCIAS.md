# Evidências (fatos medidos, com as falhas)

Ambiente: n8n 2.49.9 (Docker), LangChain 1.5.2, modelo `openai/gpt-oss-120b` no free tier do Groq, Python 3.12, Node 24.
Dados: 10 perfis **fictícios** em `data/perfis.json` (não são alunos reais).

## 1. O que foi executado e o resultado

| Sensor | Comando | Resultado |
|---|---|---|
| Contrato das tools (Python) + agente com modelo falso + estrutura do workflow | `python -m pytest -q langchain/tests` | 21 passando |
| Contrato das tools (JavaScript do n8n) | `node scripts/testar_tools_js.mjs` | 8 de 8 casos |
| Avaliação do agente real, n8n | `python scripts/avaliar.py --alvo n8n` | 6 de 6 perguntas |
| Avaliação do agente real, LangChain | `python scripts/avaliar.py --alvo langchain` | 6 de 6 perguntas |
| Reprodução do n8n do zero | `GROQ_API_KEY=... bash scripts/subir_n8n.sh` | container novo, credencial e workflow importados, agente respondeu |
| Subagent revisor carregado | `claude --agent revisor-projeto -p ...` | carregou, sem `Write` e sem `Edit` |

Tempos por pergunta (6 perguntas, uma rodada cada): n8n máx 1,9 s; LangChain máx 1,7 s. Numa rodada anterior do LangChain,
com a cota do provedor pressionada, o máximo foi 9,2 s. **Amostra pequena: isto é uma indicação, não um p95.**

## 2. Os sensores realmente vigiam? (mutação)

Quebrei uma regra de propósito e conferi se algum teste ficava vermelho:

| Mutação | Resultado |
|---|---|
| `buscar_por_nome` do n8n: `includes` → `startsWith` | 7 de 8 casos (o teste pegou) |
| `buscar_por_nome` do Python: `in` → `startswith` | 2 testes falharam |
| Tirar "Nunca invente alunos" do system prompt | 1 teste falhou |

Os arquivos foram restaurados e os sensores voltaram a ficar verdes.

## 3. Incidentes reais e o que cada um virou (R6: falha vira regra)

| # | O que aconteceu | Causa | O que passou a existir |
|---|---|---|---|
| 1 | Minha primeira expectativa para a busca por "AR" incluía a Gabriela | erro meu: "Gabriela" não contém "ar" | conferência manual dos casos contra os dados antes de confiar no contrato (R5) |
| 2 | O teste JS reprovou a contagem por tecnologia com valores corretos | o comparador era sensível à ordem das chaves | comparação canônica; a mutação acima prova que o teste ainda falha quando deve |
| 3 | A tool apareceu como `Tool_filtrar_por_tecnologia` no n8n e `filtrar_por_tecnologia` no Python | o n8n usa o nome do nó | nós renomeados; a avaliação exige o nome exato da tool |
| 4 | HTTP 500 numa pergunta da avaliação | limite do Groq (429: 8000 tokens/min) estourado por avaliações seguidas | `retryOnFail` (3 tentativas, 20 s) no agente, teste que o exige, e a avaliação conta as repetições por erro de infraestrutura |
| 5 | `subir_n8n.sh` falhou no `docker cp` | caminho no formato do Git Bash que o Docker do Windows não entende | `pwd -W`; só foi descoberto ao reproduzir do zero |
| 6 | A credencial não foi importada na 1ª tentativa | erro meu de caminho entre Python do Windows e bash | a chave agora vai por stdin direto ao container e nunca é gravada em arquivo |

## 4. Limitações conhecidas (não escondidas)

- **Avaliação pequena**: 6 perguntas, uma rodada por alvo. O modelo roda com temperatura 0, mas não é determinístico.
- **CI**: executado no GitHub (2 checks verdes) e `main` protegido; só testes sem chave rodam lá, a avaliação com modelo real roda apenas localmente.
- **Google ADK não foi usado**: a versão portada é em LangChain (escolha permitida pelo enunciado).
- **Subagent revisor**: `Write` e `Edit` bloqueados, mas ele ainda tem `Bash`, que poderia escrever arquivos por outro caminho. Não foi testado numa PR de verdade neste repositório.
- **Dados fictícios** e só 4 tools de leitura; nenhuma ferramenta que escreve ou chama serviço externo.
- **Chave do Groq**: a mesma criada para o exercício da Aula 1, só no cofre do n8n e no ambiente; revogue ao terminar.
- **n8n**: o modo "internal task runner" está marcado como obsoleto pelo próprio n8n (aviso no log).
