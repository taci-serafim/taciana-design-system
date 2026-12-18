"""Gera legendas.json a partir da transcrição do Whisper (tempo por palavra).
Uso: python3 prepara_legendas.py
Palavras-chave: m = magenta, y = amarelo."""
import json, re, os
D = os.path.dirname(os.path.abspath(__file__))
segs = json.load(open(os.path.join(D, "transcricao-whisper.json")))

DESTAQUE = {
    "marketing": "m", "vaga": "y", "perfeita": "y", "desconfortável": "m", "não": None, "vem": "y",
    "100": "y", "vagas": "y", "cro": "m", "growth": "m", "seo": "m", "produto": "m",
    "padrão": "y", "ferramenta": "m", "moda": "m", "prova": "y", "resultado": "y",
    "teste": "m", "número": "y", "antes": "m", "depois": "m", "currículo": "m", "bonito": "m",
    "portfólio": "y", "evidência": "y", "ninguém": "m", "projeto": "y", "experimento": "m",
    "publique": "m", "café": "y", "post": "m", "carreira": "m", "2027": "y",
    "medindo": "y", "mostrando": "m", "conectando": "y", "segue": "y", "achismo": "y",
}
# o Whisper colou a primeira palavra no início do arquivo; a fala começa em 1,15 s
AJUSTE_INICIO = {0: 1.15}

palavras = []
for s in segs:
    for w in s["words"]:
        palavras.append({"w": w["word"].strip(), "ini": w["start"], "fim": w["end"]})
for i, v in AJUSTE_INICIO.items():
    palavras[i]["ini"] = v

def limpa(w): return re.sub(r"[^\wÀ-ú]", "", w).lower()

blocos, atual = [], []
for i, p in enumerate(palavras):
    p["k"] = DESTAQUE.get(limpa(p["w"]))
    fim_frase = p["w"].endswith(".")
    p["w"] = p["w"].rstrip(",.")
    atual.append(p)
    texto = " ".join(x["w"] for x in atual)
    prox = palavras[i + 1] if i + 1 < len(palavras) else None
    pausa = prox and prox["ini"] - p["fim"] > 0.25
    if (len(atual) >= 3 or len(texto) >= 15 or pausa or not prox or fim_frase):
        blocos.append(atual); atual = []
    elif prox and len(texto + " " + prox["w"]) > 18:
        blocos.append(atual); atual = []

saida = []
for j, b in enumerate(blocos):
    ini = b[0]["ini"]
    prox_ini = blocos[j + 1][0]["ini"] if j + 1 < len(blocos) else b[-1]["fim"] + 0.6
    fim = min(prox_ini - 0.02, b[-1]["fim"] + 0.5)
    saida.append({"ini": round(ini, 2), "fim": round(fim, 2),
                  "palavras": [{"w": x["w"], "ini": round(x["ini"], 2), "k": x["k"]} for x in b]})
json.dump(saida, open(os.path.join(D, "legendas.json"), "w"), ensure_ascii=False, indent=1)
for b in saida:
    print(f'{b["ini"]:6.2f}-{b["fim"]:6.2f} ' + " ".join(x["w"] + ("*" if x["k"] else "") for x in b["palavras"]))
