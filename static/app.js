const gerarBtn = document.getElementById("gerarBtn");
const nomeInput = document.getElementById("nome");
const imagemInput = document.getElementById("imagem");
const uploadText = document.getElementById("uploadText");

const larguraInput = document.getElementById("largura");
const alturaInput = document.getElementById("altura");
const quantidadeInput = document.getElementById("quantidade");
const espacamentoInput = document.getElementById("espacamento");

const removerFundoInput = document.getElementById("removerFundo");
const usarSombraInput = document.getElementById("usarSombra");

const previewImg = document.getElementById("previewImg");
const emptyPreview = document.getElementById("emptyPreview");

const downloadZipBtn = document.getElementById("downloadZipBtn");
const downloadPngBtn = document.getElementById("downloadPngBtn");

const historyList = document.getElementById("historyList");
const refreshBtn = document.getElementById("refreshHistory");
const clearHistoryBtn = document.getElementById("clearHistory");

const themeButtons = document.querySelectorAll(".theme-icon");

function aplicarTema(theme) {
    document.body.setAttribute("data-theme", theme);

    themeButtons.forEach(btn => {
        btn.classList.remove("active");

        if (btn.dataset.theme === theme) {
            btn.classList.add("active");
        }
    });

    localStorage.setItem("editor_theme", theme);
}

themeButtons.forEach(btn => {
    btn.addEventListener("click", () => {
        aplicarTema(btn.dataset.theme);
    });
});

const temaSalvo = localStorage.getItem("editor_theme") || "light";
aplicarTema(temaSalvo);

imagemInput.addEventListener("change", () => {
    const arquivo = imagemInput.files[0];

    if (arquivo) {
        uploadText.textContent = arquivo.name;
    }
});

async function gerarKit() {
    const nome = nomeInput.value.trim();
    const imagem = imagemInput.files[0];

    if (!nome) {
        alert("Digite um nome.");
        return;
    }

    if (!imagem) {
        alert("Selecione uma imagem.");
        return;
    }

    gerarBtn.disabled = true;
    gerarBtn.textContent = "GERANDO...";

    const formData = new FormData();

    formData.append("nome", nome);
    formData.append("imagem", imagem);
    formData.append("largura", larguraInput.value);
    formData.append("altura", alturaInput.value);
    formData.append("quantidade", quantidadeInput.value);
    formData.append("espacamento", espacamentoInput.value);
    formData.append("remover_fundo", removerFundoInput.checked);
    formData.append("usar_sombra", usarSombraInput.checked);

    try {
        const res = await fetch("/gerar", {
            method: "POST",
            body: formData
        });

        const data = await res.json();

        if (data.erro) {
            alert(data.erro);
            return;
        }

        previewImg.src = data.preview + "?t=" + Date.now();
        previewImg.style.display = "block";
        emptyPreview.style.display = "none";

        downloadZipBtn.href = data.download;
        downloadZipBtn.style.display = "inline-flex";

         downloadPngBtn.href = data.preview;
         downloadPngBtn.style.display = "inline-flex";

        carregarHistorico();

    } catch (err) {
        console.error(err);
        alert("Erro ao gerar kit.");
    } finally {
        gerarBtn.disabled = false;
        gerarBtn.textContent = "GERAR KIT";
    }
}

async function carregarHistorico() {
    try {
        const res = await fetch("/historico");
        const items = await res.json();

        historyList.innerHTML = "";

        if (!items.length) {
            historyList.innerHTML = "<div>Histórico vazio</div>";
            return;
        }

        items.forEach(item => {
            const div = document.createElement("div");
            div.className = "history-item";

            div.innerHTML = `
                <div class="history-left">
                    <strong>${item.nome}</strong>
                    <div class="history-time">${item.hora}</div>
                </div>

                <div class="history-actions">
                    <a class="view-btn" href="/output/${item.nome}.png" target="_blank">Ver</a>
                    <a class="download-small" href="/download/${item.nome}">Baixar</a>
                    <button class="delete-small" onclick="deletarItem('${item.nome}')">Excluir</button>
                </div>
            `;

            historyList.appendChild(div);
        });

    } catch (err) {
        console.error(err);
    }
}

async function deletarItem(nome) {
    await fetch(`/delete/${nome}`, {
        method: "DELETE"
    });

    carregarHistorico();
}

async function limparHistorico() {
    await fetch("/limpar-historico", {
        method: "DELETE"
    });

    carregarHistorico();
}

gerarBtn.addEventListener("click", gerarKit);
refreshBtn.addEventListener("click", carregarHistorico);
clearHistoryBtn.addEventListener("click", limparHistorico);

carregarHistorico();