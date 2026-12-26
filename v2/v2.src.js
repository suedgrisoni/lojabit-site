/* LOJABIT — CONCIERGE e melhorias do site (v2). Roda quando o interruptor (src/1799013.html) pôs a classe lbv2 no <html>.
   Desde 06/12/2026 (noite) está no ar para TODOS os clientes (pedido do Nevander: "colocar tudo online"); um aparelho
   pode desligar com www.lojabit.com/?lbv2=0 (e religar com ?lbv2=1). Não muda a cara do site: só acrescenta o concierge,
   os kits e as melhorias, no visual de hoje. A cara nova (Vitrine) ficou guardada em v2/vitrine.src.css, fora do ar. */
(function () {
  var d = document, r = d.documentElement;
  /* promoção dos decants da loja (DECANTS_3_6_9 no painel), igual ao src/1799002.html: [quantos, % off].
     08/12/2026: 3 = 3%, 6 = 6%, 9 = 10% (antes 5/10/15). Mudou no painel? Mude aqui, no 1799002 e no concierge_ia/Code.gs. */
  var DESC_DEC = [[3, 3], [6, 6], [9, 10]];
  function descDec(n) { var p = 0; for (var i = 0; i < DESC_DEC.length; i++) if (n >= DESC_DEC[i][0]) p = DESC_DEC[i][1]; return p; }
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
  /* ---------------- CONTADOR DE USO (07/12/2026) ----------------
     Pedido do Nevander: medir o uso do concierge e dos kits. Cada página junta só contagens (ex.: {"kh_vista":1,"kh_toque:vendidos":1})
     e manda UMA vez, ao sair da página ou ir para outra aba (sendBeacon, sem atrasar nada). Nada de dado pessoal. O
     intermediário do concierge soma por dia e grava na aba "uso" da planilha das perguntas. */
  var USO = {}, USOV = {};
  function uso(ev) { if (!ev || !/^[a-z_]{2,16}(:[a-z0-9_]{1,24})?$/.test(ev)) return; USO[ev] = (USO[ev] || 0) + 1; }
  function usoUma(ev) { if (USOV[ev]) return; USOV[ev] = 1; uso(ev); }      // conta uma vez por página
  function usoEnvia() {
    var ks = Object.keys(USO); if (!ks.length || !IA) return;
    var corpo = JSON.stringify({ uso: USO }); USO = {};
    try { if (navigator.sendBeacon && navigator.sendBeacon(IA, corpo)) return; } catch (e) {}
    try { fetch(IA, { method: 'POST', body: corpo, keepalive: true, mode: 'no-cors', headers: { 'Content-Type': 'text/plain;charset=utf-8' } }).catch(function () {}); } catch (e) {}
  }
  window.addEventListener('pagehide', usoEnvia);
  d.addEventListener('visibilitychange', function () { if (d.visibilityState === 'hidden') usoEnvia(); });
  function vista(el, ev) {                    // conta quando pelo menos 40% do bloco apareceu na tela (uma vez por página)
    if (!el) return;
    if (!window.IntersectionObserver) { usoUma(ev); return; }
    var io = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { usoUma(ev); io.disconnect(); } }); }, { threshold: 0.4 });
    io.observe(el);
  }
  window.__lbUso = uso;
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
      try { rec.start(); uso('voz'); } catch (e) { OUVINDO = null; bt.classList.remove('on'); inp.placeholder = ph; }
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
    vista(e, 'ch_vista');
    e.addEventListener('click', function (ev) { var b = ev.target.closest ? ev.target.closest('[data-m]') : null; if (b) concierge(b.getAttribute('data-m') ? { modo: b.getAttribute('data-m') } : {}); });
    e.querySelector('form').addEventListener('submit', function (ev) { ev.preventDefault(); var i = e.querySelector('input'), v = i.value.trim(); i.value = ''; i.blur(); concierge(v ? { texto: v } : {}); });
    mic(e.querySelector('form'), function (v) { concierge({ texto: v }); });
    cam(e.querySelector('form'), function (arq) { concierge({ foto: arq }); });
  }
  function conciergeProduto() {
    if (d.getElementById('lbconPP') || !d.body || !d.body.classList.contains('pagina-produto')) return;
    var h = d.querySelector('#corpo .principal h1.nome-produto'), box = d.querySelector('#corpo .principal .info-principal-produto');
    var fav = d.querySelector('a[href*="/conta/favorito/"][href$="/adicionar"]'), id = fav && (fav.getAttribute('href').match(/favorito\/(\d+)\//) || [])[1];
    /* 16/12/2026: também nos relógios, cremes, body splash e skincare (a ficha completa vem de concierge/o/<id>.json) */
    var nm = (h && h.textContent || '').replace(/\s+/g, ' ').trim();
    var tipo = /^Perfume/i.test(nm) ? 'p' : /^Rel[óo]gio/i.test(nm) ? 'rel' : /^Body Splash|^Body Mist/i.test(nm) ? 'body' : /^(Creme (Hidratante|Corporal)|Lo[çc][ãa]o)/i.test(nm) ? 'creme' : /^(Creme Facial|T[ôo]nico|M[áa]scara Facial|Patch|Medicube)/i.test(nm) ? 'pele' : '';
    if (!h || !box || !id || !tipo) return;
    var mt = d.querySelector('meta[name="twitter:data2"]'); if (mt && /indispon/i.test(mt.getAttribute('content') || '')) return;   // esgotado: no lugar entra "na mesma pegada"
    var TX = { p: ['Me explica este perfume', 'notas, quando usar e quantas borrifadas'], rel: ['Me explica este relógio', 'em números, no seu pulso, onde usar e a história'],
      body: ['Me explica este body splash', 'notas, como usar e o perfume da mesma fragrância'], creme: ['Me explica este creme', 'notas, como usar e o perfume da mesma fragrância'], pele: ['Me explica este cuidado', 'ativos, benefícios e como usar'] }[tipo];
    var b = d.createElement('button'); b.type = 'button'; b.id = 'lbconPP';
    b.innerHTML = ICO.entender + '<span><b>' + TX[0] + '</b><small>' + TX[1] + '</small></span>';
    box.appendChild(b);
    b.addEventListener('click', function () { uso('pp_toque' + (tipo === 'p' ? '' : ':' + tipo)); concierge(tipo === 'p' ? { id: id } : { id: id, o: 1 }); });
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
    var qk = 'pq ' + normQ(parQ); if (!USOV[qk]) { USOV[qk] = 1; uso('par_vista'); }   // uma vez por busca diferente
  }
  function ehBusca(t) { return t && t.tagName === 'INPUT' && t.name === 'q' && t.form && /\/buscar/.test(t.form.getAttribute('action') || ''); }
  function buscaParecidos() {
    if (buscaParecidos.ja) return; buscaParecidos.ja = 1;
    // o intermediário do Google demora alguns segundos para "acordar": ao tocar na busca, já acorda ele (uma vez por visita)
    d.addEventListener('focusin', function (e) { if (!ehBusca(e.target) || buscaParecidos.acordou) return; buscaParecidos.acordou = 1; try { fetch(IA).catch(function () {}); } catch (x) {} });
    d.addEventListener('click', function (e) { var a = e.target.closest ? e.target.closest('.lbParI') : null; if (a) uso('par_toque'); }, true);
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
      // anota só a 1ª página: passar para a página 2, 3... não é uma busca nova (07/12/2026)
      var pg1 = !/[?&]pagina=([2-9]|\d{2,})(&|$)/.test(location.search);
      if (q) pedePar(decodeURIComponent(q.replace(/\+/g, ' ')), function (r) {
        var h = blocoPar(r, 1); if (!h) return;
        if (pg1) uso('par_vista');
        var lista = d.querySelector('#corpo .listagem') || d.querySelector('#corpo .conteudo') || d.querySelector('#corpo');
        if (!lista) return;
        var e = d.createElement('section'); e.className = 'lbParPg'; e.innerHTML = h;
        if (r.loja) lista.parentNode.insertBefore(e, lista.nextSibling); else lista.parentNode.insertBefore(e, lista);
      }, pg1 ? '&log=1&n=' + nRes : '');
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

  /* ---------- BARRA DO CELULAR NA PÁGINA ESGOTADA (26/12/2026): quem chega do Google pela primeira vez ainda carrega o código do painel,
     que mostrava "a partir de R$ 0,00 / Escolher". Aqui a barra vira "Esgotou por enquanto / Ver" já na primeira visita. ---------- */
  function barraEsgotada() {
    var p = d.getElementById('lbxComprar'), mt = d.querySelector('meta[name="twitter:data2"]');
    if (!p || p.getAttribute('data-esg') || !mt || !/indispon/i.test(mt.getAttribute('content') || '')) return;
    p.setAttribute('data-esg', '1'); p.innerHTML = p.innerHTML;   // elementos novos: o código antigo da barra deixa de mandar nela
    var h = d.querySelector('#corpo .principal h1.nome-produto'), s = p.querySelector('small'), b = p.querySelector('b'), f = p.querySelector('button');
    if (!s || !b || !f) return;
    s.textContent = 'Esgotou por enquanto'; b.textContent = h && /^\s*Perfume/i.test(h.textContent || '') ? 'Parecidos à venda' : 'Avise-me quando chegar';
    f.textContent = 'Ver'; f.className = '';
    f.addEventListener('click', function () {
      var z = d.getElementById('lbpg'); if (!z || z.hidden) z = [].filter.call(d.querySelectorAll('.avise-me'), function (x) { return x.offsetParent !== null; })[0];
      if (z) window.scrollTo({ top: Math.max(0, z.getBoundingClientRect().top + window.pageYOffset - 130), behavior: 'smooth' });
    });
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


  /* ---------------- KITS PRONTOS NA HOME E NA PÁGINA DO PERFUME (06/12/2026) ----------------
     Pedido do Nevander: "colocar os kits direto na home de forma espetacular e chamando atenção" e, na página de cada
     perfume, "este perfume está no kit X: leve os 6 com 6% off" (o % vem de DESC_DEC). Quem monta os kits é o robô (concierge/kits.json, com o
     que está em estoque, refeito a cada rodada dos carrosséis); aqui só a vitrine. Ao tocar, o concierge abre o kit,
     confere estoque e preço na hora e põe o kit inteiro na sacola. Sem preço aqui de propósito: o preço certo é o da hora. */
  var KITS = null, kitsFila = null;
  function kitsDados(cb) {
    if (KITS) { cb(KITS); return; }
    if (kitsFila) { kitsFila.push(cb); return; }
    kitsFila = [cb];
    var urls = [BASE + 'concierge/kits.json', BASE.replace('//cdn.', '//fastly.') + 'concierge/kits.json'];
    (function tenta() {
      var u = urls.shift();
      if (!u || !BASE) { var f0 = kitsFila; kitsFila = null; f0.forEach(function (c) { c(null); }); return; }
      fetch(u).then(function (x) { if (!x.ok) throw 0; return x.json(); }).then(function (o) {
        if (!o || !o.kits) throw 0;
        KITS = o; var f = kitsFila; kitsFila = null; f.forEach(function (c) { c(o); });
      }).catch(tenta);
    })();
  }
  function kitAcha(o, k, g) { return o && o.kits.filter(function (x) { return x.k === k && x.g === g && ((x.dec || []).length || (x.fr || []).length); })[0]; }
  function miniFoto(o, i, t) { var m = o && o.mini && o.mini[i]; return m && m[2] ? fotoP({ i: i, f: m[2] }, t || '200x200') : ''; }
  // [tema, gênero, título, frase, fundo] — a ordem é a da vitrine; o 1º é o cartão de destaque
  var KH = [['vendidos', 'U', 'Os mais vendidos', 'Os que mais saem da @LOJABIT', 'k1'], ['familias', 'U', 'Uma de cada família', 'Descubra do que você gosta', 'k2'],
    ['casal', 'C', 'Kit casal', '3 para ela e 3 para ele', 'k3'], ['novos', 'U', 'Chegaram agora', 'Os que acabaram de chegar', 'k4'],
    ['arabes_grifes', 'U', 'Árabes que lembram grifes', 'Na linha dos famosos', 'k5'], ['doce', 'U', 'Combo doce', 'Baunilha, caramelo e gourmand', 'k6'],
    ['citrico', 'U', 'Combo cítrico', 'Limpos e frescos para o calor', 'k7'], ['amadeirado', 'U', 'Combo amadeirado', 'Madeiras, oud e couro', 'k8'],
    ['ela_noite', 'F', 'Ela de noite', 'Sedutores e marcantes', 'k9'], ['ele_noite', 'M', 'Ele de noite', 'Quentes e intensos', 'k10'],
    ['exoticos', 'U', 'Os mais exóticos', 'Tabaco, couro e defumados', 'k11'], ['nicho', 'U', 'Nicho para começar', 'A porta da alta perfumaria', 'k12']];
  var KH6 = { vendidos: 1, familias: 1, casal: 1 };
  function kitSelo(n) { return n >= 3 ? [n + ' decants', descDec(n) + '% OFF'] : ['2 frascos', 'lacrados']; }
  function kitsHome() {
    if (d.getElementById('lbkh') || !d.body || !d.body.classList.contains('pagina-inicial')) return;
    var host = cel() ? d.getElementById('lbxTopo') : d.querySelector('.conteiner-principal > section.lbq');
    if (!host) return;
    var e = d.createElement('section'); e.id = 'lbkh'; e.setAttribute('aria-label', 'Kits prontos');
    e.innerHTML = '<div class="lbkh-in"><div class="lbkh-tx"><span class="lbkh-k"><i aria-hidden="true">✦</i> Kits prontos · novidade</span>' +
      '<h2>Prove 6 perfumes <em>com ' + descDec(6) + '% off</em></h2><p>Montados pelo nosso concierge com o que está em estoque hoje. Abra, confira e leve o kit inteiro para a sacola.</p>' +
      '<div class="lbkh-nav"><button type="button" data-d="-1" aria-label="Kits anteriores"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M12.5 4.5L7 10l5.5 5.5"/></svg></button><button type="button" data-d="1" aria-label="Mais kits"><svg aria-hidden="true" width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M7.5 4.5L13 10l-5.5 5.5"/></svg></button></div></div>' +
      '<div class="lbkh-l" role="list">' + KH.map(function (x, n) {
        var sl = kitSelo(KH6[x[0]] ? 6 : 3);
        return '<button type="button" role="listitem" class="lbkh-c lbkh-' + x[4] + (n === 0 ? ' lbkh-c1' : '') + '" data-k="' + x[0] + '" data-g="' + x[1] + '">' +
          '<span class="lbkh-top"><span class="lbkh-n">' + sl[0] + '</span><span class="lbkh-o">' + sl[1] + '</span></span>' +
          '<span class="lbkh-fx" aria-hidden="true"><span></span><span></span><span></span></span>' +
          '<span class="lbkh-t">' + escH(x[2]) + '</span><span class="lbkh-s">' + escH(x[3]) + '</span><span class="lbkh-ns"></span><span class="lbkh-b">Ver o kit<svg aria-hidden="true" width="16" height="16" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 10h13M11 5l5 5-5 5"/></svg></span></button>';
      }).join('') + '<button type="button" role="listitem" class="lbkh-c lbkh-todos" data-k=""><span class="lbkh-t">Ver todos os kits</span><span class="lbkh-s">25 temas: por estilo, por momento e para descobrir</span><span class="lbkh-b">Abrir<svg aria-hidden="true" width="16" height="16" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 10h13M11 5l5 5-5 5"/></svg></span></button></div>' +
      '<div class="lbkh-dots" aria-hidden="true"></div></div>';
    var hero = cel() ? host.querySelector('.lbx-hero') : null, con = d.getElementById('lbconHome');
    if (hero && hero.parentNode === host) host.insertBefore(e, hero.nextSibling);       // celular: logo abaixo do quadro preto do topo
    else if (con && con.parentNode === host) host.insertBefore(e, con.nextSibling);      // computador: logo abaixo do concierge
    else host.insertBefore(e, host.firstChild);
    r.classList.add('lbkh-on');
    vista(e.querySelector('.lbkh-l'), 'kh_vista');
    e.addEventListener('click', function (ev) {
      var nv = ev.target.closest ? ev.target.closest('.lbkh-nav button') : null;
      if (nv) { var ll = e.querySelector('.lbkh-l'); ll.scrollBy({ left: (+nv.getAttribute('data-d') || 1) * Math.max(280, ll.clientWidth * 0.8), behavior: 'smooth' }); return; }
      var b = ev.target.closest ? ev.target.closest('.lbkh-c') : null; if (!b) return;
      var k = b.getAttribute('data-k');
      uso('kh_toque:' + (k || 'todos'));
      concierge(k ? { kit: k, g: b.getAttribute('data-g') } : { modo: 'kits' });
    });
    kitsDados(function (o) {
      if (!o) return;
      [].forEach.call(e.querySelectorAll('.lbkh-c[data-k]'), function (b) {
        var k = b.getAttribute('data-k'); if (!k) return;
        var kt = kitAcha(o, k, b.getAttribute('data-g')) || kitAcha(o, k, 'U');
        if (!kt) { b.parentNode.removeChild(b); return; }            // tema sem itens hoje: o cartão sai da vitrine
        if (kt.g !== b.getAttribute('data-g')) b.setAttribute('data-g', kt.g);
        var ids = (kt.dec || []).length ? kt.dec : kt.fr, sl = kitSelo((kt.dec || []).length);
        b.querySelector('.lbkh-n').textContent = sl[0]; b.querySelector('.lbkh-o').textContent = sl[1];
        var fx = b.querySelectorAll('.lbkh-fx > span'), pos = ids.length >= 3 ? [1, 0, 2] : [0, 1];
        [].forEach.call(fx, function (sp, j) {
          var i = ids[pos[j]], u = i ? miniFoto(o, i) : '';
          if (u) sp.innerHTML = '<img src="' + escH(u) + '" alt="" loading="lazy" decoding="async">'; else sp.parentNode.removeChild(sp);
        });
        var nomes = ids.map(function (i) { var m = o.mini && o.mini[i]; return m ? m[1] : ''; }).filter(Boolean);
        b.querySelector('.lbkh-ns').textContent = nomes.length > 3 ? nomes.slice(0, 3).join(' · ') + ' e mais ' + (nomes.length - 3) : nomes.join(' · ');
        b.setAttribute('aria-label', b.querySelector('.lbkh-t').textContent + ': ' + sl[0] + ', ' + sl[1] + '. ' + nomes.join(', '));
      });
      e.classList.add('lbkh-ok');
    });
    // pontinhos do carrossel (celular): mostram que tem mais cartões para o lado
    var l = e.querySelector('.lbkh-l'), dots = e.querySelector('.lbkh-dots'), tm = 0;
    function pontos() {
      var cs = l.querySelectorAll('.lbkh-c'), n = cs.length, w = l.scrollWidth - l.clientWidth;
      if (w < 8) { dots.innerHTML = ''; return; }
      var at = Math.round((l.scrollLeft / w) * (n - 1));
      if (dots.children.length !== n) dots.innerHTML = new Array(n + 1).join('<i></i>');
      [].forEach.call(dots.children, function (x, j) { x.className = j === at ? 'on' : ''; });
    }
    l.addEventListener('scroll', function () { clearTimeout(tm); tm = setTimeout(pontos, 60); }, { passive: true });
    setTimeout(pontos, 300); window.addEventListener('resize', function () { clearTimeout(tm); tm = setTimeout(pontos, 120); });
  }
  // página do perfume: "Este perfume está no kit X"
  var KPRI = ['vendidos', 'familias', 'casal', 'novos', 'arabes_grifes', 'doce', 'citrico', 'amadeirado', 'baunilha', 'oud', 'floral', 'banho', 'tudo',
    'ela_noite', 'ele_noite', 'ela_dia', 'ele_dia', 'trabalho', 'encontros', 'verao', 'frio', 'exoticos', 'longa', 'nicho', 'classicos'];
  var KNOME = { vendidos: 'Os mais vendidos', familias: 'Uma de cada família', casal: 'Kit casal', novos: 'Chegaram agora', arabes_grifes: 'Árabes que lembram grifes',
    doce: 'Combo doce', citrico: 'Combo cítrico', amadeirado: 'Combo amadeirado', baunilha: 'Combo baunilha', oud: 'Combo oud', floral: 'Combo florais',
    banho: 'Banho tomado', tudo: 'Um pouco de tudo', ela_noite: 'Ela de noite', ele_noite: 'Ele de noite', ela_dia: 'Ela de dia', ele_dia: 'Ele de dia',
    trabalho: 'Para o trabalho', encontros: 'Para encontros', verao: 'Verão', frio: 'Noites de frio', exoticos: 'Os mais exóticos', longa: 'Duram o dia todo',
    nicho: 'Nicho para começar', classicos: 'Clássicos importados' };
  // lugar do aviso: logo depois da compra (botão + formas de pagamento), para não empurrar a escolha do tamanho para baixo
  function kitLugar(e) {
    var pr = d.querySelector('#corpo .principal'); if (!pr || !e) return;
    var ac = [].filter.call(pr.querySelectorAll('.acoes-produto'), function (x) { return !x.classList.contains('hide') && x.offsetHeight > 0; })[0];
    if (!ac || ac.parentNode.parentNode !== pr.parentNode && ac.parentNode !== pr) ac = null;
    var ref = ac;
    while (ref && ref.nextElementSibling && ref.nextElementSibling !== e && /(^|\s)(lbx-pg|lbx-pgd|lbp-bts|lbp-pag)(\s|$)/.test(ref.nextElementSibling.className || '')) ref = ref.nextElementSibling;
    if (ref) { if (ref.nextElementSibling !== e) ref.parentNode.insertBefore(e, ref.nextSibling); return; }
    var box = pr.querySelector('.info-principal-produto'), pp = d.getElementById('lbconPP');
    if (e.parentNode) return;
    if (pp && pp.parentNode === box) box.insertBefore(e, pp.nextSibling); else if (box) box.appendChild(e);
  }
  function kitProduto() {
    if (kitProduto.ja) { kitLugar(d.getElementById('lbkp')); return; }
    if (!d.body || !d.body.classList.contains('pagina-produto')) return;
    var h = d.querySelector('#corpo .principal h1.nome-produto'), box = d.querySelector('#corpo .principal .info-principal-produto');
    var fav = d.querySelector('a[href*="/conta/favorito/"][href$="/adicionar"]'), id = fav && (fav.getAttribute('href').match(/favorito\/(\d+)\//) || [])[1];
    if (!h || !box || !id || !/^\s*Perfume/i.test(h.textContent || '')) return;
    var mt = d.querySelector('meta[name="twitter:data2"]'); if (mt && /indispon/i.test(mt.getAttribute('content') || '')) return;   // esgotado: lá entra "na mesma pegada"
    kitProduto.ja = 1;
    kitsDados(function (o) {
      if (!o || d.getElementById('lbkp')) return;
      var ach = [];
      o.kits.forEach(function (kt) {
        var p = KPRI.indexOf(kt.k); if (p < 0 || !KNOME[kt.k]) return;
        var fmt = (kt.dec || []).indexOf(id) >= 0 ? 'dec' : (kt.fr || []).indexOf(id) >= 0 ? 'fr' : '';
        if (!fmt) return;
        ach.push([(fmt === 'dec' ? 0 : 100) + p + (kt.g === 'U' || kt.g === 'C' ? 0 : 0.5), kt, fmt]);
      });
      if (!ach.length) return;
      ach.sort(function (a, b) { return a[0] - b[0]; });
      var kt = ach[0][1], fmt = ach[0][2], ids = kt[fmt], n = ids.length, outros = ach.length - 1;
      var tit = KNOME[kt.k] + (kt.g === 'F' && kt.k.indexOf('_') < 0 ? ' para ela' : kt.g === 'M' && kt.k.indexOf('_') < 0 ? ' para ele' : '');
      var frase = fmt === 'dec' ? 'Leve os ' + n + ' decants de 5 ml juntos com ' + descDec(n) + '% off. Abra o kit e coloque os ' + n + ' na sacola de uma vez.' :
        'Os ' + n + ' frascos lacrados combinam entre si. Abra o kit e coloque os ' + n + ' na sacola de uma vez.';
      var e = d.createElement('section'); e.id = 'lbkp'; e.className = 'lbkp';
      e.innerHTML = '<span class="lbkp-k"><i aria-hidden="true">✦</i> Kit pronto' + (fmt === 'dec' ? ' · ' + descDec(n) + '% OFF' : '') + '</span>' +
        '<p class="lbkp-t">Este perfume está no kit <b>' + escH(tit) + '</b></p><p class="lbkp-s">' + frase + '</p>' +
        '<div class="lbkp-f" aria-hidden="true">' + ids.map(function (i) { var u = miniFoto(o, i, '120x120'); return u ? '<span' + (i === id ? ' class="eu"' : '') + '><img src="' + escH(u) + '" alt="" loading="lazy" decoding="async"></span>' : ''; }).join('') + '</div>' +
        '<button type="button" class="lbkp-b">Ver o kit<svg aria-hidden="true" width="16" height="16" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M3 10h13M11 5l5 5-5 5"/></svg></button>' +
        (outros > 0 ? '<button type="button" class="lbkp-m">Ele está em mais ' + outros + (outros > 1 ? ' kits' : ' kit') + ': ver todos</button>' : '');
      kitLugar(e);
      if (!e.parentNode) return;
      vista(e, 'kp_vista');
      e.querySelector('.lbkp-b').addEventListener('click', function () { uso('kp_toque:' + kt.k); concierge({ kit: kt.k, g: kt.g }); });
      var m = e.querySelector('.lbkp-m'); if (m) m.addEventListener('click', function () { uso('kp_toque:todos'); concierge({ modo: 'kits' }); });
    });
  }

  // links diretos (e-mail, Instagram, WhatsApp): #concierge abre o concierge; #kit/<tema>/<F|M|U|C> abre o kit
  function conciergeHash() {
    if (conciergeHash.ja) return;
    var mk = location.hash.match(/^#kit\/([a-z_]+)(?:\/([FMUC]))?/);
    if (mk) { conciergeHash.ja = 1; concierge({ kit: mk[1], g: mk[2] || '' }); return; }
    if (/^#concierge/.test(location.hash)) { conciergeHash.ja = 1; concierge({}); }
  }
  window.addEventListener('hashchange', function () { conciergeHash.ja = 0; conciergeHash(); });

  function tudo() { try { buscaParecidos(); } catch (e) {} try { conciergeInicio(); } catch (e) {} try { kitsHome(); } catch (e) {} try { conciergeProduto(); } catch (e) {} try { kitProduto(); } catch (e) {} try { esgotado(); } catch (e) {} try { barraEsgotada(); } catch (e) {} try { sacola(); } catch (e) {} try { conciergeHash(); } catch (e) {} try { camBusca(); } catch (e) {} }
  pronto(function () { tudo(); setTimeout(tudo, 800); setTimeout(tudo, 2500); setTimeout(tudo, 6000); });
})();
