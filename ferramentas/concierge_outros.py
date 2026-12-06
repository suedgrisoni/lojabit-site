#!/usr/bin/env python3
"""Concierge: cremes, body splash, skincare coreano e relógios (06/12/2026).

Pedido do Nevander: o concierge também indica cremes e body splash, o skincare (Medicube) e os relógios, com o que a loja
escreveu de cada um. Este script lê só informação pública do site e grava concierge/outros.json, que o concierge do site
(v2/concierge.src.js) baixa quando o cliente escolhe um desses assuntos.

- Cremes, body splash e skincare: lê a página de cada produto à venda (lista do sitemap), com o título da descrição, as
  notas da fragrância, os ativos, os benefícios, "para quem", a ficha técnica e os links para os perfumes da mesma
  fragrância que a própria descrição já cita ("monte o conjunto").
- Relógios: vêm de carrossel/relogios.json (já montado pela tarefa dos carrosséis).
- Guarda as páginas lidas em concierge/.outros_cache.json (relê cada uma a cada 3 dias, ou quando o preço muda no feed).

Uso: python3 ferramentas/concierge_outros.py        (o concierge.py atualizar chama sozinho no fim)
"""
import html, json, os, re, subprocess, sys, time

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = os.path.join(RAIZ, 'concierge')
LOJA = 'https://www.lojabit.com'
TIPOS = [(r'^Creme (Facial|Coreano)|^T[ôo]nico|^M[áa]scara Facial|^S[ée]rum|^Ess[êe]ncia', 'pele'),
         (r'^Body Splash|^Body Mist', 'body'),
         (r'^Creme (Hidratante|Corporal)|^Lo[çc][ãa]o', 'creme')]
PROIBIDO = re.compile(r'r[ée]plica|contratipo|clone|c[óo]pia|imita[çc][ãa]o|dupe|inspirad[oa]', re.I)


def baixa(url):
    r = subprocess.run(['curl', '-sS', '-L', '-m', '40', '-A', 'Mozilla/5.0 (LOJABIT concierge)', url], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ''


def texto(h):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h or ''))).strip()


def secao(desc, titulo):
    m = re.search(r'<h3>\s*' + titulo + r'[^<]*</h3>(.*?)(?=<h3>|$)', desc, re.S | re.I)
    return m.group(1) if m else ''


def itens(bloco):
    out = {}
    for k, v in re.findall(r'<li>\s*<strong>(.*?)</strong>(.*?)</li>', bloco or '', re.S):
        out[texto(k).rstrip(':').strip()] = texto(v)
    return out


def tipo_de(nome):
    for rx, t in TIPOS:
        if re.search(rx, nome, re.I):
            return t
    return ''


def C(x):
    import unicodedata
    return re.sub(r'\s+', ' ', ''.join(c for c in unicodedata.normalize('NFD', (x or '').lower()) if unicodedata.category(c) != 'Mn')).strip()


def ler(url, base_por_nome):
    h = baixa(LOJA + url)
    if not h:
        return None
    pid = (re.findall(r'/conta/favorito/(\d+)/adicionar', h) or [''])[0]
    nome = texto((re.search(r'<h1 class="nome-produto[^"]*"[^>]*>(.*?)</h1>', h, re.S) or [None, ''])[1])
    if not pid or not nome:
        return None
    disp = not re.search(r'name="twitter:data2" content="Indispon', h)
    pr = re.search(r'<div class="acoes-produto[^"]*"\s+data-produto-id="\d+"\s+data-variacao-id="">.*?data-sell-price="([\d.]+)"', h, re.S)
    pr = pr or re.search(r'data-sell-price="([\d.]+)"', h)
    img = re.search(r'id="imagemProduto"[^>]+src="https://cdn\.awsli\.com\.br/[^/]+(/[^"]+)"', h) or re.search(r'property="og:image" content="https://cdn\.awsli\.com\.br/[^/]+(/[^"]+)"', h)
    m = re.search(r'id="descricao"[^>]*>(.*?)</div>\s*</div>\s*</div>', h, re.S)
    desc = m.group(1) if m else ''
    h2 = texto((re.search(r'<h2[^>]*>(.*?)</h2>', desc, re.S) or [None, ''])[1])
    sub = h2.split(':', 1)[1].strip() if ':' in h2 else ''
    ficha = itens(secao(desc, 'Ficha t[ée]cnica'))
    notas = itens(secao(desc, 'Notas da fragr[âa]ncia'))
    ben = [k for k in itens(secao(desc, 'Benef[íi]cios'))]
    ing = [k for k in itens(secao(desc, 'Ingredientes principais'))]
    para = texto(secao(desc, 'Para quem [ée] indicado'))[:300]
    uso = texto(secao(desc, 'Como usar'))
    uso = re.split(r'(?<=[.!?])\s', uso)[0][:220] if uso else ''
    # perfumes da mesma fragrância que a própria descrição cita (links para páginas de perfume à venda)
    perf = []                                  # perfume da mesma fragrância citado na frase do "conjunto" (nunca o das comparações)
    for f in re.split(r'</p>|</li>', desc):
        t = texto(f)
        if not re.search(r'conjunto|mesma fragr[âa]ncia|mesmo cheiro', t, re.I):
            continue
        for nm, mk in re.findall(r"perfume ([A-ZÁ-Ú0-9][^,.;:()]{1,40}?),? d[aoe] ([A-ZÁ-Ú][\w'’&. -]{1,30}?)(?=[,.;)]| e |$)", t):
            i = base_por_nome.get((C(nm), C(mk))) or base_por_nome.get((C(nm), ''))
            if i and i not in perf:
                perf.append(i)
    marca = re.sub(r'\s*[(,].*', '', ficha.get('Marca', '')).strip()
    if not perf and tipo_de(nome) in ('creme', 'body'):   # o nome já diz a fragrância: "Body Splash Lattafa Yara Tous 250ml"
        seg = re.sub(r'^(Creme (Hidratante|Corporal)|Body Splash|Body Mist|Lo[çc][ãa]o( Hidratante)?)\s+', '', nome, flags=re.I)
        if marca and C(seg).startswith(C(marca) + ' '):
            seg = seg[len(marca):].strip()
        seg = re.sub(r'\s+(Perfumad[oa]|Shimmer)?\s*\d+\s?(ml|g)\b.*$', '', seg, flags=re.I).strip()
        i = base_por_nome.get((C(seg), C(marca))) or base_por_nome.get((C(seg), ''))
        if i:
            perf.append(i)
    r = {'i': pid, 't': tipo_de(nome), 'n': nome, 'm': marca, 'u': url, 'p': float(pr.group(1)) if pr else 0, 'disp': 1 if disp else 0,
         'f': img.group(1) if img else '', 'sub': '' if PROIBIDO.search(sub) else sub[:140],
         'fr': '' if PROIBIDO.search(ficha.get('Fragrância', '')) else ficha.get('Fragrância', '')[:160],
         'quem': '' if PROIBIDO.search(ficha.get('Para quem', '')) else ficha.get('Para quem', '')[:160],
         'nt': [v for k, v in notas.items() if re.search(r'notas?', k, re.I)][:3],
         'at': ficha.get('Ativos', '')[:200], 'pele': ficha.get('Tipo de pele', '')[:80], 'ben': ben[:5], 'ing': ing[:5],
         'para': '' if PROIBIDO.search(para) else para, 'uso': '' if PROIBIDO.search(uso) else uso, 'perf': perf[:2]}
    return {k: v for k, v in r.items() if v not in ('', [], None)}


def relogios():
    try:
        rr = json.load(open(os.path.join(RAIZ, 'carrossel', 'relogios.json'), encoding='utf-8'))
    except Exception:
        return []
    out = []
    for r in rr.get('r', []):
        if not r.get('disp'):
            continue
        g = 'F' if re.search(r'Feminino', r['n']) else 'U' if re.search(r'Unissex', r['n']) else 'M'
        out.append({'i': str(r['id']), 't': 'relogio', 'n': r['n'], 'm': r.get('mk', ''), 'u': r['u'], 'p': r['p'], 'f': re.sub(r'^https://cdn\.awsli\.com\.br/[^/]+', '', r.get('f', '')),
                    'g': g, 'mov': r.get('tipo', ''), 'diam': r.get('diam'), 'agua': r.get('agua'), 'vidro': r.get('vidro', ''), 'pul': r.get('pul', ''),
                    'ct': r.get('ct', ''), 'oi': r.get('oi', ''), 'oc': r.get('oc', ''), 'orig': r.get('orig', '')})
    return out


def main():
    base = json.load(open(os.path.join(SAIDA, 'base.json'), encoding='utf-8'))
    por_nome = {}
    for p in base['itens']:                    # (nome, marca) e só o nome quando ele é único na loja
        por_nome[(C(p['n']), C(p['m']))] = p['i']
        por_nome[(C(p['n']), '')] = p['i'] if (C(p['n']), '') not in por_nome else None
    sm = baixa(LOJA + '/sitemap/product-1.xml')
    urls = [u for u in re.findall(r'<loc>https://www\.lojabit\.com(/[^<]+)</loc>', sm) if re.match(r'/(creme|body-splash|tonico|mascara|serum|locao)', u)]
    if len(sm) < 2000:
        sys.exit('sitemap não respondeu — nada foi gravado')
    cache_arq = os.path.join(SAIDA, '.outros_cache.json')
    try:
        cache = json.load(open(cache_arq, encoding='utf-8'))
    except Exception:
        cache = {}
    agora, itens_, lidos = time.time(), [], 0
    for u in urls:
        c = cache.get(u)
        if not c or agora - c.get('_t', 0) > 3 * 86400:
            r = ler(u, por_nome)
            time.sleep(1.0)
            lidos += 1
            if r is None:
                continue
            r['_t'] = agora
            cache[u] = c = r
        if c.get('disp') and c.get('t') and c.get('p'):
            itens_.append({k: v for k, v in c.items() if k != '_t'})
    for u in list(cache):
        if u not in urls:
            del cache[u]
    try:                                       # dossiê da marca e "Você sabia?" do item (ferramentas/perfumes_dossie_*.json)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import perfumes_dossie as PD
        PD.OUTROS.update({x['i']: x for x in itens_})
        for x in itens_:
            t = PD.textos(x['i'])
            if t.get('vs'):
                x['vs'] = t['vs'][:2]
            CA = PD.CASAS.get(x.get('m', ''))
            if CA and CA.get('intro'):
                x['casa'] = re.split(r'(?<=[.!?])\s', CA['intro'])[0]
    except Exception as e:
        print('aviso: sem dossiê nos outros (%s)' % e)
    rel = relogios()
    json.dump(cache, open(cache_arq, 'w', encoding='utf-8'), ensure_ascii=False)
    out = {'v': 1, 'gerado': time.strftime('%Y-%m-%d %H:%M'), 'itens': itens_ + rel}
    tmp = os.path.join(SAIDA, 'outros.json.tmp')
    json.dump(out, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    os.replace(tmp, os.path.join(SAIDA, 'outros.json'))
    cont = {}
    for x in out['itens']:
        cont[x['t']] = cont.get(x['t'], 0) + 1
    print('outros.json: %s · páginas lidas agora %d · com perfume da mesma fragrância %d' % (
        ', '.join('%s %d' % kv for kv in sorted(cont.items())), lidos, sum(1 for x in itens_ if x.get('perf'))))


if __name__ == '__main__':
    main()
