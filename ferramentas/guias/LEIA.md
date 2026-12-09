# Páginas de dúvida (guias) — "uma página por dúvida, ligadas por assunto"

Pedido do Nevander em 09/12/2026, depois de um vídeo sobre SEO: criar uma página para cada dúvida que o cliente
manda (de medo, de preço e de depois da compra) e ligar as do mesmo assunto com links no meio do texto, para o
Google ver autoridade no assunto inteiro.

## O que existe

- Páginas de conteúdo da Loja Integrada em `/pagina/<slug>.html`, ativas (entram no sitemap) e escondidas do rodapé
  pelo código do painel "Rodape - guias no indice" (esconde todo link `/pagina/guia-` e `/pagina/melhores-perfumes-arabes-`).
- Página central: **Guias de Perfume** (`/pagina/guias-de-perfume.html`), organizada por assunto.
- Meta descrição de cada página: mapa `D` no código HTML do painel **1725073**.

## Assuntos (clusters) — `ASSUNTOS` em `base.py`

| Assunto | Páginas |
|---|---|
| Comprar original e sem medo | importado original, árabe original, código de lote, APC, é seguro comprar |
| Decants e tamanhos | decant, tamanho (5 a 100 ml), APC |
| Fixação e uso | fixação e projeção, quantas borrifadas, não sinto meu perfume, EDT x EDP x Extrait |
| Validade e cuidados | perfume vence, perfume estragou, onde guardar, código de lote |
| Escolher e presentear | melhores árabes masc./fem., árabe para o calor, presente, feromônio |

Cada página termina com "Mais sobre {assunto}" (as irmãs) e o link da página central, e tem links no meio do texto
para as irmãs e para as categorias e produtos da loja.

## Como gerar

`python3 gerar.py` (nesta pasta) cria `out/novas/<slug>.html`, `out/hub.html`, `out/edits.json` (o que trocar nas guias
antigas), `out/meta.json` e `out/manifesto.json`. A publicação é feita pelo Chrome do Nevander, no painel
(`/painel/plataforma/pagina/criar/` e `/painel/plataforma/pagina/<id>/editar`), lendo o conteúdo atual antes de gravar.

Regras dos textos: resposta curta no topo; só fatos da loja que estão na memória do projeto (políticas, preços, decants,
APC); nunca "réplica", "contratipo", "clone"; CTA para o concierge (`/#concierge`) e para produtos, não para o
WhatsApp (o Nevander prefere menos mensagens no WhatsApp), menos na APC, que é vendida por contato.

## Página nova de dúvida

1. Acrescente o dict em `novas.py` (slug começando com `guia-`), com `assunto`.
2. Acrescente o slug no assunto certo de `ASSUNTOS` (`base.py`), em `UMA`, `TIT` e `ORDEM_HUB` (`gerar.py`).
3. Gere, publique a página nova, republique a página central e as irmãs (o bloco "Mais sobre" muda).

## Medição

Ponto de partida em `ponto-de-partida-2026-12-09.md` (Search Console, propriedade https://www.lojabit.com/, conta
lojabitvr@gmail.com, `authuser=2` no Chrome do Nevander). Comparar aos 30, 60 e 90 dias pelas páginas `/pagina/guia-`.

Tarefa agendada **"Medição mensal das guias de perfume"** (todo dia 8, às 10h23, horário de Brasília; a primeira em
08/01/2027): lê o Search Console no Chrome do Nevander e a planilha de perguntas do concierge, grava o relatório em
`relatorios/AAAA-MM-DD.md` e sugere as próximas páginas. Não mexe no site.

## Vídeos do canal nas guias (09/12/2026)

4 guias ganharam, logo antes do primeiro `<h2>`, um bloco "Em vídeo" com a capa de um Short do canal @lojabit
(o vídeo só carrega quando a pessoa toca; código 1799015 no dist/rod.js):

| Guia | Vídeo |
|---|---|
| guia-perfume-arabe-original (1041366) | SUA-gM0Tp0w (selo novo da Lattafa) |
| guia-perfume-arabe-para-o-calor (1044130) | mev1EP3Ku2Y (3 árabes para o calor) |
| guia-decant-de-perfume (1041367) | BnRWK_dQi_A (o que são decants) |
| guia-edp-edt-extrait-diferenca (1044129) | DATLv1A9_oE (Extrait de Parfum) |

Se alguma dessas páginas for regerada pelo gerar.py, recoloque o bloco (ele não está no gerador).
