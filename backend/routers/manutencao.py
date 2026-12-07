"""Aba Manutenção: endpoint do Interval Scheduling com pesos (4.1)."""

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field, model_validator

from backend.algoritmos.scheduling import agendar

router = APIRouter(prefix="/manutencao", tags=["manutencao"])


class Tarefa(BaseModel):
    nome: str
    ini: float
    fim: float
    prioridade: float = Field(ge=0)

    @model_validator(mode="after")
    def _fim_depois_do_inicio(self) -> "Tarefa":
        if self.fim < self.ini:
            raise ValueError("fim deve ser maior ou igual a ini")
        return self


class PedidoAgendar(BaseModel):
    tarefas: list[Tarefa]


def _limpo(x: float) -> float | int:
    return int(x) if float(x).is_integer() else x


@router.post("/agendar")
def agendar_tarefas(pedido: PedidoAgendar) -> dict[str, Any]:
    """Seleciona tarefas sem sobreposição maximizando a soma das prioridades."""
    tarefas = [{k: (_limpo(v) if k != "nome" else v) for k, v in t.model_dump().items()} for t in pedido.tarefas]
    selecionadas, total = agendar(tarefas)
    return {"selecionadas": selecionadas, "prioridade_total": _limpo(total)}
