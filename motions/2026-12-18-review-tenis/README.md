# Review de tênis de corrida 9:16

Review pessoal da Taciana sobre os 4 tênis que ela usou em 2026. Render: `renders/review-tenis-9x16.mp4`, 1080x1920, 30 fps, H.264 + AAC, 105,5 s. Capa: `renders/review-tenis-9x16-capa.png`.

## Mensagem
Tênis mais caro não garante adaptação. 1º ASICS GEL-NIMBUS 27 (conforto), 2º Olympikus Corre 5 (melhor custo-benefício). Sem 3º e 4º lugares, notas, pace ou benefícios médicos.

## Áudio
Narração original dela (`assets/narracao.m4a`, 104 s), sem voz sintética e sem tratamento. Sem música: o acervo não tem trilha instrumental.

## Cenas (sincronizadas com a fala)
| Tempo | Cena |
|---|---|
| 0 a 13 s | Hook "Tênis de R$ 1.200 vale a pena?", flashes das fotos, contador 400+ km |
| 13 a 19,6 s | Contexto: 4 tênis, 400+ km, 1 favorito, produtos 2x2 |
| 19,6 a 33 s | Adidas EVO SL edição Rio, R$ 1.199,99, Lightstrike Pro, foto dela com o roxo/coral |
| 33 a 45 s | Adidas EVO SL preto, R$ 1.199,99, foto dela com o preto |
| 45 a 59 s | Olympikus Corre 5, R$ 599,99, PY-VA, foto dela com o Corre 5 |
| 59 a 72 s | ASICS GEL-NIMBUS 27 coral, R$ 1.199,99, PureGEL e FF BLAST PLUS ECO, foto dela com o coral |
| 72 a 82 s | Comparativo de preços dos 4 |
| 82 a 91 s | Revelação: 1º Nimbus 27 (na fala dela vem primeiro), 2º Corre 5, confete discreto |
| 91 a 100 s | Fechamento: o melhor tênis é o que funciona para você |
| 100 s ao fim | CTA: Qual foi o seu favorito de 2026? |

Aviso "Preços de referência, sem descontos promocionais" no rodapé enquanto há preço na tela.

## Stickers de reação
Recortes do rosto dela com contorno branco, sem corpo, feitos das fotos reais (`assets/sticker-*.png`). Nenhuma expressão foi gerada ou alterada: cada sticker usa a expressão que já estava na foto.
- Sorriso, na abertura: foto com o EVO SL preto
- Surpresa, no preço do Corre 5: foto com o Nimbus 27 (boca aberta)
- Reflexão, no comparativo: foto com o EVO SL Rio
- Comemoração, no ranking: foto com o Corre 5 (risada)

`segmenta_fotos.py` gera a máscara da pessoa (rembg, modelo u2net_human_seg, local) e `recorta_stickers.py` corta cabeça e cabelo e aplica o contorno.

## Arquivos
- `index.html` peça inteira controlada por `setTime(t)`; `setCapa()` para a capa. Usa `tokens/tokens.css`.
- `transcricao-whisper.json` transcrição automática (Whisper medium, rodado localmente).
- `prepara_legendas.py` corrige nomes (Lightstrike, Olympikus Corre 5, ASICS) e gera `legendas.js` e `transcricao-revisada.txt`.
- `render.cjs` gera quadros com Playwright e monta o MP4 com a narração.

```bash
python3 prepara_legendas.py
node render.cjs        # ou: node render.cjs capa
```

## Antes de publicar
Revisar a legenda com a Taciana. Nada foi publicado ou agendado.
