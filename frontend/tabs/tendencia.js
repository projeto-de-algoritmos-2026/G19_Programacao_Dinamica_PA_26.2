// Aba "Tendência" — 4.2 LIS (maior subsequência estritamente crescente).
// Escolhe um enlace, analisa a série de latência e destaca os pontos da LIS no gráfico.

window.NetPlanner.registrarAba({
  id: "tendencia",
  titulo: "Tendência",
  render(container, ctx) {
    const enlaces = ctx.topologia.enlaces;
    const opcoes = enlaces.map((e) => `<option value="${e.id}">${e.id}: ${e.de} → ${e.para}</option>`).join("");

    container.innerHTML = `
      <h2>Tendência — LIS na latência</h2>
      <p class="dica">Maior subsequência estritamente crescente da série de latência (O(n log n)).
        Alerta de degradação quando o tamanho ≥ max(4, metade da série).</p>
      <div class="campo"><label>Enlace</label><select id="td-enlace">${opcoes}</select></div>
      <div class="campo"><label>Série (ms)</label><input id="td-serie" style="flex:1"></div>
      <div class="campo"><button class="acao" id="td-analisar">Analisar</button></div>
      <div id="td-saida"></div>
    `;

    const $ = (s) => container.querySelector(s);
    const saida = $("#td-saida");

    function carregarSerie() {
      const e = enlaces.find((x) => x.id === $("#td-enlace").value);
      $("#td-serie").value = (e.latencia || []).join(", ");
      saida.innerHTML = "";
      ctx.limparDestaques();
      ctx.destacarArestas([e.id], "#3182ce");
    }
    $("#td-enlace").addEventListener("change", carregarSerie);
    carregarSerie();

    $("#td-analisar").addEventListener("click", async () => {
      const texto = $("#td-serie").value.trim();
      const serie = texto ? texto.split(/[,;\s]+/).filter(Boolean).map(Number) : [];
      if (serie.some((x) => Number.isNaN(x))) {
        saida.innerHTML = '<p class="erro">A série deve conter apenas números separados por vírgula.</p>';
        return;
      }
      try {
        const r = await ctx.api("/tendencia/analisar", { serie });
        const id = $("#td-enlace").value;
        ctx.limparDestaques();
        ctx.destacarArestas([id], r.alerta ? "#e53e3e" : "#38a169");
        saida.innerHTML = `
          ${r.alerta
            ? `<div class="alerta">⚠ Degradação: latência subiu em ${r.tamanho} de ${serie.length} medições.</div>`
            : `<div class="resultado ok">Sem alerta (LIS de tamanho ${r.tamanho} em ${serie.length} medições).</div>`}
          <div class="resultado">
            <div>Tamanho da LIS: <b>${r.tamanho}</b></div>
            <div>Índices: ${r.indices.join(", ") || "—"}</div>
            <div>Valores: ${r.valores.join(" < ") || "—"}</div>
          </div>
          ${grafico(serie, r.indices)}`;
      } catch (err) {
        saida.innerHTML = `<p class="erro">${err.message}</p>`;
      }
    });

    // Gráfico de linha em SVG com os pontos da LIS destacados e ligados em vermelho.
    function grafico(serie, indices) {
      if (!serie.length) return "";
      const L = 560, H = 240, m = 34;
      const min = Math.min(...serie), max = Math.max(...serie);
      const faixa = max - min || 1;
      const x = (i) => m + (serie.length === 1 ? 0 : (i / (serie.length - 1)) * (L - 2 * m));
      const y = (v) => H - m - ((v - min) / faixa) * (H - 2 * m);
      const naLis = new Set(indices);

      let svg = `<svg class="grafico" viewBox="0 0 ${L} ${H}" style="margin-top:10px">`;
      svg += `<line x1="${m}" y1="${H - m}" x2="${L - m}" y2="${H - m}" stroke="#a0aec0"/>`;
      svg += `<line x1="${m}" y1="${m}" x2="${m}" y2="${H - m}" stroke="#a0aec0"/>`;
      svg += `<text x="4" y="${y(max) + 4}" font-size="10" fill="#718096">${max}</text>`;
      svg += `<text x="4" y="${y(min) + 4}" font-size="10" fill="#718096">${min}</text>`;
      // Série completa
      svg += `<polyline fill="none" stroke="#90cdf4" stroke-width="2" points="${serie.map((v, i) => `${x(i)},${y(v)}`).join(" ")}"/>`;
      // LIS
      if (indices.length > 1) {
        svg += `<polyline fill="none" stroke="#e53e3e" stroke-width="2" stroke-dasharray="5 3"
                 points="${indices.map((i) => `${x(i)},${y(serie[i])}`).join(" ")}"/>`;
      }
      serie.forEach((v, i) => {
        const lis = naLis.has(i);
        svg += `<circle cx="${x(i)}" cy="${y(v)}" r="${lis ? 6 : 4}" fill="${lis ? "#e53e3e" : "#3182ce"}">
                  <title>t=${i}: ${v} ms${lis ? " (LIS)" : ""}</title></circle>`;
        svg += `<text x="${x(i)}" y="${H - m + 14}" font-size="10" text-anchor="middle" fill="#718096">${i}</text>`;
      });
      return svg + "</svg>";
    }
  },
});
