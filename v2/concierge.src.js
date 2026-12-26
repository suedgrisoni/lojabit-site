/* LOJABIT — CONCIERGE (modo de teste, junto com a Vitrine: ?lbv2=1).
   Indica perfumes e explica o porquê de cada coisa, usando só o que a loja já escreveu em cada perfume
   (concierge/base.json e concierge/p/<id>.json, montados por ferramentas/concierge.py) e as regras abaixo.
   Não chama IA nem servidor: roda inteiro no aparelho do cliente. Carregado só quando o cliente abre o concierge.
   window.__lbCon.abrir({modo:'mim'|'presente'|'provar'|'entender', texto:'...', id:'<produto>'}) */
(function () {
  'use strict';
  var w = window, d = document;
  if (w.__lbCon) return;
  /* promoção dos decants da loja (DECANTS_3_6_9 no painel), igual ao src/1799002.html: [quantos, % off].
     08/12/2026: 3 = 3%, 6 = 6%, 9 = 10% (antes 5/10/15). Mudou no painel? Mude aqui, no 1799002 e no concierge_ia/Code.gs. */
  var DESC_DEC = [[3, 3], [6, 6], [9, 10]];
  function descDec(n) { var p = 0; for (var i = 0; i < DESC_DEC.length; i++) if (n >= DESC_DEC[i][0]) p = DESC_DEC[i][1]; return p; }
  var VAR = {}, FIM = '/checkout', BASE = w.__lbV2Base || '', FOTO = 'https://cdn.awsli.com.br/', ZAP = 'https://wa.me/message/IDYQCXOLYE4QO1';
  var D = null, POR = {}, pedido = null, EL = null, CONV = null, E = novo();
  /* IA ao vivo: o intermediário (Google Apps Script do Nevander, ferramentas/concierge_ia/Code.gs) guarda a chave e conversa
     com a IA. Vazio = IA desligada (o concierge segue só com as regras da casa, aqui no aparelho). */
  // intermediário no Apps Script (conta suedgrisoni@gmail.com, projeto "Concierge LOJABIT (IA)"); w.__lbConIA = '' desliga
  var IA = w.__lbConIA != null ? w.__lbConIA : 'https://script.google.com/macros/s/AKfycbyadrUq7cZc4qD_aqr1KIREPKLbpihRR_V7DqlmkDlmMeTTEiLEJUpfG8Ds_kRFqxRKjQ/exec', HIST = [], MLIA = {};
  // 16/12/2026: a IA ao vivo também conhece relógios, cremes e body splash (intermediário a partir da versão que lê concierge/outros.json)
  var IA_OUT = w.__lbConIAo != null ? !!w.__lbConIAo : true;   // ligado em 16/12/2026 com o intermediário v22 (Apps Script, versão 22)

  function novo() { return { modo: '', quem: '', est: [], quando: '', teto: 0, tipo: '', pres: 0, ref: '', estiloP: '', longa: 0, passo: 0, dec: 0, natal: 0, cartao: 0 }; }

  /* ---------------- saber da casa ---------------- */
  // estilo: [chave, rótulo, famílias do site, acordes medidos, o porquê]
  var EST = [
    ['doce', 'Doce', ['Doces'], ['doce', 'caramelo', 'gourmand', 'mel', 'chocolate', 'cacau'], 'Aconchegante e chamativo: é o estilo que mais rende elogio. Brilha à noite e no frio.'],
    ['baunilha', 'Baunilha', ['Baunilha'], ['baunilha'], 'Cremoso e gostoso na pele, do tipo que faz as pessoas chegarem perto para sentir.'],
    ['fresco', 'Fresco e cítrico', ['Frescos e Cítricos', 'Cítricos', 'Aquáticos e Marinhos'], ['cítrico', 'fresco', 'aquático', 'marinho', 'ozônico'], 'Sensação de banho tomado. É o mais seguro para o calor, o trabalho e o dia a dia.'],
    ['amadeirado', 'Amadeirado', ['Amadeirados'], ['amadeirado'], 'Seco e elegante, com cara de perfume caro. Funciona em quase qualquer ocasião.'],
    ['especiado', 'Especiado', ['Especiados'], ['especiado quente', 'especiado fresco', 'especiado suave', 'canela'], 'Pimenta, cardamomo, canela: quente e com personalidade. Passa presença e confiança.'],
    ['floral', 'Floral', ['Florais'], ['floral', 'floral branco', 'floral amarelo', 'rosa', 'tuberosa', 'violeta', 'íris'], 'Flores, do leve e limpo ao intenso e sensual. É o clássico feminino, e cada vez mais homens usam.'],
    ['frutado', 'Frutado', ['Frutados'], ['frutado', 'tropical', 'cereja'], 'Alegre e suculento. Deixa o perfume jovem e fácil de gostar já na primeira borrifada.'],
    ['ambar', 'Âmbar, oriental', ['Ambarados'], ['âmbar', 'balsâmico'], 'Quente, resinoso e envolvente: é o coração da perfumaria árabe. Fixa muito e pede noite ou frio.'],
    ['oud', 'Oud', ['Oud'], ['oud'], 'A madeira nobre do Oriente Médio: intensa, misteriosa e marcante. Para quem quer ser lembrado.'],
    ['couro', 'Couro e tabaco', ['Couro', 'Tabaco'], ['couro', 'tabaco', 'esfumaçado'], 'Seco, adulto e com atitude: lembra jaqueta de couro, charuto fino e madeira defumada.'],
    ['aromatico', 'Aromático, de barbearia', ['Aromáticos e de Lavanda'], ['aromático', 'lavanda', 'herbal'], 'Lavanda e ervas: limpo, masculino e clássico, com cheiro de barbearia boa.'],
    ['atalcado', 'Atalcado, pele limpa', ['Atalcados', 'Almiscarados'], ['atalcado', 'almiscarado', 'sabonete'], 'Cheiro de pele limpa e talco fino. Discreto, elegante e muito confortável.']
  ];
  var ESTK = {}; EST.forEach(function (e) { ESTK[e[0]] = e; });
  var ARTIGO = { doce: 'O doce', baunilha: 'A baunilha', fresco: 'O frescor', amadeirado: 'O amadeirado', especiado: 'O especiado', floral: 'O floral', frutado: 'O frutado', ambar: 'O âmbar', oud: 'O oud', couro: 'O couro e o tabaco', aromatico: 'O aromático', atalcado: 'O atalcado' };
  // quando: [chave, rótulo, marcações da loja que contam (índices de base.oc), o porquê]
  var QDO = [
    ['dia', 'Dia a dia', [0, 1], 'Para o dia a dia eu priorizo os versáteis: não cansam e funcionam em qualquer lugar.'],
    ['trabalho', 'Trabalho', [0, 1], 'No trabalho o ideal é projeção moderada: marcar presença sem invadir a sala.'],
    ['noite', 'Noite e festa', [2, 3], 'À noite dá para ousar: os perfumes mais intensos aparecem melhor.'],
    ['encontro', 'Encontro', [2], 'Para encontro eu procuro perfumes envolventes, que convidam a chegar perto.'],
    ['calor', 'Calor', [4], 'No calor o perfume evapora rápido e os doces pesados enjoam; os frescos funcionam melhor.'],
    ['frio', 'Frio', [5], 'No frio os perfumes quentes e doces ficam mais gostosos e duram mais.']
  ];
  var QDOK = {}; QDO.forEach(function (q) { QDOK[q[0]] = q; });
  /* QUIZ POR IMAGENS (06/12/2026): no celular, "como você quer cheirar" e "para quando" viram figuras de sensação.
     Desenhos próprios (SVG, sem foto de terceiros): [chave do estilo/ocasião, nome da sensação, cor 1, cor 2, desenho] */
  var SV = function (d) { return '<svg aria-hidden="true" viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">' + d + '</svg>'; };
  var QZE = [
    ['doce', 'Café e chocolate', '#F3E4D3', '#E2C6A6', SV('<path d="M14 30h30v7a12 12 0 0 1-12 12h-6a12 12 0 0 1-12-12z"/><path d="M44 33h3a5 5 0 0 1 0 10h-4"/><path d="M22 24c-2-3 2-5 0-8M30 24c-2-3 2-5 0-8M38 24c-2-3 2-5 0-8M10 55h40"/>')],
    ['baunilha', 'Baunilha cremosa', '#FAF1DC', '#EEDDB2', SV('<path d="M12 56c10-14 20-26 34-36M18 58c10-14 20-26 34-36"/><circle cx="44" cy="12" r="4"/><circle cx="51" cy="17" r="4"/><circle cx="48" cy="25" r="4"/><circle cx="39" cy="24" r="4"/><circle cx="37" cy="16" r="4"/><circle cx="44" cy="19" r="1.5"/>')],
    ['fresco', 'Mar e brisa', '#E3F0F4', '#BFDCE6', SV('<circle cx="44" cy="18" r="7"/><path d="M44 5v3M55 18h3M52 10l2-2M36 10l-2-2"/><path d="M6 38c6-5 10-5 16 0s10 5 16 0 10-5 16 0M6 48c6-5 10-5 16 0s10 5 16 0 10-5 16 0"/>')],
    ['amadeirado', 'Madeira e floresta', '#E6EADF', '#C9D1BC', SV('<path d="M32 6l-11 15h6l-9 13h8l-9 12h30l-9-12h8l-9-13h6z"/><path d="M32 46v12M24 58h16"/>')],
    ['especiado', 'Especiarias', '#F5E1D6', '#E5B9A2', SV('<path d="M32 10l4 14 12-8-8 12 14 4-14 4 8 12-12-8-4 14-4-14-12 8 8-12-14-4 14-4-8-12 12 8z"/><circle cx="32" cy="32" r="3"/>')],
    ['floral', 'Jardim de flores', '#F7E3E6', '#EBC2C9', SV('<circle cx="32" cy="16" r="6"/><circle cx="42" cy="24" r="6"/><circle cx="38" cy="35" r="6"/><circle cx="26" cy="35" r="6"/><circle cx="22" cy="24" r="6"/><circle cx="32" cy="27" r="3"/><path d="M32 41v17M32 52c-6-1-10-5-11-10 6 0 10 4 11 10z"/>')],
    ['frutado', 'Frutas maduras', '#FBE6DC', '#F2C3AE', SV('<circle cx="23" cy="45" r="8"/><circle cx="42" cy="47" r="8"/><path d="M23 37c1-12 8-21 17-25M42 39c-1-10-2-19-2-27"/><path d="M40 12c5-4 11-3 14 1-5 3-10 3-14-1z"/>')],
    ['ambar', 'Âmbar e resinas', '#F8E7CC', '#EBC48A', SV('<path d="M32 8c9 13 15 21 15 30a15 15 0 0 1-30 0c0-9 6-17 15-30z"/><path d="M25 40a8 8 0 0 0 6 7"/>')],
    ['oud', 'Oud e incenso', '#ECE2EA', '#CDB6C8', SV('<path d="M16 58l22-22M38 36l4-4"/><path d="M44 28c4-4-2-7 2-11s-2-7 2-11M36 26c3-3-1-6 2-9"/>')],
    ['couro', 'Couro e tabaco', '#EADFD5', '#C7AE98', SV('<path d="M8 30h24v5a11 11 0 0 1-11 11h-2A11 11 0 0 1 8 35z"/><path d="M32 33h14l8-6"/><path d="M16 24c-2-3 2-5 0-8M24 24c-2-3 2-5 0-8"/>')],
    ['aromatico', 'Lavanda e ervas', '#ECE7F4', '#CFC3E6', SV('<path d="M32 58V22"/><ellipse cx="32" cy="12" rx="3" ry="4"/><ellipse cx="27" cy="19" rx="3" ry="4"/><ellipse cx="37" cy="19" rx="3" ry="4"/><ellipse cx="27" cy="27" rx="3" ry="4"/><ellipse cx="37" cy="27" rx="3" ry="4"/><path d="M32 46c-7 0-11-4-12-9 6 0 11 3 12 9zM32 50c6 0 10-4 11-8-5 0-10 3-11 8z"/>')],
    ['atalcado', 'Roupa limpa', '#EEF2F5', '#D5DEE5', SV('<circle cx="26" cy="34" r="12"/><circle cx="44" cy="22" r="7"/><circle cx="46" cy="44" r="5"/><path d="M19 29a7 7 0 0 1 6-5M40 19a4 4 0 0 1 3-2"/>')]
  ];
  var QZQ = {
    dia: ['Dia a dia', '#FBF0D9', '#F1DCA9', SV('<path d="M8 44h48"/><path d="M18 44a14 14 0 0 1 28 0"/><path d="M32 18v6M14 26l4 4M50 26l-4 4M8 36h4M52 36h4"/><path d="M14 52h36"/>')],
    trabalho: ['Trabalho', '#E9EDF1', '#C9D3DD', SV('<rect x="10" y="22" width="44" height="30" rx="4"/><path d="M24 22v-5a3 3 0 0 1 3-3h10a3 3 0 0 1 3 3v5M10 34h44M30 34v4h4v-4"/>')],
    noite: ['Noite e festa', '#E4E1EE', '#B9B2D3', SV('<path d="M38 10a20 20 0 1 0 16 28A16 16 0 0 1 38 10z"/><path d="M16 14v6M13 17h6M50 50v4M48 52h4"/>')],
    encontro: ['Encontro', '#F6E1E3', '#E6B9BE', SV('<path d="M14 10h14l-1 10a6 6 0 0 1-12 0zM21 26v20M15 46h12M36 10h14l-1 10a6 6 0 0 1-12 0zM43 26v20M37 46h12"/><path d="M32 54c-3-3-6-4-6-7a3 3 0 0 1 6-1 3 3 0 0 1 6 1c0 3-3 4-6 7z"/>')],
    calor: ['Calor', '#FCE7D3', '#F4C29A', SV('<circle cx="32" cy="30" r="10"/><path d="M32 8v6M32 46v6M10 30h6M48 30h6M16 14l4 4M48 14l-4 4M16 46l4-4M48 46l-4-4"/><path d="M14 58c3-2 5-2 8 0s5 2 8 0 5-2 8 0 5 2 8 0"/>')],
    frio: ['Frio', '#E6EFF6', '#C2D6E8', SV('<path d="M32 8v48M11 20l42 24M11 44l42-24"/><path d="M26 12l6 6 6-6M26 52l6-6 6 6M10 28l8 0-4-7M54 36l-8 0 4 7M10 36l8 0-4 7M54 28l-8 0 4-7"/>')]
  };
  function quadros(lst, ac, multi) {   // lst: [[valor, nome, cor1, cor2, desenho, legenda]]
    return '<div class="lbcn-qz">' + lst.map(function (x) {
      return '<button type="button" class="lbcn-qt" data-a="' + ac + '" data-v="' + esc(x[0]) + '"' + (multi ? ' aria-pressed="false"' : '') + ' style="--q1:' + x[2] + ';--q2:' + x[3] + '">' + x[4] + '<b>' + esc(x[1]) + '</b>' + (x[5] ? '<small>' + esc(x[5]) + '</small>' : '') + '</button>';
    }).join('') + (multi ? '<button type="button" class="lbcn-ok" data-a="' + ac + '-ok" disabled>Continuar</button>' : '') + '</div>';
  }
  function quizEst() { return quadros(QZE.map(function (q) { return [q[0], q[1], q[2], q[3], q[4], ESTK[q[0]][1].replace(/,.*/, '').toLowerCase()]; }), 'est', true); }
  function quizQdo() { return quadros(QDO.map(function (q) { var z = QZQ[q[0]]; return [q[0], z[0], z[1], z[2], z[3], '']; }), 'quando'); }
  // frasco lacrado primeiro (pedido do Nevander, 06/12/2026): as faixas de valor são de frasco; decant só quando o cliente quer provar
  var TETOS = [[300, 'Até R$ 300'], [500, 'Até R$ 500'], [1000, 'Até R$ 1.000'], [0, 'Sem limite']];
  var TETOS_DEC = [[50, 'Até R$ 50 por decant'], [100, 'Até R$ 100 por decant'], [0, 'Sem limite']];
  var DECANT = 'O decant é uma porção do perfume original, retirada do frasco com seringa ou pipeta descartável e colocada em um frasco de vidro novo, com borrifador e etiqueta.';
  var DECANT_PRA = 'É o jeito de conhecer o perfume na sua pele por vários dias, levar na bolsa ou ter vários estilos gastando menos.';
  var BORR = { 5: 90, 10: 180, 30: 550 };           // o mesmo rendimento do guia do decant da loja
  // notas: [raízes (sem acento), o que ela faz, estilos em que conta]
  var NOTAS = [
    [['bergamota'], 'cítrica e levemente floral; dá a largada limpa e elegante', ['fresco']],
    [['limao', 'lima', 'cidra', 'yuzu', 'litsea', 'citricos'], 'cítrico bem vivo; traz energia e sensação de banho tomado', ['fresco']],
    [['toranja', 'grapefruit', 'pomelo'], 'cítrico amarguinho; dá um frescor moderno, meio esportivo', ['fresco']],
    [['laranja', 'tangerina', 'mandarina', 'clementina'], 'cítrico doce e suculento; deixa a abertura alegre e fácil de gostar', ['fresco', 'frutado']],
    [['flor de laranjeira', 'neroli'], 'flor de laranjeira: fresca e luminosa, com cheiro de roupa clara e pele limpa', ['floral', 'fresco']],
    [['petitgrain'], 'folha da laranjeira: verde e cítrica, dá um frescor seco e elegante', ['fresco', 'aromatico']],
    [['abacaxi'], 'fruta suculenta e levemente ácida; dá o brilho frutado dos masculinos modernos', ['frutado']],
    [['maca'], 'fruta crocante e fresca; deixa a abertura jovem e limpa', ['frutado']],
    [['pera'], 'fruta doce e aguada; suaviza e deixa o perfume delicado', ['frutado']],
    [['pessego', 'damasco', 'nectarina'], 'fruta aveludada; dá maciez e um doce de pele', ['frutado']],
    [['groselha', 'cassis'], 'fruta escura e ácida, com um toque verde; dá profundidade ao frutado', ['frutado']],
    [['framboesa', 'morango', 'frutas vermelhas', 'cereja', 'amora'], 'frutas vermelhas; doce alegre, de bala e geleia', ['frutado', 'doce']],
    [['ameixa', 'frutas secas', 'tamara', 'passas'], 'fruta madura e escura; deixa o perfume denso e licoroso', ['frutado', 'doce']],
    [['figo'], 'verde e leitoso ao mesmo tempo; dá um ar mediterrâneo e sofisticado', ['frutado']],
    [['coco'], 'cremoso e solar; lembra praia e pele bronzeada', ['doce', 'frutado']],
    [['manga', 'maracuja', 'lichia', 'melao', 'melancia', 'tropicais', 'pitaia', 'goiaba', 'banana'], 'fruta tropical; traz clima de verão e suco gelado', ['frutado']],
    [['cardamomo'], 'especiaria fresca; dá um arrepio frio e sofisticado na abertura', ['especiado']],
    [['pimenta-rosa', 'pimenta rosa'], 'especiaria leve e frutada; faz a abertura brilhar sem arder', ['especiado']],
    [['pimenta'], 'especiaria seca e picante; dá energia e um toque de atitude', ['especiado']],
    [['gengibre'], 'picante e fresco ao mesmo tempo; acorda o perfume', ['especiado', 'fresco']],
    [['canela'], 'especiaria quente e doce; aquece e dá clima de inverno', ['especiado', 'doce']],
    [['noz-moscada', 'noz moscada'], 'especiaria quente e seca; dá corpo e uma elegância clássica', ['especiado']],
    [['acafrao'], 'especiaria nobre, com cheiro de couro e mel; assinatura dos árabes de luxo', ['especiado', 'couro']],
    [['cravo'], 'quente e levemente medicinal; reforça o lado especiado', ['especiado']],
    [['cominho', 'alcaravia', 'coentro', 'especiarias', 'notas especiadas'], 'especiarias secas; dão calor e um toque de pele', ['especiado']],
    [['anis', 'alcacuz'], 'doce anisado, de bala escura; dá mistério', ['especiado', 'doce']],
    [['lavanda', 'lavandim'], 'erva limpa e calmante; é a base do estilo barbearia', ['aromatico']],
    [['salvia'], 'erva seca e levemente salgada; dá um frescor adulto', ['aromatico']],
    [['hortela', 'menta'], 'frescor gelado; sensação de limpeza imediata', ['fresco', 'aromatico']],
    [['alecrim', 'manjericao', 'tomilho', 'artemisia', 'estragao', 'zimbro', 'absinto', 'davana', 'notas aromaticas'], 'ervas aromáticas; deixam o perfume verde, seco e com cara de limpo', ['aromatico']],
    [['geranio'], 'flor com cheiro de folha e de rosa; dá frescor e limpeza ao coração do perfume', ['floral', 'aromatico']],
    [['notas verdes', 'folha de violeta', 'acorde verde', 'galbano', 'ruibarbo'], 'cheiro de folha amassada; dá naturalidade e frescor', ['fresco']],
    [['cha', 'mate'], 'leve e seco; passa calma e elegância', ['fresco']],
    [['jasmim'], 'flor branca intensa; dá sensualidade e volume ao coração do perfume', ['floral']],
    [['rosa'], 'a flor mais clássica; dá romantismo e elegância, da fresca à densa', ['floral']],
    [['lirio', 'muguet'], 'flor limpa, com cheiro de sabonete fino; deixa o perfume leve', ['floral']],
    [['tuberosa'], 'flor branca cremosa e marcante; dá presença e glamour', ['floral']],
    [['ylang'], 'flor tropical cremosa; adoça e amacia', ['floral']],
    [['iris', 'orris'], 'atalcada e elegante; dá o efeito de maquiagem e talco fino', ['atalcado', 'floral']],
    [['violeta'], 'flor atalcada e levemente doce; dá delicadeza', ['atalcado', 'floral']],
    [['heliotropio'], 'flor com cheiro de amêndoa e talco; deixa o perfume fofo e aconchegante', ['atalcado', 'doce']],
    [['peonia', 'fresia', 'magnolia', 'ciclamen', 'jacinto', 'lotus'], 'flor fresca e arejada; deixa o perfume leve', ['floral']],
    [['gardenia', 'flores brancas', 'frangipani', 'madressilva', 'orquidea', 'mimosa', 'osmanthus', 'narciso', 'notas florais'], 'flores; dão feminilidade e maciez ao coração do perfume', ['floral']],
    [['sandalo'], 'madeira cremosa e macia; dá conforto e deixa o fundo aveludado', ['amadeirado']],
    [['cedro'], 'madeira seca, de lápis apontado; dá estrutura e um ar limpo', ['amadeirado']],
    [['vetiver'], 'raiz terrosa e seca; elegante, dá cara de perfume caro', ['amadeirado']],
    [['patchouli'], 'folha terrosa e úmida; dá profundidade e segura o doce para não enjoar', ['amadeirado']],
    [['oud', 'agarwood'], 'madeira resinosa rara, intensa e um pouco animal; é a alma da perfumaria árabe', ['oud', 'amadeirado']],
    [['guaiac'], 'madeira defumada e adocicada; dá um fundo quente', ['amadeirado', 'couro']],
    [['cashmer', 'caxemira'], 'madeira macia, com toque de pele; sensação de cashmere', ['amadeirado', 'atalcado']],
    [['betula'], 'madeira defumada, com cheiro de couro e fogueira', ['couro', 'amadeirado']],
    [['cipreste', 'pinho', 'abeto', 'conifera', 'cipriol'], 'madeira de floresta; fresca e resinosa', ['amadeirado', 'aromatico']],
    [['musgo'], 'úmido e terroso; dá aquele fundo clássico e elegante dos perfumes antigos', ['amadeirado']],
    [['madeira', 'amadeirad', 'akigalawood', 'pau-rosa', 'mogno', 'carvalho', 'teca', 'palo santo'], 'madeiras; dão sustentação e deixam o perfume mais seco e duradouro', ['amadeirado']],
    [['ambroxan', 'ambar-cinz', 'ambar cinz', 'ambar-gris', 'ambar gris', 'ambrofix', 'ambar mineral'], 'âmbar mineral e limpo; dá projeção e aquele rastro moderno que fica no ar', ['ambar', 'atalcado']],
    [['ambar'], 'resina quente e adocicada; dá o calor e o abraço dos perfumes orientais', ['ambar']],
    [['almiscar', 'musk', 'ambret'], 'cheiro de pele limpa; arredonda tudo e faz o perfume durar', ['atalcado']],
    [['benjoim'], 'resina doce, entre baunilha e caramelo; deixa o fundo cremoso', ['ambar', 'doce']],
    [['ladano', 'labdanum', 'laudano'], 'resina escura e quente; dá profundidade de âmbar e couro', ['ambar', 'couro']],
    [['incenso', 'olibano'], 'resina defumada, de cerimônia; dá mistério e seriedade', ['ambar', 'couro']],
    [['mirra', 'opopanax', 'opoponax', 'elemi', 'balsamo'], 'resina balsâmica; quente e levemente medicinal', ['ambar']],
    [['couro', 'camurca', 'suede'], 'cheiro de couro; dá atitude e sofisticação', ['couro']],
    [['tabaco'], 'folha de tabaco doce e seca; quente, lembra charuto fino e mel', ['couro']],
    [['baunilha'], 'doce cremoso e aconchegante; é o que deixa o perfume gostoso na pele por horas', ['baunilha', 'doce']],
    [['fava tonka', 'fava-tonka', 'tonka', 'cumarina'], 'doce amendoado, entre baunilha e canela; aquece e chama elogio', ['doce', 'baunilha']],
    [['caramelo', 'toffee', 'acucar', 'algodao-doce', 'marshmallow', 'chantilly', 'gourmand'], 'doce de confeitaria; chamativo e viciante', ['doce']],
    [['praline', 'amendoa', 'avela', 'pistache', 'castanha'], 'doce de castanhas; cremoso e quase comestível', ['doce']],
    [['mel'], 'doce denso e quente; dá um brilho dourado', ['doce']],
    [['cacau', 'chocolate'], 'amargo e doce ao mesmo tempo; escurece e encorpa o perfume', ['doce']],
    [['cafe'], 'torrado e amargo; dá energia e faz contraste com o doce', ['doce', 'especiado']],
    [['rum', 'conhaque', 'uisque', 'licor', 'champanhe', 'vinho'], 'nota de bebida; dá calor e um ar de festa', ['doce', 'especiado']],
    [['leite'], 'cremoso e macio; arredonda o doce', ['doce']],
    [['marinh', 'aquatic', 'oceanic', 'ozonic', 'sal'], 'brisa do mar; frescor limpo e levemente salgado', ['fresco']],
    [['aldeido'], 'efeito de roupa limpa e champanhe; dá brilho e um ar clássico', ['fresco', 'atalcado']],
    [['notas frutadas', 'frutas'], 'frutas; deixam o perfume suculento e alegre', ['frutado']]
  ];
  var CAMADA = [['Saída', 'os primeiros minutos'], ['Coração', 'a personalidade do perfume'], ['Fundo', 'o que fica na pele e na roupa']];

  /* ---------------- utilidades ---------------- */
  function sa(s) { return String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); }
  function uso(ev) { try { if (w.__lbUso) w.__lbUso(ev); } catch (e) {} }      // contador de uso (v2.js, 07/12/2026)
  function vaiFim() { uso('fim:' + (E && E.modo ? String(E.modo).replace(/[^a-z_]/g, '').slice(0, 20) || 'outro' : 'outro')); location.href = FIM; }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function brl(v) { return 'R$ ' + Number(v).toFixed(2).replace('.', ',').replace(/\B(?=(\d{3})+(?!\d))/g, '.'); }
  function lista(a) { return a.length < 2 ? (a[0] || '') : a.slice(0, -1).join(', ') + ' e ' + a[a.length - 1]; }
  function nota(n) {
    var s = sa(n).replace(/-/g, ' '), s2 = sa(n);
    for (var i = 0; i < NOTAS.length; i++) for (var j = 0; j < NOTAS[i][0].length; j++) {
      var r = NOTAS[i][0][j];
      if (r.length <= 4 ? new RegExp('(^|[^a-z])' + r + '([^a-z]|$)').test(s2) || new RegExp('(^|[^a-z])' + r + '([^a-z]|$)').test(s) : s.indexOf(r.replace(/-/g, ' ')) >= 0 || s2.indexOf(r) >= 0) return NOTAS[i];
    }
    return null;
  }
  function foto(p, t) { return FOTO + (t || '300x300') + (p.f.charAt(0) === '/' ? p.f : '/278/278816/produto/' + p.i + '/' + p.f); }
  function rende(ml) { return BORR[ml] || Math.round(ml * 18 / 10) * 10; }
  function frascos(p) { return p.s.filter(function (s) { return !s[2]; }); }
  function decs(p) { return p.s.filter(function (s) { return s[2]; }); }
  function modoDec() { return E.modo === 'provar' || !!E.dec; }
  function minFr(p) { var f = frascos(p); return f.length ? Math.min.apply(null, f.map(function (s) { return s[1]; })) : 0; }
  // foto do tamanho: decant com a foto do próprio anúncio (lida na página do perfume); frasco com a foto principal
  function fotoTam(p, s, t) { var v = VIVO[p.i], f = s && s[2] && v && v.fotos && v.fotos[s[3]]; return f ? FOTO + (t || '300x300') + f : foto(p, t); }
  function nomeC(p) { return (p.m ? p.m + ' ' : '') + p.n; }

  /* ---------------- dados ---------------- */
  function carrega(cb) {
    if (D) { cb(D); return; }
    if (pedido) { pedido.push(cb); return; }
    pedido = [cb];
    var urls = [BASE + 'concierge/base.json', BASE.replace('//cdn.', '//fastly.') + 'concierge/base.json'];
    (function tenta() {
      var u = urls.shift();
      if (!u) { var f = pedido; pedido = null; f.forEach(function (c) { c(null); }); return; }
      fetch(u).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (b) {
        b.itens.forEach(function (p) {
          p.fams = p.fa.map(function (i) { return b.fam[i][0]; });
          p.ac = {}; p.a.forEach(function (x) { p.ac[b.ac[x[0]]] = x[1]; });
          p.notas = p.nt.map(function (c) { return c.map(function (i) { return b.nl[i]; }); });
          p.min = Math.min.apply(null, p.s.map(function (s) { return s[1]; }));
          p.min0 = minFr(p) || p.min;                // valor de referência para a "mesma pegada", antes da conferência ao vivo
          p.busca = sa(p.m + ' ' + p.n);
          POR[p.i] = p; p.s.forEach(function (x) { VAR[x[3]] = [p, x]; });
        });
        D = b; var f = pedido; pedido = null; f.forEach(function (c) { c(D); });
      }).catch(tenta);
    })();
  }
  function detalhe(id, cb) {
    var urls = [BASE + 'concierge/p/' + id + '.json', BASE.replace('//cdn.', '//fastly.') + 'concierge/p/' + id + '.json'];
    (function tenta() {
      var u = urls.shift(); if (!u) { cb(null); return; }
      fetch(u).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(cb).catch(tenta);
    })();
  }

  /* ---------------- estoque conferido na hora ----------------
     A base é atualizada várias vezes por dia, mas quem manda é a página do perfume: antes de indicar, o concierge
     olha nela quais tamanhos estão à venda agora e por quanto. Tamanho sem estoque some; perfume sem nenhum tamanho
     à venda dá lugar ao próximo da lista. Se a página não responder, vale a base (não trava a conversa). */
  var VIVO = {};
  function aoVivo(p, cb) {
    if (VIVO[p.i]) { cb(VIVO[p.i]); return; }
    fetch(p.u, { credentials: 'same-origin' }).then(function (r) { if (!r.ok) throw 0; return r.text(); }).then(function (h) {
      var doc = new DOMParser().parseFromString(h, 'text/html'), bl = doc.querySelectorAll('.acoes-produto[data-produto-id]'), tem = {}, vistos = 0, mudou = false, fotos = {}, gi = {};
      try { var mg = h.match(/produto_grades_imagens\s*=\s*(\{[^}]*\})/); if (mg) gi = JSON.parse(mg[1].replace(/(\d+)\s*:/g, '"$1":')); } catch (e) { gi = {}; }
      [].forEach.call(bl, function (b) {
        var id = b.getAttribute('data-produto-id'), v = b.getAttribute('data-variacao-id'), pr = b.querySelector('[data-sell-price]');
        if (!v && bl.length > 1) return;
        tem[id] = { ok: v ? b.classList.contains('disponivel') : !b.classList.contains('indisponivel'), p: pr ? parseFloat(pr.getAttribute('data-sell-price')) : 0 };
        var im = v && gi[v] && gi[v][0] && doc.querySelector('[data-imagem-id="' + gi[v][0] + '"]'), u = im && (im.getAttribute('data-imagem-grande') || '').match(/cdn\.awsli\.com\.br\/[^/]+(\/.+)$/);
        if (u) fotos[id] = u[1];
      });
      p.s.forEach(function (x) { if (tem[x[3]]) vistos++; });
      if (!vistos) { VIVO[p.i] = { ok: true, conf: false, fotos: fotos }; cb(VIVO[p.i]); return; }      // página fora do padrão: fica com a base
      var antes = p.s.length, frAntes = frascos(p).length;
      p.s = p.s.filter(function (x) { return !tem[x[3]] || tem[x[3]].ok; });
      p.s.forEach(function (x) { var t = tem[x[3]]; if (t && t.p > 0 && Math.abs(t.p - x[1]) > 0.004) { if (x[4] && x[4] <= t.p) x.length = 4; x[1] = t.p; mudou = true; } });
      if (p.s.length !== antes) mudou = true;
      if (p.s.length) p.min = Math.min.apply(null, p.s.map(function (x) { return x[1]; }));
      VIVO[p.i] = { ok: p.s.length > 0, conf: true, mudou: mudou, fotos: fotos, frEsg: frAntes > 0 && !frascos(p).length }; cb(VIVO[p.i]);
    }).catch(function () { cb({ ok: true, conf: false }); });
  }

  /* ---------------- o raciocínio ---------------- */
  function forcaEstilo(p, k) {
    var e = ESTK[k], pos = -1, forca = 0;
    for (var i = 0; i < p.fams.length; i++) if (e[2].indexOf(p.fams[i]) >= 0) { pos = i; break; }
    e[3].forEach(function (a) { if (p.ac[a] > forca) forca = p.ac[a]; });
    return (pos >= 0 ? 40 + Math.max(0, 12 - pos * 4) : 0) + forca * 0.5;
  }
  function parecido(p, q) {
    var a = 0, b = 0, k;
    for (k in p.ac) { a += Math.min(p.ac[k], q.ac[k] || 0); b += Math.max(p.ac[k], q.ac[k] || 0); }
    for (k in q.ac) if (!(k in p.ac)) b += q.ac[k];
    return b ? a / b : 0;
  }
  function pontua(p) {
    if (!p.s.length || (VIVO[p.i] && !VIVO[p.i].ok)) return -1;
    if (E.quem && p.g !== 'U' && p.g !== E.quem) return -1;
    if (!modoDec() && !frascos(p).length) return -1;                       // frasco lacrado primeiro
    if (E.teto && (modoDec() ? p.min : minFr(p)) > E.teto) return -1;
    if (E.tipo && p.t !== E.tipo) return -1;
    if (modoDec() && !decs(p).length) return -1;
    if (E.ref && E.ref === p.i) return -1;
    var s = 10, q = QDOK[E.quando];
    E.est.forEach(function (k) { var f = forcaEstilo(p, k); s += f; if (f < 20) s -= 30; });
    if (q) {
      var bate = q[2].some(function (i) { return p.o.indexOf(i) >= 0; });
      s += bate ? 34 : -22;
      if (E.quando === 'trabalho') { if (p.j >= 4 || p.o.indexOf(3) >= 0) s -= 26; if (p.j === 3 || p.j === 2) s += 8; }
      if (E.quando === 'encontro') s += Math.min(18, ((p.ac['doce'] || 0) + (p.ac['âmbar'] || 0) + (p.ac['baunilha'] || 0)) / 12);
      if (E.quando === 'noite' && p.j >= 4) s += 8;
      if (E.quando === 'calor' && p.o.indexOf(5) >= 0 && p.o.indexOf(4) < 0) s -= 14;
    }
    if (E.pres === 1) s += p.j && p.j <= 2 ? 16 : (p.j >= 4 ? -18 : 0);
    if (E.pres === 3) s += p.j >= 4 || p.o.indexOf(3) >= 0 ? 16 : (p.j && p.j <= 2 ? -14 : 0);
    if (E.longa) s += p.o.indexOf(6) >= 0 ? 14 : -6;
    if (E.ref && POR[E.ref]) s += parecido(p, POR[E.ref]) * 90;
    if (E.modo === 'presente') { s += p.o.indexOf(1) >= 0 ? 14 : 0; if (E.estiloP !== 'marcante' && p.o.indexOf(3) >= 0) s -= 8; }
    if (E.quem && p.g === E.quem) s += 12;
    s += (p.x || 3) * 1.5 + Math.min(p.s.length, 4);
    return s;
  }
  function escolhe() {
    var l = [];
    D.itens.forEach(function (p) { var s = pontua(p); if (s >= 0) l.push([s, p]); });
    l.sort(function (a, b) { return b[0] - a[0] || a[1].min - b[1].min; });
    return l;
  }
  /* ---------------- NA MESMA PEGADA (06/12/2026) ----------------
     Pedido do Nevander: perfume que esgotou não vira "peça outra opção". Na hora entra outro à venda com a mesma pegada
     (mesmos acordes e notas, mesmo público, frasco lacrado primeiro, valor parecido) para o cliente já fechar a compra.
     Vale nos cartões do concierge (regras e IA) e na página do perfume esgotado (pegadaPagina, chamada pelo v2.js). */
  function nn(x) { return sa(x).replace(/[^a-z ]/g, ' ').replace(/\s+/g, ' ').trim(); }
  function mesmaNota(a, b) { a = nn(a); b = nn(b); return a === b || (a.length > 4 && b.length > 4 && (a.indexOf(b) >= 0 || b.indexOf(a) >= 0)); }
  function emComum(f, q) {                         // notas do f que o q também tem: fundo e coração primeiro
    var out = [];
    [2, 1, 0].forEach(function (ci) { (f.notas[ci] || []).forEach(function (n) { if (out.length < 3 && q.notas.some(function (c) { return c.some(function (m) { return mesmaNota(n, m); }); }) && !out.some(function (o) { return mesmaNota(o, n); })) out.push(n); }); });
    return out;
  }
  function pegaNotas(f, q) {                       // 0 a 1: quanto da pirâmide do f aparece no q (fundo pesa mais)
    var W = [1, 1.5, 2], tot = 0, ok = 0;
    f.notas.forEach(function (cam, ci) { cam.forEach(function (n) { var hit = 0; tot += W[ci]; q.notas.forEach(function (c2, cj) { c2.forEach(function (m) { if (mesmaNota(n, m)) hit = Math.max(hit, cj === ci ? 1 : 0.7); }); }); ok += W[ci] * hit; }); });
    return tot ? ok / tot : 0;
  }
  function pegada(f, n, fora, filtro) {
    var dec = modoDec(), ref = f.min0 || (f.s ? (minFr(f) || f.min) : 0), temAc = f.ac && Object.keys(f.ac).length, l = [];
    D.itens.forEach(function (q) {
      if (q.i === f.i || (fora && fora[q.i]) || !q.s.length || (VIVO[q.i] && !VIVO[q.i].ok)) return;
      if (f.g && f.g !== 'U' && q.g !== 'U' && q.g !== f.g) return;
      if (E.quem && q.g !== 'U' && q.g !== E.quem) return;
      if (E.tipo && q.t !== E.tipo) return;
      if (!dec && !frascos(q).length) return;          // frasco lacrado primeiro
      var pq = dec ? q.min : minFr(q);
      if (E.teto && pq > E.teto) return;
      if (filtro && !filtro(q)) return;
      var s = temAc ? parecido(f, q) * 60 + pegaNotas(f, q) * 30 : pegaNotas(f, q) * 80;
      if (f.fams && f.fams.length && q.fams.length) s += (f.fams[0] === q.fams[0] ? 8 : 0) + f.fams.slice(0, 3).filter(function (x) { return q.fams.indexOf(x) >= 0; }).length * 2;
      if (f.t && q.t === f.t) s += 3;
      if (f.g && q.g === f.g) s += 3;
      if (ref && pq) { var r = pq / ref; s -= r > 1.8 ? 25 : r > 1.35 ? 8 : 0; }
      s += (q.x || 3) * 0.5;
      l.push([s, q]);
    });
    l.sort(function (a, b) { return b[0] - a[0]; });
    return l.slice(0, n || 3).map(function (x) { return x[1]; });
  }
  function porquePegada(f, q) {
    var c = emComum(f, q), ac = Object.keys(q.ac).filter(function (k) { return k && f.ac && f.ac[k] >= 40 && q.ac[k] >= 40; }).sort(function (a, b) { return q.ac[b] - q.ac[a]; }).slice(0, 2);
    if (c.length >= 2) return 'Mesma pegada: ' + lista(c);
    if (ac.length) return 'Mesmo clima ' + lista(ac) + (c.length ? ', com ' + c[0] : '');
    return c.length ? 'Também tem ' + c[0] : 'Mesmo estilo';
  }
  function jaNaConversa() { var o = {}; if (CONV) [].forEach.call(CONV.querySelectorAll('[data-id]'), function (a) { o[a.getAttribute('data-id')] = 1; }); return o; }
  // troca o cartão do perfume que esgotou pelo da mesma pegada (e confere o estoque dele também)
  function trocaPegada(p, art, caixa, ia, soFrasco, vez) {
    var q = (vez || 0) < 4 ? pegada(p, 1, jaNaConversa())[0] : null;
    if (!q) {
      if (ia) { var av = d.createElement('p'); av.className = 'lbcn-mi lbcn-acab'; av.textContent = 'O ' + nomeC(p) + ' acabou de esgotar. Peça outra opção aqui embaixo.'; art.parentNode.replaceChild(av, art); }
      else art.parentNode.removeChild(art);
      return;
    }
    var t = d.createElement('div'); t.innerHTML = cartao(q, ia, { de: p, fr: soFrasco }); var novo = t.firstChild;
    art.parentNode.replaceChild(novo, art);
    confere(q, caixa, ia, { de: p, fr: soFrasco, vez: (vez || 0) + 1 });
  }
  function tamanhoIdeal(p, ia) {  // frasco lacrado (o maior que cabe no valor); no modo decant, o menor decant que cabe
    if (!p.s.length) return [0, 0, 0, ''];
    if (ia && MLIA[p.i]) { var m = p.s.filter(function (s) { return s[0] === MLIA[p.i]; })[0]; if (m) return m; }
    var dec = modoDec() || DECV[p.i], lst = dec ? decs(p) : frascos(p);
    if (!lst.length) lst = p.s;
    var ok = lst.filter(function (s) { return !E.teto || s[1] <= E.teto; });
    if (!ok.length) return dec ? lst[0] : lst[lst.length - 1];
    if (dec && E.modo !== 'presente') return ok[0];
    return ok[ok.length - 1];
  }
  function borrifadas(p, qdo) {
    var T = { dia: ['8', '10', '12'], trabalho: ['6', '8', '10'], noite: ['10 a 12', '12 a 15', '15 a 18'], encontro: ['8 a 10', '10 a 12', '12 a 14'], calor: ['6', '8', '10'], frio: ['8 a 10', '10 a 12', '12 a 14'] }[qdo] || ['8', '10', '12'];
    if (p.j >= 4) return { n: T[0], por: 'ele projeta forte, então não precisa de muito' };
    if (p.j && p.j <= 2) return { n: T[2], por: 'ele é mais discreto, então dá para caprichar' };
    return { n: T[1], por: '' };
  }
  function porques(p) {
    var m = [], usadas = {};
    E.est.slice(0, 2).forEach(function (k) {
      var e = ESTK[k], cams = [[], [], []], tot = 0;
      [2, 1, 0].forEach(function (ci) { p.notas[ci].forEach(function (n) { var x = nota(n); if (x && x[2].indexOf(k) >= 0 && !usadas[n] && tot < 3) { cams[ci].push(n); usadas[n] = 1; tot++; } }); });
      var rot = ARTIGO[k].replace(/^(O|A) /, ''), art = ARTIGO[k].charAt(0);
      if (tot) {
        var partes = [];
        if (cams[0].length) partes.push(lista(cams[0]) + ' na saída');
        if (cams[1].length) partes.push(lista(cams[1]) + ' no coração');
        if (cams[2].length) partes.push(lista(cams[2]) + ' no fundo, a parte que fica horas na pele');
        m.push(art + ' <b>' + esc(rot) + '</b> que você pediu vem de ' + esc(partes.join('; ')) + '.');
      } else if (forcaEstilo(p, k) >= 40) m.push(art + ' <b>' + esc(rot) + '</b> é um dos acordes principais dele.');
    });
    if (E.ref && POR[E.ref]) {
      var comuns = []; for (var k in p.ac) if (POR[E.ref].ac[k] && p.ac[k] >= 50 && POR[E.ref].ac[k] >= 50) comuns.push(k);
      if (comuns.length) m.push('Tem a mesma linha do ' + esc(POR[E.ref].n) + ': ' + esc(lista(comuns.slice(0, 3))) + '.');
    }
    var q = QDOK[E.quando];
    if (q) {
      if (E.quando === 'trabalho') m.push(p.j && p.j <= 3 ? 'Projeção ' + (p.j <= 2 ? 'suave' : 'moderada') + ': aparece sem invadir a sala.' : 'A loja classifica como perfume para o dia a dia.');
      else if (q[2].some(function (i) { return p.o.indexOf(i) >= 0; })) m.push('A loja classifica como perfume para ' + { dia: 'o dia a dia', noite: 'a noite', encontro: 'a noite', calor: 'o calor', frio: 'o frio' }[E.quando] + '.');
    }
    if (E.modo === 'presente' && p.o.indexOf(1) >= 0) m.push('É versátil: funciona de dia e de noite, o que deixa o presente mais seguro.');
    if (p.x >= 4) m.push('Fixação ' + (p.x >= 5 ? 'muito longa' : 'longa') + (p.j ? ' e projeção ' + ['', 'bem suave', 'suave', 'moderada', 'forte', 'muito forte'][p.j] : '') + '.');
    return m.slice(0, 3);
  }

  /* ---------------- tela ---------------- */
  function monta() {
    if (EL) return;
    EL = d.createElement('div'); EL.id = 'lbcon'; EL.setAttribute('role', 'dialog'); EL.setAttribute('aria-modal', 'true'); EL.setAttribute('aria-label', 'Concierge de perfumes');
    EL.innerHTML = '<div class="lbcn-p"><header class="lbcn-h"><span class="lbcn-m" aria-hidden="true">C</span><div class="lbcn-t"><b>Concierge</b><small>@LOJABIT</small></div>' +
      '<button type="button" class="lbcn-re">Recomeçar</button><button type="button" class="lbcn-x" aria-label="Fechar o concierge"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 3l12 12M15 3L3 15"/></svg></button></header>' +
      '<div class="lbcn-c" aria-live="polite"></div>' +
      '<p class="lbcn-pv" hidden>Não escreva dados pessoais. As perguntas ficam guardadas sem identificação, para melhorar o atendimento.</p>' +
      '<div class="lbcn-sb" hidden><a class="lbcn-sbt" href="/carrinho/index"><b></b><small></small></a><a class="lbcn-sbf" href="' + FIM + '">Finalizar compra</a></div>' +
      '<form class="lbcn-f"><input type="text" autocomplete="off" enterkeyhint="send" aria-label="Escreva o que procura" placeholder="Escreva: doce para a noite até R$ 300"><button type="submit" aria-label="Enviar"><svg aria-hidden="true" width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M3 10h13M11 5l5 5-5 5"/></svg></button></form>' +
      '<div class="lbcn-d" hidden></div></div>';
    d.body.appendChild(EL);
    CONV = EL.querySelector('.lbcn-c');
    EL.querySelector('.lbcn-x').addEventListener('click', fecha);
    EL.querySelector('.lbcn-re').addEventListener('click', function () { voltar(); CONV.innerHTML = ''; E = novo(); LISTA = []; HIST = []; MLIA = {}; inicio(); });
    EL.addEventListener('click', function (ev) { if (ev.target === EL) fecha(); });
    EL.querySelector('.lbcn-f').addEventListener('submit', function (ev) {
      ev.preventDefault(); var i = EL.querySelector('.lbcn-f input'), t = i.value.trim(); if (!t) return; i.value = ''; i.blur(); eu(t); livre(t);
    });
    if (w.__lbMic) w.__lbMic(EL.querySelector('.lbcn-f'), function (t) { eu(t); livre(t); });   // perguntar por voz (v2.js)
    if (w.__lbCam) w.__lbCam(EL.querySelector('.lbcn-f'), function (f) { fotoFrasco(f); });    // foto do frasco (v2.js)
    CONV.addEventListener('click', clique);
    EL.querySelector('.lbcn-d').addEventListener('click', clique);
    EL.querySelector('.lbcn-d').addEventListener('submit', function (ev) {
      var f = ev.target; if (!f.classList || !f.classList.contains('lbcn-pf')) return;
      ev.preventDefault(); var i = f.querySelector('input'), t = i.value.trim(), id = f.getAttribute('data-id'); if (!t || !(POR[id] || OPOR[id])) return;
      i.value = ''; i.blur(); voltar(); eu(t); perguntaIA(t, id);
    });
    d.addEventListener('keydown', function (ev) { if (ev.key === 'Escape' && EL.classList.contains('ab')) { if (!EL.querySelector('.lbcn-d').hidden) voltar(); else fecha(); } });
  }
  function fecha() { EL.classList.remove('ab'); d.documentElement.classList.remove('lbcon-ab'); }
  function rola(el) { setTimeout(function () { try { el.scrollIntoView({ behavior: 'smooth', block: 'start' }); } catch (e) { CONV.scrollTop = CONV.scrollHeight; } }, 60); }
  function diz(htmlTxt, opcoes) {
    var b = d.createElement('div'); b.className = 'lbcn-b'; b.innerHTML = htmlTxt; CONV.appendChild(b);
    if (opcoes) { var o = d.createElement('div'); o.className = 'lbcn-o'; o.innerHTML = opcoes; CONV.appendChild(o); }
    rola(b); return b;
  }
  function eu(t) {
    var o = CONV.querySelectorAll('.lbcn-o'); for (var i = 0; i < o.length; i++) o[i].parentNode.removeChild(o[i]);
    var u = d.createElement('div'); u.className = 'lbcn-u'; u.textContent = t; CONV.appendChild(u);
  }
  function chips(lst, ac, multi) {   // lst: [[valor, rótulo]]
    return lst.map(function (x) { return '<button type="button" data-a="' + ac + '" data-v="' + esc(x[0]) + '"' + (multi ? ' aria-pressed="false"' : '') + '>' + esc(x[1]) + '</button>'; }).join('') +
      (multi ? '<button type="button" class="lbcn-ok" data-a="' + ac + '-ok" disabled>Continuar</button>' : '');
  }

  /* ---------------- a conversa ---------------- */
  /* ---------------- MEMÓRIA ENTRE VISITAS (06/12/2026) ----------------
     Só neste aparelho (localStorage), sem nenhum dado pessoal: o último pedido (estilos, ocasião, valor), os perfumes que
     a pessoa levou para a sacola ou pediu para entender, o perfil de gosto que a IA anotou e o maior id de produto que já
     existia (para mostrar o que chegou depois). Some sozinha em 90 dias; "Esquecer" apaga na hora. */
  var MEMK = 'lbcon_mem', NOVOS = null;
  function memLe() { try { var m = JSON.parse(localStorage.getItem(MEMK) || 'null'); if (m && Date.now() - (m.t || 0) < 90 * 864e5) return m; } catch (e) {} return null; }
  function memMuda(f) { try { var m = memLe() || { sac: [], viu: [] }; f(m); m.t = Date.now(); localStorage.setItem(MEMK, JSON.stringify(m)); } catch (e) {} }
  function memPoe(lista, id) { memMuda(function (m) { var l = m[lista] || []; l = [String(id)].concat(l.filter(function (x) { return x !== String(id); })).slice(0, 6); m[lista] = l; }); }
  function memPedido() { if (!E.est.length && !E.quando) return; memMuda(function (m) { m.E = { est: E.est, quando: E.quando, quem: E.quem, teto: E.teto, tipo: E.tipo, modo: E.modo === 'presente' ? 'presente' : 'mim', dec: E.dec ? 1 : 0, pres: E.pres, longa: E.longa }; }); }
  function memNovos() {                            // perfumes que entraram depois da última visita (uma vez por página)
    if (NOVOS) return NOVOS;
    var m = memLe(), mx = 0; D.itens.forEach(function (p) { if (+p.i > mx) mx = +p.i; });
    NOVOS = m && m.mx ? D.itens.filter(function (p) { return +p.i > m.mx && frascos(p).length; }) : [];
    memMuda(function (mm) { mm.mx = mx; });
    return NOVOS;
  }
  function memResumo(me) {
    var r = [];
    if (me.est && me.est.length) r.push(me.est.map(function (k) { return ESTK[k] ? ESTK[k][1].toLowerCase().replace(/,.*/, '') : k; }).join(' e '));
    if (me.quando && QDOK[me.quando]) r.push('para ' + QDOK[me.quando][1].toLowerCase());
    if (me.teto) r.push('até ' + brl(me.teto).replace(',00', ''));
    return r.join(', ');
  }
  function inicio() {
    var m = memLe(), novos = D ? memNovos() : [];
    if (m && (m.E || (m.sac || []).length || (m.viu || []).length)) {
      var gostou = (m.sac || []).concat(m.viu || []).map(function (i) { return POR[i]; }).filter(Boolean).filter(function (p, i, a) { return a.indexOf(p) === i; }).slice(0, 2);
      var txt = '<h2>Que bom ter você <em>de volta</em></h2><p>' + (m.E ? 'Da última vez você procurou <b>' + esc(memResumo(m.E)) + '</b>' : 'Da última vez você olhou') +
        (gostou.length ? (m.E ? ' e gostou ' : ' ') + 'do <b>' + gostou.map(function (p) { return esc(p.n); }).join('</b> e do <b>') + '</b>' : '') + '.' +
        (novos.length ? ' Desde então chegaram ' + (novos.length > 1 ? novos.length + ' perfumes novos' : 'um perfume novo') + ' na loja.' : '') + '</p>';
      var op = [];
      if (m.E) op.push(['continua', 'Continuar de onde parei']);
      if (gostou.length) op.push(['parecidos', 'Mais na pegada do ' + gostou[0].n]);
      if (novos.length && m.E) op.push(['novos', 'Ver o que chegou no meu estilo']);
      op.push(['zero', 'Começar do zero']);
      if (NATAL) op.splice(op.length - 1, 0, ['natal', 'Presente de Natal']);
      diz(txt, chips(op, 'mem').replace('data-a="mem" data-v="natal"', 'data-a="modo" data-v="natal"') + '<button type="button" class="lbcn-esq" data-a="mem" data-v="esquecer">Esquecer minhas preferências</button>');
      return;
    }
    carregaOutros();
    diz('<h2>O que você procura <em>hoje?</em></h2><p>Eu conheço os ' + (D ? D.itens.length : '') + ' perfumes à venda na loja, e também os relógios, os cremes e os body splash. Respondo em poucos toques e explico o porquê de cada indicação.</p>',
      chips((NATAL ? [['natal', 'Presente de Natal']] : []).concat([['mim', 'Um perfume para mim'], ['presente', 'Um presente'], ['provar', 'Provar antes do frasco'], ['kits', 'Kits prontos'], ['entender', 'Entender um perfume'], ['colecao', 'Completar minha coleção'], ['relogios', 'Relógios'], ['corpo', 'Cremes e body splash']]), 'modo'));    sugerePerguntas();
  }
  /* perguntas que mais fazem (20/12/2026): 4 das ~300 perguntas prontas do mordomo, sorteadas; já estão respondidas, saem na hora */
  function sugerePerguntas() {
    if (!iaLigada()) return;
    fetch(BASE + 'concierge/presets.json').then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (o) {
      var l = (o.q || []).map(function (x) { return x[1]; }).filter(function (t) { return t.length <= 44; }), esc4 = [];
      while (l.length && esc4.length < 4) esc4.push(l.splice(Math.floor(Math.random() * l.length), 1)[0]);
      if (!esc4.length || !CONV || CONV.querySelectorAll('.lbcn-u, .lbcn-eu').length) return;
      var b = d.createElement('div'); b.className = 'lbcn-o lbcn-sug';
      b.innerHTML = '<span class="lbkt-g">Perguntas que mais fazem</span>' + chips(esc4.map(function (t) { return [t, t]; }), 'iaq');
      CONV.appendChild(b);
    }).catch(function () {});
  }
  function pergunta() {
    var m = E.modo;
    if (m === 'colecao') {
      var mc = memLe(); E.passo = 1;
      diz('<p>Me conta quais perfumes você já tem, de qualquer marca, separados por vírgula. Eu vejo o que a sua coleção já cobre e qual frasco completa ela.</p>' + (mc && mc.col ? '<p class="lbcn-mi">Da última vez você me disse: ' + esc(mc.col.join(', ')) + '.</p>' : ''),
        mc && mc.col ? chips([['usar', 'Usar esta lista']], 'colv') : '');
      foca(); return;
    }
    if (m === 'entender') { diz('<p>Qual perfume você quer entender? Escreva o nome aqui embaixo, pode ser só um pedaço.</p>'); foca(); return; }
    if (m === 'presente') {
      if (!E.quem) return diz('<p>Que legal. Para quem é o presente?</p>', chips([['M', 'Para ele'], ['F', 'Para ela']], 'quem'));
      if (!E.estiloP) return diz('<p>Como é o estilo dessa pessoa?</p>', chips([['classico', 'Clássica e discreta'], ['marcante', 'Moderna e marcante'], ['doce', 'Doce e romântica'], ['fresco', 'Esportiva, gosta de frescor'], ['naosei', 'Não sei dizer']], 'estilop'));
      if (E.passo < 3) { E.passo = 3; diz('<p>Você lembra de algum perfume que ' + (E.quem === 'F' ? 'ela' : 'ele') + ' já usa ou gosta? Se lembrar, escreva o nome aqui embaixo: eu procuro na loja os que seguem a mesma linha.</p>', chips([['', 'Não lembro']], 'ref')); return; }
      if (E.passo < 4) return diz('<p>Até quanto você quer investir no presente?</p>', chips(TETOS, 'teto'));
      return resultado();
    }
    if (E.passo < 1) return diz('<p>' + (m === 'provar' ? 'Boa escolha. ' + DECANT + ' Com ele você usa o perfume por vários dias antes de decidir pelo frasco. ' : '') + 'Para começar: você prefere perfumes…</p>', chips([['M', 'Masculinos'], ['F', 'Femininos'], ['', 'Tanto faz']], 'quem'));
    if (E.passo < 2) return diz('<p>Qual destes cheiros te atrai? Toque em até dois.</p>', quizEst());
    if (E.passo < 3) return diz('<p>Para quando é esse perfume?</p>', quizQdo());
    if (E.passo < 4) return diz('<p>' + (m === 'provar' ? 'Até quanto por decant?' : 'Até quanto você quer investir no frasco?') + '</p>', chips(m === 'provar' ? TETOS_DEC : TETOS, 'teto'));
    resultado();
  }
  function resumo() {
    var r = [];
    if (E.modo === 'presente') r.push('presente ' + (E.quem === 'F' ? 'para ela' : E.quem === 'M' ? 'para ele' : ''));
    else if (E.quem) r.push(E.quem === 'F' ? 'feminino' : 'masculino');
    E.est.forEach(function (k) { r.push(ESTK[k][1].toLowerCase().replace(/,.*/, '')); });
    if (E.ref && POR[E.ref]) r.push('na linha do ' + POR[E.ref].n);
    if (E.quando) r.push(QDOK[E.quando][1].toLowerCase());
    if (E.tipo) r.push({ A: 'árabe', N: 'de nicho', I: 'importado' }[E.tipo]);
    if (E.pres) r.push(E.pres === 1 ? 'discreto' : 'marcante');
    if (E.longa) r.push('longa duração');
    if (E.teto) r.push('até ' + brl(E.teto).replace(',00', ''));
    return r.join(' · ');
  }
  var LISTA = [], VISTOS = 0, DECV = {}, DECX = 0;
  function botoesTam(p, t, mostraDec) {
    var fr = frascos(p), dc = decs(p), lst = (mostraDec || !fr.length) ? fr.concat(dc) : fr;
    return '<div class="lbcn-rs">' + lst.map(function (s) { return '<button type="button" data-a="tam" data-s="' + s[3] + '"' + (s === t ? ' aria-pressed="true"' : ' aria-pressed="false"') + '><b>' + s[0] + ' ml</b><span>' + brl(s[1]) + '</span><small>' + (s[2] ? 'decant' : 'lacrado') + '</small></button>'; }).join('') + '</div>' +
      (!mostraDec && fr.length && dc.length ? '<button type="button" class="lbcn-vd" data-a="vdec">Prefere provar antes? Ver decants</button>' : '') +
      (mostraDec && dc.length && !DECX ? '<p class="lbcn-dx">' + DECANT + ' ' + DECANT_PRA + '</p>' : '');
  }
  function rotAdd(s) { return 'Adicionar ' + (s[2] ? 'decant ' : 'frasco ') + s[0] + ' ml · ' + brl(s[1]); }
  function cartao(p, ia, pg) {
    var t = tamanhoIdeal(p, ia), mot = ia || pg ? [] : porques(p), b = borrifadas(p, E.quando), usos = Math.round(rende(t[0]) / 10);
    var mostraDec = modoDec() || !!DECV[p.i] || !!t[2];
    return '<article class="lbcn-r' + (pg ? ' lbcn-rpg' : '') + '" data-id="' + p.i + '"' + (ia ? ' data-ia="1"' : '') + '>' +
      (pg ? '<p class="lbcn-pgk"><b>Na mesma pegada do ' + esc(pg.de.n) + '</b>' + (pg.fr ? 'O frasco lacrado dele esgotou agora; este tem frasco pronto para enviar.' : 'Ele esgotou agora; este está à venda e pronto para enviar.') + '</p>' : '') +
      '<a class="lbcn-ri" href="' + esc(p.u) + '"><img loading="lazy" src="' + esc(fotoTam(p, t)) + '" alt="' + esc(nomeC(p)) + '"></a>' +
      '<div class="lbcn-rt">' + (pg ? '<span class="lbcn-pq">' + esc(porquePegada(pg.de, p)) + '</span>' : '') + '<span class="lbcn-rm">' + esc(p.m) + ' · ' + { A: 'árabe', N: 'nicho', I: 'importado' }[p.t] + '</span><h3>' + esc(p.n) + '</h3>' +
      '<p class="lbcn-rn">' + esc(lista(p.notas[0].slice(0, 2).concat(p.notas[2].slice(0, 2)).slice(0, 4))) + '</p></div>' +
      (mot.length ? '<ul class="lbcn-rq"><li class="lbcn-rk">Por que este</li>' + mot.map(function (x) { return '<li>' + x + '</li>'; }).join('') + '</ul>' : '') +
      '<p class="lbcn-rb"><b>' + b.n + ' borrifadas</b>' + (E.quando ? ' para ' + QDOK[E.quando][1].toLowerCase() : ' no dia a dia') + (b.por ? ': ' + b.por : '') + '. O de ' + t[0] + ' ml rende cerca de ' + usos + ' usos.</p>' +
      botoesTam(p, t, mostraDec) +
      '<p class="lbcn-rv"' + (VIVO[p.i] && VIVO[p.i].conf ? '' : ' hidden') + '><svg aria-hidden="true" width="14" height="14" viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M2.5 7.5l3 3 6-7"/></svg>Estoque e preço conferidos agora</p>' +
      '<div class="lbcn-ra"><button type="button" class="lbcn-add" data-a="add">' + rotAdd(t) + '</button><button type="button" class="lbcn-mais" data-a="det">Me explica este perfume</button></div></article>';
  }
  function resultado() {
    LISTA = escolhe(); VISTOS = 0; memPedido();
    if (!LISTA.length) {
      if (!modoDec() && E.teto) {                    // nenhum frasco cabe no valor: aí sim entra o decant
        var dd = E; E = JSON.parse(JSON.stringify(dd)); E.dec = 1; var temDec = escolhe().length; E = dd;
        if (temDec) { diz('<p>Com até ' + brl(E.teto).replace(',00', '') + ' o frasco lacrado desses perfumes ainda não cabe. Posso te mostrar em decant: ' + DECANT + ' ' + DECANT_PRA + '</p>', chips([['dec', 'Ver em decant'], ['teto', 'Mudar o valor'], ['zap', 'Falar com a loja']], 'ajuste')); return; }
      }
      diz('<p>Com tudo isso junto eu não achei nenhum perfume à venda. Posso tirar o limite de valor ou trocar o estilo.</p>', chips([['teto', 'Tirar o limite de valor'], ['est', 'Trocar o estilo'], ['zap', 'Falar com a loja']], 'ajuste'));
      return;
    }
    // MORDOMO também no caminho dos botões (20/12/2026): com a IA ligada, as escolhas viram um pedido ao mordomo, que traz
    // 3 caminhos explicados; se a IA falhar, aparece a lista de sempre
    if (iaLigada() && !modoDec() && (E.modo === 'mim' || E.modo === 'presente') && VISTOS === 0) {
      var pedido = 'Perfume ' + resumo().replace(/ · /g, ', ');
      perguntaIA(pedido, '', function () { listaLocal(); });
      return;
    }
    listaLocal();
  }
  function listaLocal() {
    var bons = LISTA.filter(function (x) { return x[0] >= LISTA[0][0] * 0.6; }).length;
    diz('<p class="lbcn-res"><small>' + esc(resumo()) + '</small>Olhei os ' + D.itens.length + ' perfumes da loja e ' + (bons > 1 ? bons + ' combinam bem' : 'um combina bem') + ' com o que você pediu. ' + (bons > 3 ? 'Estes três são os que mais batem:' : 'Veja:') + '</p>');
    mais();
  }
  function mais() {
    var lote = LISTA.slice(VISTOS, VISTOS + 3); VISTOS += lote.length;
    var b = d.createElement('div'); b.className = 'lbcn-rl'; b.innerHTML = lote.map(function (x) { return cartao(x[1]); }).join(''); CONV.appendChild(b);
    lote.forEach(function (x) { confere(x[1], b); });
    var op = [];
    if (E.modo === 'presente' && (E.natal || NATAL)) op.push(['natalfr', 'Chega antes do Natal?'], ['cartao', 'Escrever a mensagem do cartão']);
    else if (E.modo === 'presente') op.push(['cartao', 'Escrever a mensagem do cartão']);
    if (E.modo === 'presente' && VISTOS <= 3) { if (E.quem !== 'F') op.push(['orel', 'Ou um relógio de presente']); op.push(['ocorpo', 'Completar com creme ou body splash']); }
    if (lote.length >= 2) op.push(['cmp', 'Comparar lado a lado']);
    if (LISTA.filter(function (x) { return decs(x[1]).length; }).length >= 3) op.push(['kitdesc', modoDec() ? 'Levar os 3 num kit (' + descDec(3) + '% off)' : 'Provar os 3 primeiro (kit de decants)']);
    if (VISTOS < LISTA.length && VISTOS < 12) op.push(['mais', 'Ver mais três']);
    if (!modoDec()) op.push(['dec', 'Prefiro provar antes (decant)']);
    op.push(['est', 'Trocar o estilo'], ['quando', 'Trocar a ocasião'], ['teto', 'Mudar o valor']);
    var o = d.createElement('div'); o.className = 'lbcn-o'; o.innerHTML = chips(op, 'ajuste').replace('data-a="ajuste" data-v="cmp"', 'data-a="cmp" data-v="cmp"').replace('data-a="ajuste" data-v="kitdesc"', 'data-a="kitdesc" data-v="kitdesc"'); CONV.appendChild(o);
    var rs = CONV.querySelectorAll('.lbcn-res'); rola(VISTOS <= 3 && rs.length ? rs[rs.length - 1] : b);
  }
  function confere(p, caixa, ia, pg) {
    aoVivo(p, function (r) {
      var art = caixa.querySelector('[data-id="' + p.i + '"]'); if (!art) return;
      // esgotou (ou, fora do modo decant, esgotou o frasco lacrado): entra na hora um da mesma pegada
      var querDec = modoDec() || DECV[p.i] || (ia && MLIA[p.i] && MLIA[p.i] <= 30);
      if (!r.ok || (r.frEsg && !querDec)) { trocaPegada(pg ? pg.de : p, art, caixa, ia, r.ok, pg ? pg.vez : 0); return; }
      if (r.mudou) { var t2 = d.createElement('div'); t2.innerHTML = cartao(p, ia, pg); art.parentNode.replaceChild(t2.firstChild, art); }
      else { if (r.conf) { var selo = art.querySelector('.lbcn-rv'); if (selo) selo.hidden = false; } trocaFoto(art, p); }
    });
  }
  /* ---------------- DIRETO PARA A SACOLA E A FINALIZAÇÃO (06/12/2026) ----------------
     Pedido do Nevander: "mais fácil mandar direto para o carrinho e fechar por lá, quanto menos msgs no meu WhatsApp melhor".
     - poe(): coloca a variação na sacola da loja (o mesmo endereço do botão Comprar) e atualiza a barra;
     - barra da sacola acima do campo de texto: itens, total já com o desconto dos decants (o da própria loja), quanto falta
       para a próxima faixa de decants ou para o frete grátis, e "Finalizar compra", que abre direto a finalização (/checkout).
       Lê /carrinho/minicart, o mesmo resumo que a loja usa no topo. */
  function poe(idv, ok, erro) {
    fetch('/carrinho/produto/' + idv + '/adicionar', { credentials: 'same-origin', redirect: 'manual' })
      .then(function (r) { if (!r.ok && r.type !== 'opaqueredirect') throw 0; uso('sacola_item'); ok(); barra(); })
      .catch(erro || function () { location.href = '/carrinho/produto/' + idv + '/adicionar'; });
  }
  function sacLe(cb) {
    fetch('/carrinho/minicart', { credentials: 'same-origin', cache: 'no-store', headers: { 'X-Requested-With': 'XMLHttpRequest' } })
      .then(function (r) { return r.json(); }).then(function (j) { cb(j && j.carrinho || null); }).catch(function () { cb(null); });
  }
  function barra() {
    if (!EL) return;
    sacLe(function (c) {
      var sb = EL.querySelector('.lbcn-sb'), its = c && c.items || [], n = 0, nDec = 0;
      its.forEach(function (x) { var q = +x.quantity || 0, v = VAR[String(x.id)]; n += q; if (v && v[1][2]) nDec += q; });
      if (!n) { sb.hidden = true; return; }
      var t = c.totals || {}, tot = +t.total || +t.items || 0, desc = +t.offersDiscount || 0, dica = '';
      if (nDec && nDec < 9 && nDec % 3) { var falta = 3 - nDec % 3; dica = 'Mais ' + falta + ' decant' + (falta > 1 ? 's' : '') + ' e você ganha ' + descDec(nDec + falta) + '% off'; }
      else if (desc > 0.009) dica = 'Desconto dos decants: ' + brl(desc) + ' a menos';
      else if (tot && tot < 200) dica = 'Frete grátis a partir de R$ 200 no Sudeste e DF';
      sb.querySelector('b').textContent = 'Sacola: ' + n + (n > 1 ? ' itens' : ' item') + ' · ' + brl(tot);
      sb.querySelector('small').textContent = dica; sb.querySelector('small').hidden = !dica;
      sb.hidden = false;
    });
  }
  function copia(txt, bt, rot) {
    try { navigator.clipboard.writeText(txt).then(function () { if (bt) bt.textContent = rot || 'Copiado'; }, function () { if (bt) bt.textContent = 'Selecione e copie o texto'; }); } catch (x) { if (bt) bt.textContent = 'Selecione e copie o texto'; }
  }
  function foca() { var i = EL.querySelector('.lbcn-f input'); try { i.focus({ preventScroll: true }); } catch (e) {} }
  // a foto acompanha o tamanho escolhido: decant mostra a foto do decant do anúncio
  function trocaFoto(art, p) {
    var b = art.querySelector('[data-a="tam"][aria-pressed="true"]'), s = b && p.s.filter(function (x) { return x[3] === b.getAttribute('data-s'); })[0], im = art.querySelector('.lbcn-ri img, .lbcn-ef img');
    if (!im || !s) return;
    var nova = fotoTam(p, s, art.classList.contains('lbcn-e') ? '600x700' : '300x300');
    if (im.getAttribute('src') !== nova) im.setAttribute('src', nova);
  }

  function clique(ev) {
    var t = ev.target.closest ? ev.target.closest('[data-a]') : null; if (!t) return;
    var a = t.getAttribute('data-a'), v = t.getAttribute('data-v'), rot = t.textContent;
    if (E.cartao === 2 && a !== 'iaq' && a !== 'ccopia') E.cartao = 0;
    if (a === 'colv') { var ml = memLe(); eu(rot); if (ml && ml.col) colecao(ml.col.join(', ')); return; }
    if (a === 'mem') {
      var me = memLe() || {}; eu(rot);
      if (v === 'esquecer') { try { localStorage.removeItem(MEMK); sessionStorage.removeItem('lbcon_pf'); } catch (x) {} E = novo(); LISTA = []; diz('<p>Pronto, esqueci. Nada do que você escolheu fica guardado neste aparelho.</p>'); inicio(); return; }
      if (v === 'zero') { E = novo(); LISTA = []; diz('<h2>O que você procura <em>hoje?</em></h2>', chips((NATAL ? [['natal', 'Presente de Natal']] : []).concat([['mim', 'Um perfume para mim'], ['presente', 'Um presente'], ['provar', 'Provar antes do frasco'], ['kits', 'Kits prontos'], ['entender', 'Entender um perfume'], ['colecao', 'Completar minha coleção'], ['relogios', 'Relógios'], ['corpo', 'Cremes e body splash']]), 'modo')); return; }
      if (v === 'continua' && me.E) { E = novo(); for (var kk in me.E) E[kk] = me.E[kk]; E.passo = 9; resultado(); return; }
      if (v === 'parecidos') { var g0 = POR[(me.sac || []).concat(me.viu || []).filter(function (i) { return POR[i]; })[0]]; if (g0) { E = novo(); E.ref = g0.i; E.quem = g0.g !== 'U' ? g0.g : ''; E.est = []; var l = pegada(g0, 6, {}); LISTA = l.map(function (p, i) { return [100 - i, p]; }); VISTOS = 0; diz('<p>Na mesma pegada do <b>' + esc(g0.n) + '</b>, com frasco pronto para enviar:</p>'); mais(); } return; }
      if (v === 'novos' && me.E) { E = novo(); for (var k2 in me.E) E[k2] = me.E[k2]; var nv = {}; (NOVOS || []).forEach(function (p) { nv[p.i] = 1; }); LISTA = escolhe().filter(function (x) { return nv[x[1].i]; }); VISTOS = 0; if (!LISTA.length) { diz('<p>Dos que chegaram, nenhum bate com o seu estilo de antes. Veja os que mais combinam com você hoje:</p>'); resultado(); } else { diz('<p>Chegaram depois da sua última visita e combinam com o que você procura:</p>'); mais(); } return; }
      return;
    }
    if (a === 'modo' && v === 'outros') { eu(rot); outrosInicio(); return; }
    if (a === 'modo' && (v === 'relogios' || v === 'corpo')) { eu(rot); E = novo(); E.modo = 'outros'; E.om = v === 'relogios' ? 'relogio' : 'corpo'; outrosPasso(); return; }
    if (a === 'modo' && v === 'kits') { eu(rot); kitsInicio(); return; }
    if (a === 'kit') {
      eu(rot); E.modo = 'kits'; E.kit = v;
      carregaKits(function () {
        if (kitTemG(v) && !E.quem) { diz('<p>Para quem é o kit?</p>', chips([['F', 'Para ela'], ['M', 'Para ele'], ['U', 'Tanto faz']], 'kitg')); return; }
        mostraKit(v, v === 'casal' ? 'C' : v.indexOf('_') > 0 ? (v.indexOf('ela') === 0 ? 'F' : 'M') : (E.quem || 'U'));
      });
      return;
    }
    if (a === 'kitg') { eu(rot); E.quem = v === 'U' ? '' : v; mostraKit(E.kit, v); return; }
    if (a === 'kitadd') { kitAdd(t); return; }
    if (a === 'foto') { var fi = EL.querySelector('.lbcn-f .lbcam-f'); if (fi) { fi.value = ''; fi.click(); } return; }
    if (a === 'ktam') {
      var ak = t.closest('.lbkt'), nk = d.createElement('div');
      nk.innerHTML = kitHtml(ak.getAttribute('data-ids').split(','), 'dec', ak.querySelector('h3').textContent, (ak.querySelector('.lbkt-d') || {}).textContent, +v, ak.getAttribute('data-kc'));
      if (nk.firstChild) ak.parentNode.replaceChild(nk.firstChild, ak); return;
    }
    if (a === 'kitdesc') {
      eu(rot);
      var fonte = t.getAttribute('data-ids') ? t.getAttribute('data-ids').split(',') : LISTA.map(function (x) { return x[1].i; });
      kitDescoberta(fonte, 'Seu kit de descoberta', 'Os que mais combinam com o que você pediu, em decant: prove na pele por vários dias e depois leve o frasco do preferido.');
      return;
    }
    if (a === 'oset') { eu(rot); E = novo(); E.modo = 'outros'; E.om = v; outrosPasso(); return; }
    if (a === 'otp') { eu(rot); if (v === 'pele') { E.om = 'pele'; E.ot = ''; } else E.ot = v; outrosPasso(); return; }
    if (a === 'deto') { var ido0 = t.getAttribute('data-id'); carregaOutros(function () { abreDetO(ido0); }); return; }
    if (a === 'ovid') { videoO(t); return; }
    if (a === 'pulso') { var pw = t.closest('.lbcn-pw'), vv = parseFloat(String(pw.querySelector('input').value).replace(',', '.')); if (!(vv >= 12 && vv <= 24)) { pw.querySelector('input').focus(); return; } try { localStorage.setItem('lbPulso', String(vv)); } catch (x) {} uso('con_pulso'); var xo = OPOR[pw.getAttribute('data-oid')]; if (xo) { var nw = d.createElement('div'); nw.innerHTML = pulsoH(xo); pw.parentNode.replaceChild(nw.firstChild, pw); } return; }
    if (a === 'ocmp') { var idsC = (t.getAttribute('data-ids') || '').split(',').filter(Boolean); voltar(); eu(rot); comparaO(idsC); return; }
    if (a === 'oaj') {
      var blo = t.closest('.lbcn-o'); while (blo && !(blo.classList && blo.classList.contains('lbcn-rl'))) blo = blo.previousElementSibling;   // antes do eu(), que tira os botões
      var idsO = blo ? [].map.call(blo.querySelectorAll('article[data-oid]'), function (x) { return x.getAttribute('data-oid'); }) : [];
      eu(rot);
      if (v === 'omais') maisO();
      else if (v === 'ocmp') comparaO(idsO);
      else if (v === 'oest') { E.oe = ''; outrosPasso(); }
      else if (v === 'otet') { E.otet = null; outrosPasso(); }
      return;
    }
    if (a === 'oest') { eu(rot); E.oe = v; outrosPasso(); return; }
    if (a === 'og') { eu(rot); E.og = v; outrosPasso(); return; }
    if (a === 'otet') { eu(rot); E.otet = +v; outrosPasso(); return; }
    if (a === 'addo') {
      if (t.classList.contains('ok')) { vaiFim(); return; }
      var ido = t.getAttribute('data-s'); t.disabled = true; t.textContent = 'Colocando na sacola…';
      poe(ido, function () { t.disabled = false; t.classList.add('ok'); t.textContent = 'Na sacola · finalizar compra'; });
      return;
    }
    if (a === 'modo') { E = novo(); LISTA = []; E.modo = v === 'natal' ? 'presente' : v; E.natal = v === 'natal' ? 1 : 0; eu(rot); if (E.natal) diz('<p>Que bom presentear no Natal. Eu indico o perfume, confiro se chega antes do dia 24 e escrevo a mensagem do cartão.</p>'); pergunta(); }
    else if (a === 'quem') { E.quem = v; E.passo = Math.max(E.passo, 1); eu(rot); pergunta(); }
    else if (a === 'est') {
      if (v === '?') { eu(rot); diz('<p>Claro. Cada estilo passa uma sensação diferente:</p><dl class="lbcn-g">' + EST.map(function (e) { return '<dt>' + esc(e[1]) + '</dt><dd>' + esc(e[4]) + '</dd>'; }).join('') + '</dl><p>Qual deles combina mais com você? Escolha até dois.</p>', chips(EST.map(function (e) { return [e[0], e[1]]; }), 'est', true)); return; }
      var on = t.getAttribute('aria-pressed') !== 'true', sel = t.parentNode.querySelectorAll('[data-a="est"][aria-pressed="true"]');
      if (on && sel.length >= 2) return;
      t.setAttribute('aria-pressed', on ? 'true' : 'false');
      t.parentNode.querySelector('.lbcn-ok').disabled = !t.parentNode.querySelector('[data-a="est"][aria-pressed="true"]');
    }
    else if (a === 'est-ok') {
      var s = t.parentNode.querySelectorAll('[data-a="est"][aria-pressed="true"]'); E.est = [].map.call(s, function (x) { return x.getAttribute('data-v'); });
      eu([].map.call(s, function (x) { var b = x.querySelector('b'); return (b || x).textContent; }).join(' e ')); E.passo = Math.max(E.passo, 2);
      diz('<p>' + E.est.map(function (k) { return '<b>' + esc(ESTK[k][1]) + '.</b> ' + esc(ESTK[k][4]); }).join('<br>') + '</p>');
      if (E.passo >= 4 || E.quando) { E.passo = 4; resultado(); } else pergunta();
    }
    else if (a === 'quando') { E.quando = v; eu(rot); E.passo = Math.max(E.passo, 3); diz('<p>' + esc(QDOK[v][3]) + '</p>'); if (E.passo >= 4 || LISTA.length) { E.passo = 4; resultado(); } else pergunta(); }
    else if (a === 'teto') {
      E.teto = +v; eu(rot); E.passo = 4;
      if (modoDec() && E.teto && E.teto <= 50) diz('<p>Com até R$ 50 você leva um decant de 5 ml: são cerca de 90 borrifadas, uns 9 usos. É o jeito certo de conhecer um perfume na pele antes do frasco.</p>');
      else if (modoDec() && E.teto && E.teto <= 100) diz('<p>Nessa faixa cabem decants de 10 ml (cerca de 18 usos) da maioria dos perfumes.</p>');
      resultado();
    }
    else if (a === 'estilop') {
      E.estiloP = v; eu(rot);
      E.est = { classico: E.quem === 'F' ? ['floral', 'atalcado'] : ['amadeirado', 'aromatico'], marcante: E.quem === 'F' ? ['doce', 'ambar'] : ['ambar', 'especiado'], doce: ['doce', 'baunilha'], fresco: ['fresco'], naosei: [] }[v] || [];
      E.pres = v === 'classico' ? 1 : (v === 'marcante' ? 3 : 0);
      diz('<p>' + { classico: 'Para quem é mais discreto eu vou de perfumes elegantes e de projeção suave, difíceis de errar.', marcante: 'Para quem gosta de ser notado eu vou de perfumes quentes e com presença.', doce: 'Para um perfil doce e romântico eu vou de baunilha e notas doces, que rendem elogio.', fresco: 'Para quem gosta de frescor eu vou de cítricos e aquáticos, limpos e leves.', naosei: 'Sem problema. Nesse caso eu escolho os versáteis, que funcionam de dia e de noite e agradam a maioria.' }[v] + '</p>');
      pergunta();
    }
    else if (a === 'ref') { eu(rot); E.passo = 3.5; pergunta(); }
    else if (a === 'pick') { eu(rot); if (E.modo === 'presente' && E.passo === 3) { E.ref = v; E.passo = 3.5; diz('<p>Ótimo: vou procurar na linha do ' + esc(POR[v].n) + '.</p>'); pergunta(); } else abreDet(v); }
    else if (a === 'cmp') {                          // compara os cartões do bloco logo acima destes botões
      var blk = t.closest('.lbcn-o'); while (blk && !(blk.classList && blk.classList.contains('lbcn-rl'))) blk = blk.previousElementSibling;
      if (!blk) { var bs = CONV.querySelectorAll('.lbcn-rl'); blk = bs[bs.length - 1]; }
      var ids = blk ? [].map.call(blk.querySelectorAll('article[data-id]'), function (x) { return x.getAttribute('data-id'); }) : [];
      eu(rot); compara(ids);
    }
    else if (a === 'ccopia') {
      var bx = t.closest('.lbcn-b'), msg = bx && bx.getAttribute('data-msg');
      if (msg) copia(msg, t, 'Mensagem copiada');
    }
    else if (a === 'cfim') {                         // copia o cartão e abre a finalização (põe o perfume do presente se a sacola estiver vazia)
      var bf = t.closest('.lbcn-b'), mf = bf && bf.getAttribute('data-msg'); if (!mf) return;
      copia('Cartão de presente: "' + mf + '"', null); t.disabled = true; t.textContent = 'Mensagem copiada · abrindo…';
      sacLe(function (c) {
        if (c && c.items && c.items.length) { vaiFim(); return; }
        var pp = POR[PRES_ID], sz = pp && tamanhoIdeal(pp);
        if (sz) { poe(sz[3], function () { vaiFim(); }); return; }
        t.disabled = false; t.textContent = 'Mensagem copiada';
        diz('<p>Mensagem copiada. Escolha o perfume e coloque na sacola; na finalização é só colar a mensagem no campo de observação.</p>');
      });
    }
    else if (a === 'addc') {
      if (t.classList.contains('ok')) { vaiFim(); return; }
      var cb = t.closest('[data-id]'); if (cb) memPoe('sac', cb.getAttribute('data-id'));
      var idc = t.getAttribute('data-s'); t.disabled = true; t.textContent = 'Colocando…';
      poe(idc, function () { t.disabled = false; t.classList.add('ok'); t.textContent = 'Finalizar'; });
    }
    else if (a === 'ajuste') {
      eu(rot);
      if (v === 'mais') mais();
      else if (v === 'est') { E.est = []; E.passo = 1; diz('<p>Vamos trocar. Qual destes cheiros te atrai? Toque em até dois.</p>', quizEst()); E.passo = 4; }
      else if (v === 'quando') diz('<p>Para quando é esse perfume?</p>', quizQdo());
      else if (v === 'teto') diz('<p>Até quanto você quer investir?</p>', chips(modoDec() ? TETOS_DEC : TETOS, 'teto'));
      else if (v === 'outros') outrosInicio();
      else if (v === 'orel' || v === 'ocorpo') { var q0 = E.quem; E = novo(); E.modo = 'outros'; E.om = v === 'orel' ? 'relogio' : 'corpo'; E.og = v === 'orel' ? (q0 || null) : (q0 || ''); outrosPasso(); }
      else if (v === 'natalfr') natalFrete();
      else if (v === 'cartao') cartaoPergunta();
      else if (v === 'zap') diz('<p>Nevander e Carla respondem pelo WhatsApp e indicam pelo seu gosto.</p><p><a class="lbcn-zap" href="' + ZAP + '" target="_blank" rel="noopener">Chamar no WhatsApp</a></p>');
      else if (v === 'dec') { E.dec = 1; if (E.teto && E.teto > 150) E.teto = 0; DECX = 1; diz('<p>' + DECANT + ' ' + DECANT_PRA + ' Comprando 3 decants você ganha ' + descDec(3) + '% de desconto; 6, ' + descDec(6) + '%; 9, ' + descDec(9) + '%.</p>'); resultado(); }
    }
    else if (a === 'vdec') {
      var av = t.closest('[data-id]'), pv = POR[av.getAttribute('data-id')]; DECV[pv.i] = 1;
      var nv = d.createElement('div'); nv.innerHTML = av.classList.contains('lbcn-e') ? '' : cartao(pv, av.getAttribute('data-ia') === '1');
      if (nv.firstChild) { av.parentNode.replaceChild(nv.firstChild, av); DECX = 1; }
      else { t.insertAdjacentHTML('afterend', '<p class="lbcn-dx">' + DECANT + ' ' + DECANT_PRA + '</p>'); var rs = av.querySelector('.lbcn-rs'); rs.outerHTML = botoesTam(pv, tamanhoIdeal(pv), true).replace(/<button type="button" class="lbcn-vd"[^>]*>[^<]*<\/button>|<p class="lbcn-dx">[^<]*<\/p>/g, ''); t.parentNode.removeChild(t); }
    }
    else if (a === 'tam') {
      var art = t.closest('[data-id]'), p = POR[art.getAttribute('data-id')], s = p.s.filter(function (x) { return x[3] === t.getAttribute('data-s'); })[0];
      [].forEach.call(t.parentNode.children, function (x) { x.setAttribute('aria-pressed', x === t ? 'true' : 'false'); });
      var bt = art.querySelector('.lbcn-add'); bt.disabled = false; bt.classList.remove('ok'); bt.textContent = rotAdd(s);
      trocaFoto(art, p);
    }
    else if (a === 'add') {
      var ar = t.closest('[data-id]'), sel2 = ar.querySelector('[data-a="tam"][aria-pressed="true"]');
      if (t.classList.contains('ok')) { vaiFim(); return; }
      if (!sel2) return;
      var idv = sel2.getAttribute('data-s'); t.disabled = true; t.textContent = 'Colocando na sacola…'; memPoe('sac', ar.getAttribute('data-id')); if (E.modo === 'presente') PRES_ID = ar.getAttribute('data-id');
      poe(idv, function () { t.disabled = false; t.classList.add('ok'); t.textContent = 'Na sacola · finalizar compra'; });
    }
    else if (a === 'det') abreDet(t.getAttribute('data-id') || t.closest('[data-id]').getAttribute('data-id'));
    else if (a === 'iaq') { eu(v); perguntaIA(v); }
    else if (a === 'addtodos') addTodos(t);
    else if (a === 'volta') voltar();
  }

  /* ---------------- texto livre ---------------- */
  var PAL = [
    [/\b(doce|adocicad|gourmand)/, 'est', 'doce'], [/baunilh/, 'est', 'baunilha'], [/\b(fresc|citric|leve|limpo|banho)/, 'est', 'fresco'], [/\b(amadeirad|madeira)/, 'est', 'amadeirado'],
    [/\b(especiad|apimentad|picante)/, 'est', 'especiado'], [/\b(floral|flor(es)?)\b/, 'est', 'floral'], [/\b(frutad|fruta)/, 'est', 'frutado'], [/\b(ambar|oriental)/, 'est', 'ambar'], [/\boud\b/, 'est', 'oud'],
    [/\b(couro|tabaco|defumad|fumaca)/, 'est', 'couro'], [/\b(lavanda|barbearia|aromatic)/, 'est', 'aromatico'], [/\b(talco|atalcad|almiscar|sabonete|pele limpa)/, 'est', 'atalcado'],
    [/\b(trabalh|escritorio|reuniao)/, 'quando', 'trabalho'], [/\b(noite|festa|balada|casamento|evento)/, 'quando', 'noite'], [/\b(encontro|date|namor|conquist|sedu)/, 'quando', 'encontro'],
    [/\b(calor|verao|praia)/, 'quando', 'calor'], [/\b(frio|inverno)/, 'quando', 'frio'], [/\b(dia a dia|diario|todo dia|academia|faculdade|escola)/, 'quando', 'dia'],
    [/\b(masculin[oa]s?|homem|homens|marido|namorado|pai|para ele|pra ele)\b/, 'quem', 'M'], [/\b(feminin[oa]s?|mulher|mulheres|esposa|namorada|mae|para ela|pra ela)\b/, 'quem', 'F'],
    [/\barabe/, 'tipo', 'A'], [/\bnicho/, 'tipo', 'N'], [/\b(importad|grife|designer)/, 'tipo', 'I'],
    [/\b(marcante|forte|projet|rastro|chama atencao)/, 'pres', 3], [/\b(discret|suave|fraquinh)/, 'pres', 1], [/\b(dura|fixa|fixacao|longa duracao)/, 'longa', 1]
  ];
  function achaPerfume(t) {
    var q = sa(t).replace(/[^a-z0-9 ]/g, ' ').split(/\s+/).filter(function (x) { return x.length > 1 && !/^(o|a|os|as|de|do|da|me|um|uma|que|qual|quais|como|para|pra|por|perfume|perfumes|explica|explique|fala|sobre|notas|nota|eau|parfum|toilette|edp|edt|tem|quero|entender|e|com|no|na)$/.test(x); });
    if (!q.length) return [];
    var l = [];
    D.itens.forEach(function (p) {
      var n = 0, ex = 0; q.forEach(function (x) { if (p.busca.indexOf(x) >= 0) { n++; if ((' ' + p.busca + ' ').indexOf(' ' + x + ' ') >= 0) ex++; } });
      if (n) l.push([n / q.length + ex * 0.2 + (sa(p.n) === q.join(' ') ? 2 : 0) - p.n.length / 400, p, n]);
    });
    l.sort(function (a, b) { return b[0] - a[0]; });
    return l.filter(function (x) { return x[2] >= Math.max(1, Math.ceil(q.length * 0.6)); }).slice(0, 6).map(function (x) { return x[1]; });
  }
  /* ATALHO (07/12/2026): quem digita só o nome de um perfume ou de uma marca ("Orientica", "Perfume árabe Zuhoor") vê os
     perfumes da loja NA HORA, sem esperar a IA (e sem custo). Pergunta de verdade (quero, para, qual, doce, ?...) segue para a IA. */
  var NAO_NOME = /[?]|\b(qual|quais|como|quanto|quando|porque|melhor|dura|duram|durar|combina|parecid\w*|lembra|presente|presentear|quero|queria|procuro|preciso|indica|indique|recomend\w*|sugere|sugest\w*|para|pra|doce|doces|fresc\w*|noite|trabalho|calor|frio|barat\w*|ate|reais|diferenca|compara\w*|versus|ou|mais|menos|algum|alguma|voces|tem|vale|bom|boa|explica\w*|fala)\b/;
  var ENCHE = /^(o|a|os|as|de|do|da|du|di|del|dei|des|le|la|the|perfume|perfumes|eau|parfum|toilette|cologne|extrait|edp|edt|arabe|arabes|importado|importados|nicho|feminino|masculino|unissex|original|decant|decants|frasco|ml|\d+ml|\d+)$/;
  var ESTILO_P = /^(oud|rosa|rosas|rose|baunilha|vanilla|vanille|amadeirad\w*|citric\w*|floral|florais|almiscar|musk|couro|leather|tabaco|tobacco|cafe|coffee|chocolate|caramelo|lavanda|ambar|amber|incenso|patchouli|vetiver|sandalo|jasmim|limao|menta|fougere|oriental|gourmand|aquatic\w*|verao|inverno|sexy|elegante|marcante|intenso|suave|forte|kit|kits|presente|decant|amadeirado|especiado|frutado|frutad\w*)$/;
  function lev(a, b) {
    if (Math.abs(a.length - b.length) > 2) return 9;
    var v = [], i, j, ant, tmp;
    for (j = 0; j <= b.length; j++) v[j] = j;
    for (i = 1; i <= a.length; i++) {
      ant = v[0]; v[0] = i;
      for (j = 1; j <= b.length; j++) { tmp = v[j]; v[j] = Math.min(v[j] + 1, v[j - 1] + 1, ant + (a[i - 1] === b[j - 1] ? 0 : 1)); ant = tmp; }
    }
    return v[b.length];
  }
  function parecida(p, x) {
    if (x.length < 4) return false;
    var bw = p._bw || (p._bw = p.busca.replace(/[^a-z0-9 ]/g, ' ').split(/\s+/).filter(function (y) { return y.length > 2; }));
    return bw.some(function (y) {
      var k = 0; while (k < x.length && k < y.length && x[k] === y[k]) k++;
      if (k >= 5 && k >= x.length - 2) return true;                       // começo igual: "harmony" -> "harmonious"
      if (x.length >= 7) return lev(x, y) <= 2;                           // "boadiceia" -> "boadicea"
      if (x.length === 6) return lev(x, y) <= 1;                          // "latafa" -> "lattafa"
      return false;
    });
  }
  function atalhoNome(t) {
    var st = sa(t).replace(/[^a-z0-9 ]/g, ' ').replace(/\s+/g, ' ').trim();
    if (!st || st.length > 60 || NAO_NOME.test(st)) return false;
    var ws = st.split(' ').filter(function (x) { return x.length > 1 && !ENCHE.test(x); });
    if (!ws.length || ws.length > 5) return false;
    if (ws.every(function (x) { return ESTILO_P.test(x); })) return false;      // "oud", "baunilha", "rosa": é um estilo, a IA escolhe melhor
    var tem = function (p, x) { return (' ' + p.busca + ' ').indexOf(' ' + x) >= 0; };
    var l = D.itens.filter(function (p) { return p.s && p.s.length && ws.every(function (x) { return tem(p, x); }); });
    /* 09/12/2026: nome digitado com erro ("boadiceia", "arabit ramad", "harmony" para Harmonious) também acha na hora.
       Só se o nome exato não achou nada; palavra de 4-5 letras só pelo começo (evita "hawai" virar Hawas). */
    var aprox = false;
    if (!l.length) {
      l = D.itens.filter(function (p) { return p.s && p.s.length && ws.every(function (x) { return tem(p, x) || parecida(p, x); }); });
      aprox = l.length > 0;
    }
    if (!l.length) return false;
    var ex = l.filter(function (p) { var pw = sa(p.n).replace(/[^a-z0-9 ]/g, ' ').split(/\s+/).filter(Boolean).join(' '); return pw === ws.join(' ') || sa(p.m + ' ' + p.n).replace(/[^a-z0-9 ]/g, ' ').split(/\s+/).filter(Boolean).join(' ') === ws.join(' '); });
    uso(aprox ? 'con_atalho_aprox' : 'con_atalho');
    if (!aprox && (l.length === 1 || ex.length === 1)) { abreDet((ex.length === 1 ? ex[0] : l[0]).i); return true; }
    var mw = function (p) { return sa(p.m).replace(/[^a-z0-9 ]/g, ' ').split(/\s+/); };
    var marca = l.every(function (p) { return ws.every(function (x) { return mw(p).some(function (y) { return y.indexOf(x) === 0; }); }); }) ? l[0].m : '';
    carregaKits(function (o) {
      var rk = {}; ((o && o.vendidos) || []).forEach(function (id, n) { rk[id] = n + 1; });
      l.sort(function (a, b) { return (rk[a.i] || 999) - (rk[b.i] || 999) || a.n.length - b.n.length; });
      var mostra = l.slice(0, 6);
      diz('<p>' + (aprox ? 'Você quis dizer ' + (marca ? '<b>' + esc(marca) + '</b>' : 'algum destes') + '? Achei na loja:' : marca ? 'Estes são os perfumes da <b>' + esc(marca) + '</b> à venda agora' + (l.length > 6 ? ' (os ' + l.length + ' estão na busca da loja; aqui vão os mais pedidos)' : '') + ':' : 'Achei ' + (l.length > 6 ? 'estes ' + l.length + ' na loja. Os mais pedidos:' : 'estes na loja:')) + '</p>');
      var b = d.createElement('div'); b.className = 'lbcn-rl';
      b.innerHTML = mostra.map(function (p) { return cartao(p, 1); }).join('');
      CONV.appendChild(b);
      mostra.forEach(function (p) { confere(p, b, 1); });
      var op = d.createElement('div'); op.className = 'lbcn-o';
      op.innerHTML = (mostra.length >= 2 ? chips([['cmp', 'Comparar lado a lado']], 'cmp') : '') +
        (iaLigada() ? chips([[(marca ? 'Qual perfume da ' + marca : 'Qual destes') + ' você indica para mim, e por quê?', 'Me ajuda a escolher']], 'iaq') : '') +
        (l.length > 6 ? '<a class="lbcn-zap" href="/buscar?q=' + encodeURIComponent(ws.join(' ')) + '">Ver todos os ' + l.length + '</a>' : '');
      CONV.appendChild(op);
      rola(b);
    });
    return true;
  }
  function livre(t) {
    if (!D) return;
    if (E.cartao === 2 && !/mensag|cartao|curt|roman|divert|carinh|formal|\btom\b|emocion|engracad/.test(sa(t))) E.cartao = 0;
    if (E.modo === 'colecao' && E.passo === 1) return colecao(t);
    if (E.cartao === 1) return cartaoTexto(t);
    if (!(E.modo === 'presente' && E.passo === 3) && E.cartao !== 2 && E.modo !== 'outros' && atalhoNome(t)) return;
    /* 16/12/2026: relógio, creme, body splash e skincare: nome ou pedido ("seiko", "relógio de mergulho até 3 mil", "body splash
       doce") responde na hora, aqui no aparelho. Pergunta aberta ("qual combina com terno?") vai para a IA quando ela conhece esses produtos. */
    if (!(E.modo === 'presente' && E.passo === 3) && E.cartao !== 2 && querOutros(t)) {
      var pergunta0 = /[?]|\b(qual|quais|como|combina|diferenca|vale a pena|melhor|indica|indique|recomend\w*|sugest\w*|presente|presentear|dura|duram)\b/.test(sa(t));
      if (!(IA_OUT && iaLigada() && pergunta0)) { carregaOutros(function (o) { if ((!o || !outrosLivre(t)) && !atalhoNome(t)) livreResto(t); }); return; }
    }
    livreResto(t);
  }
  function livreResto(t) {
    if (!iaLigada() || (E.modo === 'presente' && E.passo === 3)) return livreLocal(t);
    var ach = achaPerfume(t), st = sa(t);
    // só o nome de um perfume: abre a explicação completa dele (é mais rico e não gasta IA)
    if (ach.length === 1 && st.split(/\s+/).length <= 4 && !/[?]|\b(qual|quais|como|quanto|quando|porque|melhor|dura|combina|parecido|presente)\b/.test(st)) return abreDet(ach[0].i);
    perguntaIA(t);
  }

  /* ---------------- IA ao vivo ---------------- */
  function sessao() {
    try { var x = sessionStorage.getItem('lbcon_s'); if (!x) { x = Math.random().toString(36).slice(2) + Date.now().toString(36); sessionStorage.setItem('lbcon_s', x); } return x; } catch (e) { return ''; }
  }
  function iaLigada() {
    if (!IA) return false;
    try { return +(sessionStorage.getItem('lbcon_off') || 0) < Date.now(); } catch (e) { return true; }
  }
  function iaOff(motivo, min) { try { sessionStorage.setItem('lbcon_off', String(Date.now() + (min || 10) * 6e4)); } catch (e) {} }
  function tira(el) { if (el && el.parentNode) el.parentNode.removeChild(el); }
  function fmt(t) { return '<p>' + esc(t).replace(/\*\*([^*]{1,90})\*\*/g, '<b>$1</b>').replace(/\n{2,}/g, '</p><p>').replace(/\n/g, '<br>') + '</p>'; }
  function perguntaIA(t, foco, aoFalhar) {
    var volta = aoFalhar || livreLocal;
    uso('con_ia');
    var pensa = diz('<p class="lbcn-pensa"><i></i><i></i><i></i><span>Consultando os perfumes da loja…</span></p>');
    var rls = CONV.querySelectorAll('.lbcn-rl'), ult = rls.length ? rls[rls.length - 1] : null;
    var vis = ult ? [].map.call(ult.querySelectorAll('[data-id],[data-oid]'), function (a) { return a.getAttribute('data-id') || a.getAttribute('data-oid'); }) : [];
    var c = achaPerfume(t).map(function (p) { return p.i; }).slice(0, 4).concat(IA_OUT ? achaOutros(t) : []).concat(LISTA.slice(0, 8).map(function (x) { return x[1].i; }));
    var corpo = { q: t.slice(0, 400), h: HIST.slice(-6), e: { quem: E.quem, est: E.est, quando: E.quando, teto: E.teto, tipo: E.tipo, modo: E.modo, dec: E.dec ? 1 : 0 }, c: c, v: vis.slice(0, 6), f: foco || '', p: perfil(), s: sessao() };
    var feito = false, tm = setTimeout(function () { if (feito) return; feito = true; tira(pensa); iaOff('lenta', 3); volta(t); }, 45000);
    // o consultor lê o catálogo inteiro e as fichas: mostra em que etapa está
    [[4000, 'Lendo as fichas e o que quem usa diz…'], [11000, 'Montando a melhor resposta para você…']].forEach(function (x) {
      setTimeout(function () { var sp = !feito && pensa && pensa.querySelector ? pensa.querySelector('span') : null; if (sp) sp.textContent = x[1]; }, x[0]);
    });
    fetch(IA, { method: 'POST', body: JSON.stringify(corpo), headers: { 'Content-Type': 'text/plain;charset=utf-8' } })
      .then(function (r) { return r.json(); })
      .then(function (r) {
        if (feito) return; feito = true; clearTimeout(tm); tira(pensa);
        if (!r || !r.ok) {
          var er = (r && r.erro) || '';
          if (er === 'sessao') diz('<p>Por hoje você já fez muitas perguntas por aqui. Sigo com as indicações por toque, e a loja responde no WhatsApp.</p>');
          if (/sem_chave|limite|desligado|sessao/.test(er)) iaOff(er, 30);
          return volta(t);
        }
        mostraIA(foco && POR[foco] ? '(sobre o ' + nomeC(POR[foco]) + ') ' + t : foco && OPOR[foco] ? '(sobre o ' + OPOR[foco].n + ') ' + t : t, r);
      })
      .catch(function () { if (feito) return; feito = true; clearTimeout(tm); tira(pensa); iaOff('rede', 3); volta(t); });
  }
  // o que a IA já entendeu do gosto do cliente (sem dados pessoais); volta para ela na próxima pergunta
  function perfil(v) {
    if (v != null) memMuda(function (m) { m.pf = String(v).slice(0, 300); });
    var m = memLe() || {}, g = (m.sac || []).concat(m.viu || []).map(function (i) { return POR[i] ? nomeC(POR[i]) : ''; }).filter(Boolean).filter(function (x, i, a) { return a.indexOf(x) === i; }).slice(0, 4);
    return ((g.length ? 'já gostou de: ' + g.join(', ') + (m.col ? '; ' : ' | ') : '') + (m.col ? 'já tem: ' + m.col.slice(0, 6).join(', ') + ' | ' : '') + (m.pf || '')).slice(0, 300);
  }
  function mostraIA(q, r) {
    var itens = (r.itens || []).filter(function (x) { return (POR[x.i] && POR[x.i].s.length) || (IA_OUT && OPOR[x.i]); });
    if (r.perfil) perfil(r.perfil);
    HIST.push({ r: 'u', t: q });
    HIST.push({ r: 'a', t: r.texto + (r.fecho ? ' ' + r.fecho : '') + (itens.length ? ' [indiquei: ' + itens.map(function (x) { return POR[x.i] ? nomeC(POR[x.i]) : OPOR[x.i].n; }).join(', ') + ']' : '') });
    if (HIST.length > 12) HIST = HIST.slice(-12);
    if (E.cartao === 2 && r.texto && !itens.length) { mostraCartao(String(r.texto).replace(/\*\*/g, '').trim()); var opc = (r.sugestoes || []).slice(0, 3).map(function (x) { return [x, x]; }); if (opc.length) { var oc = d.createElement('div'); oc.className = 'lbcn-o'; oc.innerHTML = chips(opc, 'iaq'); CONV.appendChild(oc); } E.cartao = 2; return; }
    /* MORDOMO (20/12/2026): 3 caminhos diferentes entre os mais desejados, cada um com o porquê, a sensação, a imagem que passa e quando usar */
    var mord = itens.some(function (x) { return x.pq || x.se || x.im; });
    diz('<div class="lbcn-ia' + (mord ? ' lbcn-mdi' : '') + '">' + (mord ? '<span class="lbcn-mdk">O concierge sugere</span>' : '') + fmt(r.texto || '') + '</div>');
    if (itens.length) {
      itens.forEach(function (x) { if (x.ml) MLIA[x.i] = x.ml; });
      var b = d.createElement('div'); b.className = 'lbcn-rl' + (mord ? ' lbcn-md' : '');
      b.innerHTML = itens.map(function (x, n) {
        if (!POR[x.i]) return cartaoO(OPOR[x.i], x.p);
        var h = cartao(POR[x.i], 1);
        if (mord) h = h.replace('<article class="lbcn-r', '<article class="lbcn-r lbcn-mdc').replace('<div class="lbcn-rt">', '<div class="lbcn-rt"><span class="lbcn-mdn">' + ['I', 'II', 'III', 'IV'][n] + '</span>' + (x.p ? '<span class="lbcn-pp">' + esc(x.p) + '</span>' : ''))
          .replace('<p class="lbcn-rb">', mordomoH(x) + '<p class="lbcn-rb">');
        else if (x.p) h = h.replace('<div class="lbcn-rt">', '<div class="lbcn-rt"><span class="lbcn-pp">' + esc(x.p) + '</span>');
        return h;
      }).join('') + (mord ? conclusaoH(r, itens) : '') +
        (r.sacola && itens.length > 1 ? '<div class="lbcn-todos"><button type="button" class="lbcn-add" data-a="addtodos">Colocar os ' + itens.length + ' na sacola e finalizar</button><p class="lbcn-mi">Cada um vai no tamanho marcado no cartão. Na finalização você vê o frete e o total.</p></div>' : '');
      CONV.appendChild(b);
      itens.forEach(function (x) { if (POR[x.i]) confere(POR[x.i], b, 1); });
    }
    var op = (r.sugestoes || []).slice(0, 3).map(function (x) { return [x, x]; });
    var comDec = itens.filter(function (x) { return POR[x.i] && decs(POR[x.i]).length; }).map(function (x) { return x.i; });
    if (op.length || itens.length >= 2) { var o = d.createElement('div'); o.className = 'lbcn-o'; o.innerHTML = (itens.length >= 2 ? chips([['cmp', 'Comparar lado a lado']], 'cmp') : '') + (comDec.length >= 2 ? '<button type="button" data-a="kitdesc" data-ids="' + comDec.join(',') + '">Provar ' + (comDec.length > 2 ? 'os ' + Math.min(3, comDec.length) : 'os dois') + ' em decant (kit)</button>' : '') + chips(op, 'iaq'); CONV.appendChild(o); }
  }
  // fim do mordomo: o que muda entre os três, quando usar cada um e a conclusão (20/12/2026)
  function conclusaoH(r, itens) {
    var cada = itens.filter(function (x) { return POR[x.i] && (x.qd || x.es); });
    if (!r.diferenca && !r.fecho && cada.length < 2) return '';
    return '<div class="lbcn-mdf">' +
      (r.diferenca ? '<span>A diferença entre os três</span><p class="lbcn-mdd">' + esc(r.diferenca) + '</p>' : '') +
      (cada.length > 1 ? '<span>Quando usar cada um</span><ol class="lbcn-mdo">' + cada.map(function (x, n) { return '<li><b>' + ['I', 'II', 'III', 'IV'][n] + ' · ' + esc(POR[x.i].n) + '</b>' + esc(x.qd || x.es) + '</li>'; }).join('') + '</ol>' : '') +
      (r.fecho ? '<span>Conclusão do concierge</span><p>' + esc(r.fecho) + '</p>' : '') + '</div>';
  }
  function mordomoH(x) {
    var l = [['Por que ele', x.pq], ['A sensação', x.se], ['A imagem que passa', x.im], ['Quando brilha', x.qd], ['Escolha este se', x.es]].filter(function (y) { return y[1]; });
    return l.length ? '<dl class="lbcn-mdl">' + l.map(function (y) { return '<dt>' + y[0] + '</dt><dd' + (y[0] === 'A imagem que passa' ? ' class="lbcn-mdim"' : '') + '>' + esc(y[1]) + '</dd>'; }).join('') + '</dl>' : '';
  }
  function addTodos(bt) {
    if (bt.classList.contains('ok')) { vaiFim(); return; }
    var arts = [].slice.call(bt.closest('.lbcn-rl').querySelectorAll('article[data-id]')), feitos = 0, falhou = 0;
    bt.disabled = true;
    (function proximo(i) {
      if (i >= arts.length) {
        bt.disabled = false; bt.classList.add('ok'); barra();
        if (!falhou && feitos) { bt.textContent = 'Abrindo a finalização…'; vaiFim(); return; }
        bt.textContent = feitos ? feitos + ' na sacola · finalizar compra' : 'Não consegui colocar agora · ver a sacola'; if (!feitos) FIM = '/carrinho/index'; return;
      }
      var sel = arts[i].querySelector('[data-a="tam"][aria-pressed="true"]'), un = arts[i].querySelector('.lbcn-add');
      if (!sel) return proximo(i + 1);
      bt.textContent = 'Colocando na sacola… (' + (i + 1) + ' de ' + arts.length + ')';
      fetch('/carrinho/produto/' + sel.getAttribute('data-s') + '/adicionar', { credentials: 'same-origin', redirect: 'manual' })
        .then(function (r) { if (!r.ok && r.type !== 'opaqueredirect') throw 0; feitos++; uso('sacola_item'); if (un) { un.classList.add('ok'); un.textContent = 'Na sacola · finalizar compra'; } })
        .catch(function () { falhou++; })
        .then(function () { proximo(i + 1); });
    })(0);
  }

  function livreLocal(t) {
    if (E.cartao === 1) return cartaoTexto(t);
    var s = sa(t), mudou = [], est = [];
    if (E.modo === 'entender' || /\b(explica|explique|me fala|fala do|fala sobre|como e o|o que e o|notas do|notas da|entender)\b/.test(s) || (E.modo === 'presente' && E.passo === 3)) {
      var ach = achaPerfume(t);
      if (ach.length === 1 && !(E.modo === 'presente' && E.passo === 3)) return abreDet(ach[0].i);
      if (ach.length) return diz('<p>' + (ach.length > 1 ? 'Achei estes. Qual deles?' : 'Achei este:') + '</p>', chips(ach.map(function (p) { return [p.i, nomeC(p)]; }), 'pick'));
      if (E.modo === 'presente' && E.passo === 3) { E.passo = 3.5; diz('<p>Esse eu não tenho na loja, mas sigo pelo estilo que você me contou.</p>'); return pergunta(); }
      return diz('<p>Não achei esse perfume entre os que estão à venda. Confira o nome ou me diga o estilo que você procura.</p>');
    }
    PAL.forEach(function (r) { if (r[0].test(s) && r[1] === 'est' && est.indexOf(r[2]) < 0 && est.length < 2) est.push(r[2]); });
    if (est.length) { var modoAntes = E.modo === 'presente' && !/\bpara mim\b/.test(s) ? 'presente' : '', quemAntes = E.quem; E = novo(); LISTA = []; E.modo = modoAntes; E.quem = quemAntes; if (modoAntes) E.estiloP = 'livre'; E.est = est; mudou.push('est'); }
    PAL.forEach(function (r) { if (r[0].test(s) && r[1] !== 'est') { E[r[1]] = r[2]; mudou.push(r[1]); } });
    var m = s.match(/(?:ate|menos de|no maximo|maximo de|por|uns|r\$)\s*(?:r\$\s*)?(\d{2,4})/) || s.match(/(\d{2,4})\s*(?:reais|conto|pila)/);
    if (m) { E.teto = +m[1]; mudou.push('teto'); }
    if (/\bpresente|presentear\b/.test(s)) { E.modo = 'presente'; mudou.push('modo'); if (!E.estiloP) E.estiloP = 'livre'; }
    if (!mudou.length) {
      var ac = achaPerfume(t);
      if (ac.length) return diz('<p>Você quer entender ' + (ac.length > 1 ? 'um destes perfumes?' : 'este perfume?') + '</p>', chips(ac.map(function (p) { return [p.i, nomeC(p)]; }), 'pick'));
      return diz('<p>Essa eu ainda não sei responder sozinho. Posso indicar por estilo, ocasião e valor, ou explicar um perfume pelo nome. Se preferir, a loja responde no WhatsApp.</p>', chips([['mim', 'Indicar um perfume para mim'], ['entender', 'Entender um perfume']], 'modo') + '<a class="lbcn-zap" href="' + ZAP + '" target="_blank" rel="noopener">Chamar no WhatsApp</a>');
    }
    if (!E.modo) E.modo = 'mim';
    E.passo = 4;
    var expl = est.map(function (k) { return '<b>' + esc(ESTK[k][1]) + '.</b> ' + esc(ESTK[k][4]); });
    if (mudou.indexOf('quando') >= 0) expl.push(esc(QDOK[E.quando][3]));
    if (expl.length) diz('<p>' + expl.join('<br>') + '</p>');
    resultado();
  }

  /* ---------------- explicação de um perfume ---------------- */
  function voltar() { var x = EL.querySelector('.lbcn-d'); x.hidden = true; x.innerHTML = ''; }
  function abreDet(id) {
    var p = POR[id], x = EL.querySelector('.lbcn-d'); if (!p) return;
    memPoe('viu', id); uso('con_ficha');
    x.hidden = false; x.scrollTop = 0;
    x.innerHTML = '<button type="button" class="lbcn-v" data-a="volta"><svg aria-hidden="true" width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M10 3L5 8l5 5"/></svg>Voltar à conversa</button><p class="lbcn-car">Buscando o que a loja escreveu sobre ele…</p>';
    var feito = 0, kk = null, fim = function () {
      if (++feito < 2 || x.hidden) return; x.innerHTML = fichaHtml(p, kk || {}); x.scrollTop = 0;
      mesmoCheiro(p.i, function (l) {
        var alvo = x.querySelector('.lbcn-ef'); if (!l.length || !alvo || x.querySelector('.lbcn-mc')) return;
        var sec = d.createElement('section'); sec.className = 'lbcn-mc';
        sec.innerHTML = '<h4>O mesmo cheiro no corpo</h4><p class="lbcn-mi">Passar o creme ou o body splash da mesma fragrância antes do perfume faz o cheiro durar mais e ficar mais presente.</p><div class="lbcn-rl">' + l.slice(0, 2).map(function (z) { return cartaoO(z); }).join('') + '</div>';
        [].forEach.call(sec.querySelectorAll('.lbcn-vd'), function (bt) { bt.parentNode.removeChild(bt); });   // aqui já é a ficha do próprio perfume
        var ref = x.querySelector('section'); if (ref) ref.parentNode.insertBefore(sec, ref); else x.appendChild(sec);
      });
    };
    detalhe(id, function (k) { kk = k; fim(); });
    aoVivo(p, fim);
  }
  function bloco(tit, corpo) { return corpo ? '<section><h4>' + tit + '</h4>' + corpo + '</section>' : ''; }
  function fichaHtml(p, k) {
    var b = borrifadas(p, E.quando), t = tamanhoIdeal(p), evo = k.evo || {}, pir = k.pir || {}, dura = k.dura || {}, fic = k.ficha || {};
    var h = '<button type="button" class="lbcn-v" data-a="volta"><svg aria-hidden="true" width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M10 3L5 8l5 5"/></svg>Voltar à conversa</button>' +
      '<article class="lbcn-e" data-id="' + p.i + '"><div class="lbcn-ef"><img src="' + esc(fotoTam(p, t, '600x700')) + '" alt="' + esc(nomeC(p)) + '"></div>' +
      '<span class="lbcn-rm">' + esc(p.m) + ' · ' + { A: 'perfume árabe', N: 'perfume de nicho', I: 'perfume importado' }[p.t] + (p.c ? ' · ' + esc(p.c) : '') + '</span><h3>' + esc(p.n) + '</h3>' +
      '<p class="lbcn-es">' + esc(p.fams.slice(0, 3).join(' · ').toLowerCase()) + '</p>' +
      botoesTam(p, t, modoDec() || !!DECV[p.i] || !!t[2]) +
      (p.s.length ? '<div class="lbcn-ra"><button type="button" class="lbcn-add" data-a="add">' + rotAdd(t) + '</button></div>' : '<p class="lbcn-mi">Este perfume ficou sem estoque agora há pouco. Veja os da mesma linha logo abaixo.</p>') +
      (VIVO[p.i] && VIVO[p.i].conf && p.s.length ? '<p class="lbcn-rv"><svg aria-hidden="true" width="14" height="14" viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M2.5 7.5l3 3 6-7"/></svg>Estoque e preço conferidos agora</p>' : '');
    h += bloco('Em poucas palavras', k.sen ? '<p>' + esc(k.sen) + '</p>' : '');
    var cam = '';
    [['t', 's', 0], ['c', 'c', 1], ['f', 'f', 2]].forEach(function (c) {
      var ns = pir[c[0]] || [];
      if (!ns.length && !evo[c[1]]) return;
      cam += '<div class="lbcn-ca"><h5>' + CAMADA[c[2]][0] + ' <small>' + CAMADA[c[2]][1] + '</small></h5>' + (evo[c[1]] ? '<p>' + esc(evo[c[1]].charAt(0).toUpperCase() + evo[c[1]].slice(1)) + '</p>' : '') + '<dl>' +
        ns.slice(0, 4).map(function (n) { var x = nota(n); return '<dt>' + esc(n.charAt(0).toUpperCase() + n.slice(1)) + '</dt><dd>' + esc(x ? x[1] : 'entra para dar nuance ao conjunto') + '.</dd>'; }).join('') + '</dl></div>';
    });
    h += bloco('As notas e o papel de cada uma', cam);
    h += bloco('Quando usar', (k.qd ? '<p>' + esc(k.qd) + '</p>' : '') + (dura.est || dura.oc ? '<p class="lbcn-mi">' + (dura.est ? '<b>Melhores estações:</b> ' + esc(dura.est) + '. ' : '') + (dura.oc ? '<b>Ocasiões:</b> ' + esc(dura.oc) + '.' : '') + '</p>' : ''));
    var fx = dura.fix || '', pj = dura.proj || '';
    h += bloco('Quanto dura e o quanto aparece', (fx || pj ? '<p>' + (fx ? '<b>Fixação ' + esc(fx) + '</b>: ' + (p.x >= 4 ? 'aguenta o dia ou a noite inteira na maioria das peles' : p.x === 3 ? 'dura algumas boas horas; num dia longo, um retoque deixa tudo perfeito' : 'é leve e confortável na pele; num dia longo, um retoque deixa tudo perfeito') + '. ' : '') +
      (pj ? '<b>Projeção ' + esc(pj) + '</b>: ' + (p.j >= 4 ? 'as pessoas sentem a alguns passos de você' : p.j === 3 ? 'quem está por perto sente, sem exagero' : 'fica perto da pele, para quem chega junto') + '.' : '') + '</p><p class="lbcn-mi">Fixação e projeção variam com a pele, o clima e a quantidade aplicada.</p>' : ''));
    h += bloco('Quantas borrifadas', '<p><b>' + b.n + ' borrifadas</b>' + (E.quando ? ' para ' + QDOK[E.quando][1].toLowerCase() : ' no dia a dia') + (b.por ? ', porque ' + b.por : '') + '. A medida da casa é 10 no dia a dia e até 20 para eventos e quando você quer ser notado; com 2 ou 3 o perfume não projeta e some rápido.</p><p class="lbcn-mi">Borrife a um palmo da pele: pescoço, nuca, atrás das orelhas, peito e pulsos. Não esfregue, isso atrapalha a evolução das notas.</p>');
    h += bloco('Qual tamanho levar', '<ul class="lbcn-tm">' + frascos(p).concat(decs(p)).map(function (s) { var u = Math.round(rende(s[0]) / 10); return '<li><b>' + (s[2] ? 'Decant ' : 'Frasco lacrado ') + s[0] + ' ml</b><span>cerca de ' + rende(s[0]) + ' borrifadas · ' + u + ' usos</span><span>' + brl(s[1]) + ' · ' + brl(s[1] / u) + ' por uso</span></li>'; }).join('') + '</ul>' +
      (frascos(p).length ? '<p class="lbcn-mi">O frasco lacrado sai bem mais em conta por uso. E quem leva o frasco pode pedir um decant de 3 ml grátis do mesmo perfume para testar antes de abrir o lacre.</p>' : '') +
      (decs(p).length ? '<p class="lbcn-mi"><b>Decant:</b> ' + DECANT + ' ' + DECANT_PRA + '</p>' : ''));
    h += bloco('Para quem é', (fic.quem ? '<p>' + esc(fic.quem.charAt(0).toUpperCase() + fic.quem.slice(1)) + '.</p>' : '') + (k.pq ? '<p>' + esc(k.pq) + '</p>' : '') + (k.imp ? '<p class="lbcn-ci"><b>Nossa impressão.</b> ' + esc(k.imp) + '</p>' : ''));
    // dossiê robusto (ferramentas/perfumes_dossie.py): a história, quem criou, curiosidades e a casa
    h += bloco('A história', k.hist ? '<p>' + esc(k.hist) + '</p>' : '');
    h += bloco('Quem criou', k.cri ? '<p>' + esc(k.cri) + '</p>' : '');
    h += bloco('Você sabia?', (k.vs || []).length ? '<ul class="lbcn-vs">' + k.vs.map(function (x) { var i = x.indexOf('. '); return '<li>' + (i > 0 ? '<b>' + esc(x.slice(0, i)) + '.</b> ' + esc(x.slice(i + 2)) : esc(x)) + '</li>'; }).join('') + '</ul>' : '');
    h += bloco('A casa ' + esc(p.m), k.casa ? '<p>' + esc(k.casa.length > 700 ? k.casa.slice(0, k.casa.lastIndexOf('. ', 700) + 1) : k.casa) + '</p>' : '');
    var par = (k.par_ids || []).map(function (i) { return POR[i]; }).filter(Boolean).slice(0, 4);
    h += bloco('Com o que ele parece', (k.par ? '<p>' + esc(k.par) + '</p>' : '') + (par.length ? '<p class="lbcn-mi">Na mesma linha, à venda na loja:</p><div class="lbcn-o lbcn-pp">' + chips(par.map(function (q) { return [q.i, nomeC(q) + ' · ' + brl(q.min)]; }), 'pick') + '</div>' : ''));
    h += bloco('Perguntas frequentes', (k.faq || []).map(function (f) { return '<details><summary>' + esc(f[0]) + '</summary><p>' + esc(f[1]) + '</p></details>'; }).join(''));
    if (iaLigada()) h += '<form class="lbcn-pf" data-id="' + p.i + '"><label for="lbcnpf' + p.i + '">Ficou alguma dúvida sobre o ' + esc(p.n) + '?</label><div><input id="lbcnpf' + p.i + '" type="text" autocomplete="off" enterkeyhint="send" placeholder="Ex.: dá para usar no trabalho?"><button type="submit" aria-label="Perguntar"><svg aria-hidden="true" width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M3 10h13M11 5l5 5-5 5"/></svg></button></div></form>';
    h += '<p class="lbcn-fo"><a href="' + esc(p.u) + '">Abrir a página do ' + esc(p.n) + '</a></p></article>';
    return h;
  }

  /* ---------------- MINHA COLEÇÃO (06/12/2026) ----------------
     A pessoa diz os perfumes que já tem (de qualquer marca). Com a IA: ela lê a coleção, diz o que já cobre e o que falta e
     indica os frascos que preenchem (modo "colecao" no intermediário). Sem a IA: os que a loja tem viram o perfil, e as
     lacunas (dia, noite, calor, frio, algo fresco) ganham um frasco com o mesmo gosto. A lista fica na memória do aparelho. */
  function colecao(t) {
    var nomes = t.split(/[,;\n]|\s+e\s+/).map(function (x) { return x.trim(); }).filter(function (x) { return x.length >= 3; }).slice(0, 12);
    if (!nomes.length) { diz('<p>Escreva os nomes separados por vírgula, por exemplo: Sauvage, Khamrah, Light Blue.</p>'); return; }
    memMuda(function (m) { m.col = nomes; });
    E.passo = 2;
    if (iaLigada()) return perguntaIA('Minha coleção: ' + nomes.join(', ') + '. O que já está coberto, o que está faltando e qual deve ser o meu próximo frasco?');
    colecaoLocal(nomes);
  }
  function colecaoLocal(nomes) {
    var tem = [], fora = {};
    nomes.forEach(function (n) { var a = achaPerfume(n)[0]; if (a && !fora[a.i]) { tem.push(a); fora[a.i] = 1; } });
    if (!tem.length) { diz('<p>Esses eu não tenho na loja para ler o perfil. Me conta o estilo que você mais usa que eu completo a partir dele.</p>', chips(EST.map(function (e) { return [e[0], e[1]]; }), 'est', true)); E.modo = 'mim'; E.passo = 1; return; }
    var f = { i: '', n: '', ac: {}, notas: [[], [], []], fams: tem[0].fams, g: '' }, gs = {}, cobre = [], falta = [];
    tem.forEach(function (p) { var k; for (k in p.ac) f.ac[k] = Math.max(f.ac[k] || 0, p.ac[k]); p.notas.forEach(function (c, i) { c.forEach(function (x) { if (f.notas[i].indexOf(x) < 0) f.notas[i].push(x); }); }); gs[p.g] = 1; });
    f.g = gs.F && !gs.M ? 'F' : gs.M && !gs.F ? 'M' : 'U';
    var tem0 = function (i) { return tem.some(function (p) { return p.o.indexOf(i) >= 0; }); }, fresco = tem.some(function (p) { return eixo(p, EIXOS[1][1]) >= 55; });
    [[0, 'o dia', 'Para o dia'], [2, 'a noite', 'Para a noite'], [4, 'o calor', 'Para o calor'], [5, 'o frio', 'Para o frio']].forEach(function (x) { (tem0(x[0]) ? cobre : falta).push(x); });
    if (!fresco) falta.push([-1, 'algo fresco', 'Algo mais fresco']); else cobre.push([-1, 'algo fresco']);
    if (!tem.some(function (p) { return eixo(p, EIXOS[0][1]) >= 55; })) falta.push([-2, 'algo doce', 'Algo mais doce']);
    if (!tem.some(function (p) { return eixo(p, EIXOS[2][1]) >= 55; })) falta.push([-3, 'algo amadeirado', 'Algo amadeirado']);
    var sug = [];
    falta.slice(0, 3).forEach(function (x) {
      var q = pegada(f, 1, fora, function (q) { return x[0] < 0 ? eixo(q, EIXOS[-x[0] === 1 ? 1 : -x[0] === 2 ? 0 : 2][1]) >= 55 : q.o.indexOf(x[0]) >= 0; })[0];
      if (q) { fora[q.i] = 1; sug.push([q, x[2]]); }
    });
    var cheia = !sug.length;
    if (cheia) pegada(f, 2, fora).forEach(function (q) { sug.push([q, 'Na pegada da sua coleção']); });
    var txt = '<p>Li ' + (tem.length > 1 ? 'os ' + tem.length + ' perfumes da sua coleção que a loja conhece' : 'o ' + esc(tem[0].n) + ', que a loja conhece') + '. Ela já cobre ' + lista(cobre.map(function (x) { return x[1]; })) + '.' +
      (!cheia ? ' Falta ' + lista(sug.map(function (x) { return x[1].toLowerCase(); })) + ': ' + (sug.length > 1 ? 'estes completam' : 'este completa') + ' a coleção com o mesmo gosto.' : ' Ela está bem completa. Para o próximo frasco, estes seguem o seu gosto e trazem uma assinatura nova:') + '</p>';
    diz(txt);
    if (!sug.length) return;
    var b = d.createElement('div'); b.className = 'lbcn-rl';
    b.innerHTML = sug.map(function (x) { return cartao(x[0]).replace('<div class="lbcn-rt">', '<div class="lbcn-rt"><span class="lbcn-pp">' + esc(x[1]) + '</span>'); }).join('');
    CONV.appendChild(b); sug.forEach(function (x) { confere(x[0], b); });
    var o = d.createElement('div'); o.className = 'lbcn-o'; o.innerHTML = (sug.length > 1 ? chips([['cmp', 'Comparar lado a lado']], 'cmp') : '') + chips([['zap', 'Falar com a loja']], 'ajuste'); CONV.appendChild(o);
  }

  /* ---------------- CREMES, BODY SPLASH, SKINCARE E RELÓGIOS (06/12/2026; ficha completa em 16/12/2026) ----------------
     Base: concierge/outros.json (cartões e as palavras "tg" de cada um) e concierge/o/<id>.json (a ficha completa, baixada só
     quando o cliente abre "Me explica"), montados por ferramentas/concierge_outros.py com o que a loja escreveu em cada página
     e a ficha em números dos relógios. Cremes e body splash pelo cheiro e com o perfume da mesma fragrância ("monte o
     conjunto"); skincare pelo cuidado; relógios por para quem, estilo, valor e pulso. 16/12/2026, pedido do Nevander
     ("vamos fazer todo o trabalho que foi feito nos perfumes para esses produtos também... chique demais"): ficha completa,
     nome digitado responde na hora ("seiko", "body splash yara"), pedido livre ("relógio de mergulho até 3 mil", "creme de
     baunilha"), comparar relógios lado a lado, "no seu pulso" e "ver em vídeo", e o botão "Me explica" na página do produto. */
  var OUT = null, OPOR = {}, opedido = null, OXQ = {}, ODET = {};
  function carregaOutros(cb) {
    cb = cb || function () {};
    if (OUT) { cb(OUT); return; }
    if (opedido) { opedido.push(cb); return; }
    opedido = [cb];
    var urls = [BASE + 'concierge/outros.json', BASE.replace('//cdn.', '//fastly.') + 'concierge/outros.json'];
    (function tenta() {
      var u = urls.shift();
      if (!u) { var f = opedido; opedido = null; f.forEach(function (c) { c(null); }); return; }
      fetch(u).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (o) {
        o.itens.forEach(function (x) {
          OPOR[x.i] = x; x._n = sa(x.m + ' ' + x.n).replace(/[^a-z0-9 ]/g, ' ').replace(/\s+/g, ' ');
          x._b = ' ' + x._n + ' ' + (x.tg || '') + ' ';
          (x.perf || []).forEach(function (pi) { (OXQ[pi] = OXQ[pi] || []).push(x); });
        });
        OUT = o; var f = opedido; opedido = null; f.forEach(function (c) { c(OUT); });
      }).catch(tenta);
    })();
  }
  function carregaOD(id, cb) {                     // a ficha completa de um item (concierge/o/<id>.json)
    if (ODET[id]) { cb(ODET[id]); return; }
    var urls = [BASE + 'concierge/o/' + id + '.json', BASE.replace('//cdn.', '//fastly.') + 'concierge/o/' + id + '.json'];
    (function tenta() {
      var u = urls.shift(); if (!u) { cb(null); return; }
      fetch(u).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (k) { ODET[id] = k; setTimeout(function () { cb(k); }, 0); }, tenta);   // erro de desenho não vira nova tentativa
    })();
  }
  var OTIPO = { creme: 'Creme hidratante', body: 'Body splash', pele: 'Skincare coreano', relogio: 'Relógio' };
  var MOVN = { auto: 'Automático', quartzo: 'Quartzo', solar: 'Solar', manual: 'Corda manual' };
  var MOVX = { auto: 'ganha corda sozinho com o movimento do pulso, sem pilha', quartzo: 'preciso e sem corda; a pilha dura anos', solar: 'carrega com qualquer luz, sem troca de pilha comum', manual: 'de corda manual: um ritual de poucos segundos por dia' };
  var VIDRO = { safira: ['Safira', 'resiste aos riscos do dia a dia'], mineral: ['Mineral', 'resistente e fácil de polir'], hardlex: ['Hardlex', 'o cristal reforçado da Seiko'], acrilico: ['Acrílico', 'o clássico abaulado dos anos 60'] };
  var PULN = { couro: 'couro', metal: 'aço', borracha: 'borracha', tecido: 'tecido' };
  var OCN = { t: 'trabalho', n: 'terno e eventos', d: 'dia a dia', v: 'viagem', p: 'praia e piscina', e: 'esporte', r: 'trilha', j: 'jantar e noite' };
  function curtoO(x) { return curtoO0(x).replace(/\s+\d+\s?(ml|g|unidades)\b.*$/i, '').trim() || curtoO0(x); }
  function curtoO0(x) { return x.n.replace(/^(Creme (Hidratante|Corporal|Facial Coreano)|Body Splash|Lo[çc][ãa]o Hidratante( Corporal)?|T[ôo]nico em Disco Coreano|M[áa]scara Facial Coreana|Patch para Olhos Coreano|Rel[óo]gio (Masculino|Feminino|Unissex))\s+/i, '').replace(new RegExp('^' + (x.m || '').replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\s+', 'i'), ''); }
  function fotoO(x, t) { return FOTO + (t || '300x300') + x.f; }
  function nomeO(x) { var n = curtoO(x); return x.t === 'relogio' ? n.replace(/\s+-?\s*[A-Z0-9][A-Z0-9.\-\/]*\d[A-Z0-9.\-\/]*$/, '').trim() || n : n; }
  function mini(lst) {                            // mini-cartões (foto, nome, linha e preço) que abrem a ficha
    return lst.length ? '<div class="lbcn-mn">' + lst.map(function (q) {
      if (q.s) return '<button type="button" data-a="det" data-id="' + q.i + '"><img loading="lazy" src="' + esc(foto(q, '120x120')) + '" alt=""><span><small>' + esc(q.m) + ' · perfume</small><b>' + esc(q.n) + '</b>' + (q.min ? '<em>a partir de ' + brl(q.min) + '</em>' : '') + '</span></button>';
      return '<button type="button" data-a="deto" data-id="' + q.i + '"><img loading="lazy" src="' + esc(fotoO(q, '120x120')) + '" alt=""><span><small>' + esc(q.m) + ' · ' + OTIPO[q.t].toLowerCase() + '</small><b>' + esc(nomeO(q)) + '</b><em>' + (q.t === 'relogio' ? esc(linhaRel(q)) + ' · ' : '') + brl(q.p) + '</em></span></button>';
    }).join('') + '</div>' : '';
  }
  function num(v, c) { return String(c ? Math.round(v * 10) / 10 : v).replace('.', ','); }
  function pulsoCm() { try { var v = parseFloat(localStorage.getItem('lbPulso')); return v >= 12 && v <= 24 ? v : 0; } catch (e) { return 0; } }
  function encaixe(x, cm) { var l = x.l2l || (x.diam ? x.diam * 1.2 : 0); if (!l || !cm) return ''; var q = l / (cm * 3.2); return q <= .78 ? 'd' : q <= .95 ? 'i' : q <= 1.03 ? 'm' : 'g'; }   // mesma conta do simulador da página do relógio
  var ENC = { d: ['Discreto no seu pulso', 'fica discreto e elegante, do jeito de um relógio social'], i: ['Ideal no seu pulso', 'a proporção ideal para a medida do seu pulso'], m: ['Marcante no seu pulso', 'marca presença sem passar da medida'], g: ['Grande no seu pulso', 'um relógio de presença, para quem gosta de ser notado'] };
  function linhaRel(x) { return [MOVN[x.mov] || '', x.diam ? num(x.diam) + ' mm' : '', x.agua ? x.agua + ' m' : '', x.vidro === 'safira' ? 'vidro de safira' : ''].filter(Boolean).join(' · '); }
  function cartaoO(x, rot) {
    var linha = x.t === 'relogio' ? linhaRel(x) : x.t === 'pele' ? (x.at ? 'Ativos: ' + x.at : '') : (x.nt || []).slice(0, 3).join(' · ');
    var pf = (x.perf || []).map(function (i) { return POR[i]; }).filter(Boolean)[0], en = x.t === 'relogio' ? encaixe(x, pulsoCm()) : '';
    return '<article class="lbcn-r lbcn-ro" data-oid="' + x.i + '"><a class="lbcn-ri" href="' + esc(x.u) + '"><img loading="lazy" src="' + esc(fotoO(x)) + '" alt="' + esc(x.n) + '"></a>' +
      '<div class="lbcn-rt">' + (rot ? '<span class="lbcn-pp">' + esc(rot) + '</span>' : '') + '<span class="lbcn-rm">' + esc(x.m) + ' · ' + OTIPO[x.t].toLowerCase() + '</span><h3>' + esc(nomeO(x)) + '</h3>' +
      (x.sub ? '<p class="lbcn-rn">' + esc(x.sub) + '</p>' : '') + '</div>' +
      (linha ? '<p class="lbcn-rb">' + esc(linha) + '</p>' : '') +
      (en ? '<p class="lbcn-pu"><b>' + ENC[en][0] + '</b> · ' + ENC[en][1] + '</p>' : '') +
      (x.lem ? '<p class="lbcn-mi">Na mesma pegada do ' + esc(x.lem) + '.</p>' : '') +
      (x.t === 'pele' && x.ben ? '<ul class="lbcn-rq">' + x.ben.slice(0, 3).map(function (b) { return '<li>' + esc(b) + '</li>'; }).join('') + '</ul>' : '') +
      (x.uso && x.t !== 'relogio' ? '<p class="lbcn-mi">' + esc(x.uso) + '</p>' : '') +
      (x.vs && x.vs[0] ? '<p class="lbcn-vs1"><b>Você sabia?</b> ' + esc(x.vs[0].replace(/^[^.]{1,40}\.\s/, '')) + '</p>' : x.casa ? '<p class="lbcn-vs1"><b>A marca.</b> ' + esc(x.casa) + '</p>' : '') +
      (pf ? '<button type="button" class="lbcn-vd" data-a="det" data-id="' + pf.i + '">Mesma fragrância do perfume ' + esc(pf.n) + ' (' + esc(pf.m) + ')</button>' : '') +
      '<div class="lbcn-ra"><button type="button" class="lbcn-add" data-a="addo" data-s="' + x.i + '">Adicionar · ' + brl(x.p) + '</button><button type="button" class="lbcn-mais" data-a="deto" data-id="' + x.i + '">Me explica ' + (x.t === 'relogio' ? 'este relógio' : x.t === 'body' ? 'este body splash' : x.t === 'pele' ? 'este cuidado' : 'este creme') + '</button></div></article>';
  }
  function mostraO(lista, txt, extra) {
    if (!lista.length) { diz('<p>Com essas escolhas não achei nada à venda agora. Quer trocar alguma coisa?</p>', chips([['outros', 'Começar de novo'], ['zap', 'Falar com a loja']], 'ajuste')); return; }
    if (txt) diz('<p>' + txt + '</p>');
    E.olista = lista; E.ovistos = 0; E.oextra = extra || ''; maisO();
  }
  function maisO() {
    var l = E.olista || [], lote = l.slice(E.ovistos, E.ovistos + 3); E.ovistos += lote.length;
    var b = d.createElement('div'); b.className = 'lbcn-rl'; b.innerHTML = lote.map(function (z) { return cartaoO(z[1], z[2]); }).join(''); CONV.appendChild(b);
    var rel = lote.filter(function (z) { return z[1].t === 'relogio'; }).length >= 2, op = [];
    if (E.ovistos < l.length && E.ovistos < 12) op.push(['omais', 'Ver mais três']);
    if (rel) op.push(['ocmp', 'Comparar lado a lado']);
    if (E.om === 'relogio') op.push(['oest', 'Mudar o estilo'], ['otet', 'Mudar o valor']);
    if (E.om === 'corpo') op.push(['oest', 'Mudar o cheiro']);
    var o = d.createElement('div'); o.className = 'lbcn-o';
    o.innerHTML = (E.oextra || '') + chips(op, 'oaj') + chips([['outros', 'Ver outra categoria'], ['zap', 'Falar com a loja']], 'ajuste'); CONV.appendChild(o);
    rola(b);
  }
  function estiloDe(x) {                           // cheiro de cremes e body splash pelas notas e pela fragrância que a loja escreveu
    var t = [x.sub || '', x.fr || '', (x.nt || []).join(', ')].join(', '), r = {};
    t.split(/,|\s+e\s+|·/).forEach(function (n) { var q = nota(n.trim()); if (q) q[2].forEach(function (k) { r[k] = (r[k] || 0) + 1; }); });
    EST.forEach(function (e) { if (new RegExp(sa(e[1]).split(/[ ,]/)[0]).test(sa(t))) r[e[0]] = (r[e[0]] || 0) + 2; });
    return r;
  }
  var PELE = [['manchas', 'Manchas e tom uniforme', /mancha|uniform|clare|kojic|k[óo]jic|txa|tranex|c[úu]rcuma|vitamina c|niacinamida/], ['firmeza', 'Firmeza e viço', /firme|elastic|pdrn|col[áa]geno|pept[íi]d|rejuvenesc|vi[çc]o/],
    ['hidratacao', 'Hidratação e pele de vidro', /hidrat|vidro|glass|hialur|barreira/], ['acalmar', 'Acalmar a pele', /acalm|calm|sens[íi]vel|irrit|vermelh/], ['olhos', 'Olheiras e olhar cansado', /olh|olheir|cafe[íi]na|desinch/]];
  var REL = [['social', 'Social e clássico', function (x) { return /s|i/.test(x.ct) || /n/.test(x.oi); }], ['esporte', 'Esportivo e mergulho', function (x) { return /m|c/.test(x.ct) || x.agua >= 200; }],
    ['crono', 'Cronógrafo', function (x) { return /k/.test(x.ct); }], ['dia', 'Para o dia a dia', function (x) { return /d|t/.test(x.oi + x.oc); }], ['viagem', 'Viagem (GMT)', function (x) { return /g/.test(x.ct) || /v/.test(x.oi); }],
    ['auto', 'Automático (mecânico)', function (x) { return x.mov === 'auto' || x.mov === 'manual'; }]];
  function outrosInicio() { E = novo(); E.modo = 'outros'; carregaOutros(); diz('<p>Além dos perfumes, eu conheço os relógios, os cremes e body splash e o skincare coreano da loja, com tudo o que a loja escreveu de cada um. O que você procura?</p>', chips([['relogio', 'Relógios'], ['corpo', 'Cremes e body splash'], ['pele', 'Skincare coreano']], 'oset')); }
  function outrosPasso() {
    carregaOutros(function (o) {
      if (!o) { diz('<p>Não consegui abrir essa parte do catálogo agora. Tente de novo em instantes.</p>'); return; }
      var it = o.itens, m = E.om;
      if (m === 'corpo') {
        if (!E.ot) return diz('<p>Prefere creme ou body splash? O creme hidrata e segura o cheiro na pele por mais tempo; o body splash é mais leve, refresca e dá para reaplicar ao longo do dia.</p>', chips([['creme', 'Creme'], ['body', 'Body splash'], ['ambos', 'Tanto faz'], ['pele', 'Skincare coreano']], 'otp'));
        if (!E.oe) return diz('<p>Qual cheiro te atrai?</p>', quadros(QZE.filter(function (q) { return /doce|baunilha|fresco|floral|frutado|ambar|atalcado/.test(q[0]); }).map(function (q) { return [q[0], q[1], q[2], q[3], q[4], '']; }), 'oest'));
        var l = it.filter(function (x) { return (x.t === 'creme' || x.t === 'body') && (E.ot === 'ambos' || x.t === E.ot) && (!E.og || !/\b(masculino|feminino)\b/.test(x.tg || '') || (E.og === 'M' ? /\bmasculino\b/ : /\bfeminino\b/).test(x.tg)); }).map(function (x) { var r = estiloDe(x); return [(r[E.oe] || 0) * 10 + (x.perf ? 3 : 0), x, x.perf ? 'Mesma fragrância de um perfume da loja' : '']; }).filter(function (z) { return z[0] >= 10; }).sort(function (a, b) { return b[0] - a[0]; });
        return mostraO(l, 'Estes têm o cheiro que você escolheu' + (E.ot === 'creme' ? ' e hidratam a pele' : '') + '. Toque em "Me explica" para ver as notas, como usar e o perfume da mesma fragrância:');
      }
      if (m === 'pele') {
        if (!E.oe) return diz('<p>O que você quer cuidar na pele?</p>', chips(PELE.map(function (x) { return [x[0], x[1]]; }), 'oest'));
        var rx = PELE.filter(function (x) { return x[0] === E.oe; })[0][2];
        var lp = it.filter(function (x) { return x.t === 'pele'; }).map(function (x) { var t = sa([x.sub, x.at, (x.ben || []).join(' '), (x.ing || []).join(' '), x.para, x.n].join(' ')), n = (t.match(new RegExp(rx.source, 'g')) || []).length; return [n, x, '']; }).filter(function (z) { return z[0] > 0; }).sort(function (a, b) { return b[0] - a[0]; });
        return mostraO(lp, 'Do skincare coreano da loja, estes cuidam disso:');
      }
      if (m === 'relogio') {
        var gs = {}; it.forEach(function (x) { if (x.t === 'relogio') gs[x.g] = 1; });
        if (E.og == null && (gs.F || gs.U) && gs.M) return diz('<p>O relógio é para quem?</p>', chips([['M', 'Masculino'], ['F', 'Feminino'], ['', 'Tanto faz']], 'og'));
        if (!E.oe) return diz('<p>Qual estilo de relógio você procura?</p>', chips(REL.map(function (x) { return [x[0], x[1]]; }), 'oest'));
        if (E.otet == null) return diz('<p>Até quanto você quer investir?</p>', chips([[2500, 'Até R$ 2.500'], [5000, 'Até R$ 5.000'], [10000, 'Até R$ 10.000'], [0, 'Sem limite']], 'otet'));
        var f = REL.filter(function (x) { return x[0] === E.oe; })[0], cm = pulsoCm();
        var lr = it.filter(function (x) { return x.t === 'relogio' && (!E.og || x.g === E.og || x.g === 'U') && (!E.otet || x.p <= E.otet); }).map(function (x) { var en = encaixe(x, cm); return [(f[2](x) ? 10 : 0) + (x.vidro === 'safira' ? 1 : 0) + (en === 'i' ? 2 : en === 'g' ? -2 : 0), x, f[2](x) ? f[1] : '']; }).filter(function (z) { return z[0] >= 9; }).sort(function (a, b) { return b[0] - a[0] || a[1].p - b[1].p; });
        return mostraO(lr, 'Estes relógios combinam com o que você pediu' + (cm ? ', já pensando na medida do seu pulso' : '') + ':', lr.length ? '<a class="lbcn-zap lbcn-zq" href="' + esc(lr[0][1].u) + '#quiz">Fazer o quiz completo dos relógios</a>' : '');
      }
    });
  }
  // na ficha do perfume e na sacola: o mesmo cheiro no corpo (creme e body splash da mesma fragrância)
  function mesmoCheiro(pid, cb) { carregaOutros(function (o) { cb(o ? (OXQ[pid] || []) : []); }); }

  /* ---- pedido livre e nome digitado (16/12/2026) ---- */
  var OTIPO_RX = [['relogio', /\b(relogio|relogios|relojo|relogo|seiko|tissot|citizen|orient|invicta|timex|technos|mido|cronografo|cronometro)\b/], ['body', /\b(body|splash|mist|bruma|nevoa)\b/],
    ['creme', /\b(creme|cremes|hidratante|hidratantes|hidratacao|locao|pomada)\b/], ['pele', /\b(skincare|skin care|medicube|serum|tonico|mascara facial|manchas|olheiras?|colageno|niacinamida)\b/]];
  var OTIPO_PAL = /^(relogio|relogios|relojo|relogo|body|splash|mist|creme|cremes|hidratante|hidratantes|hidratacao|locao|skincare|skin|care)$/;
  var OENCHE = /^(o|a|os|as|de|do|da|dos|das|um|uma|uns|umas|e|ou|que|com|sem|para|pra|pro|por|no|na|nos|nas|em|me|eu|meu|minha|quero|queria|procuro|preciso|tem|voces|vcs|algum|alguma|indica|indique|mostra|mostre|ver|quais|qual|tipo|bem|mais|muito|ate|reais|real|rs|mil|masculino|feminino|unissex|ele|ela|homem|mulher|marido|esposa|namorado|namorada|pai|mae|presente|presentear|bom|boa|bonito|bonita|lindo|linda|\d+)$/;
  var ACENTO = { citrico: 'cítrico', ambar: 'âmbar', aco: 'aço', titanio: 'titânio', japones: 'japonês', suico: 'suíço', cronografo: 'cronógrafo', automatico: 'automático', classico: 'clássico', mecanico: 'mecânico', diario: 'diário', calendario: 'calendário', escritorio: 'escritório', natacao: 'natação', exibicao: 'fundo de exibição', medio: 'médio', luminoso: 'luminoso', almiscarado: 'almiscarado', baunilha: 'baunilha', cafe: 'café', hidratacao: 'hidratação', nevoa: 'névoa', lirio: 'lírio', pessego: 'pêssego', macia: 'macia' };
  function querOutros(t) {
    var s = sa(t).replace(/[^a-z0-9 ]/g, ' ');
    if (E.modo === 'outros' || OTIPO_RX.some(function (r) { return r[1].test(s); })) return true;
    if (!OUT) return false;
    var ws = s.split(/\s+/).filter(function (x) { return x.length > 2 && !OENCHE.test(x); });
    return ws.length > 0 && ws.length <= 5 && OUT.itens.some(function (x) { return ws.every(function (w) { return x._n.indexOf(w) >= 0; }); });
  }
  function achaOutros(t) {                         // ids de relógios, cremes e body splash citados pelo nome (para a IA)
    if (!OUT) return [];
    var ws = sa(t).replace(/[^a-z0-9 ]/g, ' ').split(/\s+/).filter(function (x) { return x.length > 2 && !OENCHE.test(x) && !OTIPO_PAL.test(x); });
    if (!ws.length) return [];
    return OUT.itens.filter(function (x) { return ws.every(function (w) { return x._n.indexOf(w) >= 0; }); }).slice(0, 4).map(function (x) { return x.i; });
  }
  function outrosLivre(t) {
    if (!OUT) return false;
    var s = sa(t).replace(/[^a-z0-9 ]/g, ' ').replace(/\s+/g, ' ').trim(), tipo = '';
    OTIPO_RX.forEach(function (r) { if (!tipo && r[1].test(s)) tipo = r[0]; });
    var tipoTexto = tipo;
    if (!tipo && E.modo === 'outros') tipo = { relogio: 'relogio', pele: 'pele' }[E.om] || (E.om === 'corpo' ? (E.ot === 'creme' || E.ot === 'body' ? E.ot : 'corpo') : '');
    var teto = 0, m = s.match(/(?:ate|menos de|no maximo|maximo de|por|uns|r\$)\s*(\d{1,3}(?:[ .]?\d{3})*|\d+)\s*(mil)?/) || s.match(/(\d+)\s*(mil|reais|conto)/);
    if (m) { teto = +String(m[1]).replace(/[ .]/g, '') * (m[2] === 'mil' ? 1000 : 1); if (teto && teto < 100 && /mil/.test(m[0])) teto *= 1000; }
    var g = /\b(masculin\w*|homem|homens|marido|namorado|pai|para ele|pra ele)\b/.test(s) ? 'M' : /\b(feminin\w*|mulher|mulheres|esposa|namorada|mae|para ela|pra ela)\b/.test(s) ? 'F' : '';
    var ws = s.split(' ').filter(function (x) { return x.length > 1 && !OENCHE.test(x); });
    var pede = ws.filter(function (x) { return !OTIPO_PAL.test(x); });
    var doTipo = function (x) { return !tipo || x.t === tipo || (tipo === 'corpo' && (x.t === 'creme' || x.t === 'body')); };
    var temW = function (x, w) { return x._b.indexOf(' ' + w) >= 0 || (w.length >= 5 && x._b.indexOf(' ' + w.slice(0, w.length - 1)) >= 0); };
    // 1) pelo nome: "seiko", "prx", "body splash yara", "creme athena"
    var nomeL = pede.length ? OUT.itens.filter(function (x) { return doTipo(x) && pede.every(function (w) { return (' ' + x._n).indexOf(' ' + w) >= 0; }); }) : [];
    if (nomeL.length === 1 && pede.length) { uso('con_atalho_o'); abreDetO(nomeL[0].i); return true; }
    var lst, txt;
    if (nomeL.length) {
      lst = nomeL.filter(function (x) { return !teto || x.p <= teto; }).map(function (x) { return [1, x, '']; });
      var mk = nomeL.every(function (x) { return x.m === nomeL[0].m; }) ? nomeL[0].m : '';
      txt = (mk ? 'Estes são ' + (tipo === 'relogio' || nomeL[0].t === 'relogio' ? 'os relógios' : 'os produtos') + ' <b>' + esc(mk) + '</b> à venda agora' : 'Achei estes na loja') + (teto ? ' até ' + brl(teto).replace(',00', '') : '') + ':';
    } else {
      // 2) pelo que a pessoa quer: "relógio de mergulho até 3 mil", "body splash doce", "creme de baunilha para ela"
      if (!tipoTexto && !pede.length) return false;
      if (!pede.length && !teto) {
        E = novo(); E.modo = 'outros'; E.om = tipo === 'relogio' || tipo === 'pele' ? tipo : 'corpo'; if (tipo === 'creme' || tipo === 'body') E.ot = tipo; if (g) E.og = g;
        outrosPasso(); return true;
      }
      var cand = OUT.itens.filter(function (x) { return doTipo(x) && (!teto || x.p <= teto) && (!g || !x.g || x.g === g || x.g === 'U') && (!g || x.t === 'relogio' || !/\b(masculino|feminino)\b/.test(x.tg || '') || (g === 'M' ? /\bmasculino\b/ : /\bfeminino\b/).test(x.tg)); });
      var sc = cand.map(function (x) { var n = pede.filter(function (w) { return temW(x, w); }); return [n.length * 10 + (x.vidro === 'safira' ? 1 : 0), x, n]; }).filter(function (z) { return z[0] >= 10 || !pede.length; });
      if (!tipoTexto && !sc.length) return false;
      var mx = sc.reduce(function (a, z) { return Math.max(a, z[0]); }, 0);
      lst = sc.filter(function (z) { return z[0] >= mx - 1; }).sort(function (a, b) { return b[0] - a[0] || (tipo === 'relogio' ? a[1].p - b[1].p : 0); })
        .map(function (z) { return [z[0], z[1], z[2].length ? z[2].map(function (w) { return ACENTO[w] || w; }).join(' · ') : '']; });
      if (!lst.length) {
        diz('<p>Com tudo isso junto não achei ' + (tipo === 'relogio' ? 'relógio' : 'nada') + ' à venda agora. Quer escolher pelos passos?</p>', chips([[tipo === 'relogio' ? 'relogio' : tipo === 'pele' ? 'pele' : 'corpo', 'Escolher pelos passos']], 'oset') + chips([['zap', 'Falar com a loja']], 'ajuste'));
        return true;
      }
      txt = (mx >= pede.length * 10 ? 'Estes têm o que você pediu' : 'Não achei com tudo isso junto; estes são os que mais chegam perto') + (teto ? ', até ' + brl(teto).replace(',00', '') : '') + ':';
    }
    uso('con_livre_o');
    E.modo = 'outros'; E.om = (lst[0] && lst[0][1].t === 'relogio') ? 'relogio' : (lst[0] && lst[0][1].t === 'pele') ? 'pele' : 'corpo';
    mostraO(lst, txt);
    return true;
  }

  /* ---- ficha completa: "Me explica este relógio / creme / body splash" (16/12/2026) ---- */
  var VOLTA = '<button type="button" class="lbcn-v" data-a="volta"><svg aria-hidden="true" width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M10 3L5 8l5 5"/></svg>Voltar à conversa</button>';
  function abreDetO(id) {
    var x = OPOR[id], el = EL.querySelector('.lbcn-d'); if (!x) return;
    uso('con_ficha_o'); memPoe('viuo', id);
    el.hidden = false; el.scrollTop = 0;
    el.innerHTML = VOLTA + '<p class="lbcn-car">Buscando tudo o que a loja escreveu sobre ' + (x.t === 'relogio' ? 'este relógio' : 'ele') + '…</p>';
    carregaOD(id, function (k) { if (el.hidden) return; el.innerHTML = fichaO(x, k || {}); el.scrollTop = 0; });
  }
  function pars(a) { return (typeof a === 'string' ? [a] : a || []).map(function (t) { return '<p>' + esc(t) + '</p>'; }).join(''); }
  function kvs(a) { return '<dl class="lbcn-fx">' + (a || []).map(function (k) { return k[0] ? '<dt>' + esc(k[0]) + '</dt><dd>' + esc(k[1]) + '</dd>' : '<dd class="lbcn-fx1">' + esc(k[1]) + '</dd>'; }).join('') + '</dl>'; }
  function vsLista(a) { return (a || []).length ? '<ul class="lbcn-vs">' + a.map(function (v) { var t = typeof v === 'string' ? v : (v[0] ? v[0] + ' ' : '') + v[1], i = t.indexOf('. '); return '<li>' + (i > 0 && i < 60 ? '<b>' + esc(t.slice(0, i)) + '.</b> ' + esc(t.slice(i + 2)) : esc(t)) + '</li>'; }).join('') + '</ul>' : ''; }
  function faqH(a) { return (a || []).map(function (f) { return '<details><summary>' + esc(f[0]) + '</summary><p>' + esc(f[1]) + '</p></details>'; }).join(''); }
  function numerosRel(x) {                         // o relógio em números, cada número com o que ele quer dizer
    var T = [];
    if (x.diam) T.push([num(x.diam), 'mm', 'Diâmetro', x.diam <= 38 ? 'discreto e clássico' : x.diam < 42 ? 'o tamanho mais versátil' : 'presença no pulso']);
    if (x.esp) T.push([num(x.esp), 'mm', 'Espessura', x.esp <= 11 ? 'fino: passa por baixo do punho da camisa' : x.esp <= 13 ? 'na medida para o dia a dia' : 'robusto, de presença']);
    if (x.l2l) T.push([num(x.l2l), 'mm', 'Ponta a ponta', 'é o que diz se ele cabe no pulso']);
    if (x.agua) T.push([x.agua, 'm', 'Resistência à água', x.agua >= 200 ? 'mergulho livre, snorkel e mar' : x.agua >= 100 ? 'natação, praia e piscina' : x.agua >= 50 ? 'chuva e banho rápido' : 'chuva e respingos']);
    if (x.res) T.push([x.res, 'h', 'Reserva de marcha', 'tempo que ele fica fora do pulso e continua andando']);
    if (x.freq) T.push([Math.round(x.freq / 3600), '/s', 'Batidas', num(x.freq).replace(/\B(?=(\d{3})+(?!\d))/g, '.') + ' por hora: o ponteiro de segundos desliza']);
    if (x.peso) T.push([x.peso, 'g', 'Peso', x.peso <= 100 ? 'leve no pulso' : 'peso de relógio robusto']);
    return T.length ? '<div class="lbcn-nr">' + T.map(function (t) { return '<div><b>' + esc(t[0]) + '<small>' + t[1] + '</small></b><span>' + t[2] + '</span><em>' + esc(t[3]) + '</em></div>'; }).join('') + '</div>' : '';
  }
  function pulsoH(x) {
    var cm = pulsoCm(), en = encaixe(x, cm);
    return '<div class="lbcn-pw" data-oid="' + x.i + '">' + (en ? '<p><b>' + ENC[en][0] + '.</b> Com ' + num(cm, 1) + ' cm de pulso, ' + ENC[en][1] + '.</p>' : '<p>Me diga a medida do seu pulso que eu digo como ele fica em você (meça com uma fita ou um barbante, logo acima do osso do punho).</p>') +
      '<div class="lbcn-pwf"><input type="number" inputmode="decimal" min="12" max="24" step="0.5" aria-label="Medida do pulso em centímetros" placeholder="' + (cm ? num(cm, 1) : 'Ex.: 17') + '"><span>cm</span><button type="button" data-a="pulso">' + (cm ? 'Trocar' : 'Ver no meu pulso') + '</button></div>' +
      '<p class="lbcn-mi">A medida fica guardada só neste aparelho e vale para todos os relógios do site.</p></div>';
  }
  function semelhantes(x) {                        // com a mesma proposta: mesmo tipo de relógio, ocasiões parecidas e preço por perto
    var l = OUT.itens.filter(function (y) { return y.t === x.t && y.i !== x.i; }).map(function (y) {
      var sc = 0, k;
      if (x.t === 'relogio') { for (k = 0; k < (x.ct || '').length; k++) if ((y.ct || '').indexOf(x.ct[k]) >= 0) sc += 3; for (k = 0; k < (x.oi || '').length; k++) if ((y.oi || '').indexOf(x.oi[k]) >= 0) sc += 1; if (y.mov === x.mov) sc += 1; }
      else { var a = estiloDe(x), b = estiloDe(y); for (k in a) if (b[k]) sc += Math.min(a[k], b[k]); if (y.m === x.m) sc += 1; }
      sc -= Math.abs(Math.log((y.p || 1) / (x.p || 1)));
      return [sc, y];
    }).filter(function (z) { return z[0] > 0; }).sort(function (a, b) { return b[0] - a[0]; });
    return l.slice(0, 3).map(function (z) { return z[1]; });
  }
  function fichaO(x, k) {
    var rel = x.t === 'relogio', cp = x.t === 'creme' || x.t === 'body', pr = rel ? 'o relógio' : x.t === 'body' ? 'o body splash' : x.t === 'pele' ? 'o produto' : 'o creme';
    var h = VOLTA + '<article class="lbcn-e lbcn-eo" data-oid="' + x.i + '"><div class="lbcn-ef"><img src="' + esc(fotoO(x, '600x700')) + '" alt="' + esc(x.n) + '"></div>' +
      '<span class="lbcn-rm">' + esc(x.m) + ' · ' + OTIPO[x.t].toLowerCase() + (rel && x.orig ? ' · ' + (x.orig === 'suico' ? 'suíço' : 'japonês') : '') + '</span><h3>' + esc(nomeO(x)) + '</h3>' +
      (x.sub ? '<p class="lbcn-es">' + esc(x.sub) + '</p>' : '') +
      (rel ? '<p class="lbcn-rb">' + esc(linhaRel(x)) + '</p>' : '') +
      '<div class="lbcn-ra"><button type="button" class="lbcn-add" data-a="addo" data-s="' + x.i + '">Adicionar à sacola · ' + brl(x.p) + '</button></div>' +
      (rel && x.vd ? '<button type="button" class="lbcn-vid" data-a="ovid" data-id="' + x.i + '" data-vd="' + esc(x.vd) + '"><svg aria-hidden="true" width="16" height="16" viewBox="0 0 16 16"><path d="M5 3.5v9l7.5-4.5z" fill="currentColor"/></svg>Ver em vídeo' + (x.vt ? ' · ' + x.vt + ' s' : '') + '</button>' : '');
    h += bloco('Em poucas palavras', pars((k.ab || []).slice(0, 1)) + (k.resumo ? pars(k.resumo) : ''));
    if (rel) {
      h += bloco('O relógio em números', numerosRel(x) + (x.mov ? '<p class="lbcn-mi"><b>' + MOVN[x.mov] + ':</b> ' + MOVX[x.mov] + '.' + (VIDRO[x.vidro] ? ' <b>Vidro ' + VIDRO[x.vidro][0].toLowerCase() + ':</b> ' + VIDRO[x.vidro][1] + '.' : '') + (x.pul ? ' <b>Pulseira:</b> ' + PULN[x.pul] + '.' : '') + '</p>' : ''));
      h += bloco('No seu pulso', pulsoH(x));
      h += bloco('Destaques', (k.dest || []).length ? '<ul class="lbcn-dl">' + k.dest.map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('') + '</ul>' : '');
      (k.des || []).forEach(function (s) { h += bloco(esc(s[0]), pars(s[1])); });
      h += bloco(esc(k.dossieT || 'A história do modelo'), pars(k.dossie));
      var fe = k.feito || [], lead = fe.filter(function (f) { return /^Feito para/i.test(f[0]); })[0], ocs = fe.filter(function (f) { return f !== lead; });
      h += bloco('Feito para quê e onde usar', (lead ? '<p><b>' + esc(lead[0]) + '</b> ' + esc(lead[1]) + '</p>' : '') + (ocs.length ? '<ul class="lbcn-oc">' + ocs.map(function (o) { return '<li class="' + (/^Ideal/i.test(o[0]) ? 'lbcn-oci' : '') + '"><b>' + esc(o[0]) + '</b> ' + esc(o[1]) + '</li>'; }).join('') + '</ul>' : ''));
      if (k.marca) h += bloco(esc(k.marca.t), pars(k.marca.p) + '<ol class="lbcn-tl">' + (k.marca.l || []).map(function (m) { return '<li><b>' + esc(m[0]) + '</b><span>' + esc(m[1]) + '</span></li>'; }).join('') + '</ol>');
    } else {
      h += bloco('Como é o cheiro', pars(k.sens));
      var cam = '', ns = k.notas || [], rot = [['topo|sa[íi]da', 0], ['cora', 1], ['fundo|base', 2]];
      ns.forEach(function (c) {
        var lb = c[0] || 'Notas', ci = -1; rot.forEach(function (r) { if (new RegExp(r[0], 'i').test(lb)) ci = r[1]; });
        var notas = c[1].split(/,\s*|\s+e\s+/).map(function (n) { return n.trim(); }).filter(Boolean);
        cam += '<div class="lbcn-ca"><h5>' + (ci >= 0 ? CAMADA[ci][0] + ' <small>' + CAMADA[ci][1] + '</small>' : 'As notas') + '</h5><dl>' + notas.slice(0, 6).map(function (n) { var q = nota(n); return '<dt>' + esc(n.charAt(0).toUpperCase() + n.slice(1)) + '</dt><dd>' + esc(q ? q[1] : 'entra para dar nuance ao conjunto') + '.</dd>'; }).join('') + '</dl></div>';
      });
      h += bloco('As notas e o papel de cada uma', cam);
      if (cp) { var es = estiloDe(x), fk = Object.keys(es).sort(function (a, b) { return es[b] - es[a]; }).slice(0, 3).filter(function (f) { return ESTK[f]; }); h += bloco('O estilo', fk.length ? '<p class="lbcn-es">' + esc(fk.map(function (f) { return ESTK[f][1]; }).join(' · ')) + '</p><p>' + esc(ESTK[fk[0]][4]) + '</p>' : ''); }
      h += bloco('Benefícios', (k.ben || []).length ? '<ul class="lbcn-dl">' + k.ben.map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('') + '</ul>' : '');
      h += bloco('Ingredientes principais', (k.ing || []).length ? '<ul class="lbcn-dl">' + k.ing.map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('') + '</ul>' : '');
      h += bloco('Como usar', pars(k.uso) + (cp ? '<p class="lbcn-ci"><b>O truque das camadas.</b> ' + (x.t === 'creme' ? 'O creme hidrata e prepara a pele: passe depois do banho, espere absorver e finalize com o perfume. A pele hidratada segura melhor a fragrância.' : 'O body splash é leve: use à vontade depois do banho e ao longo do dia. Para durar mais, passe antes um creme da mesma linha e finalize com o perfume.') + '</p>' : ''));
      if (cp) {
        var pfs = (x.perf || []).map(function (i) { return POR[i]; }).filter(Boolean), par = (x.par || []).map(function (i) { return OPOR[i]; }).filter(Boolean);
        h += bloco('Monte o conjunto', pfs.length || par.length ? '<p>O mesmo cheiro em mais de um formato faz a fragrância durar mais e ficar mais presente: ' + (x.t === 'creme' ? 'o creme prepara a pele' : 'o body splash refresca') + ' e o perfume finaliza.</p>' + mini(pfs.concat(par)) : '');
        var lm = k.lembra;
        h += bloco('Na mesma pegada de', lm ? '<p>Quem gosta do <b>' + esc(lm.n) + '</b>' + (lm.m ? ', da ' + esc(lm.m) + ',' : '') + ' costuma gostar ' + (x.t === 'body' ? 'deste body splash' : 'deste creme') + '.</p>' + pars(k.lembraP) +
          (lm.i && POR[lm.i] ? '<p class="lbcn-mi">O ' + esc(lm.n) + ' também está na loja:</p>' + mini([POR[lm.i]]) : '') +
          (lm.u ? '<p class="lbcn-mi"><a href="' + esc(lm.u) + '">Ver todos os perfumes parecidos com o ' + esc(lm.n) + '</a></p>' : '') : '');
      }
    }
    h += bloco('Para quem é', pars(k.quem) || (x.quem ? '<p>' + esc(x.quem.charAt(0).toUpperCase() + x.quem.slice(1)) + '.</p>' : ''));
    h += bloco('Você sabia?', vsLista(k.vs));
    if (!rel) h += bloco(k.casaT ? 'A ' + esc(k.casaT) : 'A casa ' + esc(x.m), pars(k.casa) || (k.casa1 ? '<p>' + esc(k.casa1) + '</p>' : ''));
    if (!rel && k.marca) h += bloco(esc(k.marca.t), pars(k.marca.p) + '<ol class="lbcn-tl">' + (k.marca.l || []).map(function (m) { return '<li><b>' + esc(m[0]) + '</b><span>' + esc(m[1]) + '</span></li>'; }).join('') + '</ol>');
    h += bloco('Ficha técnica', (k.ficha || []).length ? '<details' + (rel ? '' : ' open') + '><summary>' + (rel ? 'Ver a ficha completa' : 'Ver os detalhes') + '</summary>' + kvs(k.ficha) + '</details>' : '');
    h += bloco('Perguntas frequentes', faqH(k.faq));
    var sm = OUT ? semelhantes(x) : [];
    h += bloco(rel ? 'Com a mesma proposta' : 'Você também pode gostar', sm.length ? mini(sm) + (rel ? '<div class="lbcn-o"><button type="button" data-a="ocmp" data-ids="' + [x.i].concat(sm.slice(0, 2).map(function (q) { return q.i; })).join(',') + '">Comparar com estes lado a lado</button></div>' : '') : '');
    if (iaLigada() && IA_OUT) h += '<form class="lbcn-pf" data-id="' + x.i + '"><label for="lbcnpf' + x.i + '">Ficou alguma dúvida sobre ' + pr + '?</label><div><input id="lbcnpf' + x.i + '" type="text" autocomplete="off" enterkeyhint="send" placeholder="' + (rel ? 'Ex.: dá para nadar com ele?' : 'Ex.: dura quanto tempo na pele?') + '"><button type="submit" aria-label="Perguntar"><svg aria-hidden="true" width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M3 10h13M11 5l5 5-5 5"/></svg></button></div></form>';
    h += '<p class="lbcn-fo"><a href="' + esc(x.u) + '">Abrir a página ' + (rel ? 'do relógio' : x.t === 'body' ? 'do body splash' : 'do produto') + '</a></p></article>';
    return h;
  }
  function videoO(bt) {                            // o vídeo do relógio (o mesmo da página dele), só quando o cliente toca
    var id = bt.getAttribute('data-id'), vd = bt.getAttribute('data-vd'), u = 'https://cdn.jsdelivr.net/gh/suedgrisoni/lojabit-site@' + vd + '/v/' + id;
    var v = d.createElement('video'); v.className = 'lbcn-vv'; v.controls = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.poster = u + '.jpg'; v.src = u + '.mp4';
    v.onerror = function () { if (v.src.indexOf('//cdn.') > 0) v.src = v.src.replace('//cdn.', '//fastly.'); };
    bt.parentNode.replaceChild(v, bt); uso('con_video_o');
    try { var pr = v.play(); if (pr && pr.catch) pr.catch(function () {}); } catch (e) {}
  }
  function comparaO(ids) {                         // relógios lado a lado
    var xs = ids.map(function (i) { return OPOR[i]; }).filter(function (x) { return x && x.t === 'relogio'; }).slice(0, 3), n = xs.length;
    if (n < 2) { diz('<p>Para comparar, escolha pelo menos dois relógios.</p>'); return; }
    var cm = pulsoCm(), lin = [
      ['Movimento', function (x) { return MOVN[x.mov] || '—'; }], ['Diâmetro', function (x) { return x.diam ? num(x.diam) + ' mm' : '—'; }], ['Espessura', function (x) { return x.esp ? num(x.esp) + ' mm' : '—'; }],
      ['Água', function (x) { return x.agua ? x.agua + ' m' : '—'; }], ['Vidro', function (x) { return VIDRO[x.vidro] ? VIDRO[x.vidro][0] : '—'; }], ['Reserva de marcha', function (x) { return x.res ? x.res + ' horas' : (x.mov === 'auto' ? '—' : 'não precisa'); }],
      ['Pulseira', function (x) { return PULN[x.pul] || '—'; }], ['Ideal para', function (x) { return (x.oi || '').split('').map(function (c) { return OCN[c]; }).filter(Boolean).join(', ') || '—'; }]];
    if (cm) lin.push(['No seu pulso', function (x) { var e = encaixe(x, cm); return e ? ENC[e][0].replace(' no seu pulso', '') : '—'; }]);
    var h = '<div class="lbcn-cmp" style="--n:' + n + '"><p class="lbcn-cmk">Lado a lado</p><div class="lbcn-cg">';
    xs.forEach(function (x) { h += '<div class="lbcn-ch"><a href="' + esc(x.u) + '"><img loading="lazy" src="' + esc(fotoO(x, '200x200')) + '" alt=""></a><span class="lbcn-rm">' + esc(x.m) + '</span><b>' + esc(nomeO(x).replace(/\s+(Autom[áa]tico|Quartzo|Solar|Cron[óo]grafo|\d+[,.]?\d*\s?mm)\b.*$/i, '') || nomeO(x)) + '</b></div>'; });
    lin.forEach(function (l) { h += '<p class="lbcn-cl">' + l[0] + '</p>' + xs.map(function (x) { return '<div class="lbcn-cc lbcn-ct">' + esc(l[1](x)) + '</div>'; }).join(''); });
    h += xs.map(function (x) { return '<div class="lbcn-cb" data-oid="' + x.i + '"><span><b>' + brl(x.p) + '</b></span><button type="button" class="lbcn-add" data-a="addo" data-s="' + x.i + '">Adicionar</button></div>'; }).join('');
    h += '</div>';
    var ag = xs.slice().sort(function (a, b) { return (b.agua || 0) - (a.agua || 0); })[0], fi = xs.filter(function (x) { return x.esp; }).sort(function (a, b) { return a.esp - b.esp; })[0];
    var dica = [];
    if (ag && ag.agua >= 200) dica.push('Para água e aventura, o ' + esc(curtoO(ag).split(' ').slice(0, 3).join(' ')) + ' (' + ag.agua + ' m).');
    if (fi && fi.esp <= 12) dica.push('Para usar com camisa social, o ' + esc(curtoO(fi).split(' ').slice(0, 3).join(' ')) + ', o mais fino (' + num(fi.esp) + ' mm).');
    if (dica.length) h += '<p class="lbcn-cr">' + dica.join(' ') + '</p>';
    h += '</div>';
    diz(h); uso('con_cmp_o');
  }


  /* ---------------- PRESENTE DE NATAL COMPLETO (06/12/2026) ----------------
     De 15/11 a 24/12: "Presente de Natal" no menu. Indica (fluxo do presente), mostra se chega antes do Natal pelo CEP
     (o mesmo cálculo de frete do site, /carrinho/frete; o CEP não vai para a IA nem fica guardado), e escreve a mensagem
     do cartão com a IA (a loja faz o cartão com a mensagem quando o cliente pede; o pedido vai pelo WhatsApp). */
  var NATAL = (function () { var a = new Date(Date.now() - 108e5), m = a.getUTCMonth(), d0 = a.getUTCDate(); return (m === 10 && d0 >= 15) || (m === 11 && d0 <= 24); })();
  var FER = ['2026-12-25', '2027-01-01', '2027-02-08', '2027-02-09', '2027-03-26', '2027-04-21', '2027-05-01', '2027-05-27', '2027-09-07', '2027-10-12', '2027-11-02', '2027-11-15', '2027-11-20', '2027-12-25'];
  var DSEM = ['dom', 'seg', 'ter', 'qua', 'qui', 'sex', 'sáb'];
  function diaUtil(x) { var w = x.getUTCDay(); return w && w < 6 && FER.indexOf(x.toISOString().slice(0, 10)) < 0; }
  function maisDia(x) { return new Date(x.getTime() + 864e5); }
  function chegaEm(n, base) {                      // mesma conta do site: conta a partir do próximo dia útil (pedido depois das 13h vai para o dia seguinte)
    var a = base || new Date(Date.now() - 108e5), x = new Date(Date.UTC(a.getUTCFullYear(), a.getUTCMonth(), a.getUTCDate()));
    if (!diaUtil(x) || (!base && a.getUTCHours() >= 13)) { do x = maisDia(x); while (!diaUtil(x)); }
    for (var i = 0; i < n; i++) { do x = maisDia(x); while (!diaUtil(x)); }
    return x;
  }
  function natalLimite() { var a = new Date(Date.now() - 108e5); return Date.UTC(a.getUTCFullYear(), 11, 23); }
  function fmtDia(x) { return DSEM[x.getUTCDay()] + '., ' + ('0' + x.getUTCDate()).slice(-2) + '/' + ('0' + (x.getUTCMonth() + 1)).slice(-2); }
  function ultimoDia(n) {                          // último dia para pedir e ainda chegar até 23/12
    var lim = natalLimite(), a = new Date(Date.now() - 108e5), x = new Date(Date.UTC(a.getUTCFullYear(), a.getUTCMonth(), a.getUTCDate())), ult = null;
    for (var k = 0; k < 40; k++) { if (diaUtil(x) && chegaEm(n, x).getTime() <= lim) ult = x; x = maisDia(x); }
    return ult;
  }
  function presenteAtual() {                       // o perfume do presente: o que foi para a sacola agora, senão o 1º do último resultado
    var m = memLe() || {}, ult = CONV ? [].slice.call(CONV.querySelectorAll('.lbcn-rl')).pop() : null, a = ult && ult.querySelector('article[data-id]');
    var id = (PRES_ID && POR[PRES_ID]) ? PRES_ID : a ? a.getAttribute('data-id') : (m.sac || [])[0];
    return POR[id] || null;
  }
  var PRES_ID = '';
  function natalFrete() {
    var p = presenteAtual(); if (!p) { diz('<p>Escolha primeiro o perfume do presente que eu confiro o prazo.</p>'); return; }
    var t = tamanhoIdeal(p);
    var b = diz('<p>Para saber se o <b>' + esc(p.n) + '</b> chega antes do Natal, digite o CEP de quem vai receber. Ele serve só para calcular o frete, como na página do perfume.</p>' +
      '<form class="lbcn-cep"><input type="text" inputmode="numeric" autocomplete="postal-code" maxlength="9" placeholder="00000-000" aria-label="CEP de entrega"><button type="submit">Ver prazos</button></form><div class="lbcn-cepr"></div>');
    var f = b.querySelector('form'), out = b.querySelector('.lbcn-cepr');
    f.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var cep = (f.querySelector('input').value || '').replace(/\D/g, '');
      if (cep.length !== 8) { out.innerHTML = '<p class="lbcn-mi">Confira o CEP: são 8 números.</p>'; return; }
      out.innerHTML = '<p class="lbcn-mi">Calculando…</p>';
      fetch('/carrinho/frete?cep=' + cep + '&produto_id=' + encodeURIComponent(t[3]) + '&quantidade=1', { credentials: 'same-origin' }).then(function (r) { return r.json(); }).then(function (l) {
        if (!l || !l.length || l.estado === 'erro') { out.innerHTML = '<p class="lbcn-mi">Não achei formas de envio para esse CEP. Confira o número ou fale com a loja.</p>'; return; }
        var lim = natalLimite(), linhas = l.filter(function (x) { return x.name; }).map(function (x) {
          var n = parseInt(x.deliveryTime, 10) || 0, ret = /retir/i.test(x.name), dt = chegaEm(n), ok = dt.getTime() <= lim;
          return { nome: ret ? 'Retirar na loja (Volta Redonda)' : x.name, preco: +x.price || 0, dt: dt, ok: ok, n: n, ret: ret, gratis: !+x.price && !ret };
        }).sort(function (a, b) { return (b.ok - a.ok) || a.preco - b.preco || a.dt - b.dt; });
        var melhor = linhas.filter(function (x) { return x.ok; })[0], gr = linhas.filter(function (x) { return x.gratis; })[0];
        var h = '<ul class="lbcn-fr">' + linhas.slice(0, 5).map(function (x) {
          return '<li' + (x === melhor ? ' class="lbcn-fbom"' : '') + '><span><b>' + esc(x.nome) + '</b><small>' + (x.ret ? 'pronto a partir de ' : 'chega até ') + fmtDia(x.dt) + '</small></span><span>' + (x.preco ? brl(x.preco) : 'grátis') + (x.ok ? '<em>a tempo para o Natal</em>' : '') + '</span></li>';
        }).join('') + '</ul>';
        if (melhor) h += '<p class="lbcn-mi">' + (melhor.gratis ? 'Com o frete grátis ele já chega a tempo.' : 'A opção marcada é a mais em conta que chega a tempo.') + '</p>';
        else h += '<p class="lbcn-mi">Pelo prazo de hoje, nenhuma forma de envio chega até 23/12 nesse CEP. Fale com a loja: dá para ver uma alternativa.</p>';
        if (gr && !gr.ok) { var ud = ultimoDia(gr.n); if (ud) h += '<p class="lbcn-mi">Com frete grátis, pedidos até ' + fmtDia(ud) + ' chegam antes do Natal.</p>'; }
        else if (gr && gr.ok) { var ud2 = ultimoDia(gr.n); if (ud2) h += '<p class="lbcn-mi">Com frete grátis, dá para pedir até ' + fmtDia(ud2) + ' e ainda chegar antes do Natal.</p>'; }
        out.innerHTML = h;
      }).catch(function () { out.innerHTML = '<p class="lbcn-mi">Não consegui calcular agora. Tente de novo em instantes.</p>'; });
    });
    try { f.querySelector('input').focus({ preventScroll: true }); } catch (e) {}
  }
  function cartaoPergunta() {
    var p = presenteAtual();
    E.cartao = 1;
    diz('<p>Vamos escrever a mensagem do cartão' + (p ? ' do <b>' + esc(p.n) + '</b>' : '') + '. Para quem é e qual o tom? Escreva aqui embaixo, por exemplo: <i>minha mãe, carinhoso</i> ou <i>meu namorado, romântico</i>.</p>');
    foca();
  }
  function cartaoTexto(t) {
    var p = presenteAtual(); E.cartao = 2;
    var q = 'Escreva a mensagem do cartão de ' + (E.natal || NATAL ? 'Natal' : 'presente') + ' que vai junto do presente' + (p ? ' (o perfume ' + nomeC(p) + ')' : '') + '. Para quem e tom: ' + t;
    if (iaLigada()) return perguntaIA(q);
    var tom = sa(t), ab = /roman|namor|espos|marido|amor/.test(tom) ? 'Para você, que deixa tudo mais bonito' : /divert|amig|brinc/.test(tom) ? 'Para alguém que é pura alegria' : 'Para você, com todo o carinho';
    var msg = ab + ': que este ' + (NATAL ? 'Natal' : 'presente') + ' traga momentos tão especiais quanto você.' + (p ? ' Escolhi o ' + p.n + ' pensando em você, para te acompanhar nos melhores dias.' : '') + ' Com carinho,';
    mostraCartao(msg);
  }
  function mostraCartao(msg) {
    E.cartao = 0;
    var b = diz('<div class="lbcn-ct2"><span class="lbcn-k">Mensagem do cartão</span><p>' + esc(msg) + '</p></div>' +
      '<div class="lbcn-cta"><button type="button" class="lbcn-mais" data-a="ccopia">Copiar mensagem</button><button type="button" class="lbcn-zap" data-a="cfim">Copiar e finalizar a compra</button></div>' +
      '<p class="lbcn-mi">A loja embala o presente e faz o cartão com a sua mensagem. Na finalização, cole a mensagem no campo <b>"Gostaria de enviar alguma observação?"</b>.</p>');
    b.setAttribute('data-msg', msg);
  }

  /* ---------------- COMPARADOR LADO A LADO (06/12/2026) ----------------
     Os 2 ou 3 perfumes do último resultado, lado a lado: doçura, frescor, amadeirado, fixação, projeção, quando usar e o
     fundo (a parte que fica). Só o lado bom: cada linha destaca quem vai mais longe nela; nada de "fraco" ou "ruim". */
  var EIXOS = [
    ['Doçura', { 'doce': 1, 'gourmand': 1, 'baunilha': .85, 'caramelo': .9, 'mel': .85, 'chocolate': .9, 'cacau': .85, 'lactônico': .7, 'amêndoa': .75, 'coco': .75 }, 'o mais doce', 'doce'],
    ['Frescor', { 'cítrico': 1, 'fresco': 1, 'aquático': 1, 'marinho': 1, 'ozônico': 1, 'verde': .85, 'especiado fresco': .8, 'herbal': .6, 'lavanda': .6, 'aromático': .5 }, 'o mais fresco', 'fresco'],
    ['Amadeirado', { 'amadeirado': 1, 'oud': .95, 'patchouli': .8, 'couro': .7, 'terroso': .7, 'esfumaçado': .7, 'tabaco': .7, 'musgo': .7, 'balsâmico': .6 }, 'o mais amadeirado', 'amadeirado']
  ];
  var NFIX = ['', 'suave', 'suave', 'moderada', 'longa', 'muito longa'], NPRO = ['', 'suave', 'suave', 'moderada', 'forte', 'muito forte'];
  function eixo(p, pesos) { var m = 0, k; for (k in pesos) { var v = (p.ac[k] || 0) * pesos[k]; if (v > m) m = v; } return Math.round(m); }
  function quandoP(p) {
    var tem = function (i) { return p.o.indexOf(i) >= 0; }, r = [];
    r.push((tem(0) && tem(2)) || tem(1) ? 'dia e noite' : tem(0) ? 'dia' : tem(2) ? 'noite' : '');
    r.push(tem(4) && tem(5) ? 'o ano todo' : tem(4) ? 'calor' : tem(5) ? 'frio' : '');
    r = r.filter(Boolean);
    return r.length ? r.join(' · ') : 'versátil';
  }
  function palavraEixo(v, nome) { return v >= 80 ? 'muito ' + nome : v >= 55 ? nome : v >= 30 ? nome + ' na medida' : v >= 15 ? 'um toque ' + nome : ''; }
  function compara(ids) {
    var ps = ids.map(function (i) { return POR[i]; }).filter(function (p) { return p && p.s.length; }).slice(0, 3), n = ps.length;
    if (n < 2) { diz('<p>Para comparar, peça pelo menos dois perfumes.</p>'); return; }
    var nome = function (p) { return esc(p.n); }, lin = [], dest = [];
    EIXOS.forEach(function (e) { var vs = ps.map(function (p) { return eixo(p, e[1]); }); lin.push([e[0], vs, vs.map(function (v) { return palavraEixo(v, e[3]); }), e[2]]); });
    lin.push(['Fixação', ps.map(function (p) { return (p.x || 0) * 20; }), ps.map(function (p) { return NFIX[p.x] || ''; }), 'o que dura mais na pele']);
    lin.push(['Projeção', ps.map(function (p) { return (p.j || 0) * 20; }), ps.map(function (p) { return NPRO[p.j] || ''; }), 'o de rastro mais presente']);
    var h = '<div class="lbcn-cmp" style="--n:' + n + '"><p class="lbcn-cmk">Lado a lado</p><div class="lbcn-cg">';
    ps.forEach(function (p) { var t = tamanhoIdeal(p); h += '<div class="lbcn-ch"><a href="' + esc(p.u) + '"><img loading="lazy" src="' + esc(fotoTam(p, t, '200x200')) + '" alt=""></a><span class="lbcn-rm">' + esc(p.m) + '</span><b>' + nome(p) + '</b></div>'; });
    lin.forEach(function (l) {
      var mx = Math.max.apply(null, l[1]), seg = l[1].slice().sort(function (a, b) { return b - a; })[1];
      if (!mx) return;
      var lider = mx >= 40 && mx - seg >= 12 ? l[1].indexOf(mx) : -1;
      if (lider >= 0) dest.push([ps[lider], l[3]]);
      h += '<p class="lbcn-cl">' + l[0] + '</p>' + l[1].map(function (v, i) {
        return '<div class="lbcn-cc' + (i === lider ? ' lbcn-cw' : '') + '"><i><u style="width:' + Math.max(6, Math.min(100, v)) + '%"></u></i>' + (l[2] && l[2][i] ? '<small>' + l[2][i] + '</small>' : '') + '</div>';
      }).join('');
    });
    h += '<p class="lbcn-cl">Quando usar</p>' + ps.map(function (p) { return '<div class="lbcn-cc lbcn-ct">' + esc(quandoP(p)) + '</div>'; }).join('');
    h += '<p class="lbcn-cl">O que fica na pele</p>' + ps.map(function (p) { return '<div class="lbcn-cc lbcn-ct">' + esc(lista(p.notas[2].slice(0, 3)) || lista(p.notas[1].slice(0, 3))) + '</div>'; }).join('');
    h += ps.map(function (p) { var t = tamanhoIdeal(p); return '<div class="lbcn-cb" data-id="' + p.i + '"><span>' + (t[2] ? 'decant ' : 'frasco ') + t[0] + ' ml<br><b>' + brl(t[1]) + '</b></span><button type="button" class="lbcn-add" data-a="addc" data-s="' + t[3] + '">Adicionar</button></div>'; }).join('');
    h += '</div>';
    var vis = {}, fr = [];
    dest.forEach(function (x) { if (fr.length < 3 && !vis[x[0].i + x[1]]) { vis[x[0].i + x[1]] = 1; fr.push((fr.length ? 'o ' : 'O ') + esc(x[0].n) + ' é ' + x[1]); } });
    if (fr.length) h += '<p class="lbcn-cr">' + fr.join('; ') + '.</p>';
    h += '</div>';
    diz(h, chips([['zap', 'Falar com a loja']], 'ajuste'));
  }

  /* ---------------- página do perfume esgotado: "Na mesma pegada, pronto para enviar" ----------------
     O v2.js chama quando a página diz "Indisponível". O perfil sai da própria página (pirâmide, acordes principais e
     "Para quem" da ficha técnica) ou da base, se ele ainda estiver nela. Os indicados são conferidos ao vivo. */
  function perfilPagina(doc) {
    var ds = doc.getElementById('descricao') || doc, pf = { notas: [[], [], []], ac: {}, g: '' };
    [].forEach.call(ds.querySelectorAll('li'), function (x) {
      var st = x.querySelector('strong'); if (!st) return;
      var k = sa(st.textContent), v = (x.textContent || '').replace(st.textContent, '').replace(/\.\s*$/, '').trim();
      var it = v.split(/,\s*|\s+e\s+/).map(function (y) { return y.trim(); }).filter(function (y) { return y && y.length < 40; });
      if (/notas de (topo|saida)/.test(k)) pf.notas[0] = it;
      else if (/notas de coracao/.test(k)) pf.notas[1] = it;
      else if (/notas de (fundo|base)/.test(k)) pf.notas[2] = it;
      else if (/acordes principais/.test(k)) it.forEach(function (a, i) { a = a.toLowerCase(); if (sa(a) === 'defumado') a = 'esfumaçado'; pf.ac[a] = Math.max(40, 100 - i * 12); });
      else if (/para quem/.test(k)) { var t = sa(v); pf.g = /^(compartilh|unissex)/.test(t) ? 'U' : /^masculin/.test(t) ? 'M' : /^feminin/.test(t) ? 'F' : ''; }
    });
    return pf;
  }
  function itemPg(f, q) {
    var t = tamanhoIdeal(q);
    return '<article class="lbpg-i" data-id="' + q.i + '"><a class="lbpg-f" href="' + esc(q.u) + '"><img loading="lazy" src="' + esc(foto(q, '200x200')) + '" alt="' + esc(nomeC(q)) + '"></a>' +
      '<div class="lbpg-t"><span class="lbpg-m">' + esc(q.m) + ' · ' + { A: 'árabe', N: 'nicho', I: 'importado' }[q.t] + '</span><a class="lbpg-n" href="' + esc(q.u) + '">' + esc(q.n) + '</a>' +
      '<span class="lbpg-q">' + esc(porquePegada(f, q)) + '</span><span class="lbpg-p">' + (t[2] ? 'Decant ' : 'Frasco lacrado ') + t[0] + ' ml · <b>' + brl(t[1]) + '</b></span></div>' +
      '<button type="button" class="lbpg-add" data-s="' + t[3] + '">Adicionar à sacola</button></article>';
  }
  function pegadaPagina(box, info) {
    carrega(function (b) {
      var some = function () { if (box.parentNode) box.parentNode.removeChild(box); };
      if (!b) return some();
      var pf = perfilPagina(d), base = POR[info.id];
      var f = base || { i: String(info.id), n: info.nome, t: info.t, g: pf.g, ac: pf.ac, notas: pf.notas, fams: [] };
      if (!f.notas.some(function (c) { return c.length; }) && !Object.keys(f.ac || {}).length) return some();
      // 26/12/2026: primeiro os que a loja já indicou na descrição ("X esgotou: o que levar no lugar", ferramentas/esgotados.py: parecidos diretos na frente)
      var pref = [];
      [].forEach.call(d.querySelectorAll('#descricao li'), function (li) {
        var a = li.querySelector('a[href]'); if (!a || !/\): (parecido direto|mesmo estilo)/.test(li.textContent || '')) return;
        D.itens.forEach(function (q) { if (q.u === a.pathname && q.s.length && frascos(q).length && pref.indexOf(q) < 0) pref.push(q); });
      });
      var cand = pref.concat(pegada(f, 8).filter(function (q) { return pref.indexOf(q) < 0; })), mostra = cand.slice(0, 3), resto = cand.slice(3);
      if (!mostra.length) return some();
      box.querySelector('.lbpg-l').innerHTML = mostra.map(function (q) { return itemPg(f, q); }).join('');
      box.hidden = false; uso('pg_vista');
      mostra.forEach(function confPg(q) {
        aoVivo(q, function (r) {
          var a = box.querySelector('[data-id="' + q.i + '"]'); if (!a) return;
          if (!r.ok || !frascos(q).length) { var n = resto.shift(); if (!n) { a.parentNode.removeChild(a); return; } var t = d.createElement('div'); t.innerHTML = itemPg(f, n); a.parentNode.replaceChild(t.firstChild, a); confPg(n); return; }
          if (r.mudou) { var t2 = d.createElement('div'); t2.innerHTML = itemPg(f, q); a.parentNode.replaceChild(t2.firstChild, a); }
          if (r.conf) box.classList.add('lbpg-ok');
        });
      });
      box.addEventListener('click', function (ev) {
        var bt = ev.target.closest ? ev.target.closest('.lbpg-add') : null;
        if (bt) {
          if (bt.classList.contains('ok')) { location.href = '/carrinho/index'; return; }
          var idv = bt.getAttribute('data-s'); bt.disabled = true; bt.textContent = 'Colocando na sacola…';
          fetch('/carrinho/produto/' + idv + '/adicionar', { credentials: 'same-origin', redirect: 'manual' }).then(function (r) { if (!r.ok && r.type !== 'opaqueredirect') throw 0; bt.disabled = false; bt.classList.add('ok'); bt.textContent = 'Na sacola · finalizar'; })
            .catch(function () { location.href = '/carrinho/produto/' + idv + '/adicionar'; });
          return;
        }
        if (ev.target.closest && ev.target.closest('.lbpg-con')) abrir({ texto: 'Quero um perfume parecido com o ' + f.n + (f.m ? ' (' + f.m + ')' : '') });
      });
    });
  }


  /* ---------------- KITS PRONTOS E KIT DE DESCOBERTA (06/12/2026) ----------------
     Pedido do Nevander: combos automáticos (doce, cítrico, amadeirado, um pouco de tudo, ela/ele de noite, ela/ele de dia),
     em decants e em frascos, trocados sozinhos quando um item esgota. O robô (ferramentas/concierge_kits.py, 5x ao dia)
     grava concierge/kits.json; aqui o site confere na hora o estoque de cada item (aoVivo), troca pelo reserva se algum
     esgotou e põe o kit inteiro na sacola com um toque, indo direto para a finalização.
     O "kit de descoberta" usa o mesmo cartão com os 3 primeiros da indicação da pessoa, em decant. */
  var KITS = null, kpedido = null;
  // [tema, nome no botão, frase, grupo] — os ids dos perfumes vêm do robô (concierge/kits.json); aqui só os nomes e as frases
  var KTEMA = [['doce', 'Doce', 'Baunilha, caramelo e gourmand: os que rendem elogio.', 'e'], ['citrico', 'Cítrico', 'Limpos e frescos, para o calor e o dia.', 'e'],
    ['amadeirado', 'Amadeirado', 'Madeiras, oud e couro: presença e elegância.', 'e'], ['baunilha', 'Baunilha', 'Para quem ama baunilha: cremosos, quentes e viciantes.', 'e'],
    ['oud', 'Oud', 'O oud, o ingrediente mais nobre da perfumaria árabe, em três versões.', 'e'], ['floral', 'Florais', 'Rosas, flores brancas e buquês elegantes.', 'e'],
    ['banho', 'Banho tomado', 'Limpos, de sabonete e almíscar, sem doce.', 'e'], ['tudo', 'Um pouco de tudo', 'Um cítrico, um doce e um amadeirado: o guarda-roupa completo.', 'e'],
    ['familias', 'Uma de cada família', 'Um cítrico, um floral, um doce, um amadeirado, um oriental e um aromático: o jeito mais rápido de descobrir do que você gosta, com ' + descDec(6) + '% off.', 'e'],
    ['ela_noite', 'Ela de noite', 'Sedutores e marcantes, para sair e para encontros.', 'm'], ['ele_noite', 'Ele de noite', 'Quentes e intensos, para a noite e para encontros.', 'm'],
    ['ela_dia', 'Ela de dia', 'Florais e frescos, leves para o trabalho e o dia a dia.', 'm'], ['ele_dia', 'Ele de dia', 'Frescos e aromáticos, que não incomodam ninguém.', 'm'],
    ['trabalho', 'Para o trabalho', 'Discretos e agradáveis: presença sem invadir a sala.', 'm'], ['encontros', 'Para encontros', 'Sedutores, com rastro: para a noite a dois.', 'm'],
    ['verao', 'Verão', 'Frescos e solares para o calor brasileiro.', 'm'], ['frio', 'Noites de frio', 'Quentes e envolventes para quando esfria.', 'm'],
    ['vendidos', 'Os mais vendidos', 'Os mais vendidos da @LOJABIT, com ' + descDec(6) + '% off nos 6 decants.', 'p'], ['exoticos', 'Os mais exóticos', 'Tabaco, couro, defumado e outros acordes fora do comum.', 'p'],
    ['longa', 'Duram o dia todo', 'Fixação muito longa: do café da manhã ao jantar.', 'p'], ['arabes_grifes', 'Árabes que lembram grifes', 'Árabes na mesma linha de perfumes famosos de grife.', 'p'],
    ['nicho', 'Nicho para começar', 'A porta de entrada para a alta perfumaria, em decant.', 'p'], ['classicos', 'Clássicos importados', 'Os importados famosos que todo mundo conhece.', 'p'],
    ['novos', 'Chegaram agora', 'Os perfumes que acabaram de chegar na loja.', 'p'], ['casal', 'Kit casal', '3 para ela e 3 para ele com ' + descDec(6) + '% off, ou um frasco para cada um.', 'p']];
  var KGRUPO = [['e', 'Por estilo'], ['m', 'Por momento'], ['p', 'Para descobrir']];
  var KTK = {}; KTEMA.forEach(function (x) { KTK[x[0]] = x; });
  function carregaKits(cb) {
    if (KITS) { cb(KITS); return; }
    if (kpedido) { kpedido.push(cb); return; }
    kpedido = [cb];
    var urls = [BASE + 'concierge/kits.json', BASE.replace('//cdn.', '//fastly.') + 'concierge/kits.json'];
    (function tenta() {
      var u = urls.shift();
      if (!u) { var f = kpedido; kpedido = null; f.forEach(function (c) { c(null); }); return; }
      fetch(u).then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (o) { KITS = o; var f = kpedido; kpedido = null; f.forEach(function (c) { c(KITS); }); }).catch(tenta);
    })();
  }
  function kitsChips(fora) {
    return KGRUPO.map(function (g) {
      var l = KTEMA.filter(function (x) { return x[3] === g[0] && x[0] !== fora && (!KITS || KITS.kits.some(function (k) { return k.k === x[0] && ((k.dec || []).length || (k.fr || []).length); })); });
      return l.length ? '<p class="lbkt-g">' + g[1] + '</p>' + chips(l.map(function (x) { return [x[0], x[1]]; }), 'kit') : '';
    }).join('');
  }
  function kitsInicio() {
    E = novo(); E.modo = 'kits'; LISTA = [];
    carregaKits(function () {
      diz('<p>Kits montados pelo concierge com o que está à venda agora, em <b>decants</b> (para provar: 3 decants têm ' + descDec(3) + '% off e 6 têm ' + descDec(6) + '%) ou em <b>frascos lacrados</b>. Qual combina com você?</p>', kitsChips());
    });
  }
  function kitTemG(k) { return !!(KITS && KITS.kits.some(function (x) { return x.k === k && x.g === 'F'; })) && k.indexOf('_') < 0; }
  function kitTam(p, ml) { var d5 = decs(p).filter(function (s) { return s[0] === ml; })[0]; return d5 || decs(p).filter(function (s) { return s[0] === 5; })[0] || decs(p)[0]; }
  function porqueKit(p) {
    var a = []; for (var k in p.ac) a.push([k, p.ac[k]]); a.sort(function (x, y) { return y[1] - x[1]; });
    var t = lista(a.slice(0, 2).map(function (x) { return x[0]; })), lb = KITS && KITS.lembra && KITS.lembra[p.i];
    if (lb) return 'Lembra o ' + lb + (p.x >= 4 ? ' · fixação ' + (p.x >= 5 ? 'muito longa' : 'longa') : '');
    return (t ? t.charAt(0).toUpperCase() + t.slice(1) : '') + (p.x >= 4 ? ' · fixação ' + (p.x >= 5 ? 'muito longa' : 'longa') : '');
  }
  function kitHtml(ids, fmt, tit, sub, ml, chave) {
    var ps = ids.map(function (i) { return POR[i]; }).filter(Boolean), tot = 0, itens = [];
    ps.forEach(function (p) { var s = fmt === 'dec' ? kitTam(p, ml) : frascos(p).sort(function (x, y) { return x[1] - y[1]; })[0]; if (s) { tot += s[1]; itens.push([p, s]); } });
    if (itens.length < 2) return '';
    var nDec = fmt === 'dec' ? itens.length : 0, pct = descDec(nDec), fim = tot * (1 - pct / 100);
    return '<article class="lbkt" data-f="' + fmt + '" data-kc="' + esc(chave || '') + '" data-ids="' + itens.map(function (x) { return x[0].i; }).join(',') + '" data-ml="' + (ml || '') + '">' +
      '<span class="lbkt-k">' + (fmt === 'dec' ? 'Kit de decants · ' + itens.length + ' perfumes' : 'Kit de frascos · ' + itens.length + ' lacrados') + '</span>' +
      '<h3>' + esc(tit) + '</h3>' + (sub ? '<p class="lbkt-d">' + esc(sub) + '</p>' : '') +
      (fmt === 'dec' ? '<div class="lbkt-tm">' + [5, 10].map(function (m) { return '<button type="button" data-a="ktam" data-v="' + m + '" aria-pressed="' + (m === ml) + '">' + m + ' ml <small>' + (m === 5 ? '~9 usos cada' : '~18 usos cada') + '</small></button>'; }).join('') + '</div>' : '') +
      '<ul class="lbkt-l">' + itens.map(function (x) {
        var p = x[0], s = x[1];
        return '<li data-id="' + p.i + '"><a href="' + esc(p.u) + '" class="lbkt-f"><img loading="lazy" src="' + esc(fotoTam(p, s, '200x200')) + '" alt=""></a><div><span class="lbkt-m">' + esc(p.m) + ' · ' + { A: 'árabe', N: 'nicho', I: 'importado' }[p.t] + '</span>' +
          '<button type="button" class="lbkt-n" data-a="det" data-id="' + p.i + '">' + esc(p.n) + '</button><span class="lbkt-q">' + esc(porqueKit(p)) + '</span></div><b class="lbkt-p">' + (fmt === 'dec' ? s[0] + ' ml<br>' : '') + brl(s[1]) + '</b></li>';
      }).join('') + '</ul>' +
      '<p class="lbkt-t">' + (pct ? '<s>' + brl(tot) + '</s> <b>' + brl(fim) + '</b> com ' + pct + '% off dos decants' : '<b>' + brl(tot) + '</b>' + (tot >= 400 ? ' · frete grátis para todo o Brasil' : tot >= 200 ? ' · frete grátis no Sudeste e DF' : '')) + '<small>e mais 10% no Pix na finalização' + (fmt === 'fr' ? ' · pode pedir o decant de 3 ml grátis de cada frasco' : '') + '</small></p>' +
      '<button type="button" class="lbcn-add" data-a="kitadd">Colocar o kit na sacola e finalizar</button></article>';
  }
  function confereKit(art) {                         // esgotou entre uma rodada do robô e agora: entra o reserva na hora
    var ids = art.getAttribute('data-ids').split(','), fmt = art.getAttribute('data-f'), kc = art.getAttribute('data-kc'), falta = ids.length;
    ids.forEach(function (i) {
      var p = POR[i]; if (!p) { falta--; return; }
      aoVivo(p, function (r) {
        var serve = r.ok && (fmt === 'dec' ? decs(p).length : frascos(p).length);
        if (!serve) art.setAttribute('data-sai', (art.getAttribute('data-sai') || '') + ',' + i);
        if (--falta) return;
        var sai = (art.getAttribute('data-sai') || '').split(',').filter(String);
        if (!sai.length && !r.mudou) return;
        var kt = kc && KITS && KITS.kits.filter(function (k) { return k.k + '/' + k.g === kc; })[0], alt = kt ? (kt['alt_' + fmt] || []).filter(function (a) { return ids.indexOf(a) < 0 && POR[a]; }) : [];
        var novos = ids.map(function (x) { return sai.indexOf(x) >= 0 ? alt.shift() : x; }).filter(Boolean);
        var t = d.createElement('div'); t.innerHTML = kitHtml(novos, fmt, art.querySelector('h3').textContent, (art.querySelector('.lbkt-d') || {}).textContent, +art.getAttribute('data-ml') || 5, kc);
        if (t.firstChild) { art.parentNode.replaceChild(t.firstChild, art); } else art.parentNode.removeChild(art);
      });
    });
  }
  function mostraKit(k, g) {
    E.kit = k;
    carregaKits(function (o) {
      var acha = function (gg) { return o && o.kits.filter(function (x) { return x.k === k && x.g === gg && ((x.dec || []).length || (x.fr || []).length); })[0]; };
      var kt = acha(g) || acha('U') || acha('C') || acha('F') || acha('M'), tema = KTK[k];
      if (!kt || !tema) { diz('<p>Não consegui abrir esse kit agora. Veja os outros:</p>', kitsChips(k)); return; }
      var tit = kt.n + (kt.g === 'F' && k.indexOf('_') < 0 ? ' para ela' : kt.g === 'M' && k.indexOf('_') < 0 ? ' para ele' : '');
      var h = kitHtml(kt.dec || [], 'dec', tit, tema[2], 5, k + '/' + g) + kitHtml(kt.fr || [], 'fr', tit, tema[2], 0, k + '/' + g);
      if (!h) { diz('<p>Esse kit está sendo remontado agora. Veja os outros:</p>', kitsChips(k)); return; }
      var b = d.createElement('div'); b.className = 'lbcn-rl lbkt-b'; b.innerHTML = h; CONV.appendChild(b); rola(b);
      [].forEach.call(b.querySelectorAll('.lbkt'), confereKit);
      var gs = kitTemG(k) ? [['F', 'Versão para ela'], ['M', 'Versão para ele'], ['U', 'Versão unissex']].filter(function (x) { return x[0] !== kt.g && acha(x[0]); }) : [];
      var oo = d.createElement('div'); oo.className = 'lbcn-o'; oo.innerHTML = (gs.length ? '<p class="lbkt-g">O mesmo kit</p>' + chips(gs, 'kitg') : '') + '<p class="lbkt-g">Outros kits</p>' + kitsChips(k); CONV.appendChild(oo);
    });
  }
  function kitDescoberta(ids, tit, sub) {           // 3 da indicação da pessoa, em decant, num cartão só
    var esc3 = [], marcas = {};
    ids.forEach(function (i) { var p = POR[i]; if (p && decs(p).length && !marcas[p.m] && esc3.length < 3) { esc3.push(i); marcas[p.m] = 1; } });
    ids.forEach(function (i) { var p = POR[i]; if (p && decs(p).length && esc3.indexOf(i) < 0 && esc3.length < 3) esc3.push(i); });
    if (esc3.length < 2) { diz('<p>Esses perfumes ainda não têm decant à venda. Posso montar um kit pronto pelo estilo:</p>', chips(KTEMA.map(function (x) { return [x[0], x[1]]; }), 'kit')); return; }
    var b = d.createElement('div'); b.className = 'lbcn-rl lbkt-b'; b.innerHTML = kitHtml(esc3, 'dec', tit, sub, 5, ''); CONV.appendChild(b); rola(b);
    [].forEach.call(b.querySelectorAll('.lbkt'), confereKit);
  }
  function kitAdd(bt) {
    if (bt.classList.contains('ok')) { vaiFim(); return; }
    var art = bt.closest('.lbkt'), fmt = art.getAttribute('data-f'), ml = +art.getAttribute('data-ml') || 5, ids = art.getAttribute('data-ids').split(','), vs = [];
    ids.forEach(function (i) { var p = POR[i]; if (!p) return; var s = fmt === 'dec' ? kitTam(p, ml) : frascos(p).sort(function (x, y) { return x[1] - y[1]; })[0]; if (s) { vs.push(s[3]); memPoe('sac', p.i); } });
    var feitos = 0; bt.disabled = true;
    (function prox(n) {
      if (n >= vs.length) {
        if (feitos === vs.length) { uso('sacola_kit:' + ((art.getAttribute('data-kc') || '').split('/')[0].replace(/[^a-z0-9_]/g, '') || 'monte')); bt.textContent = 'Kit na sacola · abrindo a finalização…'; vaiFim(); return; }
        bt.disabled = false; bt.classList.add('ok'); bt.textContent = feitos + ' de ' + vs.length + ' na sacola · finalizar compra'; barra(); return;
      }
      bt.textContent = 'Colocando o kit na sacola… (' + (n + 1) + ' de ' + vs.length + ')';
      fetch('/carrinho/produto/' + vs[n] + '/adicionar', { credentials: 'same-origin', redirect: 'manual' })
        .then(function (r) { if (!r.ok && r.type !== 'opaqueredirect') throw 0; feitos++; uso('sacola_item'); }).catch(function () {}).then(function () { prox(n + 1); });
    })(0);
  }

  /* ---------------- FOTO DO FRASCO (06/12/2026) ----------------
     A foto é reduzida aqui no aparelho (até 1024 px, JPEG) e vai para o intermediário, que só lê a marca e o nome (a foto não
     fica guardada). Volta: o que foi lido, os perfumes da loja com esse nome e os parecidos à venda. */
  function reduzFoto(f, cb) {
    var url; try { url = URL.createObjectURL(f); } catch (e) { cb(null); return; }
    var im = new Image();
    im.onload = function () {
      try {
        var lado = Math.max(im.naturalWidth, im.naturalHeight), k = Math.min(1, 1024 / (lado || 1)), c = d.createElement('canvas');
        c.width = Math.max(1, Math.round(im.naturalWidth * k)); c.height = Math.max(1, Math.round(im.naturalHeight * k));
        c.getContext('2d').drawImage(im, 0, 0, c.width, c.height); URL.revokeObjectURL(url); cb(c.toDataURL('image/jpeg', 0.82));
      } catch (e) { cb(null); }
    };
    im.onerror = function () { try { URL.revokeObjectURL(url); } catch (e) {} cb(null); };
    im.src = url;
  }
  function fotoFrasco(f) {
    uso('foto');
    carrega(function (b) {
      if (!b) return;
      if (!iaLigada() || !IA) { diz('<p>A leitura de fotos está pausada agora. Escreva o nome do perfume aqui embaixo que eu procuro.</p>'); foca(); return; }
      reduzFoto(f, function (url) {
        if (!url) { diz('<p>Não consegui abrir essa foto. Tente outra, ou escreva o nome do perfume.</p>'); return; }
        var o = CONV.querySelectorAll('.lbcn-o'); for (var i = 0; i < o.length; i++) o[i].parentNode.removeChild(o[i]);
        var u = d.createElement('div'); u.className = 'lbcn-u lbcn-uf'; u.innerHTML = '<img alt="Foto do frasco" src="' + url + '">'; CONV.appendChild(u);
        var pensa = diz('<p class="lbcn-pensa"><i></i><i></i><i></i><span>Lendo o rótulo do frasco…</span></p>'), feito = false;
        var tm = setTimeout(function () { if (feito) return; feito = true; tira(pensa); diz('<p>A leitura demorou demais. Tente de novo em instantes, ou escreva o nome do perfume.</p>'); }, 40000);
        fetch(IA, { method: 'POST', body: JSON.stringify({ foto: url.split(',')[1], s: sessao() }), headers: { 'Content-Type': 'text/plain;charset=utf-8' } })
          .then(function (r) { return r.json(); })
          .then(function (r) { if (feito) return; feito = true; clearTimeout(tm); tira(pensa); mostraFoto(r || {}); })
          .catch(function () { if (feito) return; feito = true; clearTimeout(tm); tira(pensa); diz('<p>Não consegui enviar a foto agora. Confira a internet e tente de novo, ou escreva o nome do perfume.</p>'); });
      });
    });
  }
  function mostraFoto(r) {
    var outra = '<button type="button" data-a="foto">Mandar outra foto</button>';
    if (!r.ok) {
      if (/sem_chave|limite|desligado|sessao/.test(r.erro || '')) iaOff(r.erro, 30);
      diz('<p>A leitura de fotos está indisponível agora. Escreva o nome do perfume aqui embaixo que eu procuro.</p>'); foca(); return;
    }
    if (!r.lido) {
      diz('<p>' + (r.perfume === 0 ? 'Essa foto não parece de um frasco de perfume.' : 'Não consegui ler o nome no frasco.') + ' Tente uma foto mais de perto, de frente para o rótulo e com boa luz, ou escreva o nome aqui embaixo.</p>', outra); return;
    }
    var bonito = function (t) { t = String(t || ''); return t && t === t.toUpperCase() ? t.toLowerCase().replace(/(^|[\s'-])(\S)/g, function (m, a, c) { return a + c.toUpperCase(); }) : t; };
    r.nome = bonito(r.nome); r.marca = bonito(r.marca); r.conc = bonito(r.conc);
    var nome = r.nome + (r.marca ? ', da ' + r.marca : ''), loja = (r.loja || []).filter(function (i) { return POR[i] && POR[i].s.length; }), par = (r.par || []).filter(function (i) { return POR[i] && POR[i].s.length; });
    HIST.push({ r: 'u', t: '(mandei a foto de um frasco: ' + r.nome + (r.marca ? ' ' + r.marca : '') + ')' });
    var bloco = function (ids, pp) {
      var b = d.createElement('div'); b.className = 'lbcn-rl';
      b.innerHTML = ids.map(function (i) { var h = cartao(POR[i], 1); return pp ? h.replace('<div class="lbcn-rt">', '<div class="lbcn-rt"><span class="lbcn-pp">' + esc(pp) + '</span>') : h; }).join('');
      CONV.appendChild(b); ids.forEach(function (i) { confere(POR[i], b, 1); }); return b;
    };
    if (loja.length) {
      var p0 = POR[loja[0]]; if (p0) { r.nome = p0.n; nome = p0.n + (p0.m ? ', da ' + p0.m : ''); }
      diz('<p>É o <b>' + esc(nome) + '</b>' + (r.conc ? ' (' + esc(r.conc) + ')' : '') + '. A loja tem:</p>');
      var b1 = bloco(loja.slice(0, 3)); rola(b1.previousElementSibling || b1);
      HIST.push({ r: 'a', t: 'A loja tem: ' + loja.slice(0, 3).map(function (i) { return nomeC(POR[i]); }).join(', ') });
    }
    if (par.length) {
      diz('<p>' + (loja.length ? 'E na mesma linha, à venda:' : 'É o <b>' + esc(nome) + '</b>. Esse a loja não tem, mas estes estão na mesma linha e estão à venda:') + '</p>');
      bloco(par.slice(0, 3), 'Lembra o ' + r.nome);
      if (!loja.length) HIST.push({ r: 'a', t: 'Lembram o ' + r.nome + ': ' + par.slice(0, 3).map(function (i) { return nomeC(POR[i]); }).join(', ') });
    }
    if (!loja.length && !par.length) {
      diz('<p>É o <b>' + esc(nome) + '</b>. Esse a loja não tem e eu ainda não achei parecidos à venda. Me conta o que você gosta nele (doce, fresco, amadeirado…) que eu procuro pelo estilo.</p>', outra + chips([['mim', 'Indicar pelo meu gosto']], 'modo'));
      return;
    }
    var ids = loja.slice(0, 3).concat(par.slice(0, 3)), comDec = ids.filter(function (i) { return decs(POR[i]).length; });
    var uf = CONV.querySelectorAll('.lbcn-uf'); if (uf.length) { var ini = uf[uf.length - 1].nextElementSibling; setTimeout(function () { if (ini) rola(ini); }, 160); }   // volta para o começo da resposta
    var op = d.createElement('div'); op.className = 'lbcn-o';
    op.innerHTML = (ids.length >= 2 ? chips([['cmp', 'Comparar lado a lado']], 'cmp') : '') + (comDec.length >= 2 ? '<button type="button" data-a="kitdesc" data-ids="' + comDec.join(',') + '">Provar em decant (kit)</button>' : '') + outra;
    CONV.appendChild(op);
  }

  /* ---------------- CONCIERGE NA SACOLA (06/12/2026) ----------------
     Na página da sacola (o v2.js chama com os ids das variações que estão nela):
     1) frasco lacrado na sacola: lembra o presente da casa (decant de 3 ml grátis do mesmo perfume, pedido pelo WhatsApp);
     2) decants na sacola sem fechar a faixa de desconto: indica os que faltam, na mesma pegada do que já está lá;
        só frascos: indica um para a outra hora do dia (dia ou noite), com o mesmo gosto;
     3) atalho para tirar dúvida com o concierge. O frete grátis e a faixa dos decants o site já mostra. */
  function sacola(box, vids) {
    carrega(function (b) {
      var some = function () { if (box.parentNode) box.parentNode.removeChild(box); };
      if (!b) return some();
      var tem = [], fora = {};
      vids.forEach(function (v) { D.itens.forEach(function (p) { p.s.forEach(function (x) { if (x[3] === v[0]) { tem.push([p, x, v[1] || 1]); fora[p.i] = 1; } }); }); });
      if (!tem.length) return some();
      var frs = tem.filter(function (x) { return !x[1][2]; }), dcs = tem.filter(function (x) { return x[1][2]; });
      var nDec = dcs.reduce(function (a, x) { return a + x[2]; }, 0), h = '';
      // perfil da sacola: soma dos acordes, notas de todos, público em comum
      var f = { i: '', n: '', ac: {}, notas: [[], [], []], fams: tem[0][0].fams, g: '' }, gs = {};
      tem.forEach(function (x) {
        var p = x[0], k; for (k in p.ac) f.ac[k] = Math.max(f.ac[k] || 0, p.ac[k]);
        p.notas.forEach(function (c, i) { c.forEach(function (n) { if (f.notas[i].indexOf(n) < 0) f.notas[i].push(n); }); });
        gs[p.g] = 1;
      });
      f.g = gs.F && !gs.M ? 'F' : gs.M && !gs.F ? 'M' : 'U';
      if (frs.length) {
        var nm = frs.map(function (x) { return x[0].n; }).filter(function (n, i, a) { return a.indexOf(n) === i; });
        var ped3 = 'Quero o decant de 3 ml grátis do ' + lista(nm) + ' para testar antes de abrir o lacre.';
        h += '<div class="lbsc-pr"><span class="lbsc-k">Presente da casa</span><p>Com o frasco lacrado ' + (nm.length > 1 ? 'de cada perfume' : 'do <b>' + esc(nm[0]) + '</b>') + ', você pode pedir um <b>decant de 3 ml grátis</b> do mesmo perfume para testar antes de abrir o lacre. ' +
          'É só pedir na finalização, no campo <b>"Gostaria de enviar alguma observação?"</b>.</p>' +
          '<button type="button" class="lbsc-zap lbsc-ob" data-t="' + esc(ped3) + '">Copiar o pedido do decant</button></div>';
      }
      var sug = [], tit = '', antes = { dec: E.dec };
      if (nDec && nDec < 9 && nDec % 3) {
        var falta = 3 - nDec % 3, pct = descDec(nDec + falta);
        E.dec = 1; sug = pegada(f, falta, fora, function (q) { return decs(q).length; });
        tit = (falta > 1 ? 'Faltam ' : 'Falta ') + falta + ' decant' + (falta > 1 ? 's' : '') + ' para ' + pct + '% off. ' + (falta > 1 ? 'Estes combinam' : 'Este combina') + ' com a sua sacola:';
      } else if (frs.length) {
        var noite = frs.filter(function (x) { return x[0].o.indexOf(2) >= 0 && x[0].o.indexOf(0) < 0; }).length, dia = frs.filter(function (x) { return x[0].o.indexOf(0) >= 0 && x[0].o.indexOf(2) < 0; }).length;
        var quer = noite > dia ? 0 : dia > noite ? 2 : -1;
        sug = pegada(f, 2, fora, function (q) { return quer < 0 || q.o.indexOf(quer) >= 0; });
        tit = quer === 0 ? 'Para completar: um para o dia, com o mesmo gosto' : quer === 2 ? 'Para completar: um para a noite, com o mesmo gosto' : 'Na mesma pegada do que você escolheu';
      }
      if (sug.length) h += '<div class="lbsc-sg"><span class="lbsc-k">O concierge sugere</span><p class="lbsc-t">' + esc(tit) + '</p><div class="lbpg-l">' + sug.map(function (q) { return itemPg(f, q); }).join('') + '</div></div>';
      E.dec = antes.dec;
      h += '<button type="button" class="lbsc-con">Dúvida antes de fechar? Pergunte ao concierge</button>';
      box.innerHTML = h; box.hidden = false; uso('sac_vista');
      // frasco na sacola com creme ou body splash da mesma fragrância: "o mesmo cheiro no corpo" (faz o perfume durar mais)
      carregaOutros(function (o) {
        if (!o) return;
        var naSac = {}; vids.forEach(function (v) { naSac[v[0]] = 1; });
        var par = null; frs.some(function (x) { var l = (OXQ[x[0].i] || []).filter(function (z) { return !naSac[z.i]; }); if (l.length) { par = [x[0], l]; return true; } return false; });
        if (!par) return;
        var sec = d.createElement('div'); sec.className = 'lbsc-sg';
        sec.innerHTML = '<span class="lbsc-k">O mesmo cheiro no corpo</span><p class="lbsc-t">Com o ' + esc(par[0].n) + ' na pele por mais tempo</p><p class="lbcn-mi">Passe o creme ou o body splash da mesma fragrância antes do perfume: o cheiro fica mais presente e dura mais.</p><div class="lbpg-l">' +
          par[1].slice(0, 2).map(function (z) { return '<article class="lbpg-i"><a class="lbpg-f" href="' + esc(z.u) + '"><img loading="lazy" src="' + esc(fotoO(z, '200x200')) + '" alt=""></a><div class="lbpg-t"><span class="lbpg-m">' + esc(z.m) + ' · ' + OTIPO[z.t].toLowerCase() + '</span><a class="lbpg-n" href="' + esc(z.u) + '">' + esc(curtoO(z)) + '</a>' + (z.sub ? '<span class="lbpg-q">' + esc(z.sub) + '</span>' : '') + '<span class="lbpg-p"><b>' + brl(z.p) + '</b></span></div><button type="button" class="lbpg-add" data-s="' + z.i + '">Adicionar à sacola</button></article>'; }).join('') + '</div>';
        var con = box.querySelector('.lbsc-con'); box.insertBefore(sec, con);
      });
      box.addEventListener('click', function (ev) {
        var bt = ev.target.closest ? ev.target.closest('.lbpg-add') : null;
        if (bt) {
          var idv = bt.getAttribute('data-s'); bt.disabled = true; bt.textContent = 'Colocando na sacola…';
          fetch('/carrinho/produto/' + idv + '/adicionar', { credentials: 'same-origin', redirect: 'manual' }).then(function (r) { if (!r.ok && r.type !== 'opaqueredirect') throw 0; location.reload(); })
            .catch(function () { location.href = '/carrinho/produto/' + idv + '/adicionar'; });
          return;
        }
        var ob = ev.target.closest ? ev.target.closest('.lbsc-ob') : null;
        if (ob) { copia(ob.getAttribute('data-t'), ob, 'Copiado: cole na observação ao finalizar'); return; }
        if (ev.target.closest && ev.target.closest('.lbsc-con')) abrir({});
      });
    });
  }

  /* ---------------- entrada ---------------- */
  function abrir(arg) {
    arg = arg || {}; monta();
    uso('con_abre:' + (arg.kit ? 'kit' : arg.id ? 'produto' : arg.texto ? 'texto' : arg.foto ? 'foto' : arg.modo ? String(arg.modo).replace(/[^a-z_]/g, '').slice(0, 20) || 'modo' : 'inicio'));
    EL.classList.add('ab'); d.documentElement.classList.add('lbcon-ab');
    if (!D) { if (!CONV.children.length) diz('<p class="lbcn-car">Abrindo o catálogo da loja…</p>'); }
    carrega(function (b) {
      if (!b) { CONV.innerHTML = ''; diz('<p>Não consegui abrir o catálogo agora. Tente de novo em instantes ou fale com a loja.</p><p><a class="lbcn-zap" href="' + ZAP + '" target="_blank" rel="noopener">Chamar no WhatsApp</a></p>'); return; }
      EL.querySelector('.lbcn-t small').textContent = '@LOJABIT · ' + b.itens.length + ' perfumes à venda';
      memNovos();                                    // anota o que existe hoje, para a próxima visita mostrar o que chegou
      barra();
      if (iaLigada()) { EL.querySelector('.lbcn-pv').hidden = false; EL.querySelector('.lbcn-f input').placeholder = EL.querySelector('.lbcn-f.lbcam-on') ? 'Escreva, fale ou fotografe' : EL.querySelector('.lbcn-f.lbmic-on') ? 'Escreva ou fale sua pergunta' : 'Pergunte o que quiser sobre perfumes'; }
      var cb = EL.querySelector('.lbcn-f .lbcam'); if (cb) cb.hidden = !iaLigada();
      var vazio = !CONV.querySelector('.lbcn-u') && !CONV.querySelector('.lbcn-rl');
      if (arg.id && arg.o) { if (vazio) { CONV.innerHTML = ''; inicio(); } carregaOutros(function () { if (OPOR[arg.id]) abreDetO(String(arg.id)); else diz('<p>Não achei a ficha deste produto agora. Tente de novo em instantes.</p>'); }); return; }
      if (arg.id && POR[arg.id]) { if (vazio) { CONV.innerHTML = ''; inicio(); } abreDet(String(arg.id)); return; }
      if (arg.texto) { voltar(); if (vazio) CONV.innerHTML = ''; E = novo(); LISTA = []; eu(arg.texto); livre(arg.texto); return; }
      if (arg.foto) { voltar(); if (vazio) CONV.innerHTML = ''; E = novo(); LISTA = []; fotoFrasco(arg.foto); return; }
      if (arg.kit && KTK[arg.kit]) {                 // vitrine de kits da home, aviso da página do perfume e link do e-mail: abre o kit direto
        voltar(); CONV.innerHTML = ''; E = novo(); LISTA = []; E.modo = 'kits'; E.kit = arg.kit;
        var gk = /^[FMUC]$/.test(arg.g || '') ? arg.g : arg.kit === 'casal' ? 'C' : arg.kit.indexOf('_') > 0 ? (arg.kit.indexOf('ela') === 0 ? 'F' : 'M') : 'U';
        E.quem = gk === 'F' || gk === 'M' ? gk : '';
        diz('<h2>Kits <em>prontos</em></h2>'); mostraKit(arg.kit, gk); return;
      }
      if (arg.modo === 'kits' || arg.kit) { voltar(); CONV.innerHTML = ''; diz('<h2>Kits <em>prontos</em></h2>'); kitsInicio(); return; }
      if (arg.modo) { voltar(); CONV.innerHTML = ''; E = novo(); LISTA = []; E.modo = arg.modo === 'natal' ? 'presente' : arg.modo; E.natal = arg.modo === 'natal' || (arg.modo === 'presente' && NATAL) ? 1 : 0; diz('<h2>' + ({ mim: 'Vamos achar o seu perfume', presente: E.natal ? 'Vamos acertar no presente de Natal' : 'Vamos acertar no presente', natal: 'Vamos acertar no presente de Natal', provar: 'Provar antes do frasco', entender: 'Entender um perfume', colecao: 'Completar minha coleção' }[arg.modo] || '') + '</h2>'); pergunta(); return; }
      if (vazio) { CONV.innerHTML = ''; E = novo(); inicio(); }
    });
  }
  w.__lbCon = { ia: function () { return iaLigada(); }, abrir: abrir, pegadaPagina: pegadaPagina, sacola: sacola, fechar: function () { if (EL) fecha(); }, _E: function () { return E; }, _escolhe: function (e) { E = e; return escolhe(); }, _carrega: carrega };
})();
