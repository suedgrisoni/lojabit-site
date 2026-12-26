# lojabit-site

Arquivos do visual do site **www.lojabit.com** (Loja Integrada), entregues pelo **jsDelivr** e guardados em cache no celular do cliente.

## Por que existe (Etapa 3 — 02/11/2026)

Antes, os ~80 códigos HTML "de todas as páginas" do painel da Loja Integrada iam **dentro de cada página** (≈1 MB de HTML por página).
O celular baixava tudo de novo a cada página aberta.

Agora esses códigos viraram **4 arquivos** que o celular baixa **uma vez** e guarda:

| arquivo | o que tem | onde entra |
|---|---|---|
| `dist/cab.css` | estilos dos códigos do cabeçalho | cabeçalho |
| `dist/cab.js` | scripts dos códigos do cabeçalho | cabeçalho |
| `dist/rod.css` | estilos dos códigos do rodapé | rodapé |
| `dist/rod.js` | scripts dos códigos do rodapé | rodapé |

No painel ficaram só **2 códigos carregadores** (veja `painel/`), mais os que precisam ficar no HTML
(dados estruturados do Google, pixel da Meta, CSS do tema que vale também no checkout, códigos de uma página só e os desligados).

## Como está organizado

- `src/<id>.html` — o conteúdo de cada código, igual ao que estava no painel (o número é o ID do código na Loja Integrada).
- `ordem.json` — a ordem em que a Loja Integrada punha os códigos na página. **Os arquivos seguem essa ordem.**
- `build.py` — monta `dist/` a partir de `src/` e `ordem.json`:
  - cada `<script>` de cada código vira um bloco `try/catch` (se um código der erro, os outros continuam, como antes);
  - os `<style>` viram CSS na mesma ordem;
  - o JavaScript é compactado (terser) e o CSS tem comentários e espaços removidos.
- `dist/manifesto.json` — tamanho e impressão digital (sha256) de cada arquivo e a lista de códigos.
- `painel/` — o conteúdo exato dos 2 códigos carregadores do painel (gerado por `ferramentas/carregador.py`).

## Como mudar um código

1. Edite `src/<id>.html` (ou crie um novo e coloque em `ordem.json` no lugar certo).
2. Rode `python3 build.py` (precisa de Node com `terser` para compactar o JS; sem ele o JS sai sem compactar).
3. Teste antes de publicar: `python3 ferramentas/testa.py` abre o site ao vivo com os arquivos novos de `dist/`
   (só no navegador do teste) e compara com o site de hoje, no celular e no computador.
4. Faça o commit e o push.
5. Rode `python3 ferramentas/carregador.py` (antes: `git fetch --depth=500 origin main`). Ele gera `painel/versoes.json`
   com o commit de cada arquivo (o **commit em que ele mudou pela última vez**, assim o cliente só baixa de novo o que mudou).
6. Faça o commit e o push de `painel/versoes.json` (pode ir junto `painel/cabecalho.html` e `painel/rodape.html`). **Pronto: não precisa mexer no painel.**
   Desde 15/12/2026 o carregador do painel se atualiza sozinho: cada celular confere o `painel/versoes.json` do main
   (raw.githubusercontent.com, cache de 5 min; reserva: jsDelivr @main) 3 s depois que a página carrega, no máximo a cada 10 min,
   guarda a lista e já baixa (prefetch) só o arquivo que mudou; a página seguinte usa a versão nova, do cache.
   Para conferir no site: abra duas páginas (a 2ª já usa a nova) ou veja `window.lbV` no console. `?lbver=0` ignora a lista guardada.
   **Para voltar atrás**: publique um `versoes.json` com `"t"` maior e os commits antigos.
   Se um commit da lista não carregar (cdn e fastly), o celular volta sozinho para as versões "de fábrica" gravadas no painel.
   O painel (cabeçalho **1720982 "Etapa 3 - arquivos cabeçalho"**, rodapé **1718611 "Etapa 3 - arquivos rodapé"**) só precisa ser
   colado de novo se o formato do carregador mudar (ou, de vez em quando, para atualizar as versões de fábrica).

**Não cole o código de volta no painel**: ele rodaria duas vezes (no painel e no arquivo).

Atenção: a Loja Integrada pode mudar a ordem dos códigos de "todas as páginas" quando muitos são salvos de uma vez
(em 02/11, depois de salvar os 80, vários trocaram de lugar). Dentro dos arquivos a ordem é a de `ordem.json` e não muda.
No painel sobraram poucos códigos com conteúdo, e nenhum depende dos carregadores; o que importa é o que a loja já garante:
códigos de uma página só vêm antes dos de todas as páginas, e a "Configuração CSS do tema NDellas" (todas as páginas, com checkout) vem por último.

Os endereços são presos a um commit (`@<sha>`), por isso o jsDelivr e o celular podem guardar o arquivo por 1 ano sem risco:
um conteúdo novo sempre tem um endereço novo.

## Segurança

- Se o `cdn.jsdelivr.net` falhar, os carregadores tentam `fastly.jsdelivr.net` sozinhos.
- Cada código continua isolado (`try/catch`): o erro de um não derruba os outros (aparece no console como `lojabit codigo <id>`).
- Os conteúdos antigos de cada código estão guardados no projeto (backup antes de cada mudança).

## Carrosséis da página do produto (04/11/2026)

- Código `src/1799001.html` (só no repositório, não existe no painel) busca os dados; quem desenha é o `src/1718168.html`
  (Visual novo 31), com os mesmos cartões do site (tamanhos e preços dos decants, selos das famílias, sacola no celular):
  "Parecidos com o X" (+ link "Ver a comparação completa") e "Com a mesma proposta". Perfume sem dados continua com o
  "Perfumes parecidos" antigo (mais vendidos com as mesmas notas).
- Preços: tarefa agendada "Carrossel: preços atualizados" (7h17, 10h17, 15h17, 19h17 e 22h17).
- Dados: `carrossel/base.json` (listas feitas pelo Claude a partir da base de perfumes) + `carrossel/p/<id>.json`
  (um arquivo pequeno por produto, com link, foto e preço atual lidos da listagem pública da loja).
- O site lê `carrossel/v.json` pelo raw.githubusercontent (cache de ~5 min) e os dados pelo jsDelivr preso ao commit indicado nele;
  por isso atualizar preços NÃO precisa mexer no painel nem nos carregadores.
- Atualizar preços: `python3 ferramentas/carrossel.py atualizar` → commit + push de `carrossel/p` → `python3 ferramentas/carrossel.py versao`
  → commit + push de `carrossel/v.json`.
- Listas (quem aparece em cada carrossel): `python3 ferramentas/carrossel_listas.py` refaz `carrossel/base.json` a partir de
  `carrossel/acordes.json` (acordes de cada perfume), `carrossel/paginas.json` (páginas "Parecidos com…") e da listagem da loja.
  Perfume novo entra pelo passo 11 da rotina diária do dossiê (`carrossel_exportar.py` acrescenta em acordes.json).
- **Desde 12/11/2026 o perfume novo entra sozinho**: a tarefa "Carrossel: preços atualizados" (5x por dia) roda antes
  `python3 ferramentas/carrossel_novos.py` (perfume no ar sem acordes ganha acordes lidos da própria página pública:
  "Estilo olfativo" + "Acordes principais") e `python3 ferramentas/carrossel_listas.py` (refaz quem aparece em cada carrossel).
  Não precisa de chave nem do computador. A listagem da loja é lida uma vez e guardada por 20 min para os três passos.

## Verificador diário de todos os sistemas (12/11/2026)

`python3 ferramentas/verificador.py [--corrigir]` confere, para cada perfume no ar (base pública do robô dos filtros):
família olfativa, dia/noite, estação, ocasião, carrossel, decant na promoção (categoria escondida 24495076, menos a lista FORA, hoje vazia; só entra quem passa no preço x custo com 10% + Pix)
e decant na página Decants. Com `--corrigir` e o token da API em `~/.lb/li_token`, acrescenta as categorias que faltam
(nunca tira). Roda na tarefa diária do dossiê; o resultado vai no resumo para o Nevander.

## Relógios (13/11/2026)

- `src/1799004.html` → `dist/rel.css` + `dist/rel.js` (grupo `rel` em `ordem.json`), carregados pelo `src/1799005.html`
  (dentro do rod.js) **só** na página de um relógio e nas listagens (categoria, marca, busca) com cartão de relógio,
  do mesmo commit do rod.js. O `build.py` põe a "versão" dos arquivos rel dentro do rod.js (`__REL_V__`): toda mudança
  em rel.* muda o rod.js, então basta seguir o passo a passo acima (commit, carregador, colar o rodapé 1718611).
- Página do relógio: "O relógio em números" (ficha em movimento), resumo perto do preço, simulador de pulso com
  "pulseira ajustada" pelo WhatsApp, "Na sua compra", "Encomendar pelo WhatsApp" quando esgota, guia de cuidados e de água,
  termos da ficha explicados ao tocar, "Com a mesma proposta" + comparador e dados estruturados (additionalProperty).
- Listagens: etiqueta "Automático · 40 mm · 100 m" nos cartões e filtros de relógio (movimento, tamanho, água, vidro,
  funções, cor, pulseira, caixa) no mesmo filtro do site.
- Tudo sai da "Ficha técnica" da descrição. A base dos outros relógios é `carrossel/relogios.json`
  (`python3 ferramentas/relogios.py`, lê as páginas públicas), refeita 5x por dia pela tarefa "Carrossel: preços atualizados";
  o site acha o arquivo pelo `carrossel/v.json` (o `carrossel.py versao` aponta para o commit mais novo de carrossel/p ou relogios.json).
- Padrão do anúncio novo: título com o diâmetro ("... Automático 40mm Mostrador Azul REF") e ficha com Movimento, Caixa
  (diâmetro e espessura), Resistência à água, Vidro, Fundo, Funções, Pulseira (+ Reserva de marcha e Frequência nos mecânicos;
  Peso, ponta a ponta e Luminescência quando houver). O verificador diário (item 8) confere e põe o diâmetro no título sozinho.

### Dossiê na descrição dos relógios (13/11/2026)

- `ferramentas/relogios_dossie.py` grava 4 seções na descrição de cada relógio, pela API: "O dossiê do {modelo}",
  "Feito para quê e onde usar", "A {marca} em N momentos" e "Você sabia?". Os dados, com fontes, ficam em
  `ferramentas/relogios_dossie_marcas.json` e `ferramentas/relogios_dossie_modelos.json`.
- O `dist/rel.js` desenha a linha do tempo, o mapa de ocasiões e os cartões; sem JavaScript continua texto normal.
- Relógio novo: o verificador (item 9) grava sozinho as seções que saem da ficha; família ou marca nova segue
  `ferramentas/relogios_dossie.md` (pesquisa com fonte), feito pela tarefa diária.

### Pulso, quiz, tamanho real, páginas-guia, página da marca, guia do proprietário e posts (13/11/2026)

Tudo abaixo se atualiza sozinho quando entra um relógio novo (sai da ficha técnica, do preço e do dossiê):

- **Meu pulso em todo o site** (`rel.js`): a medida fica guardada no aparelho (`localStorage lbPulso`); cada cartão de relógio ganha
  o selo "Ideal / Discreto / Marcante / Grande no seu pulso", os filtros ganham o grupo "No meu pulso" e a página do relógio,
  um chip. A barra "Encontre o seu" das listagens abre o quiz, guarda o pulso e liga as páginas-guia.
- **Som do tique-taque** (`rel.js`): toque no cartão das batidas; o som é sintetizado na hora (sem arquivo de áudio), na
  frequência real do movimento.
- **Extras sob demanda** (`src/1799006.html` → `dist/rex.css` + `dist/rex.js`, grupo `rex`): o `rel.js` só baixa esses dois arquivos
  quando o cliente pede. Têm o **quiz** de 4 perguntas (`#quiz` em qualquer listagem de relógio), o **tamanho real na tela**
  (ajuste único com um cartão em pé; `localStorage lbPxMm`) e o **guia do proprietário** (`?guia=1` na página do relógio: ficha,
  cuidados, usos e história, para imprimir ou salvar em PDF).
- **Páginas-guia** (subcategorias de Relógios): regras em `ferramentas/relogios.py` (`GUIAS`), textos em
  `ferramentas/relogios_guias.json`, criação e sincronização em `ferramentas/relogios_guias.py`. O verificador (item 10) põe e
  tira cada relógio das guias todo dia. Guia nova: acrescentar a regra em `GUIAS` (id 0), o texto no JSON, rodar
  `relogios_guias.py --criar`, pôr o id devolvido em `GUIAS` e acertar o endereço no painel (a API troca letra acentuada por "-").
- **Página da marca**: `relogios_dossie.py --marcas` (e o verificador, item 11) põe no fim do texto da categoria da marca
  "A história da {marca} em N momentos" e "Você sabia?", com todos os momentos de `relogios_dossie_marcas.json`.
  Desde 14/11/2026 a lista "Na @LOJABIT você encontra N relógios {marca} originais" também é viva: um item por relógio À VENDA
  (link, ficha em uma linha, uso ideal e uma curiosidade), tirada do `carrossel/relogios.json`. Relógio que esgota sai; relógio
  novo entra. O parágrafo de abertura e o parágrafo final da categoria continuam escritos à mão.
  **Atenção (visto em 14/11/2026):** o texto de categoria gravado pela API fica certo no cadastro, mas a loja pode levar horas
  para mostrar (6 das 9 páginas de marca ainda mostravam o texto antigo 8 horas depois). Salvar a categoria pelo formulário do
  painel (`/painel/catalogo/categoria/ID/editar`, enviando o próprio formulário da página, com o campo `parent` conferido)
  atualiza na hora. O verificador diário só usa a API: a mudança dele aparece sozinha, com esse atraso.
  **Cuidado com o `parent` (09/12/2026):** o HTML do formulário não marca a categoria-mãe no `<select name="parent">`; quem marca é
  o JavaScript da página (`const parentId = '…'`). Enviar o formulário lido por `fetch` manda `parent=-` e joga a categoria para a
  raiz do menu (aconteceu com Longa Duração, Para o Calor e Presentes de Natal, que são filhas de "Encontre seu Perfume" 24474617,
  e o menu do computador estourou). Sempre ler `parentId` da página e enviar `parent` com esse valor ("" ou "None" = raiz).
- **Menu Relógios em dois grupos** (`src/1799007.html`, só CSS + `src/1717276.html` no painel Departamentos): "Por marca" e
  "Por tipo e ocasião". Página-guia é a subcategoria cujo endereço tem "relogio"; marca é o resto. Está em PRÉVIA
  (`?lbmenu=1` liga, `?lbmenu=0` desliga); para publicar, `PUBLICADO = true` no `src/1799007.html`. O painel Departamentos
  já conta certo para todos: "9 marcas e 7 guias".
- **`carrossel/relogios.json`** leva, por relógio, `ct` (tipos), `oi`/`oc` (ocasiões ideais e em que também vai bem) e, no topo,
  `g` (páginas-guia com 3 relógios ou mais à venda). O quiz e a barra leem daí.
- **Posts "Você sabia?"** (`ferramentas/relogios_posts.py`): um relógio por post, com legenda para Instagram Reels, TikTok,
  Threads, YouTube Shorts, WhatsApp Stories, BiliBili, X e Kwai. Segue as regras dos posts (produto sem o nome da marca, criador,
  gancho de venda, limites e hashtags de cada rede, conferidos por código). `--novos ARQ.md` gera só os relógios que ainda não
  tiveram post (`relogios_posts_feitos.json`). Os números de hashtags e limites ficam na tabela `REDES`, com a data da pesquisa;
  depois de 60 dias o programa avisa para pesquisar de novo.

### Vídeo de cada relógio (14/11/2026)

Pedido do Nevander: um vídeo em cada relógio, que gere desejo. Piloto aprovado em 14/11/2026 ("Ficou bom, pode fazer nos outros também").

- **O que é**: vídeo em pé (720x1280, 30 qps, 13 a 16 s, cerca de 2 MB) feito só com as fotos reais do relógio e os dados
  da ficha. Cenas: a foto principal com o nome; um close (mostrador, cronógrafo, bisel ou zoom da foto principal) com o que
  ele tem de mais especial; outro ângulo (perfil ou três-quartos) com a segunda coisa especial ou o movimento; o fundo
  transparente com o movimento, quando existe a foto; e o convite final (original, 10% off no Pix, 3x sem juros). Som:
  tique-taque sintetizado no ritmo do movimento (6 ou 8 batidas por segundo nos mecânicos; 1 por segundo no quartzo e no
  solar). Os textos não citam a marca (o vídeo também serve para as redes).
- **Como gera**: `ferramentas/relogios_video.py` (lê a página do relógio, escolhe as fotos pelo nome do arquivo, leva o
  fundo da foto ao branco puro, enquadra pelo recorte do relógio, escreve os textos pela ficha e pelo dossiê, filma
  `ferramentas/relogios_video/modelo.html` com Playwright e junta o som com ffmpeg). As fontes ficam em
  `ferramentas/relogios_video/fontes/` (Cormorant Garamond e Jost, licença SIL OFL), para não depender da internet.
  - `--plano [IDs]` mostra fotos e textos; `--quadros ID` monta uma folha com um quadro de cada cena; `--gerar [IDs]`
    filma; `--novos` filma só o relógio sem vídeo ou cujo vídeo precisa ser refeito (pela impressão digital: nomes das
    fotos da página, campos da ficha usados nos textos, curiosidade do dossiê, `VERSAO` e o modelo); `--publicar` envia.
  - Mudou o desenho do vídeo? Aumente `VERSAO` no topo do arquivo: todos são refeitos na próxima rodada.
  - A curiosidade que fala do fundo da caixa só entra quando a página tem a foto do fundo (senão o texto não bate com a
    imagem); nesse caso vai a próxima curiosidade do dossiê.
- **Onde ficam**: no ramo `videos` do repositório (não pesa no `main` nem nos clones das tarefas). Cada publicação é um
  commit só com os vídeos daquele lote (até 8), para cada pacote ficar pequeno na jsDelivr; os anteriores continuam no
  histórico do ramo. `carrossel/videos.json` guarda, por relógio, o commit (`s`), a impressão digital (`h`) e a duração.
  `ferramentas/relogios.py` copia o commit para `carrossel/relogios.json` (`vd`) e a duração (`vt`).
- **No site** (`rel.js`, função `video`): botão "Ver em vídeo" no canto da foto do produto (no celular embaixo à esquerda,
  ao lado do "Toque para ampliar"; no computador em cima à esquerda, longe da dica de zoom e do contador). O vídeo
  só baixa quando o cliente toca: abre por cima da página, com som, e fecha no X, fora do vídeo ou no Esc.
  Endereço: `https://cdn.jsdelivr.net/gh/suedgrisoni/lojabit-site@<vd>/v/<id>.mp4` (capa: `.jpg`).
- **Relógio novo**: a tarefa "Carrossel: preços atualizados" roda `--novos` e `--publicar` e o vídeo entra sozinho.

## Parcelamento: cartão em até 3x sem juros (08/12/2026)

Pedido do Nevander: "Agora o site parcela somente até 3x sem juros". No checkout, o cartão (Mercado Pago) vai de 1x a 3x sem juros
e de 4x a 12x com juros; a PagaLeve continua com o Pix parcelado em 4x.

- `src/1799014.html` (cabeçalho, logo depois da nitidez): a Loja Integrada mostra na vitrine e no produto a MAIOR parcela sem juros
  entre as formas de pagamento, que passou a ser a da PagaLeve ("até 4x de R$ X sem juros"). O código troca essa linha pela do
  cartão, "até 3x de R$ (preço ÷ 3) sem juros", com o mesmo arredondamento da loja (corta os centavos), e vale também para o que
  aparece depois (MutationObserver). Parcela mínima de R$ 5,00. `?lbparc=0` desliga só para teste. Se o cartão mudar, mude `MAX`.
- Textos fixos com 3x: faixa do topo (1717249), selos e rodapé (1717249, 1717521, 1717549, 1717548), página do produto (1717474),
  sacola (1717522), quiz dos relógios (1799006), meta de /ofertas (1717284), cálculo da parcela dos cartões (1718611, preço ÷ 3) e
  etiqueta "até Nx sem juros" dos cartões limitada a 3x (1717246).
- Fora do repositório (já trocados): 127 textos de categoria e 15 SEO de categoria (API), códigos de uma página só no painel
  (1717248 vitrine da home, 1717250 descrições, 1719413 perguntas da home), 10 páginas de conteúdo (cidades, loja, "É seguro
  comprar": "Cartão de crédito em até 3x sem juros (de 4x a 12x, com juros da operadora)"), cabeçalho dos e-mails e os 27 e-mails
  de carrinho/navegação/cancelado no Editor de e-mail, robô de rastreio (Rastreio.gs), modelo de e-mail da Brevo
  (email_12anos.html), prompt do concierge (v20), guia de categorias de estilo do dossiê e os vídeos dos relógios (VERSAO v3).

## Nitidez das fotos (14/11/2026)

Pedido do Nevander: "fotos totalmente nítidas". O site pedia ao servidor de imagens fotos menores do que a tela mostra
(galeria do celular 600/800 px numa tela que precisa de ~1170 px; cartões do computador 300 px onde precisam de até ~580 px)
e o navegador esticava. Os arquivos em si estão bons: 3.238 de 3.258 fotos dos produtos ativos estão no máximo que a
Loja Integrada guarda (1448 px; pedir 2500x2500 entrega o arquivo inteiro).

- `src/1799008.html` (cabeçalho, primeiro da ordem): cada foto de produto ganha um `srcset` "Nx" com a versão no tamanho
  certo (tamanho na tela x densidade, até 3; 1,5 no modo economia de dados; degraus 120…1200 e 2500=1448 px). O `src`
  não muda (tamanho na página igual; códigos que trocam a foto continuam funcionando: quando trocam o `src`, a versão
  nítida antiga sai na hora). Só depois do DOMContentLoaded e só fotos visíveis: ainda não baixadas até 2500 px da tela,
  já baixadas até 1100 px (assim a atual fica na tela até a nítida chegar). Fotos com `srcset` de outro código ficam de fora.
  `?lbnit=0` desliga só no aparelho (para comparar), `?lbnit=1` liga de novo.
- `src/1717557.html` (galeria do celular): já nasce com o `srcset` nítido (`window.__lbSS`), sem baixar a de 800 px antes.
- `src/1718148.html` (galeria do computador): `srcset` vai até o arquivo inteiro (1448w).
- `ferramentas/carregador.py`: a foto adiantada no celular (preload da 1ª foto) é a do tamanho nítido, a mesma da galeria.
- Medido no ar (Playwright, iPhone 13 e PC 1440 px densidade 2): fotos esticadas na tela 0 (antes 5 de 6 na página do
  produto no celular e 4 de 4 na categoria no computador); o servidor já entrega WebP para quem aceita.
- Fotos com arquivo pequeno de origem (nenhum código resolve): 17 fotos de relógio (fundo/caixa/ambiente, 687–1000 px,
  a última de cada galeria) e 3 do kit Dolce & Gabbana K (1024 px).

### Prévia do link nas redes (18/11/2026)
Quando alguém manda o link da home ou de uma categoria no WhatsApp, Instagram, Facebook, Telegram ou X, o app monta a prévia
com o `og:image`. A Loja Integrada põe ali o logo (499x138), e o Facebook avisava "Imagem muito pequena" (mínimo de 200x200):
a prévia saía sem foto. Nos produtos ela já põe a foto do produto (800x800), que está certa.
- `social/compartilhar-1200x630.jpg` (ferramentas/compartilhar: modelo, LEIA.md) e `painel/compartilhar.html`, gerado pelo
  `carregador.py`, colado no painel em 2 códigos de **cabeçalho**: "Compartilhar - home" (Página inicial) e "Compartilhar -
  categorias" (Página da categoria). Os apps ficam com a primeira imagem válida, que passa a ser a nossa.
- `carregador.py` agora para se o clone for raso demais (com `--depth` curto, o commit mais antigo parece ter mudado tudo e o
  carregador apontava para o commit errado): rode `git fetch --depth=500 origin main` antes.
- 24/11/2026: códigos "Compartilhar - home" e "Compartilhar - categorias" criados no painel; nome da loja trocado para
  "@LOJABIT · Perfumes Importados, Árabes, Nicho e Relógios"; favicon novo (social/icone-512.png); botão "Compartilhar" na
  página do produto (src/1799009, link com utm_source=compartilhar&utm_campaign=indicacao).
- Container novo sem terser: o build.py deixa o JS sem minificar (e muda cab/rel/rex à toa). Antes do build:
  `npm i -g terser@5 && export NODE_PATH=$(npm root -g)`.

## Decants Granado em neon no menu (29/11/2026)

- `src/1799010.html` (grupo `rod`, logo depois do 1799007): põe o item "Decants Granado" logo depois de "Decants"
  no menu do computador (placa neon de duas linhas) e no menu do celular (cartão escuro com "Novo" e a frase
  "Perfumaria brasileira desde 1870 · 5, 10 e 30 ml"), com letreiro que pisca de vez em quando, e um pontinho neon no
  botão do menu do celular que some depois que a pessoa visita /decants-granado (guardado no aparelho).
- Movimento reduzido no aparelho: o neon fica aceso, sem piscar. Computador estreito (980–1199 px): os itens do menu
  chegam mais perto para a placa caber sem empurrar Relógios.
- `PUBLICADO = true` desde 29/11 (junto com a ativação dos 34 Granado). Para tirar do ar: `PUBLICADO = false`, build,
  commit, carregador e colar o rodapé 1718611 (com false, a prévia continua em `?lbgn=1`).
- O menu do computador é refeito por outro código depois que a página abre: o script confere de novo (tempos, `load`,
  mudança no cabeçalho e toque no botão do menu do celular) e nunca duplica o item.
- 29/11 (correção): no hover, o item herdava o sublinhado dourado que o tema dá a todo item do menu
  (`.nivel-um>li>a:after`, código 1717240) e ficava com uma faixa riscando o "GRANADO". Agora o componente é
  "blindado" (ver abaixo), tem anel de foco rosa para quem navega pelo teclado e também aparece na folha
  "Categorias" da barra de baixo do celular (vaga ao lado de Promoções; no tablet, faixa inteira).

## Rodapé enxuto (29/11/2026)

- `src/1799011.html` (grupo `rod`): as páginas de cidade/região (`/pagina/...-em-<lugar>.html`) saem da coluna
  "Institucional" e vão para o bloco recolhido "Atendemos Volta Redonda e região", logo abaixo das colunas (no celular,
  mais uma sanfona igual às outras). A frase visível ("Loja física em Volta Redonda e entrega em 1 dia em …") é montada
  sozinha com as cidades dos títulos das páginas: página nova de cidade entra sozinha.
- SEO: os links não são apagados nem trocados; o código só muda o lugar deles (mesmo endereço, mesmo texto). No
  computador o bloco usa `hidden="until-found"` (o Ctrl+F acha o texto e abre o bloco). No celular, que é a versão que o
  Google usa, os links já ficavam numa sanfona fechada; nada muda para ele. Os guias continuam escondidos do rodapé pelo
  código do painel "Rodape - guias no indice" (eles ficam na página Guias de Perfume).
- O `testa_estados.py` confere o bloco fechado e aberto e acusa se alguma página (/pagina/) que o servidor põe no rodapé
  sumir da página (alerta G).

## Validade dos dados guardados no aparelho do cliente (01/12/2026)

Pedido do Nevander: "o site está salvando preços durante muito tempo". Antes, cada parte do visual tinha a sua validade
(tamanhos nos cartões do computador até 7 dias, sem trocar na tela; sugestões da busca 6 h sem conferir; carrossel com o
preço da tarefa de 5x por dia). Agora vale **uma regra só** para tudo que é dado da loja (preço, tamanhos, esgotado):

| Idade do dado salvo | O que o site faz |
|---|---|
| até 30 min | usa o salvo na hora |
| de 30 min a 2 h | mostra o salvo, confere a página do produto por trás e **troca na tela** se mudou |
| mais de 2 h | não usa: busca de novo antes de mostrar (enquanto isso fica o preço que a própria loja mandou) |

- `1717246` (tamanhos nos cartões do computador, `lbv2:`): 7 dias -> 2 h; depois de conferir, refaz os tamanhos do cartão
  (`lbTroca`). Nos cartões montados pelo nosso código (filtros `[data-id]` e carrossel `.lbsm`), o preço principal do cartão
  também é acertado pelo menor tamanho disponível conferido (`lbPreco`). Os cartões da própria loja já vêm com o preço dela.
- `1717521` (cartões do celular, `lbxP2`): 7 dias -> 2 h; conferido há menos de 30 min vale direto; o que vem da base dos
  filtros aparece na hora e é conferido por trás (`lbConf`), trocando o cartão se mudou.
- `1717281` (preços nas sugestões da busca, `lbPrecos4`): 6 h -> regra acima; depois de conferir troca a sugestão (`lbRepinta`).
- `1721435` (`__lbS`, base dos filtros nas sugestões) e `1718168` (carrossel no computador): só usam a base se ela tiver
  menos de 2 h no aparelho. `1718611` (semente dos tamanhos pela base): 6 h -> 2 h.
- `1717661` (foto do tamanho, `lbFotos1`): continua 48 h (foto quase não muda); se a foto guardada não carregar (ex.: foto
  trocada no painel), volta para a foto original e apaga o guardado daquele produto (`lbFE`), que é buscado de novo.
- Escolhas do cliente (CEP, favoritos, vistos, pulso, filtros escolhidos) não têm validade: nunca são apagadas.
- A base dos filtros (`lbFil1`, robô "Vitrine LojaBit") continua sendo baixada a cada 2 h. **Atenção:** o robô relê cada
  produto ~1 vez por dia, então a base pode ter preço de tamanho velho; por isso ela nunca é mostrada sem conferência.
- **Reler na hora (01/12/2026):** quando o site confere a página de um produto e acha preço/tamanhos diferentes do que tinha
  (base ou guardado), `window.__lbReler(u)` (no `1721435`) avisa o robô: `?arquivo=reler&u=/caminho` (1 aviso por produto
  por visita). No robô "Vitrine LojaBit" (Apps Script, versão 9 da implantação): `registrarReler` põe o caminho numa fila
  (Propriedades `FLR:...`, até 60; o mesmo caminho 1 vez a cada 15 min), `relerFila` (rotina a cada 10 min, criada por
  `instalarReler`) relê esses produtos e refaz a base no máximo 1 vez a cada 30 min. Na rodada normal de 2 h, produto cujo
  preço na listagem mudou desde a última leitura (`flSig`/`flMudou`) é relido primeiro.
- Testes: `python3 ferramentas/testes/teste_validade.py` planta dados velhos com preço errado
  (40 min e 3 h) e confere que o site troca/descarta — computador, celular, carrossel e busca.

## Antes de publicar (regra desde 29/11/2026)

Para bug de estado (hover, foco, menu aberto, página rolada) não chegar mais ao site:

1. **Componente injetado é blindado.** Todo elemento que um código põe dentro do tema (menu, cabeçalho, barra do
   celular) usa classes próprias e desliga no próprio CSS tudo o que o tema dá aos vizinhos: `::before`/`::after`
   herdados (`content:none`), fundo/borda do `li`, cor e sublinhado do link em `:hover`, `:focus`, `:active` e `.open`,
   e define o seu `:focus-visible`. O tema muda; o componente não pode depender dele.
2. **Build estável.** O `build.py` guarda no manifesto a impressão digital da fonte de cada arquivo; arquivo cuja fonte
   não mudou fica idêntico (antes, outra versão do terser mudava cab/rel/rex à toa e era preciso voltá-los na mão).
3. **Dois testes, os dois sem alerta:**
   - `python3 ferramentas/testa.py` — a página parada, A (no ar) × B (dist/ local).
   - `python3 ferramentas/testa_estados.py` — mexe na página: computador (1440/1280/1024/980: repouso, mouse em cima,
     mouse nos vizinhos, foco pelo teclado, página rolada) e celular/tablet (360/390/768/900: menu ☰ aberto, toque
     segurado, folha Categorias, cabeçalho rolado), em home, categoria e produto. Acusa pseudo-elemento intruso, cor que
     mudou, componente coberto, menu que estoura a tela, componente que sumiu e erro de JavaScript, e grava uma folha
     de provas (PNG) para olhar de relance. Componente novo injetado no tema = uma linha nova em `COMPONENTES`.
4. **Depois de colar o carregador**, conferir o site no ar: `python3 ferramentas/testa_estados.py --no-ar --rapido`.

## Concierge e melhorias (v2) — NO AR PARA TODOS desde 06/12/2026 (noite)

Começou como modo de teste (`?lbv2=1`) com a "Vitrine" (visual novo). O Nevander não quis a cara nova: a Vitrine ficou
guardada em `v2/vitrine.src.css`, fora do ar, e o v2 hoje só **acrescenta** concierge, kits e melhorias no visual de sempre.
Em 06/12 à noite ("colocar tudo online") o interruptor passou a ligar para **todos os clientes**. Um aparelho desliga com
`www.lojabit.com/?lbv2=0` e religa com `?lbv2=1` (o `?lbv2=1` também deixa o aparelho "de teste": recarrega sozinho quando sai
versão nova; o cliente comum pega a versão nova na página seguinte, sem recarregar).

O que entra: concierge (bloco na home, "Me explica este perfume", sacola, "na mesma pegada" no esgotado, foto do frasco, voz),
"parecidos" na busca, **vitrine de kits na home** (`#lbkh`, cartões por tema com os frascos em leque) e **"Este perfume está no
kit X"** na página do perfume (`#lbkp`, logo depois do comprar). Links diretos: `#concierge` e `#kit/<tema>/<F|M|U|C>`
(ex.: `www.lojabit.com/#kit/vendidos/U`, usado no e-mail semanal). Desde 07/12/2026: contador de uso (`window.__lbUso`,
manda só contagens ao sair da página para o intermediário do concierge, aba "uso" da planilha das perguntas), busca anotada
só na 1ª página de resultados e atalho no concierge: nome de perfume ou de marca responde na hora, sem IA. Os kits saem de `concierge/kits.json` (robô, com estoque;
`mini` = marca, nome e foto, sem preço: o preço é conferido na hora, ao abrir o kit).

- Fonte: `v2/v2.src.css` e `v2/v2.src.js`. No CSS, `@@` vira `html.lbv2:not(#z)` e toda declaração ganha `!important`
  no build (`v2/build.py`), para vencer os estilos do site sem repetir seletor comprido.
- `src/1799013.html` (grupo `cab`) é o interruptor: põe a classe `lbv2` no `<html>` e carrega `v2/v2.css` e depois `v2/v2.js`
  do jsDelivr no commit de `v2/v.json` (raw.githubusercontent, ~5 min de cache). O commit fica guardado no aparelho
  (`lbv2c` + hora em `lbv2t`): com menos de 6 h usa direto e confere o v.json depois; sem nada ou mais velho, lê o v.json
  antes (até 3 s) e, se falhar, usa o guardado ou o `FIXO` do arquivo. Não esconde a página enquanto carrega.
- Para publicar uma mudança da Vitrine: `python3 v2/publicar.py "o que mudou"` — monta, faz commit, aponta `v2/v.json`
  e dá push. **Não precisa mexer no painel.**
- O `dist/cab.js` só muda se o interruptor mudar; aí vale o fluxo normal (build, `ferramentas/testa.py`, commit, push,
  `ferramentas/carregador.py`, colar `painel/cabecalho.html` no código 1720982).

## Concierge de perfumes (06/12/2026; no ar para todos desde a noite de 06/12)

Consultor dentro do site: indica perfumes entre todos os que estão à venda e explica
o porquê (notas, ocasião, borrifadas, tamanho). Não usa IA ao vivo nem servidor; roda no aparelho do cliente.

- `v2/concierge.src.js` → conversa, raciocínio e dicionários (gera `v2/concierge.js`, carregado só quando o cliente abre).
- Entradas em `v2/v2.src.js`: bloco na página inicial, botão "Me explica este perfume" no produto e `#concierge`.
- Base: `python3 ferramentas/concierge_baixar.py RAW_DIR` (API, token lido de arquivo) e depois
  `python3 ferramentas/concierge.py RAW_DIR` → `concierge/base.json` + `concierge/p/<id>.json` (só informação pública do site).
- Palavras que ele nunca usa: réplica, contratipo, inspirado, clone (filtradas na montagem da base).
- Publicar: `python3 v2/publicar.py "o que mudou"` (leva junto `concierge/`).
- Estoque em dia, em duas camadas: (1) a tarefa agendada dos carrosséis roda também `python3 ferramentas/concierge.py atualizar`
  (sem token: listagem + feed + página do perfume para os novos e releitura aos poucos) e publica com
  `python3 v2/publicar.py --dados "..."`; (2) o site confere tamanhos e preço na página do perfume antes de mostrar cada
  indicação ("Estoque e preço conferidos agora").
- `concierge/saber.json` e `concierge/categorias.json` são do robô (o site não carrega). Família nova no painel: rodar o modo
  `api` uma vez (`concierge_baixar.py RAW` + `concierge.py api RAW`).
- Pendente: IA ao vivo para perguntas livres (2ª etapa).

## Relógios, cremes e body splash no concierge e na busca (16/12/2026)

Pedido do Nevander: "o concierge e a busca do site não estão incluindo os relógios, os hidratantes e os body splashes. Vamos
fazer todo o trabalho que foi feito nos perfumes para esses produtos também... com todos os detalhes possíveis, chique demais".

- **Dados** (`ferramentas/concierge_outros.py`, chamado pelo `concierge.py atualizar`, 5x ao dia, sem token):
  - `concierge/outros.json`: cartões de todos os relógios, cremes, body splash e skincare à venda, agora com a ficha dos
    relógios em números (espessura, ponta a ponta, reserva, batidas, peso, material, funções, cor, vídeo), o "lembra" do
    body splash e `tg`, as palavras que a pessoa usaria sem saber o nome (mergulho, safira, 40mm, doce, baunilha...).
  - `concierge/o/<id>.json`: a ficha completa de cada um (o concierge baixa só ao abrir "Me explica"): tudo o que a página
    escreveu, por assunto (sensação, notas, como usar, ficha técnica, design, dossiê, feito para quê, a marca em N momentos,
    você sabia, para quem, perguntas frequentes) + o perfume famoso que ele lembra. Frases com réplica/contratipo/inspirado
    ficam de fora. Produto que sai de venda perde a ficha na rodada seguinte.
  - `concierge/busca_outros.json` (~24 KB): endereço → [palavras que valem sempre, palavras que só valem com o tipo na busca].
  - O skincare Medicube (nome começando pela marca) passou a entrar.
- **Concierge** (`v2/concierge.src.js`): "Relógios" e "Cremes e body splash" na entrada; nome digitado responde na hora
  ("seiko", "prx", "body splash yara", "creme do yara"); pedido livre ("relógio de mergulho até 3 mil", "body splash doce",
  "creme de baunilha para ela"); ficha "Me explica" (relógio: em números com o que cada número quer dizer, no seu pulso com a
  medida do site `lbPulso`, ver em vídeo, destaques, design, dossiê, onde usar, a marca em N momentos, ficha completa, com a
  mesma proposta + comparar; creme/body splash: o cheiro, as notas e o papel de cada uma, o estilo, como usar e o truque das
  camadas, monte o conjunto com o perfume da mesma fragrância, na mesma pegada do famoso, a casa, ficha e perguntas);
  relógios lado a lado; no presente, "Ou um relógio de presente" e "Completar com creme ou body splash".
  `IA_OUT` (no topo do arquivo; `window.__lbConIAo` força) liga a IA ao vivo para perguntas abertas sobre esses produtos
  quando o intermediário conhece `concierge/outros.json` (ver `ferramentas/concierge_ia/LEIA.md`).
- **Página do produto** (`v2/v2.src.js`, `conciergeProduto`): "Me explica este relógio / creme / body splash / cuidado".
- **Busca** (`src/1717260.html`, v1.8): lê `busca_outros.json` (commit do concierge, `lbv2c`; guardado 6 h em `lbBuscaTg`);
  "relógio de mergulho", "safira", "relógio 40mm", "body splash doce", "creme de baunilha" acham o produto certo; as palavras
  de contexto ("noite", "azul", "couro", "doce") só contam com "relógio", "creme", "body splash"... na busca, para não puxar
  relógio ou creme no lugar de perfume. Relógio famoso que a loja não vende ("rolex submariner", "royal oak", "speedmaster")
  mostra os da loja com a mesma proposta (também no alto da página de resultados); só a marca ("rolex", "relógio cartier")
  mostra os relógios da loja. Nomes que também são de perfume (explorer, tank, black bay...) só contam com "relógio" ou a
  marca. Erros novos: body spash, bodysplash, idratante, relojo, seico, tisso, citisen, isabele la bele...
  Testes (`claude/site/busca-teste/` no projeto, com `LB_TAGS=concierge/busca_outros.json`): 0 produtos piores, 337 erros de
  digitação acham o produto, busca por preço sem falhas.

## Descrição dos perfumes: guias, resumo e vídeo; links antigos; vigia diário (09/12/2026)

Pedidos do Nevander (as 10 melhorias depois do vídeo "uma página por dúvida"):

- **Guias de dúvida na página do perfume** — `ferramentas/guias_produtos.py`: seção "Dúvidas de quem compra o <perfume>"
  com 3 links para as guias, escolhidas pelo perfil do perfume. Gravada nos 662 perfumes; os novos entram pelo item 12
  do verificador (tarefa diária do dossiê). Registro: `ferramentas/guias_produtos_feitos.json`.
- **"Em resumo" no alto da descrição** — `ferramentas/resumo_produtos.py`: o que é, apelido, parece com, fixação e
  projeção, quando usar e tamanhos, tirados da própria descrição (nada inventado, sem preço). Fica antes da 1ª seção
  (`<h3>`), nunca colado no "Estilo olfativo": o `concierge.py` lê a abertura até o 1º `<h3>` e o `carrossel_novos.py`
  lê o "Estilo olfativo" no texto corrido. Novos: item 13 do verificador. Registro: `resumo_produtos_feitos.json`.
- **Vídeo do canal na descrição e nas guias** — `ferramentas/videos_produtos.py` + `videos_produtos.json` (lista feita
  à mão: só vídeos de 1 perfume, sem clone/dupe/preço no título; legenda nossa). Na página vai só a capa pequena
  (hqdefault, ~13 KB, `loading=lazy`); o código **1799015** (rod.js) põe o play, toca o vídeo ali mesmo no toque
  (youtube-nocookie) e manda o VideoObject para o Google. 4 guias também têm vídeo (veja `ferramentas/guias/LEIA.md`).
- **Links antigos** — `src/1717255.html`, mapa `N`: 52 endereços que o Google ainda mostrava e davam "Página não
  encontrada" (Search Console, 3 meses) levam ao parecido, à marca ou à categoria; só redireciona se a página continuar
  não encontrada (produto que voltar aparece normal).
- **Vigia diário** — `ferramentas/vigia.py` (tarefa "Vigia diário do site LOJABIT", 03:41): abre devagar, de fora do
  site, todas as páginas do sitemap, os links internos das descrições, as fotos principais e os arquivos do jsDelivr;
  guarda o estado em `ferramentas/vigia/` e só avisa o que é novo. Não pesa para o cliente (nada é acrescentado ao site).
  Texto velho a procurar: lista `VELHOS` no começo do arquivo.
- **Links que voltam** (`ferramentas/links_voltam.py`, 26/12/2026): `ferramentas/links/retirados.json` guarda cada trecho que perdeu o
  link porque o perfume saiu do ar (como está e como volta). Sem opção só mostra; `--gravar` devolve os trechos dos perfumes que
  voltaram à venda (precisa do token em `~/.lb/li_token`). Trecho mexido depois não é tocado, só avisado. Roda na tarefa diária do dossiê (passo 3B), se o Nevander colar o trecho.
- **Produto esgotado fica no ar** (`ferramentas/esgotados.py`, 26/12/2026): quando um produto à venda é desativado no painel, a
  `--rodada --gravar` da noite põe a página de volta como "Indisponível" (estoque gerenciado = 0, sem categorias: some da home, dos
  menus e filtros, mas segue no Google e na busca por nome), com o bloco "esgotou: o que levar no lugar" no alto da descrição (parecidos
  diretos primeiro, depois mesmo estilo, só o que está à venda). Quando volta a ter estoque, desfaz tudo e o produto fica igual a
  antes. Estado em `ferramentas/esgotados.json` (`nao_mexer`: ids que devem ficar fora do ar mesmo). `esgotados_fila.json`: os
  desativados antigos que valem voltar assim, na ordem do Google (`--trazer N` põe no ar os que já estão no padrão; `--fila N` lista os
  que ainda precisam de texto). Só entra quem está no padrão atual (Em resumo +
  Estilo olfativo + Perguntas frequentes). Nunca exclui produto. Na página, a barra do celular (src/1717533) mostra "Esgotou por
  enquanto / Ver" e o bloco "Na mesma pegada" (v2/concierge) começa pelos indicados na descrição.
  `--reindicar` escolhe de novo os parecidos de todos (perfumes citados no "Com que perfume parece" têm prioridade).
- **Página antiga refeita** (`ferramentas/refazer.py` para perfumes, `ferramentas/refazer_outros.py` para relógios, cremes e body
  splash, 26/12/2026): o texto fica num arquivo curto em `ferramentas/textos/` (um bloco por produto) e a ferramenta monta a página
  completa no padrão, com nome, SEO, dúvidas com as guias e dossiê da casa e do perfumista. `--conferir`, `--mostrar ID`, `--gravar`.
  `--religar --gravar` renova os links do parágrafo "Com que perfume parece" (à venda, esgotados com página e "parecidos com").
  `--completar ID` só acrescenta "Em resumo", dúvidas e dossiê numa página que já tem o corpo no padrão. Sem história pesquisada, o
  dossiê entra como `so_casa`; `perfumes_dossie.py --sem-historia N` lista essas páginas para a rotina da noite completar com fonte.
  Cópia do produto antigo em `~/backup-refazer/` (some com a sessão; a cópia que fica está no PC, em Projetos Claude/notas).

## Arquivos para IAs (llms.txt, agents.md) — 09/12/2026

`ferramentas/ia_arquivos.py` gera o `llms.txt`, o `llms-full.txt`, o `agents.md`, as listas de preços e o catálogo de
cada marca a partir dos dados do concierge e dos relógios. O GitHub Actions (`.github/workflows/ia.yml`) roda a cada
atualização desses dados e publica tudo no ramo `ia`. Texto fixo da loja e passo a passo do domínio `ia.lojabit.com`:
`ferramentas/ia/LEIA.md`.
