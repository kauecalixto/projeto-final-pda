"""Avalia o agente contra data/perguntas-avaliacao.json.

Uso:
  python scripts/avaliar.py --alvo n8n         # chama o webhook do n8n (precisa estar no ar)
  python scripts/avaliar.py --alvo langchain   # chama o agente LangChain (precisa de GROQ_API_KEY)

Criterios por pergunta: (1) a tool certa foi chamada (ou nenhuma, quando fora de escopo);
(2) todos os alunos esperados aparecem; (3) nenhum aluno fora do esperado aparece (sem invencao);
(4) os trechos esperados aparecem. Sai com codigo 1 se algum criterio falhar.
"""
import argparse
import json
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "langchain"))


def _sem_acento(t: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn").lower()


REPETICOES_INFRA = []  # quantas vezes um erro de infraestrutura (HTTP 5xx / limite do provedor) foi repetido


def perguntar_n8n(pergunta: str, url: str) -> dict:
    """Erros 5xx (ex.: limite de 8000 tokens/min do Groq) sao repetidos ate 3 vezes e CONTADOS."""
    for tentativa in range(1, 4):
        req = urllib.request.Request(url, data=json.dumps({"pergunta": pergunta}).encode(), headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                dados = json.loads(r.read())
            return {"resposta": dados["resposta"], "tools_chamadas": dados.get("tools_chamadas", [])}
        except urllib.error.HTTPError as erro:
            if erro.code < 500 or tentativa == 3:
                raise
            REPETICOES_INFRA.append(pergunta)
            time.sleep(30)


def perguntar_langchain(pergunta: str, agente) -> dict:
    from agente import perguntar
    return perguntar(agente, pergunta)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--alvo", choices=["n8n", "langchain"], required=True)
    ap.add_argument("--url", default="http://localhost:5678/webhook/perfis-agent")
    args = ap.parse_args()

    perguntas = json.loads((RAIZ / "data" / "perguntas-avaliacao.json").read_text(encoding="utf-8"))["perguntas"]
    todos = [p["nome"] for p in json.loads((RAIZ / "data" / "perfis.json").read_text(encoding="utf-8"))]
    agente = None
    if args.alvo == "langchain":
        from agente import criar_agente
        agente = criar_agente()

    aprovadas = 0
    tempos = []
    for q in perguntas:
        t0 = time.perf_counter()
        saida = perguntar_n8n(q["pergunta"], args.url) if args.alvo == "n8n" else perguntar_langchain(q["pergunta"], agente)
        tempos.append(time.perf_counter() - t0)
        texto = _sem_acento(saida["resposta"])
        tools = saida["tools_chamadas"]
        esperada = q["tool_esperada"]
        falhas = []
        if esperada is None and tools:
            falhas.append(f"chamou tool em pergunta fora de escopo: {tools}")
        if esperada is not None and esperada not in tools:
            falhas.append(f"tool esperada {esperada}, chamadas {tools}")
        for nome in q["nomes_esperados"]:
            if _sem_acento(nome) not in texto:
                falhas.append(f"faltou {nome}")
        for nome in todos:
            if nome not in q["nomes_esperados"] and _sem_acento(nome) in texto:
                falhas.append(f"citou aluno fora do esperado: {nome}")
        for trecho in q.get("trechos_esperados", []):
            if _sem_acento(trecho) not in texto:
                falhas.append(f"faltou o trecho '{trecho}'")
        ok = not falhas
        aprovadas += ok
        print(f"{'ok   ' if ok else 'FALHA'} {q['id']} {q['pergunta']!r} tools={tools} ({tempos[-1]:.1f}s)")
        for f in falhas:
            print(f"      - {f}")
    print(
        f"\n{args.alvo}: {aprovadas}/{len(perguntas)} perguntas aprovadas"
        f" | tempo max {max(tempos):.1f}s, medio {sum(tempos) / len(tempos):.1f}s"
        f" | repeticoes por erro de infra: {len(REPETICOES_INFRA)}"
    )
    return 0 if aprovadas == len(perguntas) else 1


if __name__ == "__main__":
    raise SystemExit(main())
