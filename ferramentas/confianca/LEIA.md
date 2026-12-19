# Página "A LojaBit é confiável?" (dossiê de reputação) — 19/12/2026

Pedido do Nevander depois de um vídeo (@fontanadigital): ter uma página forte e positiva para quem pesquisa
"lojabit é confiável" no Google ou pergunta a uma IA, além do Reclame Aqui.

- Página de conteúdo da Loja Integrada: `/pagina/lojabit-e-confiavel-avaliacoes.html`
  (título "A LojaBit é confiável? Avaliações, Reclame Aqui e provas para conferir").
- `dados.json`: os números conferidos (Google, Reclame Aqui, domínio, trechos de avaliações) e a data da conferência.
- `python3 gerar.py` cria `out/<slug>.html` (CSS + texto + JSON-LD + script pequeno) e `out/meta.json`.
- Publicação: pelo Chrome do Nevander, no painel (`/painel/plataforma/pagina/<id>/editar`), colando o `out/<slug>.html` inteiro.

## Regras

- Cada número tem link para a fonte de fora do site (Google, Reclame Aqui, consulta de domínio). Não escrever número sem fonte.
- Trechos de avaliações: curtos (até 14 palavras), palavras do cliente, primeiro nome + inicial, mês/ano. Os textos completos ficam no Google.
- Sem `AggregateRating`/`Review` no JSON-LD: o Google não aceita nota que a própria loja publica sobre si (só WebPage, FAQPage e trilha).
- Nota e total do Google se atualizam sozinhos (`data-lbnota`, `data-lbav`, robô da Vitrine); os temas, pelo script da página.
  Reclame Aqui e trechos são conferidos à mão: atualizar `dados.json`, gerar e republicar.
- O site troca "LojaBit" por "@LOJABIT" na tela; onde o texto precisa ficar como foi escrito, usar `<span class="lbl">`.
- Papel de cada página: esta = reputação e provas; `e-seguro-comprar-na-lojabit` = como a compra é protegida;
  https://avaliacoeslojabit.com.br (repositório suedgrisoni/avaliacoes-lojabit, no ar desde 19/12/2026) = mural de trechos por assunto,
  com texto próprio, sem repetir esta página. Os dois se ligam por links.
