from fastapi import APIRouter
from pydantic import BaseModel, Field

from backend.algoritmos.selos import minimo


class SelosEntrada(BaseModel):
    valores: list[int]
    alvo: int = Field(ge=0)


router = APIRouter(prefix="/selos", tags=["cabos"])


@router.post("/minimo")
def calcular_minimo(entrada: SelosEntrada) -> dict:
    if any(valor <= 0 for valor in entrada.valores):
        from fastapi import HTTPException
        raise HTTPException(status_code=422, detail="valores dos selos devem ser inteiros positivos")
    return minimo(entrada.valores, entrada.alvo)
