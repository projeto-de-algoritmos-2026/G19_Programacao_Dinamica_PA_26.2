from fastapi import APIRouter
from pydantic import BaseModel

from backend.algoritmos.alinhamento import alinhamento


class ConfigsEntrada(BaseModel):
    a: str
    b: str


router = APIRouter(prefix="/configs", tags=["configs"])


@router.post("/diff")
def diff(entrada: ConfigsEntrada) -> dict:
    return alinhamento(entrada.a, entrada.b)
