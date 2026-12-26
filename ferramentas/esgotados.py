#!/usr/bin/env python3
"""Produto que acabou não some do Google (26/12/2026, pedido do Nevander).

ACABOU: em vez de "página não encontrada", a página fica no ar como esgotada, FORA das listas do site:
  1. guarda como o produto estava (categorias, tamanhos, estoque) em ferramentas/esgotados.json;
  2. põe estoque gerenciado = 0 / indisponível no produto e em todos os tamanhos (não dá para comprar);
  3. tira das categorias (some da home, dos menus, dos filtros e das páginas de parecidos; continua na busca por nome e no Google);
  4. põe no alto da descrição o bloco "esgotou: o que levar no lugar", com até 4 perfumes À VENDA: primeiro os parecidos diretos
     (linha "Parece com" e páginas "Perfumes parecidos com"), depois os do mesmo estilo (acordes, notas, família, público e preço);
  5. ativa e confere a página pública: tem de abrir, dizer "Indisponível" e não ter nada à venda. Se não conferir, desativa de novo.
  O bloco "Na mesma pegada, pronto para enviar" (v2) e o "avise-me" da loja aparecem sozinhos na página esgotada.
VOLTOU: tira o bloco, devolve categorias e estoque sem gerenciar (regra da loja desde 02/12/2026).

A rodada diária (--rodada) descobre sozinha:
  - acabou = estava à venda na última rodada e foi desativado no painel (o Nevander desativa como sempre fez);
  - voltou = produto da lista de esgotados que ganhou estoque, ou parou de gerenciar estoque, em algum tamanho ativo;
  - troca = perfume indicado no bloco que saiu de venda: refaz o bloco.
Nunca apaga produto, nunca mexe em nome, link, preço ou foto. Excluir de vez é só pelo painel, com o ok do Nevander.
Para um produto desativado ficar mesmo fora do ar, ponha o id em "nao_mexer" no esgotados.json.

Uso (raiz do repositório, token em ~/.lb/li_token; sem --gravar só mostra):
  python3 ferramentas/esgotados.py --rodada [--gravar]
  python3 ferramentas/esgotados.py --esgotar ID [ID ...] [--gravar]
  python3 ferramentas/esgotados.py --voltou ID [ID ...] [--gravar]
  python3 ferramentas/esgotados.py --mostrar ID          # só o bloco de parecidos
  python3 ferramentas/esgotados.py --trazer N [--gravar] # põe no ar como esgotados os N próximos antigos da fila que já estão no padrão
  python3 ferramentas/esgotados.py --fila N              # os N próximos da fila que ainda precisam de texto (ordem do Google)
"""
import datetime, html, json, os, re, subprocess, sys, time, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guias_produtos import _api

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
ARQ, FILA = os.environ.get('ESG_ARQ') or os.path.join(AQUI, 'esgotados.json'), os.path.join(AQUI, 'esgotados_fila.json')
LOJA = 'https://www.lojabit.com'
UA = 'Mozilla/5.0 (LOJABIT vigia; +https://www.lojabit.com)'
INI, FIM = '<!-- lb-esgotado -->', '<!-- /lb-esgotado -->'
BLOCO = re.compile(re.escape(INI) + r'[\s\S]*?' + re.escape(FIM) + r'\s*')
MAX_RODADA = 25          # mais que isso de uma vez é sinal de problema (API fora, desativação em massa): só avisa
HOJE = datetime.date.today().isoformat()


def sa(t):
    t = unicodedata.normalize('NFD', html.unescape(t or '').lower())
    return ''.join(c for c in t if not unicodedata.combining(c)).strip()


def junta(t):
    return re.sub(r'(?<=[a-z]) (?=\d)', '', sa(t))          # "Torino 21" = "Torino21"


def ler_json(p, padrao):
    try:
        return json.load(open(p, encoding='utf-8'))
    except OSError:
        return padrao


def salvar(b):
    json.dump(b, open(ARQ, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


class Loja:
    def __init__(self):
        self.req = _api()

    _c = {}

    def lote(self, tipo, ids):
        """Lê de 50 em 50 e guarda: a rodada com centenas de esgotados cai de mais de uma hora para poucos minutos."""
        ids = list(ids)
        for k in range(0, len(ids), 50):
            for o in self.get('/%s/set/%s' % (tipo, ';'.join(ids[k:k + 50]))).get('objects') or []:
                self._c['/%s/%s' % (tipo, str(o.get('produto') or o['id']).rstrip('/').split('/')[-1])] = o

    def get(self, k):
        if k in self._c:
            return self._c[k]
        c, t = self.req('GET', k)
        if c != 200:
            raise RuntimeError('leitura de %s: %s' % (k, c))
        return json.loads(t)

    def put(self, k, corpo):
        self._c.pop(k, None)                                                 # o que foi gravado é lido de novo
        c, t = self.req('PUT', k, corpo)
        if c != 200:
            raise RuntimeError('gravação de %s: %s %s' % (k, c, t[:150]))

    def filhos(self, p):
        return [str(f).rstrip('/').split('/')[-1] for f in (p.get('filhos') or [])]

    def disponivel(self, pid):
        e = self.get('/produto_estoque/%s' % pid)
        return not e.get('gerenciado') or float(e.get('quantidade') or 0) > 0

    _at = None

    def ativos(self):
        from concierge_baixar import tudo
        self._at = self._at or {str(p['id']): p for p in tudo('/produto', '&ativo=true') if p.get('nome') and not p.get('removido')}
        return self._at


# ---------------------------------------------------------------- parecidos
def lista(xs):
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' e ' + xs[-1]


class Parecidos:
    def __init__(self, ativos):
        b = json.load(open(os.path.join(RAIZ, 'concierge', 'base.json'), encoding='utf-8'))
        self.itens = []
        # o que a página de cada perfume à venda diz que ele lembra ("Parece com" + "é inspirado em qual perfume?")
        lembra = {i: self.comparado(p.get('descricao_completa') or '') for i, p in ativos.items()}
        for x in b['itens']:
            fr = [s for s in x['s'] if not s[2]]
            if not fr or x['i'] not in ativos:
                continue
            self.itens.append({'i': x['i'], 'n': x['n'], 'm': x['m'], 't': x['t'], 'g': x['g'], 'u': x['u'], 'pr': min(s[1] for s in fr),
                               'ac': {b['ac'][a]: f for a, f in x['a']}, 'nt': [[b['nl'][k] for k in c] for c in x['nt']],
                               'fa': [b['fam'][k][1] for k in x['fa']], 'x': x.get('x') or 3, 'c': x.get('c') or '', 'lembra': lembra.get(x['i'], '')})
        self.acordes = json.load(open(os.path.join(RAIZ, 'carrossel', 'acordes.json'), encoding='utf-8'))
        self.paginas = json.load(open(os.path.join(RAIZ, 'carrossel', 'paginas.json'), encoding='utf-8'))
        self.marcas = sorted({sa(v.get('m')) for v in self.acordes.values() if v.get('m')} | {sa(q['m']) for q in self.itens}, key=len, reverse=True)

    @staticmethod
    def comparado(d):
        partes = re.findall(r'<strong>\s*Parece com:?\s*</strong>([\s\S]*?)</li>', d)
        partes += re.findall(r'<h3>[^<]*(?:parece|inspirad)[^<]*\?</h3>\s*<p>([\s\S]*?)</p>', d, re.I)
        partes += re.findall(r'<strong>([^<]*parecido com[^<]*\?)</strong>', d, re.I)
        return junta(re.sub('<[^>]+>', ' ', ' '.join(partes)))

    def marca(self, p):
        a = self.acordes.get(str(p['id']), {})
        n = sa(p['nome'])
        return a.get('m') or next((m for m in self.marcas if len(m) > 2 and re.search(r'\b%s\b' % re.escape(m), n)), '')

    def nome(self, p):
        a = self.acordes.get(str(p['id']), {})
        if a.get('c'):
            return a['c']
        n = curto(p['nome'])
        for m in self.marcas:                                   # "Byredo Bal d'Afrique" -> "Bal d'Afrique"
            if len(m) > 2 and sa(n).startswith(m + ' ') and len(sa(n)) == len(n):
                return n[len(m) + 1:].strip() or n
        return n

    def perfil(self, p, preco=0):
        d = BLOCO.sub('', p.get('descricao_completa') or '')
        nt = [[], [], []]
        ac = {a: f for a, f in (self.acordes.get(str(p['id']), {}).get('a') or [])[:6]}
        g = ''
        for li in re.findall(r'<li>([\s\S]*?)</li>', d):
            m = re.match(r'\s*<strong>([\s\S]*?)</strong>([\s\S]*)', li)
            if not m:
                continue
            k, v = sa(re.sub('<[^>]+>', '', m.group(1))), html.unescape(re.sub('<[^>]+>', '', m.group(2))).strip(' .:\n\t')
            it = [y.strip().lower() for y in re.split(r',\s*|\s+e\s+', v) if y.strip() and len(y.strip()) < 40]
            if re.search(r'notas de (topo|saida)', k): nt[0] = it
            elif re.search(r'notas de coracao', k): nt[1] = it
            elif re.search(r'notas de (fundo|base)', k): nt[2] = it
            elif 'acordes principais' in k and not ac: ac = {a: max(40, 100 - i * 12) for i, a in enumerate(it)}
            elif 'para quem' in k or 'o que e' in k:
                t = sa(v)
                g = g or ('U' if re.search('compartilh|unissex', t) else 'M' if 'masculin' in t else 'F' if 'feminin' in t else '')
        est = re.search(r'Estilo olfativo:([\s\S]*?)</p>', d)
        fa = re.findall(r'href="(?:https://www\.lojabit\.com)?(/[^"]+)"', est.group(1)) if est else []
        n = p['nome']
        t = 'A' if re.match(r'Perfume [ÁA]rabe', n, re.I) else 'N' if re.match(r'Perfume de Nicho', n, re.I) else 'I'
        # "Com que perfume o X parece?": os links de lá já foram escolhidos por quem escreveu; só vira "parecido direto" se a frase disser que parece
        sec = ' '.join(re.findall(r'<h3>Com que perfume [^<]*parece\?</h3>\s*<p>([\s\S]*?)</p>', d))
        ligados = {u.replace('https://www.lojabit.com', '').rstrip('/') for u in re.findall(r'href="([^"]+)"', sec)}
        txt = d
        for f in re.split(r'(?<=\.)\s+(?=[A-ZÀ-Ý])', sec) if sec else []:
            if not re.search(r'lembra|parecid[oa] com o|inspir|mesma família|primo|parente', f, re.I): txt = txt.replace(f, ' ')
        direto = self.comparado(txt)
        grupo = set()
        for pg in self.paginas:
            if str(p['id']) in pg['produtos'] or str(p['id']) in pg.get('original', []):
                grupo |= set(map(str, pg['produtos'][:12])) | set(map(str, pg.get('original', [])))
        return {'i': str(p['id']), 'nt': nt, 'ac': ac, 'g': g, 'fa': fa, 't': t, 'pr': preco, 'direto': direto, 'ligados': ligados, 'grupo': grupo, 'nome': junta(self.nome(p)), 'marca': self.marca(p)}

    @staticmethod
    def _mesma(a, b):
        a, b = sa(a), sa(b)
        return a == b or (len(a) > 4 and len(b) > 4 and (a in b or b in a))

    @staticmethod
    def _cita(texto, nome, marca):
        """O texto cita o perfume pelo nome E pela marca (senão "L'Homme" casaria com "La Nuit de L'Homme")?"""
        m = [w for w in re.findall(r'[a-z]+', sa(marca)) if len(w) > 3 and w not in ('parfums', 'paris', 'maison', 'perfumes')] or [sa(marca)]
        return len(nome) > 3 and bool(re.search(r'\b%s\b' % re.escape(nome), texto)) and any(w and w in texto for w in m)

    def _notas(self, f, q):
        W, tot, ok = (1, 1.5, 2), 0, 0
        for ci, cam in enumerate(f['nt']):
            for n in cam:
                tot += W[ci]
                ok += W[ci] * max([0] + [1 if cj == ci else .7 for cj, c in enumerate(q['nt']) for m in c if self._mesma(n, m)])
        return ok / tot if tot else 0

    def escolher(self, f, n=4):
        """Até n perfumes à venda: [(item, 'direto'|'estilo', notas em comum)]. Vazio se não há dado para comparar com segurança."""
        if not f['ac'] and not any(f['nt']):
            return []
        L = []
        for q in self.itens:
            if q['i'] == f['i'] or (f['g'] in 'MF' and f['g'] and q['g'] in ('M', 'F') and q['g'] != f['g']):
                continue
            nt = self._notas(f, q)
            if f['ac']:
                ks = set(f['ac']) | set(q['ac'])
                mx = sum(max(f['ac'].get(k, 0), q['ac'].get(k, 0)) for k in ks)
                s = 60 * (sum(min(f['ac'].get(k, 0), q['ac'].get(k, 0)) for k in ks) / mx if mx else 0) + 30 * nt
            else:
                s = 80 * nt
            if f['fa'] and q['fa']:
                s += (8 if f['fa'][0] == q['fa'][0] else 0) + 2 * len(set(f['fa'][:3]) & set(q['fa']))
            s += 3 * (q['t'] == f['t']) + 3 * (bool(f['g']) and q['g'] == f['g']) + q['x'] * .5
            if f['pr']:
                r = q['pr'] / f['pr']; s -= 25 if r > 1.8 else 8 if r > 1.35 else 0
            nome = junta(q['n'])
            direto = self._cita(f['direto'], nome, q['m']) or self._cita(q['lembra'], f['nome'], f['marca'])
            if direto: s += 60
            elif q['u'].rstrip('/') in f.get('ligados', ()): s += 50
            elif q['i'] in f['grupo']: s += 20
            L.append((s, q, 'direto' if direto else 'casa' if sa(q['m']) == sa(f['marca']) else 'estilo'))
        L.sort(key=lambda x: -x[0])
        out, marcas, nomes = [], {}, set()
        for s, q, tipo in L:
            if s < 22 or len(out) >= n:
                break
            if marcas.get(q['m'], 0) >= 2 and tipo != 'direto':      # não deixa a mesma marca tomar o bloco
                continue
            if sa(q['n']) in nomes:                                 # mesmo perfume em outra concentração: um só
                continue
            nomes.add(sa(q['n'])); marcas[q['m']] = marcas.get(q['m'], 0) + 1
            com = []
            for ci in (2, 1, 0):
                for x in f['nt'][ci]:
                    if len(com) < 3 and any(self._mesma(x, m) for c in q['nt'] for m in c) and not any(self._mesma(x, y) for y in com):
                        com.append(x)
            if not com:
                com = [k for k in f['ac'] if q['ac'].get(k, 0) >= 40][:2]
            out.append((q, tipo, com))
        return out


def curto(nome):
    n = re.sub(r'\s+–\s+.*$', '', nome)
    if re.match('Rel[oó]gio', n, re.I):                          # "Relógio Masculino Seiko 5 Sports GMT Automático 39mm ..." -> "Seiko 5 Sports GMT"
        return re.split(r'\s+(?:Edição|Automático|Quartzo|Solar|Eco-Drive|Cronógrafo|Corda|\d+(?:[.,]\d+)?\s*mm)\b', re.sub(r'^Rel[oó]gio\s+(Masculino|Feminino|Unissex)?\s*', '', n, flags=re.I))[0].strip() or n
    n = re.sub(r'^(Perfume\s+(?:[ÁA]rabe|de\s+Nicho|Importado)?|Kit\s+Perfume\s+(?:[ÁA]rabe|Importado)?)\s*', '', n, flags=re.I)
    return re.sub(r'\s+(\d+\s*ml|Eau\s+de\s+(Parfum|Toilette|Cologne)(\s+Intense)?|Extrait\s+de\s+Parfum|Parfum|EDP|EDT)\s*$', '', n, flags=re.I).strip()


def rotulo(q, ref):
    n = re.sub(r'\s+–\s+.*$', '', q['n'])
    return '%s %s' % (n, q['c']) if sa(n) == sa(ref) and q['c'] else n      # "Bleu de Chanel Eau de Parfum" no lugar do Eau de Toilette


def bloco(PR, p, esc):
    n = html.escape(PR.nome(p), quote=False)
    if not esc:
        return ''
    li = []
    for q, tipo, com in esc:
        pq = {'direto': 'parecido direto', 'casa': 'da mesma casa'}.get(tipo, 'mesmo estilo') + ((', com ' + lista(com)) if com else '')
        li.append('<li><a href="%s%s">%s</a> (%s): %s.</li>' % (LOJA, q['u'], html.escape(rotulo(q, PR.nome(p)), quote=False), html.escape(q['m'], quote=False), html.escape(pq, quote=False)))
    return ('%s\n<h3>%s esgotou: o que levar no lugar</h3>\n<p><strong>%s</strong> está sem estoque no momento. Estes estão à venda agora na @LOJABIT e têm a mesma pegada:</p>\n<ul>\n%s\n</ul>\n'
            '<p>Prefere esperar? Deixe seu e-mail no "avise-me" desta página e avisamos quando ele voltar.</p>\n%s\n\n' % (INI, n, n, '\n'.join(li), FIM))


class Outros:
    """Relógio, creme, splash e kit: escolhe parecidos À VENDA entre os que não são perfume (concierge/outros.json)
    e, no creme e no splash, também o perfume de mesmo cheiro."""
    COR = re.compile(r'mostrador ([a-zç\- ]+?)(?: [\w.]*\d|$| bisel| e )', re.I)

    def __init__(self, ativos, PR):
        self.PR = PR
        self.itens = [x for x in json.load(open(os.path.join(RAIZ, 'concierge', 'outros.json'), encoding='utf-8'))['itens'] if x.get('disp') and x['i'] in ativos]

    @staticmethod
    def tipo(n):
        return 'relogio' if re.match('Rel', n) else 'body' if re.search('Splash', n, re.I) and not re.match('Kit', n) else 'kit' if re.match('Kit', n) else 'creme' if re.search('creme|hidratante|lo[çc][ãa]o', n, re.I) else ''

    def tracos(self, n):
        a = sa(n); c = self.COR.search(sa(n))
        mov = 'solar' if re.search('solar|eco-drive', a) else 'automático' if 'automatico' in a else 'quartzo' if 'quartz' in a else ''
        return {'mov': mov, 'cor': (c.group(1).strip() if c else ''), 'extra': {w for w in ('cronografo', 'gmt', 'panda', 'pepsi', 'dourado', 'militar', 'field', 'presage', 'prospex', 'seiko 5', 'pro diver', 'prx') if w in a}}

    CH = {'creme', 'hidratante', 'body', 'splash', 'pomada', 'locao', 'corporal', 'kit', 'perfumado', 'perfumada', 'pour', 'homme', 'mais', 'la', 'belle', 'isabelle', 'maison', 'alhambra', 'ard', 'al', 'zaafaran',
          'victorias', 'secret', 'lattafa', 'armaf', 'de', 'com', 'e', 'i', 'am', 'shimmer', 'mugler', 'loreal', 'noir'}

    def cheiro(self, n):
        return set(re.findall(r'[a-z]{3,}', sa(n).replace("'", ''))) - self.CH

    def escolher(self, p, preco, n=4):
        t, ms = self.tipo(p['nome']), []
        if not t:
            return []
        eu, ch = self.tracos(p['nome']), self.cheiro(p['nome'])
        for x in self.itens:
            pq, pt = [], 0
            mesma = sa(x['m']).replace("'", '') in sa(p['nome']).replace("'", '').replace('mathey-tissot', 'mathey')
            if t == 'relogio':
                if x['t'] != 'relogio': continue
                ele = self.tracos(x['n'])
                if mesma: pt += 3; pq.append('mesma marca')
                if eu['mov'] and eu['mov'] == ele['mov']: pt += 2; pq.append(eu['mov'])
                if eu['cor'] and eu['cor'] == ele['cor']: pt += 1.5; pq.append('mostrador ' + eu['cor'])
                ig = eu['extra'] & ele['extra']
                if ig: pt += 2 * len(ig); pq += [{'cronografo': 'cronógrafo', 'gmt': 'GMT', 'field': 'estilo militar', 'pro diver': 'linha Pro Diver', 'presage': 'linha Presage', 'prospex': 'linha Prospex', 'seiko 5': 'linha Seiko 5', 'prx': 'linha PRX'}.get(w, w) for w in sorted(ig) if w != 'panda']
                if preco and x.get('p'):
                    q = max(preco, x['p']) / max(1, min(preco, x['p']))
                    if q <= 1.4: pt += 2; pq.append('preço próximo')
                    elif q <= 2: pt += 1
                    elif q > 4: pt -= 2
            else:
                if x['t'] not in ('creme', 'body'): continue
                ig = ch & self.cheiro(x['n'])
                if ig: pt += 4 * len(ig) / max(1, len(ch)); pq.append('mesma fragrância' if mesma else 'mesmo nome') if len(ig) >= len(ch) * .6 else None
                if mesma: pt += 2; pq.append('mesma marca')
                if x['t'] == t or t == 'kit': pt += 1.5
                if ig and len(ig) < len(ch) * .6 and not mesma: pt -= 2
            if pt >= 3 and pq: ms.append((pt, x['n'], x['u'], x['m'], pq[:3]))
        ms.sort(key=lambda a: -a[0]); out = ms[:n]
        if t in ('creme', 'body', 'kit') and ch:
            ig = [q for q in self.PR.itens if self.cheiro(q['n']) and self.cheiro(q['n']) == ch]
            if not ig and t != 'kit':                                 # "Creme Hidratante Lancôme La Vie Est Belle" -> o perfume La Vie Est Belle, da mesma marca
                nm = lambda q: sa(re.sub(r'\s+–\s+.*$', '', q['n']))
                ig = sorted((q for q in self.PR.itens if len(nm(q)) > 3 and re.search(r'\b%s\b' % re.escape(nm(q)), sa(p['nome'])) and sa(q['m']) in sa(p['nome'])), key=lambda q: (-len(nm(q)), 'Parfum' not in q['c']))
            if t == 'kit' and not ig: ig = [q for q in self.PR.itens if self.cheiro(q['n']) & ch and sa(q['m']) in sa(p['nome'])]; out = [(9, 'Perfume ' + q['n'], q['u'], q['m'], ['da mesma linha']) for q in ig[:n]] + out[:max(0, n - len(ig))]
            elif ig: q = ig[0]; out = [(9, 'Perfume ' + q['n'], q['u'], q['m'], ['perfume de mesmo nome'])] + out[:n - 1]
        return out


def bloco_outros(PR, p, esc):
    if not esc:
        return ''
    n = html.escape(PR.nome(p), quote=False)
    li = ['<li><a href="%s%s">%s</a>%s: %s.</li>' % (LOJA, u, html.escape(nm, quote=False), '' if sa(m) in sa(nm) else ' (%s)' % html.escape(m, quote=False), lista(pq)) for _, nm, u, m, pq in esc]
    return ('%s\n<h3>%s esgotou: o que levar no lugar</h3>\n<p><strong>%s</strong> está sem estoque no momento. Estes estão à venda agora na @LOJABIT e seguem a mesma linha:</p>\n<ul>\n%s\n</ul>\n'
            '<p>Prefere esperar? Deixe seu e-mail no "avise-me" desta página e avisamos quando voltar.</p>\n%s\n\n' % (INI, n, n, '\n'.join(li), FIM))


def bloco_simples(L, PR, p, categorias):
    """Relógio, creme, kit ou perfume sem notas na descrição: aponta para a página da marca e a do tipo dele."""
    marca = tipo = None
    for c in categorias[:10]:
        x = L.get('/categoria/%s' % str(c).rstrip('/').split('/')[-1])
        n, u = x.get('nome') or '', x.get('url') or ''
        if not u or re.search(r'uso interno|promo|natal|oferta', n, re.I):
            continue
        if sa(n) in sa(p['nome']) and len(sa(n)) > 3: marca = marca or (n, u)
        else: tipo = tipo or (n, u)
    op = ['<a href="%s">%s</a>' % (u, html.escape(n, quote=False)) for n, u in (x for x in (marca, tipo) if x)]
    if not op:
        return ''
    n = html.escape(PR.nome(p), quote=False)
    return '%s\n<h3>%s esgotou: o que levar no lugar</h3>\n<p><strong>%s</strong> está sem estoque no momento. Veja as opções à venda em %s, ou deixe seu e-mail no "avise-me" desta página.</p>\n%s\n\n' % (INI, n, n, lista(op), FIM)


def com_bloco(desc, b):
    return b + BLOCO.sub('', desc or '')


def indicados(desc):
    m = BLOCO.search(desc or '')
    return re.findall(r'<li><a href="https://www\.lojabit\.com(/[^"]+)"', m.group(0)) if m else []


# ---------------------------------------------------------------- estado
NAO_PERFUME = re.compile(r'^(?!Perfume )(?:Rel[óo]gio|Creme|Body|Hidratante|Lo[çc][ãa]o|M[áa]scara|Medicube|Kit|.*\b(?:Creme|Hidratante|Desodorante|Esfoliante|Roll-On)\b)', re.I)


def no_padrao(p):
    """O que falta para a página ficar igual às que estão à venda hoje (conferido nas 762 páginas ativas em 26/12/2026).
    Perfume = tudo o que não é relógio, creme, splash ou kit, mesmo que o nome antigo não comece por "Perfume"."""
    d = p.get('descricao_completa') or ''
    falta = []
    if not NAO_PERFUME.search(p['nome']):
        if 'Em resumo' not in d: falta.append('Em resumo')
        if 'Estilo olfativo' not in d: falta.append('estilo olfativo')
    if not re.search(r'Perguntas frequentes', d): falta.append('perguntas frequentes')
    if not re.search(r'Ficha t[ée]cnica', d): falta.append('ficha técnica')
    if 'Por que comprar' not in d: falta.append('por que comprar')
    return falta


def pagina(url):
    r = subprocess.run(['curl', '-sSL', '-m', '60', '-A', UA, '-w', '\n%{http_code}', url + '?v=%d' % time.time()], capture_output=True, text=True, errors='ignore').stdout
    h, _, c = r.rpartition('\n')
    return c, h


def confere_esgotado(url):
    for t in range(4):
        time.sleep(8 + 10 * t)
        c, h = pagina(url)
        meta = re.search(r'twitter:data2" content="([^"]*)"', h)
        corpo = h[:h.find('id="descricao"')] if 'id="descricao"' in h else h
        if c == '200' and meta and re.search('indispon', meta.group(1), re.I) and 'schema.org/InStock' not in corpo:
            return ''
    return 'página %s, estado "%s"' % (c, meta.group(1) if meta else '?')


def esgotar(L, PR, base, pid, gravar):
    p = L.get('/produto/%s' % pid)
    if p.get('removido'):
        return 'foi excluído no painel: nada a fazer'
    if str(pid) in base['esgotados']:
        return 'já está na lista de esgotados'
    falta = no_padrao(p)
    if falta:
        return 'FORA DO PADRÃO (falta %s): complete a descrição antes' % lista(falta)
    fs = L.filhos(p)
    preco = 0
    for f in fs or [pid]:
        pr = L.get('/produto_preco/%s' % f)
        preco = max(preco, float(pr.get('promocional') or 0) or float(pr.get('cheio') or 0))
    esc = PR.escolher(PR.perfil(p, preco)) if not NAO_PERFUME.search(p['nome']) else []
    out = [] if esc else Outros(L.ativos(), PR).escolher(p, preco)
    b = bloco(PR, p, esc) or bloco_outros(PR, p, out) or bloco_simples(L, PR, p, p.get('categorias') or [])
    quem = lista([q['n'] for q, _, _ in esc]) if esc else lista([o[1] for o in out]) if out else 'a página da marca e do tipo' if b else 'nada (sem dado seguro)'
    if not gravar:
        return 'ficaria esgotado; indicaria: ' + quem
    guarda = {'nome': p['nome'], 'url': p['url'], 'desde': HOJE, 'categorias': p.get('categorias') or [],
              'estoque': {str(i): {k: v for k, v in L.get('/produto_estoque/%s' % i).items() if k in ('gerenciado', 'quantidade', 'situacao_em_estoque', 'situacao_sem_estoque')} for i in [pid] + fs}}
    base['esgotados'][str(pid)] = guarda; salvar(base)                       # primeiro guarda, depois mexe
    for i in [pid] + fs:
        L.put('/produto_estoque/%s' % i, {'gerenciado': True, 'quantidade': 0, 'situacao_em_estoque': 0, 'situacao_sem_estoque': -1})
        e = L.get('/produto_estoque/%s' % i)
        if not e.get('gerenciado') or float(e.get('quantidade') or 0) > 0 or int(e.get('situacao_sem_estoque')) != -1:
            return 'ERRO: o estoque do %s não ficou zerado; o produto continua desativado' % i
    L.put('/produto/%s' % pid, {'categorias': [], 'descricao_completa': com_bloco(p.get('descricao_completa'), b)})
    if 'not-searchable' in (p.get('tags') or []):                             # com essa marca a página dá 404 mesmo ativa
        L.put('/produto/%s' % pid, {'tags': [t for t in p['tags'] if t != 'not-searchable']})
    L.put('/produto/%s' % pid, {'ativo': True})
    erro = confere_esgotado(p['url'])
    if erro:
        L.put('/produto/%s' % pid, {'ativo': False})
        guarda['erro'] = erro; salvar(base)
        return 'ERRO na conferência (%s): desativei de novo' % erro
    return 'esgotado no ar; indica: ' + quem


def voltou(L, base, pid, gravar):
    g = base['esgotados'].get(str(pid))
    if not g:
        return 'não está na lista de esgotados'
    if not gravar:
        return 'voltaria à venda'
    p = L.get('/produto/%s' % pid)
    cats = list(dict.fromkeys((p.get('categorias') or []) + g['categorias']))
    for i, e in g['estoque'].items():
        L.put('/produto_estoque/%s' % i, {'gerenciado': False, 'quantidade': 0, 'situacao_em_estoque': 0, 'situacao_sem_estoque': 0})
    L.put('/produto/%s' % pid, {'categorias': cats, 'descricao_completa': BLOCO.sub('', p.get('descricao_completa') or '')})
    L.put('/produto/%s' % pid, {'ativo': True})
    time.sleep(10)
    c, h = pagina(p['url'])
    if c != '200' or 'schema.org/InStock' not in h:
        return 'ERRO: voltei os dados, mas a página não mostrou à venda (%s); confira' % c
    del base['esgotados'][str(pid)]; salvar(base)
    return 'de volta à venda e às categorias'


def rodada(L, PR, base, gravar):
    at = L.ativos()
    if len(at) < 300:
        sys.exit('a API devolveu só %d produtos ativos: nada foi feito' % len(at))
    esg = base['esgotados']; OU = None
    L._c = {}; L.lote('produto', esg)
    fs = [f for i in esg if '/produto/' + i in L._c for f in L.filhos(L._c['/produto/' + i])]
    L.lote('produto', fs); L.lote('produto_estoque', list(esg) + fs)
    # 1. voltou
    for pid in list(esg):
        p = L.get('/produto/%s' % pid)
        if p.get('removido'):
            print('EXCLUÍDO no painel, saiu da lista: %s' % esg[pid]['nome'])
            if gravar: del esg[pid]; salvar(base)
            continue
        if not p.get('ativo'):
            continue                                                         # desativou o esgotado de propósito: fica fora do ar
        fs = [f for f in L.filhos(p) if L.get('/produto/%s' % f).get('ativo')] or [pid]
        if any(L.disponivel(f) for f in fs):
            print('VOLTOU: %s — %s' % (p['nome'], voltou(L, base, pid, gravar)))
            continue
        # 3. algum indicado saiu de venda?
        ind = indicados(p.get('descricao_completa'))
        OU = OU or Outros(at, PR)
        vivos = {q['u'] for q in PR.itens} | {x['u'] for x in OU.itens}
        if not ind or any(u not in vivos for u in ind):
            if NAO_PERFUME.search(p['nome']):
                pr = L.get('/produto_preco/%s' % fs[0]); b = bloco_outros(PR, p, OU.escolher(p, float(pr.get('promocional') or 0) or float(pr.get('cheio') or 0)))
            else: b = bloco(PR, p, PR.escolher(PR.perfil(p)))
            nova = com_bloco(p.get('descricao_completa'), b)
            if b and nova != p.get('descricao_completa'):
                print('TROCA de parecidos: %s' % p['nome'])
                if gravar: L.put('/produto/%s' % pid, {'descricao_completa': nova})
    # 2. acabou
    antes = set(base.get('a_venda') or [])
    sumiram = [i for i in antes if i not in at and i not in esg and i not in set(map(str, base.get('nao_mexer') or []))]
    pend = [i for i in base.get('pendentes', []) if i not in sumiram and i not in esg and i not in at]
    if len(sumiram) > MAX_RODADA:
        print('AVISO: %d produtos saíram do ar de uma vez; não mexi em nenhum. Confirme com o Nevander e use --esgotar.' % len(sumiram))
        return
    base_pend = []
    for pid in sumiram + pend:
        r = esgotar(L, PR, base, pid, gravar)
        nome = (L.get('/produto/%s' % pid).get('nome'))
        print('ACABOU: %s (%s) — %s' % (nome, pid, r))
        if r.startswith(('FORA DO PADRÃO', 'ERRO')):
            base_pend.append(pid)
    if gravar:
        base['pendentes'] = base_pend
        base['a_venda'] = sorted(i for i in at if i not in esg)
        base['atualizado'] = HOJE
        salvar(base)
    print('à venda: %d | esgotados no ar: %d | pendentes de padrão: %d' % (len([i for i in at if i not in esg]), len(esg), len(base_pend)))
    fl = [x for x in ler_json(FILA, {'fila': []})['fila'] if str(x['id']) not in base['esgotados'] and str(x['id']) not in [str(y) for y in base.get('nao_mexer') or []]]
    print('antigos na fila: %d' % len(fl))


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    gravar = '--gravar' in a
    ids = [x for x in a if x.isdigit()]
    base = ler_json(ARQ, {'esgotados': {}, 'a_venda': [], 'pendentes': [], 'nao_mexer': []})
    if a[0] in ('--fila', '--trazer'):
        trazer = a[0] == '--trazer'
        n = int(ids[0]) if ids else 5
        L = Loja(); achados = []; prontas = falta = 0
        for x in ler_json(FILA, {'fila': []})['fila']:
            i = str(x['id'])
            if i in base['esgotados'] or i in [str(y) for y in base.get('nao_mexer', [])]:
                continue
            p = L.get('/produto/%s' % i)
            if p.get('ativo') or p.get('removido'):
                continue
            f = no_padrao(p)
            prontas += not f; falta += bool(f)
            if bool(f) != trazer and len(achados) < n:
                achados.append((x, p, f))
            if len(achados) >= n:
                break
        if trazer:
            PR = Parecidos(L.ativos())
            for x, p, f in achados: print(p['nome'], '|', esgotar(L, PR, base, str(x['id']), gravar))
        else:
            for x, p, f in achados:
                print('%s | %s | %s | Google 16 meses: %d cliques, %d impressões | falta: %s' % (x['id'], p['nome'], p['url'], x['cliques'], x['impressoes'], ', '.join(f)))
        if not achados: print('fila: nada %s' % ('pronto para trazer' if trazer else 'esperando texto'))
        return
    L = Loja()
    PR = None if a[0] == '--voltou' else Parecidos(L.ativos())
    if a[0] == '--mostrar':
        for i in ids:
            p = L.get('/produto/%s' % i); print(bloco(PR, p, PR.escolher(PR.perfil(p))) or 'sem dado para indicar com segurança')
    elif a[0] == '--esgotar':
        for i in ids: print(i, esgotar(L, PR, base, i, gravar))
    elif a[0] == '--voltou':
        for i in ids: print(i, voltou(L, base, i, gravar))
    elif a[0] == '--reindicar':                                                # escolhe de novo os parecidos de quem já está esgotado
        at = L.ativos(); OU = Outros(at, PR); n = 0
        L.lote('produto', ids or list(base['esgotados']))
        for i in ids or list(base['esgotados']):
            p = L.get('/produto/%s' % i)
            if p.get('removido') or not p.get('ativo'): continue
            if NAO_PERFUME.search(p['nome']):
                fs = L.filhos(p) or [i]; pr = L.get('/produto_preco/%s' % fs[0]); b = bloco_outros(PR, p, OU.escolher(p, float(pr.get('promocional') or 0) or float(pr.get('cheio') or 0)))
            else: b = bloco(PR, p, PR.escolher(PR.perfil(p)))
            nova = com_bloco(p.get('descricao_completa'), b) if b else p.get('descricao_completa')
            if nova == p.get('descricao_completa'): continue
            n += 1; print(i, p['nome'], '->', ', '.join(re.sub('<[^>]+>', '', x) for x in re.findall(r'<li>(<a [^>]+>[^<]+</a>)', b)), flush=True)
            if gravar: L.put('/produto/%s' % i, {'descricao_completa': nova})
        print('%d trocados' % n)
    elif a[0] == '--rodada':
        rodada(L, PR, base, gravar)
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
