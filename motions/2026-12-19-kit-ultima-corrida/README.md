# Kit da última corrida de 2026, 9:16

Vídeo vertical da Taciana abrindo o kit da 24ª e última corrida do ano (Track&Field Run Series, Parque Villa-Lobos), com motion do Taci Achando?. Assinatura @taci_achando. Render: `renders/kit-ultima-corrida-9x16.mp4`, 1080x1920, 30 fps, H.264 + AAC, 136,2 s. O MP4 (mais de 100 MB) passa do limite de 100 MB do GitHub e fica fora do repositório: está nos arquivos do projeto, em `motions/2026-12-19-kit-ultima-corrida/`. Capa: `renders/kit-ultima-corrida-9x16-capa.png`.

## Estrutura
| Tempo | Cena | O que acontece |
|---|---|---|
| 0 a 9 s | Abertura + intro | Painel azul royal TACI ACHANDO? por cima da fala dela, sai subindo em 1,9 s. "24ª corrida de 2026" |
| 9 a 50 s | 01 O KIT | Falas sobre número de peito, camiseta, kit premium e gel carbo a 1,3x. Abertura do envelope a 4x. Cada item num corte próprio a 2x com o nome na tela: Monster, shampoo e condicionador, wafer, Ades, paçoquinha, suplemento em pó, eletrólitos, porta-número de peito (o Siàge não aparece na câmera) |
| 50 a 55 s | Última corrida | Parque Villa-Lobos |
| 55 a 69 s | 02 MEU ANO | B-roll 2x, rosto dela no aro grande (440 px), número 24 contando, "Plano: 3 ou 4" riscado |
| 69 a 87 s | 03 POR QUE EU CORRI | B-roll 2x, perder peso, cuidar da ansiedade, 2026 |
| 87 a 89 s | Cartão | "Um conselho pra você", painel azul royal, 1,6 s |
| 89 a 118 s | 04 CONSELHO | No rosto: lesão, cuidado para não se lesionar, saúde mental em 2027, sua turma, vai doer no bolso |
| 118 a 122 s | Fechamento | "Vamos nos ver no próximo ano... vou dar mais dicas também" |
| 122 a 133,6 s | Conclusão | Áudio enviado pela Taciana (`conclusao.m4a`): me segue e comenta sua última corrida do ano e a de 2027. Painel amarelo com a foto dela, pílulas sincronizadas com a fala |
| 133,6 a 136,2 s | Cartão final | Selfie dela na largada (recorte do b1), Me segue para mais |

Fala dela sempre em 1,1x a 1,3x com o tom original (atempo). Áudio normalizado para -14 LUFS.

## Vídeos de origem (não versionados, pesados)
- `main.mp4` = video-kit-leve.mp4 (5m45)
- `b1.mp4` largada com camisetas verdes e a selfie dela no canto (016e1c99...)
- `b2.mp4` largada com camisetas azuis (6702a86b...)
- `b3.mp4` Interlagos visto da arquibancada (d3baf7a1...)
- `b4.mp4` corredores na avenida (adc29bba...)
- `b5.mp4` largada com árvores (439b2c94...)
- `conclusao.m4a` = Estrada_do_Copiuva__1500.m4a (12 s)

## Arquivos
- `monta_base.py` roteiro de cortes (EDL), velocidades, B-roll, selfie, `timeline.json` e `legendas.json`
- `transcricao-whisper.json` e `transcricao-conclusao.json` transcrições automáticas (Whisper medium, rodado localmente). Na conclusão vale o texto validado pela Taciana
- `transcricao-editada.txt` texto das legendas já cortado, para revisão
- `index.html` camada de motion transparente, `setTime(t)`; `setCapa()` para a capa. Usa `tokens/tokens.css`
- `render.cjs` gera os quadros com Playwright e compõe base, B-roll, aro do rosto, motion e selfie com ffmpeg
- `assets/capa-foto.jpg` quadro do vídeo usado na capa

```bash
python3 monta_base.py /pasta/com/os/videos /tmp/kit
node render.cjs /tmp/kit          # ou: node render.cjs /tmp/kit capa
```

## Antes de publicar
Legenda transcrita automaticamente e corrigida à mão (Run Series, tecido, Villa-Lobos): revisar com a Taciana. Nada foi publicado ou agendado.
