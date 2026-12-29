#!/usr/bin/env python3
"""Refaz a página de um perfume antigo no padrão atual do site (26/12/2026, pedido do Nevander: deixar exemplares os esgotados).

Quem escreve é o Claude, num arquivo de texto (um bloco por perfume); este programa monta a página inteira: estilo olfativo,
"Em resumo", sensação, evolução, pirâmide, parecidos com links para os perfumes à venda, quando usar, fixação, ficha técnica,
dossiê da casa e do perfumista (perfumes_dossie*.json), dúvidas com links das guias, perguntas e "Por que comprar".

Formato do bloco:
  @ID|Marca|Curto|Concentração|Ano|Perfumistas separados por vírgula|M, F ou U|ml|Família1,Família2,Família3|fixação 1-5|projeção 1-5|c/f/a|d/n/v
  F: família olfativa; acordes        T: topo   C: coração   B: fundo
  h: subtítulo    i: apresentação     s: sensação            e: saída / coração / fundo
  p: parecidos    q: quando usar      f: pergunta?|resposta  x: frasco
  t: (opcional) Árabe, Importado ou de Nicho (o padrão é Importado)
Só fatos conhecidos: campo sem certeza fica vazio. Nunca "réplica", "contratipo", "inspirado em", preço ou crítica negativa.

Uso (raiz do repositório, token em ~/.lb/li_token):
  python3 ferramentas/refazer.py ARQUIVO --conferir            confere os blocos, sem gravar
  python3 ferramentas/refazer.py ARQUIVO --mostrar ID          mostra o HTML
  python3 ferramentas/refazer.py ARQUIVO --gravar [ID ...]     grava nome, descrição, SEO e marca (a página antiga vai para ~/backup-refazer)
  python3 ferramentas/refazer.py --completar ID [ID ...] [--gravar]   página que já tem pirâmide, estilo e perguntas: põe "Em resumo",
        dúvidas com as guias e o dossiê da casa e do perfumista (não muda nome, SEO nem o resto do texto)
Depois: python3 ferramentas/esgotados.py --esgotar ID ... --gravar
"""
import html, json, os, re, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI); sys.path.insert(0, AQUI)
import guias_produtos as GP, perfumes_dossie as PD, resumo_produtos as RP
E = lambda s: html.escape(str(s), quote=False)
LOJA = 'https://www.lojabit.com'
FAMS = {'Doces': ('perfumes-doces', 'Doce', 24474618), 'Baunilha': ('perfumes-de-baunilha', 'Baunilha', 24474621), 'Florais': ('perfumes-florais', 'Floral', 24474622),
        'Frutados': ('perfumes-frutados', 'Frutado', 24484483), 'Cítricos': ('perfumes-citricos', 'Cítrico', 24484480), 'Aromáticos': ('perfumes-aromaticos', 'Aromático', 24484481),
        'Amadeirados': ('perfumes-amadeirados', 'Amadeirado', 24474620), 'Especiados': ('perfumes-especiados', 'Especiado', 24474619), 'Couro': ('perfumes-de-couro', 'Couro', 0),
        'Atalcados': ('perfumes-atalcados', 'Atalcado', 24484486), 'Almiscarados': ('perfumes-almiscarados', 'Almiscarado', 24484487), 'Aquáticos': ('perfumes-aquaticos', 'Aquático', 0),
        'Terrosos': ('perfumes-terrosos', 'Terroso', 0), 'Verdes': ('perfumes-verdes', 'Verde', 0), 'Ambarados': ('perfumes-ambarados', 'Ambarado', 0), 'Oud': ('perfumes-com-oud', 'Oud', 0), 'Tabaco': ('perfumes-com-tabaco', 'Tabaco', 0)}
NOME_BASE = {'Aquáticos': 'Aquáticos e Marinhos', 'Aromáticos': 'Aromáticos e de Lavanda'}
FIX = {1: 'leve', 2: 'moderada', 3: 'moderada', 4: 'longa', 5: 'muito longa'}
PRO = {1: 'suave, próxima da pele', 2: 'suave', 3: 'moderada', 4: 'forte', 5: 'muito forte'}
EST = {'c': 'primavera e verão', 'f': 'outono e inverno', 'a': 'o ano todo'}
HORA = {'d': 'dia a dia, trabalho e passeios', 'n': 'noite, encontros e festas', 'v': 'dia e noite, do trabalho ao jantar'}
GEN = {'M': 'classificado como masculino', 'F': 'classificado como feminino', 'U': 'compartilhável (unissex)'}
SIGLA = {'Eau de Parfum': 'EDP', 'Eau de Toilette': 'EDT', 'Extrait de Parfum': 'Extrait', 'Eau de Cologne': 'EDC', 'Eau de Parfum Intense': 'EDP Intense', 'Eau de Toilette Intense': 'EDT Intense', 'Parfum': 'Parfum'}
PAIS = {'Abdul Samad Al Qurashi': 'Arábia Saudita', 'Al Wataniah': 'Emirados Árabes Unidos', 'Mancera': 'França', 'Sospiro': 'Itália', 'BDK Parfums': 'França', 'Boadicea the Victorious': 'Reino Unido', 'Thameen London': 'Reino Unido', 'Pana Dora Sweden': 'Suécia', 'M. Micallef': 'França', 'Aurora Scents': 'Emirados Árabes Unidos', 'Narcotica': 'Itália', 'Animale': 'Estados Unidos', 'Coach': 'Estados Unidos', 'Jennifer Lopez': 'Estados Unidos', 'Shakira': '', 'Gabriela Sabatini': 'Argentina', 'Salvador Dalí': '', 'Jacques Bogart': 'França', 'Paco Rabanne': 'França', 'Carolina Herrera': 'Estados Unidos', 'Yves Saint Laurent': 'França', 'Dior': 'França', 'Jean Paul Gaultier': 'França', 'Tommy Hilfiger': 'Estados Unidos', 'Prada': 'Itália', 'Nina Ricci': 'França',
        'Hugo Boss': 'Alemanha', 'Giorgio Armani': 'Itália', 'Montblanc': 'Alemanha', 'Chanel': 'França', 'Versace': 'Itália', 'DKNY': 'Estados Unidos', 'Elie Saab': 'Líbano', 'Lancôme': 'França', 'Kenzo': 'França', 'Bvlgari': 'Itália',
        'Mugler': 'França', 'Diesel': 'Itália', 'Givenchy': 'França', 'Tom Ford': 'Estados Unidos', 'Marc Jacobs': 'Estados Unidos', 'Azzaro': 'França', 'Calvin Klein': 'Estados Unidos', 'Cacharel': 'França', 'Dolce & Gabbana': 'Itália',
        'Davidoff': 'Suíça', 'Guy Laroche': 'França', 'Paloma Picasso': 'França', 'Creed': 'França', 'Montale': 'França', 'Lattafa': 'Emirados Árabes Unidos', 'Parfums de Marly': 'França', 'Louis Vuitton': 'França', 'Acqua di Parma': 'Itália',
        'Narciso Rodriguez': 'Estados Unidos', 'Xerjoff': 'Itália', 'Armaf': 'Emirados Árabes Unidos', 'Burberry': 'Reino Unido', 'Lacoste': 'França', 'Ralph Lauren': 'Estados Unidos', 'Scuderia Ferrari': 'Itália', 'Antonio Banderas': 'Espanha',
        'Elizabeth Arden': 'Estados Unidos', 'Issey Miyake': 'Japão', 'Lolita Lempicka': 'França', 'Cartier': 'França', 'Moschino': 'Itália', 'Joop!': 'Alemanha', 'Ted Lapidus': 'França', 'Marina de Bourbon': 'França', 'Mercedes-Benz': 'Alemanha', 'Café Parfums': 'França', 'New Brand': '', 'Gilles Cantuel': 'França', 'Paris Elysees': 'França', 'Carrera': '', 'Naf Naf': 'França', 'Victorinox': 'Suíça', 'Ulric de Varens': 'França',
        'Forum': 'Brasil', 'Benetton': 'Itália', 'Cooper Labs': 'Estados Unidos', "Mont'Anne": '', 'YZY Perfume': '', 'Kajal Perfumes Paris': 'França', 'Linn Young': 'Países Baixos', 'Al Haramain': 'Emirados Árabes Unidos', 'Afnan': 'Emirados Árabes Unidos'}
SLUG = {'Paco Rabanne': 'paco-rabanne', 'Carolina Herrera': 'carolina-herrera', 'Yves Saint Laurent': 'yves-saint-laurent', 'Dior': 'dior', 'Jean Paul Gaultier': 'jean-paul-gaultier', 'Tommy Hilfiger': 'tommy-hilfiger', 'Prada': 'prada',
        'Hugo Boss': 'hugo-boss', 'Giorgio Armani': 'giorgio-armani', 'Montblanc': 'montblanc', 'Chanel': 'chanel', 'Versace': 'versace', 'Lancôme': 'lancome', 'Kenzo': 'kenzo', 'Givenchy': 'givenchy', 'Azzaro': 'azzaro',
        'Calvin Klein': 'calvin-klein', 'Dolce & Gabbana': 'dolce-gabbana', 'Creed': 'creed', 'Montale': 'montale-paris', 'Lattafa': 'lattafa', 'Parfums de Marly': 'parfums-de-marly-pdm', 'Acqua di Parma': 'acqua-di-parma', 'Xerjoff': 'xerjoff', 'Armaf': 'armaf'}
PORQUE = ['Perfume original, de distribuidores oficiais.', 'Decants feitos com seringa ou pipeta descartável, em frasco de vidro novo com borrifador e etiqueta.',
          'Comprou o frasco lacrado? Peça e enviamos grátis um decant de 3 ml do mesmo perfume para você testar sem abrir o lacre.',
          'Frete grátis em compras acima de R$ 200 para o Sudeste e acima de R$ 400 para as demais regiões. Envio por Correios (PAC e SEDEX), J&T e transportadoras, com o código de rastreio também no WhatsApp.',
          'Retirada na loja em Volta Redonda (RJ) e entrega por motoboy em Volta Redonda e Barra Mansa; nas outras cidades vizinhas, Sedex.', 'Se quiser, enviamos foto ou vídeo do seu produto antes do envio.']
FORA = re.compile(r'\b(enjoativ|sint[ée]tic|qu[íi]mic|barat|pre[çc]o|r[ée]plica|contratipo|clone|dupe|inspirad[oa] (?:em|no|na)|(?<!o )sublime|suntuos|enigm[áa]tic|excepcional|incr[íi]vel|a noite inteira|o dia todo|g[êe]neros?\b|sexos?\b)', re.I)


def ler(arq):
    out, x = [], None
    for l in open(arq, encoding='utf-8'):
        l = l.rstrip('\n')
        if l.startswith('@'):
            c = l[1:].split('|')
            if len(c) != 13: sys.exit('linha @ com %d campos: %s' % (len(c), l[:80]))
            x = dict(zip(('id', 'm', 'n', 'c', 'ano', 'perf', 'g', 'ml', 'fam', 'fix', 'pro', 'est', 'hora'), c)); out.append(x)
            x['perf'] = [q.strip() for q in x['perf'].split(',') if q.strip()]; x['fam'] = x['fam'].split(','); x['fix'], x['pro'] = int(x['fix']), int(x['pro'])
        elif re.match(r'[A-Za-z]: ', l): x['_' + l[0]] = l[3:].strip()
    return out


def e_lista(v): return v[0] if len(v) == 1 else ', '.join(v[:-1]) + ' e ' + v[-1]
def cap(s): return s[:1].upper() + s[1:]
def tipo(x): return x.get('_t') or 'Importado'
def junto(m, n):
    """Marca + nome sem repetir palavra: "Hugo Boss" + "Boss Bottled Night" = "Hugo Boss Bottled Night"; "Kenzo" + "Kenzo Pour Homme" = "Kenzo Pour Homme"."""
    if re.search(r'\b%s\b' % re.escape(m), n, re.I): return n
    a, b = m.split(), n.split()
    for k in range(min(len(a), len(b)), 0, -1):
        if a[-k:] == b[:k]: return ' '.join(a + b[k:])
    return m + ' ' + n


def tam(x):
    """"100" = só o frasco; "100+" = decants de 5, 10 e 30 ml e o frasco; "0+" = só decants."""
    ml = x['ml'].rstrip('+'); f = 'frasco de %s ml' % ml
    return f if not x['ml'].endswith('+') else 'decants de 5 ml, 10 ml e 30 ml' + (' e ' + f if ml != '0' else '')


def conc(x): return x['c'].replace(' Intense', '') if re.search('Intense|Le Parfum', x['n']) else x['c']
def nome(x): return re.sub(r'\s+', ' ', 'Perfume %s %s %s' % (tipo(x), junto(x['m'], x['n']), conc(x))).replace('Eau de Toilette Eau de Toilette', 'Eau de Toilette').replace('Eau de Parfum Eau de Parfum', 'Eau de Parfum')


_PAR = None
def paginas():
    """nome do perfume famoso -> endereço da página "Perfumes parecidos com" (carrossel/paginas.json ou categorias salvas)."""
    global _PAR
    if _PAR is None:
        _PAR = json.load(open(os.path.join(AQUI, 'refazer_paginas.json'), encoding='utf-8'))
    return _PAR


def liga(t, x):
    """Põe link nos perfumes à venda e nas páginas de parecidos citados no texto (um link por destino)."""
    t = E(t); usados = set()
    def par(m):
        k = m.group(1).strip()
        for n, u in sorted(paginas().items(), key=lambda a: -len(a[0])):
            if k.startswith(E(n)) and u not in usados:
                usados.add(u); return '<a href="%s/%s">perfumes parecidos com %s</a>%s' % (LOJA, u, E(n), k[len(E(n)):])
        return m.group(0)
    t = re.sub(r'perfumes parecidos com (?:o |a )?((?:[^.<]){2,40})', par, t)
    itens = sorted((p for p in GP.BASE.values() if len(p['n']) > 3 and any(s[1] for s in p['s'])), key=lambda p: -len(p['n']))
    guarda = []
    def troca(m): guarda.append(m.group(0)); return '\0%d\0' % (len(guarda) - 1)
    t = re.sub(r'<a [^>]*>.*?</a>', troca, t)
    for p in itens:
        n = E(p['n'])
        if n == E(x['n']) or p['u'] in usados: continue
        m = next((m for m in re.finditer(r"(?<![\w&;'’])" + re.escape(n) + r'(?![\w])', t)
                  if t[:m.start()].endswith(E(p['m']) + ' ') or not re.search(r"[A-ZÀ-Ú][\w'’]*\s$", t[:m.start()].replace('. ', '.')[-30:].replace('O ', '').replace('Os ', '').replace('Entre ', '').replace('Na ', '').replace('Veja ', ''))
                  and not re.match(r'\s+(?!Eau\b)[A-Z0-9]', t[m.end():])), None)
        if m and len(usados) < 6:
            irm = sorted((q for q in itens if q['n'] == p['n']), key=lambda q: int(q['i'])); irm = [q for q in irm if t[:m.start()].endswith(E(q['m']) + ' ')] or [q for q in irm if q['m'] == x['m']] or irm; dep = t[m.end():].strip()
            p = next((q for c in sorted({q.get('c') or '' for q in irm}, key=len, reverse=True) if c and dep.startswith(c) for q in irm if q.get('c') == c), irm[0])
            usados |= {q['u'] for q in irm}; t = t[:m.start()] + troca(re.match(r'[\s\S]*', '<a href="%s%s"><strong>%s</strong></a>' % (LOJA, p['u'], n))) + t[m.end():]
    # 2. perfumes esgotados que têm página no ar: a página fica ligada às outras e mostra os parecidos à venda
    for n, marca, u in sorted(refeitos(), key=lambda a: -len(a[0])):
        if len(usados) >= 7: break
        if u in usados or n == x['n']: continue
        for m in re.finditer(r"(?<![\w&;'’])" + re.escape(E(n)) + r'(?![\w])', t):
            ant, dep = t[:m.start()], t[m.end():]
            colada = ant.endswith(E(marca) + ' ')
            if not colada and re.search(r"[A-ZÀ-Ú][\w'’]*\s$", re.sub(r"(?:^|(?<=[.:;] ))(?:Os?|A|Entre|Na|Veja) $", '', ant[-30:])): continue
            if re.match(r'\s+(?!Eau\b)[A-Z0-9]', dep) or re.match('\\s*\0', dep): continue  # nome composto já ligado logo depois
            perto = colada or marca == x['m'] or re.match(r'[^.;]{0,12}?,? (?:da|do|também da) ' + re.escape(E(marca)), dep)
            if not perto and (n in GENERICOS or len(n) < 6): continue
            usados.add(u); t = ant + troca(re.match(r'[\s\S]*', '<a href="%s%s"><strong>%s</strong></a>' % (LOJA, u, E(n)))) + dep; break
    return re.sub('\0(\\d+)\0', lambda m: guarda[int(m.group(1))], t)


GENERICOS = {'Black', 'Blue', 'Blue Jeans', 'Eden', 'Escape', 'Romance', 'London', 'Higher', 'Tommy', 'Candy', 'Daisy', 'Legend', 'Emblem', 'Chrome', 'Animale', 'Mademoiselle', 'Live', 'Watani', 'Hola'}
FEITOS = os.path.join(AQUI, 'refazer_feitos.json')


def refeitos():
    """[(nome curto, marca, link)] das páginas feitas por aqui que estão no ar como esgotadas."""
    if not hasattr(refeitos, 'c'):
        esg = json.load(open(os.path.join(AQUI, 'esgotados.json'), encoding='utf-8'))['esgotados']
        f = json.load(open(FEITOS, encoding='utf-8')) if os.path.exists(FEITOS) else {}
        refeitos.c = [(v['n'], v['m'], '/' + esg[i]['url'].rstrip('/').split('/')[-1] if '/produto/' not in esg[i]['url'] else esg[i]['url'].replace(LOJA, '')) for i, v in f.items() if i in esg and not esg[i].get('erro')]
    return refeitos.c


def base_guia(x):
    fa = [i for i, f in enumerate(GP.FAM) if f in {NOME_BASE.get(k, k) for k in x['fam']}]
    oc = [k for k in ({'d': ['dia'], 'n': ['noite'], 'v': ['dia', 'noite', 'versatil']}[x['hora']] + {'c': ['calor'], 'f': ['frio'], 'a': ['calor', 'frio']}[x['est']] + (['marcante'] if x['pro'] >= 4 else []) + (['longa'] if x['fix'] >= 4 else []))]
    return {'i': x['id'], 'n': x['n'], 'm': x['m'], 't': {'Árabe': 'A', 'de Nicho': 'N'}.get(tipo(x), 'I'), 'fa': fa, 'o': [i for i, o in enumerate(GP.OC) if o in oc], 's': [[5, 0, 1]] if x['ml'].endswith('+') else [], 'x': x['fix'], 'j': x['pro'], 'c': x['c']}


def oleo(d):
    """Perfume em óleo não tem borrifador: troca as frases de borrifada e tira as linhas de decant."""
    for a, b in ((r'que melhora com uma borrifada na roupa', 'que melhora na pele hidratada'), (r'borrife no pescoço e na roupa para render mais', 'passe uma gota nos pulsos e no pescoço, sem esfregar'),
                 (r'(<li>)[^<]*borrifada[^<]*Veja (<a [^>]*>)[^<]*(</a>)[^<]*</li>', r'\1É óleo: uma ou duas gotas já bastam, nos pulsos, no pescoço e atrás das orelhas. Veja \2onde passar perfume\3.</li>'), (r'use menos borrifadas', 'use só uma gota'),
                 (r'\s*<li>(?:Decants feitos|Comprou o frasco lacrado)[^\n]*</li>', '')):
        d = re.sub(a, b, d)
    return d


def monta(x):
    n, m = E(x['n']), E(x['m']); pais = PAIS.get(x['m'], ''); P = '<p>%s</p>'
    H = lambda t: '\n<h3>%s</h3>\n' % t
    L = lambda v: '<ul>\n%s\n</ul>\n' % '\n'.join('\t<li>%s</li>' % i for i in v)
    B = lambda a, b: '<strong>%s:</strong> %s' % (a, b)
    ff, ac = [s.strip() for s in x['_F'].split(';')]
    ev = [s.strip() for s in x['_e'].split(' / ')]
    marca = '<a href="%s/%s">%s</a>' % (LOJA, SLUG[x['m']], m) if x['m'] in SLUG else m
    ini = x['_i']; k = ini.find(x['m'])
    if k < 0: ini_h = P % ('O <strong>%s</strong> é um perfume da %s. %s' % (E(nome(x)), marca, E(ini)))
    else: ini_h = P % ('<strong>%s.</strong> %s' % (E(nome(x)), E(ini).replace(m, marca, 1)))
    d = '<h2>%s: %s</h2>\n' % (n if x['m'].split()[-1] in x['n'].split() else n + ' ' + m, E(x['_h']))
    d += P % ('<strong>Estilo olfativo:</strong> ' + ' · '.join('<a href="%s/%s">%s</a>' % (LOJA, FAMS[f][0], FAMS[f][1]) for f in x['fam'])) + '\n' + ini_h + '\n'
    d += H('Qual é a sensação do %s?' % n) + P % E(x['_s'])
    d += H('Como ele evolui na pele') + L([B(a, E(b) + '.') for a, b in zip(('Saída', 'Coração', 'Fundo'), ev)])
    d += H('Pirâmide olfativa') + L([B(a, E(x[b])) for a, b in (('Notas de topo', '_T'), ('Notas de coração', '_C'), ('Notas de fundo', '_B'))])
    d += H('Com que perfume o %s parece?' % n) + P % liga(x['_p'], x)
    d += H('Quando usar') + P % E(x['_q'])
    d += H('Quanto tempo dura o %s? Fixação e projeção' % n) + L([B('Fixação', FIX[x['fix']]), B('Projeção', PRO[x['pro']]), B('Melhores estações', EST[x['est']]), B('Ocasiões', HORA[x['hora']])]) + P % 'Fixação e projeção variam com a pele, o clima e a quantidade aplicada.'
    gm = {'M': 'classificado como masculino; quem gosta do estilo %s também aproveita' % FAMS[x['fam'][0]][1].lower(), 'F': 'classificado como feminino; quem gosta do estilo %s também aproveita' % FAMS[x['fam'][0]][1].lower(), 'U': 'compartilhável (unissex)'}[x['g']]
    d += H('Ficha técnica') + L([B('Marca', m + (' (%s)' % pais if pais else '')), B('Perfumista' + ('s' if len(x['perf']) > 1 else ''), E(e_lista(x['perf'])) if x['perf'] else 'não divulgado pela marca'), *([B('Lançamento', x['ano'])] if x['ano'] else []),
        B('Família olfativa', E(ff)), B('Acordes principais', E(ac)), B('Concentração', E(x['c'])), B('Para quem', gm), B('Frasco', E(x['_x'])), B('Tamanhos na @LOJABIT', tam(x))])
    q, a = x['_f'].split('|', 1)
    lon = {1: 'É um perfume leve, bom para reaplicar ao longo do dia.', 2: 'Tem fixação moderada; uma nova borrifada à tarde devolve o frescor.', 3: 'Tem fixação moderada, que melhora com uma borrifada na roupa.', 4: 'Tem boa fixação e costuma acompanhar várias horas na pele.', 5: 'A fixação é um dos pontos fortes: ele costuma durar muitas horas na pele e ainda mais na roupa.'}[x['fix']]
    hor = {'d': 'Brilha mais de dia: %s. À noite, funciona em programas leves.', 'n': 'Brilha mais à noite: %s. De dia, use menos borrifadas.', 'v': 'Serve para os dois: %s.'}[x['hora']] % {'d': 'trabalho, estudo e passeios', 'n': 'jantares, encontros e festas', 'v': 'vai do trabalho ao jantar'}[x['hora']]
    est = {'c': ' As melhores estações são primavera e verão.', 'f': ' Ele cresce no outono e no inverno.', 'a': ' Funciona o ano todo.'}[x['est']]
    d += H('Perguntas frequentes') + '\n'.join('<p><strong>%s</strong><br />\n%s</p>\n' % (E(a1), E(b1)) for a1, b1 in ((q.strip(), a.strip()), ('Quanto tempo dura o %s?' % x['n'], lon + ' O resultado muda com a pele e o clima; borrife no pescoço e na roupa para render mais.'),
        ('O %s é para o dia ou para a noite?' % x['n'], hor + est), ('O %s da @LOJABIT é original?' % x['n'], 'Sim. A @LOJABIT só vende perfumes originais, com foto ou vídeo do produto antes do envio, se você quiser.')))
    d += H('Por que comprar na @LOJABIT') + L([E(t) for t in PORQUE])
    # dossiê da casa e do perfumista, dúvidas com as guias e "Em resumo"
    dd = PD.PERFUMES['produtos'].setdefault(x['id'], {})
    if not dd.get('hist'):
        dd.update({'curto': x['n'], 'art': 'o', 'casa': x['m'] if x['m'] in PD.CASAS else '', 'perf': [q for q in x['perf'] if q in PD.PERFUMISTAS], 'vs': dd.get('vs', []), 'so_casa': dd.get('so_casa') or time.strftime('%Y-%m-%d')})
    S = PD.secoes(x['id'])
    if S: d = PD.aplica(d, S)
    GP.BASE[x['id']] = base_guia(x)
    try: d = GP.aplica(d, GP.bloco(x['id']))
    finally: GP.BASE.pop(x['id'], None)
    nd, b = RP.aplica(d)
    d = nd if b else d
    if x['c'].startswith('Óleo'): d = oleo(d)
    return d.replace('\r\n', '\n'), bool(b)


def seo(x):
    q = x['n'] if x['m'].split()[-1] in x['n'].split() else x['n'] + ' ' + x['m']
    t = '%s %s: cheiro, fixação e parecidos' % (q, SIGLA.get(conc(x), ''))
    t = re.sub(r'\s+', ' ', t).replace(' :', ':')
    t = re.sub(r' Eau de (?:Toilette|Parfum)(?=.* ED[TP]:)', '', t)
    # a loja já põe " - @LOJABIT" no fim de todo título: não repetir
    f = [FAMS[k][1].lower() for k in x['fam']]
    de = '%s original: %s. Veja notas, fixação, quando usar e com que perfume ele parece na @LOJABIT.' % (q, x['_h'])
    if len(de) > 158: de = '%s original, %s. Notas, fixação, quando usar e perfumes parecidos na @LOJABIT.' % (q, e_lista(f))
    return t, de


def conferir(X):
    er = []
    for x in X:
        for k in 'FTCBhiseqpfx':
            if not x.get('_' + k): er.append('%s %s: falta %s' % (x['id'], x['n'], k))
        if len(x.get('_e', '').split(' / ')) != 3: er.append('%s: evolução sem 3 partes' % x['n'])
        if '|' not in x.get('_f', ''): er.append('%s: pergunta sem |' % x['n'])
        if any(f not in FAMS for f in x['fam']): er.append('%s: família desconhecida %s' % (x['n'], x['fam']))
        if x['m'] not in PAIS: er.append('%s: marca sem país (%s)' % (x['n'], x['m']))
        t = ' '.join(v for k, v in x.items() if k.startswith('_')); m = FORA.search(t)
        if m: er.append('%s: palavra a evitar (%s)' % (x['n'], m.group(0)))
        d, ok = monta(x)
        if not ok: er.append('%s: sem "Em resumo"' % x['n'])
    ids = [x['id'] for x in X]
    if len(set(ids)) != len(ids): er.append('id repetido')
    return er


def religar(X, gravar):
    """Refaz só o parágrafo "Com que perfume o X parece?" com os links que valem hoje (à venda e esgotados com página)."""
    req = GP._api(); f = json.load(open(FEITOS, encoding='utf-8')) if os.path.exists(FEITOS) else {}
    n = 0
    for x in X:
        p = json.loads(req('GET', '/produto/' + x['id'])[1]); d = p.get('descricao_completa') or ''
        if p.get('removido'): continue
        m = re.search(r'(<h3>Com que perfume [^<]*parece\?</h3>\s*<p>)([\s\S]*?)(</p>)', d)
        novo = liga(x['_p'], x)
        if not m or m.group(2) == novo: continue
        a, b = (set(re.findall(r'href="([^"]+)"', t)) for t in (m.group(2), novo)); n += 1
        print(x['id'], x['n'], '| +', ', '.join(sorted(u.rsplit('/', 1)[-1] for u in b - a)) or '-', '| -', ', '.join(sorted(u.rsplit('/', 1)[-1] for u in a - b)) or '-', flush=True)
        if gravar: req('PUT', '/produto/' + x['id'], {'descricao_completa': d[:m.start(2)] + novo + d[m.end(2):]})
    print(n, 'páginas com links novos')


def completa(p):
    """(descrição nova, o que entrou) de uma página que já tem o corpo no padrão, só sem os blocos mais novos."""
    d = p.get('descricao_completa') or ''; pid = str(p['id']); feito = []
    li = lambda r: RP._li(d, r)
    est = re.search(r'Estilo olfativo:</strong>([\s\S]*?)</p>', d); est = [re.sub('<[^>]+>', '', a).strip() for a in re.findall(r'<a [^>]*>(.*?)</a>', est.group(1))] if est else []
    fam = [k for k, v in FAMS.items() if any(v[1][:6].lower() == e[:6].lower() for e in est)]
    marca = re.sub(r'\s*\(.*', '', li('Marca')); marca = marca.split(',')[0].strip()
    casa = next((c for c in sorted(PD.CASAS, key=len, reverse=True) if marca and (c.lower().startswith(marca.lower()) or marca.lower().startswith(c.lower()))), '')
    m = re.search(r'<h3>Quanto tempo dura [oa] (.+?)\?', d) or re.search(r'<h3>Qual é a sensação d[oa] (.+?)\?', d)
    curto = RP._txt(m.group(1)) if m else re.sub(r'^Perfume (?:Árabe|Importado|de Nicho) ', '', p['nome'])
    art = 'a' if re.search(r'<h3>Qual é a sensação da ', d) else 'o'
    perf = [q for q in PD.PERFUMISTAS if q in (li('Perfumista') + ' ' + li('Perfumistas'))]
    fx, pj = li('Fixação').lower(), li('Projeção').lower()
    x = 5 if 'muito longa' in fx else 4 if 'longa' in fx else 2 if re.search('leve|curta|fraca', fx) else 3
    j = 4 if re.search('forte|enorme', pj) else 2 if re.search('suave|íntima|discreta', pj) else 3
    t = 'A' if 'Árabe' in p['nome'] else 'N' if 'de Nicho' in p['nome'] else 'I'
    if '<h3>A história d' not in d and pid not in {k for k, v in PD.PERFUMES['produtos'].items() if v.get('hist')} and casa:
        PD.PERFUMES['produtos'].setdefault(pid, {}).update({'curto': curto, 'art': art, 'casa': casa, 'perf': perf, 'vs': [], 'so_casa': time.strftime('%Y-%m-%d')})
    S = PD.secoes(pid)
    if S and '<h3>Perguntas frequentes</h3>' in d and '<h3>A história d' not in d: d = PD.aplica(d, S); feito.append('dossiê')
    if 'Dúvidas de quem compra' not in d and 'Pirâmide olfativa' in d and '<h3>Perguntas frequentes</h3>' in d:
        GP.BASE[pid] = {'i': pid, 'n': curto, 'm': marca, 't': t, 'fa': [i for i, f in enumerate(GP.FAM) if f in {NOME_BASE.get(k, k) for k in fam}], 'o': [], 's': [[5, 0, 1]] if '5 ml' in li('Tamanhos na @LOJABIT') else [], 'x': x, 'j': j, 'c': li('Concentração')}
        try: d = GP.aplica(d, GP.bloco(pid)); feito.append('dúvidas')
        finally: GP.BASE.pop(pid, None)
    if 'Em resumo' not in d and RP.padrao(d.replace('\r\n', '\n')) or 'Em resumo' not in d and RP.padrao(d):
        nd, b = RP.aplica(d)
        if b: d = nd; feito.append('em resumo')
    return d, feito


def completar(a):
    req = GP._api(); bk = os.path.expanduser('~/backup-refazer'); os.makedirs(bk, exist_ok=True)
    for pid in [i for i in a if i.isdigit()]:
        p = json.loads(req('GET', '/produto/' + pid)[1]); d, feito = completa(p); r = ''
        if feito and '--gravar' in a:
            json.dump(p, open(os.path.join(bk, pid + '.json'), 'w'), ensure_ascii=False)
            c, _ = req('PUT', '/produto/' + pid, {'descricao_completa': d}); q = json.loads(req('GET', '/produto/' + pid)[1])
            r = 'ok' if q['descricao_completa'] == d and q['nome'] == p['nome'] and q['url'] == p['url'] else 'ERRO %s' % c
        print(pid, p['nome'], '|', ', '.join(feito) or 'nada a completar', '|', r, flush=True)
    if '--gravar' in a: json.dump(PD.PERFUMES, open(os.path.join(AQUI, 'perfumes_dossie_perfumes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def main():
    a = sys.argv[1:]
    if a and a[0] == '--completar': return completar(a[1:])
    if len(a) < 2: sys.exit(__doc__)
    X = ler(a[0])
    if a[1] == '--conferir':
        er = conferir(X); print(len(X), 'blocos;', len(er), 'problemas'); print('\n'.join(er)); return
    if a[1] == '--religar': return religar(X, '--gravar' in a)
    if a[1] == '--registrar':
        f = json.load(open(FEITOS, encoding='utf-8')) if os.path.exists(FEITOS) else {}
        for x in X: f[x['id']] = {'n': x['n'], 'm': x['m']}
        json.dump(f, open(FEITOS, 'w', encoding='utf-8'), ensure_ascii=False, indent=0); print(len(f), 'registrados'); return
    if a[1] == '--mostrar':
        for x in X:
            if x['id'] in a[2:]: print(nome(x)); print(seo(x)); print(monta(x)[0])
        return
    req = GP._api(); bk = os.path.expanduser('~/backup-refazer'); os.makedirs(bk, exist_ok=True)
    if conferir(X): sys.exit('há problemas: rode --conferir')
    for x in X:
        ids = [i for i in a[2:] if i.isdigit()]
        if ids and x['id'] not in ids: continue
        c, t = req('GET', '/produto/' + x['id']); p = json.loads(t)
        if p.get('removido') or '<h3>Em resumo</h3>' in (p.get('descricao_completa') or '') and '--de-novo' not in a: print(x['id'], x['n'], '| já refeito ou excluído'); continue
        if '--de-novo' not in a: json.dump(p, open(os.path.join(bk, x['id'] + '.json'), 'w'), ensure_ascii=False)
        d, _ = monta(x); T, D = seo(x)
        c, t = req('PUT', '/produto/' + x['id'], {'nome': nome(x), 'descricao_completa': d})
        c2, _ = req('PUT', '/seo/' + str(p['seo']).rstrip('/').split('/')[-1], {'title': T, 'description': D})
        q = json.loads(req('GET', '/produto/' + x['id'])[1])
        ok = q['nome'] == nome(x) and 'Em resumo' in (q['descricao_completa'] or '') and q['url'] == p['url'] and not q['ativo'] == (not p['ativo'])
        print(x['id'], nome(x), '|', 'ok' if ok else 'ERRO %s' % c, '| seo %s %s' % (c2, 'ok' if q.get('seo_title') == T else q.get('seo_title')), '| %d letras' % len(d), flush=True)
    json.dump(PD.PERFUMES, open(os.path.join(AQUI, 'perfumes_dossie_perfumes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    f = json.load(open(FEITOS, encoding='utf-8')) if os.path.exists(FEITOS) else {}
    f.update({x['id']: {'n': x['n'], 'm': x['m']} for x in X}); json.dump(f, open(FEITOS, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)


if __name__ == '__main__':
    main()
