/* LOJABIT — modo de teste do CONCIERGE (?lbv2=1). Só roda quando o interruptor (src/1799013.html) pôs a classe lbv2 no <html>.
   Desde 06/12/2026 o teste NÃO muda a cara do site (pedido do Nevander): só acrescenta o concierge e as melhorias, no visual
   de hoje. A cara nova (Vitrine) ficou guardada em v2/vitrine.src.css, fora do ar. */
(function () {
  var d = document, r = d.documentElement;
  if (!r.classList.contains('lbv2') || window.__lbV2) return;
  window.__lbV2 = 1;
  var cel = function () { return window.matchMedia('(max-width:979px)').matches; };
  /* de onde este arquivo veio (jsDelivr preso a um commit): o concierge e os dados dele saem do mesmo lugar */
  var BASE = (function () {
    var s = (d.currentScript && d.currentScript.src) || '';
    if (!/\/v2\/v2\.js/.test(s)) { var e = d.querySelector('script[src*="/v2/v2.js"]'); s = e ? e.src : ''; }
    return s ? s.replace(/v2\/v2\.js.*$/, '') : (window.__lbV2Base || '');
  })();
  window.__lbV2Base = BASE;
  function pronto(f) { if (d.readyState === 'loading') d.addEventListener('DOMContentLoaded', f); else f(); }

  /* Aviso discreto de que este aparelho está no modo de teste, com o atalho para voltar ao site atual. */
  function selo() {
    if (d.getElementById('lbv2-selo') || !d.body) return;
    try { if (sessionStorage.getItem('lbv2s') === '0') return; } catch (e) {}
    var e = d.createElement('div');
    e.id = 'lbv2-selo';
    e.innerHTML = '<span>Concierge · teste</span><a href="?lbv2=0">voltar ao site atual</a><button type="button" aria-label="Esconder este aviso">×</button>';
    d.body.appendChild(e);
    e.querySelector('button').addEventListener('click', function () {
      e.parentNode && e.parentNode.removeChild(e);
      try { sessionStorage.setItem('lbv2s', '0'); } catch (x) {}
    });
    if (cel()) setTimeout(function () { e.className = 'lbv2-some'; }, 9000);
  }

  /* ---------- CONCIERGE: carrega sob demanda (v2/concierge.js) ---------- */
  var fila = [], pedindo = 0;
  function carregaCon(cb) {               // baixa o concierge.js uma vez; cb roda quando ele estiver pronto
    if (window.__lbCon) { cb(); return; }
    fila.push(cb);
    if (pedindo) return; pedindo = 1;
    var s = d.createElement('script'); s.src = BASE + 'v2/concierge.js'; s.async = true;
    s.onload = function () { var f = fila; fila = []; if (window.__lbCon) f.forEach(function (c) { c(); }); };
    s.onerror = function () { pedindo = 0; fila = []; };
    d.head.appendChild(s);
  }
  function concierge(arg) { carregaCon(function () { window.__lbCon.abrir(arg || {}); }); }
  window.lbConcierge = concierge;
  var ICO = {
    mim: '<svg aria-hidden="true" width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3"><path d="M9 3h6v3H9zM10 6v2.5M14 6v2.5M7 10.5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2V19a2 2 0 0 1-2 2H9a2 2 0 0 1-2-2z"/></svg>',
    presente: '<svg aria-hidden="true" width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3"><path d="M4 10h16v10H4zM3 7h18v3H3zM12 7v13M12 7c-1.5-3-5-3-5-1s3 1 5 1zm0 0c1.5-3 5-3 5-1s-3 1-5 1z"/></svg>',
    provar: '<svg aria-hidden="true" width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3"><path d="M10 3h4v4h-4zM9 7h6l1 3v10H8V10z"/><path d="M8 14h8"/></svg>',
    kits: '<svg aria-hidden="true" width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3"><path d="M4 9h16v11H4zM9 9V6.5a3 3 0 0 1 6 0V9"/><path d="M8.5 13v4M12 13v4M15.5 13v4"/></svg>',
    entender: '<svg aria-hidden="true" width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5M11 8v3.5M11 14v.3"/></svg>'
  };
  /* ---------------- PERGUNTAR POR VOZ (06/12/2026) ----------------
     Pedido do Nevander ("matou a pau"): microfone no campo do concierge (home e janela). Usa o reconhecimento de voz do
     próprio navegador (Chrome no Android, Safari no iPhone): grátis, sem API e sem gravar nada. Onde o navegador não tem,
     o botão nem aparece. A pessoa fala, o texto vai aparecendo no campo e, quando ela para, a pergunta é enviada. */
  var SR = window.SpeechRecognition || window.webkitSpeechRecognition, OUVINDO = null;
  var MIC = '<svg aria-hidden="true" width="19" height="19" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6"><rect x="7" y="2.5" width="6" height="10.5" rx="3"/><path d="M4 9.8a6 6 0 0 0 12 0M10 15.8V18.3"/></svg>';
  function mic(form, envia) {
    if (!SR || !form || form.querySelector('.lbmic')) return;
    var inp = form.querySelector('input'), ph = inp.placeholder, bt = d.createElement('button');
    bt.type = 'button'; bt.className = 'lbmic'; bt.setAttribute('aria-label', 'Falar em vez de escrever'); bt.setAttribute('aria-pressed', 'false'); bt.innerHTML = MIC;
    form.appendChild(bt); form.classList.add('lbmic-on');
    if (ph.length > 30) inp.placeholder = ph = 'Escreva ou fale o que procura';   // o microfone ocupa espaço: frase curta
    bt.addEventListener('click', function () {
      if (OUVINDO) { try { OUVINDO.stop(); } catch (e) {} return; }
      var rec, fim = '', antes = inp.placeholder;
      try { rec = new SR(); } catch (e) { bt.hidden = true; return; }
      rec.lang = 'pt-BR'; rec.interimResults = true; rec.continuous = false; rec.maxAlternatives = 1;
      rec.onresult = function (ev) { var t = ''; for (var i = 0; i < ev.results.length; i++) t += ev.results[i][0].transcript; inp.value = t; if (ev.results[ev.results.length - 1].isFinal) fim = t; };
      rec.onerror = function (ev) { if (ev.error === 'not-allowed' || ev.error === 'service-not-allowed') antes = 'Microfone bloqueado. Escreva aqui'; else if (ev.error === 'no-speech') antes = 'Não ouvi. Toque no microfone e fale de novo'; };
      rec.onend = function () {
        OUVINDO = null; bt.classList.remove('on'); bt.setAttribute('aria-pressed', 'false'); inp.placeholder = antes || ph;
        var t = (fim || inp.value).trim(); if (t) { inp.value = ''; envia(t); }
      };
      OUVINDO = rec; bt.classList.add('on'); bt.setAttribute('aria-pressed', 'true'); inp.value = ''; inp.placeholder = 'Pode falar, estou ouvindo…';
      try { rec.start(); } catch (e) { OUVINDO = null; bt.classList.remove('on'); inp.placeholder = ph; }
    });
  }
  window.__lbMic = mic;
  /* ---------------- FOTO DO FRASCO (06/12/2026) ----------------
     Pedido do Nevander ("vamos fazer a questão da foto sim"): câmera no campo do concierge (home e janela) e na busca do
     celular. A pessoa tira (ou escolhe) a foto de um frasco; o concierge abre, lê a marca e o nome (IA no intermediário, a
     foto não fica guardada) e mostra o perfume, se a loja tiver, ou os parecidos à venda. */
  var CAM = '<svg aria-hidden="true" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M4 8h3l1.6-2.4h6.8L17 8h3a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V9a1 1 0 0 1 1-1z"/><circle cx="12" cy="13.2" r="3.6"/></svg>';
  function cam(form, quando, antes) {
    if (!form || form.querySelector('.lbcam') || !window.FileReader || !window.HTMLCanvasElement) return;
    var bt = d.createElement('button'), inp = d.createElement('input');
    bt.type = 'button'; bt.className = 'lbcam'; bt.setAttribute('aria-label', 'Mandar a foto de um frasco'); bt.innerHTML = CAM;
    inp.type = 'file'; inp.accept = 'image/*'; inp.className = 'lbcam-f'; inp.tabIndex = -1; inp.setAttribute('aria-hidden', 'true');
    inp.style.cssText = 'position:absolute;width:1px;height:1px;opacity:0;pointer-events:none;left:0;top:0';
    form.appendChild(inp);
    if (antes && antes.parentNode === form) form.insertBefore(bt, antes); else form.appendChild(bt);
    form.classList.add('lbcam-on');
    var ip = form.querySelector('input[type="text"], input[type="search"]');
    if (ip && form.classList.contains('lbmic-on')) ip.placeholder = 'Escreva, fale ou fotografe';
    bt.addEventListener('click', function () { inp.value = ''; inp.click(); });
    inp.addEventListener('change', function () { var f = inp.files && inp.files[0]; if (f) quando(f); });
  }
  window.__lbCam = cam;
  function camBusca() {                       // busca do celular (folha "Buscar" do rodapé)
    var f = d.querySelector('#lbxBusca form.lbx-bx'); if (!f || f.querySelector('.lbcam')) return;
    cam(f, function (arq) { try { if (window.__lbx && window.__lbx.fecha) window.__lbx.fecha(); } catch (e) {} concierge({ foto: arq }); }, f.querySelector('button[type="submit"]'));
  }
  // quem já usou o concierge neste aparelho (memória entre visitas, v2/concierge.js) ganha o atalho "Continuar de onde parei"
  function voltou() { try { var m = JSON.parse(localStorage.getItem('lbcon_mem') || 'null'); return !!(m && Date.now() - (m.t || 0) < 90 * 864e5 && (m.E || (m.sac || []).length || (m.viu || []).length)); } catch (e) { return false; } }
  function conciergeInicio() {
    if (d.getElementById('lbconHome') || !d.body || !d.body.classList.contains('pagina-inicial')) return;
    var host = cel() ? d.getElementById('lbxTopo') : d.querySelector('.conteiner-principal > section.lbq');
    if (!host) return;
    var depois = cel() ? host.querySelector('.lbx-hero') : null;      // no celular: logo abaixo do quadro preto do topo
    var e = d.createElement('section'); e.id = 'lbconHome'; e.setAttribute('aria-label', 'Concierge de perfumes');
    var a0 = new Date(Date.now() - 108e5), natal = (a0.getUTCMonth() === 10 && a0.getUTCDate() >= 15) || (a0.getUTCMonth() === 11 && a0.getUTCDate() <= 24);
    var t = [['mim', 'Para mim', 'achar meu próximo perfume'], natal ? ['natal', 'Presente de Natal', 'indico, vejo o prazo e escrevo o cartão'] : ['presente', 'Para presente', 'acertar no gosto de alguém'], ['provar', 'Provar antes do frasco', 'decants de 5, 10 e 30 ml'], ['entender', 'Entender um perfume', 'notas, quando usar e borrifadas'], ['kits', 'Kits prontos', 'mais vendidos, exóticos, uma de cada família e mais 20 combos']];
    e.innerHTML = '<div class="lbch-in"><div class="lbch-tx"><span class="lbch-k">Concierge @LOJABIT</span><h2>O que você procura <em>hoje?</em></h2>' +
      '<p>Eu te ajudo a escolher em poucos toques, com o porquê de cada indicação.</p>' +
      (voltou() ? '<button type="button" class="lbch-volta" data-m="">Continuar de onde parei</button>' : '') +
      '<form class="lbch-f"><input type="text" autocomplete="off" enterkeyhint="send" aria-label="Escreva o que procura" placeholder="Ou escreva: doce para a noite até R$ 300"><button type="submit" aria-label="Perguntar ao concierge"><svg aria-hidden="true" width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M3 10h13M11 5l5 5-5 5"/></svg></button></form></div>' +
      '<div class="lbch-g">' + t.map(function (x, i) { return '<button type="button" class="lbch-t' + (i === 0 ? ' lbch-t1' : '') + (i === 4 ? ' lbch-t5' : '') + '" data-m="' + x[0] + '">' + (ICO[x[0]] || ICO.presente) + '<span><b>' + x[1] + '</b><small>' + x[2] + '</small></span></button>'; }).join('') + '</div></div>';
    if (depois && depois.parentNode === host) host.insertBefore(e, depois.nextSibling); else host.insertBefore(e, host.firstChild);
    r.classList.add('lbcon-h');
    e.addEventListener('click', function (ev) { var b = ev.target.closest ? ev.target.closest('[data-m]') : null; if (b) concierge(b.getAttribute('data-m') ? { modo: b.getAttribute('data-m') } : {}); });
    e.querySelector('form').addEventListener('submit', function (ev) { ev.preventDefault(); var i = e.querySelector('input'), v = i.value.trim(); i.value = ''; i.blur(); concierge(v ? { texto: v } : {}); });
    mic(e.querySelector('form'), function (v) { concierge({ texto: v }); });
    cam(e.querySelector('form'), function (arq) { concierge({ foto: arq }); });
  }
  function conciergeProduto() {
    if (d.getElementById('lbconPP') || !d.body || !d.body.classList.contains('pagina-produto')) return;
    var h = d.querySelector('#corpo .principal h1.nome-produto'), box = d.querySelector('#corpo .principal .info-principal-produto');
    var fav = d.querySelector('a[href*="/conta/favorito/"][href$="/adicionar"]'), id = fav && (fav.getAttribute('href').match(/favorito\/(\d+)\//) || [])[1];
    if (!h || !box || !id || !/^\s*Perfume/i.test(h.textContent || '')) return;
    var mt = d.querySelector('meta[name="twitter:data2"]'); if (mt && /indispon/i.test(mt.getAttribute('content') || '')) return;   // esgotado: no lugar entra "na mesma pegada"
    var b = d.createElement('button'); b.type = 'button'; b.id = 'lbconPP';
    b.innerHTML = ICO.entender + '<span><b>Me explica este perfume</b><small>notas, quando usar e quantas borrifadas</small></span>';
    box.appendChild(b);
    b.addEventListener('click', function () { concierge({ id: id }); });
  }
  /* ---------- "EU USO O X" NA BUSCA (06/12/2026) ----------
     O cliente digita um perfume famoso na busca do site e vê, junto das sugestões, os perfumes da loja que a comunidade acha
     parecidos (frasco lacrado primeiro). Quem responde é o intermediário do concierge (Apps Script, ?parecido=): a base de
     parecidos fica só na planilha privada. Se a loja tem o próprio perfume, os parecidos vão para o fim da lista. */
  var IA = window.__lbConIA != null ? window.__lbConIA : 'https://script.google.com/macros/s/AKfycbyadrUq7cZc4qD_aqr1KIREPKLbpihRR_V7DqlmkDlmMeTTEiLEJUpfG8Ds_kRFqxRKjQ/exec';
  var PAR = {}, parQ = '', parT = 0, FOTO = 'https://cdn.awsli.com.br/';
  function escH(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function brl(v) { return 'R$ ' + Number(v).toFixed(2).replace('.', ',').replace(/\B(?=(\d{3})+(?!\d))/g, '.'); }
  function fotoP(x, t) { return FOTO + (t || '120x120') + (String(x.f).charAt(0) === '/' ? x.f : '/278/278816/produto/' + x.i + '/' + x.f); }
  function normQ(q) { return String(q || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[^a-z0-9 ]/g, ' ').replace(/\s+/g, ' ').trim(); }
  function quantos(pct) { return pct >= 85 ? '9 em cada 10 acham parecido' : pct >= 65 ? '7 em cada 10 acham parecido' : pct >= 50 ? 'metade acha parecido' : 'na mesma pegada'; }
  function blocoPar(r, grande) {
    if (!r || !r.refs || !r.refs.length) return '';
    return r.refs.map(function (g) {
      return '<div class="lbPar' + (grande ? ' lbParG' : '') + '"><div class="lbParH">Quem usa <b>' + escH(g.nome) + '</b> costuma gostar destes</div><div class="lbParL">' +
        g.itens.map(function (x) {
          return '<a class="lbParI" href="' + escH(x.u) + '"><img src="' + escH(fotoP(x, grande ? '300x300' : '120x120')) + '" alt="" loading="lazy"><span><span class="lbParN">' + escH(x.m + ' ' + x.n) + '</span><span class="lbParR">' + escH(quantos(x.pct)) + ' · ' + (x.fr ? 'frasco a partir de ' : 'a partir de ') + '<b>' + brl(x.p) + '</b></span></span></a>';
        }).join('') + '</div></div>';
    }).join('');
  }
  function pedePar(q, cb, extra) {
    var k = normQ(q);
    if (k.length < 4 && !extra) return cb(null);
    if (PAR[k] && !extra) return cb(PAR[k]);
    fetch(IA + '?parecido=' + encodeURIComponent(k) + (extra || '')).then(function (r) { return r.json(); }).then(function (r) { PAR[k] = r || { refs: [] }; cb(PAR[k]); }).catch(function () { cb(null); });
  }
  function poePar() {
    var cx = d.getElementById('lbSug'), r = PAR[normQ(parQ)];
    if (!cx || cx.style.display !== 'block' || cx.querySelector('.lbPar')) return;
    var h = blocoPar(r);
    if (!h) return;
    var tmp = d.createElement('div'); tmp.innerHTML = h;
    var ref = r.loja ? cx.querySelector('.lbT') : cx.firstChild;
    [].slice.call(tmp.children).forEach(function (n) { cx.insertBefore(n, ref); });
  }
  function ehBusca(t) { return t && t.tagName === 'INPUT' && t.name === 'q' && t.form && /\/buscar/.test(t.form.getAttribute('action') || ''); }
  function buscaParecidos() {
    if (buscaParecidos.ja) return; buscaParecidos.ja = 1;
    // o intermediário do Google demora alguns segundos para "acordar": ao tocar na busca, já acorda ele (uma vez por visita)
    d.addEventListener('focusin', function (e) { if (!ehBusca(e.target) || buscaParecidos.acordou) return; buscaParecidos.acordou = 1; try { fetch(IA).catch(function () {}); } catch (x) {} });
    d.addEventListener('input', function (e) {
      if (!ehBusca(e.target)) return;
      parQ = e.target.value; clearTimeout(parT);
      parT = setTimeout(function () { var q = parQ; pedePar(q, function () { if (q === parQ) { var cx = d.getElementById('lbSug'); var o = cx && cx.querySelector('.lbPar'); while (o) { o.parentNode.removeChild(o); o = cx.querySelector('.lbPar'); } poePar(); } }); }, 650);
    });
    // a busca do site redesenha a lista a cada letra: o bloco volta logo depois
    var olha = setInterval(function () {
      var cx = d.getElementById('lbSug');
      if (!cx || !window.MutationObserver) return;
      clearInterval(olha);
      new MutationObserver(function () { if (PAR[normQ(parQ)]) poePar(); }).observe(cx, { childList: true });
    }, 800);
    // página de resultados (/buscar?q=...): o bloco entra em cima (ou embaixo, se a loja tem o perfume)
    if (/^\/buscar/.test(location.pathname)) {
      var q = (location.search.match(/[?&]q=([^&]*)/) || [])[1];
      // a busca feita entra no relatório semanal do que os clientes procuram (sem dados pessoais): quantos produtos a loja mostrou
      var h1 = d.querySelector('#corpo h1'), nRes = h1 && /n[ãa]o encontrou nenhum resultado/i.test(h1.textContent || '') ? 0 : d.querySelectorAll('#corpo .listagem .listagem-item').length;
      if (q) pedePar(decodeURIComponent(q.replace(/\+/g, ' ')), function (r) {
        var h = blocoPar(r, 1); if (!h) return;
        var lista = d.querySelector('#corpo .listagem') || d.querySelector('#corpo .conteudo') || d.querySelector('#corpo');
        if (!lista) return;
        var e = d.createElement('section'); e.className = 'lbParPg'; e.innerHTML = h;
        if (r.loja) lista.parentNode.insertBefore(e, lista.nextSibling); else lista.parentNode.insertBefore(e, lista);
      }, '&log=1&n=' + nRes);
    }
  }

  /* ---------- PERFUME ESGOTADO: "na mesma pegada, pronto para enviar" (06/12/2026) ----------
     Pedido do Nevander: em vez de só "avise-me", indicar na hora outro com a mesma pegada para o cliente já fechar a compra.
     O bloco entra logo acima do aviso de indisponível (o "avise-me" continua embaixo); quem escolhe os perfumes é o concierge (v2/concierge.js). */
  function esgotado() {
    var ex = d.getElementById('lbpg'), av0 = esgotado.av;   // se outro código da página mexer em volta, o bloco volta para logo acima do aviso
    if (ex && av0 && av0.previousSibling !== ex && av0.parentNode) av0.parentNode.insertBefore(ex, av0);
    if (esgotado.ja || !d.body || !d.body.classList.contains('pagina-produto')) return;
    var h = d.querySelector('#corpo .principal h1.nome-produto'), meta = d.querySelector('meta[name="twitter:data2"]');
    if (!h || !/^\s*Perfume/i.test(h.textContent || '') || !meta || !/indispon/i.test(meta.getAttribute('content') || '')) return;
    var id = '', av = null;
    [].forEach.call(d.querySelectorAll('#corpo .principal .acoes-produto[data-produto-id]'), function (b) { if (!id) id = b.getAttribute('data-produto-id'); if (!av && !b.classList.contains('hide') && b.querySelector('.avise-me')) av = b; });
    if (!id) return;
    esgotado.ja = 1;
    var nome = (h.textContent || '').replace(/\s+/g, ' ').trim(), t = /^Perfume\s+[ÁA]rabe/i.test(nome) ? 'A' : /^Perfume\s+de\s+Nicho/i.test(nome) ? 'N' : 'I';
    nome = nome.replace(/^Perfume\s+(?:[ÁA]rabe|de\s+Nicho|Importado)?\s*/i, '').replace(/\s+(Eau\s+de\s+(Parfum|Toilette|Cologne)|Extrait\s+de\s+Parfum|Parfum|Elixir)\s*$/i, '');
    var box = d.createElement('section'); box.id = 'lbpg'; box.className = 'lbpg'; box.hidden = true;
    box.innerHTML = '<p class="lbpg-k">Esgotou por enquanto</p><h2>Na mesma pegada, pronto para enviar</h2><p class="lbpg-s">Escolhidos pelos acordes e pelas notas deste perfume. Frasco lacrado, estoque conferido agora.</p><div class="lbpg-l"></div>' +
      '<button type="button" class="lbpg-con">Quer outra sugestão? Pergunte ao concierge</button>';
    var alvo = av || d.querySelector('#corpo .principal .info-principal-produto');
    if (!alvo) return;
    if (av) { esgotado.av = av; alvo.parentNode.insertBefore(box, alvo); } else alvo.appendChild(box);   // antes do "avise-me": quem chegou aqui já vê o que levar hoje
    carregaCon(function () { if (window.__lbCon.pegadaPagina) window.__lbCon.pegadaPagina(box, { id: id, nome: nome, t: t }); });
  }

  /* ---------- CONCIERGE NA SACOLA (06/12/2026): presente da casa, o que combina e dúvida antes de fechar ---------- */
  function sacola() {
    if (sacola.ja || !/^\/carrinho/.test(location.pathname)) return;
    var linhas = d.querySelectorAll('tr[data-produto-id]');
    if (!linhas.length) return;
    sacola.ja = 1;
    var vids = [].map.call(linhas, function (tr) { return [tr.getAttribute('data-produto-id'), parseInt(tr.getAttribute('data-produto-quantidade'), 10) || 1]; });
    var box = d.createElement('section'); box.id = 'lbconSac'; box.className = 'lbsc'; box.hidden = true;
    var it = d.querySelector('#lbxSacola .lbx-sc-itens'), tab = d.querySelector('.tabela-carrinho');
    if (it) it.parentNode.insertBefore(box, it.nextSibling);
    else if (tab) tab.parentNode.insertBefore(box, tab.nextSibling);
    else return;
    carregaCon(function () { if (window.__lbCon.sacola) window.__lbCon.sacola(box, vids); });
  }

  function conciergeHash() { if (/^#concierge/.test(location.hash) && !conciergeHash.ja) { conciergeHash.ja = 1; concierge({}); } }

  function tudo() { try { buscaParecidos(); } catch (e) {} try { conciergeInicio(); } catch (e) {} try { conciergeProduto(); } catch (e) {} try { esgotado(); } catch (e) {} try { sacola(); } catch (e) {} try { conciergeHash(); } catch (e) {} try { camBusca(); } catch (e) {} }
  pronto(function () { try { selo(); } catch (e) {} tudo(); setTimeout(tudo, 800); setTimeout(tudo, 2500); setTimeout(tudo, 6000); });
})();
