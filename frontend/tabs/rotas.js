// Aba "Rotas" — 4.6 Bellman-Ford.
// Menor caminho entre roteadores, animação das iterações e detecção de ciclo negativo.
// Os custos dos enlaces podem ser editados aqui (ex.: para provocar um ciclo negativo);
// eles são enviados no campo opcional "enlaces" de /rotas/caminho e /rotas/passos.

window.NetPlanner.registrarAba({
  id: "rotas",
  titulo: "Rotas",
  render(container, ctx) {
    const topo = ctx.topologia;
    // Cópia local dos enlaces para permitir edição sem tocar na topologia original.
    const enlaces = topo.enlaces.map((e) => ({ id: e.id, de: e.de, para: e.para, custo: e.custo }));
    const rotulos = topo.rotulos || {};
    const opcoes = topo.nos.map((n) => `<option value="${n}">${n}${rotulos[n] ? " — " + rotulos[n] : ""}</option>`).join("");

    // Simulação de ciclo negativo: pega um enlace (de preferência o de custo negativo) e cria
    // o enlace inverso com custo -(c + 1), formando um ciclo de custo -1.
    const base = enlaces.find((e) => e.custo < 0) || enlaces[0];
    const simulado = base ? { id: "sim", de: base.para, para: base.de, custo: -(base.custo + 1) } : null;

    container.innerHTML = `
      <h2>Rotas — Bellman-Ford</h2>
      <p class="dica">Menor caminho com custos possivelmente negativos. Relaxa todas as arestas até V−1 vezes
        e faz uma passada extra para detectar ciclo negativo.</p>
      <div class="campo">
        <label>Origem</label><select id="bf-origem">${opcoes}</select>
        <label>Destino</label><select id="bf-destino">${opcoes}</select>
      </div>
      <details>
        <summary>Custos dos enlaces (editáveis)</summary>
        <table class="tabela" id="bf-enlaces">
          <thead><tr><th>Enlace</th><th>De → Para</th><th>Custo</th></tr></thead>
          <tbody>${enlaces.map((e, i) => `
            <tr><td>${e.id}</td><td>${e.de} → ${e.para}</td>
            <td><input type="number" step="any" data-i="${i}" value="${e.custo}"></td></tr>`).join("")}
          </tbody>
        </table>
        ${simulado ? `<button class="secundario" id="bf-ciclo">Simular ciclo negativo (${simulado.de} → ${simulado.para} com custo ${simulado.custo})</button>` : ""}
        <button class="secundario" id="bf-restaurar">Restaurar custos</button>
      </details>
      <div class="campo" style="margin-top:10px">
        <button class="acao" id="bf-calcular">Calcular caminho</button>
        <button class="secundario" id="bf-passos">Passo a passo</button>
      </div>
      <div id="bf-saida"></div>
    `;

    const $ = (s) => container.querySelector(s);

    // Aresta extra de simulação no grafo (só existe enquanto a simulação estiver ativa).
    function removerArestaSimulada() {
      const sim = ctx.cy.getElementById("sim");
      if (sim && sim.nonempty() && typeof sim.remove === "function") sim.remove();
    }
    removerArestaSimulada(); // ao reabrir a aba, começa sem simulação
    $("#bf-destino").value = topo.nos[topo.nos.length - 1];
    const saida = $("#bf-saida");

    // ---------- edição de custos ----------
    function atualizarRotulo(e) {
      const aresta = ctx.cy.getElementById(e.id);
      if (aresta && aresta.nonempty()) aresta.data("label", `${e.custo} (${e.id})`);
    }
    enlaces.forEach(atualizarRotulo); // ao reabrir a aba, os rótulos voltam aos custos originais
    container.querySelectorAll("#bf-enlaces input").forEach((inp) =>
      inp.addEventListener("change", () => {
        const e = enlaces[+inp.dataset.i];
        e.custo = Number(inp.value);
        atualizarRotulo(e);
      })
    );
    $("#bf-restaurar").addEventListener("click", () => {
      // Remove o enlace extra de simulação e volta os custos originais.
      enlaces.splice(topo.enlaces.length);
      removerArestaSimulada();
      topo.enlaces.forEach((orig, i) => {
        enlaces[i].custo = orig.custo;
        container.querySelector(`#bf-enlaces input[data-i="${i}"]`).value = orig.custo;
        atualizarRotulo(enlaces[i]);
      });
      saida.innerHTML = '<p class="dica">Custos restaurados.</p>';
      ctx.limparDestaques();
    });
    if (simulado) $("#bf-ciclo").addEventListener("click", () => {
      if (!enlaces.some((e) => e.id === "sim")) {
        enlaces.push({ ...simulado });
        if (typeof ctx.cy.add === "function") {
          ctx.cy.add({ data: { id: "sim", source: simulado.de, target: simulado.para,
            custo: simulado.custo, label: `${simulado.custo} (sim)` } });
        }
      }
      saida.innerHTML = `<p class="dica">Enlace simulado ${simulado.de} → ${simulado.para} (custo ${simulado.custo}) ` +
        'adicionado só nesta aba. Agora clique em "Calcular caminho".</p>';
    });

    // Converte uma sequência de nós em ids de enlaces (escolhe o de menor custo se houver paralelos).
    function arestasDoCaminho(nos, fechar) {
      const ids = [];
      const pares = nos.slice(1).map((v, i) => [nos[i], v]);
      if (fechar && nos.length > 1) pares.push([nos[nos.length - 1], nos[0]]);
      pares.forEach(([u, v]) => {
        const cand = enlaces.filter((e) => e.de === u && e.para === v).sort((a, b) => a.custo - b.custo);
        if (cand.length) ids.push(cand[0].id);
      });
      return ids;
    }

    function mostrarCiclo(ciclo) {
      ctx.destacarNos(ciclo, "#e53e3e");
      ctx.destacarArestas(arestasDoCaminho(ciclo, true), "#e53e3e");
      return `<div class="alerta">⚠ Ciclo negativo detectado: ${ciclo.join(" → ")} → ${ciclo[0]}.
        Não existe menor caminho (o custo pode diminuir indefinidamente).</div>`;
    }

    // ---------- caminho ----------
    $("#bf-calcular").addEventListener("click", async () => {
      ctx.limparDestaques();
      const origem = $("#bf-origem").value;
      const destino = $("#bf-destino").value;
      try {
        const r = await ctx.api("/rotas/caminho", { origem, destino, enlaces });
        if (r.ciclo_negativo) {
          saida.innerHTML = mostrarCiclo(r.ciclo_negativo);
        } else if (!r.caminho) {
          saida.innerHTML = `<div class="resultado"><span class="erro">${destino} é inalcançável a partir de ${origem}.</span></div>`;
        } else {
          ctx.destacarNos(r.caminho, "#38a169");
          ctx.destacarArestas(arestasDoCaminho(r.caminho, false), "#38a169");
          saida.innerHTML = `<div class="resultado">
            <div class="ok">Caminho: ${r.caminho.join(" → ")}</div>
            <div>Custo total: <b>${r.custo}</b></div></div>`;
        }
      } catch (err) {
        saida.innerHTML = `<p class="erro">${err.message}</p>`;
      }
    });

    // ---------- passo a passo ----------
    $("#bf-passos").addEventListener("click", async () => {
      ctx.limparDestaques();
      const origem = $("#bf-origem").value;
      try {
        const r = await ctx.api("/rotas/passos", { origem, enlaces });
        animar(r.passos, r.ciclo_negativo);
      } catch (err) {
        saida.innerHTML = `<p class="erro">${err.message}</p>`;
      }
    });

    function animar(passos, ciclo) {
      let k = 0;
      const nos = Object.keys(passos[0].dist);

      function desenhar() {
        const p = passos[k];
        ctx.limparDestaques();
        // Árvore de predecessores atual em azul; nós alterados nesta iteração em amarelo.
        const arvore = [];
        nos.forEach((v) => { if (p.pred[v]) arvore.push(...arestasDoCaminho([p.pred[v], v], false)); });
        ctx.destacarArestas(arvore, "#3182ce");
        ctx.destacarNos(p.alterados, "#d69e2e");

        const ultimo = k === passos.length - 1;
        const fmt = (d) => (d === null ? "∞" : d);
        saida.innerHTML = `
          <div class="resultado">
            <b>Iteração ${p.iteracao}</b> de ${passos.length - 1}
            ${p.iteracao === 0 ? "(inicialização)" : ""}
            ${ultimo && p.alterados.length === 0 && p.iteracao > 0 ? " — nada mudou: parada antecipada" : ""}
            <table class="tabela">
              <thead><tr><th>Nó</th>${nos.map((v) => `<th>${v}</th>`).join("")}</tr></thead>
              <tbody>
                <tr><td>dist</td>${nos.map((v) => `<td class="${p.alterados.includes(v) ? "alterado" : ""}">${fmt(p.dist[v])}</td>`).join("")}</tr>
                <tr><td>pred</td>${nos.map((v) => `<td>${p.pred[v] || "—"}</td>`).join("")}</tr>
              </tbody>
            </table>
            <div class="dica">Alterados nesta iteração: ${p.alterados.length ? p.alterados.join(", ") : "nenhum"}</div>
            <div class="campo">
              <button class="secundario" id="bf-ant" ${k === 0 ? "disabled" : ""}>◀ Anterior</button>
              <button class="acao" id="bf-prox" ${ultimo ? "disabled" : ""}>Próximo passo ▶</button>
            </div>
          </div>
          <div id="bf-fim"></div>`;
        container.querySelector("#bf-ant").onclick = () => { k--; desenhar(); };
        container.querySelector("#bf-prox").onclick = () => { k++; desenhar(); };
        if (ultimo && ciclo) container.querySelector("#bf-fim").innerHTML = mostrarCiclo(ciclo);
      }
      desenhar();
    }
  },
});
