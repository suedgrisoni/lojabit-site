/* =====================================================================
   LOJABIT - Comparação de preços com as lojas (02/12/2026)

   O que faz:
   - A aba "Ofertas" tem, para cada perfume do site, as páginas do mesmo
     perfume (mesmo ml e concentração) em até 20 lojas.
   - A cada 30 min o robô relê um pedaço dessas páginas (cada página é
     relida pelo menos 1 vez por dia) e grava cartão, Pix, parcelas e se
     tem estoque.
   - A aba "Comparação" mostra, para cada perfume: seu preço, a média das
     lojas, o bloco do meio (metade das lojas do meio) e a situação:
     dentro da média, abaixo, muito abaixo, acima ou muito acima.
     Passando o mouse no nome do perfume aparece a lista das lojas.
   - Toda semana (domingo de madrugada) procura nas lojas os perfumes que
     entraram no site e os que ainda têm menos de 10 lojas.
   - Não muda nenhum preço do site: só lê.

   Menu "Comparação de preços" na planilha:
   - Atualizar agora: começa uma leitura nova de todas as lojas
   - Refazer a comparação: recalcula a aba Comparação com o que já foi lido
   - Procurar perfumes novos agora
   Para instalar: rode cpInstalar() uma vez.
   ===================================================================== */

var CP = {
  ABA_COMP: 'Comparação',
  ABA_OF: 'Ofertas',
  ABA_LOJAS: 'Lojas',
  TEMPO: 270000,          // para antes de 4,5 min
  LOTE: 20,               // páginas buscadas ao mesmo tempo
  VALIDADE_H: 20,         // página lida há mais que isso entra na fila
  MIN_LOJAS: 10,
  MAX_LOJAS: 20,
  MUITO: 0.10,            // "muito" = mais de 10% fora do bloco do meio
  PIX_LOJABIT: 0.10,      // desconto no Pix do site
  SUDESTE: { SP: 1, RJ: 1, MG: 1, ES: 1 }
};
// colunas da aba Ofertas (1 = A)
var CPO = { ID: 1, PERFUME: 2, LOJA: 3, UF: 4, PLAT: 5, HOST: 6, CHAVE: 7, OPCAO: 8, URL: 9, CARTAO: 10, PIX: 11, PARC: 12, DISP: 13, SIT: 14, LIDO: 15, N: 15 };
// colunas da aba Lojas
var CPL = { LOJA: 1, SITE: 2, CIDADE: 3, UF: 4, PORTE: 5, PLAT: 6, PIXPCT: 7, PARC: 8, LIGADOS: 9, SIT: 10, N: 10 };

/* ---------------- instalação e menu ---------------- */

function cpInstalar() {
  ScriptApp.getProjectTriggers().forEach(function (t) {
    var f = t.getHandlerFunction();
    if (f === 'cpRodada' || f === 'cpMenu' || f === 'cpProcurarNovos') ScriptApp.deleteTrigger(t);
  });
  ScriptApp.newTrigger('cpRodada').timeBased().everyMinutes(30).create();
  ScriptApp.newTrigger('cpProcurarNovos').timeBased().onWeekDay(ScriptApp.WeekDay.SUNDAY).atHour(2).create();
  ScriptApp.newTrigger('cpMenu').forSpreadsheet(SpreadsheetApp.getActive()).onOpen().create();
  cpMenu();
  cpRefazerComparacao();
}

function cpMenu() {
  try {
    SpreadsheetApp.getUi().createMenu('Comparação de preços')
      .addItem('Atualizar agora', 'cpAtualizarAgora')
      .addItem('Refazer a comparação', 'cpRefazerComparacao')
      .addItem('Procurar perfumes novos agora', 'cpProcurarNovos')
      .addToUi();
  } catch (e) {}
}

function cpAtualizarAgora() {
  PropertiesService.getScriptProperties().setProperty('CP_FORCAR', String(Date.now()));
  cpRodada();
}

/* ---------------- leitura das lojas ---------------- */

function cpRodada() {
  var lock = LockService.getScriptLock();
  if (!lock.tryLock(5000)) return;
  var t0 = Date.now();
  try {
    var ss = SpreadsheetApp.getActive();
    var sh = ss.getSheetByName(CP.ABA_OF);
    if (!sh || sh.getLastRow() < 2) return;
    var n = sh.getLastRow() - 1;
    var dados = sh.getRange(2, 1, n, CPO.N).getValues();
    var lojas = cpLojas_(ss);
    var props = PropertiesService.getScriptProperties();
    var forcar = Number(props.getProperty('CP_FORCAR') || 0);
    var limite = Date.now() - CP.VALIDADE_H * 3600000;
    // pedidos agrupados: vtex (50 produtos por pedido), woo (100), shopify (catálogo inteiro), demais (1 página)
    var grupos = {}, pedidos = [];
    dados.forEach(function (r, i) {
      if (!r[CPO.HOST - 1] || !r[CPO.PLAT - 1]) return;
      var lido = r[CPO.LIDO - 1] instanceof Date ? r[CPO.LIDO - 1].getTime() : 0;
      if (lido >= limite && lido >= forcar) return;
      var plat = r[CPO.PLAT - 1], host = r[CPO.HOST - 1];
      if (plat === 'vtex' || plat === 'woo' || plat === 'shopify') {
        var g = grupos[plat + '|' + host] = grupos[plat + '|' + host] || { plat: plat, host: host, idx: [], lido: lido };
        g.idx.push(i); g.lido = Math.min(g.lido, lido);
      } else {
        pedidos.push({ plat: plat, host: host, idx: [i], lido: lido, url: r[CPO.URL - 1] });
      }
    });
    Object.keys(grupos).forEach(function (k) {
      var g = grupos[k];
      if (g.plat === 'shopify') { for (var pg = 1; pg <= 12; pg++) pedidos.push({ plat: 'shopify', host: g.host, idx: g.idx, lido: g.lido, pg: pg, url: 'https://' + g.host + '/products.json?limit=250&page=' + pg }); return; }
      var tam = g.plat === 'vtex' ? 50 : 100, chaves = {};
      g.idx.forEach(function (i) { (chaves[String(dados[i][CPO.CHAVE - 1])] = chaves[String(dados[i][CPO.CHAVE - 1])] || []).push(i); });
      var lista = Object.keys(chaves);
      for (var a = 0; a < lista.length; a += tam) {
        var parte = lista.slice(a, a + tam), idx = [];
        parte.forEach(function (c) { idx = idx.concat(chaves[c]); });
        var url = g.plat === 'vtex'
          ? 'https://' + g.host + '/api/catalog_system/pub/products/search?' + parte.map(function (c) { return 'fq=productId:' + encodeURIComponent(c); }).join('&') + '&_from=0&_to=49'
          : 'https://' + g.host + '/wp-json/wc/store/v1/products?per_page=100&include=' + parte.join(',');
        pedidos.push({ plat: g.plat, host: g.host, idx: idx, lido: g.lido, url: url });
      }
    });
    pedidos.sort(function (a, b) { return a.lido - b.lido; });
    var mudou = {}, shopVistos = {}, shopFim = {};
    for (var k = 0; k < pedidos.length && Date.now() - t0 < CP.TEMPO - 60000; k += CP.LOTE) {
      var pedaco = pedidos.slice(k, k + CP.LOTE).filter(function (p) { return !(p.plat === 'shopify' && shopFim[p.host]); });
      var reqs = pedaco.map(function (p) { return { url: p.url, muteHttpExceptions: true, followRedirects: true, headers: { 'Accept-Language': 'pt-BR,pt;q=0.9' } }; });
      var resps;
      try { resps = UrlFetchApp.fetchAll(reqs); } catch (e) { resps = reqs.map(function (q) { try { return UrlFetchApp.fetch(q.url, q); } catch (e2) { return null; } }); }
      pedaco.forEach(function (p, j) {
        var resp = resps[j], cod = resp ? resp.getResponseCode() : 0, okc = cod >= 200 && cod < 300, txt = okc ? resp.getContentText() : '';
        var achados = {};
        try { if (txt) achados = cpLerLote_(p.plat, txt, p, dados); } catch (e) { achados = {}; }
        if (p.plat === 'shopify') {
          // catálogo em páginas: guarda o que achou e só fecha quando a página vem vazia
          var vistos = shopVistos[p.host] = shopVistos[p.host] || {};
          Object.keys(achados).forEach(function (i) { vistos[i] = achados[i]; });
          var vazia = !txt || txt.indexOf('"products":[]') >= 0;
          if (!vazia && p.pg < 12) return;
          shopFim[p.host] = 1; achados = vistos;
        }
        p.idx.forEach(function (i) {
          var r = dados[i], L = lojas[r[CPO.LOJA - 1]] || {}, res = achados[i];
          if (res && res.preco) {
            var pix = res.pix || (L.pix ? res.preco * (1 - L.pix) : res.preco);
            r[CPO.CARTAO - 1] = cpR_(res.preco);
            r[CPO.PIX - 1] = cpR_(Math.min(pix, res.preco));
            r[CPO.PARC - 1] = res.parcelas || L.parcelas || '';
            r[CPO.DISP - 1] = res.disp ? 'Sim' : 'Não';
            r[CPO.SIT - 1] = 'ok';
          } else if (okc) {
            r[CPO.SIT - 1] = 'não achado na loja'; r[CPO.DISP - 1] = 'Não';
          } else {
            r[CPO.SIT - 1] = cod === 404 ? 'página saiu do ar' : (cod ? 'erro ' + cod : 'sem resposta');
            if (cod === 404) r[CPO.DISP - 1] = 'Não';
          }
          r[CPO.LIDO - 1] = new Date();
          mudou[i] = 1;
        });
      });
    }
    var linhas = Object.keys(mudou).map(Number).sort(function (a, b) { return a - b; });
    var ini = null, ant = null;
    function gravar(a, b) { sh.getRange(a + 2, CPO.CARTAO, b - a + 1, CPO.N - CPO.CARTAO + 1).setValues(dados.slice(a, b + 1).map(function (r) { return r.slice(CPO.CARTAO - 1, CPO.N); })); }
    linhas.forEach(function (i) { if (ini === null) { ini = i; ant = i; return; } if (i === ant + 1) { ant = i; return; } gravar(ini, ant); ini = i; ant = i; });
    if (ini !== null) gravar(ini, ant);
    var faltam = 0; dados.forEach(function (r) { var l = r[CPO.LIDO - 1] instanceof Date ? r[CPO.LIDO - 1].getTime() : 0; if (r[CPO.HOST - 1] && (l < limite || l < forcar)) faltam++; });
    props.setProperty('CP_ANDAMENTO', faltam ? ('lendo: faltam ' + faltam + ' preços') : 'todas as lojas lidas nas últimas ' + CP.VALIDADE_H + ' h');
    if (linhas.length || !props.getProperty('CP_COMP_EM') || Date.now() - Number(props.getProperty('CP_COMP_EM')) > 6 * 3600000) {
      cpRefazerComparacao(dados);
      props.setProperty('CP_COMP_EM', String(Date.now()));
    }
  } finally {
    lock.releaseLock();
  }
}

/** Lê a resposta de um pedido e devolve {índice da linha: {preco, disp, parcelas, pix}} */
function cpLerLote_(plat, s, p, dados) {
  var out = {};
  if (plat === 'vtex') {
    var porItem = {};
    JSON.parse(s).forEach(function (prod) {
      (prod.items || []).forEach(function (it) {
        var sel = (it.sellers || []).filter(function (x) { return x.sellerDefault; })[0] || (it.sellers || [])[0]; if (!sel) return;
        var co = sel.commertialOffer || {}, parc = 1, pix = null;
        (co.Installments || []).forEach(function (x) {
          if (!x.InterestRate && x.NumberOfInstallments > parc) parc = x.NumberOfInstallments;
          if (/pix/i.test(x.PaymentSystemName || '') && x.Value && (!pix || x.Value < pix)) pix = x.Value;
        });
        porItem[String(it.itemId)] = { preco: co.Price, disp: (co.AvailableQuantity || 0) > 0 && co.Price > 0, parcelas: parc > 1 ? parc : null, pix: pix && pix < co.Price ? pix : null };
      });
    });
    p.idx.forEach(function (i) { var x = porItem[String(dados[i][CPO.OPCAO - 1])]; if (x) out[i] = x; });
    return out;
  }
  if (plat === 'woo') {
    var porId = {};
    JSON.parse(s).forEach(function (w) { var pr = w.prices || {}; porId[String(w.id)] = { preco: Number(pr.price || 0) / Math.pow(10, Number(pr.currency_minor_unit || 2)), disp: !!w.is_in_stock }; });
    p.idx.forEach(function (i) { var x = porId[String(dados[i][CPO.CHAVE - 1])]; if (x) out[i] = x; });
    return out;
  }
  if (plat === 'shopify') {
    var porVar = {};
    (JSON.parse(s).products || []).forEach(function (pr) { (pr.variants || []).forEach(function (v) { porVar[String(v.id)] = { preco: Number(v.price), disp: !!v.available }; }); });
    p.idx.forEach(function (i) { var x = porVar[String(dados[i][CPO.OPCAO - 1])]; if (x) out[i] = x; });
    return out;
  }
  var r = dados[p.idx[0]], x = cpLer_(plat, s, r);
  if (x) out[p.idx[0]] = x;
  return out;
}

function cpLer_(plat, s, r) {
  var opcao = String(r[CPO.OPCAO - 1] || '');
  if (plat === 'nuvem') {
    var m = s.match(/data-variants="([^"]+)"/) || s.match(/data-variants='([^']+)'/);
    if (!m) return null;
    var vs = JSON.parse(cpDesesc_(m[1]));
    var vv = vs.filter(function (x) { return String(x.id) === opcao; })[0] || (vs.length === 1 ? vs[0] : null);
    if (!vv) return null;
    var pixN = cpNum_(vv.price_with_payment_discount_short);
    return { preco: Number(vv.price_number), disp: !!vv.available, pix: pixN && pixN < Number(vv.price_number) ? pixN : null };
  }
  // tray e outras: JSON-LD
  var re = /<script[^>]+application\/ld\+json[^>]*>([\s\S]*?)<\/script>/g, mm;
  while ((mm = re.exec(s))) {
    var o; try { o = JSON.parse(mm[1].trim()); } catch (e) { continue; }
    var lista = Array.isArray(o) ? o : (o['@graph'] || [o]);
    for (var a = 0; a < lista.length; a++) {
      var x = lista[a]; if (!x || String(x['@type']).indexOf('Product') < 0) continue;
      var of = Array.isArray(x.offers) ? x.offers[0] : x.offers; if (!of) continue;
      var pr = Number(of.price || of.lowPrice || 0); if (!pr) continue;
      return { preco: pr, disp: String(of.availability || 'InStock').indexOf('InStock') >= 0 };
    }
  }
  return null;
}

/* ---------------- comparação ---------------- */

function cpRefazerComparacao(dadosOf) {
  var ss = SpreadsheetApp.getActive();
  var shO = ss.getSheetByName(CP.ABA_OF), shC = ss.getSheetByName(CP.ABA_COMP);
  if (!shO || !shC) return;
  var dados = dadosOf || (shO.getLastRow() > 1 ? shO.getRange(2, 1, shO.getLastRow() - 1, CPO.N).getValues() : []);
  var lojas = cpLojas_(ss);
  var meus = cpMeusPrecos_(ss);
  var porId = {};
  var validade = Date.now() - 3 * 86400000; // preço lido há mais de 3 dias não entra
  dados.forEach(function (r) {
    if (r[CPO.SIT - 1] !== 'ok' || r[CPO.DISP - 1] !== 'Sim' || !r[CPO.CARTAO - 1]) return;
    if (!(r[CPO.LIDO - 1] instanceof Date) || r[CPO.LIDO - 1].getTime() < validade) return;
    var L = lojas[r[CPO.LOJA - 1]] || {};
    (porId[r[CPO.ID - 1]] = porId[r[CPO.ID - 1]] || []).push({
      loja: r[CPO.LOJA - 1], uf: r[CPO.UF - 1] || L.uf || '', cartao: Number(r[CPO.CARTAO - 1]), pix: Number(r[CPO.PIX - 1] || r[CPO.CARTAO - 1]),
      parc: r[CPO.PARC - 1], prio: (CP.SUDESTE[r[CPO.UF - 1] || L.uf] ? 0 : 1) * 10 + (L.prio || 5)
    });
  });
  var n = shC.getLastRow() - 1; if (n < 1) return;
  var linhas = shC.getRange(2, 1, n, 17).getValues();
  var notas = [], agora = new Date();
  linhas.forEach(function (row, i) {
    var id = row[0], ofs = (porId[id] || []).slice();
    var meu = meus[id];
    if (meu) { row[4] = meu; row[5] = cpR_(meu * (1 - CP.PIX_LOJABIT)); }
    var seu = Number(row[4]) || 0, seuPix = Number(row[5]) || seu * (1 - CP.PIX_LOJABIT);
    // tira preços fora da curva (menos da metade ou mais do dobro da mediana: costuma ser decant, kit ou vendedor avulso)
    if (ofs.length >= 3) {
      var ord = ofs.map(function (o) { return o.cartao; }).sort(function (a, b) { return a - b; }), med = cpQuantil_(ord, 0.5);
      ofs = ofs.filter(function (o) { return o.cartao >= med * 0.5 && o.cartao <= med * 2; });
    }
    ofs.sort(function (a, b) { return a.prio - b.prio || a.cartao - b.cartao; });
    ofs = ofs.slice(0, CP.MAX_LOJAS);
    var c = ofs.map(function (o) { return o.cartao; }).sort(function (a, b) { return a - b; });
    var p = ofs.map(function (o) { return o.pix; }).sort(function (a, b) { return a - b; });
    row[6] = c.length;
    if (!c.length) {
      for (var z = 7; z <= 15; z++) row[z] = '';
      row[12] = 'Sem lojas com estoque'; row[16] = agora; notas.push(['Nenhuma loja com este perfume em estoque agora.']); return;
    }
    var media = c.reduce(function (s, x) { return s + x; }, 0) / c.length;
    var q1 = cpQuantil_(c, 0.25), q3 = cpQuantil_(c, 0.75);
    var mediaPix = p.reduce(function (s, x) { return s + x; }, 0) / p.length;
    var p1 = cpQuantil_(p, 0.25), p3 = cpQuantil_(p, 0.75);
    row[7] = c[0]; row[8] = cpR_(media); row[9] = cpR_(q1); row[10] = cpR_(q3); row[11] = c[c.length - 1];
    row[12] = cpSituacao_(seu, q1, q3, c.length);
    row[13] = seu ? (seu / media - 1) : '';
    row[14] = cpR_(mediaPix);
    row[15] = cpSituacao_(seuPix, p1, p3, p.length);
    row[16] = agora;
    var txt = 'Seu preço: ' + cpBRL_(seu) + ' no cartão · ' + cpBRL_(seuPix) + ' no Pix\n' +
      'Média das ' + c.length + ' lojas: ' + cpBRL_(media) + ' (Pix ' + cpBRL_(mediaPix) + ')\n\n' +
      ofs.slice().sort(function (a, b) { return a.cartao - b.cartao; }).map(function (o) {
        return o.loja + (o.uf ? ' (' + o.uf + ')' : '') + ': ' + cpBRL_(o.cartao) + ' · Pix ' + cpBRL_(o.pix) + (o.parc ? ' · ' + o.parc + 'x' : '');
      }).join('\n') + '\n\n' + ofs.filter(function (o) { return o.cartao < seu; }).length + ' de ' + c.length + ' lojas estão mais baratas que você no cartão.';
    notas.push([txt]);
  });
  shC.getRange(2, 1, n, 17).setValues(linhas);
  shC.getRange(2, 2, n, 1).setNotes(notas);
  var props = PropertiesService.getScriptProperties();
  shC.getRange(1, 19).setValue('Atualizado em ' + Utilities.formatDate(agora, 'America/Sao_Paulo', 'dd/MM HH:mm') + ' · ' + (props.getProperty('CP_ANDAMENTO') || ''));
  cpCores_(shC, linhas);
}

function cpSituacao_(seu, q1, q3, n) {
  if (!seu) return '';
  var s;
  if (seu < q1) s = seu < q1 * (1 - CP.MUITO) ? 'Muito abaixo' : 'Abaixo';
  else if (seu > q3) s = seu > q3 * (1 + CP.MUITO) ? 'Muito acima' : 'Acima';
  else s = 'Dentro da média';
  if (n < 3) return 'Poucas lojas (' + n + ')';
  if (n < CP.MIN_LOJAS) s += ' · ' + n + ' lojas';
  return s;
}

function cpCores_(sh, linhas) {
  var cor = { 'Dentro da média': '#E6F4EA', 'Abaixo': '#E8F0FE', 'Muito abaixo': '#C6DAFC', 'Acima': '#FEF3E0', 'Muito acima': '#FAD2CF' };
  var fundos = linhas.map(function (r) {
    var a = String(r[12]).split(' · ')[0], b = String(r[15]).split(' · ')[0];
    return [cor[a] || '#FFFFFF', cor[b] || '#FFFFFF'];
  });
  sh.getRange(2, 13, linhas.length, 1).setBackgrounds(fundos.map(function (f) { return [f[0]]; }));
  sh.getRange(2, 16, linhas.length, 1).setBackgrounds(fundos.map(function (f) { return [f[1]]; }));
}

function cpQuantil_(arr, q) {
  if (arr.length === 1) return arr[0];
  var pos = (arr.length - 1) * q, b = Math.floor(pos), r = pos - b;
  return arr[b + 1] !== undefined ? arr[b] + r * (arr[b + 1] - arr[b]) : arr[b];
}

/* ---------------- seus preços (API da Loja Integrada) ---------------- */

function cpMeusPrecos_(ss) {
  var props = PropertiesService.getScriptProperties();
  var cache = props.getProperty('CP_MEUS');
  var c = cache ? JSON.parse(cache) : null;
  if (c && Date.now() - c.em < 6 * 3600000) return c.p;
  var tok = props.getProperty('LI_TOKEN');
  var shC = ss.getSheetByName(CP.ABA_COMP);
  var ids = shC.getRange(2, 1, shC.getLastRow() - 1, 1).getValues().map(function (r) { return String(r[0]); });
  var p = {}, faltam = {};
  ids.forEach(function (i) { faltam[i] = 1; });
  if (tok) {
    for (var off = 0; off < 6000; off += 50) {
      var r = UrlFetchApp.fetch('https://api.awsli.com.br/v1/produto_preco/?limit=50&offset=' + off, { muteHttpExceptions: true, headers: { Authorization: 'Basic ' + tok } });
      if (r.getResponseCode() !== 200) break;
      var d = JSON.parse(r.getContentText());
      (d.objects || []).forEach(function (o) {
        var id = String(o.produto).replace(/\/$/, '').split('/').pop();
        if (!faltam[id]) return;
        var cheio = Number(o.cheio || 0), pr = Number(o.promocional || 0);
        p[id] = pr > 0 && pr < cheio ? pr : cheio; delete faltam[id];
      });
      if (!d.meta || !d.meta.next) break;
      Utilities.sleep(900);
    }
    Object.keys(faltam).slice(0, 60).forEach(function (id) {
      var r2 = UrlFetchApp.fetch('https://api.awsli.com.br/v1/produto_preco/' + id, { muteHttpExceptions: true, headers: { Authorization: 'Basic ' + tok } });
      if (r2.getResponseCode() === 200) { var o = JSON.parse(r2.getContentText()); var ch = Number(o.cheio || 0), pr = Number(o.promocional || 0); p[id] = pr > 0 && pr < ch ? pr : ch; }
      Utilities.sleep(900);
    });
  }
  if (Object.keys(p).length > ids.length / 2) props.setProperty('CP_MEUS', JSON.stringify({ em: Date.now(), p: p }));
  return p;
}

/* ---------------- lojas ---------------- */

function cpLojas_(ss) {
  var sh = ss.getSheetByName(CP.ABA_LOJAS), out = {};
  if (!sh || sh.getLastRow() < 2) return out;
  sh.getRange(2, 1, sh.getLastRow() - 1, CPL.N).getValues().forEach(function (r) {
    var porte = String(r[CPL.PORTE - 1] || '');
    out[r[CPL.LOJA - 1]] = {
      uf: r[CPL.UF - 1], pix: Number(String(r[CPL.PIXPCT - 1]).replace('%', '').replace(',', '.')) / (String(r[CPL.PIXPCT - 1]).indexOf('%') >= 0 || Number(r[CPL.PIXPCT - 1]) > 1 ? 100 : 1) || 0,
      parcelas: r[CPL.PARC - 1], host: String(r[CPL.SITE - 1]).replace(/^https?:\/\//, '').replace(/\/.*$/, ''), plat: r[CPL.PLAT - 1],
      prio: /grande/i.test(porte) ? 1 : /m[eé]dia/i.test(porte) ? 2 : 3
    };
  });
  return out;
}

/* ---------------- procurar perfumes novos (toda semana) ---------------- */

function cpProcurarNovos() {
  var lock = LockService.getScriptLock();
  if (!lock.tryLock(5000)) return;
  var t0 = Date.now();
  try {
    var ss = SpreadsheetApp.getActive();
    var props = PropertiesService.getScriptProperties();
    var est = JSON.parse(props.getProperty('CP_NOVOS') || 'null');
    // 1) perfumes do site que ainda não estão na Comparação entram como linhas novas
    if (!est || Date.now() - est.inicio > 6 * 86400000) {
      cpIncluirNovosDoSite_(ss);
      est = { inicio: Date.now(), idx: 0 };
    }
    var shC = ss.getSheetByName(CP.ABA_COMP), shO = ss.getSheetByName(CP.ABA_OF);
    var comp = shC.getRange(2, 1, shC.getLastRow() - 1, 18).getValues();
    var of = shO.getLastRow() > 1 ? shO.getRange(2, 1, shO.getLastRow() - 1, CPO.N).getValues() : [];
    var ja = {}; of.forEach(function (r) { ja[r[0] + '|' + r[2]] = 1; });
    var lojas = cpLojas_(ss);
    var nomesLojas = Object.keys(lojas).filter(function (k) { return /vtex|shopify|woo|nuvem/.test(lojas[k].plat); });
    var alvos = comp.filter(function (r) { return Number(r[6] || 0) < CP.MIN_LOJAS; });
    var novas = [];
    for (; est.idx < alvos.length && Date.now() - t0 < CP.TEMPO - 30000; est.idx++) {
      var r = alvos[est.idx];
      var alvo = cpAlvo_(String(r[1]), String(r[2]), Number(r[3]) || null, String(r[17] || ''));
      var q = cpChaveBusca_(alvo);
      var faltam = nomesLojas.filter(function (k) { return !ja[r[0] + '|' + k]; });
      var reqs = faltam.map(function (k) { return cpBusca_(lojas[k], q); });
      var resps = [];
      for (var b = 0; b < reqs.length; b += CP.LOTE) {
        try { resps = resps.concat(UrlFetchApp.fetchAll(reqs.slice(b, b + CP.LOTE))); } catch (e) { resps = resps.concat(reqs.slice(b, b + CP.LOTE).map(function () { return null; })); }
      }
      faltam.forEach(function (k, j) {
        var resp = resps[j]; if (!resp || resp.getResponseCode() < 200 || resp.getResponseCode() >= 300) return;
        var ofs = []; try { ofs = cpOfertasBusca_(lojas[k], resp.getContentText()); } catch (e) { return; }
        var melhor = null;
        ofs.forEach(function (o) {
          if (!o.preco || !cpCasa_(alvo, o.titulo, o.ml)) return;
          if (r[4] && (o.preco < 0.35 * r[4] || o.preco > 3 * r[4])) return;
          if (!melhor || (o.disp && !melhor.disp) || (o.disp === melhor.disp && o.preco < melhor.preco)) melhor = o;
        });
        if (melhor) {
          novas.push([r[0], r[1], k, lojas[k].uf || '', lojas[k].plat, lojas[k].host, melhor.chave, melhor.opcao || '', melhor.url || '', melhor.preco, '', '', melhor.disp ? 'Sim' : 'Não', 'novo', '']);
          ja[r[0] + '|' + k] = 1;
        }
      });
    }
    if (novas.length) shO.getRange(shO.getLastRow() + 1, 1, novas.length, CPO.N).setValues(novas);
    if (est.idx >= alvos.length) { est.fim = Date.now(); props.setProperty('CP_NOVOS', JSON.stringify(est)); }
    else {
      props.setProperty('CP_NOVOS', JSON.stringify(est));
      ScriptApp.getProjectTriggers().forEach(function (t) { if (t.getHandlerFunction() === 'cpContinuarNovos') ScriptApp.deleteTrigger(t); });
      ScriptApp.newTrigger('cpContinuarNovos').timeBased().after(60000).create();
    }
  } finally {
    lock.releaseLock();
  }
}
function cpContinuarNovos() {
  ScriptApp.getProjectTriggers().forEach(function (t) { if (t.getHandlerFunction() === 'cpContinuarNovos') ScriptApp.deleteTrigger(t); });
  cpProcurarNovos();
}

function cpIncluirNovosDoSite_(ss) {
  var tok = PropertiesService.getScriptProperties().getProperty('LI_TOKEN');
  if (!tok) return;
  var shC = ss.getSheetByName(CP.ABA_COMP);
  var tem = {}; shC.getRange(2, 1, shC.getLastRow() - 1, 1).getValues().forEach(function (r) { tem[String(r[0])] = 1; });
  var h = { muteHttpExceptions: true, headers: { Authorization: 'Basic ' + tok } };
  // produtos criados nos últimos 10 dias
  var desde = Utilities.formatDate(new Date(Date.now() - 10 * 86400000), 'America/Sao_Paulo', "yyyy-MM-dd'T'HH:mm:ss");
  var novos = [];
  for (var off = 0; off < 1000; off += 50) {
    var r = UrlFetchApp.fetch('https://api.awsli.com.br/v1/produto/?limit=50&offset=' + off + '&data_criacao__gte=' + encodeURIComponent(desde), h);
    if (r.getResponseCode() !== 200) break;
    var d = JSON.parse(r.getContentText());
    (d.objects || []).forEach(function (o) { if (o.ativo && !o.removido && !tem[String(o.id)]) novos.push(o); });
    if (!d.meta || !d.meta.next) break;
    Utilities.sleep(900);
  }
  var linhas = [];
  novos.forEach(function (o) {
    var nome = o.nome, ml = null, pai = null;
    if (o.tipo === 'atributo') return;
    if (o.tipo === 'atributo_opcao') {
      var sku = String(o.sku || ''); var m = sku.match(/-(\d{2,4})ml$/i); if (!m) return; ml = Number(m[1]);
      if ([3, 5, 10, 30].indexOf(ml) >= 0) return;
      var rp = UrlFetchApp.fetch('https://api.awsli.com.br/v1/produto/' + o.id, h); Utilities.sleep(900);
      if (rp.getResponseCode() !== 200) return;
      var dp = JSON.parse(rp.getContentText()); pai = dp.pai;
      if (pai) { var r3 = UrlFetchApp.fetch('https://api.awsli.com.br' + pai, h); Utilities.sleep(900); if (r3.getResponseCode() === 200) nome = JSON.parse(r3.getContentText()).nome; }
    }
    if (!nome || !/^\s*perfume/i.test(nome)) return;
    var tipo = /[áa]rabe/i.test(nome) ? 'Árabe' : /nicho/i.test(nome) ? 'Nicho' : 'Importado';
    ml = ml || Number((nome.match(/(\d{2,4})\s?ml/i) || [])[1]) || '';
    linhas.push([o.id, nome.replace(/^\s*Perfume\s+(Importado|de Nicho|[ÁA]rabe)\s+/i, ''), tipo, ml, '', '', 0, '', '', '', '', '', '', '', '', '', '', '']);
  });
  if (linhas.length) shC.getRange(shC.getLastRow() + 1, 1, linhas.length, 18).setValues(linhas);
  PropertiesService.getScriptProperties().deleteProperty('CP_MEUS');
}

/* ---- busca nas lojas (para os perfumes novos) ---- */

function cpBusca_(L, q) {
  var e = encodeURIComponent(q), url;
  if (L.plat === 'vtex') url = 'https://' + L.host + '/api/catalog_system/pub/products/search?ft=' + e + '&_from=0&_to=29';
  else if (L.plat === 'shopify') url = 'https://' + L.host + '/search/suggest.json?q=' + e + '&resources%5Btype%5D=product&resources%5Blimit%5D=8';
  else if (L.plat === 'woo') url = 'https://' + L.host + '/wp-json/wc/store/v1/products?search=' + e + '&per_page=20';
  else url = 'https://' + L.host + '/search/?q=' + e.replace(/%20/g, '+');
  return { url: url, muteHttpExceptions: true, followRedirects: true };
}

function cpOfertasBusca_(L, s) {
  var out = [];
  if (L.plat === 'vtex') {
    JSON.parse(s).forEach(function (p) {
      (p.items || []).forEach(function (it) {
        var sel = (it.sellers || []).filter(function (x) { return x.sellerDefault; })[0] || (it.sellers || [])[0]; if (!sel) return;
        var co = sel.commertialOffer || {};
        out.push({ titulo: (p.productName || '') + ' ' + (it.name || ''), ml: cpMl_(it.name) || cpMl_(p.productName), preco: co.Price, disp: (co.AvailableQuantity || 0) > 0, url: p.link, chave: p.productId, opcao: it.itemId });
      });
    });
  } else if (L.plat === 'woo') {
    JSON.parse(s).forEach(function (p) {
      if (p.type === 'variable') return; // variações: ficam para a revisão manual
      var pr = p.prices || {}, div = Math.pow(10, Number(pr.currency_minor_unit || 2));
      out.push({ titulo: cpDesesc_(p.name || ''), ml: cpMl_(p.name), preco: Number(pr.price || 0) / div, disp: !!p.is_in_stock, url: p.permalink, chave: p.id, opcao: '' });
    });
  } else if (L.plat === 'shopify') {
    var res = {}; try { res = JSON.parse(s); } catch (e) { return out; }
    var prods = (((res.resources || {}).results || {}).products || []).slice(0, 6);
    prods.forEach(function (pp) {
      var r = UrlFetchApp.fetch('https://' + L.host + '/products/' + pp.handle + '.js', { muteHttpExceptions: true }); if (r.getResponseCode() >= 300) return;
      var j = JSON.parse(r.getContentText());
      (j.variants || []).forEach(function (v) {
        out.push({ titulo: (j.title || '') + ' ' + (v.title === 'Default Title' ? '' : v.title || ''), ml: cpMl_(v.title) || cpMl_(j.title), preco: v.price / 100, disp: !!v.available, url: 'https://' + L.host + '/products/' + pp.handle, chave: pp.handle, opcao: v.id });
      });
    });
  } else if (L.plat === 'nuvem') {
    var g = s.match(/const googleItems = (\[[\s\S]*?\]);/);
    var links = {}; var re = /href="(https?:\/\/[^"]+\/produtos\/[^"\/]+\/?)"[^>]*title="([^"]+)"/g, mm;
    while ((mm = re.exec(s))) links[mm[1]] = cpDesesc_(mm[2]);
    Object.keys(links).slice(0, 6).forEach(function (u) {
      var r = UrlFetchApp.fetch(u, { muteHttpExceptions: true }); if (r.getResponseCode() >= 300) return;
      var h = r.getContentText(); var dv = h.match(/data-variants="([^"]+)"/); if (!dv) return;
      var pid = (h.match(/data-product-id="(\d+)"/) || [])[1] || u;
      JSON.parse(cpDesesc_(dv[1])).forEach(function (v) {
        var opt = [v.option0, v.option1, v.option2].filter(Boolean).join(' ');
        out.push({ titulo: links[u] + ' ' + opt, ml: cpMl_(opt) || cpMl_(links[u]), preco: Number(v.price_number), disp: !!v.available, url: u, chave: pid, opcao: v.id });
      });
    });
  }
  return out;
}

/* ---- casar o mesmo perfume (marca, linha, concentração, ml, gênero) ---- */

var CP_GEN = 'perfume perfumes masculino feminino unissex unisex spray vaporizador vapo original originais importado lacrado novo nova fragrancia colonia col masc fem desodorante de do da the and e for by ml oz para com sem caixa homem mulher men women man woman lancamento eau'.split(' ');
var CP_RUIM = /\b(tester|teste|decant|decants|amostra|miniatura|mini|kit|coffret|estojo|body|splash|locao|hidratante|gel|shower|desodorante|deo|refil|refill|recarga|sabonete|oleo|brume|mist|usado|seminovo|avariad\w*|travel|vial|cabelo|hair)\b/;
function cpNorm_(s) {
  return String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/&/g, ' e ').replace(/['’]/g, '')
    .replace(/(\d)\s*,\s*(\d)/g, '$1.$2').replace(/[^a-z0-9.%]+/g, ' ').trim();
}
function cpMl_(s) {
  var n = cpNorm_(s), m = n.match(/(\d{1,4}(?:\.\d)?)\s?ml\b/g);
  if (m) return Math.round(parseFloat(m[m.length - 1]));
  var o = n.match(/(\d(?:\.\d{1,2})?)\s?(?:fl\s?)?oz\b/); if (o) { var oz = parseFloat(o[1]); return { 1: 30, 1.7: 50, 2: 60, 2.5: 75, 2.7: 80, 3: 90, 3.3: 100, 3.4: 100, 4.2: 125, 5: 150, 6.7: 200, 6.8: 200 }[oz] || Math.round(oz * 29.57); }
  return null;
}
function cpConc_(s) {
  var n = cpNorm_(s);
  if (/\bextrait\b/.test(n)) return 'extrait';
  if (/\beau\s+de\s+parfum\b|\bedp\b/.test(n)) return 'edp';
  if (/\beau\s+de\s+toilette\b|\bedt\b/.test(n)) return 'edt';
  if (/\beau\s+de\s+cologne\b|\bedc\b|\bcologne\b/.test(n)) return 'edc';
  if (/\bparfum\b/.test(n)) return 'parfum';
  return null;
}
function cpGenero_(s) {
  var n = cpNorm_(s), m = /\b(masculino|masculina|masc|men|homme|him|man|uomo|hombre)\b/.test(n), f = /\b(feminino|feminina|fem|women|femme|her|woman|donna|mujer)\b/.test(n);
  return m && !f ? 'M' : f && !m ? 'F' : null;
}
function cpTokens_(s, fora) {
  var n = cpNorm_(s).replace(/\bextrait\s+de\s+parfum\b|\beau\s+de\s+(parfum|toilette|cologne)\b|\bedp\b|\bedt\b|\bedc\b|\bextrait\b|\bparfum\b|\bcologne\b/g, ' ')
    .replace(/\d{1,4}(\.\d)?\s?ml\b|\d(\.\d{1,2})?\s?(fl\s?)?oz\b/g, ' ');
  return n.split(' ').filter(function (x) { return x && CP_GEN.indexOf(x) < 0 && (fora || []).indexOf(x) < 0 && !/^\d(\.\d+)?$|^[a-z]$/.test(x); });
}
function cpAlvo_(nome, tipo, ml, marca) {
  // nome = "Marca Linha Concentração"; marca vem da coluna U da Comparação
  var mt = cpNorm_(marca || nome.split(' ')[0]).split(' ');
  return { mt: mt, toks: cpTokens_(nome, mt), conc: cpConc_(nome), ml: ml || cpMl_(nome), gen: cpGenero_(nome), nome: nome, tipo: tipo };
}
function cpChaveBusca_(a) {
  var stop = ['pour', 'la', 'le', 'de', 'eau', 'the', 'l', 'by', 'homme', 'femme', 'men', 'her', 'him', 'for', 'est', 'di', 'da', 'do'];
  var t = a.toks.filter(function (x) { return stop.indexOf(x) < 0; }).slice(0, 2);
  var marca = a.mt.join(' ');
  if (!t.length) return marca;
  if (/rabe/i.test(a.tipo)) return marca + ' ' + t.join(' ');
  if (t.join(' ').length < 8) return a.mt[a.mt.length - 1] + ' ' + t.join(' ');
  return t.join(' ');
}
function cpCasa_(a, titulo, mlVar) {
  var n = cpNorm_(titulo);
  if (CP_RUIM.test(n)) return false;
  var marca = a.mt.join(' ');
  if (!new RegExp('\\b' + marca.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '\\b').test(n) && !(a.mt.length > 1 && new RegExp('\\b' + a.mt[a.mt.length - 1] + '\\b').test(n))) return false;
  var ml = mlVar || cpMl_(titulo);
  if (!ml || !a.ml || ml !== a.ml) return false;
  var c = cpConc_(titulo);
  if (a.conc && c !== a.conc) return false;
  var g = cpGenero_(titulo);
  if (a.gen && g && g !== a.gen) return false;
  var t = cpTokens_(titulo, a.mt);
  for (var i = 0; i < a.toks.length; i++) if (t.indexOf(a.toks[i]) < 0) return false;
  var ok = ['pour', 'edition', 'edicao', 'new', 'nova', 'classic', 'classico', 'oficial', 'refilavel', 'refillable', 'intenso'];
  for (var j = 0; j < t.length; j++) if (a.toks.indexOf(t[j]) < 0 && ok.indexOf(t[j]) < 0 && a.mt.indexOf(t[j]) < 0) return false;
  return true;
}

/* ---------------- utilidades ---------------- */

function cpNum_(t) { var m = String(t || '').match(/([\d.]+,\d{2})/); return m ? Number(m[1].replace(/\./g, '').replace(',', '.')) : null; }
function cpTeste() {
  var tok = PropertiesService.getScriptProperties().getProperty('LI_TOKEN');
  var r = UrlFetchApp.fetch('https://api.awsli.com.br/v1/produto_preco/?limit=2', { muteHttpExceptions: true, headers: { Authorization: 'Basic ' + tok } });
  Logger.log('API da loja: ' + r.getResponseCode());
  var t = UrlFetchApp.fetch('https://www.drogariasaopaulo.com.br/api/catalog_system/pub/products/search?ft=sauvage&_from=0&_to=1', { muteHttpExceptions: true });
  Logger.log('Drogaria SP: ' + t.getResponseCode());
  ['www.sephora.com.br', 'www.belezanaweb.com.br', 'www.drogasil.com.br', 'www.panvel.com', 'www.lojaglamourosa.com', 'www.anmyperfumes.com.br'].forEach(function (h) {
    var x = UrlFetchApp.fetch('https://' + h + '/', { muteHttpExceptions: true });
    Logger.log(h + ': ' + x.getResponseCode() + ' ' + x.getContentText().length);
  });
}
function cpR_(v) { return Math.round(Number(v) * 100) / 100; }
function cpBRL_(v) { return 'R$ ' + Utilities.formatString('%.2f', Number(v) || 0).replace('.', ','); }
function cpDesesc_(s) {
  return String(s).replace(/&quot;/g, '"').replace(/&#0?39;|&apos;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&')
    .replace(/&#(\d+);/g, function (m, c) { return String.fromCharCode(Number(c)); });
}
