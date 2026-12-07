"""Aba Tendência: endpoint da LIS (4.2) sobre a série de latência de um enlace."""

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel

from backend.algoritmos.lis import analisar

router = APIRouter(prefix="/tendencia", tags=["tendencia"])


class PedidoTendencia(BaseModel):
    serie: list[float]


@router.post("/analisar")
def analisar_serie(pedido: PedidoTendencia) -> dict[str, Any]:
    """Maior sequência estritamente crescente da série + alerta de degradação."""
    serie = [int(x) if float(x).is_integer() else x for x in pedido.serie]
    return analisar(serie)
