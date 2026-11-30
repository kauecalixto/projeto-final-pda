"""Modelo falso com tool calling roteirizado: deterministico, sem rede e sem token."""
from __future__ import annotations

from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatResult


class FakeToolCallingModel(BaseChatModel):
    """Devolve, em ordem, as mensagens do roteiro. `bind_tools` e um no-op."""

    roteiro: list[AIMessage]
    indice: int = 0
    recebidas: list[list[BaseMessage]] = []

    @property
    def _llm_type(self) -> str:
        return "fake-tool-calling"

    def bind_tools(self, tools: Any, **kwargs: Any):
        return self

    def _generate(self, messages: list[BaseMessage], stop=None, run_manager=None, **kwargs: Any) -> ChatResult:
        self.recebidas.append(list(messages))
        if self.indice >= len(self.roteiro):
            raise AssertionError("O agente pediu mais chamadas ao modelo do que o roteiro previa (possivel loop).")
        mensagem = self.roteiro[self.indice]
        self.indice += 1
        return ChatResult(generations=[ChatGeneration(message=mensagem)])
