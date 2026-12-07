"""Alinhamento de configurações linha a linha com Needleman-Wunsch.

Recorrência: dp[i][j] é o melhor score entre as linhas A[:i] e B[:j].
Igualdade vale +2, troca vale -1 e gaps valem -1.
Complexidade de tempo e memória O(len(A) * len(B)).
"""

from typing import Iterable


def alinhamento(a: str, b: str) -> dict:
    """Alinha duas configurações e devolve o score e as operações."""
    if not isinstance(a, str) or not isinstance(b, str):
        raise ValueError("a e b devem ser textos")

    linhas_a = _linhas(a)
    linhas_b = _linhas(b)
    n = len(linhas_a)
    m = len(linhas_b)

    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        dp[i][0] = dp[i - 1][0] - 1
    for j in range(1, m + 1):
        dp[0][j] = dp[0][j - 1] - 1

    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if _normalizar(linhas_a[i - 1]) == _normalizar(linhas_b[j - 1]):
                diagonal = dp[i - 1][j - 1] + 2
            else:
                diagonal = dp[i - 1][j - 1] - 1
            remocao = dp[i - 1][j] - 1
            insercao = dp[i][j - 1] - 1
            dp[i][j] = max(diagonal, remocao, insercao)

    operacoes: list[dict] = []
    i, j = n, m
    while i > 0 or j > 0:
        if i > 0 and j > 0:
            texto_a = _normalizar(linhas_a[i - 1])
            texto_b = _normalizar(linhas_b[j - 1])
            diagonal = dp[i - 1][j - 1] + (2 if texto_a == texto_b else -1)
            if dp[i][j] == diagonal:
                tipo = "igual" if texto_a == texto_b else "troca"
                operacoes.append({"tipo": tipo, "a": linhas_a[i - 1], "b": linhas_b[j - 1]})
                i -= 1
                j -= 1
                continue
        if i > 0 and dp[i][j] == dp[i - 1][j] - 1:
            operacoes.append({"tipo": "remocao", "a": linhas_a[i - 1], "b": None})
            i -= 1
        else:
            operacoes.append({"tipo": "insercao", "a": None, "b": linhas_b[j - 1]})
            j -= 1

    operacoes.reverse()
    return {"score": dp[n][m], "linhas": operacoes}


def alinhar_linhas(a: str, b: str) -> dict:
    """Nome alternativo explícito para reutilização."""
    return alinhamento(a, b)


def _linhas(texto: str) -> list[str]:
    if texto == "":
        return []
    return texto.splitlines()


def _normalizar(texto: str) -> str:
    return texto.strip()
