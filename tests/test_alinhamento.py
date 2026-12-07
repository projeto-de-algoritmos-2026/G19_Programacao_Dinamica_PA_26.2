import pytest

from backend.algoritmos.alinhamento import alinhamento


def test_textos_iguais():
    resultado = alinhamento("linha1\nlinha2", " linha1 \nlinha2 ")
    assert resultado["score"] == 4
    assert [linha["tipo"] for linha in resultado["linhas"]] == ["igual", "igual"]


def test_um_texto_vazio():
    resultado = alinhamento("", "linha1\nlinha2")
    assert [linha["tipo"] for linha in resultado["linhas"]] == ["insercao", "insercao"]
    assert resultado["linhas"][0]["a"] is None


def test_somente_remocoes():
    resultado = alinhamento("linha1\nlinha2", "")
    assert [linha["tipo"] for linha in resultado["linhas"]] == ["remocao", "remocao"]


def test_troca_simples():
    resultado = alinhamento("linha1\nlinha2", "linha1\nlinha3")
    assert resultado["score"] == 1
    assert resultado["linhas"][0]["tipo"] == "igual"
    assert resultado["linhas"][1]["tipo"] == "troca"


def test_entrada_invalida():
    with pytest.raises(ValueError):
        alinhamento(None, "linha")
