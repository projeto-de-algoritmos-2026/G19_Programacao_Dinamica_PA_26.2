import pytest

from backend.algoritmos.selos import formas, minimo


def test_alvo_zero():
    assert minimo([1, 3, 5], 0) == {
        "possivel": True, "quantidade": 0, "usados": [], "formas": 1
    }


def test_alvo_impossivel():
    resultado = minimo([2, 4], 3)
    assert resultado["possivel"] is False
    assert resultado["quantidade"] == 0
    assert resultado["formas"] == 0


def test_guloso_falha():
    resultado = minimo([1, 3, 4], 6)
    assert resultado["possivel"] is True
    assert resultado["quantidade"] == 2
    assert sum(resultado["usados"]) == 6


def test_contagem_sem_permutacoes():
    assert formas([1, 2, 5], 5) == 4


def test_validacao_valores():
    with pytest.raises(ValueError):
        minimo([0, 2], 4)
