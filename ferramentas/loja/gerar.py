"""Catálogo das lojas do Facebook, Instagram e WhatsApp da @LOJABIT (11/12/2026).

Pedido do Nevander: nas lojas da Meta o cliente não pode achar que está comprando o frasco
de 100 ml pelo preço do decant de 5 ml. Por isso cada perfume vira dois produtos separados:

  - "Decant 5, 10 ou 30 ml · <perfume>"  (um grupo com o tamanho para escolher, cada um com seu preço
    e a foto do decant daquele tamanho, no modelo de foto do site);
  - "Frasco lacrado 100 ml · <perfume>"  (a foto do frasco com o selo "FRASCO 100 ML / LACRADO DE FÁBRICA").

Este script lê o feed do site (googlemerchant.xml, com as variações e preços de hoje) e grava,
na pasta do ramo "loja":
  feed.csv      os produtos novos das lojas (todos com disabled_capabilities ['da'],
                para NÃO entrarem nos anúncios de catálogo que já rodam);
  esconder.csv  feed complementar que tira das LOJAS (mini_shops) os produtos antigos de perfume do
                catálogo LOJABIT 2022, sem tirá-los dos anúncios;
  fotos.json    de onde veio cada foto; img/<grupo>/...  as fotos;
  mais_vendidos.json  os perfumes mais vendidos de cada família (15/12/2026), na ordem "mais vendidos" das
                páginas do próprio site. Os escolhidos saem no feed com o custom_label_4 preenchido
                (maisvendido-grife-masculino, maisvendido-grife-feminino, maisvendido-arabe-masculino,
                maisvendido-arabe-feminino e maisvendido-nicho); as categorias "Mais vendidos" das lojas
                são conjuntos da Meta filtrados por esse rótulo, então se atualizam sozinhas.

Foto que falta (perfume novo no site) é gerada aqui com o mesmo gerador das fotos do site
(v3/v3gen.py para os decants e v3/frasco_v3.py para o frasco). Produto sem foto fica fora do feed
até a foto existir: nunca vai foto errada.

Uso: python3 gerar.py --dir PASTA_DO_RAMO_LOJA [--gerar] [--max-novas 60]
"""
import argparse, csv, hashlib, html, io, json, os, re, sys, time, unicodedata, urllib.request
import xml.etree.ElementTree as ET

GM_URL = 'https://www.lojabit.com/xml/2cabf/googlemerchant.xml'
FB_URL = 'https://www.lojabit.com/xml/84348/facebook.xml'
BASE_URL = 'https://raw.githubusercontent.com/suedgrisoni/lojabit-site/loja/'
G = '{http://base.google.com/ns/1.0}'
DECANTS = (5, 10, 30)
CATEGORIA_GOOGLE = '479'  # Saúde e beleza > Cuidados pessoais > Cosméticos > Perfumes e colônias
LADO = 1000               # tamanho final das fotos (px)
MIN_GRUPOS = 300          # proteção: feed do site com menos grupos de perfume que isso = erro, não grava nada
AQUI = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------- leitura do site
def baixar(url, tentativas=4, agente='lojabit-catalogo/1.0', espera=90):
    erro = None
    for i in range(tentativas):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': agente})
            with urllib.request.urlopen(req, timeout=espera) as r:
                return r.read()
        except Exception as e:  # rede instável: tenta de novo com espera crescente
            erro = e
            time.sleep(5 * (i + 1))
    raise RuntimeError(f'não consegui baixar {url}: {erro}')


def txt(it, campo):
    e = it.find(G + campo)
    if e is None:
        e = it.find(campo)
    return html.unescape(e.text.strip()) if e is not None and e.text else ''


def preco(v):
    m = re.search(r'(\d+(?:\.\d+)?)', v or '')
    return float(m.group(1)) if m else 0.0


def ml_do_id(i):
    m = re.search(r'-(\d+)ml$', i or '')
    return int(m.group(1)) if m else None


def familia(tipos):
    t = ' '.join(tipos)
    if 'Nicho' in t:
        return 'nicho'
    if 'Árabe' in t:
        return 'arabe'
    if 'Importado' in t:
        return 'grife'
    return 'outro'


def genero(tipos):
    t = ' '.join(tipos).lower()
    m, f = 'masculino' in t, 'feminino' in t
    if 'unissex' in t or (m and f):
        return 'unissex'
    return 'masculino' if m else ('feminino' if f else '')


def nome_perfume(titulo):
    """'Perfume Árabe Lattafa Khamrah Eau de Parfum' -> 'Lattafa Khamrah Eau de Parfum'."""
    n = re.sub(r'^\s*Perfume\s+(Árabe|de Nicho|Importado)\s+', '', titulo.strip(), flags=re.I)
    n = re.sub(r'^\s*Perfume\s+', '', n, flags=re.I)
    return re.sub(r'\s+', ' ', n).strip()


CONC = [(r'Extrait de Parfum', 'EXTRAIT'), (r'Eau de Parfum', 'EDP'), (r'Eau de Toilette', 'EDT'),
        (r'Eau de Cologne', 'EDC'), (r'Parfum Concentré', 'PARFUM'), (r'Cologne', 'EDC'), (r'Parfum', 'PARFUM')]
EXTRA = r'(?:\s+(?:Intense|Extrême|Extreme|Concentré))?'


def tira_marca(n, marca, marcas):
    """Tira a marca do começo do nome. Sem marca no feed, usa a mais longa conhecida que combine."""
    cands = [marca] if marca else sorted(marcas, key=len, reverse=True)
    for m in cands:
        if m and n.lower().startswith(m.lower() + ' '):
            return n[len(m) + 1:]
    if marca:  # marca do feed maior que a do nome (ex.: "BDK Parfums Paris" x "BDK Parfums Gris Charnel")
        mt, nt = marca.split(), n.split()
        k = 0
        while k < len(mt) and k < len(nt) - 1 and mt[k].lower() == nt[k].lower():
            k += 1
        if k:
            return ' '.join(nt[k:])
    return n


def etiqueta(nome, marca, marcas=()):
    """Nome da etiqueta do decant: só o perfume, sem a marca e sem a concentração do fim
    (regra da rotina de fotos). Devolve (etiqueta, abreviação da concentração)."""
    n = re.sub(r'\([^)]*\)', '', nome).strip()
    n = tira_marca(n, marca, marcas)
    conc = ''
    for pad, ab in CONC:
        m = re.search(r'\s+' + pad + EXTRA + r'\s*$', n, flags=re.I)
        if m:
            conc = ab
            n = n[:m.start()]
            break
    n = re.sub(r'\s+', ' ', n).strip(' -·')
    return (n or nome).upper(), conc


def grupos_do_site(raw):
    itens = ET.fromstring(raw).findall('.//item')
    grupos = {}
    for it in itens:
        gid = txt(it, 'item_group_id')
        vid = txt(it, 'id')
        ml = ml_do_id(vid)
        if not gid or not ml:
            continue
        g = grupos.setdefault(gid, {'var': {}})
        g['var'][ml] = {
            'id': vid, 'preco': preco(txt(it, 'price')), 'promo': preco(txt(it, 'sale_price')),
            'estoque': txt(it, 'availability') or 'out of stock', 'link': txt(it, 'link'),
        }
        if 'titulo' not in g:
            tipos = [html.unescape(e.text) for e in it.findall(G + 'product_type') if e.text]
            g.update(titulo=txt(it, 'title'), marca=txt(it, 'brand'), img=txt(it, 'image_link'),
                     desc=txt(it, 'description'), tipos=tipos)
    out = {}
    for gid, g in grupos.items():
        dec = [m for m in DECANTS if m in g['var']]
        fr = [m for m in g['var'] if m not in DECANTS and m >= 40]
        if not dec and not fr:
            continue
        g['dec'] = dec
        g['fr'] = sorted(fr)
        g['nome'] = nome_perfume(g['titulo'])
        g['familia'] = familia(g['tipos'])
        g['genero'] = genero(g['tipos'])
        out[gid] = g
    # etiqueta: com a concentração só quando outro perfume da loja tem a mesma etiqueta
    contagem = {}
    marcas = {g['marca'] for g in out.values() if g['marca']}
    for g in out.values():
        g['etq'], g['conc'] = etiqueta(g['nome'], g['marca'], marcas)
        contagem[g['etq']] = contagem.get(g['etq'], 0) + 1
    for g in out.values():
        if contagem[g['etq']] > 1 and g['conc']:
            g['etq'] = f"{g['etq']} {g['conc']}"
    return out


# ---------------------------------------------------------------- fotos
def chave(gid):
    return re.sub(r'[^A-Za-z0-9_-]', '_', gid)


def caminho(gid, tipo, ml):
    return f'img/{chave(gid)}/{tipo}-{ml}ml.jpg'


def salvar_jpg(im, destino):
    from PIL import Image
    im = im.convert('RGB')
    if im.size != (LADO, LADO):
        im = im.resize((LADO, LADO), Image.LANCZOS)
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    im.save(destino, quality=82, optimize=False, progressive=True)


def foto_do_site_2000(url, tmp):
    from PIL import Image
    grande = re.sub(r'/\d+x\d+/', '/2500x2500/', url)
    im = Image.open(io.BytesIO(baixar(grande))).convert('RGB')
    im.resize((2000, 2000), Image.LANCZOS).save(tmp, quality=95)
    return tmp


def gerar_fotos(gid, g, pasta, fotos, faltam):
    """Gera as fotos que faltam deste perfume (decants e frasco). Devolve quantas gerou."""
    sys.path.insert(0, os.path.join(AQUI, 'v3'))
    import v3gen, frasco_v3
    from PIL import Image
    tmp = os.path.join(AQUI, 'v3', f'frasco-{os.getpid()}.jpg')
    saida = os.path.join(AQUI, 'v3', f'saida-{os.getpid()}.jpg')
    feitas = 0
    if 'notas' in g['img'].lower():
        # a 1ª foto do site é a foto com as notas: não dá para montar decant/frasco com ela
        raise RuntimeError('a 1ª foto do site é a foto com notas; falta a foto só do frasco')
    try:
        foto_do_site_2000(g['img'], tmp)
        for tipo, ml in faltam:
            rel = caminho(gid, tipo, ml)
            if tipo == 'decant':
                v3gen.foto(tmp, g['etq'], ml, saida)
            else:
                frasco_v3.foto(tmp, ml, saida)
            salvar_jpg(Image.open(saida), os.path.join(pasta, rel))
            NOVAS.append(rel)
            fotos.setdefault(gid, {})[f'{tipo}-{ml}'] = {'arq': rel, 'origem': 'gerada', 'etq': g['etq'],
                                                       'quando': time.strftime('%Y-%m-%d'),
                                                       'h': hash_arq(os.path.join(pasta, rel))}
            feitas += 1
    finally:
        for f in (tmp, saida):
            if os.path.exists(f):
                os.remove(f)
    return feitas


EXISTENTES = set()   # fotos que já estão no ramo (lista do git, sem baixar o conteúdo)
NOVAS = []           # fotos gravadas nesta rodada


def existe(pasta, rel):
    return rel in EXISTENTES or os.path.exists(os.path.join(pasta, rel))


def hash_arq(p):
    h = hashlib.sha1()
    with open(p, 'rb') as f:
        h.update(f.read())
    return h.hexdigest()[:10]


# ---------------------------------------------------------------- textos
def reais(v):
    return 'R$ ' + f'{v:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')


def lista_tamanhos(ms):
    t = [str(m) for m in ms]
    return (', '.join(t[:-1]) + ' ou ' + t[-1]) if len(t) > 1 else t[0]


def resumo_site(desc, limite=1500):
    d = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', desc or '')).strip()
    if len(d) <= limite:
        return d
    corte = d.rfind('. ', 0, limite)
    return d[:corte + 1] if corte > 500 else d[:limite]


def link_meta(url):
    """Link do produto com a origem certa nos relatórios (lojas da Meta), mantendo o ?sku= da variação."""
    base, _, q = url.partition('?')
    params = [p for p in q.split('&') if p and not p.startswith('utm_')]
    params = ['utm_source=facebook', 'utm_medium=loja_meta', 'utm_campaign=lojas_fb_ig_wa'] + params
    return base + '?' + '&'.join(params)


def valor(v):
    return f'{v:.2f} BRL'


# ---------------------------------------------------------------- mais vendidos
# Pedido do Nevander (15/12/2026): categorias "Mais vendidos" nas lojas, na frente das outras:
# 20 de designer (10 masculinos e 10 femininos), 20 árabes (10 e 10) e 20 de nicho.
# A ordem vem das páginas do próprio site com ?sort=mais_vendidos (a mesma leitura que o concierge já usa).
# O site não informa o período dessa ordem. Ela é relida uma vez por dia; a escolha é refeita toda hora
# com o estoque do momento (perfume esgotado sai e entra o próximo da ordem).
MV_PAGINAS = {
    'grife': 'https://www.lojabit.com/perfumes-importados',
    'arabe': 'https://www.lojabit.com/perfumes-arabes',
    'nicho': 'https://www.lojabit.com/perfumes-de-nicho-alta-perfumaria',
}
MV_COTAS = {   # família -> ((gênero, quantos), ...); gênero '' = qualquer um
    'grife': (('masculino', 10), ('feminino', 10)),
    'arabe': (('masculino', 10), ('feminino', 10)),
    'nicho': (('', 20),),
}
MV_MAX_PAG = 6       # páginas lidas por família (40 perfumes por página)
MV_MIN_ORDEM = 20    # menos que isso numa família = leitura com problema: vale a ordem guardada
MV_ITEM = re.compile(r'<div class="listagem-item([^"]*)"\s+data-id="(\d+)">(.*?)'
                     r'(?=<div class="listagem-item|<div class="pagination|</section|<footer)', re.S)
MV_MASC = re.compile(r"\b(pour homme|homme|for him|for men|man|men|uomo|him|male|masculino)\b", re.I)
MV_FEM = re.compile(r"\b(pour femme|femme|for her|for women|woman|women|donna|her|lady|girl|miss|mademoiselle|"
                    r"elle|female|feminino)\b", re.I)


def caminho_url(u):
    """'https://www.lojabit.com/perfume-x?sku=1' -> '/perfume-x'."""
    u = re.sub(r'^https?://[^/]+', '', (u or '').strip())
    return re.split(r'[?#]', u, maxsplit=1)[0].rstrip('/')


def hoje_brasilia():
    return time.strftime('%Y-%m-%d', time.gmtime(time.time() - 3 * 3600))


def ordem_do_site(url):
    """Caminhos dos produtos de uma página de categoria do site, na ordem "mais vendidos"."""
    ordem = []
    for pg in range(1, MV_MAX_PAG + 1):
        h = baixar(url + '?sort=mais_vendidos' + (f'&pagina={pg}' if pg > 1 else ''), tentativas=2,
                   agente='Mozilla/5.0 (compatible; lojabit-catalogo/1.0)', espera=40).decode('utf-8', 'replace')
        novos = 0
        for _classes, _pid, bloco in MV_ITEM.findall(h):
            m = re.search(r'<a href="([^"]+)" class="produto-sobrepor"', bloco)
            c = caminho_url(html.unescape(m.group(1))) if m else ''
            if c and c not in ordem:
                ordem.append(c)
                novos += 1
        if not novos:   # página vazia ou repetida: acabou a categoria
            break
        time.sleep(1.5)
    return ordem


def ler_ordens(guardado):
    """Ordem "mais vendidos" de cada família. Relê o site uma vez por dia; se a leitura falhar ou vier
    curta demais, continua valendo a última ordem guardada (e tenta de novo na próxima rodada)."""
    ordens = dict(guardado.get('ordem') or {})
    erros = []
    if guardado.get('lido_em') == hoje_brasilia() and all(len(ordens.get(f) or []) >= MV_MIN_ORDEM for f in MV_PAGINAS):
        return ordens, guardado.get('lido_em'), erros
    completo = True
    for fam, url in MV_PAGINAS.items():
        try:
            o = ordem_do_site(url)
            if len(o) < MV_MIN_ORDEM:
                raise RuntimeError(f'a página veio com só {len(o)} produtos')
            ordens[fam] = o
        except Exception as e:   # o catálogo não pode parar por causa da lista de mais vendidos
            completo = False
            erros.append(f'mais vendidos ({fam}): {e}')
            break                # site fora do ar ou lento: não insiste nas outras famílias nesta rodada
    return ordens, (hoje_brasilia() if completo else guardado.get('lido_em')), erros


def genero_mv(g, caminho, base_generos):
    """Gênero para a lista de mais vendidos: categoria do site; sem ela, o gênero da base do concierge;
    sem ele, o nome do perfume ("Pour Homme", "Woman"...). O que sobrar é unissex."""
    if g['genero'] in ('masculino', 'feminino'):
        return g['genero']
    b = {'M': 'masculino', 'F': 'feminino'}.get(base_generos.get(caminho, ''))
    if b:
        return b
    m, f = bool(MV_MASC.search(g['nome'])), bool(MV_FEM.search(g['nome']))
    if m != f:
        return 'masculino' if m else 'feminino'
    return 'unissex'


def escolher_mais_vendidos(grupos, por_grupo, ordens, base_generos):
    """Devolve ({gid: rótulo}, {rótulo: [perfumes escolhidos, na ordem do site]}).
    Só entra perfume que está no feed (tem foto) e tem algum tamanho em estoque agora."""
    por_caminho = {}
    for gid, g in grupos.items():
        for v in g['var'].values():
            c = caminho_url(v['link'])
            if c:
                por_caminho.setdefault(c, gid)
    rotulos, escolhidos = {}, {}
    for fam, cotas in MV_COTAS.items():
        vagas = dict(cotas)
        for pos, c in enumerate(ordens.get(fam) or [], 1):
            if not any(vagas.values()):
                break
            gid = por_caminho.get(c)
            if not gid or gid in rotulos or grupos[gid]['familia'] != fam:
                continue
            if not any(l['availability'] == 'in stock' for l in por_grupo.get(gid, [])):
                continue
            gen = genero_mv(grupos[gid], c, base_generos)
            chave = gen if gen in vagas else ('' if '' in vagas else None)
            if chave is None or vagas[chave] <= 0:
                continue
            vagas[chave] -= 1
            rot = f'maisvendido-{fam}' + (f'-{chave}' if chave else '')
            rotulos[gid] = rot
            escolhidos.setdefault(rot, []).append({'posicao': pos, 'perfume': grupos[gid]['nome'], 'genero': gen,
                                                    'grupo': gid, 'pagina': c})
    return rotulos, escolhidos


def generos_da_base(arq):
    """{'/perfume-x': 'M'|'F'|'U'} da base do concierge (concierge/base.json). Sem o arquivo: vazio."""
    try:
        return {i['u']: i.get('g', '') for i in json.load(open(arq, encoding='utf-8'))['itens'] if i.get('u')}
    except Exception:
        return {}


# ---------------------------------------------------------------- feed
CAMPOS = ['id', 'item_group_id', 'title', 'description', 'availability', 'condition', 'price', 'sale_price',
          'link', 'image_link', 'additional_image_link', 'brand', 'google_product_category', 'size',
          'custom_label_0', 'custom_label_1', 'custom_label_2', 'custom_label_3', 'custom_label_4',
          'disabled_capabilities']


def linhas_do_grupo(gid, g, fotos, pasta):
    linhas = []
    nome = g['nome']
    base = resumo_site(g['desc'])
    fr_txt = ', '.join(f'"Frasco lacrado {m} ml · {nome}"' for m in g['fr'])
    if g['dec']:
        tam = lista_tamanhos(g['dec'])
        precos = '; '.join(f"{m} ml {reais(g['var'][m]['promo'] or g['var'][m]['preco'])}" for m in g['dec'])
        desc = (f'DECANT, não é o frasco inteiro: você recebe {nome} no frasquinho de vidro com borrifador, '
                f'retirado na hora do frasco original. Escolha o tamanho: {precos}. Perfume original.')
        if fr_txt:
            desc += f' Quer o frasco inteiro? Veja {fr_txt} na aba Frascos lacrados.'
        if base:
            desc += '\n\n' + base
        for m in g['dec']:
            f = fotos.get(gid, {}).get(f'decant-{m}')
            if not f or not existe(pasta, f['arq']):
                continue
            v = g['var'][m]
            if v['preco'] <= 0 or not v['link']:
                continue
            linhas.append({
                'id': v['id'], 'item_group_id': f'{gid}-DECANT',
                'title': f'Decant {tam} ml · {nome}'[:200],
                'description': desc[:9000],
                'availability': 'in stock' if v['estoque'] == 'in stock' else 'out of stock',
                'condition': 'new', 'price': valor(v['preco']),
                'sale_price': valor(v['promo']) if 0 < v['promo'] < v['preco'] else '',
                'link': link_meta(v['link']),
                'image_link': f"{BASE_URL}{f['arq']}?v={f.get('h') or hash_arq(os.path.join(pasta, f['arq']))}",
                'additional_image_link': g['img'],
                'brand': g['marca'] or 'LOJABIT', 'google_product_category': CATEGORIA_GOOGLE,
                'size': f'Decant {m} ml',
                'custom_label_0': 'decant', 'custom_label_1': g['familia'], 'custom_label_2': g['genero'],
                'custom_label_3': 'lojas2026', 'disabled_capabilities': "['da']",
            })
    for m in g['fr']:
        f = fotos.get(gid, {}).get(f'frasco-{m}')
        v = g['var'][m]
        if not f or not existe(pasta, f['arq']) or v['preco'] <= 0 or not v['link']:
            continue
        desc = f'FRASCO LACRADO DE FÁBRICA: {nome}, {m} ml, perfume original.'
        if g['dec']:
            desc += f' Quer provar antes? Também temos o decant de {lista_tamanhos(g["dec"])} ml na aba Decants.'
        if base:
            desc += '\n\n' + base
        linhas.append({
            'id': v['id'], 'item_group_id': f'{gid}-FRASCO',
            'title': f'Frasco lacrado {m} ml · {nome}'[:200],
            'description': desc[:9000],
            'availability': 'in stock' if v['estoque'] == 'in stock' else 'out of stock',
            'condition': 'new', 'price': valor(v['preco']),
            'sale_price': valor(v['promo']) if 0 < v['promo'] < v['preco'] else '',
            'link': link_meta(v['link']),
            'image_link': f"{BASE_URL}{f['arq']}?v={f.get('h') or hash_arq(os.path.join(pasta, f['arq']))}",
            'additional_image_link': g['img'],
            'brand': g['marca'] or 'LOJABIT', 'google_product_category': CATEGORIA_GOOGLE,
            'size': f'Frasco {m} ml',
            'custom_label_0': 'frasco', 'custom_label_1': g['familia'], 'custom_label_2': g['genero'],
            'custom_label_3': 'lojas2026', 'disabled_capabilities': "['da']",
        })
    return linhas


def escrever_csv(caminho_csv, campos, linhas):
    tmp = caminho_csv + '.tmp'
    with open(tmp, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=campos, extrasaction='ignore')
        w.writeheader()
        for l in linhas:
            w.writerow(l)
    os.replace(tmp, caminho_csv)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', required=True, help='pasta de trabalho do ramo "loja"')
    ap.add_argument('--gerar', action='store_true', help='gerar as fotos que faltam')
    ap.add_argument('--max-novas', type=int, default=60, help='máximo de perfumes com foto nova por rodada')
    ap.add_argument('--gm', default=GM_URL)
    ap.add_argument('--fb', default=FB_URL)
    ap.add_argument('--lista', help='arquivo com as fotos que já existem no ramo (git ls-tree)')
    ap.add_argument('--base', default=os.path.join(AQUI, '..', '..', 'concierge', 'base.json'),
                    help='base do concierge, usada só para o gênero na lista de mais vendidos')
    a = ap.parse_args()
    pasta = a.dir
    if a.lista and os.path.exists(a.lista):
        EXISTENTES.update(l.strip() for l in open(a.lista, encoding='utf-8') if l.strip())
    arq_fotos = os.path.join(pasta, 'fotos.json')
    fotos = json.load(open(arq_fotos, encoding='utf-8')) if os.path.exists(arq_fotos) else {}

    grupos = grupos_do_site(baixar(a.gm))
    if len(grupos) < MIN_GRUPOS:
        sys.exit(f'ERRO: o feed do site veio com só {len(grupos)} perfumes (mínimo {MIN_GRUPOS}). Nada foi gravado.')

    # fotos que faltam
    geradas, pendentes, erros = 0, [], []
    for gid, g in grupos.items():
        faltam = [('decant', m) for m in g['dec'] if f'decant-{m}' not in fotos.get(gid, {})]
        faltam += [('frasco', m) for m in g['fr'] if f'frasco-{m}' not in fotos.get(gid, {})]
        if not faltam:
            continue
        if not a.gerar or len([1 for x in pendentes if x[1]]) >= a.max_novas:
            pendentes.append((gid, False))
            continue
        try:
            geradas += gerar_fotos(gid, g, pasta, fotos, faltam)
            pendentes.append((gid, True))
        except Exception as e:  # um perfume com problema não pode parar os outros
            erros.append(f"{g['titulo']}: {e}")
    json.dump(fotos, open(arq_fotos, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)

    linhas, por_grupo = [], {}
    for gid in sorted(grupos):
        por_grupo[gid] = linhas_do_grupo(gid, grupos[gid], fotos, pasta)
        linhas += por_grupo[gid]
    n_dec = sum(1 for l in linhas if l['custom_label_0'] == 'decant')
    if n_dec < MIN_GRUPOS:
        sys.exit(f'ERRO: só {n_dec} decants com foto. Nada foi gravado (feed anterior continua valendo).')

    # mais vendidos: rótulo custom_label_4 nos perfumes escolhidos (decant e frasco)
    arq_mv = os.path.join(pasta, 'mais_vendidos.json')
    try:
        guardado = json.load(open(arq_mv, encoding='utf-8'))
    except Exception:
        guardado = {}
    ordens, lido_em, erros_mv = ler_ordens(guardado)
    rotulos, escolhidos = escolher_mais_vendidos(grupos, por_grupo, ordens, generos_da_base(a.base))
    for gid, rot in rotulos.items():
        for l in por_grupo[gid]:
            l['custom_label_4'] = rot
    json.dump({'fonte': 'ordem "mais vendidos" das páginas de categoria do site (o site não informa o período)',
               'lido_em': lido_em, 'paginas': MV_PAGINAS, 'escolhidos': escolhidos, 'ordem': ordens},
              open(arq_mv, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

    escrever_csv(os.path.join(pasta, 'feed.csv'), CAMPOS, linhas)

    # esconder das lojas os produtos antigos de perfume (continuam nos anúncios)
    fb = ET.fromstring(baixar(a.fb)).findall('.//item')
    antigos = [txt(it, 'id') for it in fb if txt(it, 'id') in grupos]
    escrever_csv(os.path.join(pasta, 'esconder.csv'), ['id', 'disabled_capabilities'],
                 [{'id': i, 'disabled_capabilities': "['mini_shops']"} for i in antigos])

    status = {
        'quando': time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()),
        'perfumes': len(grupos), 'itens_no_feed': len(linhas), 'decants': n_dec,
        'frascos': len(linhas) - n_dec, 'antigos_escondidos': len(antigos),
        'fotos_geradas_agora': geradas, 'sem_foto_ainda': len([1 for x in pendentes if not x[1]]),
        'mais_vendidos': {r: len(v) for r, v in sorted(escolhidos.items())}, 'mais_vendidos_lido_em': lido_em,
        'erros': (erros_mv + erros)[:30],
    }
    json.dump(status, open(os.path.join(pasta, 'status.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    with open(os.path.join(pasta, 'novas.txt'), 'w', encoding='utf-8') as f:
        f.write(''.join(r + '\n' for r in NOVAS))
    print(json.dumps(status, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
