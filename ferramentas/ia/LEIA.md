# Arquivos para IAs e agentes de compra (llms.txt) — 09/12/2026

Pedido do Nevander: um llms.txt "realmente elaborado, seguindo as recomendações", para facilitar o trabalho de qualquer
IA que procure saber algo da @LOJABIT.

## O que é gerado

| arquivo | para quê |
|---|---|
| `llms.txt` | índice no formato llms.txt v2 (llmstxt.org): resumo, fatos essenciais, perguntas frequentes e links para tudo (políticas, departamentos, famílias, ocasiões, marcas, relógios, guias, "parecidos com", cidades) |
| `llms-full.txt` | tudo em um arquivo: o índice, as informações completas da loja e a lista de preços de todos os produtos |
| `agents.md` | instruções para agentes de compra: como achar produto, pôr na sacola (`/carrinho/produto/ID/adicionar`) e finalizar; regras (confirmar com a pessoa, usar o preço da página, não inventar) |
| `loja.md` | informações completas da loja (vem de `fatos.md`) |
| `precos/*.md` | uma linha por produto à venda, com tamanhos e preços, por tipo |
| `catalogo/<marca>.md` | catálogo detalhado de cada marca: tamanhos com o id para a sacola, famílias, ocasião, fixação, notas e os textos da loja (partes de até ~90 KB) |
| `catalogo/relogios.md`, `hidratantes-e-body-splash.md`, `casas.md` | relógios, hidratantes e body splash, e quem é cada casa |
| `index.html`, `robots.txt`, `sitemap.xml` | página simples para pessoas e buscadores no endereço dos arquivos |

## De onde vem cada coisa

- Produtos, preços e estoque: `concierge/base.json`, `concierge/p/`, `concierge/outros.json`, `carrossel/relogios.json`
  (o robô "Carrossel e concierge" atualiza 5 vezes por dia). Só entram produtos com algum tamanho à venda.
- História das casas e perfumistas: `ferramentas/perfumes_dossie_*.json`.
- Texto fixo da loja: `resumo.md` (fatos essenciais do llms.txt), `fatos.md` (informações completas) e `paginas.json`
  (páginas institucionais, cidades, departamentos, ocasiões e descrições das guias). Conferido no site em 09/12/2026.
  **Mudou frete, pagamento, política, endereço ou horário? Edite esses arquivos.** O resto se atualiza sozinho.
- `categorias_site.txt`: categorias do site, usada para saber quais marcas têm página (o GitHub Actions relê o sitemap).

## Como se atualiza

`.github/workflows/ia.yml` roda no GitHub a cada push no main que mude os dados acima e todo dia às 06h17. Ele gera tudo
com `python3 ferramentas/ia_arquivos.py --saida /tmp/ia --online` e publica no ramo **`ia`** (só os arquivos gerados,
um commit só, substituído a cada vez). Não mexe no main, então não atrapalha os robôs.

Endereço dos arquivos: `endereco.txt` (hoje `https://raw.githubusercontent.com/suedgrisoni/lojabit-site/ia`).
Para usar o domínio próprio `https://ia.lojabit.com`:
1. GitHub > Settings > Pages: Source "Deploy from a branch", branch `ia`, pasta `/ (root)`.
2. GoDaddy > lojabit.com > DNS: registro CNAME, nome `ia`, valor `suedgrisoni.github.io`.
3. Neste repositório: `dominio.txt` = `ia.lojabit.com` e `endereco.txt` = `https://ia.lojabit.com` (commit no main).
4. Em Settings > Pages, marcar "Enforce HTTPS" quando o GitHub liberar.

## Testar

`python3 ferramentas/ia_arquivos.py --saida /tmp/ia` mostra o tamanho de cada arquivo e para com erro se: a base tiver
menos de 300 perfumes, um arquivo não começar com H1, ou aparecer réplica/contratipo/clone/dupe fora de uma frase que nega.

## O que a pesquisa disse (09/12/2026)

- Os robôs das buscas com IA quase nunca pedem o llms.txt (Ahrefs: 97% dos arquivos sem nenhuma visita em maio de 2026),
  e o Google diz que ele não é preciso para aparecer na busca. Ele ajuda quando um agente (de compra ou de navegador)
  já está olhando a loja ou recebe o link, e o Lighthouse do Chrome o confere na auditoria de navegação por agentes.
- O que mais pesa para aparecer nas respostas das IAs continua sendo o texto das próprias páginas, os dados estruturados,
  o Perfil da Empresa no Google, o Bing e as menções em outros sites.
- A Loja Integrada não serve arquivo na raiz (`www.lojabit.com/llms.txt` dá 404) e só redireciona URL de produto.
