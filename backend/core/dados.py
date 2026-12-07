"""Acesso aos dados compartilhados do projeto (data/topologia.json)."""

import json
from pathlib import Path
from typing import Any

# Raiz do projeto: backend/core/dados.py -> sobe três níveis.
RAIZ = Path(__file__).resolve().parents[2]
CAMINHO_TOPOLOGIA = RAIZ / "data" / "topologia.json"


def carregar_topologia() -> dict[str, Any]:
    """Lê e devolve o conteúdo de data/topologia.json como dicionário.

    O arquivo é relido a cada chamada, então editar o JSON não exige reiniciar o servidor.
    """
    with CAMINHO_TOPOLOGIA.open(encoding="utf-8") as f:
        return json.load(f)
