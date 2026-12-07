window.NetPlanner.registrarAba({
  id: "configs",
  titulo: "Configs",
  render(container, ctx) {
    const configs = ctx.topologia.configs || {};
    container.innerHTML = `
      <h3>Diferença de configurações</h3>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px">
        <textarea id="configs-a" rows="10">${configs.R1 || ""}</textarea>
        <textarea id="configs-b" rows="10">${configs.R1_novo || ""}</textarea>
      </div>
      <button id="configs-calcular" type="button">Comparar</button>
      <div id="configs-resultado"></div>
    `;

    container.querySelector("#configs-calcular").addEventListener("click", async () => {
      const resposta = await fetch("/configs/diff", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          a: container.querySelector("#configs-a").value,
          b: container.querySelector("#configs-b").value
        })
      });
      const dados = await resposta.json();
      const cores = { igual: "#dcfce7", troca: "#fef3c7", remocao: "#fee2e2", insercao: "#dcfce7" };
      container.querySelector("#configs-resultado").innerHTML =
        `<p>Score: ${dados.score}</p>` +
        dados.linhas.map((linha) => `
          <div style="display:grid;grid-template-columns:1fr 1fr;background:${cores[linha.tipo]};padding:4px">
            <span>${linha.a == null ? "" : linha.a}</span>
            <span>${linha.b == null ? "" : linha.b}</span>
          </div>
        `).join("");
    });
  }
});
