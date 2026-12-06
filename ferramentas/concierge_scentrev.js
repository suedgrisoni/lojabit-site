/* Coletor da ScentRev para a base de conhecimento do concierge (@LOJABIT).
 * Roda no Chrome do Nevander, na aba https://mcp.scentrev.com/playground LOGADA na conta dele (chave frag_live_aL…).
 * Regras da ScentRev: uma conta só, 300 consultas por dia (zera 00:00 UTC = 21:00 em Brasília), 1.500 por semana,
 * uma chamada por vez com 12,5 s entre elas. Nada de cookies ou tokens fora do navegador.
 *
 * Como usar (cole este arquivo inteiro no javascript da aba e depois):
 *   LB.conta()                         -> true se é a conta certa
 *   LB.buscar([[id, consulta], ...])   -> busca cada perfume (1 consulta cada); guarda em localStorage LB_busca
 *   LB.perfis([[id, slug], ...])       -> puxa o perfil completo dos escolhidos (1 consulta cada); guarda em LB_perfis
 *   LB.status()                        -> andamento;  LB.parar = true para interromper
 *   LB.exportar('LB_busca' | 'LB_perfis') -> texto JSON para levar de volta
 *   LB.limpar()                        -> apaga LB_busca e LB_perfis da aba (fazer no começo de cada coleta nova)
 */
(() => {
  const LS = window.localStorage;
  const get = (k, d) => { try { const v = JSON.parse(LS.getItem(k)); return v == null ? d : v; } catch (e) { return d; } };
  const put = (k, v) => LS.setItem(k, JSON.stringify(v));
  const LB = window.LB = window.LB || {};
  LB.PAUSA = 12500; LB.LIMITE_DIA = 290;
  LB.SECOES = ['identity', 'performance', 'appreciation', 'notes', 'note_pyramid', 'accords', 'perfumers', 'pros_cons', 'reminds_of', 'price_value'];
  if (!LB._wk) LB._wk = new Worker(URL.createObjectURL(new Blob(['onmessage=e=>setTimeout(()=>postMessage(e.data.id),e.data.ms)'], { type: 'text/javascript' })));
  LB.sleep = ms => new Promise(r => { const id = Math.random(); const h = e => { if (e.data === id) { LB._wk.removeEventListener('message', h); r(); } }; LB._wk.addEventListener('message', h); LB._wk.postMessage({ id, ms }); });
  LB.conta = async () => { try { const k = await fetch('/api/keys').then(r => r.json()); return Array.isArray(k) && k.some(x => (x.key_prefix || '').startsWith('frag_live_aL')); } catch (e) { return false; } };
  LB.cota = async () => fetch('/api/usage/quota').then(r => r.json()).catch(() => ({}));
  LB.inv = async (tool, args) => {
    let r, j = null;
    try { r = await fetch('/api/playground/invoke', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ tool, arguments: args }) }); j = await r.json(); } catch (e) { }
    await LB.sleep(LB.PAUSA);
    const res = j && j.result; if (res && res._ui) delete res._ui;
    return { http: r ? r.status : 0, res };
  };
  const lista = res => { if (!res) return []; if (Array.isArray(res)) return res; return res.results || res.fragrances || res.items || res.matches || []; };
  const roda = async (chave, fila, fn) => {
    if (LB.rodando) return 'já está rodando'; LB.rodando = chave; LB.msg = '';
    try {
      if (!(await LB.conta())) { LB.msg = 'conta errada ou deslogada'; return LB.msg; }
      const feitos = get(chave, {});
      for (const item of fila) {
        if (LB.parar) { LB.msg = 'parado'; break; }
        if (feitos[item[0]]) continue;
        const q = await LB.cota();
        if ((q.daily_used || 0) >= LB.LIMITE_DIA || (q.weekly_limit && q.weekly_used >= q.weekly_limit - 5)) { LB.msg = 'cota no fim: continuar depois das 21h (Brasília)'; break; }
        feitos[item[0]] = await fn(item); put(chave, feitos);
      }
      return LB.msg || 'fim';
    } finally { LB.rodando = false; LB.parar = false; }
  };
  LB.buscar = fila => { roda('LB_busca', fila, async ([id, q]) => { const r = await LB.inv('search_fragrances', { query: q, limit: 10, verbosity: 'standard' }); return { q, http: r.http, c: lista(r.res).map(c => [c.fragrance_slug || c.slug, c.name || c.fragrance_name, c.brand_slug, c.release_year, c.gender]) }; }); return 'iniciado: ' + fila.length; };
  LB.perfis = fila => { roda('LB_perfis', fila, async ([id, slug]) => { const r = await LB.inv('get_fragrance_profile', { fragrance_slug: slug, sections: LB.SECOES }); return { slug, http: r.http, perfil: r.res || null }; }); return 'iniciado: ' + fila.length; };
  LB.status = () => ({ busca: Object.keys(get('LB_busca', {})).length, perfis: Object.keys(get('LB_perfis', {})).length, rodando: LB.rodando || false, msg: LB.msg || '' });
  LB.exportar = chave => JSON.stringify(get(chave, {}));
  LB.limpar = () => { LS.removeItem('LB_busca'); LS.removeItem('LB_perfis'); return 'limpo'; };
  return 'coletor pronto';
})()
