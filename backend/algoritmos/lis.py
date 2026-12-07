"""4.2 Maior Subsequência Estritamente Crescente (LIS), versão O(n log n).

Formulação de PD clássica (O(n^2)):
    L(j) = 1 + max{ L(i) : i < j e a_i < a_j }   (ou 1 se não houver i)
    resposta = max_j L(j)

Versão O(n log n) usada aqui (técnica dos `tails`):
    tails[k] = menor valor final possível de uma subsequência estritamente
               crescente de tamanho k+1 vista até agora.
    Para cada elemento x, bisect_left acha a primeira posição k com
    tails[k] >= x e coloca x ali (ou no fim). Usamos bisect_left porque a
    subsequência é ESTRITAMENTE crescente: um valor igual não a estende.
    A posição k+1 é exatamente L(j), o tamanho da maior subsequência que
    termina naquele elemento.

Reconstrução:
    Para devolver sempre a MESMA resposta (a primeira em ordem de índices,
    como no exemplo do contrato), calculamos também
        C(j) = tamanho da maior subsequência crescente que COMEÇA em j,
    rodando a mesma técnica na série invertida e negada. Depois andamos da
    esquerda para a direita pegando o primeiro j com C(j) == faltam e
    a_j > último valor escolhido.

Regra de alerta (degradação do enlace):
    alerta = tamanho >= max(4, n / 2)
    Ou seja, a latência subiu em pelo menos 4 medições e em pelo menos metade
    da série. O mínimo de 4 evita alarmes em séries muito curtas.

Complexidade: tempo O(n log n), memória O(n).
"""

from bisect import bisect_left
from typing import Any


def tamanhos_terminando_em(serie: list[float]) -> list[int]:
    """L(j) para cada j: tamanho da maior subsequência estritamente crescente que termina em j."""
    tails: list[float] = []
    L: list[int] = []
    for x in serie:
        k = bisect_left(tails, x)
        if k == len(tails):
            tails.append(x)
        else:
            tails[k] = x
        L.append(k + 1)
    return L


def lis(serie: list[float]) -> tuple[list[int], list[float]]:
    """Devolve (índices, valores) da primeira (em ordem de índices) LIS estritamente crescente."""
    if not serie:
        return [], []
    # C(j) = maior crescente começando em j  <=>  maior crescente terminando em j
    # na série invertida e negada (inverter troca "começa" por "termina" e negar
    # troca "crescente" por "decrescente", que é o que a inversão exige).
    invertida_negada = [-x for x in reversed(serie)]
    C = list(reversed(tamanhos_terminando_em(invertida_negada)))
    tamanho = max(C)

    indices: list[int] = []
    faltam = tamanho
    ultimo = float("-inf")
    for j, x in enumerate(serie):
        if faltam == 0:
            break
        if C[j] == faltam and x > ultimo:
            indices.append(j)
            ultimo = x
            faltam -= 1
    return indices, [serie[i] for i in indices]


def analisar(serie: list[float]) -> dict[str, Any]:
    """Aplica a LIS à série de latência e decide se há alerta de degradação."""
    indices, valores = lis(serie)
    tamanho = len(indices)
    # Regra documentada no topo do módulo: tamanho >= max(4, metade da série).
    alerta = tamanho >= max(4, len(serie) / 2)
    return {"tamanho": tamanho, "indices": indices, "valores": valores, "alerta": alerta}
