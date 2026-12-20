# Concierge com IA — o intermediário (Google Apps Script)

O concierge do site conversa com a IA por meio deste script, que fica no Google do Nevander (Apps Script).

**Conta: suedgrisoni@gmail.com** (tudo da LOJABIT fica nela; nada na nevanderg@gmail.com).
- Projeto: "Concierge LOJABIT (IA)" — https://script.google.com/u/1/home/projects/1T7FeNAHwNhAkZQuuNevs0rJmFyswNG0VUF1EPMX6gXYvn7TZyADcdrzt/edit
- Implantação do App da Web (o endereço não muda; versão 14 em 06/12/2026): https://script.google.com/macros/s/AKfycbyadrUq7cZc4qD_aqr1KIREPKLbpihRR_V7DqlmkDlmMeTTEiLEJUpfG8Ds_kRFqxRKjQ/exec
- Planilha das perguntas: https://docs.google.com/spreadsheets/d/1KZVsC7kXj5tck0WWEvTat0RRwNcGJT4DhB74HScy91o
A chave da IA fica só nas Propriedades do script; nunca no site nem neste repositório.

## Como ele pensa (desde a versão 4, 06/12/2026)
1. **Triagem** (Claude Haiku 5.5, rápido e barato): lê o CATÁLOGO INTEIRO (todos os perfumes ativos, com acordes, notas,
   fixação, projeção, ocasiões, preço "a partir de" e os perfumes famosos que cada um lembra) e escolhe até 12 candidatos
   pelo sentido do pedido. Também anota em 1 ou 2 frases o que o cliente quer de fato.
2. **Consultor** (Claude Sonnet 5.5): recebe as FICHAS completas dos 6 melhores (o que a loja escreveu + pirâmide + como evolui +
   tamanhos e preços + **o que quem usa diz**: prós, contras, "lembra" com % de quem concorda, estações, avaliação) e pode pedir
   mais fichas sozinho (ferramenta `fichas`). Responde com texto, perfumes, rótulo de cada um ("Mais parecido", "Para o dia"...),
   sugestões de próxima pergunta e um **perfil** do gosto do cliente, que o site devolve na pergunta seguinte.
3. Perfume famoso citado que a loja não tem ("uso Bianco Latte", "Baccarat Rouge"): o código acha, na base de semelhança,
   os perfumes da loja que a comunidade compara com ele e entrega as fichas deles ao consultor.

**Base de conhecimento (privada):** planilha "Concierge LOJABIT - conhecimento dos perfumes (privado)" no Drive da conta
suedgrisoni (id na propriedade `CONHECIMENTO_ID`; padrão no código). Feita com `ferramentas/concierge_conhecimento.py` a partir
das bases que a loja já puxou (ScentRev, Fragella e base compilada, na pasta Projetos Claude do PC). Os dados de terceiros
NÃO vão para o GitHub. Para atualizar: rodar o script e subir o CSV como planilha nova (ou substituir o conteúdo) e trocar o id.

**A base se atualiza sozinha (desde 06/12/2026):**
- Robô diário no próprio Apps Script (`atualizarConhecimento`, gatilho das 6h criado por `instalarRobo`): perfume à venda que
  ainda não está na planilha é buscado na Fragella (`FRAGELLA_KEY` nas Propriedades, colada pelo Nevander), o Claude Haiku confere
  se é MESMO aquele perfume (flanker, concentração, gênero) e a linha entra na planilha. Não achou: `{"sem_dados": data}` e tenta
  de novo em 30 dias. Relatório de cada rodada na aba "robô" da planilha. Até 20 perfumes por dia (`ROBO_POR_DIA`).
  O robô também junta a aba **"entrada"** (o que a tarefa semanal gravou) e escreve a aba **"falta_scentrev"** (perfumes à venda
  sem "lembra", não tentados nos últimos 60 dias, até 60), que é a fila da tarefa semanal.
- Tarefa semanal do Claude ("Concierge: parecidos da ScentRev (semanal)", quintas 15h37): no Chrome do Nevander (Playground da
  ScentRev logado), lê "falta_scentrev", cola `ferramentas/concierge_scentrev.js` na aba do Playground (que precisa ficar visível),
  busca, casa pelas regras de flanker, puxa os perfis e grava as linhas na aba "entrada". Uma conta só, até 290 consultas por dia,
  uma por vez com pausa; nunca faz login nem cria conta. Quem não foi achado ganha `sr_tentado` e volta em 60 dias.
- Por que isso existe: os perfumes novos dependiam da tarefa "Dossiê diário dos perfumes novos", pausada em 24/11/2026 a pedido do
  Nevander (limite de uso do Claude). Em 06/12 havia 103 perfumes ativos sem dados.

**Regras de venda pedidas pelo Nevander (06/12/2026, versão 9):**
- Frasco lacrado primeiro: a triagem vê no catálogo "F" (tem frasco, preço do frasco) ou "D" (só decant) e o consultor sugere
  o ml do frasco. Decant só quando o cliente quer provar, pede decant/kit, o valor não alcança o frasco ou recusa o frasco;
  na primeira vez explica o que é decant com o texto da loja. No site (v2/concierge.src.js) os cartões mostram só os
  tamanhos de frasco, com "Prefere provar antes? Ver decants"; ao escolher um decant a foto vira a do decant do anúncio.
- Só o lado bom: os contras não vão para a ficha; avaliação só quando é boa (`positivos()`); comparações pelo ponto forte.
- A ficha usa também o compilado da loja (resumo, ano, perfumista, origem da marca, público, fixação com horas, projeção,
  frio/calor, popularidade, nota), gravado na planilha por `concierge_conhecimento.py ... --campos resumo,ano,...`
  (passa pela aba "entrada"). Termos em inglês das bases viram português na hora (`pt()`).

Custo médio: ~US$ 0,03 por pergunta (triagem ~US$ 0,005 + consultor ~US$ 0,025); tempo ~10 a 12 s. A planilha das perguntas
mostra o custo e o tempo de cada etapa (coluna "Etapas").

## O que ele faz em cada pergunta
1. Tira dados pessoais da pergunta (CPF, CNPJ, e-mail, telefone, cartão, CEP).
2. Triagem + fichas (acima), sempre só com perfumes à venda (catálogo `concierge/base.json`, o mesmo do site).
3. Chama a IA (Claude; Gemini só se não houver chave do Claude) com regras fixas: só esses perfumes, explicar o porquê,
   borrifadas e tamanhos da casa, sem preço exato, sem "réplica/contratipo/inspirado", sem pedir dados pessoais.
4. Confere a resposta: só ids da lista, tamanho válido, palavras proibidas trocadas, texto curto.
5. Grava a pergunta sem identificação na planilha "Concierge LOJABIT - perguntas dos clientes (sem identificação)".

Preço e estoque: quem mostra é o site, conferindo na página do perfume na hora. Sacola: só com o toque do cliente.

## Custos e travas
- `ORCAMENTO_DIA_USD` (padrão 3): passou de 80% no dia, troca para o `MODELO_RESERVA` (Haiku); passou de 100%, a IA para
  até o dia seguinte e o site segue só com as regras da casa.
- `LIMITE_SESSAO` (padrão 25): perguntas por visitante a cada 6 horas.
- `LIGADO=0` desliga a IA na hora, sem mexer no site.
- Créditos do plano Max (US$ 100 por mês na API do Claude): quando acabam, a API para; nada é cobrado no plano.

## Instalar / atualizar
1. script.google.com → projeto "Concierge LOJABIT (IA)" → colar `Code.gs`.
2. Executar `setup` uma vez (cria a planilha e pede as permissões).
3. Configurações do projeto → Propriedades do script → `CLAUDE_KEY` = chave do Console (quem cola é o Nevander).
4. Implantar → Nova implantação → App da Web · Executar como: eu · Quem pode acessar: qualquer pessoa.
   Para atualizar o código: Implantar → Gerenciar implantações → editar → Nova versão (o endereço não muda).
5. O endereço `/exec` vai em `v2/concierge.src.js` (variável `IA`) → `python3 v2/publicar.py "..."`.
6. Teste: executar `testar` no editor, ou `curl -L -d '{"q":"doce para a noite"}' <endereço>`.

## Melhorias de 06/12/2026 (versões 11 a 14 do intermediário; site em v2/, modo de teste ?lbv2=1)
Pedidas pelo Nevander, todas pensadas para o celular e sem mudar a cara do site:
1. **"Eu uso o X" na busca** (`?parecido=` no intermediário, sem IA): quem digita um perfume famoso vê os da loja que lembram ele,
   frasco lacrado primeiro, na lista da busca e na página de resultados.
2. **Na mesma pegada** (v2/concierge.src.js, `pegada()`): perfume que esgota na hora (ou cujo frasco esgota) é trocado por outro à
   venda com os mesmos acordes e notas, mesmo público e valor parecido. Na página de um perfume esgotado entram 3 "na mesma pegada"
   com "Adicionar à sacola", acima do "avise-me".
3. **Comparador lado a lado**: doçura, frescor, amadeirado, fixação, projeção, quando usar e o fundo (só o lado bom).
4. **Concierge na sacola**: presente da casa (decant de 3 ml grátis com o frasco, pedido pelo WhatsApp), decants que faltam para a
   faixa de desconto na mesma pegada do que está na sacola, ou um frasco para a outra hora do dia.
5. **Memória entre visitas** (só no aparelho, `localStorage` "lbcon_mem", 90 dias, sem dados pessoais): último pedido, o que levou
   ou quis entender, perfil da IA e o que chegou depois; "Continuar de onde parei" e "Esquecer minhas preferências".
6. **Completar minha coleção** (modo `colecao` no intermediário, v12): a pessoa diz o que já tem; a IA mostra o que falta e indica
   os frascos que preenchem.
7. **Quiz por imagens**: os estilos e as ocasiões viraram figuras desenhadas (SVG próprio).
8. **Presente de Natal** (15/11 a 24/12; v13 escreve a mensagem do cartão): indica, confere pelo CEP se chega antes do Natal (o
   mesmo `/carrinho/frete` do site; o CEP não vai para a IA nem fica guardado) e escreve a mensagem do cartão (copiar ou pedir no
   WhatsApp; a loja faz o cartão quando o cliente pede).
9. **Relatório semanal do que os clientes pedem** (v14): `relatorioSemanal` toda segunda por volta das 7h (gatilho criado por
   `instalarRelatorio`), na aba "relatório semanal" da planilha das perguntas (a mais nova em cima): números, perfumes mais
   indicados, buscas sem resultado, famosos procurados e um resumo com 3 ações (Claude Haiku, ~US$ 0,01). As buscas feitas na
   página de resultados entram na aba "buscas" (`?parecido=...&log=1&n=`; trava de 400 por hora). Os gatilhos rodam o código
   salvo no editor; o App da Web roda a versão implantada.

## Melhorias de 06/12/2026 (tarde: versão 15; pedidos do Nevander das 16h09)
1. **Direto para a sacola e a finalização** ("quanto menos msgs no meu WhatsApp melhor"): barra da sacola no concierge (itens, total
   já com o desconto dos decants, quanto falta para a próxima faixa ou para o frete grátis e "Finalizar compra", que abre direto
   `/checkout`; lê `/carrinho/minicart` com o cabeçalho X-Requested-With). Os botões "Adicionar" viram "Na sacola · finalizar
   compra". O cartão de presente e o decant de 3 ml grátis saíram do WhatsApp: o cliente copia o texto e cola no campo
   "Gostaria de enviar alguma observação?" da finalização (o código do site não roda na finalização da Loja Integrada).
2. **Perguntar por voz** (grátis, reconhecimento de voz do próprio navegador; `window.__lbMic` em v2/v2.src.js): microfone no
   campo da home e da janela do concierge; some onde o navegador não tem.
3. **Kits prontos e kit de descoberta**: `ferramentas/concierge_kits.py` (chamado pelo `concierge.py atualizar`, 5x ao dia) grava
   `concierge/kits.json`: 8 temas (doce, cítrico, amadeirado, um pouco de tudo, ela/ele de noite, ela/ele de dia; os 4 primeiros
   para ela, para ele e "tanto faz") em decants (3, com os 3%) e em frascos (2 lacrados do mesmo mundo), com reservas. Fica
   estável: só troca o que esgotou. O site confere o estoque na hora e troca pelo reserva. "Colocar o kit na sacola e finalizar"
   põe tudo de uma vez. O kit de descoberta usa os 3 primeiros da indicação da pessoa, em decant.
4. **Páginas "Perfumes parecidos com X" automáticas** (v15): `paginasParecidos()` roda toda segunda logo depois do relatório
   (gatilho `relatorioEPaginas`, criado por `instalarRelatorio`) e monta a fila na aba "páginas parecidos" (famoso, vezes
   procurado nas buscas e no concierge nas últimas 8 semanas, ids da loja; só os que ainda não têm página e têm 4 ou mais
   perfumes à venda). A tarefa diária do dossiê escreve o texto e cria a página com `ferramentas/parecidos_paginas.py`.
5. **Custo certo**: leitura do cache do Sonnet/Opus 5.5 conta 5% (era 10%); a triagem avisa e conta 5x se o catálogo passar de
   100 mil tokens (preço do Haiku 5.5 acima disso).

## 06/12/2026 (noite: versão 16)
1. **Foto do frasco**: câmera no campo do concierge (home e janela) e na busca do celular. O site reduz a foto no aparelho
   (até 1024 px) e manda para `leFoto` (doPost com `foto`); o Haiku 5.5 lê marca e nome (se não tiver certeza, o Sonnet 5.5
   tenta uma vez). A foto não é guardada: na planilha fica só "[foto] marca nome". Volta: o lido, os perfumes da loja com
   esse nome e os parecidos à venda. ~US$ 0,001 por foto (US$ 0,006 quando precisa do Sonnet). `MODELO_FOTO` troca o modelo.
2. **Teste Sonnet x Haiku** (`testeModelos`, aba "teste modelos"): as mesmas 20 perguntas com a mesma triagem, lado a lado.
3. **Kits**: 25 temas (65 kits) em `ferramentas/concierge_kits.py`: por estilo, por momento e para descobrir (mais vendidos
   pela ordem "mais vendidos" da loja, mais exóticos, uma de cada família com 6 decants, árabes que lembram grifes com
   "Lembra o X", nicho para começar, clássicos importados, chegaram agora, kit casal). Tudo refeito 5x ao dia pelo robô.


## 07/12/2026 (noite: versões 18 e 19)

Pedido do Nevander ("sim, vamos fazer") depois de ver o desempenho do primeiro dia no ar:

- **Busca só pela marca não puxa "parecidos"** (`marcasPalavras`): "lattafa" casava com o famoso "Ramz Lattafa Silver"
  só porque o nome dele tem "Lattafa", e o relatório de segunda leu isso como "procurado sem resultado". Agora palavra de
  marca (da loja ou dos famosos) sozinha não identifica um famoso; o cache dos parecidos virou `par2_`. O relatório (v19)
  também ignora as linhas antigas de busca só da marca, e o texto para o Haiku deixa claro que "famosos procurados" NÃO é
  falta de produto. As linhas erradas do relatório de 07/12 foram corrigidas à mão na planilha.
- **Contador de uso** (`registraUso`, aba **uso** da planilha das perguntas): o site manda, ao sair de cada página, só
  contagens (`{"uso":{"kh_vista":1,"kh_toque:vendidos":1}}`, por sendBeacon). Soma por dia nas Propriedades do script
  (`uso_AAAA-MM-DD`, guarda 120 dias) e reescreve a aba "uso" no máximo a cada 30 min (ou rode `usoPlanilha` no editor).
  Colunas: vitrine de kits vista/tocada, aviso de kit visto/tocado, concierge da home visto, concierge aberto, perguntas à
  IA, respostas na hora (sem IA), fichas abertas, itens e kits inteiros na sacola, ida à finalização, parecidos vistos e
  tocados na busca, "na mesma pegada", "Me explica", concierge na sacola, fotos e voz; "Detalhes" diz quais kits e de onde
  o concierge foi aberto. O relatório de segunda ganhou a linha "Uso na semana". Os números de 07/12 (a partir de 20h20)
  são quase todos dos testes do Claude.
- No site (v2): a busca só é anotada na 1ª página de resultados (página 2, 3... não é busca nova) e o concierge responde
  NA HORA, sem IA, quando a pessoa digita só o nome de um perfume ou de uma marca (`atalhoNome`).

## 16/12/2026 (versão 22 da implantação; código "v20" no cabeçalho do Code.gs)

Pedido do Nevander: o concierge e a busca também com relógios, cremes, body splash e skincare, "com todos os detalhes possíveis".

- `catalogo()` lê também `concierge/outros.json` do mesmo commit (`outrosLe`, em partes no cache como o catálogo) em `b.out`/`b.opor`.
  Se não responder, os perfumes seguem normais.
- Triagem: o catálogo ganha a seção "OUTROS PRODUTOS À VENDA" (uma linha curta por item, `linhaO`; ~12 mil caracteres, para o total
  ficar abaixo dos 100 mil tokens do Haiku) e a regra de não misturar perfume com relógio, a não ser em presente completo ou conjunto.
- Consultor: `fichaOutro` monta a ficha a partir de `concierge/o/<id>.json` (o que a página escreveu: números, design, dossiê,
  feito para quê, a marca, notas, como usar, perfume da mesma fragrância, o famoso que ele lembra, perguntas). A ferramenta
  `fichas` serve os dois tipos. Novas regras no SISTEMA (relógio: movimento, tamanho, água, safira, onde usar, sem borrifadas e
  sem inventar garantia ou medida; creme/body: camadas e conjunto; skincare: sem promessa médica). `ml` = 0 para esses itens.
- `confere()` aceita os ids desses produtos. O site (v2/concierge.src.js, `IA_OUT`) manda os citados pelo nome em `c`, os da tela
  em `v` e o aberto em `f`, e mostra os cartões deles na resposta.
- Testado no ar: "qual relógio de mergulho você indica para usar com terno também?" → Invicta Pro Diver, Technos Skydiver, Orient
  Mako; "qual body splash dura mais e é doce para usar no verão?" → Yara Tous, Eclaire, Yara; perguntas de perfume seguem iguais.


## 20/12/2026 — o MORDOMO (versões 23 a 29 da implantação)
Pedido do Nevander: em pedidos abertos ("perfume fresco masculino") o concierge responde como um mordomo experiente:
**3 perfumes de caminhos diferentes**, entre os mais famosos e desejados do mundo, só com **frasco lacrado** à venda, cada um com
*por que ele*, *a sensação*, *a imagem que passa* e *quando brilha*, mais um *conselho do concierge* no fim.
- **FAMA** (`fama()`): 0 a 100 pela base de conhecimento (popularidade, nº de avaliações, nota; Fragella quando falta). Vai no
  catálogo da triagem (coluna ★1 a ★5) e na ficha ("ícone mundial", "muito famoso"...). Recalcula sozinha.
- **Ícones garantidos** (`icones()`): em pedido aberto, até 3 perfumes de grife/nicho ★4-5 com frasco, do mesmo estilo e gênero
  dos escolhidos pela triagem, entram nas fichas. Mistura ideal: ícones de grife + árabes famosos (só árabes se o cliente pedir).
- **Frasco**: `confere()` descarta, no modo mordomo, perfume sem frasco lacrado (salvo decant/kit/valor). Anúncio só de decant é
  trocado pelo "irmão" com frasco. Descartes vão para a coluna Erro da aba "perguntas".
- **Memória** (aba "respostas" da planilha das perguntas): primeira pergunta da conversa, chave = miolo da pergunta (`nucleo()`:
  sem palavras de enfeite, sinônimos juntos, em ordem) + escolhas dos botões. Vale 7 dias se todos os indicados seguem à venda
  (e com frasco). Se a IA falhar ou o limite do dia acabar, serve a última boa resposta. Para zerar tudo: Propriedade MEMO_VER.
- **323 perguntas prontas**: concierge/presets.json (gerado por ferramentas/concierge_presets.py). `aquecerPresets` roda a cada
  10 min (gatilho criado por `instalarPresets`), até 10 por rodada, orçamento próprio PRESET_USD_DIA (padrão US$ 8/dia). Status
  na Propriedade `pre_status`. O site sorteia 4 delas na abertura do concierge ("Perguntas que mais fazem").
