"""Sensor do workflow do n8n: estrutura, ausencia de segredo e ausencia de deriva das fontes."""
import json
import subprocess
import sys
from pathlib import Path

from prompt import SYSTEM_PROMPT

RAIZ = Path(__file__).resolve().parents[2]
ARQUIVO = RAIZ / "n8n" / "agente-perfis.workflow.json"


def _workflow():
    return json.loads(ARQUIVO.read_text(encoding="utf-8"))[0]


def test_tem_agente_modelo_webhook_e_pelo_menos_duas_tools_ligadas_ao_agente():
    wf = _workflow()
    tipos = [n["type"] for n in wf["nodes"]]
    tools = [n for n in wf["nodes"] if n["type"] == "@n8n/n8n-nodes-langchain.toolCode"]
    assert "@n8n/n8n-nodes-langchain.agent" in tipos
    assert "@n8n/n8n-nodes-langchain.lmChatGroq" in tipos
    assert "n8n-nodes-base.webhook" in tipos
    assert len(tools) >= 2  # requisito do Projeto Final: 2+ tools

    ligadas = [no for no, saidas in wf["connections"].items() if "ai_tool" in saidas]
    assert sorted(ligadas) == sorted(n["name"] for n in tools)
    for no in ligadas:
        assert wf["connections"][no]["ai_tool"][0][0]["node"] == "Agente de Perfis"


def test_cada_tool_tem_nome_descricao_e_codigo_sem_marcador_pendente():
    for n in _workflow()["nodes"]:
        if n["type"].endswith("toolCode"):
            p = n["parameters"]
            assert p["name"] and len(p["description"]) > 20
            assert "__PERFIS__" not in p["jsCode"]  # os dados foram embutidos
            assert "return" in p["jsCode"]


def test_nenhum_segredo_no_arquivo_versionado():
    texto = ARQUIVO.read_text(encoding="utf-8")
    assert "gsk_" not in texto and "apiKey" not in texto
    cred = next(n for n in _workflow()["nodes"] if n["type"].endswith("lmChatGroq"))["credentials"]
    assert set(cred["groqApi"]) == {"id", "name"}  # so referencia, nunca o valor


def test_system_prompt_do_n8n_e_o_mesmo_da_versao_langchain():
    agente = next(n for n in _workflow()["nodes"] if n["type"].endswith(".agent"))
    assert agente["parameters"]["options"]["systemMessage"] == SYSTEM_PROMPT


def test_limite_de_iteracoes_do_agente_esta_definido():
    agente = next(n for n in _workflow()["nodes"] if n["type"].endswith(".agent"))
    assert 1 <= agente["parameters"]["options"]["maxIterations"] <= 10


def test_agente_tenta_de_novo_quando_o_provedor_limita_a_taxa():
    agente = next(n for n in _workflow()["nodes"] if n["type"].endswith(".agent"))
    assert agente["retryOnFail"] is True and agente["maxTries"] >= 2  # incidente real: HTTP 429 do Groq


def test_workflow_versionado_nao_divergiu_das_fontes():
    antes = ARQUIVO.read_text(encoding="utf-8")
    subprocess.run([sys.executable, str(RAIZ / "scripts" / "gerar_workflow.py")], check=True, capture_output=True)
    depois = ARQUIVO.read_text(encoding="utf-8")
    assert antes == depois, "Rode scripts/gerar_workflow.py e comite o resultado."
