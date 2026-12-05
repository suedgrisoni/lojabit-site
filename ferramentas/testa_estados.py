#!/usr/bin/env python3
"""Testa os ESTADOS dos componentes que o site injeta no tema (menu, cabeçalho, barra do celular) antes de publicar.
Nasceu do bug de 29/11/2026: o item neon "Decants Granado" herdou o sublinhado dourado que o tema dá a todo item do menu
no hover e ficou com uma faixa riscando o "GRANADO". O testa.py compara a página parada; este aqui mexe nela.

Uso:  python3 build.py && python3 ferramentas/testa_estados.py            (arquivos de dist/ deste computador)
      python3 ferramentas/testa_estados.py --no-ar                        (o site como está publicado; rotina diária)
      opções: --rapido (só a home)  --saida PASTA (folha de provas; padrão /tmp/lb-estados)

Para cada aparelho e página, põe o site em cada estado e confere cada COMPONENTE da lista abaixo:
  computador (1440, 1280, 1024, 980 px): repouso, mouse em cima, mouse nos vizinhos, foco pelo teclado, página rolada
  celular e tablet (360, 390, 768, 900 px): repouso, página rolada, menu ☰ aberto, toque segurado, folha "Categorias" aberta
  rodapé (os dois): blocos recolhidos fechados e abertos
Alertas (qualquer um = não publicar):
  A. pseudo-elemento intruso — ::before/::after visível dentro do componente que não está em PERMITIDOS (o bug do Granado)
  B. cor mudou — a cor do texto do componente mudou entre o repouso e o estado (o tema pintou por cima)
  C. coberto — outro elemento por cima do componente (confere pontos dentro da caixa dele)
  D. estouro — a barra do menu do computador não cabe na largura da tela
  E. sumiu — o componente não aparece onde deveria, ou sai da tela
  F. erro de JavaScript na página
  G. link de página sumiu — uma página (/pagina/) que o servidor põe no rodapé não está mais na página (SEO)
A folha de provas (PNG com recortes de todos os estados) fica na pasta de saída para olhar de relance.
Componente novo injetado no tema? Acrescente uma linha em COMPONENTES. Saída 0 = nenhum alerta; 1 = alerta.
"""
import asyncio, os, sys, time, re, json
from playwright.async_api import async_playwright

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = 'https://www.lojabit.com'
PAGS = {'home': '/', 'categoria': '/decants-granado', 'produto': '/perfume-de-nicho-granado-carioca-eau-de-toilette'}
ARQ = re.compile(r'^https://(?:cdn|fastly)\.jsdelivr\.net/gh/suedgrisoni/lojabit-site@[^/]+/dist/(cab\.css|cab\.js|rod\.css|rod\.js)(\?.*)?$')
PROXY = {'server': os.environ['HTTPS_PROXY']} if os.environ.get('HTTPS_PROXY') else None
UA_PC = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36'
UA_CEL = 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1'

# onde: pc | menu (menu ☰ do celular aberto) | cats (folha Categorias aberta) | cel (celular, tela normal)
# texto: seletores (dentro do componente) cuja cor não pode mudar entre estados
COMPONENTES = [
    {'nome': 'neon do menu (computador)', 'sel': '.main-menu-desktop li.lbgn-li', 'onde': 'pc', 'texto': ['.lbgn-neon', '.lbgn-k']},
    {'nome': 'neon do menu ☰ (celular)', 'sel': '.main-menu-mobile li.lbgn-li', 'onde': 'menu', 'texto': ['.lbgn-neon', '.lbgn-k', '.lbgn-sub']},
    {'nome': 'neon da folha Categorias', 'sel': '#lbxCats a.lbgn-tile', 'onde': 'cats', 'texto': ['.lbgn-neon', '.lbgn-k']},
    {'nome': 'neon Skincare Coreano (computador)', 'sel': '.main-menu-desktop li.lbkb-li', 'onde': 'pc', 'texto': ['.lbkb-neon', '.lbkb-k']},
    {'nome': 'neon Skincare Coreano ☰ (celular)', 'sel': '.main-menu-mobile li.lbkb-li', 'onde': 'menu', 'texto': ['.lbkb-neon', '.lbkb-k', '.lbkb-sub']},
    {'nome': 'neon Skincare Coreano na folha Categorias', 'sel': '#lbxCats a.lbkb-tile', 'onde': 'cats', 'texto': ['.lbkb-neon', '.lbkb-k']},
    # rodapé: sel_cobre = parte que precisa estar livre (a barra fixa do celular pode passar por cima da lista aberta, e tudo bem)
    {'nome': 'rodapé: Atendemos a região', 'sel': '#rodape .lbrg', 'onde': 'rodape', 'texto': ['.titulo', '.lbrg-frase', 'li a'],
     'sel_cobre': '#rodape .lbrg > .titulo'},
]
PERMITIDOS = set()  # ex.: {'lbgn-a::after'} se um componente usar um pseudo-elemento de propósito

APARELHOS = [
    ('pc-1440', {'viewport': {'width': 1440, 'height': 900}, 'user_agent': UA_PC}),
    ('pc-1280', {'viewport': {'width': 1280, 'height': 800}, 'user_agent': UA_PC}),
    ('pc-1024', {'viewport': {'width': 1024, 'height': 768}, 'user_agent': UA_PC}),
    ('pc-980', {'viewport': {'width': 980, 'height': 760}, 'user_agent': UA_PC}),
    ('cel-390', {'viewport': {'width': 390, 'height': 844}, 'device_scale_factor': 2, 'is_mobile': True, 'has_touch': True, 'user_agent': UA_CEL}),
    ('cel-360', {'viewport': {'width': 360, 'height': 740}, 'device_scale_factor': 2, 'is_mobile': True, 'has_touch': True, 'user_agent': UA_CEL}),
    ('tablet-768', {'viewport': {'width': 768, 'height': 1024}, 'device_scale_factor': 1, 'is_mobile': True, 'has_touch': True, 'user_agent': UA_CEL}),
    ('tablet-900', {'viewport': {'width': 900, 'height': 1200}, 'device_scale_factor': 1, 'is_mobile': True, 'has_touch': True, 'user_agent': UA_CEL}),
]

LER = r"""([sel, texto, selCobre]) => {
  const raiz = document.querySelector(sel);
  if (!raiz) return {existe: false};
  const r = raiz.getBoundingClientRect(), cs = getComputedStyle(raiz);
  const visivel = r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none';
  const intrusos = [];
  for (const el of [raiz, ...raiz.querySelectorAll('*')]) for (const ps of ['::before', '::after']) {
    const p = getComputedStyle(el, ps);
    if (!p.content || p.content === 'none' || p.display === 'none' || p.visibility === 'hidden' || +p.opacity === 0) continue;
    const w = parseFloat(p.width) || 0, h = parseFloat(p.height) || 0, txt = p.content.replace(/^"|"$/g, '');
    if (w * h === 0 && !txt && p.borderStyle === 'none' && p.boxShadow === 'none') continue;
    const chave = ((el.classList && el.classList[0]) || el.tagName.toLowerCase()) + ps;
    intrusos.push(chave + ' (' + p.backgroundColor + ', ' + Math.round(w) + 'x' + Math.round(h) + ', transform ' + p.transform + ')');
  }
  const cores = {};
  for (const t of texto) { const e = raiz.querySelector(t) || (raiz.matches(t) ? raiz : null); if (e) cores[t] = getComputedStyle(e).color; }
  const alvo = (selCobre && document.querySelector(selCobre)) || raiz, rc = alvo.getBoundingClientRect();
  const pts = [[rc.left + 6, rc.top + 6], [rc.right - 6, rc.top + 6], [rc.left + rc.width / 2, rc.top + rc.height / 2], [rc.left + 6, rc.bottom - 6], [rc.right - 6, rc.bottom - 6]];
  const cobre = [];
  for (const [x, y] of pts) {
    if (x < 0 || y < 0 || x >= innerWidth || y >= innerHeight) continue;
    const e = document.elementFromPoint(x, y);
    if (e && !raiz.contains(e) && e !== raiz) cobre.push((e.id ? '#' + e.id : '') + ((e.className && e.className.toString()) || e.tagName).slice(0, 50));
  }
  const ul = document.querySelector('.main-menu-desktop ul.nivel-um');
  const menuVis = ul && ul.getBoundingClientRect().width > 0;
  return {existe: true, visivel, caixa: [r.left, r.top, r.width, r.height].map(Math.round), intrusos, cores, cobre: [...new Set(cobre)],
          estouro: menuVis ? Math.max(0, ul.scrollWidth - ul.clientWidth) : 0, larg: innerWidth, alt: innerHeight};
}"""


class Teste:
    def __init__(self, saida):
        self.alertas = []; self.recortes = []; self.saida = saida; os.makedirs(saida, exist_ok=True)

    def alerta(self, onde, msg):
        self.alertas.append(f'{onde}: {msg}')

    async def foto(self, pg, nome, caixa, margem=60):
        x, y, w, h = caixa; vw, vh = pg.viewport_size['width'], pg.viewport_size['height']
        x0, y0 = max(0, x - margem * 3), max(0, y - margem); x1, y1 = min(vw, x + w + margem * 3), min(vh, y + h + margem)
        if x1 - x0 < 10 or y1 - y0 < 10: return
        arq = os.path.join(self.saida, re.sub(r'[^\w.-]+', '_', nome) + '.png')
        await pg.screenshot(path=arq, clip={'x': x0, 'y': y0, 'width': x1 - x0, 'height': y1 - y0})
        self.recortes.append((nome, arq))

    async def confere(self, pg, onde, comp, estado, base=None):
        d = await pg.evaluate(LER, [comp['sel'], comp['texto'], comp.get('sel_cobre')])
        tag = f'{onde} · {comp["nome"]} · {estado}'
        if not d['existe'] or not d['visivel']:
            self.alerta(tag, 'E. sumiu (componente não aparece)'); return d
        x, y, w, h = d['caixa']
        if x < 0 or x + w > d['larg'] + 1: self.alerta(tag, f'E. sai da tela na horizontal (caixa {d["caixa"]}, tela {d["larg"]})')
        for i in d['intrusos']:
            if i.split(' ')[0] not in PERMITIDOS: self.alerta(tag, 'A. pseudo-elemento intruso: ' + i)
        if base:
            for k, c in d['cores'].items():
                if base['cores'].get(k) and base['cores'][k] != c: self.alerta(tag, f'B. cor de {k} mudou: {base["cores"][k]} -> {c}')
        if d['cobre']: self.alerta(tag, 'C. coberto por: ' + ', '.join(d['cobre']))
        if d['estouro'] > 0: self.alerta(tag, f'D. menu do computador estoura a tela em {d["estouro"]} px')
        await self.foto(pg, tag, d['caixa'])
        return d


async def abre(b, opts, path, local, erros):
    ctx = await b.new_context(**opts); pg = await ctx.new_page()
    pg.on('pageerror', lambda e: erros.append(str(e)[:160]) if 'ServiceWorker' not in str(e) else None)
    if local:
        async def rota(route):
            m = ARQ.match(route.request.url)
            if not m: return await route.continue_()
            corpo = open(os.path.join(RAIZ, 'dist', m.group(1)), 'rb').read()
            ct = 'text/css; charset=utf-8' if m.group(1).endswith('.css') else 'application/javascript; charset=utf-8'
            await route.fulfill(status=200, body=corpo, headers={'content-type': ct, 'access-control-allow-origin': '*'})
        await pg.route('**/*', rota)
    await pg.goto(f'{B}{path}?nc={int(time.time() * 1000)}', wait_until='load', timeout=150000)
    await pg.wait_for_timeout(6000)
    return ctx, pg


SEO_RODAPE = r"""async () => {
  const t = await (await fetch(location.href, {credentials: 'include'})).text();
  const d = new DOMParser().parseFromString(t, 'text/html');
  const srv = [...d.querySelectorAll('#rodape a[href*="/pagina/"]')].map(a => a.getAttribute('href'));
  const dom = new Set([...document.querySelectorAll('#rodape a[href*="/pagina/"]')].map(a => a.getAttribute('href')));
  return {servidor: srv.length, faltando: srv.filter(h => !dom.has(h))};
}"""


async def rodape(t, pg, onde):
    """Componentes do rodapé: fechado e aberto (clique no título) e o teste de SEO: toda página (/pagina/) que o servidor
    põe no rodapé continua como link na página depois dos códigos (G. link de página sumiu)."""
    for comp in [c for c in COMPONENTES if c['onde'] == 'rodape']:
        await pg.evaluate('(s) => { const e = document.querySelector(s); e && e.scrollIntoView({block: "center"}); }', comp['sel'])
        await pg.wait_for_timeout(700)
        base = await t.confere(pg, onde, comp, 'fechado')
        if not base.get('visivel'): continue
        tit = await pg.query_selector(comp['sel'] + ' > .titulo')
        if tit:
            await tit.click(); await pg.wait_for_timeout(700)
            d = await t.confere(pg, onde, comp, 'aberto', base)
            aberto = await pg.evaluate('(s) => { const u = document.querySelector(s + " ul"); return !!u && u.getBoundingClientRect().height > 0; }', comp['sel'])
            if not aberto: t.alerta(f'{onde} · {comp["nome"]}', 'E. clicou no título e a lista não abriu')
            await tit.click(); await pg.wait_for_timeout(500)
    seo = await pg.evaluate(SEO_RODAPE)
    if seo['faltando']: t.alerta(f'{onde} · rodapé', f'G. link de página sumiu do rodapé (SEO): {", ".join(seo["faltando"][:4])}')


async def pc(t, pg, onde):
    for comp in [c for c in COMPONENTES if c['onde'] == 'pc']:
        base = await t.confere(pg, onde, comp, 'repouso')
        if not base.get('visivel'): continue
        x, y, w, h = base['caixa']
        await pg.mouse.move(x + w / 2, y + h / 2); await pg.wait_for_timeout(700)
        await t.confere(pg, onde, comp, 'mouse em cima', base)
        for lado in ('previousElementSibling', 'nextElementSibling'):
            v = await pg.evaluate(f'''(s) => {{ const e = document.querySelector(s); const n = e && e.{lado}; const a = n && n.querySelector(':scope>a');
                if (!a) return null; const r = a.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2, a.textContent.trim().slice(0, 20)]; }}''', comp['sel'])
            if v:
                await pg.mouse.move(v[0], v[1]); await pg.wait_for_timeout(900)
                await t.confere(pg, onde, comp, f'mouse no vizinho ({v[2]})', base)
        await pg.mouse.move(5, base['alt'] - 5)
        await pg.keyboard.press('Tab')
        await pg.evaluate('(s) => { const a = document.querySelector(s + " a") || document.querySelector(s); a && a.focus(); }', comp['sel'])
        await pg.wait_for_timeout(300)
        await t.confere(pg, onde, comp, 'foco pelo teclado', base)
        await pg.evaluate('() => document.activeElement && document.activeElement.blur()')
        await pg.evaluate('() => window.scrollTo(0, 1400)'); await pg.wait_for_timeout(1200)
        await t.confere(pg, onde, comp, 'página rolada', base)
        await pg.evaluate('() => window.scrollTo(0, 0)'); await pg.wait_for_timeout(600)
    await rodape(t, pg, onde)


async def cel(t, pg, onde):
    pronto = await pg.evaluate('''() => { const b = document.querySelector('button.menu-mobile'); if (!b) return false;
        const r = b.getBoundingClientRect(); return r.width > 0 && !!b.offsetParent; }''')
    if not pronto:
        t.alerta(onde, 'E. botão do menu ☰ não apareceu'); return
    await pg.evaluate('() => window.scrollTo(0, 1500)'); await pg.wait_for_timeout(1000)
    await t.foto(pg, f'{onde} · cabeçalho rolado', [0, 0, pg.viewport_size['width'], 120], 0)
    await pg.evaluate('() => window.scrollTo(0, 0)'); await pg.wait_for_timeout(600)
    await pg.click('button.menu-mobile'); await pg.wait_for_timeout(1500)
    for comp in [c for c in COMPONENTES if c['onde'] == 'menu']:
        await pg.evaluate('(s) => { const e = document.querySelector(s); e && e.scrollIntoView({block: "center"}); }', comp['sel']); await pg.wait_for_timeout(500)
        base = await t.confere(pg, onde, comp, 'menu aberto')
        if base.get('visivel'):
            x, y, w, h = base['caixa']
            await pg.mouse.move(x + w / 2, y + h / 2); await pg.mouse.down(); await pg.wait_for_timeout(250)
            await t.confere(pg, onde, comp, 'toque segurado', base)
            await pg.mouse.move(2, 2); await pg.mouse.up()
    await pg.goto(pg.url, wait_until='load', timeout=150000); await pg.wait_for_timeout(5000)  # página limpa (menu ☰ fechado)
    await rodape(t, pg, onde)
    await pg.evaluate('() => window.scrollTo(0, 0)'); await pg.wait_for_timeout(600)
    cats = [c for c in COMPONENTES if c['onde'] == 'cats']
    if cats:
        bt = await pg.query_selector('#lbxBar [data-k="cats"]')
        if not bt:
            t.alerta(onde, 'E. botão Categorias da barra de baixo não apareceu'); return
        await bt.click(); await pg.wait_for_timeout(1500)
        for comp in cats:
            await pg.evaluate('(s) => { const e = document.querySelector(s); e && e.scrollIntoView({block: "center"}); }', comp['sel']); await pg.wait_for_timeout(500)
            base = await t.confere(pg, onde, comp, 'folha aberta')
            if base.get('visivel'):
                x, y, w, h = base['caixa']
                await pg.mouse.move(x + w / 2, y + h / 2); await pg.mouse.down(); await pg.wait_for_timeout(250)
                await t.confere(pg, onde, comp, 'toque segurado', base)
                await pg.mouse.move(2, 2); await pg.mouse.up()


def folha(t, arq):
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return None
    if not t.recortes: return None
    ims = []
    for nome, a in t.recortes:
        im = Image.open(a).convert('RGB')
        if im.width > 900: im = im.resize((900, int(im.height * 900 / im.width)))
        ims.append((nome, im))
    W = 920; H = sum(im.height + 26 for _, im in ims) + 10
    out = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(out); y = 5
    for nome, im in ims:
        d.text((10, y), nome, fill=(120, 0, 90)); y += 16
        out.paste(im, (10, y)); y += im.height + 10
    out.save(arq); return arq


async def main():
    no_ar = '--no-ar' in sys.argv; rapido = '--rapido' in sys.argv
    saida = sys.argv[sys.argv.index('--saida') + 1] if '--saida' in sys.argv else '/tmp/lb-estados'
    t = Teste(saida)
    pags = ['home'] if rapido else list(PAGS)
    async with async_playwright() as p:
        b = await p.chromium.launch(proxy=PROXY)
        for nome, opts in APARELHOS:
            for pag in pags:
                erros = []
                onde = f'{nome} {pag}'
                try:
                    ctx, pg = await abre(b, opts, PAGS[pag], not no_ar, erros)
                    if nome.startswith('pc'): await pc(t, pg, onde)
                    else: await cel(t, pg, onde)
                    await ctx.close()
                except Exception as e:
                    t.alerta(onde, f'o teste não conseguiu rodar: {str(e)[:140]}')
                for e in sorted(set(erros)): t.alerta(onde, 'F. erro de JavaScript: ' + e)
                print(f'{onde:22} {"OK" if not any(a.startswith(onde) for a in t.alertas) else "ALERTA"}', flush=True)
        await b.close()
    fl = folha(t, os.path.join(saida, 'folha-de-provas.png'))
    print(f'\n{len(t.recortes)} estados fotografados; folha de provas: {fl or "(sem PIL)"}')
    if t.alertas:
        print(f'{len(t.alertas)} alerta(s) — NÃO publicar antes de resolver:')
        for a in t.alertas: print('  - ' + a)
        sys.exit(1)
    print('Nenhum alerta.')

asyncio.run(main())
