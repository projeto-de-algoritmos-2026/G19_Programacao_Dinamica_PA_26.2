// Aba "Manutenção" — 4.1 Interval Scheduling com pesos.
// Tabela editável de tarefas (começa com topologia.tarefas) e linha do tempo das escolhidas.

window.NetPlanner.registrarAba({
  id: "manutencao",
  titulo: "Manutenção",
  render(container, ctx) {
    // Cópia local para edição.
    let tarefas = ctx.topologia.tarefas.map((t) => ({ ...t }));

    container.innerHTML = `
      <h2>Manutenção — Scheduling com pesos</h2>
      <p class="dica">Escolhe tarefas sem sobreposição que maximizam a soma das prioridades.
        OPT(j) = max(OPT(j−1), w<sub>j</sub> + OPT(p(j))). Tarefas que só se tocam (fim = início) são compatíveis.</p>
      <table class="tabela" id="mt-tabela">
        <thead><tr><th>Tarefa</th><th>Início (h)</th><th>Fim (h)</th><th>Prioridade</th><th></th></tr></thead>
        <tbody></tbody>
      </table>
      <div class="campo">
        <button class="secundario" id="mt-add">+ Tarefa</button>
        <button class="acao" id="mt-agendar">Agendar</button>
      </div>
      <div id="mt-saida"></div>
    `;

    const corpo = container.querySelector("#mt-tabela tbody");
    const saida = container.querySelector("#mt-saida");

    function desenharTabela() {
      corpo.innerHTML = tarefas.map((t, i) => `
        <tr>
          <td><input data-i="${i}" data-c="nome" value="${t.nome.replace(/"/g, "&quot;")}"></td>
          <td><input type="number" step="any" data-i="${i}" data-c="ini" value="${t.ini}"></td>
          <td><input type="number" step="any" data-i="${i}" data-c="fim" value="${t.fim}"></td>
          <td><input type="number" step="any" min="0" data-i="${i}" data-c="prioridade" value="${t.prioridade}"></td>
          <td><button class="mini" data-rm="${i}" title="Remover">✕</button></td>
        </tr>`).join("");
      corpo.querySelectorAll("input").forEach((inp) =>
        inp.addEventListener("change", () => {
          const t = tarefas[+inp.dataset.i];
          t[inp.dataset.c] = inp.dataset.c === "nome" ? inp.value : Number(inp.value);
        })
      );
      corpo.querySelectorAll("button[data-rm]").forEach((b) =>
        b.addEventListener("click", () => { tarefas.splice(+b.dataset.rm, 1); desenharTabela(); })
      );
    }
    desenharTabela();

    container.querySelector("#mt-add").addEventListener("click", () => {
      const ultimoFim = tarefas.length ? Math.max(...tarefas.map((t) => t.fim)) : 8;
      tarefas.push({ nome: `Nova tarefa ${tarefas.length + 1}`, ini: ultimoFim, fim: ultimoFim + 1, prioridade: 1 });
      desenharTabela();
    });

    container.querySelector("#mt-agendar").addEventListener("click", async () => {
      try {
        const r = await ctx.api("/manutencao/agendar", { tarefas });
        saida.innerHTML = `
          <div class="resultado">
            <div class="ok">Prioridade total: ${r.prioridade_total}</div>
            <div>Selecionadas: ${r.selecionadas.map((t) => `<b>${t.nome}</b> (${t.ini}h–${t.fim}h)`).join(", ") || "nenhuma"}</div>
          </div>
          ${linhaDoTempo(tarefas, r.selecionadas)}`;
      } catch (err) {
        saida.innerHTML = `<p class="erro">${err.message}</p>`;
      }
    });

    // Linha do tempo em SVG: uma faixa por tarefa; escolhidas em verde, descartadas em cinza.
    function linhaDoTempo(todas, escolhidas) {
      if (!todas.length) return "";
      const nomesEscolhidos = new Set(escolhidas.map((t) => t.nome + "|" + t.ini + "|" + t.fim));
      const ordenadas = [...todas].sort((a, b) => a.ini - b.ini);
      const min = Math.floor(Math.min(...todas.map((t) => t.ini)));
      const max = Math.ceil(Math.max(...todas.map((t) => t.fim)));
      const L = 560, esq = 150, alt = 26, topo = 24;
      const escala = (x) => esq + ((x - min) / Math.max(1, max - min)) * (L - esq - 10);
      const H = topo + ordenadas.length * alt + 10;

      let svg = `<svg class="grafico" viewBox="0 0 ${L} ${H}" style="margin-top:10px">`;
      for (let h = min; h <= max; h++) {
        const x = escala(h);
        svg += `<line x1="${x}" y1="${topo - 6}" x2="${x}" y2="${H - 6}" stroke="#edf2f7"/>`;
        svg += `<text x="${x}" y="${topo - 10}" font-size="10" text-anchor="middle" fill="#718096">${h}h</text>`;
      }
      ordenadas.forEach((t, i) => {
        const y = topo + i * alt;
        const ok = nomesEscolhidos.has(t.nome + "|" + t.ini + "|" + t.fim);
        const cor = ok ? "#38a169" : "#cbd5e0";
        const nome = t.nome.length > 22 ? t.nome.slice(0, 21) + "…" : t.nome;
        svg += `<text x="4" y="${y + 16}" font-size="11" fill="#2d3748">${nome}</text>`;
        svg += `<rect x="${escala(t.ini)}" y="${y + 4}" width="${Math.max(2, escala(t.fim) - escala(t.ini))}" height="${alt - 8}"
                 rx="4" fill="${cor}"><title>${t.nome}: ${t.ini}h–${t.fim}h, prioridade ${t.prioridade}</title></rect>`;
        svg += `<text x="${escala(t.ini) + 4}" y="${y + 17}" font-size="10" fill="${ok ? "#fff" : "#4a5568"}">w=${t.prioridade}</text>`;
      });
      return svg + "</svg>";
    }
  },
});
