# Taci Achando? vídeo falado 9:16

Edição do vídeo da Taciana (54 s de fala) com o motion do Taci Achando?. Render final: `taci-achando-video-9x16.mp4`, 1080x1920, 25 fps, H.264 + AAC, 58,1 s.

## O que tem na peça
- **Abertura (1,8 s):** painel azul royal com faixas amarelas de asteriscos, TACI em amarelo, ACHANDO em magenta e o ? rosa girando, contorno preto grosso e sombra dura. O painel sobe e revela a Taciana. Entra antes da fala, então nada é cortado.
- **Vídeo original inteiro**, em tela cheia, com o áudio dela sincronizado.
- **Selo em pílula** amarelo com @taciana_serafim no canto superior esquerdo.
- **Legenda queimada** palavra a palavra (Inter Black 96 px, caixa alta, contorno preto), na faixa da camiseta, abaixo do queixo. Palavras-chave em magenta ou amarelo.
- **Elementos do site** (asteriscos, setas diagonais, ? rosa) nos momentos de ênfase, sempre nos cantos ou na altura dos ombros, fora do rosto. Lista com tempo e fala em `enfase.json`.
- **Encerramento (2 s):** painel amarelo com faixa magenta, Taci Achando?, pílula Me segue para mais e @taciana_serafim.

## Arquivos
- `index.html` camada de motion transparente (abertura, vídeo e encerramento), controlada por `setTime(t, cena)`. Usa `tokens/tokens.css`.
- `legendas.json` blocos de legenda com tempo por palavra. Gerado por `prepara_legendas.py` a partir de `transcricao-whisper.json` (Whisper medium, rodado localmente).
- `enfase.json` elementos gráficos com tempo, posição e cor.
- `render.js` gera os quadros com Playwright e monta o MP4 com ffmpeg.

## Como renderizar de novo
```bash
python3 prepara_legendas.py            # depois de corrigir a transcrição ou os destaques
node render.js "/caminho/do/video.mp4"  # precisa de playwright e ffmpeg
```

## Antes de publicar
Legenda transcrita automaticamente: revisar o texto com a Taciana. Nada foi publicado ou agendado.
