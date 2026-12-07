"""Testes do Interval Scheduling com pesos (4.1): algoritmo puro e /manutencao/agendar."""

import itertools
import random

from fastapi.testclient import TestClient

from backend.algoritmos.scheduling import agendar
from backend.main import app

cliente = TestClient(app)


def t(nome: str, ini: float, fim: float, prioridade: float) -> dict:
    return {"nome": nome, "ini": ini, "fim": fim, "prioridade": prioridade}


def nomes(tarefas: list[dict]) -> list[str]:
    return [x["nome"] for x in tarefas]


def test_vazio():
    assert agendar([]) == ([], 0)


def test_um_elemento():
    sel, total = agendar([t("A", 1, 2, 7)])
    assert nomes(sel) == ["A"]
    assert total == 7


def test_guloso_por_prioridade_falha():
    # Guloso pega "Grande" (10); o ótimo é "Esq" + "Dir" = 12.
    tarefas = [t("Grande", 0, 10, 10), t("Esq", 0, 5, 6), t("Dir", 5, 10, 6)]
    sel, total = agendar(tarefas)
    assert total == 12
    assert nomes(sel) == ["Esq", "Dir"]


def test_intervalos_que_se_tocam_sao_compativeis():
    sel, total = agendar([t("A", 9, 11, 5), t("B", 11, 13, 5)])
    assert total == 10
    assert nomes(sel) == ["A", "B"]


def test_empates():
    # Duas soluções valem 10; a resposta deve ter prioridade total 10 e ser válida.
    tarefas = [t("A", 0, 4, 10), t("B", 0, 2, 5), t("C", 2, 4, 5)]
    sel, total = agendar(tarefas)
    assert total == 10
    assert sum(x["prioridade"] for x in sel) == 10
    _sem_sobreposicao(sel)


def test_topologia_padrao():
    tarefas = [
        t("Atualizar firmware R1", 9, 11, 5),
        t("Backup do servidor", 10, 13, 8),
        t("Trocar switch", 12, 14, 10),
    ]
    sel, total = agendar(tarefas)
    assert total == 15
    assert nomes(sel) == ["Atualizar firmware R1", "Trocar switch"]


def _sem_sobreposicao(sel: list[dict]) -> None:
    ordenadas = sorted(sel, key=lambda x: x["ini"])
    for a, b in zip(ordenadas, ordenadas[1:]):
        assert a["fim"] <= b["ini"]


def test_contra_forca_bruta():
    rng = random.Random(42)
    for _ in range(200):
        n = rng.randint(0, 7)
        tarefas = []
        for i in range(n):
            ini = rng.randint(0, 10)
            tarefas.append(t(f"T{i}", ini, ini + rng.randint(1, 5), rng.randint(0, 10)))
        melhor = 0
        for k in range(n + 1):
            for comb in itertools.combinations(tarefas, k):
                ok = all(a["fim"] <= b["ini"] or b["fim"] <= a["ini"] for a, b in itertools.combinations(comb, 2))
                if ok:
                    melhor = max(melhor, sum(x["prioridade"] for x in comb))
        sel, total = agendar(tarefas)
        assert total == melhor
        assert sum(x["prioridade"] for x in sel) == total
        _sem_sobreposicao(sel)


# ---------- endpoint ----------

def test_endpoint_agendar():
    corpo = {"tarefas": [t("Backup", 10, 13, 8), t("Firmware", 9, 11, 5), t("Switch", 12, 14, 10)]}
    r = cliente.post("/manutencao/agendar", json=corpo)
    assert r.status_code == 200
    dados = r.json()
    assert dados["prioridade_total"] == 15
    assert nomes(dados["selecionadas"]) == ["Firmware", "Switch"]


def test_endpoint_fim_antes_do_inicio_422():
    r = cliente.post("/manutencao/agendar", json={"tarefas": [t("X", 5, 3, 1)]})
    assert r.status_code == 422
