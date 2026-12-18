# Lote de fim de ano Taci Achando?

Três peças do primeiro lote de fim de ano, com a identidade do Taci Achando?: amarelo vivo, magenta, azul royal, bordas pretas grossas, sombra dura e selos em pílula. Assinatura @taci_achando. Sem travessões.

## Peças
| Peça | Formato | Render |
|---|---|---|
| Bom dia, Taci (motion) | 9:16, 1080x1920, 30 fps, 6 s | `renders/bom-dia-taci-9x16.mp4` e capa `renders/bom-dia-taci-9x16-capa.png` |
| Carta pra mim: O que eu não vou levar para 2027 | 4:5, 1080x1350, 6 slides | `renders/carta-pra-mim-4x5-01.png` a `-06.png` |
| Um número do meu ano: mais de 400 km corridos em 2026 | 4:5, 1080x1350 | `renders/um-numero-do-meu-ano-4x5.png` |

## Textos
1. **Bom dia, Taci.** O que você fez por você esta semana? Encerramento: Conta nos comentários.
2. **Carta pra mim.** Capa: O que eu não vou levar para 2027. Itens: a pressa de me provar; a culpa por descansar; a comparação com quem não vive a minha vida; o medo de cobrar pelo meu valor. Fechamento: Eu levo a minha história. E os meus números.
3. **Um número do meu ano.** Mais de 400 km corridos em 2026. Apoio: Resultado aparece quando a gente mede.

## Dado e fonte
- Mais de 400 km corridos em 2026: dado pessoal informado pela Taciana. Rodapé da arte: "Fonte: registro pessoal de corridas da Taciana, 2026". Trocar pelo app ou planilha exata se ela preferir.

## Linha do tempo do motion
0,0 s faixa azul com asteriscos rolando · 0,2 s sol magenta sobe, raios giram · 0,4 s selo Pergunta da semana · 0,6 s Bom dia, · 0,9 s Taci. · 1,5 s card branco · 1,8 a 2,9 s pergunta palavra a palavra · 3,6 s pílula Conta nos comentários · 4,2 a 6,0 s respiro com a pílula pulsando e a seta quicando.

## Arquivos
- `lote.css` base comum (pílula, card, contorno, faixa), usa `tokens/tokens.css`.
- `bom-dia-taci-9x16.html` motion controlado por `window.render(t)`. Abrindo no navegador, roda em loop.
- `carta-pra-mim-4x5.html` um slide por vez: `?s=1` até `?s=6`.
- `um-numero-do-meu-ano-4x5.html` arte estática.
- `render.cjs` gera tudo com Playwright e ffmpeg: `node render.cjs` (ou `node render.cjs motion`, `node render.cjs estaticos`).

## Status
Rascunho para aprovação. Nada publicado nem agendado. Sem foto da Taciana nas capas porque o repositório ainda não tem `assets/` com fotos aprovadas.
