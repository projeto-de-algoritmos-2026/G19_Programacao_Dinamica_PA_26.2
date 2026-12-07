"""4.1 Interval Scheduling com pesos (Weighted Interval Scheduling).

Tarefas ordenadas por horário de término: f_1 <= f_2 <= ... <= f_n.
p(j) = maior índice i < j tal que a tarefa i é compatível com j (f_i <= s_j),
ou 0 se não houver nenhuma. Calculado com busca binária (bisect_right) sobre os
términos, então intervalos que apenas se tocam (fim == ini) são compatíveis.

Recorrência:
    OPT(0) = 0
    OPT(j) = max( OPT(j-1),            # não usa a tarefa j
                  w_j + OPT(p(j)) )    # usa j e só as compatíveis antes dela

Reconstrução: voltando de j = n, a tarefa j entra na solução quando
w_j + OPT(p(j)) > OPT(j-1); então saltamos para p(j), senão para j-1.

Complexidade: O(n log n) para ordenar e calcular p(j); O(n) para a tabela.
"""

from bisect import bisect_right
from typing import Any


def agendar(tarefas: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], float]:
    """Escolhe tarefas sem sobreposição com a maior soma de `prioridade`.

    Cada tarefa é um dict com `nome`, `ini`, `fim` e `prioridade`.
    Devolve (selecionadas ordenadas por início, prioridade_total).
    """
    for t in tarefas:
        if t["fim"] < t["ini"]:
            raise ValueError(f"tarefa '{t['nome']}' termina antes de começar")
        if t["prioridade"] < 0:
            raise ValueError(f"tarefa '{t['nome']}' tem prioridade negativa")

    ordem = sorted(tarefas, key=lambda t: t["fim"])
    n = len(ordem)
    fins = [t["fim"] for t in ordem]

    # p[j] (1-indexado): quantas tarefas terminam até o início de j = índice da última compatível.
    p = [0] * (n + 1)
    for j in range(1, n + 1):
        p[j] = bisect_right(fins, ordem[j - 1]["ini"], 0, j - 1)

    opt: list[float] = [0] * (n + 1)
    for j in range(1, n + 1):
        w = ordem[j - 1]["prioridade"]
        opt[j] = max(opt[j - 1], w + opt[p[j]])

    # Reconstrução iterativa (evita recursão profunda).
    escolhidas: list[dict[str, Any]] = []
    j = n
    while j > 0:
        w = ordem[j - 1]["prioridade"]
        if w + opt[p[j]] > opt[j - 1]:
            escolhidas.append(ordem[j - 1])
            j = p[j]
        else:
            j -= 1
    escolhidas.reverse()
    return escolhidas, opt[n]
