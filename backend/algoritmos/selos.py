"""Troco mínimo e contagem de combinações para cabos padrão.

Recorrência do mínimo: dp[v] = 1 + min(dp[v-s]).
Na contagem, as selos são percorridos primeiro e os valores depois, evitando
que permutações da mesma combinação sejam contadas separadamente.
Complexidade: O(alvo * len(valores)) para ambas as operações.
"""

from typing import Iterable


def formas(valores: Iterable[int], alvo: int) -> int:
    """Conta combinações que somam exatamente alvo."""
    if isinstance(alvo, bool) or not isinstance(alvo, int) or alvo < 0:
        raise ValueError("alvo deve ser um inteiro não negativo")

    selos = _validar_valores(valores)
    dp = [0] * (alvo + 1)
    dp[0] = 1
    for selo in selos:
        for valor in range(selo, alvo + 1):
            dp[valor] += dp[valor - selo]
    return dp[alvo]


def minimo(valores: Iterable[int], alvo: int) -> dict:
    """Calcula o menor número de peças e reconstrói uma combinação."""
    if isinstance(alvo, bool) or not isinstance(alvo, int) or alvo < 0:
        raise ValueError("alvo deve ser um inteiro não negativo")

    selos = _validar_valores(valores)
    dp = [float("inf")] * (alvo + 1)
    anterior = [-1] * (alvo + 1)
    dp[0] = 0

    for valor in range(1, alvo + 1):
        for selo in selos:
            if selo <= valor and dp[valor - selo] + 1 < dp[valor]:
                dp[valor] = dp[valor - selo] + 1
                anterior[valor] = selo

    if dp[alvo] == float("inf"):
        return {
            "possivel": False,
            "quantidade": 0,
            "usados": [],
            "formas": formas(selos, alvo),
        }

    usados: list[int] = []
    valor = alvo
    while valor > 0:
        selo = anterior[valor]
        usados.append(selo)
        valor -= selo

    return {
        "possivel": True,
        "quantidade": int(dp[alvo]),
        "usados": usados,
        "formas": formas(selos, alvo),
    }


def _validar_valores(valores: Iterable[int]) -> list[int]:
    selos: list[int] = []
    for selo in valores:
        if isinstance(selo, bool) or not isinstance(selo, int) or selo <= 0:
            raise ValueError("valores dos selos devem ser inteiros positivos")
        selos.append(selo)
    return sorted(set(selos), reverse=False)
