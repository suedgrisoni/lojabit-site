/* Coletor da ScentRev para a base de conhecimento do concierge (@LOJABIT).
 * Roda no Chrome do Nevander, na aba https://mcp.scentrev.com/playground LOGADA na conta dele (chave frag_live_aL…).
 * Regras da ScentRev: uma conta só, 300 consultas por dia (zera 00:00 UTC = 21:00 em Brasília), 1.500 por semana,
 * uma chamada por vez com 12,5 s entre elas. Nada de cookies ou tokens fora do navegador.
 *
 * Como usar (cole este arquivo inteiro no javascript da aba e depois):
 *   await LB.conta()                   -> true se é a conta certa
 *   LB.limpar()                        -> apaga LB_busca e LB_perfis da aba (fazer no começo de cada coleta nova)
 *   LB.buscar([[id, consulta1, consulta2], ...]) -> busca cada perfume (1 consulta; a 2ª só se a 1ª vier vazia); guarda em LB_busca
 *   LB.status()                        -> andamento;  LB.parar = true para interromper
 *   LB.casar(loja)                     -> loja = {id: [marca, nome, genero]}; escolhe sozinho quando marca e nome batem
 *                                         exatamente (LB.escolhas); devolve as dúvidas {id: [slugs]} para decidir à mão
 *   LB.escolher(id, slug|null)         -> grava a decisão de uma dúvida
 *   LB.perfis()                        -> puxa o perfil completo dos escolhidos (1 consulta cada); guarda em LB_perfis
 *   LB.mostrar()                       -> põe na página o resultado pronto para a planilha (linhas [id, json]); leia com
 *                                         get_page_text e grave na aba "entrada" da planilha de conhecimento
 *                                         (o robô diário do Apps Script junta na base). Quem não tem perfil sai com sr_tentado.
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
  // fila: [[id, consulta1, consulta2?], ...]; a consulta 2 (formato slug: marca-nome) só é usada se a 1 não trouxer nada
  LB.buscar = fila => { roda('LB_busca', fila, async ([id, q, q2]) => {
    const conv = res => lista(res).map(c => [c.fragrance_slug || c.slug, c.name || c.fragrance_name, c.brand_slug, c.release_year, c.gender]);
    let r = await LB.inv('search_fragrances', { query: q, limit: 10, verbosity: 'standard' }), c = conv(r.res), usada = q;
    if (!c.length && q2) { r = await LB.inv('search_fragrances', { query: q2, limit: 10, verbosity: 'standard' }); c = conv(r.res); usada = q2; }
    return { q: usada, http: r.http, c };
  }); return 'iniciado: ' + fila.length; };
  LB.perfis = fila => { roda('LB_perfis', fila, async ([id, slug]) => { const r = await LB.inv('get_fragrance_profile', { fragrance_slug: slug, sections: LB.SECOES }); return { slug, http: r.http, perfil: r.res || null }; }); return 'iniciado: ' + fila.length; };
  LB.status = () => ({ busca: Object.keys(get('LB_busca', {})).length, perfis: Object.keys(get('LB_perfis', {})).length, rodando: LB.rodando || false, msg: LB.msg || '' });
  LB.exportar = chave => JSON.stringify(get(chave, {}));
  LB.limpar = () => { LS.removeItem('LB_busca'); LS.removeItem('LB_perfis'); LS.removeItem('LB_escolhas'); return 'limpo'; };

  // ---- casamento (mesmas regras de ferramentas/concierge_scentrev.py) ----
  const sa = s => (s || '').normalize('NFKD').replace(/[̀-ͯ]/g, '').toLowerCase();
  const norm = s => sa(s).replace(/&/g, ' and ').replace(/[^a-z0-9]+/g, ' ').trim();
  const TIRA = /\b(eau de parfum|eau de toilette|eau de cologne|extrait de parfum|edp|edt|parfum|for women and men|for women|for men|pour homme|pour femme|for her|for him)\b/g;
  const nucleo = (s, marca) => { let t = norm(s).replace(TIRA, ' '); for (const w of norm(marca).split(' ')) if (w.length > 2) t = t.replace(new RegExp('\\b' + w + '\\b', 'g'), ' '); return t.replace(/\s+/g, ' ').trim(); };
  LB.casar = loja => {
    const f = get('LB_busca', {}), esc = get('LB_escolhas', {}), duv = {};
    for (const [id, x] of Object.entries(f)) {
      if (!loja[id] || id in esc) continue;
      if (!x.c || !x.c.length) { esc[id] = null; continue; }
      const [m, n] = loja[id], alvo = nucleo(n, m), mt = norm(m).split(' ').filter(w => w.length > 2 && !['parfums', 'perfumes', 'paris', 'parfum'].includes(w));
      const ok = x.c.filter(c => { const bs = norm((c[2] || '').replace(/-/g, ' ')); const marcaOk = !mt.length || mt.some(w => bs.split(' ').includes(w)) || (m === 'Paco Rabanne' && bs.includes('rabanne')) || (m.startsWith('Lattafa') && bs.includes('lattafa')); return marcaOk && nucleo(c[1], bs) === alvo; });
      if (ok.length === 1) esc[id] = ok[0][0]; else duv[id] = x.c.slice(0, 6).map(c => c[0] + ' (' + (c[3] || '?') + ', ' + (c[4] || '?') + ')');
    }
    put('LB_escolhas', esc);
    return { escolhidos: Object.values(esc).filter(Boolean).length, sem: Object.values(esc).filter(v => v === null).length, duvidas: duv };
  };
  LB.escolher = (id, slug) => { const e = get('LB_escolhas', {}); e[id] = slug || null; put('LB_escolhas', e); return id + ' -> ' + (slug || 'null'); };
  const perfisOrig = LB.perfis;
  LB.perfis = fila => perfisOrig(fila || Object.entries(get('LB_escolhas', {})).filter(([, v]) => v));

  // ---- perfil da ScentRev -> campos da base (mesmo que campos_scentrev em ferramentas/concierge_conhecimento.py) ----
  const EST = { winter: 'inverno', fall: 'outono', autumn: 'outono', spring: 'primavera', summer: 'verão' };
  const CAT = { excellent: 'excelente', good: 'bom', fair: 'razoável', poor: 'fraco', average: 'médio', moderate: 'moderada', long_lasting: 'longa', eternal: 'eterna', weak: 'fraca', very_weak: 'muito fraca', strong: 'forte', enormous: 'enorme', intimate: 'discreta', beloved: 'muito amado', liked: 'gostado', loved: 'amado', mixed: 'divide opiniões', disliked: 'pouco gostado', excellent_value: 'ótimo custo-benefício', good_value: 'bom custo-benefício', fair_value: 'custo-benefício razoável', poor_value: 'caro pelo que entrega', overpriced: 'caro pelo que entrega', feminine: 'feminino', masculine: 'masculino', unisex: 'compartilhável', below_average: 'abaixo da média', above_average: 'acima da média', positive: 'bem avaliado', negative: 'pouco gostado', very_long_lasting: 'muito longa', soft: 'suave', very_strong: 'muito forte' };
  const cat = v => CAT[String(v || '')] || String(v || '').replace(/_/g, ' ');
  LB.campos = pf => {
    const k = {}, lem = ((pf.reminds_of || {}).reminds_of) || [];
    k.lembra = lem.filter(x => x.name).slice(0, 10).map(x => { const slug = x.fragrance_slug || ''; let i = -1; for (const suf of ['-' + sa(x.name).replace(/ /g, '-'), '-' + x.name.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '')]) { const j = slug.lastIndexOf(suf); if (j > 0 && j + suf.length === slug.length) { i = j; break; } } return [x.name, (i > 0 ? slug.slice(0, i) : slug).replace(/-/g, ' '), Math.round((+x.like_ratio || 0) * 100) / 100]; });
    const pc = pf.pros_cons || {};
    k.pros = (pc.pros || []).map(x => x.text).filter(Boolean).slice(0, 7);
    k.contras = (pc.cons || []).map(x => x.text).filter(Boolean).slice(0, 6);
    const perf = pf.performance || {}, bs = ((perf.season || {}).by_season) || {};
    const es = Object.entries(bs).sort((a, b) => (b[1].score || 0) - (a[1].score || 0)).map(([s, v]) => (EST[s] || s) + ' ' + cat(v.category));
    if (es.length) k.estacoes = es.join(', ');
    const dz = []; for (const [c, r] of [['longevity', 'fixação'], ['projection', 'projeção'], ['sillage', 'rastro']]) { const v = perf[c] || {}; if (v.category) { let t = cat(v.category); if (r === 'rastro') t = t.replace(/moderada$/, 'moderado').replace(/fraca$/, 'fraco').replace(/discreta$/, 'discreto'); dz.push(r + ' ' + t); } }
    if (dz.length) k.desempenho = dz.join(', ');
    const ide = pf.identity || {}, av = [], rt = ide.rating || {};
    if (rt.score != null) av.push('nota ' + (rt.score * 5).toFixed(1) + '/5 (' + (rt.n_records || '?') + ' votos)');
    const ap = ((pf.appreciation || {}).appreciation) || {}; if (ap.category) av.push(cat(ap.category));
    const pv = pf.price_value || {}; if (pv.category) av.push(cat(pv.category));
    if (av.length) k.avaliacao = av.join(', ');
    return k;
  };
  LB.linhas = () => {
    const esc = get('LB_escolhas', {}), pf = get('LB_perfis', {}), hoje = new Date().toISOString().slice(0, 10), out = [];
    for (const [id, slug] of Object.entries(esc)) {
      const p = slug && pf[id] && pf[id].perfil;
      if (p && !p.error && p.reminds_of) { const k = LB.campos(p); k.fonte_scentrev = slug + ' · ' + hoje; out.push([id, JSON.stringify(k)]); }
      else if (!slug || (pf[id] && pf[id].http)) out.push([id, JSON.stringify({ sr_tentado: hoje })]);
    }
    return out;
  };
  LB.mostrar = () => { const l = LB.linhas(); document.body.innerHTML = ''; const pre = document.createElement('pre'); pre.id = 'lb-saida'; pre.textContent = 'LB_LINHAS ' + l.length + '\n' + l.map(x => x[0] + '\t' + x[1]).join('\n'); document.body.appendChild(pre); return l.length + ' linhas na página'; };
  return 'coletor pronto';
})()
