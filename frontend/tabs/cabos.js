window.NetPlanner.registrarAba({
  id: "cabos",
  titulo: "Cabeamento",
  render(container, ctx) {
    const enlaces = ctx.topologia.enlaces || [];
    const opcoes = enlaces.map((enlace) =>
      `<option value="${enlace.distancia_m}">${enlace.id} (${enlace.distancia_m} m)</option>`
    ).join("");

    container.innerHTML = `
      <h3>Cabos padrão</h3>
      <label>Distância
        <select id="cabos-enlace">
          <option value="todas">Todos os enlaces</option>
          ${opcoes}
        </select>
      </label>
      <button id="cabos-calcular" type="button">Calcular</button>
      <div id="cabos-resultado"></div>
    `;

    container.querySelector("#cabos-calcular").addEventListener("click", async () => {
      const resultado = container.querySelector("#cabos-resultado");
      const selecao = container.querySelector("#cabos-enlace").value;
      const alvos = selecao === "todas"
        ? enlaces.map((enlace) => ({ id: enlace.id, alvo: enlace.distancia_m }))
        : [{ id: "", alvo: Number(selecao) }];

      const resultados = await Promise.all(alvos.map(async ({ id, alvo }) => {
        const resposta = await fetch("/selos/minimo", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            valores: ctx.topologia.cabos_padrao_m,
            alvo
          })
        });
        if (!resposta.ok) {
          throw new Error(`Falha ao calcular cabos para ${id || `${alvo} m`}`);
        }
        return { id, alvo, dados: await resposta.json() };
      }));

      resultado.innerHTML = resultados.map(({ id, alvo, dados }) => {
        const titulo = id ? `${id} (${alvo} m)` : `${alvo} m`;
        if (!dados.possivel) {
          return `<section><strong>${titulo}</strong><p>Não é possível cobrir essa distância.</p></section>`;
        }
        const pecas = dados.usados.length ? `${dados.usados.join(" m + ")} m` : "nenhuma";
        return `<section><strong>${titulo}</strong>` +
          `<p>Quantidade mínima: ${dados.quantidade} | Formas: ${dados.formas}</p>` +
          `<p>Peças: ${pecas}</p></section>`;
      }).join("");
    });
  }
});
