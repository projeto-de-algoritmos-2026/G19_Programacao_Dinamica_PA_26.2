"""Mochila 0/1 para selecionar upgrades de rede.

Recorrência: dp[i][w] = max(dp[i-1][w], valor[i-1] + dp[i-1][w-peso[i-1]])
quando o item cabe na capacidade w. Complexidade O(n * capacidade).
"""

from typing import Iterable, Mapping


def mochila(itens: Iterable[Mapping[str, object]], capacidade: int) -> dict:
    """Resolve a mochila 0/1 e reconstrói os itens escolhidos."""
    if isinstance(capacidade, bool) or not isinstance(capacidade, int) or capacidade < 0:
        raise ValueError("capacidade deve ser um inteiro não negativo")

    itens_lista = list(itens)
    pesos: list[int] = []
    valores: list[int] = []
    nomes: list[str] = []

    for item in itens_lista:
        nome = item.get("nome")
        peso = item.get("peso")
        valor = item.get("valor")
        if not isinstance(nome, str):
            raise ValueError("nome do item deve ser texto")
        if isinstance(peso, bool) or not isinstance(peso, int) or peso < 0:
            raise ValueError("peso do item deve ser um inteiro não negativo")
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise ValueError("valor do item deve ser um inteiro")
        nomes.append(nome)
        pesos.append(peso)
        valores.append(valor)

    n = len(itens_lista)
    dp = [[0] * (capacidade + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        peso = pesos[i - 1]
        valor = valores[i - 1]
        for w in range(capacidade + 1):
            dp[i][w] = dp[i - 1][w]
            if peso <= w:
                dp[i][w] = max(dp[i][w], valor + dp[i - 1][w - peso])

    peso_total = 0
    valor_total = dp[n][capacidade]
    escolhidos: list[str] = []
    w = capacidade
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            escolhido = i - 1
            escolhidos.append(nomes[escolhido])
            peso_total += pesos[escolhido]
            w -= pesos[escolhido]

    escolhidos.reverse()
    return {
        "valor_total": valor_total,
        "peso_total": peso_total,
        "escolhidos": escolhidos,
    }


def otimizar_mochila(itens: Iterable[Mapping[str, object]], capacidade: int) -> dict:
    """Nome explícito usado pelo router de upgrades."""
    return mochila(itens, capacidade)


def mochila_1d(itens: Iterable[Mapping[str, object]], capacidade: int) -> dict:
    """Versão opcional em uma dimensão, com complexidade de memória O(capacidade)."""
    if isinstance(capacidade, bool) or not isinstance(capacidade, int) or capacidade < 0:
        raise ValueError("capacidade deve ser um inteiro não negativo")

    itens_lista = list(itens)
    dp = [0] * (capacidade + 1)
    peso_por_valor: list[int] = [0] * (capacidade + 1)

    for item in itens_lista:
        peso = item["peso"]
        valor = item["valor"]
        if isinstance(peso, bool) or not isinstance(peso, int) or peso < 0:
            raise ValueError("peso do item deve ser um inteiro não negativo")
        if isinstance(valor, bool) or not isinstance(valor, int):
            raise ValueError("valor do item deve ser um inteiro")
        for w in range(capacidade, peso - 1, -1):
            candidato = valor + dp[w - peso]
            if candidato > dp[w]:
                dp[w] = candidato
                peso_por_valor[w] = peso_por_valor[w - peso] + peso

    return {
        "valor_total": dp[capacidade],
        "peso_total": peso_por_valor[capacidade],
        "escolhidos": [],
    }
