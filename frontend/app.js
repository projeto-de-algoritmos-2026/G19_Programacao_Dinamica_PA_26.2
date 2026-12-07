// NetPlanner — núcleo do frontend (Fase 0, congelado).
// Desenha o grafo principal com Cytoscape e expõe window.NetPlanner para as abas.
//
// Uso em frontend/tabs/<nome>.js:
//   window.NetPlanner.registrarAba({ id, titulo, render(container, ctx) { ... } });
//
// ctx entregue ao render:
//   ctx.topologia                 objeto carregado de GET /topologia
//   ctx.cy                        instância do Cytoscape (grafo principal)
//   ctx.destacarArestas(ids, cor) pinta as arestas (ids dos enlaces, ex.: ["e1","e3"])
//   ctx.destacarNos(ids, cor)     pinta os nós (extra, ex.: ciclo negativo)
//   ctx.limparDestaques()         remove todos os destaques
//   ctx.api(rota, corpo)          POST JSON e devolve o JSON da resposta (lança Error se falhar)

(function () {
  "use strict";

  const abas = [];          // abas registradas, na ordem de carregamento
  let ctx = null;           // contexto criado depois que a topologia carrega
  let abaAtual = null;

  // ---------- API pública ----------
  window.NetPlanner = {
    registrarAba(aba) {
      if (!aba || !aba.id || typeof aba.render !== "function") {
        console.warn("NetPlanner: aba inválida", aba);
        return;
      }
      if (abas.some((a) => a.id === aba.id)) return; // evita registro duplicado
      abas.push(aba);
      if (ctx) desenharMenu(); // aba registrada depois da inicialização
    },
  };

  // ---------- utilidades ----------
  async function api(rota, corpo) {
    const resp = await fetch(rota, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(corpo),
    });
    const dados = await resp.json().catch(() => ({}));
    if (!resp.ok) {
      const det = dados && dados.detail;
      const msg = typeof det === "string" ? det : JSON.stringify(det || dados);
      throw new Error(`HTTP ${resp.status}: ${msg}`);
    }
    return dados;
  }

  // ---------- grafo ----------
  function criarGrafo(topologia) {
    const elementos = [];
    // Campos opcionais da topologia: "rotulos" (nome exibido sob o id) e "posicoes" (layout fixo).
    const rotulos = topologia.rotulos || {};
    const posicoes = topologia.posicoes || {};
    topologia.nos.forEach((n) => {
      const el = { data: { id: n, label: rotulos[n] ? `${n}\n${rotulos[n]}` : n } };
      if (posicoes[n]) el.position = { x: posicoes[n].x, y: posicoes[n].y };
      elementos.push(el);
    });
    const temPosicoes = topologia.nos.every((n) => posicoes[n]);
    topologia.enlaces.forEach((e) =>
      elementos.push({
        data: { id: e.id, source: e.de, target: e.para, custo: e.custo, label: `${e.custo} (${e.id})` },
      })
    );

    return cytoscape({
      container: document.getElementById("grafo"),
      elements: elementos,
      // Posições do JSON quando existirem; senão círculo (redes pequenas) ou layout automático.
      layout: temPosicoes
        ? { name: "preset", padding: 40 }
        : { name: topologia.nos.length <= 6 ? "circle" : "cose", padding: 40, animate: false },
      wheelSensitivity: 0.2,
      style: [
        {
          selector: "node",
          style: {
            "background-color": "#2b6cb0", label: "data(label)", color: "#fff",
            "text-valign": "center", "text-halign": "center", "font-weight": "bold",
            "text-wrap": "wrap", "font-size": 11, shape: "round-rectangle",
            width: 78, height: 42, "border-width": 3, "border-color": "#1a365d",
          },
        },
        {
          selector: "edge",
          style: {
            width: 3, "line-color": "#a0aec0", "target-arrow-color": "#a0aec0",
            "target-arrow-shape": "triangle", "curve-style": "bezier",
            label: "data(label)", "font-size": 12, "text-rotation": "autorotate", "text-background-color": "#fff",
            "text-background-opacity": 1, "text-background-padding": 2,
          },
        },
        {
          selector: "edge.destaque",
          style: { width: 6, "line-color": "data(cor)", "target-arrow-color": "data(cor)" },
        },
        {
          selector: "node.destaque",
          style: { "background-color": "data(cor)", "border-color": "#1a202c" },
        },
      ],
    });
  }

  function destacarArestas(cy, ids, cor) {
    (ids || []).forEach((id) => {
      const el = cy.getElementById(id);
      if (el && el.nonempty()) el.data("cor", cor || "#dd6b20").addClass("destaque");
    });
  }

  function destacarNos(cy, ids, cor) {
    (ids || []).forEach((id) => {
      const el = cy.getElementById(id);
      if (el && el.nonempty()) el.data("cor", cor || "#dd6b20").addClass("destaque");
    });
  }

  function limparDestaques(cy) {
    cy.elements().removeClass("destaque");
  }

  // ---------- abas ----------
  function desenharMenu() {
    const nav = document.getElementById("abas");
    nav.innerHTML = "";
    abas.forEach((aba) => {
      const b = document.createElement("button");
      b.textContent = aba.titulo || aba.id;
      b.dataset.id = aba.id;
      if (abaAtual === aba.id) b.classList.add("ativa");
      b.addEventListener("click", () => abrirAba(aba.id));
      nav.appendChild(b);
    });
    if (!abaAtual && abas.length) abrirAba(abas[0].id);
    if (!abas.length) {
      document.getElementById("conteudo-aba").innerHTML = '<p class="dica">Nenhuma aba carregada.</p>';
    }
  }

  function abrirAba(id) {
    const aba = abas.find((a) => a.id === id);
    if (!aba) return;
    abaAtual = id;
    document.querySelectorAll("#abas button").forEach((b) => b.classList.toggle("ativa", b.dataset.id === id));
    ctx.limparDestaques();
    const container = document.getElementById("conteudo-aba");
    container.innerHTML = "";
    try {
      aba.render(container, ctx);
    } catch (err) {
      console.error(err);
      container.innerHTML = `<p class="erro">Erro ao abrir a aba: ${err.message}</p>`;
    }
  }

  // ---------- inicialização ----------
  // "load" espera todos os <script> (inclusive os que falharam), então todas as abas já se registraram.
  window.addEventListener("load", async () => {
    try {
      const resp = await fetch("/topologia");
      const topologia = await resp.json();
      const cy = criarGrafoSeguro(topologia);
      ctx = {
        topologia,
        cy,
        destacarArestas: (ids, cor) => destacarArestas(cy, ids, cor),
        destacarNos: (ids, cor) => destacarNos(cy, ids, cor),
        limparDestaques: () => limparDestaques(cy),
        api,
      };
      desenharMenu();
    } catch (err) {
      console.error(err);
      document.getElementById("conteudo-aba").innerHTML =
        `<p class="erro">Não foi possível carregar /topologia: ${err.message}</p>`;
    }
  });

  function criarGrafoSeguro(topologia) {
    if (typeof cytoscape === "undefined") {
      document.getElementById("grafo").innerHTML =
        '<p class="erro">Cytoscape não carregou (sem internet?). As abas continuam funcionando.</p>';
      // Objeto mínimo para as abas não quebrarem sem o grafo.
      const vazio = { nonempty: () => false };
      return { getElementById: () => vazio, elements: () => ({ removeClass() {} }) };
    }
    return criarGrafo(topologia);
  }
})();
