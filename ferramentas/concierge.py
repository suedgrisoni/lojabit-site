#!/usr/bin/env python3
"""Base de conhecimento do CONCIERGE da @LOJABIT (06/12/2026).

O concierge do site indica perfumes e explica o porquê de cada coisa. Ele não inventa nada: usa o que a própria loja já
escreveu em cada perfume (sensação, pirâmide, quando usar, fixação e projeção, ficha técnica, perguntas frequentes), as
categorias do painel (famílias, ocasião, clima) e os preços/tamanhos à venda.

Entradas
  raw/produtos.json, raw/categorias.json, raw/marcas.json  -> baixados da API da Loja Integrada (ferramentas/concierge_baixar.py;
                                                              ficam fora do repositório)
  feed público do Google Merchant da loja                  -> tamanhos, preços, estoque (sim/não) e foto
  carrossel/acordes.json e carrossel/base.json             -> força de cada acorde e os perfumes parecidos

Saídas (só informação que já é pública no site; nada de custo ou quantidade em estoque)
  concierge/base.json     -> índice enxuto de todos os perfumes à venda (o que o concierge precisa para filtrar e ordenar)
  concierge/p/<id>.json   -> o conhecimento completo de um perfume (carregado só quando o cliente abre a explicação)
  concierge/relatorio.txt -> cobertura e avisos (perfume sem pirâmide, nota sem explicação no dicionário...)

Uso:  python3 ferramentas/concierge.py RAW_DIR [--sem-feed]
"""
import collections, html, json, os, re, subprocess, sys, unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = os.path.join(RAIZ, 'concierge')
FEED = 'https://www.lojabit.com/xml/2cabf/googlemerchant.xml'
ENCONTRE = 24474617            # categoria "Encontre seu Perfume": famílias, ocasião e clima são filhas dela
RAIZES_TIPO = {22896367: 'A', 24169173: 'N', 977378: 'I'}   # Árabes, Nicho, Importados
OCASIAO = {24474626: 'noite', 24474625: 'dia', 24474627: 'versatil', 24474624: 'marcante', 24484495: 'calor', 24484496: 'frio', 24484497: 'longa'}
FORA = {24486792, 24484379}    # "Parecidos com Famosos" e "Presentes de Natal" não são família
PROIBIDO = re.compile(r'inspirad|contratip|r[ée]plica|\bclone', re.I)   # palavras que o concierge nunca usa


def sem_acento(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s or '') if unicodedata.category(c) != 'Mn').lower()


def texto(h):
    """HTML -> texto corrido, sem etiquetas e com espaços simples."""
    t = re.sub(r'<br\s*/?>', ' ', h or '', flags=re.I)
    t = html.unescape(re.sub(r'<[^>]+>', '', t)).replace('\xa0', ' ')
    return re.sub(r'\s+', ' ', t).strip()


def frases(t, limite):
    """Corta o texto no fim de uma frase, sem passar do limite de caracteres."""
    if len(t) <= limite:
        return t
    corte = t[:limite]
    p = max(corte.rfind('. '), corte.rfind('! '), corte.rfind('? '))
    return (corte[:p + 1] if p > limite * 0.4 else corte.rsplit(' ', 1)[0] + '…').strip()


def id_de(uri):
    m = re.search(r'(\d+)/?$', str(uri or ''))
    return int(m.group(1)) if m else None


def secoes(desc):
    """Divide a descrição pelos títulos (h2/h3/h4) e devolve {chave: html do bloco}."""
    partes = re.split(r'<h[234][^>]*>(.*?)</h[234]>', desc or '', flags=re.S | re.I)
    out = {'inicio': partes[0] if partes else ''}
    chaves = (('sensacao', 'qual e a sensacao'), ('impressao', 'nossa impressao'), ('paraquem', 'para quem e'), ('evolui', 'como ele evolui'),
              ('evolui', 'como ela evolui'), ('piramide', 'piramide olfativa'), ('parece', 'com que perfume'), ('quando', 'quando usar'),
              ('dura', 'quanto tempo dura'), ('ficha', 'ficha tecnica'), ('faq', 'perguntas frequentes'), ('porque', 'por que comprar'))
    for i in range(1, len(partes) - 1, 2):
        tit = sem_acento(texto(partes[i]))
        k = next((c for c, ini in chaves if tit.startswith(ini)), None)
        if k and k not in out:
            out[k] = partes[i + 1]
        elif i == 1:
            out['inicio'] += partes[i + 1]     # o primeiro título é o nome do perfume: o bloco dele é a abertura
    return out


def itens(bloco):
    """<li><strong>Rótulo:</strong> valor</li> -> {rótulo sem acento: valor em texto}."""
    out = {}
    for li in re.findall(r'<li[^>]*>(.*?)</li>', bloco or '', flags=re.S | re.I):
        m = re.match(r'\s*<(?:strong|b)>(.*?)</(?:strong|b)>(.*)', li, flags=re.S | re.I)
        if m:
            out[sem_acento(texto(m.group(1))).rstrip(':').strip()] = texto(m.group(2)).lstrip(':').strip()
    return out


def lista_notas(t):
    """'pimenta-preta, tabaco e abacaxi' -> ['pimenta-preta', 'tabaco', 'abacaxi'] (minúsculas, sem ponto final)."""
    t = re.sub(r'\([^)]*\)', '', t or '').strip().rstrip('.')
    if not t or re.match(r'n[ãa]o (divulgad|informad)', t, re.I):
        return []
    partes = [p.strip() for p in re.split(r'[,;]', t) if p.strip()]
    if partes:
        ult = re.split(r'\s+e\s+', partes[-1])
        partes = partes[:-1] + [u.strip() for u in ult if u.strip()]
    limpas = []
    for p in partes:
        p = re.sub(r'^(notas? de|toques? de|um toque de|acordes? de)\s+', '', p.strip(), flags=re.I).strip().lower()
        if 1 < len(p) <= 40 and p not in limpas:
            limpas.append(p)
    return limpas


def genero(t):
    s = sem_acento(t)
    if not s:
        return ''
    if 'unissex' in s or 'compartilh' in s:
        return 'U'
    if re.match(r'\s*(classificado como |lancado como |perfume )?feminin', s) or (s.count('feminin') and not s.count('masculin')):
        return 'F'
    if re.match(r'\s*(classificado como |lancado como |perfume )?masculin', s) or (s.count('masculin') and not s.count('feminin')):
        return 'M'
    return 'U'


def nivel(t, escala):
    """'longa' / 'moderada a longa' -> número na escala dada (o maior termo citado)."""
    s = sem_acento(t)
    val = 0
    for termo, n in escala:
        if termo in s:
            val = max(val, n)
    return val


FIX = (('muito longa', 5), ('extremamente', 5), ('longa', 4), ('boa', 4), ('moderada', 3), ('media', 3), ('curta', 2), ('fraca', 1), ('leve', 2))
PROJ = (('muito forte', 5), ('enorme', 5), ('forte', 4), ('alta', 4), ('marcante', 4), ('moderada', 3), ('media', 3), ('suave', 2), ('intima', 2), ('discreta', 2), ('leve', 2), ('baixa', 2))


def ler_feed(sem_feed=False):
    arq = os.path.join(SAIDA, '.feed.xml')
    os.makedirs(SAIDA, exist_ok=True)
    if not sem_feed or not os.path.exists(arq):
        r = subprocess.run(['curl', '-sS', '-L', '-m', '180', '-o', arq, '-w', '%{http_code}', FEED], capture_output=True, text=True)
        if r.stdout.strip() != '200':
            sys.exit('feed da loja não respondeu (%s) — nada foi alterado' % r.stdout.strip())
    s = open(arq, encoding='utf-8', errors='ignore').read()

    def g(it, t):
        return [html.unescape(re.sub(r'<!\[CDATA\[|\]\]>', '', x)).strip() for x in re.findall(r'<' + t + r'>(.*?)</' + t + '>', it, re.S)]

    def num(v):
        m = re.search(r'[\d.]+', v or '')
        return float(m.group()) if m else None
    grupos = collections.defaultdict(list)
    for it in re.findall(r'<item>(.*?)</item>', s, re.S):
        sku = (g(it, 'g:id') or [''])[0]
        titulo = (g(it, 'title') or [''])[0]
        link = (g(it, 'link') or [''])[0].split('?')[0]
        cheio = num((g(it, 'g:price') or [''])[0])
        promo = num((g(it, 'g:sale_price') or [''])[0])
        if not cheio:
            continue
        m = re.search(r'-(\d{1,4})ml$', sku, re.I) or re.search(r'(\d{1,4})\s?ml\b', titulo, re.I) or re.search(r'-(\d{1,4})ml(?:-|$)', link, re.I)
        grupos[(g(it, 'g:item_group_id') or [''])[0] or sku].append(dict(
            sku=sku, marca=(g(it, 'g:brand') or [''])[0],
            ml=int(m.group(1)) if m else None, preco=promo if promo and promo < cheio else cheio, cheio=cheio,
            disp=(g(it, 'g:availability') or [''])[0] == 'in stock', link=link, img=(g(it, 'g:image_link') or [''])[0]))
    if len(grupos) < 300:
        sys.exit('feed com só %d produtos — parece incompleto; nada foi alterado' % len(grupos))
    return grupos


def nome_curto(nome, marca):
    n = re.sub(r'^\s*(Perfume|Decant)\s+(Árabe|Arabe|de Nicho|Importado)?\s*', '', nome or '', flags=re.I).strip()
    if marca and sem_acento(n).startswith(sem_acento(marca) + ' '):
        n = n[len(marca):].strip()
    conc = ''
    m = re.search(r'\s+(Eau de Parfum Intense|Eau de Parfum|Eau de Toilette|Eau de Cologne|Extrait de Parfum|Elixir de Parfum|Parfum Intense|Parfum|EDP|EDT)\s*$', n, re.I)
    if m:
        conc = m.group(1)
        n = n[:m.start()].strip()
    return n or (nome or '').strip(), conc


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    raw = sys.argv[1]
    P = json.load(open(os.path.join(raw, 'produtos.json'), encoding='utf-8'))
    C = json.load(open(os.path.join(raw, 'categorias.json'), encoding='utf-8'))
    M = {m['id']: m.get('nome') or '' for m in json.load(open(os.path.join(raw, 'marcas.json'), encoding='utf-8'))}
    feed = ler_feed('--sem-feed' in sys.argv)
    acordes = json.load(open(os.path.join(RAIZ, 'carrossel', 'acordes.json'), encoding='utf-8'))
    carr = json.load(open(os.path.join(RAIZ, 'carrossel', 'base.json'), encoding='utf-8'))

    cat = {c['id']: c for c in C}
    # id de cada tamanho (produto filho) pelo SKU: é ele que vai para a sacola
    filho = {p.get('sku'): str(p['id']) for p in P if p.get('tipo') in ('atributo_opcao', 'normal') and p.get('sku')}
    pai = {c['id']: id_de(c.get('categoria_pai')) for c in C}

    def raiz(cid):
        visto = 0
        while pai.get(cid) and visto < 6:
            cid = pai[cid]; visto += 1
        return cid
    # famílias = filhas de "Encontre seu Perfume" que não são ocasião/clima nem as duas de fora
    familias = {}
    for c in C:
        if pai[c['id']] == ENCONTRE and c['id'] not in OCASIAO and c['id'] not in FORA:
            nome = re.sub(r'^Perfumes?\s+(com |de |para )?', '', c['nome']).strip()
            nome = re.sub(r'\s*\(.*?\)', '', nome)
            familias[c['id']] = {'n': nome, 'u': '/' + (c.get('url') or '').split('/')[-1] if c.get('url') else ''}

    base, avisos, cont_notas = [], [], collections.Counter()
    os.makedirs(os.path.join(SAIDA, 'p'), exist_ok=True)
    feitos = set()
    for p in P:
        if p.get('tipo') not in ('atributo', 'normal') or not re.match(r'\s*Perfume\b', p.get('nome') or '', re.I):
            continue
        if str(p.get('removido')).lower() == 'true' or str(p.get('bloqueado')).lower() == 'true':
            continue
        pid = str(p['id'])
        vars_ = [v for v in feed.get(p.get('sku') or '', []) if v['disp'] and v['ml']]
        if not vars_:
            continue                                   # sem nenhum tamanho à venda: fica fora do concierge
        cids = [id_de(c) for c in p.get('categorias') or []]
        tipo = next((RAIZES_TIPO[raiz(c)] for c in cids if raiz(c) in RAIZES_TIPO), '')
        if not tipo:
            continue                                   # kits, body splash etc. não entram
        sec = secoes(p.get('descricao_completa'))
        ficha, dura, pir, evo = itens(sec.get('ficha')), itens(sec.get('dura')), itens(sec.get('piramide')), itens(sec.get('evolui'))
        # a lista de produtos da API não traz a marca: usa a da base de acordes, a da ficha técnica ou a do feed
        marca = (acordes.get(pid, {}).get('m') or re.sub(r'\s*\(.*', '', ficha.get('marca', '')).strip()
                 or M.get(id_de(p.get('marca')), '') or next((v['marca'] for v in vars_ if v.get('marca')), ''))
        topo = lista_notas(next((v for k, v in pir.items() if 'topo' in k or 'saida' in k), ''))
        cora = lista_notas(next((v for k, v in pir.items() if 'coracao' in k or 'corpo' in k), ''))
        fundo = lista_notas(next((v for k, v in pir.items() if 'fundo' in k or 'base' in k), ''))
        if not (topo or cora or fundo):
            topo = lista_notas(next((v for k, v in pir.items() if k.startswith('notas')), ''))
        for n in topo + cora + fundo:
            cont_notas[n] += 1
        m = re.search(r'Estilo olfativo:\s*</(?:strong|b)>\s*(.*?)</p>', sec.get('inicio', ''), flags=re.S | re.I)
        estilo = [e.strip() for e in texto(m.group(1)).split('·') if e.strip()] if m else []
        fams = [c for c in cids if c in familias]
        # ordem das famílias: primeiro as do "Estilo olfativo" (as mais fortes do perfume)
        ordem = {sem_acento(e): i for i, e in enumerate(estilo)}

        def peso(c):
            n = sem_acento(familias[c]['n'])
            return next((i for e, i in ordem.items() if e[:5] and (n.startswith(e[:5]) or e.startswith(n[:5]))), 9)
        fams.sort(key=peso)
        oc = sorted({OCASIAO[c] for c in cids if c in OCASIAO})
        curto, conc = nome_curto(p.get('nome'), marca)
        cc = (carr.get('c', {}).get(pid) or [''])[0]
        # o nome curto dos carrosséis só vale quando é mesmo curto (sem a marca na frente e sem "Eau de Parfum" no fim)
        if cc and not sem_acento(cc).startswith(sem_acento(marca) + ' ') and not re.search(r'(Eau de|Parfum|Toilette)\s*$', cc, re.I):
            curto = cc
        tam = sorted(({'ml': v['ml'], 'p': v['preco'], 'id': filho.get(v['sku'], '')} | ({'de': v['cheio']} if v['cheio'] > v['preco'] else {})
                      for v in vars_ if filho.get(v['sku'])), key=lambda v: v['ml'])
        if not tam:
            avisos.append('tamanhos sem id (não entra): ' + (p.get('nome') or pid)); continue
        mls = {t['ml'] for t in tam}
        todos_ml = {v['ml'] for v in feed.get(p.get('sku') or '', []) if v['ml']}
        tem_dec = bool(todos_ml & {3, 5, 10})
        for t in tam:
            t['d'] = 1 if tem_dec and t['ml'] in (3, 5, 10, 30) else 0
        gen = genero(ficha.get('para quem', ''))
        fix = nivel(dura.get('fixacao', ''), FIX)
        proj = nivel(dura.get('projecao', ''), PROJ)
        ac = [[a, f] for a, f in (acordes.get(pid, {}).get('a') or [])[:6]]
        img = next((v['img'] for v in feed.get(p.get('sku') or '', []) if v['img']), '')
        url = (p.get('url') or vars_[0]['link'] or '').replace('https://www.lojabit.com', '')
        linha = {'i': pid, 'n': curto, 'm': marca, 't': tipo, 'g': gen, 'c': conc, 'u': url,
                 'f': re.sub(r'^https://cdn\.awsli\.com\.br/\d+x\d+/', '', img), 's': [[t['ml'], t['p'], t['d'], t['id']] + ([t['de']] if 'de' in t else []) for t in tam],
                 'fa': fams, 'o': oc, 'a': ac, 'x': fix, 'j': proj,
                 'nt': [topo[:4], cora[:4], fundo[:4]]}
        base.append(linha)
        feitos.add(pid)
        # conhecimento completo do perfume
        faq = []
        for qa in re.findall(r'<p[^>]*>\s*<(?:strong|b)>(.*?)</(?:strong|b)>\s*(?:<br\s*/?>)?(.*?)</p>', sec.get('faq', ''), flags=re.S | re.I):
            q, a = texto(qa[0]), texto(qa[1])
            if q and a and not PROIBIDO.search(q + ' ' + a):
                faq.append([q, frases(a, 420)])
        par = texto(re.sub(r'Quer conhecer alternativas\?.*|Veja (os|todos os) <a.*', '', sec.get('parece', ''), flags=re.S))
        det = {'i': pid, 'nome': p.get('nome'),
               'sen': frases(texto(re.sub(r'</p>.*', '', sec.get('sensacao', ''), flags=re.S)), 520),
               'imp': frases(texto(sec.get('impressao', '')), 620),
               'pq': frases(texto(sec.get('paraquem', '')), 520),
               'evo': {k: frases(v, 300) for k, v in (('s', next((v for k, v in evo.items() if 'saida' in k), '')),
                                                      ('c', next((v for k, v in evo.items() if 'coracao' in k), '')),
                                                      ('f', next((v for k, v in evo.items() if 'fundo' in k), ''))) if v},
               'pir': {'t': topo, 'c': cora, 'f': fundo},
               'par': '' if PROIBIDO.search(par) else frases(par, 360),
               'qd': frases(texto(sec.get('quando', '')), 480),
               'dura': {k: v for k, v in (('fix', dura.get('fixacao', '')), ('proj', dura.get('projecao', '')), ('est', dura.get('melhores estacoes', '')),
                                          ('oc', dura.get('ocasioes', ''))) if v},
               'ficha': {k: v for k, v in (('marca', ficha.get('marca', '')), ('perf', ficha.get('perfumista', '')), ('ano', ficha.get('lancamento', '')),
                                           ('fam', ficha.get('familia olfativa', '')), ('conc', ficha.get('concentracao', '')),
                                           ('quem', ficha.get('para quem', ''))) if v and not PROIBIDO.search(v)},
               'faq': faq[:8],
               'par_ids': [x for x in (carr.get('l', {}).get(pid, {}).get('p') or []) if x != pid][:8]}
        det = {k: v for k, v in det.items() if v}
        json.dump(det, open(os.path.join(SAIDA, 'p', pid + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        if not (topo or cora or fundo):
            avisos.append('sem pirâmide: ' + (p.get('nome') or pid))
        if not fams:
            avisos.append('sem família: ' + (p.get('nome') or pid))
    if len(base) < 300:
        sys.exit('só %d perfumes na base — parece incompleto; nada foi alterado' % len(base))
    # tira os arquivos de perfumes que saíram do ar
    for f in os.listdir(os.path.join(SAIDA, 'p')):
        if f.endswith('.json') and f[:-5] not in feitos:
            os.remove(os.path.join(SAIDA, 'p', f))
    base.sort(key=lambda l: (l['t'], sem_acento(l['m']), sem_acento(l['n'])))
    # índice enxuto: famílias, acordes, notas e ocasiões viram números (o site desfaz com as listas fam/ac/nl/oc)
    fam_ids = sorted(familias, key=lambda k: sem_acento(familias[k]['n']))
    ac_l = sorted({a for l in base for a, _ in l['a']})
    nl = [n for n, _ in cont_notas.most_common()]
    ni = {n: i for i, n in enumerate(nl)}
    ocs = ['dia', 'versatil', 'noite', 'marcante', 'calor', 'frio', 'longa']
    for l in base:
        l['fa'] = [fam_ids.index(c) for c in l['fa']]
        l['a'] = [[ac_l.index(a), f] for a, f in l['a']]
        l['nt'] = [[ni[n] for n in cam] for cam in l['nt']]
        l['o'] = [ocs.index(o) for o in l['o']]
        m = re.match(r'278/278816/produto/%s/(.+)$' % l['i'], l['f'])
        l['f'] = m.group(1) if m else '/' + l['f']
    saida = {'v': 1, 'fam': [[familias[k]['n'], familias[k]['u']] for k in fam_ids], 'ac': ac_l, 'nl': nl, 'oc': ocs, 'itens': base}
    json.dump(saida, open(os.path.join(SAIDA, 'base.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    json.dump(dict(cont_notas.most_common()), open(os.path.join(SAIDA, '.notas_contagem.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    c = collections.Counter(l['t'] for l in base)
    rel = ['Concierge — base de conhecimento', 'perfumes à venda na base: %d (árabes %d, nicho %d, importados %d)' % (len(base), c['A'], c['N'], c['I']),
           'com pirâmide: %d · com acordes medidos: %d · com fixação: %d · com projeção: %d · com gênero: %d · com ocasião/clima: %d' % (
               sum(1 for l in base if any(l['nt'])), sum(1 for l in base if l['a']), sum(1 for l in base if l['x']), sum(1 for l in base if l['j']),
               sum(1 for l in base if l['g']), sum(1 for l in base if l['o'])),
           'notas diferentes citadas nas pirâmides: %d' % len(cont_notas), 'tamanho do índice: %d KB' % (os.path.getsize(os.path.join(SAIDA, 'base.json')) // 1024),
           '', 'avisos (%d):' % len(avisos)] + ['  ' + a for a in avisos[:80]]
    open(os.path.join(SAIDA, 'relatorio.txt'), 'w', encoding='utf-8').write('\n'.join(rel) + '\n')
    print('\n'.join(rel[:7]))


if __name__ == '__main__':
    main()
