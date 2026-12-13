async function carregarVersoes() {
  const lista = document.getElementById("lista-versoes");

  try {
    const resposta = await fetch("/versions");
    const versoes = await resposta.json();

    lista.innerHTML = "";
    for (const versao of versoes) {
      const item = document.createElement("li");
      item.textContent = versao.version;
      lista.appendChild(item);
    }

    const maisRecente = versoes[versoes.length - 1].version;
    for (const seletor of document.querySelectorAll(".seletor-versao")) {
      for (const versao of versoes) {
        seletor.add(new Option(versao.version, versao.version, false, versao.version === maisRecente));
      }
    }
  } catch (erro) {
    lista.innerHTML = "<li>Não foi possível carregar as versões.</li>";
  }
}

function montarEndereco(formulario) {
  const dados = new FormData(formulario);
  let endereco = formulario.dataset.endpoint;

  for (const campo of ["version", "code"]) {
    if (dados.has(campo)) {
      endereco = endereco.replace(`{${campo}}`, encodeURIComponent(dados.get(campo).trim()));
    }
  }

  const busca = dados.get("search");
  if (busca && busca.trim()) {
    endereco += `?search=${encodeURIComponent(busca.trim())}`;
  }

  return endereco;
}

async function testarEndpoint(evento) {
  evento.preventDefault();
  const formulario = evento.target;
  const areaResultado = formulario.nextElementSibling;
  const endereco = montarEndereco(formulario);

  const status = document.createElement("div");
  const json = document.createElement("pre");
  status.className = "status";
  status.textContent = `GET ${endereco} …`;
  areaResultado.replaceChildren(status, json);

  try {
    const resposta = await fetch(endereco);
    const corpo = await resposta.json();
    status.textContent = `GET ${endereco} → ${resposta.status}`;
    status.classList.add(resposta.ok ? "ok" : "erro");
    json.textContent = JSON.stringify(corpo, null, 2);
  } catch (erro) {
    status.textContent = `GET ${endereco} → falha de conexão`;
    status.classList.add("erro");
  }
}

for (const formulario of document.querySelectorAll("form[data-endpoint]")) {
  formulario.addEventListener("submit", testarEndpoint);
}

carregarVersoes();
