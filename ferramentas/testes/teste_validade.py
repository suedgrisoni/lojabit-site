"""Testes da regra de validade (01/12/2026) com os arquivos novos de dist/ (só no navegador do teste).
Planta dados velhos/errados no localStorage e confere se o site troca na tela."""
import asyncio, os, re, sys, time, json
from playwright.async_api import async_playwright

RAIZ = '/home/claude/lojabit-site'
B = 'https://www.lojabit.com'
ARQ = re.compile(r'^https://(?:cdn|fastly)\.jsdelivr\.net/gh/suedgrisoni/lojabit-site@[^/]+/dist/(cab\.css|cab\.js|rod\.css|rod\.js)$')
PROXY = {'server': os.environ['HTTPS_PROXY']} if os.environ.get('HTTPS_PROXY') else None
PC = {'viewport': {'width': 1440, 'height': 900},
      'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36'}
CEL = {'viewport': {'width': 390, 'height': 844}, 'device_scale_factor': 3, 'is_mobile': True, 'has_touch': True,
       'user_agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'}
LOCAL = '--antigo' not in sys.argv
RES = []


def ok(nome, cond, info=''):
    RES.append((nome, bool(cond), info))
    print(('OK   ' if cond else 'FALHA ') + nome + (' | ' + str(info)[:300] if info else ''), flush=True)


async def contexto(b, kw):
    ctx = await b.new_context(**kw)
    pg = await ctx.new_page()
    erros = []
    pg.on('pageerror', lambda e: None if 'ServiceWorker' in str(e) else erros.append(str(e)[:200]))
    if LOCAL:
        async def rota(route):
            m = ARQ.match(route.request.url)
            if not m: return await route.continue_()
            corpo = open(os.path.join(RAIZ, 'dist', m.group(1)), 'rb').read()
            ct = 'text/css; charset=utf-8' if m.group(1).endswith('.css') else 'application/javascript; charset=utf-8'
            await route.fulfill(status=200, body=corpo, headers={'content-type': ct, 'access-control-allow-origin': '*'})
        await pg.route('**/*', rota)
    return ctx, pg, erros


async def ir(pg, path):
    await pg.goto(f'{B}{path}{"&" if "?" in path else "?"}nc={int(time.time()*1000)}', wait_until='load', timeout=150000)


async def teste_pc_cartoes(b):
    """Computador, categoria: lbv2 com 40 min e preço errado -> aparece e é trocado; com 3 h -> nunca aparece."""
    ctx, pg, erros = await contexto(b, PC)
    await ir(pg, '/perfumes-arabes')
    await pg.wait_for_timeout(6000)
    urls = await pg.evaluate("""() => [...document.querySelectorAll('.listagem-item[data-lb-url]')].filter(c=>c.querySelector('.lb-var')).map(c=>c.getAttribute('data-lb-url')).slice(0,4)""")
    ok('pc: cartões com tamanhos na 1ª carga', len(urls) >= 2, urls)
    if len(urls) < 2: await ctx.close(); return
    u40, u3h = urls[0], urls[1]
    await pg.evaluate("""([a,b]) => { for (const [u,idade] of [[a,40*60e3],[b,3*3600e3]]) { const k='lbv2:'+u; const j=JSON.parse(localStorage.getItem(k));
        j.t=Date.now()-idade; j.d.vars.forEach(v=>{v.price=1.11; v.pix=1}); localStorage.setItem(k, JSON.stringify(j)); } }""", [u40, u3h])
    await ir(pg, '/perfumes-arabes')
    # logo depois de carregar: o de 40 min pode mostrar 1,11; o de 3 h não pode
    vistos = {'40': set(), '3h': set()}
    for i in range(24):
        r = await pg.evaluate("""([a,b]) => { const t = u => { const c=[...document.querySelectorAll('.listagem-item')].find(x=>x.getAttribute('data-lb-url')===u); const v=c&&c.querySelector('.lb-var'); return v? v.textContent : ''; }; return [t(a), t(b)]; }""", [u40, u3h])
        if '1,11' in r[0]: vistos['40'].add('errado')
        elif r[0]: vistos['40'].add('certo')
        if '1,11' in r[1]: vistos['3h'].add('errado')
        elif r[1]: vistos['3h'].add('certo')
        await pg.wait_for_timeout(500)
    final = await pg.evaluate("""([a]) => { const c=[...document.querySelectorAll('.listagem-item')].find(x=>x.getAttribute('data-lb-url')===a); return c && c.querySelector('.lb-var') ? c.querySelector('.lb-var').textContent : ''; }""", [u40])
    ok('pc: salvo há 40 min com preço errado é trocado na tela', '1,11' not in final and final, {'visto': sorted(vistos['40']), 'final': final[:120]})
    ok('pc: salvo há 3 h nunca aparece', 'errado' not in vistos['3h'], sorted(vistos['3h']))
    st = await pg.evaluate("""([a]) => { const j=JSON.parse(localStorage.getItem('lbv2:'+a)); return [Date.now()-j.t, j.d.vars.some(v=>v.price===1.11)]; }""", [u40])
    ok('pc: guardou o preço novo com hora nova', st[0] < 60000 and not st[1], st)
    ok('pc: sem erro de JavaScript', not erros, erros)
    await ctx.close()


async def teste_cel_cartoes(b):
    """Celular, categoria: base com preço errado (instantâneo) é conferida e trocada; lbxP2 com 3 h não aparece."""
    ctx, pg, erros = await contexto(b, CEL)
    await ir(pg, '/perfumes-arabes')
    await pg.wait_for_timeout(9000)
    info = await pg.evaluate("""() => { const cs=[...document.querySelectorAll('.lbx-card')].filter(c=>c.__d && c.__v && c.querySelector('.lbx-tam')); return {n: document.querySelectorAll('.lbx-card').length, ok: cs.length, base: !!localStorage.getItem('lbFil1'), us: cs.slice(0,3).map(c=>[c.__d.u, c.__d.pv])}; }""")
    ok('cel: cartões com tamanhos', info['ok'] >= 2, info)
    if info['ok'] < 2: await ctx.close(); return
    (u1, pv1), (u2, pv2) = info['us'][0], info['us'][1]
    # 1) base: troca o 2º tamanho de u1 para 1,11 (o menor continua igual, para a base ser aceita); tira o conferido de u1
    plant = await pg.evaluate("""([u,u2]) => { const j=JSON.parse(localStorage.getItem('lbFil1')); const r=j.p.find(x=>x[1]===u); if(!r) return 'sem base';
        const vs=(r[7]||[]).filter(x=>x[3]&&x[1]>0).sort((a,b)=>a[1]-b[1]); if (vs.length<2) return 'poucos tamanhos';
        vs[vs.length-1][1]=9999.99; localStorage.setItem('lbFil1', JSON.stringify(j)); localStorage.setItem('lbFil1t', String(Date.now()));
        const f=JSON.parse(localStorage.getItem('lbxP2')||'{}'); delete f[u];
        if (f[u2]) { f[u2].t=Date.now()-3*3600e3; f[u2].v.forEach(x=>x[1]=1.11); } localStorage.setItem('lbxP2', JSON.stringify(f));
        return 'ok ' + (f[u2] ? 'lbxP2-3h' : 'sem lbxP2 u2'); }""", [u1, u2])
    ok('cel: dados plantados', plant.startswith('ok'), plant)
    await ir(pg, '/perfumes-arabes')
    viu = {'b': set(), '3h': set()}
    for i in range(30):
        r = await pg.evaluate("""([a,b]) => { const t=u=>{ const c=[...document.querySelectorAll('.lbx-card')].find(x=>x.__d&&x.__d.u===u); return c&&c.__v? JSON.stringify(c.__v):''; }; return [t(a), t(b)]; }""", [u1, u2])
        if '9999.99' in r[0]: viu['b'].add('errado')
        elif r[0]: viu['b'].add('certo')
        if '1.11' in r[1]: viu['3h'].add('errado')
        elif r[1]: viu['3h'].add('certo')
        await pg.wait_for_timeout(500)
    fim = await pg.evaluate("""([a]) => { const c=[...document.querySelectorAll('.lbx-card')].find(x=>x.__d&&x.__d.u===a); return c&&c.__v? JSON.stringify(c.__v):''; }""", [u1])
    ok('cel: preço errado vindo da base é trocado na tela', fim and '9999.99' not in fim, {'visto': sorted(viu['b']), 'fim': fim[:160]})
    ok('cel: salvo há 3 h nunca aparece', 'errado' not in viu['3h'], sorted(viu['3h']))
    ok('cel: sem erro de JavaScript', not erros, erros)
    await ctx.close()


async def teste_busca(b, kw, nome):
    """Sugestões da busca: lbPrecos4 com 40 min e preço errado -> trocado depois de conferir."""
    ctx, pg, erros = await contexto(b, kw)
    await ir(pg, '/')
    await pg.wait_for_timeout(5000)
    campo = pg.locator('input[name=q]').first
    if nome == 'cel':
        # no celular o campo fica atrás do botão da busca
        await pg.evaluate("""() => { const b=document.querySelector('#lbxBar [data-k="busca"], .lbx-busca, [data-k=busca]'); b&&b.click(); }""")
        await pg.wait_for_timeout(800)
        campo = pg.locator('input[name=q]:visible').first
    await pg.evaluate("() => { const b=document.documentElement.classList.contains('lbmob')&&document.querySelector('[data-k=busca]'); b&&b.click(); }"); await pg.wait_for_timeout(1200)
    await pg.evaluate("() => { const d=document.getElementById('lbxBusca'); const c=(d&&d.offsetParent!==null&&d.querySelector('input'))||[...document.querySelectorAll('input[name=q]')].find(x=>x.offsetParent)||document.querySelector('input[name=q]'); c.focus(); }")
    await pg.keyboard.type('tonka granado', delay=60)
    await pg.wait_for_timeout(4000)
    us = await pg.evaluate("""() => [...document.querySelectorAll('#lbSug a[role=option]')].map(a=>a.getAttribute('href')).slice(0,3)""")
    ok(nome + ': sugestões aparecem', len(us) >= 1, us)
    if not us: await ctx.close(); return
    u = us[0]
    await pg.evaluate("""([u]) => { const m=JSON.parse(localStorage.getItem('lbPrecos4')||'{}'); const v=(m[u]&&m[u].v)||[['5 ml',1.11,1,'1']]; v.forEach(x=>x[1]=1.11);
        m[u]={t:Date.now()-40*60e3, v:v}; localStorage.setItem('lbPrecos4', JSON.stringify(m)); localStorage.removeItem('lbFil1t'); }""", [u])
    await ir(pg, '/')
    await pg.wait_for_timeout(5000)
    if nome == 'cel':
        await pg.evaluate("""() => { const b=document.querySelector('#lbxBar [data-k="busca"], .lbx-busca, [data-k=busca]'); b&&b.click(); }""")
        await pg.wait_for_timeout(800)
    campo = pg.locator('input[name=q]:visible').first if nome == 'cel' else pg.locator('input[name=q]').first
    await pg.evaluate("() => { const b=document.documentElement.classList.contains('lbmob')&&document.querySelector('[data-k=busca]'); b&&b.click(); }"); await pg.wait_for_timeout(1200)
    await pg.evaluate("() => { const d=document.getElementById('lbxBusca'); const c=(d&&d.offsetParent!==null&&d.querySelector('input'))||[...document.querySelectorAll('input[name=q]')].find(x=>x.offsetParent)||document.querySelector('input[name=q]'); c.focus(); }")
    await pg.keyboard.type('tonka granado', delay=60)
    vis = set()
    for i in range(20):
        t = await pg.evaluate("""([u]) => { const a=[...document.querySelectorAll('#lbSug a[role=option]')].find(x=>x.getAttribute('href')===u); const p=a&&a.querySelector('.lbP'); return p?p.textContent:''; }""", [u])
        if '1,11' in t: vis.add('errado')
        elif t: vis.add('certo')
        await pg.wait_for_timeout(400)
    ok(nome + ': preço errado salvo há 40 min é trocado na sugestão', 'certo' in vis and t and '1,11' not in t, {'visto': sorted(vis), 'fim': t})
    ok(nome + ': sem erro de JavaScript', not erros, erros)
    await ctx.close()


async def teste_carrossel_pc(b):
    """Computador, página do produto: cartão do carrossel com preço guardado diferente é corrigido pelo conferido."""
    ctx, pg, erros = await contexto(b, PC)
    await ir(pg, '/perfume-de-nicho-granado-tonka-eau-de-toilette')
    await pg.wait_for_timeout(4000)
    await pg.evaluate('window.scrollTo(0, document.body.scrollHeight*0.6)')
    await pg.wait_for_timeout(8000)
    r = await pg.evaluate("""() => { const cs=[...document.querySelectorAll('.lbsm .listagem-item')]; return cs.slice(0,6).map(c=>[c.getAttribute('data-lb-url'), (c.querySelector('.preco-produto')||{}).textContent, !!c.querySelector('.lb-var')]); }""")
    ok('pc: carrossel com cartões e tamanhos', any(x[2] for x in r), r[:3])
    # todos os cartões com tamanhos: o preço principal tem de bater com o menor tamanho disponível
    bate = await pg.evaluate("""() => { const num=s=>{const m=String(s).replace(/\\s/g,'').match(/(\\d{1,3}(?:\\.\\d{3})*|\\d+),(\\d{2})/); return m?+(m[1].replace(/\\./g,'')+'.'+m[2]):0};
        return [...document.querySelectorAll('.lbsm .listagem-item')].filter(c=>c.querySelector('.lb-var')).map(c=>{ const el=c.querySelector('.preco-produto .preco-promocional, .preco-produto .preco-venda');
        const ps=[...c.querySelectorAll('.lb-var-linha:not(.is-off) .lb-var-valor b')].map(b=>num(b.textContent)); return [c.getAttribute('data-lb-url'), el?num(el.textContent):0, ps.length?Math.min(...ps):0]; }); }""")
    ruins = [x for x in bate if x[2] and abs(x[1] - x[2]) > 0.005]
    ok('pc: preço do cartão do carrossel = menor tamanho conferido', bate and not ruins, {'n': len(bate), 'diferentes': ruins[:3]})
    ok('pc carrossel: sem erro de JavaScript', not erros, erros)
    await ctx.close()


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(proxy=PROXY)
        for t in ((teste_pc_cartoes, teste_cel_cartoes, teste_carrossel_pc) if '--so-busca' not in sys.argv else ()):
            try: await t(b)
            except Exception as e: ok(t.__name__ + ' (exceção)', False, repr(e)[:300])
        for kw, n in (((PC, 'pc busca'), (CEL, 'cel busca')) if '--so-busca' not in sys.argv else ((CEL, 'cel busca'),)):
            try: await teste_busca(b, kw, n)
            except Exception as e: ok(n + ' (exceção)', False, repr(e)[:300])
        await b.close()
    print('\nRESUMO:', sum(1 for r in RES if r[1]), 'ok de', len(RES))
    json.dump(RES, open('/tmp/teste_validade.json', 'w'), ensure_ascii=False, indent=1)

asyncio.run(main())
