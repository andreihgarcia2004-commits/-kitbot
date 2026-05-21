from flask import Flask, render_template, request, send_file, jsonify
from PIL import Image, ImageFilter
from rembg import remove
from datetime import datetime
import os
import io
import zipfile
import json

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
HISTORICO = os.path.join(BASE_DIR, "historico.json")

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)

if not os.path.exists(HISTORICO):
    with open(HISTORICO, "w") as f:
        json.dump([], f)


def carregar_historico():
    with open(HISTORICO, "r") as f:
        return json.load(f)


def salvar_historico_lista(dados):
    with open(HISTORICO, "w") as f:
        json.dump(dados, f, indent=2)


def adicionar_historico(nome):
    dados = carregar_historico()

    dados.insert(0, {
        "nome": nome,
        "hora": datetime.now().strftime("%H:%M")
    })

    salvar_historico_lista(dados)


def colar_com_sombra(canvas, img, pos):
    sombra = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sombra_layer = Image.new("RGBA", img.size, (0, 0, 0, 70))

    sombra.paste(
        sombra_layer,
        (pos[0] + 8, pos[1] + 12),
        img
    )

    sombra = sombra.filter(ImageFilter.GaussianBlur(radius=12))
    canvas = Image.alpha_composite(canvas, sombra)
    canvas.paste(img, pos, img)

    return canvas


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/historico")
def historico():
    return jsonify(carregar_historico())


@app.route("/limpar-historico", methods=["DELETE"])
def limpar_historico():
    salvar_historico_lista([])
    return jsonify({"ok": True})


@app.route("/delete/<nome>", methods=["DELETE"])
def delete_item(nome):
    dados = carregar_historico()
    dados = [x for x in dados if x["nome"] != nome]

    salvar_historico_lista(dados)

    png = os.path.join(OUTPUT_DIR, f"{nome}.png")
    zipf = os.path.join(OUTPUT_DIR, f"{nome}.zip")

    if os.path.exists(png):
        os.remove(png)

    if os.path.exists(zipf):
        os.remove(zipf)

    return jsonify({"ok": True})


@app.route("/gerar", methods=["POST"])
def gerar():
    if "imagem" not in request.files:
        return jsonify({"erro": "Nenhuma imagem enviada"}), 400

    imagem = request.files["imagem"]

    nome = request.form.get("nome", "kit").strip()
    largura = int(request.form.get("largura", 250))
    altura = int(request.form.get("altura", 250))
    quantidade = int(request.form.get("quantidade", 3))
    espacamento = int(request.form.get("espacamento", 275))

    remover_fundo = request.form.get("remover_fundo") == "true"
    usar_sombra = request.form.get("usar_sombra") == "true"

    caminho_upload = os.path.join(UPLOAD_DIR, imagem.filename)
    imagem.save(caminho_upload)

    with open(caminho_upload, "rb") as f:
        conteudo = f.read()

if remover_fundo:
    try:
        conteudo = remove(conteudo, session=new_session("u2netp"))
    except Exception as e:
        print("erro rembg:", e)

    produto = Image.open(io.BytesIO(conteudo)).convert("RGBA")

    bbox = produto.getbbox()
    if bbox:
        produto = produto.crop(bbox)

    produto = produto.resize((largura, altura), Image.LANCZOS)

    canvas = Image.new("RGBA", (1400, 800), (255, 255, 255, 255))

    largura_total = ((quantidade - 1) * espacamento) + largura
    start_x = (canvas.width - largura_total) // 2
    y = (canvas.height - altura) // 2

    for i in range(quantidade):
        x = start_x + (i * espacamento)

        if usar_sombra:
            canvas = colar_com_sombra(canvas, produto, (x, y))
        else:
            canvas.paste(produto, (x, y), produto)

    png_saida = os.path.join(OUTPUT_DIR, f"{nome}.png")
    zip_saida = os.path.join(OUTPUT_DIR, f"{nome}.zip")

    canvas.save(png_saida)

    with zipfile.ZipFile(zip_saida, "w") as zipf:
        zipf.write(png_saida, arcname=f"{nome}.png")

    adicionar_historico(nome)

    return jsonify({
        "preview": f"/output/{nome}.png",
        "download": f"/download/{nome}"
    })


@app.route("/output/<arquivo>")
def output(arquivo):
    return send_file(os.path.join(OUTPUT_DIR, arquivo))


@app.route("/download/<nome>")
def download(nome):
    return send_file(
        os.path.join(OUTPUT_DIR, f"{nome}.zip"),
        as_attachment=True
    )


if __name__ == "__main__":
    app.run(debug=True, port=9834)