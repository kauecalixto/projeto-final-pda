"""Teste basico do agente: o modelo falso decide chamar a tool; o resto e codigo real."""
import json

from langchain_core.messages import AIMessage, ToolMessage

from agente import criar_agente, perguntar
from fake_model import FakeToolCallingModel


def _chamada(nome, args, id_="c1"):
    return AIMessage(content="", tool_calls=[{"name": nome, "args": args, "id": id_, "type": "tool_call"}])


def test_agente_chama_a_tool_certa_e_responde_com_o_que_ela_devolveu():
    modelo = FakeToolCallingModel(roteiro=[
        _chamada("filtrar_por_todas_tecnologias", {"tecnologias": "python, react"}),
        AIMessage(content="Encontrei 1 aluna que sabe Python e React: Carla Mendes."),
    ])
    saida = perguntar(criar_agente(modelo), "Quem sabe Python e React ao mesmo tempo?")

    assert saida["tools_chamadas"] == ["filtrar_por_todas_tecnologias"]
    assert "Carla Mendes" in saida["resposta"]


def test_a_tool_executou_de_verdade_e_o_resultado_voltou_ao_modelo():
    modelo = FakeToolCallingModel(roteiro=[
        _chamada("buscar_por_nome", {"trecho": "ar"}),
        AIMessage(content="Dois alunos."),
    ])
    perguntar(criar_agente(modelo), "Procure alunos com 'ar' no nome")

    # na 2a chamada o modelo recebe a saida real da tool (ToolMessage) com os dados do JSON
    segunda = modelo.recebidas[1]
    retorno = next(m for m in segunda if isinstance(m, ToolMessage))
    assert json.loads(retorno.content)["nomes"] == ["Carla Mendes", "Isabela Martins"]


def test_system_prompt_chega_ao_modelo_com_a_regra_de_nao_inventar():
    modelo = FakeToolCallingModel(roteiro=[AIMessage(content="So ajudo com perfis de alunos da PDA.")])
    perguntar(criar_agente(modelo), "Qual a capital da Franca?")

    sistema = modelo.recebidas[0][0]
    assert sistema.type == "system"
    assert "Nunca invente alunos" in sistema.content


def test_agente_em_loop_e_interrompido_pelo_limite_de_passos():
    import pytest
    from langgraph.errors import GraphRecursionError

    # um modelo que pede a mesma tool para sempre: sem limite, o agente nunca terminaria
    modelo = FakeToolCallingModel(roteiro=[_chamada("contar_por_tecnologia", {}, f"c{i}") for i in range(40)])
    with pytest.raises(GraphRecursionError):
        perguntar(criar_agente(modelo), "Conte as tecnologias")
    assert modelo.indice <= 7  # parou em ~6 voltas, nao nas 40 do roteiro
