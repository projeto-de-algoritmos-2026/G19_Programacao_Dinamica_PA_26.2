"""Testes da LIS (4.2): algoritmo puro e /tendencia/analisar."""

import random

from fastapi.testclient import TestClient

from backend.algoritmos.lis import analisar, lis
from backend.main import app

cliente = TestClient(app)


def _crescente(valores: list[float]) -> bool:
    return all(a < b for a, b in zip(valores, valores[1:]))


def _lis_quadratica(s: list[float]) -> int:
    """Referência O(n^2): L(j) = 1 + max L(i), i < j e s_i < s_j."""
    if not s:
        return 0
    L = [1] * len(s)
    for j in range(len(s)):
        for i in range(j):
            if s[i] < s[j]:
                L[j] = max(L[j], L[i] + 1)
    return max(L)


def test_serie_vazia():
    assert analisar([]) == {"tamanho": 0, "indices": [], "valores": [], "alerta": False}


def test_toda_decrescente():
    r = analisar([9, 7, 5, 3, 1])
    assert r["tamanho"] == 1
    assert r["alerta"] is False


def test_toda_crescente():
    r = analisar([1, 2, 3, 4, 5, 6])
    assert r["tamanho"] == 6
    assert r["indices"] == [0, 1, 2, 3, 4, 5]
    assert r["alerta"] is True


def test_com_repeticoes_e_estrita():
    idx, val = lis([5, 5, 5, 5])
    assert len(idx) == 1
    idx, val = lis([1, 2, 2, 3, 3, 4])
    assert val == [1, 2, 3, 4]
    assert _crescente(val)


def test_exemplo_do_contrato():
    assert analisar([12, 13, 15, 14, 18]) == {
        "tamanho": 4, "indices": [0, 1, 2, 4], "valores": [12, 13, 15, 18], "alerta": True,
    }


def test_regra_do_alerta():
    # 4 crescentes em série de 10: precisa de >= max(4, 5) = 5 -> sem alerta.
    assert analisar([1, 2, 3, 4, 0, 0, 0, 0, 0, 0])["alerta"] is False
    # 3 crescentes em série curta: mínimo é 4 -> sem alerta.
    assert analisar([1, 2, 3])["alerta"] is False


def test_contra_referencia_quadratica():
    rng = random.Random(7)
    for _ in range(300):
        s = [rng.randint(0, 9) for _ in range(rng.randint(0, 15))]
        idx, val = lis(s)
        assert len(idx) == _lis_quadratica(s)
        assert idx == sorted(idx)
        assert val == [s[i] for i in idx]
        assert _crescente(val)


# ---------- endpoint ----------

def test_endpoint_analisar():
    r = cliente.post("/tendencia/analisar", json={"serie": [12, 13, 15, 14, 18]})
    assert r.status_code == 200
    assert r.json() == {"tamanho": 4, "indices": [0, 1, 2, 4], "valores": [12, 13, 15, 18], "alerta": True}


def test_endpoint_serie_invalida_422():
    r = cliente.post("/tendencia/analisar", json={"serie": ["abc"]})
    assert r.status_code == 422
