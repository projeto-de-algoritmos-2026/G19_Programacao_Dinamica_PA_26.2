# Grupo 19 — NetPlanner

Dashboard web para planejamento de redes de TI, desenvolvido para aplicar
algoritmos de **Programação Dinâmica** a problemas de roteamento, manutenção,
monitoramento de enlaces, upgrades, cabeamento e comparação de configurações.

## Integrantes

| Matrícula | Nome |
| :---: | :--- |
| 241025990 | Pedro Henrique Ferreira Xavier |
| 241040350 | Philipe Amancio Reis Caetano |

---

## Vídeo de apresentação

[![Assistir ao vídeo de apresentação](https://img.youtube.com/vi/eb3d2ghN6Es/hqdefault.jpg)](https://www.youtube.com/watch?v=eb3d2ghN6Es)

---

## Objetivos

- Implementar e demonstrar seis algoritmos de Programação Dinâmica.
- Aplicar cada algoritmo a uma necessidade prática de planejamento de redes.
- Apresentar a topologia em um grafo interativo de roteadores e enlaces.
- Permitir a exploração dos dados e resultados por meio de abas e formulários.
- Separar a lógica dos algoritmos, a API e a interface web.

## Aplicação

O NetPlanner é composto por uma API em **Python com FastAPI** e uma interface
web em **HTML e JavaScript puro**. A tela principal apresenta a topologia da
rede em um grafo interativo com Cytoscape.js. Um painel de abas permite executar
os algoritmos usando os dados da topologia ou entradas informadas pelo usuário.

| Aba | Problema resolvido |
| --- | --- |
| **Rotas** | Menor caminho entre roteadores e detecção de ciclos negativos. |
| **Manutenção** | Seleção de tarefas sem sobreposição, maximizando a prioridade. |
| **Tendência** | Identificação de uma subsequência crescente nas medições de latência. |
| **Upgrade** | Seleção de upgrades dentro de um orçamento. |
| **Cabeamento** | Cálculo do número mínimo de cabos padrão para cobrir distâncias. |
| **Configs** | Alinhamento e comparação de configurações de roteadores. |

## Algoritmos

### Bellman-Ford — rotas

Calcula os menores caminhos a partir de um roteador, aceitando enlaces com
custos negativos e detectando ciclos negativos.

- Tempo: O(V × E), com parada antecipada quando uma iteração não altera as
  distâncias.
- Espaço: O(V).

### Interval Scheduling com pesos — manutenção

Seleciona tarefas não sobrepostas maximizando a soma das prioridades. Os
intervalos que apenas se tocam são compatíveis.

- Tempo: O(n log n), incluindo ordenação e busca dos predecessores compatíveis.
- Espaço: O(n).

### Maior Subsequência Crescente (LIS) — tendência

Encontra uma subsequência estritamente crescente nas medições de latência e
retorna seus índices e valores para visualização.

- Tempo: O(n log n).
- Espaço: O(n).

### Mochila 0/1 — upgrade

Escolhe upgrades de enlaces sem ultrapassar o orçamento, maximizando o ganho
total. Cada upgrade pode ser escolhido no máximo uma vez.

- Tempo: O(n × capacidade).
- Espaço: O(n × capacidade), usando a tabela de programação dinâmica.

### Troco mínimo e contagem de combinações — cabeamento

Calcula a menor quantidade de cabos padrão necessária para uma distância e
conta as combinações possíveis. Se a distância não puder ser formada, informa
que o alvo é impossível.

- Tempo: O(alvo × quantidade de cabos padrão).
- Espaço: O(alvo).

### Needleman-Wunsch — configurações

Alinha duas configurações linha a linha. Linhas iguais recebem pontuação +2;
trocas e gaps recebem -1. O resultado classifica cada linha como igual, troca,
remoção ou inserção.

- Tempo: O(n × m).
- Espaço: O(n × m).

## API

Os endpoints recebem e retornam JSON. Erros de validação seguem o padrão do
FastAPI (HTTP 422).

| Método e rota | Entrada principal |
| --- | --- |
| `POST /rotas/caminho` | `{"origem": "R1", "destino": "R4"}` |
| `POST /rotas/passos` | `{"origem": "R1"}` |
| `POST /manutencao/agendar` | `{"tarefas": [{"nome": "Backup", "ini": 10, "fim": 13, "prioridade": 8}]}` |
| `POST /tendencia/analisar` | `{"serie": [12, 13, 15, 14, 18]}` |
| `POST /mochila/otimizar` | `{"itens": [{"nome": "AP WiFi 6", "peso": 600, "valor": 7}], "capacidade": 3000}` |
| `POST /selos/minimo` | `{"valores": [1, 3, 5, 10], "alvo": 27}` |
| `POST /configs/diff` | `{"a": "linha1\nlinha2", "b": "linha1\nlinha3"}` |

O endpoint `GET /topologia` disponibiliza os nós, enlaces, tarefas, exemplos de
configuração e comprimentos de cabo padrão definidos em
`data/topologia.json`.

## Estrutura do projeto

```text
.
├── backend/
│   ├── main.py                  # Inicialização da API e registro automático dos routers
│   ├── core/                    # Leitura dos dados compartilhados da topologia
│   ├── algoritmos/              # Implementações dos seis algoritmos
│   └── routers/                 # Endpoints organizados por funcionalidade
├── data/
│   └── topologia.json           # Topologia e dados iniciais do dashboard
├── frontend/
│   ├── index.html               # Página principal
│   ├── app.js                   # Grafo e registro das abas
│   ├── style.css                # Estilos da aplicação
│   └── tabs/                    # Interfaces dos algoritmos
└── tests/                       # Testes automatizados com pytest
```

## Como executar

É necessário ter **Python 3.11 ou superior** instalado. Na raiz do projeto,
crie e ative um ambiente virtual e instale as dependências:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install fastapi uvicorn pytest httpx
```

Inicie a aplicação:

```powershell
python -m uvicorn backend.main:app --reload
```

Abra <http://localhost:8000/> no navegador. A interface usa Cytoscape.js via
CDN e não requer etapa de build.

## Testes

Execute os testes automatizados a partir da raiz do projeto:

```powershell
python -m pytest
```
