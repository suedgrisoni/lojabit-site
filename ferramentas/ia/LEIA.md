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

Endereço dos arquivos: `endereco.txt` (desde 10/12/2026 `https://ia.lojabit.com`, no GitHub Pages; CNAME `ia` → `suedgrisoni.github.io` na GoDaddy).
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

## Aviso aos buscadores e datas do sitemap (10/12/2026)

- Todo arquivo traz a hora em que foi gerado, então "mudou" é decidido por `ferramentas/ia_indexnow.py comparar`,
  que compara com a versão publicada **ignorando datas e horas**. Quem não mudou de verdade mantém no `sitemap.xml`
  a data (`lastmod`) antiga, para o Bing e o Google confiarem nas datas.
- Depois de publicar, `ia_indexnow.py enviar` espera a versão nova entrar no ar e avisa o **IndexNow** (Bing, Yandex,
  Seznam, Naver...) só dos endereços que mudaram. A chave fica em `indexnow.txt` e é publicada como `/<chave>.txt`
  (é pública por natureza). Sem HTTPS funcionando no domínio, não envia nada e só deixa um aviso no Actions.
- Para avisar de todos os arquivos de novo: Actions > "Arquivos para IAs" > Run workflow, marcando a opção "todos".
- O primeiro aviso, quando o ramo publicado ainda não tem a chave, vai com todos os endereços.

## Ligações no site (painel da Loja Integrada > Códigos HTML, 10/12/2026)

- **"IA - llms.txt no cabeçalho"** (cabeçalho, todas as páginas exceto checkout):
  `<link rel="describedby" type="text/markdown" href="https://ia.lojabit.com/llms.txt">`. Fica no HTML de propósito
  (não vai para os arquivos `dist/`), para robôs que não rodam JavaScript.
- **"IA - link no rodapé"** (rodapé, todas as páginas exceto checkout): link "Informações para IAs (llms.txt)" para
  `https://ia.lojabit.com/`; está no HTML e um script pequeno só o coloca no fim da coluna de páginas do rodapé.
- No Bing Webmaster Tools o site é a propriedade de domínio `lojabit.com`, que cobre o `ia.lojabit.com`.


## Aviso ao Bing das páginas do www.lojabit.com (10/12/2026)

- Plano do Nevander para dominar as citações no Copilot: o Bing precisa saber logo quando um produto muda de preço,
  esgota, volta ou entra no site, e quando sai uma página nova ("parecidos com", guias).
- O IndexNow não serve para o www (a Loja Integrada não deixa pôr o arquivo da chave na raiz), então
  `ferramentas/bing_aviso.py` usa a API de envio de URLs do Bing Webmaster Tools, com a chave no segredo
  **BING_API_KEY** do repositório (Settings > Secrets and variables > Actions). A chave nunca aparece no log.
- Roda no mesmo `.github/workflows/ia.yml` (a cada gravação dos robôs e todo dia às 06h17), antes de publicar o ramo `ia`.
- Guarda no ramo `ia`, em `estado/bing.json`, a assinatura de cada página (nome, tamanhos, preço, estoque) e a fila do que
  ainda não coube na cota diária do Bing. A primeira rodada põe todas as páginas na fila, na ordem: "parecidos com",
  guias, perfumes, relógios, hidratantes e body splash.
- Sem a chave, não envia nada e só guarda a fila. Com dados incompletos (menos de 300 páginas), mantém o estado anterior.
- 10/12/2026: chave criada pelo Nevander (segredo BING_API_KEY); a API aceitou o site como `https://www.lojabit.com/`, com cota
  de 1.000 páginas por dia. Primeira rodada: as 841 páginas foram avisadas de uma vez.

## Preço de hoje no "Em resumo" do produto (10/12/2026)

- Código `src/1799016.html` (vai no `dist/rod.js`): na linha "Na @LOJABIT:" do "Em resumo" acrescenta
  "Preço hoje: 5 ml R$ … · 10 ml R$ … (10% off no Pix). Pedido pago até 13h em dia útil sai no mesmo dia."
- Lê os microdados de cada tamanho que a Loja Integrada já põe na página (preço no Pix, estoque e SKU "CODIGO-5ml"),
  então acompanha sozinho qualquer mudança de preço. Preço normal = Pix ÷ 0,9 (confere a volta; se não fechar, mostra o Pix).
  `?lbpreco=0` desliga para teste.

