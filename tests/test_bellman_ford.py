"""Testes do Bellman-Ford (4.6): algoritmo puro e endpoints /rotas/*."""

from fastapi.testclient import TestClient

from backend.algoritmos.bellman_ford import INF, bellman_ford, reconstruir_caminho
from backend.main import app

cliente = TestClient(app)


def aresta(de: str, para: str, custo: float) -> dict:
    return {"de": de, "para": para, "custo": custo}


def test_grafo_simples():
    nos = ["A", "B", "C"]
    enlaces = [aresta("A", "B", 1), aresta("B", "C", 2), aresta("A", "C", 5)]
    dist, pred, passos, ciclo = bellman_ford(nos, enlaces, "A")
    assert ciclo is None
    assert dist == {"A": 0, "B": 1, "C": 3}
    assert reconstruir_caminho(pred, "C", "A") == ["A", "B", "C"]
    assert passos[0]["iteracao"] == 0


def test_aresta_negativa_sem_ciclo():
    # Mesmo grafo de data/topologia.json: R3 -> R2 tem custo -2.
    nos = ["R1", "R2", "R3", "R4"]
    enlaces = [aresta("R1", "R2", 4), aresta("R1", "R3", 5), aresta("R3", "R2", -2), aresta("R2", "R4", 3)]
    dist, pred, _, ciclo = bellman_ford(nos, enlaces, "R1")
    assert ciclo is None
    assert dist["R4"] == 6
    assert reconstruir_caminho(pred, "R4", "R1") == ["R1", "R3", "R2", "R4"]


def test_ciclo_negativo():
    nos = ["A", "B", "C", "D"]
    enlaces = [aresta("A", "B", 1), aresta("B", "C", -3), aresta("C", "B", 1), aresta("C", "D", 2)]
    _, _, _, ciclo = bellman_ford(nos, enlaces, "A")
    assert ciclo is not None
    assert set(ciclo) == {"B", "C"}


def test_ciclo_negativo_inalcancavel_nao_e_reportado():
    nos = ["A", "B", "X", "Y"]
    enlaces = [aresta("A", "B", 1), aresta("X", "Y", -5), aresta("Y", "X", 1)]
    dist, _, _, ciclo = bellman_ford(nos, enlaces, "A")
    assert ciclo is None
    assert dist["X"] == INF


def test_no_inalcancavel():
    nos = ["A", "B", "C"]
    enlaces = [aresta("A", "B", 2)]
    dist, pred, _, ciclo = bellman_ford(nos, enlaces, "A")
    assert ciclo is None
    assert dist["C"] == INF
    assert reconstruir_caminho(pred, "C", "A") is None


def test_parada_antecipada():
    # Cadeia já em ordem: converge na 1ª passada, a 2ª não muda nada e para.
    nos = ["A", "B", "C", "D", "E"]
    enlaces = [aresta("A", "B", 1), aresta("B", "C", 1), aresta("C", "D", 1), aresta("D", "E", 1)]
    _, _, passos, _ = bellman_ford(nos, enlaces, "A")
    assert len(passos) == 3  # inicialização + 1 passada útil + 1 passada sem mudanças
    assert passos[-1]["alterados"] == []


# ---------- endpoints ----------

def test_endpoint_caminho_contrato():
    r = cliente.post("/rotas/caminho", json={"origem": "R1", "destino": "R4"})
    assert r.status_code == 200
    assert r.json() == {"caminho": ["R1", "R3", "R2", "R4"], "custo": 6, "ciclo_negativo": None}


def test_endpoint_caminho_com_ciclo_negativo():
    enlaces = [
        {"de": "R1", "para": "R2", "custo": 1},
        {"de": "R2", "para": "R3", "custo": -4},
        {"de": "R3", "para": "R2", "custo": 1},
        {"de": "R3", "para": "R4", "custo": 1},
    ]
    r = cliente.post("/rotas/caminho", json={"origem": "R1", "destino": "R4", "enlaces": enlaces})
    corpo = r.json()
    assert corpo["caminho"] is None
    assert set(corpo["ciclo_negativo"]) == {"R2", "R3"}


def test_endpoint_passos_infinito_vira_null():
    r = cliente.post("/rotas/passos", json={"origem": "R1"})
    assert r.status_code == 200
    corpo = r.json()
    inicial = corpo["passos"][0]
    assert inicial["dist"] == {"R1": 0, "R2": None, "R3": None, "R4": None}
    assert corpo["passos"][-1]["dist"]["R4"] == 6
    assert corpo["ciclo_negativo"] is None


def test_endpoint_no_desconhecido_422():
    r = cliente.post("/rotas/caminho", json={"origem": "R1", "destino": "R99"})
    assert r.status_code == 422
