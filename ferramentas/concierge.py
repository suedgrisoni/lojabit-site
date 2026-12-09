#!/usr/bin/env python3
"""Base de conhecimento do CONCIERGE da @LOJABIT (06/12/2026).

O concierge do site indica perfumes e explica o porquê de cada coisa. Ele não inventa nada: usa o que a própria loja já
escreveu em cada perfume (sensação, pirâmide, quando usar, fixação e projeção, ficha técnica, perguntas frequentes), as
categorias do painel (famílias, ocasião, clima) e os tamanhos, preços e estoque à venda.

Dois modos:
  python3 ferramentas/concierge.py atualizar
      Roda SEM token, só com o que é público (é o que a tarefa agendada usa, várias vezes por dia):
      - listagem da loja (a mesma dos carrosséis): quais perfumes estão no ar e as categorias de cada um;
      - feed do Google Merchant: tamanhos, preços e estoque (sim/não) de cada tamanho;
      - página pública do perfume: só para perfume NOVO e para reler aos poucos os antigos (uns 5% por rodada), assim
        texto alterado no painel chega ao concierge em poucos dias sem pesar na loja;
      - menu público do site: categoria nova (marca ou família criada no painel) é aprendida sozinha (desde 08/12/2026).
  python3 ferramentas/concierge.py api RAW_DIR [--sem-feed]
      Remonta tudo de uma vez pela API da Loja Integrada (RAW_DIR vem de ferramentas/concierge_baixar.py). Também é o
      modo que aprende categoria nova (família criada no painel).

Arquivos (só informação que já é pública no site; nada de custo nem quantidade em estoque):
  concierge/base.json        índice enxuto de todos os perfumes à venda (o site carrega este)
  concierge/p/<id>.json      o conhecimento completo de um perfume (o site carrega quando o cliente abre a explicação)
  concierge/saber.json       o que foi lido de cada perfume (notas, gênero, fixação, SKU e id de cada tamanho) — uso do robô
  concierge/categorias.json  nome de cada família e o tipo (árabe, nicho, importado) de cada categoria — uso do robô
  concierge/relatorio.txt    cobertura e avisos da última rodada
"""
import collections, hashlib, html, json, os, re, subprocess, sys, time, unicodedata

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



def variacoes_pagina(h):
    """Da página pública do produto: SKU do produto e, de cada tamanho, {sku: {id, ml, disp, p}}."""
    nomes = {v: n for v, n in re.findall(r'data-variacao-id="(\d+)"\s+data-variacao-nome="([^"]*)"', h)}
    pai, out = '', {}
    for m in re.finditer(r'<div class="acoes-produto([^"]*)"\s+data-produto-id="(\d+)"\s+data-variacao-id="(\d*)"', h):
        cls, pid, var = m.groups()
        sku = (re.search(r'SKU-(\S+)', cls) or [None, ''])[1]
        if not var:
            pai = sku
            continue
        bloco = h[m.end(): m.end() + 2500]
        preco = re.search(r'data-sell-price="([\d.]+)"', bloco)
        ml = re.search(r'-(\d{1,4})ml$', sku, re.I) or re.search(r'(\d{1,4})\s*ml', nomes.get(var, ''), re.I)
        if not ml or not sku:
            continue
        cl = ' ' + cls + ' '
        out[sku] = {'id': pid, 'ml': int(ml.group(1)), 'disp': ' disponivel ' in cl, 'p': float(preco.group(1)) if preco else None}
    return pai, out


def aprender(pid, nome, desc, acordes, carr):
    """Lê a descrição de um perfume e devolve (saber, detalhe): o que o índice precisa e o texto completo para o site."""
    sec = secoes(desc)
    ficha, dura, pir, evo = itens(sec.get('ficha')), itens(sec.get('dura')), itens(sec.get('piramide')), itens(sec.get('evolui'))
    marca = acordes.get(pid, {}).get('m') or re.sub(r'\s*\(.*', '', ficha.get('marca', '')).strip()
    topo = lista_notas(next((v for k, v in pir.items() if 'topo' in k or 'saida' in k), ''))
    cora = lista_notas(next((v for k, v in pir.items() if 'coracao' in k or 'corpo' in k), ''))
    fundo = lista_notas(next((v for k, v in pir.items() if 'fundo' in k or 'base' in k), ''))
    if not (topo or cora or fundo):
        topo = lista_notas(next((v for k, v in pir.items() if k.startswith('notas')), ''))
    m = re.search(r'Estilo olfativo:\s*</(?:strong|b)>\s*(.*?)</p>', sec.get('inicio', ''), flags=re.S | re.I)
    estilo = [e.strip() for e in texto(m.group(1)).split('·') if e.strip()] if m else []
    curto, conc = nome_curto(nome, marca)
    cc = (carr.get('c', {}).get(pid) or [''])[0]
    # o nome curto dos carrosséis só vale quando é mesmo curto (sem a marca na frente e sem "Eau de Parfum" no fim)
    if cc and not sem_acento(cc).startswith(sem_acento(marca) + ' ') and not re.search(r'(Eau de|Parfum|Toilette)\s*$', cc, re.I):
        curto = cc
    saber = {'nome': nome, 'n': curto, 'm': marca, 'g': genero(ficha.get('para quem', '')), 'c': conc,
             'x': nivel(dura.get('fixacao', ''), FIX), 'j': nivel(dura.get('projecao', ''), PROJ), 'nt': [topo, cora, fundo], 'es': estilo,
             'h': hashlib.sha1((desc or '').encode('utf-8')).hexdigest()[:12]}
    faq = []
    for qa in re.findall(r'<p[^>]*>\s*<(?:strong|b)>(.*?)</(?:strong|b)>\s*(?:<br\s*/?>)?(.*?)</p>', sec.get('faq', ''), flags=re.S | re.I):
        q, a = texto(qa[0]), texto(qa[1])
        if q and a and not PROIBIDO.search(q + ' ' + a):
            faq.append([q, frases(a, 420)])
    par = texto(re.sub(r'Quer conhecer alternativas\?.*|Veja (os|todos os) <a.*', '', sec.get('parece', ''), flags=re.S))
    det = {'i': pid, 'nome': nome,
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
           'faq': faq[:8]}
    return saber, {k: v for k, v in det.items() if v}


def grava_json(caminho, dado, **kw):
    """Só regrava se mudou (para o git e o jsDelivr não trocarem arquivo à toa)."""
    novo = json.dumps(dado, ensure_ascii=False, **({'separators': (',', ':')} | kw))
    if not os.path.exists(caminho) or open(caminho, encoding='utf-8').read() != novo:
        open(caminho, 'w', encoding='utf-8').write(novo)
        return True
    return False


def carrega(nome, padrao):
    try:
        return json.load(open(os.path.join(SAIDA, nome), encoding='utf-8'))
    except Exception:
        return padrao


def montar(no_ar, saber, cats, feed, acordes, carr, frescos, avisos):
    """no_ar: {id: {'cats': [...], 'u': url, 'i': foto}}; frescos: {id: {sku: {id, ml, disp, p}}} lidos da página nesta rodada."""
    familias = {int(k): v for k, v in cats['fam'].items()}
    tipos = {int(k): v for k, v in cats['tipo'].items()}
    base, cont, sem_nome = [], collections.Counter(), collections.Counter()
    for pid, card in no_ar.items():
        s = saber.get(pid)
        if not s or not s.get('v'):
            continue
        cids = [int(c) for c in card['cats']]
        if not any(c in tipos for c in cids):
            continue                                   # kits, body splash etc. não entram
        # o nome da loja já diz o tipo ("Perfume Árabe ...", "Perfume de Nicho ...", "Perfume Importado ..."); senão, a categoria
        mt = re.match(r'\s*Perfume\s+(Árabe|Arabe|de Nicho|Importado)\b', s.get('nome') or '', re.I)
        tipo = {'a': 'A', 'd': 'N', 'i': 'I'}[sem_acento(mt.group(1))[0]] if mt else next(tipos[c] for c in sorted(cids) if c in tipos)
        grupo = feed.get(s.get('k') or '', [])
        tam = {}
        for v in grupo:                                # 1º o feed: preço e estoque de cada tamanho
            if v['disp'] and v['ml'] and s['v'].get(v['sku']):
                tam[v['sku']] = {'ml': v['ml'], 'p': v['preco'], 'id': s['v'][v['sku']], 'de': v['cheio'] if v['cheio'] > v['preco'] else None}
        if pid in frescos:                             # página lida agora vale mais que o feed (é o estoque do momento)
            for sku, v in frescos[pid].items():
                if not v['disp'] or not v['p']:
                    tam.pop(sku, None)
                else:
                    tam[sku] = {'ml': v['ml'], 'p': v['p'], 'id': v['id'], 'de': (tam.get(sku) or {}).get('de')}
        if not tam:
            continue                                   # nenhum tamanho à venda: fica fora do concierge
        tam = sorted(tam.values(), key=lambda t: t['ml'])
        todos_ml = {v['ml'] for v in grupo if v['ml']} | {t['ml'] for t in tam}
        tem_dec = bool(todos_ml & {3, 5, 10})
        fams = [c for c in cids if c in familias]
        ordem = {sem_acento(e): i for i, e in enumerate(s.get('es') or [])}

        def peso(c):
            n = sem_acento(familias[c][0])
            return next((i for e, i in ordem.items() if e[:5] and (n.startswith(e[:5]) or e.startswith(n[:5]))), 9)
        fams.sort(key=peso)
        for c in cids:
            if c not in familias and c not in tipos and c not in OCASIAO and c not in FORA and c != ENCONTRE and c not in cats.get('outras', []):
                sem_nome[c] += 1
        for n in s['nt'][0] + s['nt'][1] + s['nt'][2]:
            cont[n] += 1
        img = card.get('i') or next((v['img'] for v in grupo if v['img']), '')
        base.append({'i': pid, 'n': s['n'], 'm': s['m'] or next((v['marca'] for v in grupo if v.get('marca')), ''), 't': tipo, 'g': s['g'] or 'U', 'c': s['c'],
                     'u': (card.get('u') or s.get('u') or '').replace('https://www.lojabit.com', ''),
                     'f': re.sub(r'^https://cdn\.awsli\.com\.br/\d+x\d+/', '', img),
                     's': [[t['ml'], t['p'], 1 if tem_dec and t['ml'] in (3, 5, 10, 30) else 0, t['id']] + ([t['de']] if t['de'] else []) for t in tam],
                     'fa': fams, 'o': sorted({OCASIAO[c] for c in cids if c in OCASIAO}),
                     'a': [[a, f] for a, f in (acordes.get(pid, {}).get('a') or [])[:6]], 'x': s['x'], 'j': s['j'],
                     'nt': [s['nt'][0][:4], s['nt'][1][:4], s['nt'][2][:4]]})
        if not any(s['nt']):
            avisos.append('sem pirâmide: ' + s['nome'])
        if not fams:
            avisos.append('sem família: ' + s['nome'])
    for c, n in sem_nome.most_common(12):
        if n >= 3:
            avisos.append('categoria %d sem nome (em %d perfumes) e fora do menu público do site: rode o modo "api" para o concierge aprender' % (c, n))
    base.sort(key=lambda l: (l['t'], sem_acento(l['m']), sem_acento(l['n'])))
    # índice enxuto: famílias, acordes, notas e ocasiões viram números (o site desfaz com as listas fam/ac/nl/oc)
    fam_ids = sorted(familias, key=lambda k: sem_acento(familias[k][0]))
    ac_l = sorted({a for l in base for a, _ in l['a']})
    nl = [n for n, _ in sorted(cont.items(), key=lambda kv: (-kv[1], kv[0]))]
    ni = {n: i for i, n in enumerate(nl)}
    ocs = ['dia', 'versatil', 'noite', 'marcante', 'calor', 'frio', 'longa']
    for l in base:
        l['fa'] = [fam_ids.index(c) for c in l['fa']]
        l['a'] = [[ac_l.index(a), f] for a, f in l['a']]
        l['nt'] = [[ni[n] for n in cam] for cam in l['nt']]
        l['o'] = [ocs.index(o) for o in l['o']]
        m = re.match(r'278/278816/produto/%s/(.+)$' % l['i'], l['f'])
        l['f'] = m.group(1) if m else '/' + l['f']
    return {'v': 1, 'fam': [familias[k] for k in fam_ids], 'ac': ac_l, 'nl': nl, 'oc': ocs, 'itens': base}, cont


def dossie_em_dia(ids):
    """Dossiê robusto (ferramentas/perfumes_dossie*.json): história, quem criou, a casa e "Você sabia?" entram no detalhe de cada
    perfume direto dos arquivos do dossiê, sem esperar a releitura da página."""
    try:
        sys.path.insert(0, os.path.join(RAIZ, 'ferramentas'))
        import perfumes_dossie as PD
    except Exception:
        return
    for pid in ids:
        arq = os.path.join(SAIDA, 'p', pid + '.json')
        if not os.path.exists(arq):
            continue
        try:
            det = json.load(open(arq, encoding='utf-8'))
        except Exception:
            continue
        novo = {k: v for k, v in det.items() if k not in ('hist', 'cri', 'casa', 'vs')}
        novo.update(PD.textos(pid))
        if novo != det:
            grava_json(arq, novo)


def finaliza(saida, cont, saber, avisos, extra):
    """Trava de segurança + gravação. Nada é gravado se a base vier pequena demais ou encolher muito de uma vez."""
    ant = carrega('base.json', {'itens': []})
    n, na = len(saida['itens']), len(ant.get('itens', []))
    if n < 300:
        sys.exit('só %d perfumes na base — parece incompleto; nada foi alterado' % n)
    if na and n < na * 0.8:
        sys.exit('a base cairia de %d para %d perfumes de uma vez — parece erro de leitura da loja; nada foi alterado' % (na, n))
    ids = {l['i'] for l in saida['itens']}
    antes = {l['i']: l for l in ant.get('itens', [])}
    entrou = [l['n'] for l in saida['itens'] if l['i'] not in antes]
    saiu = [l['n'] for i, l in antes.items() if i not in ids]
    mudou = grava_json(os.path.join(SAIDA, 'base.json'), saida)
    grava_json(os.path.join(SAIDA, 'saber.json'), saber, separators=(',', ':'), sort_keys=True)
    for f in os.listdir(os.path.join(SAIDA, 'p')):       # tira o detalhe de quem saiu do ar (volta sozinho quando o perfume voltar)
        if f.endswith('.json') and f[:-5] not in ids and f[:-5] not in saber:
            os.remove(os.path.join(SAIDA, 'p', f))
    dossie_em_dia(ids)
    c = collections.Counter(l['t'] for l in saida['itens'])
    it = saida['itens']
    rel = ['Concierge — base de conhecimento', 'perfumes à venda na base: %d (árabes %d, nicho %d, importados %d)' % (n, c['A'], c['N'], c['I']),
           'com pirâmide: %d · com acordes medidos: %d · com fixação: %d · com projeção: %d · com ocasião/clima: %d' % (
               sum(1 for l in it if any(l['nt'])), sum(1 for l in it if l['a']), sum(1 for l in it if l['x']), sum(1 for l in it if l['j']), sum(1 for l in it if l['o'])),
           'notas diferentes citadas nas pirâmides: %d' % len(cont), 'tamanho do índice: %d KB' % (os.path.getsize(os.path.join(SAIDA, 'base.json')) // 1024),
           '', 'avisos (%d):' % len(avisos)] + ['  ' + a for a in avisos[:80]]
    grava_json(os.path.join(SAIDA, 'relatorio.txt'), None) if False else open(os.path.join(SAIDA, 'relatorio.txt'), 'w', encoding='utf-8').write('\n'.join(rel) + '\n')
    json.dump(dict(sorted(cont.items(), key=lambda kv: (-kv[1], kv[0]))), open(os.path.join(SAIDA, '.notas_contagem.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('concierge: %d perfumes à venda (árabes %d, nicho %d, importados %d) | %s' % (n, c['A'], c['N'], c['I'], extra))
    print('entraram: %d%s | saíram (sem estoque ou fora do ar): %d%s | índice %s' % (
        len(entrou), (' (' + ', '.join(entrou[:6]) + ')') if entrou else '', len(saiu), (' (' + ', '.join(saiu[:6]) + ')') if saiu else '', 'mudou' if mudou else 'igual'))
    for a in avisos[:6]:
        print('aviso:', a)


def modo_api(raw, sem_feed):
    P = json.load(open(os.path.join(raw, 'produtos.json'), encoding='utf-8'))
    C = json.load(open(os.path.join(raw, 'categorias.json'), encoding='utf-8'))
    feed = ler_feed(sem_feed)
    acordes = json.load(open(os.path.join(RAIZ, 'carrossel', 'acordes.json'), encoding='utf-8'))
    carr = json.load(open(os.path.join(RAIZ, 'carrossel', 'base.json'), encoding='utf-8'))
    pai = {c['id']: id_de(c.get('categoria_pai')) for c in C}

    def raiz(cid):
        visto = 0
        while pai.get(cid) and visto < 6:
            cid = pai[cid]; visto += 1
        return cid
    cats = {'fam': {}, 'tipo': {}, 'outras': []}
    for c in C:
        cid = c['id']
        if pai[cid] == ENCONTRE and cid not in OCASIAO and cid not in FORA:
            nome = re.sub(r'\s*\(.*?\)', '', re.sub(r'^Perfumes?\s+(com |de |para )?', '', c['nome']).strip())
            cats['fam'][str(cid)] = [nome, '/' + (c.get('url') or '').split('/')[-1] if c.get('url') else '']
        elif raiz(cid) in RAIZES_TIPO:
            cats['tipo'][str(cid)] = RAIZES_TIPO[raiz(cid)]
        else:
            cats['outras'].append(cid)
    filho = {p.get('sku'): str(p['id']) for p in P if p.get('tipo') == 'atributo_opcao' and p.get('sku')}
    saber, no_ar, avisos = carrega('saber.json', {}), {}, []
    os.makedirs(os.path.join(SAIDA, 'p'), exist_ok=True)
    for p in P:
        if p.get('tipo') not in ('atributo', 'normal') or not re.match(r'\s*Perfume\b', p.get('nome') or '', re.I):
            continue
        if str(p.get('removido')).lower() == 'true' or str(p.get('bloqueado')).lower() == 'true':
            continue
        pid, sku = str(p['id']), p.get('sku') or ''
        s, det = aprender(pid, p.get('nome'), p.get('descricao_completa'), acordes, carr)
        s['k'] = sku
        s['v'] = {v['sku']: filho[v['sku']] for v in feed.get(sku, []) if filho.get(v['sku'])}
        if p.get('tipo') == 'normal' and sku:           # perfume de um tamanho só: o próprio produto vai para a sacola
            s['v'] = {sku: pid}
        if not s['v'] and (saber.get(pid) or {}).get('v'):
            s['v'] = saber[pid]['v']
        s['u'] = (p.get('url') or '').replace('https://www.lojabit.com', '')
        s['cats'] = [id_de(c) for c in p.get('categorias') or []]
        saber[pid] = s
        det['par_ids'] = [x for x in (carr.get('l', {}).get(pid, {}).get('p') or []) if x != pid][:8]
        grava_json(os.path.join(SAIDA, 'p', pid + '.json'), {k: v for k, v in det.items() if v})
        no_ar[pid] = {'cats': s['cats'], 'u': s['u'], 'i': ''}
    grava_json(os.path.join(SAIDA, 'categorias.json'), cats, separators=(',', ':'), sort_keys=True)
    saida, cont = montar(no_ar, saber, cats, feed, acordes, carr, {}, avisos)
    finaliza(saida, cont, saber, avisos, 'modo api: %d perfumes lidos da API' % len(no_ar))


def menu_publico(h):
    """Árvore de categorias do menu público do site: {id: {'pai': id ou None, 'nome': ..., 'url': ...}}."""
    from html.parser import HTMLParser

    class Menu(HTMLParser):
        def __init__(s):
            super().__init__()
            s.pilha, s.cat, s.pend = [], {}, None

        def handle_starttag(s, tag, a):
            a = dict(a)
            if tag == 'li':
                m = re.search(r'\bcategoria-id-(\d+)', a.get('class') or '')
                s.pilha.append(int(m.group(1)) if m else None)
                if m:
                    cid = int(m.group(1))
                    s.cat.setdefault(cid, {'pai': next((x for x in reversed(s.pilha[:-1]) if x), None)})
                    s.pend = cid
            elif tag == 'a' and s.pend and 'nome' not in s.cat[s.pend]:
                s.cat[s.pend].update(nome=html.unescape(a.get('title') or '').strip(), url=a.get('href') or '')
                s.pend = None

        def handle_endtag(s, tag):
            if tag == 'li' and s.pilha:
                s.pilha.pop()
    m = Menu()
    m.feed(h or '')
    return {k: v for k, v in m.cat.items() if v.get('nome')}


def aprender_categorias(cards, cats, baixa):
    """Categoria nova (marca ou família criada no painel) é aprendida sozinha pelo menu público do site, sem token.
    Mesma regra do modo "api": filha de "Encontre seu Perfume" é família; descendente de Árabes/Nicho/Importados é tipo;
    o resto fica em "outras". Só acrescenta (nunca tira nem troca o que já se sabe). Devolve os nomes aprendidos."""
    conhecidas = {int(k) for k in cats['fam']} | {int(k) for k in cats['tipo']} | set(OCASIAO) | FORA | {ENCONTRE} | set(cats.get('outras', []))
    falta = {int(x) for c in cards.values() if re.match(r'\s*Perfume\b', c.get('t') or '', re.I) for x in c['cats']} - conhecidas
    if not falta:
        return []
    C = menu_publico(baixa('https://www.lojabit.com/'))
    if len(C) < 100:                                   # menu não veio inteiro: tenta de novo na próxima rodada
        return []

    def raiz(cid):
        visto = 0
        while C.get(cid, {}).get('pai') and visto < 6:
            cid = C[cid]['pai']; visto += 1
        return cid
    aprendidas = []
    for cid in sorted(falta & set(C)):
        c = C[cid]
        if c['pai'] == ENCONTRE:
            nome = re.sub(r'\s*\(.*?\)', '', re.sub(r'^Perfumes?\s+(com |de |para )?', '', c['nome']).strip())
            cats['fam'][str(cid)] = [nome, '/' + c['url'].rstrip('/').split('/')[-1] if c['url'] else '']
            aprendidas.append('%s (família)' % nome)
        elif raiz(cid) in RAIZES_TIPO:
            t = RAIZES_TIPO[raiz(cid)]
            cats['tipo'][str(cid)] = t
            aprendidas.append('%s (%s)' % (c['nome'], {'A': 'árabe', 'N': 'nicho', 'I': 'importado'}[t]))
        else:
            cats.setdefault('outras', []).append(cid)
            aprendidas.append('%s (não é família nem tipo)' % c['nome'])
    return aprendidas


def modo_atualizar():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import carrossel as CR
    cards = CR.listagem()
    if len(cards) < 200:
        sys.exit('a listagem veio com %d produtos — algo errado na loja; nada foi gravado' % len(cards))
    cats = carrega('categorias.json', None)
    saber = carrega('saber.json', None)
    if not cats or not saber:
        sys.exit('faltam concierge/categorias.json ou concierge/saber.json — rode uma vez o modo "api"')
    aprendidas = aprender_categorias(cards, cats, CR.baixa)
    feed = ler_feed()
    acordes = json.load(open(os.path.join(RAIZ, 'carrossel', 'acordes.json'), encoding='utf-8'))
    carr = json.load(open(os.path.join(RAIZ, 'carrossel', 'base.json'), encoding='utf-8'))
    tipos = {int(k) for k in cats['tipo']}
    no_ar = {pid: c for pid, c in cards.items() if re.match(r'\s*Perfume\b', c.get('t') or '', re.I) and any(int(x) in tipos for x in c['cats'])}
    agora = time.gmtime()
    vez = agora.tm_yday * 8 + agora.tm_hour // 3
    novos = [pid for pid in no_ar if pid not in saber or not saber[pid].get('v')]
    rever = [pid for pid in no_ar if pid not in novos and (int(pid) + vez) % 20 == 0]
    frescos, lidos, falhou, mudou_txt = {}, 0, 0, 0
    avisos = ['categoria nova aprendida pelo menu do site: ' + ', '.join(aprendidas)] if aprendidas else []
    os.makedirs(os.path.join(SAIDA, 'p'), exist_ok=True)
    for pid in novos[:80] + rever[:60]:
        h = CR.baixa('https://www.lojabit.com' + no_ar[pid]['u'] if no_ar[pid]['u'].startswith('/') else no_ar[pid]['u'])
        time.sleep(1.2)
        m = re.search(r'id="descricao"[^>]*>(.*?)</div>\s*</div>\s*</div>', h, flags=re.S)
        desc = m.group(1) if m else ''
        k, v = variacoes_pagina(h)
        if not h or 'Pirâmide olfativa' not in desc or not (v or k) or (re.findall(r'/conta/favorito/(\d+)/adicionar', h) or [''])[0] != pid:
            falhou += 1
            if pid in novos:
                avisos.append('perfume novo ainda sem descrição no padrão ou página não lida: ' + (no_ar[pid].get('t') or pid))
            continue
        lidos += 1
        s, det = aprender(pid, no_ar[pid].get('t') or (saber.get(pid) or {}).get('nome') or '', desc, acordes, carr)
        s['k'], s['v'], s['u'] = k, ({sku: x['id'] for sku, x in v.items()} if v else {k: pid}), no_ar[pid]['u']
        s['cats'] = [int(c) for c in no_ar[pid]['cats']]
        if (saber.get(pid) or {}).get('h') != s['h']:
            mudou_txt += 1
        saber[pid] = s
        det['par_ids'] = [x for x in (carr.get('l', {}).get(pid, {}).get('p') or []) if x != pid][:8]
        grava_json(os.path.join(SAIDA, 'p', pid + '.json'), {a: b for a, b in det.items() if b})
        if v:
            frescos[pid] = v
    for pid in no_ar:                                  # os parecidos mudam quando entra perfume novo: mantém em dia sem reler a página
        arq = os.path.join(SAIDA, 'p', pid + '.json')
        if pid in saber and os.path.exists(arq) and pid not in frescos:
            try:
                det = json.load(open(arq, encoding='utf-8'))
            except Exception:
                continue
            par = [x for x in (carr.get('l', {}).get(pid, {}).get('p') or []) if x != pid][:8]
            if det.get('par_ids', []) != par:
                det['par_ids'] = par
                grava_json(arq, {a: b for a, b in det.items() if b})
    saida, cont = montar(no_ar, saber, cats, feed, acordes, carr, frescos, avisos)
    finaliza(saida, cont, saber, avisos, 'listagem %d produtos · páginas lidas %d (novos %d, releitura %d, falhas %d, texto alterado %d)' % (
        len(cards), lidos, len(novos), len(rever[:60]), falhou, mudou_txt))
    if aprendidas:                                     # só grava depois que a base passou pela trava de segurança
        grava_json(os.path.join(SAIDA, 'categorias.json'), cats, separators=(',', ':'), sort_keys=True)
    try:                                               # cremes, body splash, skincare e relógios (concierge/outros.json)
        import concierge_outros
        concierge_outros.main()
    except BaseException as e:                         # não derruba a rodada dos perfumes
        print('aviso: concierge/outros.json não foi atualizado (%s)' % e)
    try:                                               # kits prontos de decants e frascos (concierge/kits.json)
        import concierge_kits
        concierge_kits.main()
    except BaseException as e:
        print('aviso: concierge/kits.json não foi atualizado (%s)' % e)


def main():
    if len(sys.argv) >= 2 and sys.argv[1] == 'atualizar':
        return modo_atualizar()
    if len(sys.argv) >= 3 and sys.argv[1] == 'api':
        return modo_api(sys.argv[2], '--sem-feed' in sys.argv)
    sys.exit(__doc__)


if __name__ == '__main__':
    main()
