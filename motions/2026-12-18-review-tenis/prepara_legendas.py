"""Gera legendas.js a partir da transcrição do Whisper (tempo por palavra).
Uso: python3 prepara_legendas.py
Corrige nomes de produto que o Whisper ouviu errado e quebra a fala em blocos curtos."""
import json, os, re

D = os.path.dirname(os.path.abspath(__file__))
segs = json.load(open(os.path.join(D, "transcricao-whisper.json")))["segments"]

# Correções da transcrição automática (nomes de produto e tecnologia)
JUNTAR = {  # duas palavras viram uma
    ("Light", "Street"): "Lightstrike",
    ("Waze", "X"): "ASICS",
    ("custo", "-benefício."): "custo-benefício.",
    ("custo", "-benefício"): "custo-benefício",
}
TROCAR = {"espoma": "espuma", "Olímpicos": "Olympikus", "400km": "400 km"}
TROCAR_DEPOIS = {("Olympikus", "Corri"): "Corre"}  # Corri depois de Olympikus é o nome do tênis

blocos = []
for s in segs:
    ws = [{"w": w["word"].strip(), "ini": round(w["start"], 2), "fim": round(w["end"], 2)} for w in s["words"]]
    out = []
    i = 0
    while i < len(ws):
        a = ws[i]
        if i + 1 < len(ws) and (a["w"], ws[i + 1]["w"]) in JUNTAR:
            out.append({"w": JUNTAR[(a["w"], ws[i + 1]["w"])], "ini": a["ini"], "fim": ws[i + 1]["fim"]})
            i += 2
            continue
        a = dict(a)
        a["w"] = TROCAR.get(a["w"], a["w"])
        if out and (out[-1]["w"], a["w"]) in TROCAR_DEPOIS:
            a["w"] = TROCAR_DEPOIS[(out[-1]["w"], a["w"])]
        out.append(a)
        i += 1
    # quebra em blocos curtos: até 6 palavras ou 32 caracteres, corta na pontuação
    # não termina bloco em artigo, preposição ou meio de nome de produto
    PRESO = {"o", "a", "os", "as", "um", "uma", "de", "da", "do", "dos", "em", "para", "pelo", "com", "que",
             "e", "não", "se", "seu", "suas", "mais", "EVO", "Olympikus", "ASICS", "Adidas", "Nimbus", "Corre"}
    atual = []
    for k, p in enumerate(out):
        atual.append(p)
        txt = " ".join(x["w"] for x in atual)
        ultimo = k == len(out) - 1
        pontuado = re.search(r"[,.?!]$", p["w"])
        cheio = len(atual) >= 6 or len(txt) >= 30
        duro = len(atual) >= 8 or len(txt) >= 40
        if pontuado or duro or (cheio and p["w"] not in PRESO and not ultimo):
            blocos.append(atual)
            atual = []
    if atual:
        blocos.append(atual)

# junta bloco de uma palavra solta ao anterior quando cabe
limpos = []
for b in blocos:
    if limpos and len(b) == 1 and len(" ".join(x["w"] for x in limpos[-1] + b)) <= 40 and b[0]["ini"] - limpos[-1][-1]["fim"] < 0.6:
        limpos[-1] = limpos[-1] + b
    else:
        limpos.append(b)

legendas = []
for i, b in enumerate(limpos):
    ini = b[0]["ini"]
    prox = limpos[i + 1][0]["ini"] if i + 1 < len(limpos) else b[-1]["fim"] + 1.0
    fim = min(prox, b[-1]["fim"] + 0.6)
    legendas.append({"ini": ini, "fim": round(fim, 2), "palavras": b})

with open(os.path.join(D, "legendas.js"), "w") as f:
    f.write("// Gerado por prepara_legendas.py. Não editar à mão.\nwindow.LEGENDAS = ")
    json.dump(legendas, f, ensure_ascii=False, indent=1)
    f.write(";\n")
with open(os.path.join(D, "transcricao-revisada.txt"), "w") as f:
    for s in legendas:
        f.write(f"{s['ini']:7.2f}  {' '.join(p['w'] for p in s['palavras'])}\n")
print(len(legendas), "blocos")
