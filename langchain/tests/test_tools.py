"""Contrato das tools: mesmos casos que o codigo JavaScript do n8n (data/casos-de-teste.json)."""
import json
from pathlib import Path

import pytest

import perfis_tools as t

CASOS = json.loads((Path(__file__).resolve().parents[2] / "data" / "casos-de-teste.json").read_text(encoding="utf-8"))["casos"]
IMPLS = {
    "filtrar_por_tecnologia": t.filtrar_por_tecnologia_impl,
    "filtrar_por_todas_tecnologias": t.filtrar_por_todas_tecnologias_impl,
    "buscar_por_nome": t.buscar_por_nome_impl,
}


@pytest.mark.parametrize("caso", CASOS, ids=lambda c: f"{c['tool']}({c['entrada']!r})")
def test_contrato_das_tools(caso):
    if caso["tool"] == "contar_por_tecnologia":
        assert json.loads(t.contar_por_tecnologia_impl())["contagem"] == caso["esperado_contagem"]
    else:
        assert json.loads(IMPLS[caso["tool"]](caso["entrada"]))["nomes"] == caso["esperado"]


def test_entrada_vazia_devolve_erro_claro_e_nao_a_lista_inteira():
    for impl in IMPLS.values():
        assert "erro" in json.loads(impl("   "))


def test_as_quatro_tools_estao_registradas_para_o_agente():
    assert {x.name for x in t.TOOLS} == {
        "filtrar_por_tecnologia",
        "filtrar_por_todas_tecnologias",
        "buscar_por_nome",
        "contar_por_tecnologia",
    }
