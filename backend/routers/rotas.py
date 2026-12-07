"""Aba Rotas: endpoints do Bellman-Ford (4.6)."""

from typing import Any, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.algoritmos.bellman_ford import bellman_ford, reconstruir_caminho
from backend.core.dados import carregar_topologia

router = APIRouter(prefix="/rotas", tags=["rotas"])


class Enlace(BaseModel):
    id: Optional[str] = None
    de: str
    para: str
    custo: float


class PedidoCaminho(BaseModel):
    origem: str
    destino: str
    # Opcional: custos editados na aba. Se ausente, usa data/topologia.json.
    enlaces: Optional[list[Enlace]] = Field(default=None)


class PedidoPassos(BaseModel):
    origem: str
    enlaces: Optional[list[Enlace]] = Field(default=None)


def _grafo(enlaces: Optional[list[Enlace]]) -> tuple[list[str], list[dict[str, Any]]]:
    """Monta (nós, enlaces) a partir da topologia, com custos opcionalmente sobrescritos."""
    topo = carregar_topologia()
    nos = list(topo["nos"])
    if enlaces is None:
        return nos, topo["enlaces"]
    lista = [e.model_dump() for e in enlaces]
    for e in lista:  # aceita nós novos citados nos enlaces
        for v in (e["de"], e["para"]):
            if v not in nos:
                nos.append(v)
    return nos, lista


def _validar_no(no: str, nos: list[str], campo: str) -> None:
    if no not in nos:
        raise HTTPException(status_code=422, detail=f"{campo} desconhecido: {no}")


def _num(x: float) -> Optional[float]:
    """Infinito vira null; floats inteiros viram int para manter o JSON limpo."""
    if x == float("inf"):
        return None
    return int(x) if float(x).is_integer() else x


@router.post("/caminho")
def caminho(pedido: PedidoCaminho) -> dict[str, Any]:
    """Menor caminho origem -> destino. Se houver ciclo negativo, caminho = null."""
    nos, enlaces = _grafo(pedido.enlaces)
    _validar_no(pedido.origem, nos, "origem")
    _validar_no(pedido.destino, nos, "destino")
    dist, pred, _, ciclo = bellman_ford(nos, enlaces, pedido.origem)
    if ciclo is not None:
        return {"caminho": None, "custo": None, "ciclo_negativo": ciclo}
    rota = reconstruir_caminho(pred, pedido.destino, pedido.origem)
    return {
        "caminho": rota,
        "custo": _num(dist[pedido.destino]) if rota else None,
        "ciclo_negativo": None,
    }


@router.post("/passos")
def passos(pedido: PedidoPassos) -> dict[str, Any]:
    """Estado de dist/pred ao fim de cada iteração, para animar no frontend."""
    nos, enlaces = _grafo(pedido.enlaces)
    _validar_no(pedido.origem, nos, "origem")
    _, _, lista, ciclo = bellman_ford(nos, enlaces, pedido.origem)
    for p in lista:
        p["dist"] = {v: (None if d is None else _num(d)) for v, d in p["dist"].items()}
    return {"passos": lista, "ciclo_negativo": ciclo}
