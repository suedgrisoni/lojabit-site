#!/usr/bin/env python3
"""Dossiê robusto dos perfumes (06/12/2026, pedido do Nevander: "uma versão mais robusta cheia de informações e curiosidades
sobre cada perfume, o perfumista e a casa", na página do perfume e no concierge, para os novos e completando os antigos).

Monta 4 seções na descrição de cada perfume, logo antes de "Perguntas frequentes":
  1. "A história do <perfume>"      2 parágrafos: lançamento, ideia, contexto, o que ele tem de especial
  2. "Quem criou o <perfume>"       o perfumista: quem é, formação, estilo e as criações mais conhecidas (só com perfumista conhecido)
  3. "A <casa> em N momentos"       linha do tempo da marca (7 momentos em rodízio entre os perfumes da casa);
                                    casa sem datas suficientes: "Conheça a <casa>" (um parágrafo)
  4. "Você sabia?"                  curiosidades do perfume + 1 do perfumista + 1 da casa (rodízio, para as páginas não ficarem iguais)
A partir de 3 arquivos (só fatos com fonte, escritos em português e em tom positivo; guia: ferramentas/perfumes_dossie.md):
  ferramentas/perfumes_dossie_casas.json        {"Marca": {intro, linha: [[ano, fato]], vs: [[título, texto]], fontes}}
  ferramentas/perfumes_dossie_perfumistas.json  {"Nome": {quem, obras: [texto], vs: [[título, texto]], fontes}}
  ferramentas/perfumes_dossie_perfumes.json     {"produtos": {"ID": {hist: [p1, p2], vs: [[título, texto]], perf: [nomes], casa, art, fontes, data}}}
O concierge (ferramentas/concierge.py) lê os mesmos arquivos: a ficha de cada perfume ganha a história e as curiosidades.

Uso:
  python3 ferramentas/perfumes_dossie.py --mostrar ID          mostra as seções (não grava)
  python3 ferramentas/perfumes_dossie.py --gravar ID [ID...]   grava pela API (token em ~/.lb/li_token), guardando a descrição antiga
  python3 ferramentas/perfumes_dossie.py --fila N              os próximos N perfumes à venda sem dossiê (novos primeiro) + casas e
                                                               perfumistas que faltam
  python3 ferramentas/perfumes_dossie.py --sem-historia N      páginas refeitas sem história própria ("so_casa"): os N mais vistos no
                                                               Google primeiro. Pesquise, escreva hist/vs/fontes no
                                                               perfumes_dossie_perfumes.json, apague o "so_casa" e rode --gravar ID
  python3 ferramentas/perfumes_dossie.py --conferir            confere os 3 arquivos (campos, tamanhos, palavras proibidas)
  python3 ferramentas/perfumes_dossie.py --fila-outros N       cremes, body splash e skincare sem dossiê (seções da marca e
                                                               "Você sabia?"; o item entra em perfumes_dossie_perfumes.json só com vs)
Rodar de novo é seguro: as seções antigas são trocadas pelas novas (nada se repete).
"""
import html, json, os, re, sys, time

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
E = lambda s: html.escape(str(s), quote=False)
PROIBIDO = re.compile(r'\b(r[ée]plicas?|contratipos?|clones?|c[óo]pias?|imita[çc][ãa]o|inspirad[oa]s?\s+(?:em|no|na)|dupes?|barat[oa]s?|pre[çc]o)\b', re.I)
TITULOS = r'(?:A história d[oa] |Quem criou [oa] |Conheça a |Você sabia\?|A [^<]{1,40} em \d+ momentos)'


def carrega(nome, padrao):
    c = os.path.join(AQUI, nome)
    return json.load(open(c, encoding='utf-8')) if os.path.exists(c) else padrao


CASAS = carrega('perfumes_dossie_casas.json', {})
PERFUMISTAS = carrega('perfumes_dossie_perfumistas.json', {})
PERFUMES = carrega('perfumes_dossie_perfumes.json', {'produtos': {}})
BASE = {p['i']: p for p in carrega(os.path.join('..', 'concierge', 'base.json'), {'itens': []})['itens']}
# cremes, body splash e skincare (concierge/outros.json): mesmo dossiê da marca e "Você sabia?" do item (06/12/2026)
OUTROS = {x['i']: x for x in carrega(os.path.join('..', 'concierge', 'outros.json'), {'itens': []})['itens'] if x.get('t') in ('creme', 'body', 'pele')}


def _lista(itens):
    return itens[0] if len(itens) == 1 else ', '.join(itens[:-1]) + ' e ' + itens[-1]


def _rodizio(lst, n, chave):
    """n itens de lst começando num ponto que depende do perfume (o 1º item fica sempre, quando é a fundação)."""
    if len(lst) <= n:
        return list(lst)
    resto = lst[1:]
    i = chave % len(resto)
    pega = (resto[i:] + resto[:i])[:n - 1]
    return [lst[0]] + sorted(pega, key=lambda x: lst.index(x))


def dados(pid):
    """Tudo o que o dossiê tem para o perfume: {curto, art, hist, perf: [(nome, dados)], casa: (nome, dados), vs}."""
    pid = str(pid)
    d = PERFUMES['produtos'].get(pid)
    if not d or not (d.get('hist') or d.get('so_casa') or (pid in OUTROS and d.get('vs'))):   # so_casa = página refeita (26/12/2026) que ainda espera a história própria
        return None
    p = BASE.get(pid) or OUTROS.get(pid) or {}
    casa = d.get('casa') or p.get('m') or ''
    perf = [(n, PERFUMISTAS[n]) for n in d.get('perf', []) if n in PERFUMISTAS]
    chave = int(re.sub(r'\D', '', pid) or 0)
    vs = list(d.get('vs', []))
    for n, x in perf[:1]:
        if x.get('vs'):
            vs.append(x['vs'][chave % len(x['vs'])])
    C = CASAS.get(casa)
    if C and C.get('vs'):
        vs.append(C['vs'][chave % len(C['vs'])])
    vistos, uniq = set(), []
    for t, x in vs:
        if t not in vistos:
            vistos.add(t); uniq.append([t, x])
    return {'curto': d.get('curto') or p.get('n') or '', 'art': d.get('art', 'o'), 'hist': d.get('hist', []), 'perf': perf,
            'casa': (casa, C) if C else None, 'vs': uniq[:6], 'chave': chave}


def secoes(pid):
    """{título: html} das seções do dossiê, na ordem em que entram na página."""
    D = dados(pid)
    if not D:
        return None
    de = 'da' if D['art'] == 'a' else 'do'
    S = {}
    if D['hist']:
        S['A história %s %s' % (de, D['curto'])] = '\r\n'.join('<p>%s</p>' % E(t) for t in D['hist'])
    if D['perf']:
        partes = []
        for n, x in D['perf']:
            partes.append('<p>%s</p>' % E(x['quem']))
            ob = [o for o in x.get('obras') or [] if not re.match(re.escape(D['curto']) + r'(?:,| \()', o)]   # o próprio perfume não é "outra criação"
            if ob:
                partes.append('<p>Outras criações de %s: %s.</p>' % (E(n), E(_lista(ob[:5]))))
        quem = 'Quem criou a %s' if D['art'] == 'a' else 'Quem criou o %s'
        S[quem % D['curto']] = '\r\n'.join(partes)
    if D['casa']:
        nome, C = D['casa']
        linha = C.get('linha') or []
        if len(linha) >= 4:
            L = _rodizio(linha, 7, D['chave'])
            S['A %s em %d momentos' % (nome, len(L))] = ('<p>%s</p>\r\n<ol>%s\r\n</ol>' % (
                E(C['intro']), ''.join('\r\n<li><strong>%s:</strong> %s</li>' % (E(str(a)), E(t)) for a, t in L)))
        else:
            S['Conheça a %s' % nome] = '<p>%s</p>' % E(C['intro'])
    if D['vs']:
        S['Você sabia?'] = '<ul>%s\r\n</ul>' % ''.join('\r\n<li><strong>%s.</strong> %s</li>' % (E(a.rstrip('.')), E(t)) for a, t in D['vs'])
    return S


def tira(d):
    """Tira da descrição as seções do dossiê que já estavam lá (até o próximo título)."""
    return re.sub(r'\s*<h3>' + TITULOS + r'[^<]*</h3>[\s\S]*?(?=<h[234][ >]|$)', '\r\n', d)


def aplica(d, S):
    d = tira(d or '')
    bloco = '\r\n'.join('<h3>%s</h3>\r\n%s' % (E(t), h) for t, h in S.items())
    for marca in ('<h3>Perguntas frequentes</h3>', '<h3>Por que comprar na @LOJABIT</h3>'):
        i = d.find(marca)
        if i >= 0:
            return d[:i].rstrip() + '\r\n' + bloco + '\r\n' + d[i:]
    return d.rstrip() + '\r\n' + bloco


def textos(pid):
    """Para o concierge: {hist, cri, casa, vs} em texto corrido."""
    D = dados(pid)
    if not D:
        return {}
    out = {}
    if D['hist']:
        out['hist'] = ' '.join(D['hist'])
    if D['perf']:
        out['cri'] = ' '.join(x['quem'] + (' Outras criações: ' + _lista(x['obras'][:5]) + '.' if x.get('obras') else '') for n, x in D['perf'])
    if D['casa']:
        nome, C = D['casa']
        out['casa'] = C['intro'] + ((' ' + ' '.join('%s: %s' % (a, t) for a, t in (C.get('linha') or [])[:9])) if C.get('linha') else '')
    if D['vs']:
        out['vs'] = ['%s. %s' % (a.rstrip('.'), t) for a, t in D['vs']]
    return out


def grava(req, pid, bk='/tmp/perfumes_dossie_antigas'):
    S = secoes(pid)
    if not S:
        return 'sem dossiê no JSON'
    c, t = req('GET', f'/produto/{pid}')
    if c != 200:
        return 'erro leitura %s' % c
    p = json.loads(t); d = p.get('descricao_completa') or ''
    padrao = 'Pirâmide olfativa' in d or (pid in OUTROS and re.search(r'<h3>(Notas da fragr[âa]ncia|Ingredientes principais|Ficha t[ée]cnica)', d))
    if not padrao or '<h3>Perguntas frequentes</h3>' not in d:
        return 'descrição fora do padrão (sem Pirâmide olfativa/Ficha técnica ou Perguntas frequentes): não mexi'
    nd = aplica(d, S)
    if nd == d:
        return 'já estava igual'
    os.makedirs(bk, exist_ok=True)
    open(os.path.join(bk, f'{pid}_{int(time.time())}.html'), 'w', newline='').write(d)
    c, t = req('PUT', f'/produto/{pid}', {'descricao_completa': nd})
    c2, t2 = req('GET', f'/produto/{pid}'); q = json.loads(t2)
    mexeu = [k for k in ('nome', 'ativo', 'url', 'seo_title', 'seo_description', 'categorias', 'marca', 'sku') if q.get(k) != p.get(k)]
    return ('ok' if q.get('descricao_completa') == nd else 'ERRO %s' % c) + (' | MEXEU EM ' + ','.join(mexeu) if mexeu else '')


def conferir():
    erros = []
    for n, C in CASAS.items():
        if not C.get('intro'):
            erros.append('casa %s sem intro' % n)
        for a, t in C.get('linha', []):
            if not re.match(r'^\d{4}$|^anos \d{4}$|^década de \d{4}$', str(a)):
                erros.append('casa %s: ano estranho %r' % (n, a))
        if not C.get('fontes'):
            erros.append('casa %s sem fontes' % n)
    for n, x in PERFUMISTAS.items():
        if not x.get('quem') or not x.get('fontes'):
            erros.append('perfumista %s sem quem/fontes' % n)
    for pid, d in PERFUMES['produtos'].items():
        if (d.get('pular') or d.get('so_casa')) and not d.get('hist'):
            continue
        if not (d.get('hist') or pid in OUTROS) or not d.get('vs') or not d.get('fontes'):
            erros.append('perfume %s sem hist/vs/fontes' % pid)
        for nm in d.get('perf', []):
            if nm not in PERFUMISTAS:
                erros.append('perfume %s: perfumista %s sem ficha' % (pid, nm))
        casa = d.get('casa') or (BASE.get(pid) or OUTROS.get(pid) or {}).get('m')
        if casa not in CASAS:
            erros.append('perfume %s: casa %s sem ficha' % (pid, casa))
        txt = json.dumps(d, ensure_ascii=False)
        if PROIBIDO.search(txt):
            erros.append('perfume %s: palavra proibida (%s)' % (pid, PROIBIDO.search(txt).group(0)))
        if any(len(p) > 700 for p in d.get('hist', [])):
            erros.append('perfume %s: parágrafo da história com mais de 700 caracteres' % pid)
    for nome, dd in (('casas', CASAS), ('perfumistas', PERFUMISTAS)):
        m = PROIBIDO.search(json.dumps(dd, ensure_ascii=False))
        if m:
            erros.append('%s: palavra proibida (%s)' % (nome, m.group(0)))
    return erros


def fila(n, hoje=None):
    """Próximos perfumes à venda sem dossiê: os mais novos no site primeiro (id maior = cadastro mais recente).
    Quem ficou sem fonte confiável ({"pular": "AAAA-MM-DD"}) volta para a fila depois de 60 dias."""
    import datetime
    hoje = hoje or datetime.date.today()
    def pode(i):
        d = PERFUMES['produtos'].get(i)
        if not d:
            return True
        if d.get('hist'):
            return False
        try:
            return (hoje - datetime.date.fromisoformat(d.get('pular', '2000-01-01'))).days >= 60
        except Exception:
            return True
    falta = sorted((p for i, p in BASE.items() if pode(i)), key=lambda p: -int(p['i']))
    return falta[:n]


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == '--mostrar':
        S = secoes(a[1])
        if not S:
            sys.exit('sem dossiê para %s' % a[1])
        for t, h in S.items():
            print('=====', t); print(h)
    elif a[0] == '--conferir':
        e = conferir()
        print('\n'.join(e) if e else 'ok: %d casas, %d perfumistas, %d perfumes' % (len(CASAS), len(PERFUMISTAS), len(PERFUMES['produtos'])))
        sys.exit(1 if e else 0)
    elif a[0] == '--fila':
        F = fila(int(a[1]) if len(a) > 1 else 20)
        print('perfumes à venda sem dossiê: %d (de %d)' % (len([i for i in BASE if not (PERFUMES['produtos'].get(i) or {}).get('hist')]), len(BASE)))
        for p in F:
            print('%s\t%s\t%s\t%s' % (p['i'], p['m'], p['n'], p.get('c', '')))
        casas = sorted({p['m'] for p in F} - set(CASAS))
        if casas:
            print('casas que faltam:', ', '.join(casas))
    elif a[0] == '--sem-historia':
        cl = {str(x['id']): x for x in carrega('esgotados_fila.json', {}).get('fila', [])}
        cl.update({str(x['id']): x for x in carrega('esgotados_fila.json', {}).get('feitos', [])})
        import datetime
        def _pulado(v):                                  # 01/01/2027: sem fonte confiável ({"pular": data}) volta depois de 60 dias, como na --fila
            try:
                return (datetime.date.today() - datetime.date.fromisoformat(v['pular'])).days < 60
            except Exception:
                return False
        L = [i for i, v in PERFUMES['produtos'].items() if v.get('so_casa') and not v.get('hist') and i not in OUTROS and v.get('perf') is not None and not v.get('corpo') and not _pulado(v)]
        L.sort(key=lambda i: (-(cl.get(i) or {}).get('cliques', 0), -(cl.get(i) or {}).get('impressoes', 0)))
        print('páginas sem história própria: %d' % len(L))
        for i in L[:int(a[1]) if len(a) > 1 else 5]:
            v = PERFUMES['produtos'][i]; print('%s\t%s\t%s' % (i, v.get('casa', ''), v.get('curto', '')))
    elif a[0] == '--fila-outros':                        # cremes, body splash e skincare sem dossiê (marca e "Você sabia?")
        falta = [x for i, x in OUTROS.items() if not (PERFUMES['produtos'].get(i) or {}).get('vs') and not (PERFUMES['produtos'].get(i) or {}).get('pular')]
        falta.sort(key=lambda x: -int(x['i']))
        print('cremes, body splash e skincare sem dossiê: %d (de %d)' % (len(falta), len(OUTROS)))
        for x in falta[:int(a[1]) if len(a) > 1 else 20]:
            print('%s\t%s\t%s\t%s' % (x['i'], x.get('m', ''), x['n'], x['t']))
        casas = sorted({x.get('m', '') for x in falta} - set(CASAS) - {''})
        if casas:
            print('marcas que faltam:', ', '.join(casas))
    elif a[0] == '--gravar':
        sys.path.insert(0, '/home/claude/compilado')
        from api_li import req
        for pid in [x for x in a[1:] if x.isdigit()]:
            print(pid, grava(req, pid), (BASE.get(pid) or OUTROS.get(pid) or {}).get('n', ''), flush=True)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
