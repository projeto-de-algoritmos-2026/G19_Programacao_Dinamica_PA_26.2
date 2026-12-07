"""4.6 Algoritmo de Bellman-Ford (menor caminho com pesos negativos).

Recorrência (programação dinâmica):
    OPT(i, v) = menor custo de origem -> v usando no máximo i arestas
    OPT(0, origem) = 0 ; OPT(0, v) = +inf para v != origem
    OPT(i, v) = min( OPT(i-1, v),  min_{(u,v) in E} OPT(i-1, u) + c(u, v) )

Como um caminho simples tem no máximo V-1 arestas, OPT(V-1, v) é a resposta.
Na prática guardamos apenas um vetor `dist` e relaxamos todas as arestas
V-1 vezes (versão "in-place", que converge igual ou mais rápido).

Parada antecipada: se uma passada inteira não altera nada, as distâncias já
são finais e nenhum ciclo negativo é alcançável a partir da origem.

Ciclo negativo: se após V-1 passadas ainda for possível relaxar alguma aresta,
existe um ciclo de custo negativo alcançável a partir da origem.

Complexidade: tempo O(V * E), memória O(V) (+ O(V * iterações) para os passos).
"""

from typing import Any, Optional

INF = float("inf")


def _para_json(valor: float) -> Optional[float]:
    """Converte infinito em None (o contrato da API usa null para infinito)."""
    return None if valor == INF else valor


def bellman_ford(
    nos: list[str], enlaces: list[dict[str, Any]], origem: str
) -> tuple[dict[str, float], dict[str, Optional[str]], list[dict[str, Any]], Optional[list[str]]]:
    """Executa Bellman-Ford a partir de `origem` em um grafo dirigido.

    Cada enlace é um dict com `de`, `para` e `custo` (aresta dirigida de -> para).

    Devolve (dist, pred, passos, ciclo):
      - dist:   menor custo até cada nó (float("inf") se inalcançável);
      - pred:   predecessor de cada nó no caminho mínimo (None para origem/inalcançável);
      - passos: estado ao fim de cada iteração (iteração 0 = inicialização),
                com `dist` (infinito -> None), `pred` e a lista `alterados`;
      - ciclo:  lista de nós de um ciclo negativo alcançável, ou None.
    """
    if origem not in nos:
        raise ValueError(f"origem desconhecida: {origem}")

    dist: dict[str, float] = {v: INF for v in nos}
    pred: dict[str, Optional[str]] = {v: None for v in nos}
    dist[origem] = 0

    def foto(iteracao: int, alterados: list[str]) -> dict[str, Any]:
        return {
            "iteracao": iteracao,
            "dist": {v: _para_json(d) for v, d in dist.items()},
            "pred": dict(pred),
            "alterados": alterados,
        }

    passos = [foto(0, [origem])]

    # V-1 passadas de relaxamento: ao fim da passada i, dist[v] <= OPT(i, v).
    for i in range(1, len(nos)):
        alterados: list[str] = []
        for e in enlaces:
            u, v, c = e["de"], e["para"], e["custo"]
            if dist[u] != INF and dist[u] + c < dist[v]:
                dist[v] = dist[u] + c
                pred[v] = u
                if v not in alterados:
                    alterados.append(v)
        passos.append(foto(i, alterados))
        if not alterados:  # parada antecipada: nada mudou, distâncias são finais
            return dist, pred, passos, None

    # Passada extra: se ainda relaxa, há ciclo negativo.
    for e in enlaces:
        u, v, c = e["de"], e["para"], e["custo"]
        if dist[u] != INF and dist[u] + c < dist[v]:
            pred[v] = u
            return dist, pred, passos, _extrair_ciclo(pred, v, len(nos))

    return dist, pred, passos, None


def _extrair_ciclo(pred: dict[str, Optional[str]], v: str, n: int) -> list[str]:
    """Encontra o ciclo negativo seguindo `pred` a partir de um nó que ainda relaxou.

    Andar n vezes para trás garante cair dentro do ciclo; depois percorremos o
    ciclo até voltar ao mesmo nó e invertemos para ficar no sentido das arestas.
    """
    x = v
    for _ in range(n):
        x = pred[x]  # type: ignore[assignment]
    ciclo = [x]
    y = pred[x]
    while y != x:
        ciclo.append(y)  # type: ignore[arg-type]
        y = pred[y]  # type: ignore[index]
    ciclo.reverse()
    return ciclo


def reconstruir_caminho(pred: dict[str, Optional[str]], destino: str, origem: Optional[str] = None) -> Optional[list[str]]:
    """Segue `pred` a partir do destino até a origem e inverte a lista.

    Devolve None se o destino for inalcançável (sem predecessor e diferente da origem).
    """
    if destino not in pred:
        return None
    caminho = [destino]
    atual = destino
    visitados = {destino}
    while pred[atual] is not None:
        atual = pred[atual]  # type: ignore[assignment]
        if atual in visitados:  # proteção contra laço (só ocorre com ciclo negativo)
            return None
        visitados.add(atual)
        caminho.append(atual)
    caminho.reverse()
    if origem is not None and caminho[0] != origem:
        return None
    return caminho
