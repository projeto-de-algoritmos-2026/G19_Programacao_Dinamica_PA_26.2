"""Aplicação FastAPI do NetPlanner.

Percorre backend/routers/ e inclui todo módulo que exponha `router` (um APIRouter).
Assim nenhum dev precisa editar este arquivo para adicionar um endpoint.
"""

import importlib
import logging
import pkgutil
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

import backend.routers as pacote
from backend.core.dados import carregar_topologia

log = logging.getLogger("netplanner")

RAIZ = Path(__file__).resolve().parents[1]
PASTA_FRONTEND = RAIZ / "frontend"

app = FastAPI(title="NetPlanner")

# Descoberta automática dos routers (plugins).
for m in pkgutil.iter_modules(pacote.__path__):
    mod = importlib.import_module(f"backend.routers.{m.name}")
    if hasattr(mod, "router"):
        app.include_router(mod.router)
        log.info("router registrado: %s", m.name)


@app.get("/topologia")
def topologia() -> dict:
    """Devolve o conteúdo de data/topologia.json."""
    return carregar_topologia()


# O frontend estático fica por último para não encobrir as rotas da API.
app.mount("/", StaticFiles(directory=PASTA_FRONTEND, html=True), name="frontend")
