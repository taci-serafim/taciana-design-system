"""Monta a base do vídeo do kit da última corrida (sem a camada de motion).

Uso:
  python3 monta_base.py <pasta_dos_videos> <pasta_de_trabalho>

A pasta dos vídeos precisa ter:
  main.mp4  vídeo principal (video-kit-leve.mp4, 720x1280, 5m45)
  b1.mp4 ... b5.mp4  B-roll das corridas (os 5 vídeos anexados, na ordem do README)

Gera na pasta de trabalho:
  base.mp4         cortes do vídeo principal em 1080x1920, 30 fps, com o áudio dela
  broll_ano.mp4    B-roll 2x da parte "meu ano de corrida"
  broll_porque.mp4 B-roll 2x da parte "por que eu corri"
  selfie.mp4       selfie dela na largada (recorte do b1) para o fechamento
e nesta pasta:
  timeline.json    tempos de cada cena no vídeo final
  legendas.json    blocos de legenda com tempo por palavra, já no tempo do vídeo final
"""
import json, os, re, subprocess, sys

D = os.path.dirname(os.path.abspath(__file__))
SRC, WORK = sys.argv[1], sys.argv[2]
os.makedirs(os.path.join(WORK, "clips"), exist_ok=True)
FPS, W, H = 30, 1080, 1920

# ---------------------------------------------------------------------------
# Roteiro de cortes: (cena, início, fim, velocidade, tipo) no tempo do main.mp4
# fala   = fala dela em velocidade levemente maior, áudio limpo
# rapido = trecho de mostrar o kit acelerado, áudio baixinho
# item   = um item do kit em 2x, com o nome dele na tela
# painel = tela cheia de motion (o vídeo fica por baixo, preto); áudio do arquivo indicado ou silêncio
# ---------------------------------------------------------------------------
EDL = [
    ("intro",      0.80,   7.25, 1.15, "fala"),    # E aí pessoal, chegou a hora... esse é o último
    ("intro",     10.62,  14.70, 1.15, "fala"),    # 24ª corrida desse ano e eu tô muito feliz
    ("kit",       43.60,  55.50, 4.00, "rapido"),  # abrindo o envelope, número de peito
    ("kit",       55.55,  61.85, 1.30, "fala"),    # Eu guardo todos os meus números de peito...
    ("kit",       66.15,  75.60, 1.30, "fala"),    # amo essas camisetas da Run Series... tecido
    ("kit",       95.45, 104.95, 1.30, "fala"),    # kits premium... camisetas Finisher
    # cada item do kit num corte próprio, 2x, com o nome na tela (o Siàge não aparece na câmera)
    ("kit",      107.80, 110.80, 2.00, "item", "Monster"),
    ("kit",      114.80, 117.80, 2.00, "item", "Shampoo e condicionador"),
    ("kit",      121.90, 124.90, 2.00, "item", "Wafer"),
    ("kit",      133.60, 136.40, 2.00, "item", "Ades"),
    ("kit",      142.30, 150.60, 1.30, "fala"),    # esse gelzinho carbo sabor cacau... super recomendo
    ("kit",      164.50, 167.50, 2.00, "item", "Paçoquinha"),
    ("kit",      189.00, 192.40, 2.00, "item", "Suplemento em pó"),
    ("kit",      213.30, 216.30, 2.00, "item", "Eletrólitos"),
    ("kit",      226.20, 229.40, 2.00, "item", "Porta-número de peito"),
    ("ultima",   235.50, 241.45, 1.15, "fala"),    # Essa é a minha última corrida, Villa-Lobos
    ("ano",       24.75,  40.50, 1.15, "fala"),    # esse ano foram 24 corridas...
    ("porque",   280.05, 300.15, 1.15, "fala"),    # perder peso e cuidar da ansiedade
    ("porque",   302.30, 303.10, 1.15, "fala"),    # ansiedade.
    ("cartao",     0.00,   1.60, 1.00, "painel"),  # cartão "Um conselho pra você", sem fala
    ("conselho", 242.15, 248.30, 1.15, "fala"),    # faz uns três meses... me machucando
    ("conselho", 250.50, 256.32, 1.15, "fala"),    # uma das coisas que eu aconselho...
    ("conselho", 257.42, 262.40, 1.15, "fala"),    # no próximo ano é tomar cuidado...
    ("conselho", 303.02, 310.30, 1.15, "fala"),    # fica a dica pra 2027, saúde mental
    ("conselho", 314.60, 319.85, 1.15, "fala"),    # busca a sua turma...
    ("conselho", 320.00, 323.78, 1.15, "fala"),    # vai doer o seu bolso
    ("fechamento", 335.10, 340.05, 1.10, "fala"),  # Vamos nos ver no próximo ano... mais dicas
    ("conclusao",  0.55,  11.95, 1.00, "painel", "conclusao.m4a"),  # áudio enviado: me segue e comenta, depois de "vou dar mais dicas"
]
CAUDA = 2.6  # cartão final Me segue, depois do áudio da conclusão

# B-roll 2x: (arquivo, início no arquivo) em sequência até cobrir a cena
BROLL = {
    "ano":    [("b3.mp4", 0.0), ("b2.mp4", 0.0), ("b4.mp4", 3.0)],
    "porque": [("b1.mp4", 0.0), ("b4.mp4", 17.0), ("b5.mp4", 0.0), ("b3.mp4", 12.0)],
}
BROLL_ATRASO = 0.6   # o rosto dela aparece meio segundo antes do B-roll entrar
SELFIE_CROP = "232:316:472:16"   # selfie dela no canto do b1 (720x1280)

# ---------------------------------------------------------------------------
SO_LEGENDAS = len(sys.argv) > 3 and sys.argv[3] == "legendas"   # refaz só timeline e legendas

def ff(*a):
    if SO_LEGENDAS: return
    subprocess.run(["ffmpeg", "-y", "-v", "error", *map(str, a)], check=True)

def atempo(v):
    """encadeia atempo (cada filtro aceita até 2x)"""
    parts = []
    while v > 2.0:
        parts.append("atempo=2.0"); v /= 2.0
    parts.append(f"atempo={v:.5f}")
    return ",".join(parts)

ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "-r", FPS,
       "-c:a", "pcm_s16le", "-ar", 48000, "-ac", 2]
MAIN = os.path.join(SRC, "main.mp4")

clips, t = [], 0.0
for i, (cena, a, b, v, tipo, *rotulo) in enumerate(EDL):
    dur = (b - a) / v
    out = os.path.join(WORK, "clips", f"{i:02d}.mov")
    fade = f"afade=t=in:d=0.03,afade=t=out:st={max(0, dur - 0.04):.3f}:d=0.04"
    if tipo == "painel":
        audio = ["-i", os.path.join(SRC, rotulo[0])] if rotulo else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono"]
        ff("-f", "lavfi", "-i", f"color=c=black:s={W}x{H}:r={FPS}", *audio, "-filter_complex",
           f"[1:a]atrim={a}:{b},asetpts=PTS-STARTPTS,apad,{fade}[a]", "-map", "0:v", "-map", "[a]",
           "-t", f"{dur:.4f}", *ENC, out)
    else:
        vol = {"fala": 1.0, "item": 0.35, "rapido": 0.22}[tipo]
        vf = f"trim={a}:{b},setpts=(PTS-STARTPTS)/{v},scale={W}:{H}:flags=lanczos,fps={FPS}"
        af = f"atrim={a}:{b},asetpts=PTS-STARTPTS,{atempo(v)},volume={vol},{fade}"
        ff("-i", MAIN, "-filter_complex", f"[0:v]{vf}[v];[0:a]{af}[a]", "-map", "[v]", "-map", "[a]",
           "-t", f"{dur:.4f}", *ENC, out)
    clips.append({"cena": cena, "src_ini": a, "src_fim": b, "vel": v, "tipo": tipo,
                  "ini": round(t, 3), "fim": round(t + dur, 3), "arquivo": out, "rotulo": rotulo[0] if rotulo else None})
    t += dur

# cauda: último quadro congelado, sem som
cauda = os.path.join(WORK, "clips", "99.mov")
ff("-sseof", "-0.1", "-i", clips[-1]["arquivo"], "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
   "-filter_complex", f"[0:v]trim=end_frame=1,loop=loop=-1:size=1,trim=duration={CAUDA},setpts=PTS-STARTPTS[v]",
   "-map", "[v]", "-map", "1:a", "-t", CAUDA, *ENC, cauda)
TOTAL = t + CAUDA

lista = os.path.join(WORK, "clips", "lista.txt")
open(lista, "w").write("\n".join(f"file '{c['arquivo']}'" for c in clips + [{"arquivo": cauda}]))
ff("-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", os.path.join(WORK, "base.mov"))

# ---------------------------------------------------------------------------
# cenas no tempo final
cenas = {}
for c in clips:
    s = cenas.setdefault(c["cena"], {"ini": c["ini"], "fim": c["fim"]})
    s["fim"] = c["fim"]
cenas[clips[-1]["cena"]]["fim"] = round(TOTAL, 3)

# B-roll 2x
for cena, fontes in BROLL.items():
    ini, fim = cenas[cena]["ini"] + BROLL_ATRASO, cenas[cena]["fim"]
    falta, partes = fim - ini, []
    for j, (arq, s0) in enumerate(fontes):
        if falta <= 0.05: break
        p = os.path.join(WORK, "clips", f"broll_{cena}_{j}.mov")
        fdur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                              "-of", "csv=p=0", os.path.join(SRC, arq)]))
        d = min(falta, (fdur - s0) / 2.0)
        ff("-ss", s0, "-i", os.path.join(SRC, arq), "-an", "-vf",
           f"setpts=PTS/2,scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},fps={FPS},"
           "eq=saturation=1.12:contrast=1.04", "-t", f"{d:.4f}", *ENC[:-6], p)
        partes.append(p); falta -= d
    l = os.path.join(WORK, "clips", f"broll_{cena}.txt")
    open(l, "w").write("\n".join(f"file '{p}'" for p in partes))
    ff("-f", "concat", "-safe", "0", "-i", l, "-c", "copy", os.path.join(WORK, f"broll_{cena}.mov"))
    cenas[cena]["broll_ini"], cenas[cena]["broll_fim"] = round(ini, 3), round(fim, 3)

# selfie da largada para o fechamento (velocidade normal)
ff("-ss", 2.0, "-i", os.path.join(SRC, "b1.mp4"), "-an", "-vf",
   f"crop={SELFIE_CROP},scale=420:-2:flags=lanczos,fps={FPS}", "-t", 8, *ENC[:-6], os.path.join(WORK, "selfie.mov"))

# ---------------------------------------------------------------------------
# legendas: palavras do Whisper levadas para o tempo final
segs = json.load(open(os.path.join(D, "transcricao-whisper.json")))
palavras = [{"w": w["word"].strip(), "ini": w["start"], "fim": w["end"]} for s in segs for w in s["words"]]
# conclusão: áudio separado. Texto validado pela Taciana: "qual foi sua última corrida" (sem o "a" que o Whisper ouviu)
conc = [{"w": w["word"].strip(), "ini": w["start"], "fim": w["end"]}
        for s in json.load(open(os.path.join(D, "transcricao-conclusao.json"))) for w in s["words"]]
conc = [w for i, w in enumerate(conc) if not (w["w"] == "a" and i + 1 < len(conc) and conc[i + 1]["w"] == "sua")]

CORRIGE = {  # o Whisper errou nomes e algumas palavras
    "Ranseres.": "Run Series.", "crescido": "tecido", "Vem": "vem", "-Lobos.": "Villa-Lobos.",
    "mim,": "mim", "mesmo": "mesmo,", "recomendo,": "recomendo.", "Nutrition,": "Nutrition.",
    "ansiedade.": "ansiedade.",
}
DESCARTA = {"Vila"}  # juntado com -Lobos

DESTAQUE = {
    "números": "y", "peito": "m", "amo": "m", "run": "y", "series": "y", "tecido": "m", "qualidade": "y",
    "premium": "y", "finisher": "m", "colecionar": "y", "carbo": "m", "cacau": "y", "melhores": "y",
    "recomendo": "m", "essential": "y", "nutrition": "y", "última": "m", "villalobos": "y", "empolgada": "m",
    "24": "y", "24ª": "y", "corridas": "m", "três": "m", "quatro": "m", "surpreendendo": "y", "marido": "m",
    "peso": "y", "ansiedade": "m", "2026": "y", "diagnóstico": "m", "machucando": "m", "setembro": "y",
    "aconselho": "y", "cuidado": "m", "lesionar": "y", "2027": "y", "saúde": "m", "mental": "m",
    "turma": "y", "vibe": "m", "esporte": "y", "bolso": "m", "doer": "y", "próximo": "y", "dicas": "m",
    "feliz": "m", "último": "y", "unboxing": "m", "kit": "y",
    "seguindo": "m", "comentando": "m", "pretende": "m",   # conclusão é sobre fundo amarelo
}
def limpa(w): return re.sub(r"[^\wÀ-ú]", "", w).lower()

finais = []
for c in clips:
    if c["tipo"] == "painel" and c["rotulo"] == "conclusao.m4a": fonte = conc
    elif c["tipo"] == "fala": fonte = palavras
    else: continue
    for p in fonte:
        if not (c["src_ini"] - 0.05 <= p["ini"] <= c["src_fim"] - 0.12): continue
        if p["w"] in DESCARTA: continue
        w = CORRIGE.get(p["w"], p["w"])
        ini = c["ini"] + max(0, p["ini"] - c["src_ini"]) / c["vel"]
        fim = c["ini"] + min(c["src_fim"] - c["src_ini"], p["fim"] - c["src_ini"]) / c["vel"]
        finais.append({"w": w, "ini": ini, "fim": fim, "cena": c["cena"], "clip": c["ini"]})
# maiúscula depois de ponto (os cortes juntam frases)
for i, p in enumerate(finais):
    if i == 0 or finais[i - 1]["w"][-1] in ".!?":
        p["w"] = p["w"][0].upper() + p["w"][1:]

blocos, atual = [], []
for i, p in enumerate(finais):
    p["k"] = DESTAQUE.get(limpa(p["w"]))
    fim_frase = p["w"][-1] in ".!?"
    p["w"] = p["w"].rstrip(",.")
    atual.append(p)
    texto = " ".join(x["w"] for x in atual)
    prox = finais[i + 1] if i + 1 < len(finais) else None
    quebra = (not prox or prox["clip"] != p["clip"] or prox["ini"] - p["fim"] > 0.3 or fim_frase
              or len(atual) >= 3 or len(texto) >= 14 or len(texto + " " + prox["w"]) > 17)
    if quebra:
        blocos.append(atual); atual = []

legendas = []
for j, b in enumerate(blocos):
    prox_ini = blocos[j + 1][0]["ini"] if j + 1 < len(blocos) else b[-1]["fim"] + 0.6
    fim = min(prox_ini - 0.02, b[-1]["fim"] + 0.45)
    legendas.append({"ini": round(b[0]["ini"], 3), "fim": round(fim, 3), "cena": b[0]["cena"],
                     "palavras": [{"w": x["w"], "ini": round(x["ini"], 3), "k": x["k"]} for x in b]})

json.dump(legendas, open(os.path.join(D, "legendas.json"), "w"), ensure_ascii=False, indent=1)
json.dump({"fps": FPS, "total": round(TOTAL, 3), "final": clips[-1]["fim"], "cenas": cenas,
           "clipes": [{k: v for k, v in c.items() if k != "arquivo"} for c in clips]},
          open(os.path.join(D, "timeline.json"), "w"), ensure_ascii=False, indent=1)

print(f"total {TOTAL:.2f} s")
for k, v in cenas.items(): print(f"{k:11s} {v['ini']:7.2f} {v['fim']:7.2f}")
open(os.path.join(D, "transcricao-editada.txt"), "w").write(
    "\n".join(f'{b["ini"]:7.2f}  ' + " ".join(x["w"] for x in b["palavras"]) for b in legendas) + "\n")
