# As 12 páginas novas de dúvida (09/12/2026)
from base import a, g

P = []

# ---------------------------------------------------------------- CUIDADOS
P.append(dict(
    slug="guia-perfume-estragou", assunto="cuidados", tipo="depois",
    titulo="Perfume Estragou? 6 Sinais Para Saber e o Que Fazer",
    meta="Cheiro azedo, de álcool ou de verniz, cor turva e saída que sumiu: os 6 sinais de perfume estragado, como testar no papel e o que fazer.",
    resumo="Os 6 sinais de que um perfume estragou, por que isso acontece, como testar e o que fazer com o frasco.",
    curta="perfume estragado muda de cheiro. A saída fica azeda, metálica, com cheiro forte de álcool ou de verniz, e as notas frescas somem. Escurecer sozinho não é sinal de que estragou: se o cheiro continua igual ao de quando você comprou, pode usar.",
    corpo="""
<h2>Os 6 sinais de perfume estragado</h2>
<ol>
<li><strong>Saída azeda ou rançosa:</strong> os primeiros minutos lembram vinagre, fruta passada ou gordura velha.</li>
<li><strong>Álcool que não passa:</strong> todo perfume tem um toque de álcool na primeira borrifada, mas no estragado ele fica forte por muito tempo, às vezes com cheiro de removedor de esmalte.</li>
<li><strong>Notas frescas que sumiram:</strong> limão, bergamota e outras notas cítricas são as mais frágeis. Quando o perfume começa direto no fundo, sem aquele frescor do início, ele perdeu parte da fórmula.</li>
<li><strong>Cor turva ou com partículas:</strong> líquido opaco, com pontinhos ou depósito no fundo merece atenção. Só a cor mais escura, sem mudança no cheiro, normalmente não é problema: perfumes com baunilha, âmbar e alguns ingredientes naturais escurecem com o tempo.</li>
<li><strong>Cheiro metálico ou de plástico:</strong> aparece quando o perfume oxida por calor e ar.</li>
<li><strong>Irritação nova na pele:</strong> se um perfume que você sempre usou começar a arder ou deixar a pele vermelha, pare de usar.</li>
</ol>
<h2>Por que o perfume estraga</h2>
<p>Perfume é óleo aromático diluído em álcool, e três coisas aceleram a oxidação: <strong>calor</strong>, <strong>luz</strong> e <strong>ar</strong>. Um frasco no banheiro, no carro ou ao lado da janela envelhece muito mais rápido que um guardado no armário. Veja %s, lugar por lugar. O ar também pesa: quando sobra pouco líquido no frasco, ele divide espaço com mais ar e oxida mais rápido. Por isso a validade depois de aberto é menor que a do frasco fechado, como explicamos em %s.</p>
<h2>Como testar em 1 hora</h2>
<ol>
<li>Borrife num papel limpo, como papel sulfite ou toalha de papel, e não na pele.</li>
<li>Cheire na hora, depois de 10 minutos e depois de 1 hora.</li>
<li>Se só os primeiros minutos estão estranhos e o resto está bom, o perfume perdeu parte da saída, mas ainda dá para usar.</li>
<li>Se o cheiro está ruim do começo ao fim, ele estragou.</li>
</ol>
<p>Quer saber a idade do frasco? Pelo %s dá para descobrir a data de fabricação de muitas marcas.</p>
<h2>Estragou: e agora?</h2>
<p>Perfume estragado não volta ao normal: deixar o frasco aberto, sacudir ou guardar na geladeira não recupera a fórmula. Se a saída mudou e o resto continua bom, use normalmente, de preferência na roupa. Se o cheiro ficou desagradável do começo ao fim ou a pele reagiu, é hora de trocar.</p>
<h2>Como evitar</h2>
<ul>
<li>Guarde fechado, longe de luz e calor, de preferência na caixa.</li>
<li>Compre de loja com estoque que gira, e não frascos parados há anos.</li>
<li>Se você usa muitos perfumes em rodízio, prefira tamanhos que vai terminar: um %s ou um frasco de 30 ml acabam antes de envelhecer. Veja %s.</li>
</ul>
<p>Na @LOJABIT os perfumes são originais, de distribuidores oficiais e de importação própria, e ficam guardados na nossa loja física em Volta Redonda até o envio. Os decants são tirados desses mesmos frascos.</p>
""" % (g("guia-onde-guardar-perfume", "onde guardar perfume"),
       g("guia-validade-do-perfume", "quanto tempo dura um perfume fechado e aberto"),
       g("guia-codigo-de-lote-do-perfume", "código de lote"),
       a("/decants", "decant de 5 ou 10 ml"),
       g("guia-tamanho-de-perfume", "quanto dura cada tamanho")),
    faq_titulo="Perguntas frequentes sobre perfume estragado",
    faq=[
        ("Perfume que mudou de cor estragou?",
         "Não necessariamente. Perfumes com baunilha, âmbar e ingredientes naturais escurecem com o tempo sem perder o cheiro. O sinal de que estragou é a mudança no cheiro, principalmente na saída."),
        ("Perfume com cheiro forte de álcool estragou?",
         "Se o cheiro de álcool passa em poucos segundos, é normal. Se fica forte por muito tempo e vem com um fundo azedo ou de verniz, o perfume oxidou."),
        ("Perfume estragado faz mal?",
         "Na maioria das vezes ele só perde o cheiro bonito. Mas a fórmula oxidada pode irritar peles sensíveis: se arder, coçar ou deixar a pele vermelha, pare de usar."),
        ("Dá para recuperar um perfume estragado?",
         "Não. O que dá para fazer é usar o que ainda está bom, de preferência na roupa, e guardar os outros frascos longe de luz e calor para não acontecer de novo."),
    ]))

P.append(dict(
    slug="guia-onde-guardar-perfume", assunto="cuidados", tipo="depois",
    titulo="Onde Guardar Perfume: Banheiro, Carro, Geladeira ou Armário?",
    meta="O melhor lugar para guardar perfume é o armário, na caixa. Veja por que banheiro, carro e janela estragam o perfume e se a geladeira vale a pena.",
    resumo="Onde guardar perfume para ele durar mais: o que fazer e o que evitar, lugar por lugar.",
    curta="guarde no armário ou na gaveta do quarto, de preferência dentro da caixa, com a tampa fechada. Banheiro, carro e perto da janela são os piores lugares, porque calor, luz e umidade aceleram a perda do cheiro. Geladeira não é necessária.",
    corpo="""
<h2>Os 3 inimigos do perfume</h2>
<ul>
<li><strong>Luz:</strong> sol e luz forte quebram as moléculas do perfume. Frasco transparente na penteadeira ao lado da janela é o caso mais comum.</li>
<li><strong>Calor e mudança de temperatura:</strong> esquentar e esfriar todo dia envelhece a fórmula mais rápido que um lugar só um pouco mais quente, mas estável.</li>
<li><strong>Ar:</strong> tampa aberta e frasco quase vazio deixam o perfume em contato com mais oxigênio. Feche sempre depois de usar.</li>
</ul>
<h2>Lugar por lugar</h2>
<ul>
<li><strong>Armário ou gaveta do quarto:</strong> o melhor lugar. Escuro, sem vapor e com temperatura estável.</li>
<li><strong>Dentro da caixa:</strong> melhor ainda. A caixa bloqueia a luz e protege o frasco.</li>
<li><strong>Banheiro:</strong> o vapor do banho esquenta e umedece o ambiente várias vezes por dia. Leve o perfume para o banheiro só na hora de usar.</li>
<li><strong>Penteadeira ou estante perto da janela:</strong> o sol da tarde esquenta o vidro e o líquido. Se o frasco fica exposto, escolha a parede mais escura do quarto.</li>
<li><strong>Carro:</strong> nunca deixe. No verão brasileiro, o carro fechado passa fácil de 50 °C por dentro.</li>
<li><strong>Geladeira:</strong> não precisa. Tirar e colocar todos os dias cria o sobe e desce de temperatura que você quer evitar, e o frio deixa o perfume mais fechado na hora de usar.</li>
</ul>
<h2>Decants, bolsa e viagem</h2>
<p>O %s pede os mesmos cuidados: frasco fechado, em pé e longe do sol. Na bolsa, o ideal é uma nécessaire ou um bolso interno. Como ele tem pouco líquido e é aberto mais vezes, vale usar em alguns meses. Para viagens de avião, confira as regras de líquidos da companhia. O frasco pequeno costuma facilitar.</p>
<h2>O que não fazer</h2>
<ul>
<li>Sacudir o frasco antes de usar: não ajuda em nada e coloca mais ar no líquido.</li>
<li>Passar o perfume para frascos de plástico: o vidro protege melhor.</li>
<li>Deixar o frasco sem tampa, mesmo por algumas horas.</li>
</ul>
<h2>Como saber se o perfume já sofreu</h2>
<p>Saída azeda, cheiro de álcool que não passa e notas frescas que sumiram são os sinais mais claros. Veja %s e %s. Bem guardado, um perfume fechado dura anos.</p>
""" % (g("guia-decant-de-perfume", "decant"),
       g("guia-perfume-estragou", "os 6 sinais de perfume estragado"),
       g("guia-validade-do-perfume", "quanto tempo um perfume dura fechado e aberto")),
    faq_titulo="Perguntas frequentes sobre como guardar perfume",
    faq=[
        ("Pode guardar perfume na geladeira?",
         "Não precisa. Um armário escuro e fresco já protege o perfume. Tirar da geladeira todos os dias cria mudança de temperatura, que envelhece a fórmula."),
        ("Pode deixar perfume no carro?",
         "Não. O carro fechado esquenta muito no sol e o calor estraga o perfume rápido. Leve um decant na bolsa e não deixe no carro."),
        ("Precisa guardar o perfume na caixa?",
         "Não é obrigatório, mas ajuda: a caixa bloqueia a luz. Se o frasco fica exposto, deixe longe da janela e do sol."),
        ("Guardar perfume no banheiro estraga?",
         "Com o tempo, sim. O vapor do banho esquenta e umedece o ambiente várias vezes por dia. O melhor é guardar no quarto e levar ao banheiro só para usar."),
    ]))

P.append(dict(
    slug="guia-codigo-de-lote-do-perfume", assunto="comprar", tipo="medo",
    titulo="Código de Lote do Perfume: Onde Fica e Como Ver a Data de Fabricação",
    meta="Onde fica o código de lote na caixa e no frasco, o que não é lote, como descobrir a data de fabricação e por que caixa e frasco devem ter o mesmo código.",
    resumo="Onde encontrar o código de lote do perfume, como ler a data de fabricação e o que ele diz sobre originalidade.",
    curta="o código de lote é uma sequência curta de letras e números gravada ou carimbada no fundo da caixa e no fundo do frasco, ou na etiqueta. Ele identifica a fabricação e, em muitas marcas, mostra quando o perfume foi feito. O lote da caixa e o do frasco precisam ser iguais.",
    corpo="""
<h2>Onde fica o código de lote</h2>
<ul>
<li><strong>Na caixa:</strong> quase sempre embaixo ou na lateral. É carimbado, em relevo ou em jato de tinta, e aplicado depois da impressão da caixa. Por isso ele parece diferente do resto do texto.</li>
<li><strong>No frasco:</strong> no fundo do vidro ou na etiqueta da base, gravado ou impresso.</li>
</ul>
<h2>O que não é o lote</h2>
<ul>
<li><strong>Código de barras:</strong> a sequência de 13 números embaixo das barras identifica o produto, não a fabricação.</li>
<li><strong>Símbolo do pote aberto (24M, 36M):</strong> indica quantos meses o perfume dura depois de aberto. Veja %s.</li>
<li><strong>Referência do produto, volume e endereço do fabricante:</strong> são iguais em todos os frascos daquele perfume.</li>
</ul>
<h2>Como descobrir a data de fabricação</h2>
<p>Algumas caixas trazem a data impressa. Quando não trazem, sites como o CheckFresh leem o código de lote de muitas marcas, inclusive árabes como Lattafa e Rasasi: é só escolher a marca e digitar o lote. Nem toda marca é lida, e nesse caso o site avisa. A data de fabricação ajuda a entender a idade do frasco, mas um perfume com alguns anos, bem guardado, continua bom. O que estraga o perfume é o calor, a luz e o ar, como explicamos em %s.</p>
<h2>O lote prova que o perfume é original?</h2>
<p>Sozinho, não: falsificadores também imprimem códigos. Mas ele ajuda a eliminar muita coisa. São sinais de alerta:</p>
<ul>
<li>Lote da caixa diferente do lote do frasco.</li>
<li>Caixa sem lote, com o lote raspado ou com etiqueta colada por cima.</li>
<li>Lote impresso igual ao resto da caixa, como se fizesse parte da arte.</li>
</ul>
<p>Junte o lote aos outros sinais (preço, acabamento, loja com endereço e nota fiscal) que reunimos em %s e em %s.</p>
<h2>Lote e frasco em APC</h2>
<p>Em frasco usado vendido com caixa, a chamada APC, conferir o lote é ainda mais importante: é ele que mostra que caixa e frasco nasceram juntos. Veja %s.</p>
<h2>Na @LOJABIT</h2>
<p>Trabalhamos só com perfumes originais, de distribuidores oficiais e de importação própria. Quer ver o lote de um frasco antes de comprar? A pedido, mandamos foto ou vídeo do produto antes do envio.</p>
""" % (g("guia-validade-do-perfume", "perfume vence?"),
       g("guia-onde-guardar-perfume", "onde guardar perfume"),
       g("guia-perfume-importado-original", "como comprar perfume importado original"),
       g("guia-perfume-arabe-original", "como saber se o perfume árabe é original"),
       g("guia-perfume-apc", "o que é perfume APC")),
    faq_titulo="Perguntas frequentes sobre código de lote",
    faq=[
        ("Onde fica o lote do perfume?",
         "Embaixo ou na lateral da caixa, carimbado ou em relevo, e no fundo do frasco ou na etiqueta da base. É uma sequência curta de letras e números, diferente do código de barras."),
        ("Como saber a data de fabricação do perfume?",
         "Algumas caixas trazem a data impressa. Nas outras, sites como o CheckFresh leem o código de lote de muitas marcas e mostram o mês e o ano de fabricação."),
        ("Lote diferente na caixa e no frasco é falsificado?",
         "É um sinal de alerta forte. Pode ser só uma caixa trocada, mas peça explicação e nota fiscal ao vendedor antes de confiar."),
        ("Perfume árabe tem código de lote?",
         "Tem. As marcas árabes também trazem o código de lote na embalagem, e o de marcas como Lattafa e Rasasi é lido por sites de data de fabricação, como o CheckFresh."),
    ]))

# ---------------------------------------------------------------- COMPRAR
P.append(dict(
    slug="guia-perfume-apc", assunto="comprar", tipo="preço",
    titulo="Perfume APC: O Que É, É Original e Vale a Pena?",
    meta="APC é a apresentação completa: frasco original já usado em parte, com caixa e tampa, por menos que o lacrado. Veja como conferir e quando vale a pena.",
    resumo="O que significa APC em perfume, se é original, por que é mais barato e como conferir antes de comprar.",
    curta="APC quer dizer apresentação completa: é o frasco original, já usado em parte, vendido com caixa e tampa. Custa menos que o lacrado porque não está cheio. Na @LOJABIT, a APC é o frasco de onde tiramos os decants: quando ele chega perto de 50, 40 ou 35 ml, paramos de tirar decants e vendemos o frasco assim.",
    corpo="""
<h2>APC, lacrado, sem caixa e tester</h2>
<ul>
<li><strong>Lacrado:</strong> frasco cheio, caixa fechada no celofane, nunca usado.</li>
<li><strong>APC (apresentação completa):</strong> frasco original já usado em parte, com caixa e tampa.</li>
<li><strong>Sem caixa:</strong> frasco, cheio ou não, vendido sem a embalagem.</li>
<li><strong>Tester:</strong> frasco original de demonstração, geralmente em caixa simples e às vezes sem tampa.</li>
</ul>
<h2>APC é original?</h2>
<p>Depende de quem vende. Na @LOJABIT, sim: é o mesmo frasco original que usamos para os decants, vindo de distribuidores oficiais e de importação própria. O líquido nunca é misturado nem completado. Os decants saem dele com seringa ou pipeta descartável, como explicamos em %s.</p>
<h2>Por que é mais barato</h2>
<p>Você leva menos líquido e o frasco não está mais lacrado. Em troca, tem o frasco bonito, com caixa e tampa, pagando bem menos que o cheio. Para comparar o preço por ml com os decants e o lacrado, veja %s.</p>
<h2>Quando vale a pena</h2>
<ul>
<li>Você já conhece o perfume, provou em decant e quer o frasco de verdade pagando menos.</li>
<li>Você coleciona e quer ter o frasco com caixa na estante.</li>
<li>Você usa o perfume de vez em quando e 35 a 50 ml duram bastante.</li>
</ul>
<p>Para presente, o lacrado costuma ser a escolha certa. Veja %s.</p>
<h2>Como conferir uma APC em qualquer loja</h2>
<ol>
<li><strong>Quanto tem:</strong> peça foto do frasco contra a luz, com o nível do líquido à vista, e a quantidade aproximada em ml.</li>
<li><strong>Lote:</strong> o código da caixa precisa ser o mesmo do fundo do frasco. Veja %s.</li>
<li><strong>Borrifador:</strong> deve soltar uma névoa fina e uniforme.</li>
<li><strong>Cor e cheiro:</strong> sem turvação e sem saída azeda. Veja %s.</li>
<li><strong>Quem vende:</strong> loja com endereço, nota fiscal e avaliações reais.</li>
</ol>
<h2>Como comprar APC na @LOJABIT</h2>
<p>Cada APC é peça única, e quem chegar primeiro leva. Para saber quais estão disponíveis agora, fale com a gente pelo WhatsApp (24) 98122-6521 ou passe na loja física. Se você ainda não conhece o perfume, comece pelos %s.</p>
""" % (g("guia-decant-de-perfume", "o que é decant"),
       g("guia-tamanho-de-perfume", "quanto dura e quanto custa cada tamanho"),
       g("guia-perfume-de-presente", "como escolher perfume de presente"),
       g("guia-codigo-de-lote-do-perfume", "onde fica o código de lote"),
       g("guia-perfume-estragou", "como saber se o perfume estragou"),
       a("/decants", "decants de 5, 10 e 30 ml")),
    faq_titulo="Perguntas frequentes sobre perfume APC",
    faq=[
        ("O que é APC em perfume?",
         "APC significa apresentação completa: o frasco original, já usado em parte, vendido com a caixa e a tampa."),
        ("Perfume APC é original?",
         "É original quando o frasco é original e o líquido nunca foi misturado. Na @LOJABIT, a APC é o mesmo frasco de onde tiramos os decants, vindo de distribuidores oficiais e de importação própria."),
        ("Qual a diferença entre APC e lacrado?",
         "O lacrado está cheio e fechado no celofane. A APC já foi usada em parte, vem com caixa e tampa e custa menos."),
        ("Quanto custa um perfume APC?",
         "Menos que o lacrado. O preço depende do perfume e de quanto sobrou no frasco."),
    ]))

# ---------------------------------------------------------------- TAMANHOS
P.append(dict(
    slug="guia-tamanho-de-perfume", assunto="tamanhos", tipo="preço",
    titulo="Quanto Dura um Perfume de 5, 10, 30 e 100 ml? Qual Tamanho Comprar",
    meta="Quantas borrifadas tem um perfume de 5, 10, 30 e 100 ml, quanto tempo dura cada tamanho e qual vale mais a pena: decant ou frasco.",
    resumo="Quantas borrifadas rende cada tamanho de perfume, quanto tempo dura e qual tamanho escolher.",
    curta="cada borrifada solta, em média, de 0,07 a 0,1 ml. Na prática, 5 ml rendem de 50 a 70 borrifadas, 10 ml de 100 a 140, 30 ml de 300 a 420 e 100 ml de 1.000 a 1.400. Usando 4 borrifadas por dia, todo dia, um decant de 5 ml dura cerca de 2 semanas, e um frasco de 100 ml, de 8 a 11 meses.",
    corpo="""
<h2>Quanto dura cada tamanho</h2>
<p>Conta feita com 4 borrifadas por dia, todos os dias. O borrifador muda um pouco o rendimento.</p>
<ul>
<li><strong>5 ml:</strong> 50 a 70 borrifadas, cerca de 2 semanas.</li>
<li><strong>10 ml:</strong> 100 a 140 borrifadas, cerca de 1 mês.</li>
<li><strong>30 ml:</strong> 300 a 420 borrifadas, de 2,5 a 3,5 meses.</li>
<li><strong>100 ml:</strong> 1.000 a 1.400 borrifadas, de 8 a 11 meses.</li>
</ul>
<p>Quem alterna vários perfumes faz cada um render muito mais: com 5 perfumes em rodízio, um frasco de 100 ml passa de 3 anos. Aí vale conhecer %s e %s. E se você usa mais ou menos que 4 borrifadas, veja %s.</p>
<h2>Qual tamanho escolher</h2>
<ul>
<li><strong>5 ml, para provar:</strong> o perfume muda na pele ao longo do dia e de pessoa para pessoa. Com o %s você testa em dias quentes e frios, de dia e à noite, antes de investir no frasco.</li>
<li><strong>10 ml, para usar algumas semanas:</strong> bom para quem já gostou e quer usar mais, ou para levar na bolsa.</li>
<li><strong>30 ml, para a coleção:</strong> o perfume que você adora, mas não usa todo dia. O preço por ml já cai bastante.</li>
<li><strong>Frasco, para o seu perfume assinatura:</strong> o menor preço por ml, para o perfume que você usa toda semana.</li>
</ul>
<h2>Preço por ml: um exemplo real</h2>
<p>No %s, em dezembro de 2026: 5 ml por R$ 39,90 (R$ 7,98 por ml), 10 ml por R$ 59,90 (R$ 5,99 por ml), 30 ml por R$ 139,90 (R$ 4,66 por ml) e 100 ml por R$ 389,90 (R$ 3,90 por ml). Quanto maior o tamanho, menor o preço por ml, mas o decant ainda é o jeito mais barato de não errar.</p>
<h2>Para pagar menos</h2>
<ul>
<li><strong>Desconto progressivo nos decants:</strong> automático no carrinho, 5%% com 3 decants, 10%% com 6 e 15%% com 9.</li>
<li><strong>Pix:</strong> 10%% de desconto.</li>
<li><strong>Frasco com prova:</strong> na compra de um frasco, a pedido, enviamos grátis um decant de 3 ml do mesmo perfume para você testar sem abrir o lacre.</li>
<li><strong>APC:</strong> quando o frasco dos decants chega perto do fim, vendemos como %s, com caixa e tampa, por menos.</li>
</ul>
<p>Veja %s e os combos de decants prontos na %s.</p>
""" % (g("guia-validade-do-perfume", "quanto tempo um perfume dura aberto"),
       g("guia-onde-guardar-perfume", "onde guardar perfume"),
       g("guia-quantas-borrifadas-de-perfume", "quantas borrifadas usar"),
       g("guia-decant-de-perfume", "decant"),
       a("/perfume-arabe-al-qiam-silver-100ml-lattafa-pride-eau-de-parfum", "Lattafa Pride Al Qiam Silver"),
       g("guia-perfume-apc", "APC"),
       a("/decants", "todos os decants"),
       a("/", "página inicial")),
    faq_titulo="Perguntas frequentes sobre tamanho de perfume",
    faq=[
        ("Quanto tempo dura um perfume de 30 ml?",
         "Com 4 borrifadas por dia, todos os dias, de 2,5 a 3,5 meses. Um perfume de 30 ml rende de 300 a 420 borrifadas."),
        ("Quantas borrifadas tem um perfume de 100 ml?",
         "De 1.000 a 1.400, dependendo do borrifador. Cada borrifada solta, em média, de 0,07 a 0,1 ml."),
        ("Quanto tempo dura um decant de 5 ml?",
         "Cerca de 2 semanas, usando 4 borrifadas por dia. Ele rende de 50 a 70 borrifadas."),
        ("Vale mais a pena comprar 30 ml ou 100 ml?",
         "O de 100 ml tem o menor preço por ml e vale para o perfume que você usa sempre. O de 30 ml é melhor para quem tem vários perfumes e quer terminar o frasco antes de ele envelhecer."),
    ]))

# ---------------------------------------------------------------- USO
P.append(dict(
    slug="guia-fixacao-e-projecao", assunto="uso", tipo="depois",
    titulo="Fixação e Projeção do Perfume: O Que São e Como Fazer Durar Mais",
    meta="Fixação é quanto o perfume dura na pele; projeção é até onde ele chega. Entenda a diferença, o que muda cada uma e 7 dicas para o perfume durar mais.",
    resumo="A diferença entre fixação, projeção e rastro, o que influencia cada uma e como fazer o perfume durar mais.",
    curta="fixação é quanto tempo o perfume fica na pele; projeção é até onde o cheiro chega, ou seja, o quanto os outros sentem. Um perfume pode fixar o dia todo e ficar bem perto da pele, ou projetar muito nas primeiras horas e sumir rápido. Para durar mais: pele hidratada, borrifadas nos pontos quentes e na roupa, e um perfume com fundo marcante.",
    corpo="""
<h2>Fixação, projeção e rastro</h2>
<ul>
<li><strong>Fixação (duração):</strong> por quantas horas o perfume continua na pele ou na roupa.</li>
<li><strong>Projeção:</strong> a distância que o cheiro alcança. Projeção baixa fica a um abraço de distância; projeção alta enche a sala.</li>
<li><strong>Rastro:</strong> o cheiro que fica no ar depois que você passa.</li>
</ul>
<p>As três mudam ao longo do dia: a projeção é maior na primeira hora e vai baixando, enquanto o fundo do perfume continua perto da pele por muitas horas.</p>
<h2>O que faz um perfume durar mais</h2>
<ul>
<li><strong>A concentração:</strong> em geral, extrait e eau de parfum duram mais que eau de toilette, mas não é regra. Veja %s.</li>
<li><strong>As notas:</strong> cítricos e notas frescas evaporam rápido; âmbar, baunilha, oud, madeiras e almíscar ficam por horas. Por isso perfumes doces e ambarados costumam fixar mais.</li>
<li><strong>A pele:</strong> pele seca segura menos o perfume que pele hidratada.</li>
<li><strong>O clima:</strong> no calor o perfume projeta mais e dura menos; no frio, o contrário. Veja %s.</li>
<li><strong>O tecido:</strong> na roupa, o perfume costuma durar mais que na pele.</li>
</ul>
<h2>7 dicas para o perfume durar mais</h2>
<ol>
<li>Passe um hidratante sem cheiro antes do perfume.</li>
<li>Borrife logo depois do banho, com a pele seca e ainda quente.</li>
<li>Mire nos pontos quentes: pescoço, nuca, atrás das orelhas e peito. Veja %s.</li>
<li>Borrife também na roupa, com cuidado em tecidos claros e delicados.</li>
<li>Não esfregue os pulsos: deixe o perfume secar sozinho.</li>
<li>Leve um %s na bolsa para reaplicar à tarde.</li>
<li>Guarde o frasco longe de luz e calor: perfume velho perde força. Veja %s.</li>
</ol>
<h2>"Meu perfume não fixa"</h2>
<p>Muitas vezes ele fixa, e quem parou de sentir foi você. O nariz se acostuma com o próprio cheiro em poucos minutos, enquanto quem chega perto continua sentindo. Explicamos isso em %s.</p>
<h2>Na @LOJABIT</h2>
<p>A maioria das páginas de perfume da loja traz a fixação e a projeção com base nas avaliações de quem já usou. Quer os que duram mais? Veja %s.</p>
""" % (g("guia-edp-edt-extrait-diferenca", "a diferença entre EDT, EDP e Extrait"),
       g("guia-perfume-arabe-para-o-calor", "perfume árabe para o calor"),
       g("guia-quantas-borrifadas-de-perfume", "quantas borrifadas usar e onde passar"),
       a("/decants", "decant"),
       g("guia-onde-guardar-perfume", "onde guardar perfume"),
       g("guia-nao-sinto-meu-perfume", "não sinto mais o cheiro do meu perfume"),
       a("/perfumes-de-longa-duracao", "perfumes de longa duração")),
    faq_titulo="Perguntas frequentes sobre fixação e projeção",
    faq=[
        ("Qual a diferença entre fixação e projeção?",
         "Fixação é quanto tempo o perfume dura na pele. Projeção é até onde o cheiro chega, ou seja, o quanto as pessoas ao redor sentem."),
        ("Quanto tempo um perfume deve fixar?",
         "Como referência: eau de toilette, de 3 a 6 horas; eau de parfum, de 6 a 8 horas ou mais; extrait, de 8 a 12 horas ou mais. A pele, o clima e as notas mudam bastante esses números."),
        ("Perfume árabe fixa mais?",
         "Muitos fixam bem, porque são eau de parfum ou extrait e têm fundo de âmbar, baunilha, oud ou madeiras. Mas depende do perfume: os árabes frescos e cítricos duram como qualquer perfume fresco."),
        ("Como fazer o perfume fixar mais na pele?",
         "Hidrate a pele com creme sem cheiro, borrife nos pontos quentes e na roupa, não esfregue e guarde o frasco longe de luz e calor."),
    ]))

P.append(dict(
    slug="guia-quantas-borrifadas-de-perfume", assunto="uso", tipo="depois",
    titulo="Quantas Borrifadas de Perfume Usar e Onde Passar",
    meta="De 2 a 4 borrifadas para a maioria dos perfumes, 1 a 3 nos mais fortes e 4 a 6 nos leves. Veja onde passar, na pele e na roupa, e os erros mais comuns.",
    resumo="Quantas borrifadas de perfume usar conforme o tipo e a ocasião, onde passar e os erros mais comuns.",
    curta="para a maioria dos perfumes, de 2 a 4 borrifadas bastam. Os mais fortes, como muitos árabes, extraits e perfumes de projeção alta, pedem de 1 a 3; os leves e cítricos aguentam de 4 a 6. Borrife a uns 15 cm, no pescoço, atrás das orelhas, no peito e na roupa, sem esfregar.",
    corpo="""
<h2>Quantas borrifadas, pelo tipo de perfume</h2>
<ul>
<li><strong>Leves, cítricos e eau de toilette:</strong> 4 a 6 borrifadas.</li>
<li><strong>Eau de parfum:</strong> 2 a 4 borrifadas.</li>
<li><strong>Extrait e perfumes fortes:</strong> 1 a 3 borrifadas. Muitos árabes doces e ambarados entram aqui.</li>
</ul>
<p>Não sabe a concentração do seu? Ela vem no nome do produto. Veja %s.</p>
<h2>E pela ocasião</h2>
<ul>
<li><strong>Trabalho, sala fechada, transporte:</strong> fique no mínimo da faixa.</li>
<li><strong>Ao ar livre, à noite e em festas:</strong> pode ir para o máximo.</li>
<li><strong>Calor:</strong> o calor aumenta a projeção, então uma borrifada a menos costuma ser melhor. Veja %s.</li>
</ul>
<h2>Onde passar</h2>
<ul>
<li><strong>Pontos quentes da pele:</strong> pescoço, nuca, atrás das orelhas, peito, dobra do cotovelo e pulsos. O calor do corpo ajuda o perfume a se espalhar.</li>
<li><strong>Roupa:</strong> o perfume costuma durar mais no tecido. Cuidado com seda e tecidos claros, que podem manchar.</li>
<li><strong>Cabelo:</strong> segura bem o cheiro, mas o álcool resseca. Borrife de longe ou na escova.</li>
</ul>
<h2>Os erros mais comuns</h2>
<ul>
<li><strong>Esfregar os pulsos:</strong> esquenta a pele e apressa a saída. Deixe secar sozinho.</li>
<li><strong>Borrifar no ar e passar pela nuvem:</strong> boa parte do perfume cai no chão.</li>
<li><strong>Reaplicar porque parou de sentir:</strong> o nariz se acostuma com o próprio perfume em minutos, mas os outros continuam sentindo. Veja %s.</li>
<li><strong>Passar em pele seca:</strong> hidrate antes. Mais dicas em %s.</li>
</ul>
<h2>Quanto o seu frasco rende</h2>
<p>Cada borrifada solta, em média, de 0,07 a 0,1 ml: um decant de 5 ml rende de 50 a 70 borrifadas e um frasco de 100 ml, de 1.000 a 1.400. Veja %s.</p>
""" % (g("guia-edp-edt-extrait-diferenca", "a diferença entre EDT, EDP e Extrait"),
       g("guia-perfume-arabe-para-o-calor", "perfume árabe para o calor"),
       g("guia-nao-sinto-meu-perfume", "por que você para de sentir o seu perfume"),
       g("guia-fixacao-e-projecao", "como fazer o perfume durar mais"),
       g("guia-tamanho-de-perfume", "quanto dura cada tamanho")),
    faq_titulo="Perguntas frequentes sobre borrifadas de perfume",
    faq=[
        ("Quantas borrifadas de perfume árabe usar?",
         "Depende do perfume. Os árabes doces, ambarados e os extraits costumam ser fortes, e de 1 a 3 borrifadas bastam. Os árabes frescos e cítricos aceitam de 3 a 5."),
        ("Esfregar o pulso estraga o perfume?",
         "Não estraga, mas esquenta a pele e faz a saída evaporar mais rápido. O melhor é deixar o perfume secar sozinho."),
        ("Pode passar perfume na roupa?",
         "Pode, e costuma durar mais no tecido. Só evite seda e tecidos claros, que podem manchar, e borrife a uns 15 cm."),
        ("Por que não sinto o meu perfume depois de um tempo?",
         "É a adaptação do olfato: o cérebro passa a ignorar um cheiro constante. Você para de sentir, mas quem chega perto continua sentindo."),
    ]))

P.append(dict(
    slug="guia-nao-sinto-meu-perfume", assunto="uso", tipo="medo",
    titulo="Não Sinto Mais o Cheiro do Meu Perfume: É Normal?",
    meta="Parou de sentir o seu perfume depois de alguns minutos? É a adaptação do olfato. Veja por que acontece, como saber se ele está fixando e o que fazer.",
    resumo="Por que paramos de sentir o próprio perfume, como saber se ele continua na pele e o que fazer.",
    curta="é normal e tem nome: adaptação olfativa. Depois de alguns minutos sentindo o mesmo cheiro, o cérebro passa a ignorá-lo para prestar atenção em cheiros novos. Você para de sentir, mas quem chega perto continua sentindo o perfume.",
    corpo="""
<h2>Por que acontece</h2>
<p>O olfato foi feito para perceber mudanças: cheiro de fumaça, de comida, de alguém chegando. Um cheiro que não muda, como o seu perfume ou o da sua casa, vira "ruído de fundo" em poucos minutos. Isso acontece com todo mundo e com qualquer perfume, do mais barato ao mais caro.</p>
<p>Quem usa o mesmo perfume todos os dias sente ainda menos: o nariz já conhece aquele cheiro. Por isso, muita gente acha que o perfume de sempre "enfraqueceu", quando quem mudou foi o costume.</p>
<p>Existe também um caso mais raro: algumas pessoas não conseguem sentir certos almíscares, por uma diferença no nariz chamada anosmia específica. O perfume está lá, mas o nariz delas não capta aquela molécula.</p>
<h2>Como saber se ele está fixando</h2>
<ul>
<li>Pergunte a alguém próximo, no fim da tarde, se ainda sente.</li>
<li>Saia do ambiente por alguns minutos, volte e cheire o pulso ou a gola da roupa.</li>
<li>Borrife num papel e deixe longe de você: ao voltar, horas depois, você sente como os outros sentem.</li>
<li>Cheire a roupa no fim do dia, longe do corpo.</li>
</ul>
<h2>O que não fazer</h2>
<p>Reaplicar várias vezes porque "sumiu". Para os outros, o perfume vai ficando forte demais. Siga a medida de %s e reaplique, se quiser, só depois de algumas horas.</p>
<h2>Como voltar a sentir</h2>
<ul>
<li>Tome um ar fresco ou cheire a própria pele num lugar sem perfume. Não há prova de que o grão de café das lojas funcione melhor que isso.</li>
<li>Alterne perfumes ao longo da semana: o nariz volta a perceber o seu favorito. Uma coleção de %s ajuda.</li>
</ul>
<h2>Quando ele realmente não fixa</h2>
<p>Pele seca, calor forte, perfume muito cítrico ou frasco mal guardado fazem o perfume durar menos de verdade. Veja %s e, se quiser trocar por algo mais duradouro, os %s.</p>
""" % (g("guia-quantas-borrifadas-de-perfume", "quantas borrifadas usar"),
       a("/decants", "decants"),
       g("guia-fixacao-e-projecao", "como fazer o perfume durar mais"),
       a("/perfumes-de-longa-duracao", "perfumes de longa duração")),
    faq_titulo="Perguntas frequentes sobre não sentir o próprio perfume",
    faq=[
        ("Por que paro de sentir o meu perfume?",
         "Por causa da adaptação olfativa: o cérebro passa a ignorar um cheiro constante para perceber cheiros novos. Acontece em poucos minutos, com qualquer perfume."),
        ("Se eu não sinto, os outros sentem?",
         "Sim. A adaptação acontece no seu nariz. Quem chega perto sente o perfume normalmente."),
        ("Perfume que eu não sinto está fraco?",
         "Não necessariamente. Para confirmar, peça a alguém para cheirar ou borrife num papel e cheire horas depois."),
        ("Como voltar a sentir o meu perfume?",
         "Saia do ambiente, tome um ar e alterne perfumes ao longo da semana. Reaplicar várias vezes não resolve e deixa o perfume forte demais para os outros."),
    ]))

P.append(dict(
    slug="guia-edp-edt-extrait-diferenca", assunto="uso", tipo="antes",
    titulo="EDT, EDP, Parfum, Extrait e Elixir: Qual a Diferença e Qual Fixa Mais",
    meta="Eau de Toilette, Eau de Parfum, Extrait e Elixir: quanto de essência cada um tem, quanto costuma durar e qual escolher para o dia, a noite e o calor.",
    resumo="A diferença entre Eau de Cologne, Eau de Toilette, Eau de Parfum, Parfum, Extrait e nomes como Elixir e Intense.",
    curta="a diferença é a quantidade de essência no álcool. Em ordem: Eau de Cologne (2 a 5%), Eau de Toilette (5 a 15%), Eau de Parfum (10 a 20%) e Parfum ou Extrait de Parfum (15 a 40%). Mais essência costuma significar mais fixação, mas não é regra. Elixir, Intense e Absolu são nomes escolhidos pela marca, não concentrações oficiais.",
    corpo="""
<h2>As concentrações, da mais leve à mais forte</h2>
<ul>
<li><strong>Eau de Cologne (EDC):</strong> de 2 a 5%% de essência. Leve, fresca, dura de 2 a 3 horas.</li>
<li><strong>Eau de Toilette (EDT):</strong> de 5 a 15%%. Mais leve e luminosa, costuma durar de 3 a 6 horas.</li>
<li><strong>Eau de Parfum (EDP):</strong> de 10 a 20%%. Mais encorpada, costuma durar de 6 a 8 horas ou mais.</li>
<li><strong>Parfum ou Extrait de Parfum:</strong> de 15 a 40%%. A mais concentrada, costuma durar de 8 a 12 horas ou mais, com menos borrifadas.</li>
</ul>
<p>As faixas se sobrepõem e não são definidas por lei: cada marca decide o nome do seu perfume. Por isso, um EDT forte pode durar mais que um EDP leve.</p>
<h2>O mesmo nome, perfumes diferentes</h2>
<p>Muitas vezes o EDP de uma linha não é o EDT "mais forte": é outra composição, com notas diferentes. Na @LOJABIT dá para comparar na prática com o Armaf Club de Nuit Intense Man, que temos em %s, %s e %s, e com o Orientica Royal Amber, em %s e %s.</p>
<h2>Elixir, Intense, Absolu, Le Parfum</h2>
<p>São nomes comerciais. Em geral indicam uma versão mais intensa, mais escura ou mais doce que a original, mas cada marca define o que significam. Leia as notas e a fixação de cada um, e não só o nome.</p>
<h2>Qual escolher</h2>
<ul>
<li><strong>Calor, trabalho e dia:</strong> EDT ou EDP frescos. Veja %s.</li>
<li><strong>Noite, frio e quem quer durar o dia todo:</strong> EDP ou Extrait. Veja %s.</li>
<li><strong>Pele seca:</strong> as versões mais concentradas costumam render mais.</li>
</ul>
<p>Mais concentrado pede menos borrifadas: veja %s.</p>
<h2>Preço</h2>
<p>Quanto mais essência, mais caro o perfume costuma ser. Para provar as duas versões antes de escolher, os %s são o caminho mais barato.</p>
""" % (a("/perfume-arabe-armaf-club-de-nuit-intense-man-eau-de-toilette", "Eau de Toilette"),
       a("/perfume-arabe-armaf-club-de-nuit-intense-man-eau-de-parfum", "Eau de Parfum"),
       a("/perfume-arabe-club-de-nuit-intense-man-70ml-armaf-extrait-de-parfum", "Extrait de Parfum"),
       a("/perfume-arabe-royal-amber-150ml-orientica-eau-de-parfum", "Eau de Parfum"),
       a("/perfume-arabe-royal-amber-80ml-orientica-extrait-de-parfum", "Extrait de Parfum"),
       g("guia-perfume-arabe-para-o-calor", "perfume árabe para o calor"),
       g("guia-fixacao-e-projecao", "fixação e projeção"),
       g("guia-quantas-borrifadas-de-perfume", "quantas borrifadas usar"),
       a("/decants", "decants de 5 ml")),
    faq_titulo="Perguntas frequentes sobre concentração de perfume",
    faq=[
        ("Qual fixa mais, EDT ou EDP?",
         "Em geral, o Eau de Parfum fixa mais, porque tem mais essência. Mas não é regra: as notas e a pele contam muito, e um EDT com fundo marcante pode durar mais que um EDP leve."),
        ("O que é Extrait de Parfum?",
         "É a concentração mais alta, normalmente entre 15 e 40% de essência. Costuma durar mais e pede menos borrifadas."),
        ("Elixir é mais forte que Parfum?",
         "Não existe regra. Elixir é um nome que a marca escolhe e costuma indicar uma versão mais intensa, mas só as notas e a fixação de cada perfume dizem qual é mais forte."),
        ("Eau de Toilette é perfume fraco?",
         "Não. É uma concentração mais leve, ótima para o calor e o trabalho. Muitos EDT famosos têm ótima fixação."),
    ]))

# ---------------------------------------------------------------- ESCOLHER
CALOR = [
    ("Afnan Turathi", "/perfume-arabe-armaf-turathi-eau-de-parfum-90ml",
     "como uma limonada gelada com toranja e gengibre, que assenta num fundo de madeira clara e almíscar limpo. Projeção moderada, ótimo para o trabalho."),
    ("Lattafa Pride Al Qiam Silver", "/perfume-arabe-al-qiam-silver-100ml-lattafa-pride-eau-de-parfum",
     "toranja e gengibre efervescentes, com sândalo e almíscar de banho tomado. Discreto e elegante, vai bem no escritório."),
    ("Rasasi Hawas Ice", "/perfume-arabe-hawas-ice-100ml-rasasi-eau-de-parfum",
     "maçã verde e limão, com um toque de ameixa e almíscar macio. Projeta forte nas primeiras horas, então poucas borrifadas bastam."),
    ("Khadlaj Shiyaaka Sky", "/perfume-arabe-khadlaj-shiyaaka-sky-eau-de-parfum",
     "bergamota, verbena e tangerina, com néroli e flor de laranjeira. Verde e luminoso, feito para o dia."),
    ("French Avenue Atlantis", "/perfume-arabe-atlantis-extrait-french-avenue-extrait-de-parfum",
     "melancia gelada, água de coco e brisa do mar, num extrait com boa presença. Clima de praia e passeio."),
    ("Maison Alhambra Infini Musk", "/perfume-arabe-infini-musk-maison-alhambra-eau-de-parfum",
     "cheiro de lençol lavado e de toalha depois do banho: cítrico no começo e almíscar atalcado no fundo, perto da pele."),
    ("Lattafa Mayar Natural Intense", "/perfume-arabe-mayar-natural-intense-100ml-lattafa-eau-de-parfum",
     "figo, melão e água de coco, com lótus e jasmim. Suave e fresco, para o dia a dia e a praia."),
    ("Maison Alhambra Delilah Blanc", "/perfume-arabe-delilah-blanc-100ml-maison-alhambra-eau-de-parfum",
     "pêssego e mandarina sobre um almíscar cremoso com flor de laranjeira. Leve e arejado, vai do trabalho ao almoço de domingo."),
]
P.append(dict(
    slug="guia-perfume-arabe-para-o-calor", assunto="escolher", tipo="antes",
    titulo="Perfume Árabe Para o Calor: Funciona? 8 Escolhas Frescas",
    meta="Perfume árabe também é fresco: cítricos, aquáticos e almíscares limpos que funcionam no calor. 8 escolhas originais e quantas borrifadas usar.",
    resumo="Por que perfume árabe também funciona no calor, o que procurar e 8 escolhas frescas da @LOJABIT.",
    curta="funciona, desde que você escolha os frescos. A fama de perfume árabe pesado vem dos ouds, âmbares e doces, que brilham no frio e à noite. Para o calor, procure cítricos, aquáticos, verdes e almíscares limpos, e use menos borrifadas: o calor aumenta a projeção.",
    itens=[(n, u) for n, u, _ in CALOR],
    corpo="""
<h2>O que procurar no calor</h2>
<ul>
<li><strong>Cítricos:</strong> limão, bergamota, toranja e tangerina dão aquele frescor de começo de dia.</li>
<li><strong>Aquáticos e marinhos:</strong> lembram brisa do mar e pele molhada.</li>
<li><strong>Verdes e aromáticos:</strong> ervas, folhas e lavanda, limpos e leves.</li>
<li><strong>Almíscar limpo:</strong> o famoso cheiro de banho tomado, discreto e confortável.</li>
</ul>
<p>Deixe para a noite e o frio os ouds densos, a baunilha pesada, o tabaco e os âmbares muito doces. No calor eles ficam enjoativos para quem está perto.</p>
<h2>8 perfumes árabes frescos da @LOJABIT</h2>
<ul>
%s
</ul>
<p>Todos têm decant de 5 ml para provar antes. Veja também %s, %s e %s.</p>
<h2>Como usar perfume no calor</h2>
<ul>
<li><strong>Menos borrifadas:</strong> o calor faz o perfume projetar mais. De 2 a 3 costuma bastar. Veja %s.</li>
<li><strong>Mais na roupa:</strong> o suor e a pele quente fazem o perfume evaporar mais rápido; no tecido ele dura mais.</li>
<li><strong>Reaplique com decant:</strong> um %s na bolsa resolve a tarde. Entenda por que o calor encurta a duração em %s.</li>
<li><strong>Nunca deixe no carro:</strong> o calor estraga o perfume. Veja %s.</li>
</ul>
<h2>Quer um doce no verão?</h2>
<p>Dá para usar, à noite e em ambientes com ar-condicionado. Prefira os doces frutados e leves aos gourmands densos, e use de 1 a 2 borrifadas. Para mais opções, veja %s e %s.</p>
""" % ("\n".join('<li><strong>%s:</strong> %s %s.</li>' % (n, d[0].upper() + d[1:], a(u, "Ver o perfume")) for n, u, d in CALOR),
       a("/perfumes-para-o-calor", "todos os perfumes para o calor"),
       a("/perfumes-frescos-e-citricos", "perfumes frescos e cítricos"),
       a("/perfumes-aquaticos", "perfumes aquáticos"),
       g("guia-quantas-borrifadas-de-perfume", "quantas borrifadas usar"),
       a("/decants", "decant de 5 ou 10 ml"),
       g("guia-fixacao-e-projecao", "fixação e projeção"),
       g("guia-onde-guardar-perfume", "onde guardar perfume"),
       g("melhores-perfumes-arabes-masculinos", "os melhores árabes masculinos"),
       g("melhores-perfumes-arabes-femininos", "os melhores árabes femininos")),
    faq_titulo="Perguntas frequentes sobre perfume árabe no calor",
    faq=[
        ("Perfume árabe é bom para o calor?",
         "Os frescos, sim. Cítricos, aquáticos, verdes e almíscares limpos funcionam muito bem no calor. Os ouds, âmbares e doces densos ficam melhores à noite e no frio."),
        ("Qual perfume árabe é mais fresco?",
         "Entre os da @LOJABIT, Afnan Turathi, Lattafa Pride Al Qiam Silver, Rasasi Hawas Ice, Khadlaj Shiyaaka Sky, French Avenue Atlantis, Maison Alhambra Infini Musk, Lattafa Mayar Natural Intense e Maison Alhambra Delilah Blanc."),
        ("Posso usar perfume árabe doce no calor?",
         "Pode, à noite ou em ambientes com ar-condicionado, com 1 ou 2 borrifadas. De dia, no sol, os doces densos costumam ficar enjoativos."),
        ("Quantas borrifadas usar no calor?",
         "De 2 a 3, com parte na roupa. O calor aumenta a projeção, então menos perfume já é sentido."),
    ]))

P.append(dict(
    slug="guia-perfume-de-presente", assunto="escolher", tipo="medo",
    titulo="Como Escolher Perfume de Presente Sem Errar",
    meta="Descubra o perfume que a pessoa usa, escolha na mesma família ou dê um kit de decants. Dicas para acertar no presente e como a @LOJABIT ajuda.",
    resumo="Como acertar no perfume de presente: as pistas, os erros mais comuns e as opções mais seguras.",
    curta="descubra o perfume que a pessoa já usa e escolha um da mesma família. Se não souber nada, um kit de decants é o presente mais seguro: ela prova vários e descobre o favorito. Na dúvida entre dois perfumes, fique com o mais versátil, que funciona de dia e de noite.",
    corpo="""
<h2>As 4 pistas para acertar</h2>
<ol>
<li><strong>O perfume que a pessoa usa:</strong> olhe a penteadeira, o banheiro ou pergunte a alguém próximo. Sabendo o nome, veja %s e ache opções na mesma linha.</li>
<li><strong>O estilo:</strong> ela gosta de cheiro doce, fresco, floral ou amadeirado? O elogio que ela mais faz ao perfume dos outros é uma ótima pista.</li>
<li><strong>A rotina:</strong> para o trabalho, perfumes discretos; para quem sai muito à noite, os mais marcantes.</li>
<li><strong>O orçamento:</strong> com o mesmo valor dá para dar um frasco ou um kit com vários decants.</li>
</ol>
<h2>Se você não sabe nada</h2>
<ul>
<li><strong>Kit de decants:</strong> a pessoa prova três ou mais perfumes por alguns dias e descobre o que combina com a pele dela. Os combos prontos ficam na %s, e você pode montar o seu nos %s.</li>
<li><strong>Um versátil:</strong> perfumes que vão do dia à noite têm menos chance de errar. Veja os %s.</li>
<li><strong>Um mais vendido:</strong> os mais procurados agradam a muita gente. Veja %s e %s.</li>
</ul>
<h2>Os erros mais comuns</h2>
<ul>
<li>Escolher pelo seu gosto, e não pelo da pessoa.</li>
<li>Dar um perfume muito marcante para quem usa perfume discreto.</li>
<li>Comprar um frasco grande de um perfume que a pessoa nunca provou.</li>
<li>Pensar só no frasco bonito e esquecer o cheiro.</li>
</ul>
<h2>Peça ajuda ao concierge</h2>
<p>O %s indica perfumes a partir do que a pessoa gosta e já usa, explica o porquê de cada escolha e ainda ajuda a escrever a mensagem do cartão.</p>
<h2>Na @LOJABIT</h2>
<ul>
<li>Perfumes originais, em frasco lacrado ou decant.</li>
<li>Na compra de um frasco, a pedido, enviamos grátis um decant de 3 ml do mesmo perfume: a pessoa testa sem abrir o lacre.</li>
<li>O presente vai na sacola da loja e, se você pedir, com cartão e mensagem.</li>
<li>Em Volta Redonda, entrega por motoboy ou retirada na loja; para as cidades vizinhas, a postagem é feita no mesmo dia. Veja %s.</li>
</ul>
<p>Para o Natal, veja os %s.</p>
""" % (a("/perfumes-parecidos-com-famosos", "os perfumes parecidos com os famosos"),
       a("/", "página inicial"),
       a("/decants", "decants"),
       a("/perfumes-versateis", "perfumes versáteis"),
       g("melhores-perfumes-arabes-masculinos", "os melhores árabes masculinos"),
       g("melhores-perfumes-arabes-femininos", "os melhores árabes femininos"),
       a("/#concierge", "concierge de perfumes do site"),
       g("entrega-e-frete", "entrega e frete"),
       a("/presentes-de-natal", "presentes de Natal")),
    faq_titulo="Perguntas frequentes sobre perfume de presente",
    faq=[
        ("Qual perfume dar de presente sem saber o gosto da pessoa?",
         "Um kit de decants, com três ou mais perfumes, é o mais seguro: a pessoa prova e descobre o favorito. Se preferir um frasco, escolha um perfume versátil e bem avaliado."),
        ("Kit de decants é um bom presente?",
         "É, principalmente para quem você não sabe o gosto ou para quem gosta de variar. São perfumes originais em frascos de vidro com borrifador."),
        ("Como descobrir o perfume que a pessoa usa?",
         "Olhe o frasco na penteadeira ou no banheiro, ou pergunte a alguém próximo. Com o nome em mãos, procure perfumes da mesma família ou parecidos."),
        ("Dá para mandar o presente com cartão?",
         "Na @LOJABIT, sim: o presente vai na sacola da loja e, se você pedir, com cartão e a sua mensagem."),
    ]))

P.append(dict(
    slug="guia-perfume-com-feromonio", assunto="escolher", tipo="medo",
    titulo="Perfume Com Feromônio Funciona? O Que a Ciência Diz",
    meta="Não há prova de que perfume com feromônio atraia alguém. Veja o que dizem os estudos e quais notas e perfumes costumam ser os mais elogiados de perto.",
    resumo="O que a ciência diz sobre perfume com feromônio e o que realmente torna um perfume atraente.",
    curta="não há prova científica de que perfume com feromônio atraia outra pessoa, nem de que exista um feromônio humano com esse efeito. O que atrai é o cheiro em si: perfumes quentes, doces e envolventes, usados na medida certa, costumam ser os mais elogiados de perto.",
    corpo="""
<h2>O que são feromônios</h2>
<p>Feromônios são substâncias que um animal solta para mandar um recado a outro da mesma espécie, como avisar perigo ou atrair um parceiro. Em insetos e em vários mamíferos, eles são bem conhecidos.</p>
<h2>E em humanos?</h2>
<p>Até hoje, nenhuma substância foi comprovada como feromônio humano. Uma revisão de 2015 do pesquisador Tristram Wyatt, da Universidade de Oxford, não encontrou provas sólidas para as moléculas mais estudadas. Um estudo duplo-cego de 2017, com 94 pessoas, não viu diferença em como elas avaliavam a atração por rostos depois de cheirar essas substâncias. Ou seja: o perfume com feromônio vende uma promessa que a ciência não confirma.</p>
<h2>Então o que torna um perfume atraente?</h2>
<ul>
<li><strong>As notas:</strong> baunilha, âmbar, almíscar, especiarias quentes, couro e notas de bebidas, como rum e licor, costumam ser lidas como sensuais.</li>
<li><strong>A distância certa:</strong> o perfume que encanta num abraço é o que tem projeção moderada, e não o que invade a sala. Veja %s.</li>
<li><strong>A medida:</strong> 2 a 3 borrifadas nos pontos quentes. Veja %s.</li>
<li><strong>A confiança:</strong> estar perfumado com um cheiro de que você gosta muda a forma como você se sente, e isso aparece.</li>
</ul>
<h2>Muito pedidos para encontros na @LOJABIT</h2>
<ul>
<li>%s: canela, tâmaras, praliné e baunilha, quente e envolvente. Compartilhável.</li>
<li>%s: maçã, canela, lavanda e baunilha, feito para a noite.</li>
<li>%s: baunilha com especiarias e flor de laranjeira, elegante e marcante.</li>
<li>%s: frutado, doce e atalcado, com baunilha, para a noite.</li>
</ul>
<p>Veja também os %s, os %s e os %s.</p>
<h2>Na dúvida, prove</h2>
<p>O perfume muda de pele para pele. Um kit de %s com dois ou três candidatos mostra qual combina com você. Se é para presente, veja %s.</p>
""" % (g("guia-fixacao-e-projecao", "fixação e projeção"),
       g("guia-quantas-borrifadas-de-perfume", "quantas borrifadas usar e onde passar"),
       a("/perfume-arabe-khamrah-100ml-lattafa-eau-de-parfum-", "Lattafa Khamrah"),
       a("/perfume-arabe-9-pm-dive-100ml-afnan-eau-de-parfum", "Afnan 9 PM"),
       a("/perfume-arabe-liquid-brun-100ml-french-avenue-eau-de-parfum", "French Avenue Liquid Brun"),
       a("/perfume-arabe-rasasi-hawas-diva", "Rasasi Hawas Diva"),
       a("/perfumes-para-a-noite", "perfumes para a noite"),
       a("/perfumes-doces", "perfumes doces"),
       a("/perfumes-de-baunilha", "perfumes de baunilha"),
       a("/decants", "decants de 5 ml"),
       g("guia-perfume-de-presente", "como escolher perfume de presente")),
    faq_titulo="Perguntas frequentes sobre perfume com feromônio",
    faq=[
        ("Perfume com feromônio funciona?",
         "Não há prova científica de que funcione para atrair outra pessoa. Os estudos com as substâncias mais usadas nesses produtos não mostraram esse efeito."),
        ("Existe feromônio humano?",
         "Ainda não foi comprovado. Há substâncias candidatas, mas os estudos não confirmaram que alguma delas funcione como feromônio."),
        ("Qual perfume atrai mais?",
         "Não existe um perfume mágico. Os mais elogiados de perto costumam ter notas quentes, como baunilha, âmbar, almíscar e especiarias, com projeção moderada e usados na medida certa."),
        ("Perfume afrodisíaco existe?",
         "Nenhum perfume tem efeito afrodisíaco comprovado. O que existe são perfumes sensuais, que fazem você se sentir bem e deixam uma boa impressão de perto."),
    ]))
