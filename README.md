# G19_Programacao_Dinamica_PA_26.2

## NetPlanner — Dashboard de Rede com Programação Dinâmica

Dashboard web de planejamento de rede de TI que aplica os seis algoritmos da seção 4
(Programação Dinâmica). A tela principal mostra a topologia de roteadores (grafo) e um
painel com uma aba por algoritmo.

| Aba | Algoritmo | Responsável |
|---|---|---|
| Rotas | 4.6 Bellman-Ford | Dev A |
| Manutenção | 4.1 Interval Scheduling com pesos | Dev A |
| Tendência | 4.2 Maior Subsequência Crescente (LIS) | Dev A |
| Upgrade | 4.3 Mochila | Dev B |
| Cabeamento | 4.4 Selos | Dev B |
| Configs | 4.5 Alinhamento de sequências | Dev B |

### Requisitos

- Python 3.11 ou superior
- Navegador com acesso à internet (o Cytoscape.js é carregado via CDN)

### Instalação

```bash
python -m venv .venv
# Windows (Git Bash):  source .venv/Scripts/activate
# Linux/macOS:         source .venv/bin/activate
pip install -r requirements.txt
```

### Execução

Na raiz do projeto:

```bash
uvicorn backend.main:app --reload
```

Abra <http://localhost:8000>. A documentação interativa da API fica em <http://localhost:8000/docs>.

### Testes

```bash
pytest
```

### Estrutura

```
backend/
  main.py          descobre e registra automaticamente todo router em backend/routers/
  core/dados.py    carregar_topologia() — lê data/topologia.json
  algoritmos/      algoritmos puros (sem FastAPI), um arquivo por seção
  routers/         endpoints FastAPI, um arquivo por aba
frontend/
  index.html       carrega Cytoscape, app.js e as abas
  app.js           grafo principal + registro de abas (window.NetPlanner)
  tabs/            uma aba por arquivo, cada uma se registra sozinha
data/topologia.json  dados de exemplo compartilhados
tests/             testes pytest de cada algoritmo e endpoint
```

### Como adicionar uma aba

1. Crie `backend/routers/<nome>.py` com uma variável `router = APIRouter(prefix="/<nome>")`.
   O `main.py` registra o módulo sozinho.
2. Crie `frontend/tabs/<nome>.js` chamando `window.NetPlanner.registrarAba({ id, titulo, render })`.
   O `index.html` já lista os seis arquivos de abas; se um arquivo não existir, a aba apenas não aparece.

O `ctx` recebido em `render(container, ctx)` oferece `topologia`, `cy` (Cytoscape),
`destacarArestas(ids, cor)`, `destacarNos(ids, cor)`, `limparDestaques()` e `api(rota, corpo)`.
