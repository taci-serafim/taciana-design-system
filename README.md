# Design System Taciana Serafim

Acervo de identidade, templates e motions da Taciana Serafim, baseado no site [tacianaserafim.com.br](https://tacianaserafim.com.br), do podcast Taci Achando?, e no conteúdo do Instagram @taciana_serafim.

## Para que serve
Criar motions, artes de dados, carrosséis e vídeos curtos com a mesma identidade, do mesmo jeito que o acervo de motions da CRO Brasil funciona: tokens, componentes e templates reutilizáveis, renderizados a partir de código.

## Estrutura
- `tokens/` cores, tipografia, espaçamento e movimento em JSON e CSS
- `templates/` modelos prontos em 9:16, 4:5 e 1:1
- `motions/` peças animadas, uma pasta por motion, com código e render final
- `assets/` fotos, logos e elementos gráficos aprovados
- `docs/` regras de uso, tom de voz e checklist de aprovação

## Regras rápidas
1. Português brasileiro direto, sem travessões.
2. Número grande como prova, fonte citada no rodapé.
3. Assinatura @taciana_serafim em toda arte.
4. Foto da Taciana nas capas de conteúdo.
5. Legenda validada com ela antes de agendar. Nada publica sem aprovação.

## Como criar um motion novo
1. Escolha um template em `templates/`.
2. Troque tema, dado e fonte, conferindo o número na fonte primária.
3. Renderize, revise diagramação e tamanhos de fonte.
4. Salve código e arquivo final em `motions/AAAA-MM-DD-tema/`.
