window.NetPlanner.registrarAba({
  id: "mochila",
  titulo: "Upgrade",
  render(container, ctx) {
    const enlaces = ctx.topologia.enlaces || [];
    const opcoes = enlaces.map((enlace) => `
      <label>
        <input type="checkbox" class="upgrade-item" value="${enlace.id}" checked>
        ${enlace.id}: ${enlace.upgrade.preco} reais / ganho ${enlace.upgrade.ganho}
      </label>
    `).join("");

    container.innerHTML = `
      <h3>Upgrade de enlaces</h3>
      <label>Orçamento
        <input id="upgrade-orcamento" type="number" min="0" value="3000">
      </label>
      <div id="upgrade-itens">${opcoes}</div>
      <button id="upgrade-calcular" type="button">Otimizar</button>
      <div id="upgrade-resultado"></div>
    `;

    container.querySelector("#upgrade-calcular").addEventListener("click", async () => {
      const capacidade = Number(container.querySelector("#upgrade-orcamento").value);
      const itens = [];
      container.querySelectorAll(".upgrade-item:checked").forEach((input) => {
        const enlace = enlaces.find((item) => item.id === input.value);
        itens.push({ nome: enlace.id, peso: enlace.upgrade.preco, valor: enlace.upgrade.ganho });
      });

      const resposta = await fetch("/mochila/otimizar", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ itens, capacidade })
      });
      const dados = await resposta.json();
      container.querySelector("#upgrade-resultado").innerHTML =
        `<p>Ganho: ${dados.valor_total} | Peso: ${dados.peso_total}</p>` +
        `<p>Escolhidos: ${dados.escolhidos.join(", ") || "nenhum"}</p>`;
      ctx.destacarArestas(dados.escolhidos, "#22c55e");
    });
  }
});
