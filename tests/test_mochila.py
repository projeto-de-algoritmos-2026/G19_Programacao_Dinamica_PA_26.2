import itertools
import random

import pytest

from backend.algoritmos.mochila import mochila


def forca_bruta(itens, capacidade):
    melhor = (0, 0, [])
    for tamanho in range(len(itens) + 1):
        for combinacao in itertools.combinations(itens, tamanho):
            peso = sum(item["peso"] for item in combinacao)
            valor = sum(item["valor"] for item in combinacao)
            if peso <= capacidade and valor > melhor[0]:
                melhor = (valor, peso, [item["nome"] for item in combinacao])
    return melhor


def test_capacidade_zero():
    assert mochila([{"nome": "A", "peso": 1, "valor": 2}], 0) == {
        "valor_total": 0, "peso_total": 0, "escolhidos": []
    }


def test_nenhum_item_cabe():
    assert mochila([{"nome": "A", "peso": 10, "valor": 5}], 9)["escolhidos"] == []


def test_caso_classico():
    itens = [
        {"nome": "livro", "peso": 2, "valor": 6},
        {"nome": "camera", "peso": 2, "valor": 8},
        {"nome": "radio", "peso": 1, "valor": 4},
    ]
    assert mochila(itens, 3)["valor_total"] == 12


def test_validacao_peso_negativo():
    with pytest.raises(ValueError):
        mochila([{"nome": "A", "peso": -1, "valor": 3}], 10)


def test_comparacao_com_forca_bruta():
    random.seed(7)
    for _ in range(30):
        itens = [
            {"nome": f"i{indice}", "peso": random.randint(0, 8), "valor": random.randint(0, 15)}
            for indice in range(random.randint(1, 7))
        ]
        capacidade = random.randint(0, 12)
        resultado = mochila(itens, capacidade)
        esperado = forca_bruta(itens, capacidade)
        assert resultado["valor_total"] == esperado[0]
