/* LOJABIT — versão "Vitrine" (v2), modo de teste. Só roda quando o interruptor (src/1799013.html) pôs a classe lbv2 no <html>.
   Quase tudo é CSS (v2.css). Aqui fica só o que o CSS não alcança. */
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

  /* O bloco do Instagram da página inicial (celular) recebe order:1!important direto no elemento, por outro código;
     na Vitrine ele vai depois das marcas. */
  function ig() {
    if (!cel() || !r.classList.contains('lbx-home')) return;
    var e = d.querySelector('.conteiner-principal > .lbsi-igsec');
    if (!e) return;
    var poe = function () { if (e.style.getPropertyValue('order') !== '8') e.style.setProperty('order', '8', 'important'); };
    poe();
    if (!e.__v2o && window.MutationObserver) { e.__v2o = new MutationObserver(poe); e.__v2o.observe(e, { attributes: true, attributeFilter: ['style'] }); }
  }

  /* Aviso discreto de que este aparelho está no modo de teste, com o atalho para voltar ao site atual. */
  function selo() {
    if (d.getElementById('lbv2-selo') || !d.body) return;
    try { if (sessionStorage.getItem('lbv2s') === '0') return; } catch (e) {}
    var e = d.createElement('div');
    e.id = 'lbv2-selo';
    e.innerHTML = '<span>Vitrine · teste</span><a href="?lbv2=0">voltar ao site atual</a><button type="button" aria-label="Esconder este aviso">×</button>';
    d.body.appendChild(e);
    e.querySelector('button').addEventListener('click', function () {
      e.parentNode && e.parentNode.removeChild(e);
      try { sessionStorage.setItem('lbv2s', '0'); } catch (x) {}
    });
    if (cel()) setTimeout(function () { e.className = 'lbv2-some'; }, 9000);
  }

  /* ---------- CONCIERGE: carrega sob demanda (v2/concierge.js) ---------- */
  var fila = [], pedindo = 0;
  function concierge(arg) {
    if (window.__lbCon) { window.__lbCon.abrir(arg); return; }
    fila.push(arg || {});
    if (pedindo) return; pedindo = 1;
    var s = d.createElement('script'); s.src = BASE + 'v2/concierge.js'; s.async = true;
    s.onload = function () { var f = fila; fila = []; if (window.__lbCon) f.forEach(function (a) { window.__lbCon.abrir(a); }); };
    s.onerror = function () { pedindo = 0; fila = []; };
    d.head.appendChild(s);
  }
  window.lbConcierge = concierge;
  var ICO = {
    mim: '<svg aria-hidden="true" width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3"><path d="M9 3h6v3H9zM10 6v2.5M14 6v2.5M7 10.5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2V19a2 2 0 0 1-2 2H9a2 2 0 0 1-2-2z"/></svg>',
    presente: '<svg aria-hidden="true" width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3"><path d="M4 10h16v10H4zM3 7h18v3H3zM12 7v13M12 7c-1.5-3-5-3-5-1s3 1 5 1zm0 0c1.5-3 5-3 5-1s-3 1-5 1z"/></svg>',
    provar: '<svg aria-hidden="true" width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3"><path d="M10 3h4v4h-4zM9 7h6l1 3v10H8V10z"/><path d="M8 14h8"/></svg>',
    entender: '<svg aria-hidden="true" width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3"><circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5M11 8v3.5M11 14v.3"/></svg>'
  };
  function conciergeInicio() {
    if (d.getElementById('lbconHome') || !d.body || !d.body.classList.contains('pagina-inicial')) return;
    var host = cel() ? d.getElementById('lbxTopo') : d.querySelector('.conteiner-principal > section.lbq');
    if (!host) return;
    var e = d.createElement('section'); e.id = 'lbconHome'; e.setAttribute('aria-label', 'Concierge de perfumes');
    var t = [['mim', 'Para mim', 'achar meu próximo perfume'], ['presente', 'Para presente', 'acertar no gosto de alguém'], ['provar', 'Provar antes do frasco', 'decants de 5, 10 e 30 ml'], ['entender', 'Entender um perfume', 'notas, quando usar e borrifadas']];
    e.innerHTML = '<div class="lbch-in"><div class="lbch-tx"><span class="lbch-k">Concierge @LOJABIT</span><h2>O que você procura <em>hoje?</em></h2>' +
      '<p>Responda em poucos toques e veja os perfumes certos para você, com o porquê de cada indicação.</p>' +
      '<form class="lbch-f"><input type="text" autocomplete="off" enterkeyhint="send" aria-label="Escreva o que procura" placeholder="Ou escreva: doce para a noite até R$ 300"><button type="submit" aria-label="Perguntar ao concierge"><svg aria-hidden="true" width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M3 10h13M11 5l5 5-5 5"/></svg></button></form></div>' +
      '<div class="lbch-g">' + t.map(function (x, i) { return '<button type="button" class="lbch-t' + (i === 0 ? ' lbch-t1' : '') + '" data-m="' + x[0] + '">' + ICO[x[0]] + '<span><b>' + x[1] + '</b><small>' + x[2] + '</small></span></button>'; }).join('') + '</div></div>';
    host.insertBefore(e, host.firstChild);
    r.classList.add('lbcon-h');
    e.addEventListener('click', function (ev) { var b = ev.target.closest ? ev.target.closest('[data-m]') : null; if (b) concierge({ modo: b.getAttribute('data-m') }); });
    e.querySelector('form').addEventListener('submit', function (ev) { ev.preventDefault(); var i = e.querySelector('input'), v = i.value.trim(); i.value = ''; i.blur(); concierge(v ? { texto: v } : {}); });
  }
  function conciergeProduto() {
    if (d.getElementById('lbconPP') || !d.body || !d.body.classList.contains('pagina-produto')) return;
    var h = d.querySelector('#corpo .principal h1.nome-produto'), box = d.querySelector('#corpo .principal .info-principal-produto');
    var fav = d.querySelector('a[href*="/conta/favorito/"][href$="/adicionar"]'), id = fav && (fav.getAttribute('href').match(/favorito\/(\d+)\//) || [])[1];
    if (!h || !box || !id || !/^\s*Perfume/i.test(h.textContent || '')) return;
    var b = d.createElement('button'); b.type = 'button'; b.id = 'lbconPP';
    b.innerHTML = ICO.entender + '<span><b>Me explica este perfume</b><small>notas, quando usar e quantas borrifadas</small></span>';
    box.appendChild(b);
    b.addEventListener('click', function () { concierge({ id: id }); });
  }
  function conciergeHash() { if (/^#concierge/.test(location.hash) && !conciergeHash.ja) { conciergeHash.ja = 1; concierge({}); } }

  function tudo() { try { ig(); } catch (e) {} try { conciergeInicio(); } catch (e) {} try { conciergeProduto(); } catch (e) {} try { conciergeHash(); } catch (e) {} }
  pronto(function () { try { selo(); } catch (e) {} tudo(); setTimeout(tudo, 800); setTimeout(tudo, 2500); setTimeout(tudo, 6000); });
})();
