/* LOJABIT — versão "Vitrine" (v2), modo de teste. Só roda quando o interruptor (src/1799013.html) pôs a classe lbv2 no <html>.
   Quase tudo é CSS (v2.css). Aqui fica só o que o CSS não alcança. */
(function () {
  var d = document, r = d.documentElement;
  if (!r.classList.contains('lbv2') || window.__lbV2) return;
  window.__lbV2 = 1;
  var cel = function () { return window.matchMedia('(max-width:979px)').matches; };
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

  function tudo() { try { ig(); } catch (e) {} }
  pronto(function () { try { selo(); } catch (e) {} tudo(); setTimeout(tudo, 800); setTimeout(tudo, 2500); setTimeout(tudo, 6000); });
})();
