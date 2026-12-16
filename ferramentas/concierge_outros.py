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

16/12/2026 (pedido do Nevander: "vamos fazer todo o trabalho que foi feito nos perfumes para esses produtos também, com todos
os detalhes possíveis, chique demais"):
- concierge/o/<id>.json: a ficha completa de cada relógio, creme e body splash à venda (o concierge baixa só quando o cliente
  abre "Me explica"): tudo o que a página escreveu, organizado por assunto (sensação, notas, como usar, ficha técnica, design,
  dossiê, feito para quê, a marca em N momentos, você sabia, para quem, perguntas frequentes), mais os números do relógio
  (carrossel/relogios.json) e o perfume famoso que o body splash lembra. Frases com réplica/contratipo/inspirado ficam de fora.
- Cada item ganha "tg": as palavras que a pessoa usaria para achá-lo sem saber o nome (mergulho, safira, couro, 40mm, doce,
  baunilha, floral, body mist...). Vão também para concierge/busca_outros.json (pequeno), que a busca do site lê.
- Skincare: os produtos Medicube (o nome começa pela marca) também entram.

Uso: python3 ferramentas/concierge_outros.py        (o concierge.py atualizar chama sozinho no fim)
"""
import html, json, os, re, subprocess, sys, time

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = os.path.join(RAIZ, 'concierge')
LOJA = 'https://www.lojabit.com'
TIPOS = [(r'^Creme (Facial|Coreano)|^T[ôo]nico|^M[áa]scara Facial|^S[ée]rum|^Ess[êe]ncia|^Patch|^Medicube', 'pele'),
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


# ---------------- descrição organizada por assunto (16/12/2026) ----------------
def frases_ok(t):
    """Tira as frases com palavras que o concierge nunca usa (réplica, contratipo, inspirado...)."""
    t = re.sub(r'\s+([,.;:!?])', r'\1', t or '')
    fr = re.split(r'(?<=[.!?])\s+', t)
    return ' '.join(f for f in fr if f and not PROIBIDO.search(f) and not re.match(r'Veja (todos|tamb)', f)).strip()


def secoes_desc(desc):
    """[(título do h3, [blocos])], cada bloco: ('p', texto) | ('kv', chave, valor) | ('li', texto) | ('qa', pergunta, resposta).
    O que vem antes do 1º h3 entra com título '' (o h2 fica de fora: é o título chamativo)."""
    desc = re.sub(r'<h2[^>]*>.*?</h2>', '', desc or '', count=1, flags=re.S)
    partes = re.split(r'<h3[^>]*>(.*?)</h3>', desc, flags=re.S)
    out = [('', partes[0])] + [(texto(partes[i]), partes[i + 1]) for i in range(1, len(partes) - 1, 2)]
    res = []
    for tit, corpo in out:
        bl = []
        for m in re.finditer(r'<p[^>]*>(.*?)</p>|<li[^>]*>(.*?)</li>', corpo, re.S):
            if m.group(1) is not None:
                q = re.match(r'\s*<strong>(.*?)</strong>\s*(?:<br\s*/?>)\s*(.*)$', m.group(1), re.S)
                if q and texto(q.group(1)).endswith('?'):
                    bl.append(('qa', texto(q.group(1)), texto(q.group(2))))
                    continue
                k = re.match(r'\s*<strong>(.*?)</strong>\s*(.*)$', m.group(1), re.S)
                if k and len(texto(k.group(1))) <= 60 and texto(k.group(2)):
                    bl.append(('kv', texto(k.group(1)).rstrip(':').strip(), texto(k.group(2))))
                    continue
                t = texto(m.group(1))
                if t:
                    bl.append(('p', t))
            else:
                k = re.match(r'\s*<strong>(.*?)</strong>\s*(.*)$', m.group(2), re.S)
                if k and texto(k.group(2)):
                    bl.append(('kv', texto(k.group(1)).rstrip(':').strip(), texto(k.group(2))))
                elif texto(m.group(2)):
                    bl.append(('li', texto(m.group(2))))
        if bl:
            res.append((tit, bl))
    return res


def pagina(url):
    h = baixa(LOJA + url)
    if not h:
        return None
    pid = (re.findall(r'/conta/favorito/(\d+)/adicionar', h) or [''])[0]
    nome = texto((re.search(r'<h1 class="nome-produto[^"]*"[^>]*>(.*?)</h1>', h, re.S) or [None, ''])[1])
    if not pid or not nome:
        return None
    m = re.search(r'id="descricao"[^>]*>(.*?)</div>\s*</div>\s*</div>', h, re.S)
    desc = m.group(1) if m else ''
    return {'h': h, 'pid': pid, 'nome': nome, 'desc': desc, 'h2': texto((re.search(r'<h2[^>]*>(.*?)</h2>', desc, re.S) or [None, ''])[1])}


def lembra_de(desc, base_por_nome):
    """Body splash/creme que a página compara com um perfume famoso: {'n': nome, 'm': marca, 'i': id na loja, 'u': página de parecidos}."""
    m = re.search(r'<h3>[^<]*(?:inspirad|parecid|lembra)[^<]*</h3>(.*?)(?=<h3>|$)', desc, re.S | re.I)
    if not m:
        return None
    c = m.group(1)
    q = re.search(r"<strong>([^<]{2,40})</strong>\s*,?\s*d[aoe]\s+([A-ZÁ-Ú][\w'’&. -]{1,30}?)(?=[,.;])", c)
    if not q:
        return None
    nm, mk = texto(q.group(1)), texto(q.group(2))
    r = {'n': nm, 'm': mk}
    i = base_por_nome.get((C(nm), C(mk)))
    if i:
        r['i'] = i
    u = re.search(r'href="https://www\.lojabit\.com(/perfumes-parecidos-com-[^"#?]+)"', c)
    if u:
        r['u'] = u.group(1)
    return r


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
         'para': '' if PROIBIDO.search(para) else para, 'uso': '' if PROIBIDO.search(uso) else uso, 'perf': perf[:2],
         '_sec': secoes_desc(desc), '_h2': h2, '_lem': lembra_de(desc, base_por_nome)}
    return {k: v for k, v in r.items() if v not in ('', [], None)}


def ler_relogio(url):
    """Página de um relógio: só a descrição organizada (a ficha em números vem de carrossel/relogios.json)."""
    pg = pagina(url)
    if not pg:
        return None
    return {'i': pg['pid'], '_sec': secoes_desc(pg['desc']), '_h2': pg['h2']}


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
        x = {'i': str(r['id']), 't': 'relogio', 'n': r['n'], 'm': r.get('mk', ''), 'u': r['u'], 'p': r['p'], 'disp': 1,
             'f': re.sub(r'^https://cdn\.awsli\.com\.br/[^/]+', '', r.get('f', '')),
             'g': g, 'mov': r.get('tipo', ''), 'diam': r.get('diam'), 'agua': r.get('agua'), 'vidro': r.get('vidro', ''), 'pul': r.get('pul', ''),
             'ct': r.get('ct', ''), 'oi': r.get('oi', ''), 'oc': r.get('oc', ''), 'orig': r.get('orig', ''),
             # 16/12/2026: a ficha em números, para o concierge e a busca
             'esp': r.get('esp'), 'l2l': r.get('l2l'), 'res': r.get('res'), 'freq': r.get('freq'), 'peso': r.get('peso'),
             'mat': r.get('mat', ''), 'fn': r.get('fn', ''), 'cor': r.get('cor', ''), 'vd': r.get('vd', ''), 'vt': r.get('vt')}
        out.append({k: v for k, v in x.items() if v not in ('', None, [])})
    return out


# ---------------- ficha completa (concierge/o/<id>.json) e palavras de busca (16/12/2026) ----------------
ASSUNTOS = [  # (chave, regex do título do h3)
    ('sens', r'^Qual (é )?a sensa'), ('notas', r'^Notas'), ('uso', r'^Como usar|^Modo de usar'), ('ficha', r'^Ficha t'),
    ('casa', r'^Conhe[çc]a'), ('vs', r'^Voc[êe] sabia'), ('faq', r'^Perguntas'), ('lembra', r'inspirad|parecid|lembra'),
    ('dest', r'^Destaques'), ('feito', r'^Feito para'), ('marca', r'em \d+ momentos'), ('dossie', r'^O dossi'),
    ('quem', r'^Para quem'), ('ben', r'^Benef'), ('ing', r'^Ingredientes'), ('cuid', r'^Cuidados'), ('resumo', r'^Em resumo'),
    ('fora', r'^Por que comprar|^Garantia|^Envio|^Formas de pagamento'),
]


def assunto(tit):
    for k, rx in ASSUNTOS:
        if re.search(rx, tit or '', re.I):
            return k
    return 'des' if tit else 'ab'


def detalhe(x, pag):
    """A ficha completa que o concierge mostra em "Me explica". Só texto da própria página (sem as frases proibidas)."""
    d = {k: x[k] for k in ('i', 't', 'n', 'm', 'u', 'p', 'f') if k in x}
    h2 = (pag or {}).get('_h2', '')
    if h2 and not PROIBIDO.search(h2):
        d['tit'] = h2
    des = []
    for tit, bl in (pag or {}).get('_sec', []):
        k = assunto(tit)
        if k == 'fora':
            continue
        ps = [frases_ok(b[1]) for b in bl if b[0] == 'p']
        ps = [t for t in ps if t]
        kv = [[b[1], frases_ok(b[2])] for b in bl if b[0] == 'kv' and frases_ok(b[2]) and not PROIBIDO.search(b[1])]
        li = [frases_ok(b[1]) for b in bl if b[0] == 'li' and frases_ok(b[1])]
        qa = [[b[1], frases_ok(b[2])] for b in bl if b[0] == 'qa' and frases_ok(b[2]) and not PROIBIDO.search(b[1])]
        if k == 'ab':
            d['ab'] = ps[:3]
        elif k in ('sens', 'uso', 'casa', 'dossie', 'quem', 'resumo', 'cuid'):
            if ps or li or kv:
                d[k] = ps + li + ['%s: %s' % (a, b) for a, b in kv]
                if k == 'casa':
                    d['casaT'] = re.sub(r'^Conhe[çc]a (a |o )?', '', tit).strip()
                if k == 'dossie':
                    d['dossieT'] = tit
        elif k in ('notas', 'ficha'):
            d[k] = kv + [['', t] for t in li + ps]
        elif k in ('vs', 'feito'):
            if k == 'feito' and ps:
                d['feitoP'] = ps[0]
            d[k] = kv + [['', t] for t in li] + ([] if k == 'feito' else [['', t] for t in ps])
        elif k == 'marca':
            d['marca'] = {'t': tit, 'p': ps[:1], 'l': kv}
        elif k == 'faq':
            d['faq'] = qa[:6]
        elif k in ('dest', 'ben', 'ing'):
            d[k] = li + ['%s: %s' % (a, b) if a else b for a, b in kv]
        elif k == 'lembra':
            if ps:
                d['lembraP'] = ps
        elif k == 'des' and (ps or li):
            des.append([tit, ps + li])
    if des:
        d['des'] = des[:3]
    if pag and pag.get('_lem'):
        d['lembra'] = pag['_lem']
    for k in ('perf', 'g', 'mov', 'diam', 'esp', 'l2l', 'agua', 'res', 'freq', 'peso', 'vidro', 'mat', 'pul', 'fn',
              'cor', 'orig', 'ct', 'oi', 'oc', 'vd', 'vt', 'casa'):
        if x.get(k) not in (None, '', []) and k not in d:
            d[k if k != 'casa' else 'casa1'] = x[k]
    return {k: v for k, v in d.items() if v not in (None, '', [], {})}


def C2(x):
    return re.sub(r'[^a-z0-9 ]+', ' ', C(x)).strip()


STOP_TG = {'de', 'da', 'do', 'das', 'dos', 'com', 'e', 'a', 'o', 'as', 'os', 'para', 'notas', 'nota', 'acorde', 'acordes', 'em', 'um', 'uma',
           'no', 'na', 'nos', 'nas', 'ao', 'aos', 'toque', 'toques', 'sua', 'seu', 'mais', 'muito', 'bem'}
STOP_TG2 = {'abertura', 'fundo', 'coracao', 'topo', 'saida', 'suave', 'suaves', 'leves', 'macio', 'macia', 'cremoso', 'cremosos', 'cremosas',
            'brilhante', 'moderna', 'modernas', 'moderno', 'delicado', 'delicada', 'delicadas', 'doces', 'frescas', 'fresca', 'quente', 'quentes'}


FAMILIAS = [  # família do cheiro (cremes e body splash) pelas notas e pela fragrância que a loja escreveu
    ('doce', r'doce|gourmand|caramel|chocolate|pralin|a[çc][úu]car|algod[ãa]o.doce|\bmel\b|marshmallow|sobremesa|baunilh|cupcake|bolo|confeit'),
    ('baunilha', r'baunilh|vanil'), ('floral', r'flor|rosa|jasmim|pe[ôo]nia|orqu[íi]dea|l[íi]rio|tuberosa|ylang|magn[óo]lia|fr[ée]sia|gard[êe]nia|violeta|[íi]ris|heliotr'),
    ('frutado', r'frut|morango|\bpera\b|\bma[çc][ãa]\b|p[êe]ssego|cereja|manga|coco|abacaxi|framboesa|maracuj|lichia|cassis|groselha|amora|mel[ãa]o|melancia|ameixa'),
    ('citrico', r'c[íi]tric|lim[ãa]o|laranja|bergamota|tangerina|mandarina|grapefruit|toranja|yuzu'),
    ('fresco', r'fresc|aqu[áa]tic|marinh|\bmenta|hortel|\bverde|\bch[áa]\b|brisa|ozon|\blimp'),
    ('amadeirado', r'madeir|amadeirad|s[âa]ndalo|cedro|vetiver|patchouli'), ('ambar', r'[âa]mbar|ambarad|oriental|especiad|canela|a[çc]afr[ãa]o|incenso'),
    ('almiscarado', r'alm[íi]scar|musk'), ('atalcado', r'talco|atalcad'), ('oud', r'\boud\b'), ('cafe', r'caf[ée]'),
]


def palavras_busca(x, det):
    """O que a pessoa digitaria para achar o produto sem saber o nome (sem acento, minúsculas, sem repetir o nome)."""
    w = []
    t = x.get('t')
    if t == 'relogio':
        w += {'auto': ['automatico', 'mecanico', 'automatic'], 'manual': ['corda', 'manual', 'mecanico'], 'quartzo': ['quartzo', 'pilha', 'bateria'],
              'solar': ['solar', 'luz', 'energia solar']}.get(x.get('mov'), [])
        CT = {'m': 'mergulho mergulhador diver submarino esportivo', 'c': 'campo militar field aventura', 'k': 'cronografo cronometro chrono esportivo',
              'g': 'gmt fuso viagem viajante', 's': 'social classico executivo elegante formal', 'i': 'integrado esportivo elegante', 'd': 'dia a dia casual'}
        for c in x.get('ct', ''):
            w += CT.get(c, '').split()
        OC = {'t': 'trabalho escritorio', 'n': 'terno casamento evento formatura', 'd': 'diario', 'v': 'viagem', 'p': 'praia piscina natacao nadar',
              'e': 'esporte academia treino corrida', 'r': 'trilha aventura', 'j': 'noite jantar festa'}
        for c in x.get('oi', '') + x.get('oc', ''):
            w += OC.get(c, '').split()
        fn = x.get('fn', '')
        w += (['cronografo'] if 'c' in fn else []) + (['gmt'] if 'g' in fn else []) + (['dia', 'semana', 'calendario'] if 'd' in fn else []) + \
             (['data', 'calendario'] if 't' in fn else []) + (['luminoso', 'lume', 'brilha', 'escuro'] if 'l' in fn else []) + \
             (['fundo', 'transparente', 'exibicao'] if 'f' in fn else [])
        w += {'safira': ['safira', 'vidro de safira'], 'mineral': ['mineral'], 'hardlex': ['hardlex'], 'acrilico': ['acrilico']}.get(x.get('vidro'), [])
        w += {'aco': ['aco', 'inox'], 'titanio': ['titanio', 'leve'], 'latao': ['latao'], 'bronze': ['bronze']}.get(x.get('mat'), [])
        w += {'couro': ['couro'], 'metal': ['aco', 'metal', 'bracelete'], 'borracha': ['borracha', 'silicone'], 'tecido': ['tecido', 'nato', 'nylon']}.get(x.get('pul'), [])
        cor = x.get('cor', '')
        w += {'azul-gelo': ['azul', 'gelo', 'ice blue'], 'prata': ['prata', 'prateado', 'branco'], 'prateado': ['prata', 'prateado'],
              'champanhe': ['champanhe', 'dourado'], 'dourado': ['dourado', 'ouro']}.get(cor, [cor] if cor else [])
        w += {'japones': ['japones', 'japao'], 'suico': ['suico', 'suica']}.get(x.get('orig'), [])
        dm = x.get('diam')
        if dm:
            w += ['%gmm' % dm]
            w += ['pequeno', 'discreto'] if dm <= 38 else ['medio'] if dm < 42 else ['grande']
        ag = x.get('agua') or 0
        if ag:
            w += ['%dm' % ag, '%datm' % round(ag / 10), '%dbar' % round(ag / 10), 'prova dagua']
        if (x.get('res') or 0) >= 70:
            w += ['%d horas' % x['res'], 'reserva']
        if x.get('vd'):
            w += ['video']
    else:
        w += {'creme': ['creme', 'hidratante', 'hidratacao', 'corporal', 'pele macia', 'perfumado'],
              'body': ['body splash', 'body mist', 'splash', 'bruma', 'nevoa', 'spray corporal', 'colonia', 'leve', 'refrescante'],
              'pele': ['skincare', 'skin care', 'coreano', 'k beauty', 'pele', 'rosto', 'facial']}.get(t, [])
        txt = ' '.join([x.get('sub', ''), x.get('fr', ''), ' '.join(x.get('nt', []))])
        for k, rx in (FAMILIAS if t in ('creme', 'body') else []):
            if re.search(rx, txt, re.I):
                w.append(k)
        if t == 'pele':
            w += [x.get('at', ''), ' '.join(x.get('ben', [])[:3])]
        for n in x.get('nt', []):
            w += [p for p in re.split(r',| e |;', n) if p.strip()]
        lem = det.get('lembra')
        if lem:
            w += [lem['n'], lem.get('m', '')]
        q = C(x.get('quem', '') + ' ' + x.get('n', ''))
        if re.search(r'\bhomens?\b|masculin|pour homme|\bele\b', q):
            w += ['masculino', 'homem']
        if re.search(r'\bmulher(es)?\b|feminin|\bela\b', q):
            w += ['feminino', 'mulher']
    nome = set(C2(x.get('n', '') + ' ' + x.get('m', '')).split())
    out = []
    for p in w:
        for q in C2(p).split():
            if len(q) >= 2 and q not in nome and q not in out and q not in STOP_TG and (t == 'relogio' or q not in STOP_TG2):
                out.append(q)
    return ' '.join(out)


def main():
    base = json.load(open(os.path.join(SAIDA, 'base.json'), encoding='utf-8'))
    por_nome = {}
    for p in base['itens']:                    # (nome, marca) e só o nome quando ele é único na loja
        por_nome[(C(p['n']), C(p['m']))] = p['i']
        por_nome[(C(p['n']), '')] = p['i'] if (C(p['n']), '') not in por_nome else None
    sm = baixa(LOJA + '/sitemap/product-1.xml')
    urls = [u for u in re.findall(r'<loc>https://www\.lojabit\.com(/[^<]+)</loc>', sm) if re.match(r'/(creme|body-splash|tonico|mascara|serum|locao|patch)', u)]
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
        if not c or agora - c.get('_t', 0) > 3 * 86400 or '_sec' not in c:
            r = ler(u, por_nome)
            time.sleep(1.0)
            lidos += 1
            if r is None:
                continue
            r['_t'] = agora
            cache[u] = c = r
        if c.get('disp') and c.get('t') and c.get('p'):
            itens_.append({k: v for k, v in c.items() if not k.startswith('_')})
            PAG[c['i']] = c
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
    for x in rel:                              # página de cada relógio à venda (design, dossiê, a marca em N momentos...)
        u = 'rel:' + x['u']
        c = cache.get(u)
        if not c or agora - c.get('_t', 0) > 3 * 86400:
            r = ler_relogio(x['u'])
            time.sleep(1.0)
            lidos += 1
            if r is None:
                continue
            r['_t'] = agora
            cache[u] = c = r
        PAG[x['i']] = c
        q = [b[1] for t_, bl in c.get('_sec', []) if assunto(t_) == 'quem' for b in bl if b[0] == 'p']
        if q and not x.get('quem'):
            x['quem'] = re.split(r'(?<=[.!?])\s', frases_ok(q[0]))[0][:200]
        h2 = c.get('_h2', '')
        if ':' in h2 and not PROIBIDO.search(h2):
            x['sub'] = h2.split(':', 1)[1].strip()[:140]
    for u in list(cache):
        if u not in urls and not (u.startswith('rel:') and any(u == 'rel:' + x['u'] for x in rel)):
            del cache[u]
    json.dump(cache, open(cache_arq, 'w', encoding='utf-8'), ensure_ascii=False)
    todos = itens_ + rel
    # ficha completa de cada um (concierge/o/<id>.json) + palavras de busca
    pasta = os.path.join(SAIDA, 'o')
    os.makedirs(pasta, exist_ok=True)
    feitos = set()
    for x in todos:
        det = detalhe(x, PAG.get(x['i']))
        x['tg'] = palavras_busca(x, det)
        if det.get('lembra'):
            x['lem'] = det['lembra']['n']
        arq = os.path.join(pasta, x['i'] + '.json')
        novo = json.dumps(det, ensure_ascii=False, separators=(',', ':'))
        if not os.path.exists(arq) or open(arq, encoding='utf-8').read() != novo:
            open(arq, 'w', encoding='utf-8').write(novo)
        feitos.add(x['i'] + '.json')
    for f in os.listdir(pasta):                # produto que saiu de venda: a ficha sai junto
        if f.endswith('.json') and f not in feitos:
            os.remove(os.path.join(pasta, f))
    # o mesmo cheiro em outro formato (creme <-> body splash da mesma fragrância)
    for x in todos:
        if x['t'] in ('creme', 'body') and x.get('perf'):
            par = [y['i'] for y in todos if y is not x and y['t'] in ('creme', 'body') and set(y.get('perf') or []) & set(x['perf'])]
            if par:
                x['par'] = par[:2]
    out = {'v': 1, 'gerado': time.strftime('%Y-%m-%d %H:%M'), 'itens': todos}
    tmp = os.path.join(SAIDA, 'outros.json.tmp')
    json.dump(out, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    os.replace(tmp, os.path.join(SAIDA, 'outros.json'))
    # a busca do site lê só isto: endereço do produto (sem a barra) -> [palavras que valem sempre, palavras que só valem quando a
    # busca diz o tipo do produto]. "mergulho", "safira", "gmt", "40mm" só existem em relógio: valem sempre. "noite", "azul",
    # "couro", "doce", "baunilha" também servem para perfume: só contam com "relógio", "creme", "body splash"... na busca.
    def separa(x):
        if x['t'] != 'relogio':
            return ['', x['tg']]
        f, c = [], []
        for w in x['tg'].split():
            (f if REL_FORTE.match(w) else c).append(w)
        return [' '.join(f), ' '.join(c)]
    bus = {'v': 2, 'gerado': out['gerado'], 't': {x['u'].lstrip('/'): separa(x) for x in todos if x.get('tg')}}
    tmp = os.path.join(SAIDA, 'busca_outros.json.tmp')
    json.dump(bus, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    os.replace(tmp, os.path.join(SAIDA, 'busca_outros.json'))
    cont = {}
    for x in out['itens']:
        cont[x['t']] = cont.get(x['t'], 0) + 1
    print('outros.json: %s · páginas lidas agora %d · com perfume da mesma fragrância %d · fichas completas %d' % (
        ', '.join('%s %d' % kv for kv in sorted(cont.items())), lidos, sum(1 for x in itens_ if x.get('perf')), len(feitos)))


PAG = {}
REL_FORTE = re.compile(r'^(mergulho|mergulhador|diver|submarino|cronografo|cronometro|chrono|gmt|fuso|safira|mecanico|automatic|automatico|quartzo|solar|'
                       r'titanio|inox|bracelete|nato|nylon|hardlex|mineral|acrilico|japones|suico|suica|luminoso|lume|exibicao|reserva|calendario|'
                       r'\d+(mm|m|atm|bar)|militar|field)$')


if __name__ == '__main__':
    main()
