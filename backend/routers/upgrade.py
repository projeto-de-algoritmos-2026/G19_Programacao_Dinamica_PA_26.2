from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.algoritmos.mochila import otimizar_mochila


class ItemUpgrade(BaseModel):
    nome: str
    peso: int = Field(ge=0)
    valor: int


class MochilaEntrada(BaseModel):
    itens: list[ItemUpgrade]
    capacidade: int = Field(ge=0)


router = APIRouter(prefix="/mochila", tags=["upgrade"])


@router.post("/otimizar")
def otimizar(entrada: MochilaEntrada) -> dict:
    return otimizar_mochila([item.dict() for item in entrada.itens], entrada.capacidade)
