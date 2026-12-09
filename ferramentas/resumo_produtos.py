#!/usr/bin/env python3
"""Bloco "Em resumo" no alto da descrição de cada perfume (09/12/2026, item 6 das melhorias aprovadas pelo Nevander:
"6 sim, vamos fazer também", "precisa ser feito com cuidado, inteligência e bem feito").

Logo depois da abertura (o parágrafo de apresentação, antes da 1ª seção), a descrição ganha:

    <h3>Em resumo</h3>
    <ul>
    <li><strong>O que é:</strong> Eau de Parfum floral, frutado e doce da Lattafa (Emirados Árabes Unidos), lançado em 2022, classificado como feminino.</li>
    <li><strong>Conhecido como:</strong> perfume da sereia.</li>               (só se a descrição já traz o apelido)
    <li><strong>Parece com:</strong> L'Interdit, da Givenchy.</li>               (só se a descrição já traz a comparação)
    <li><strong>Fixação e projeção:</strong> fixação longa e projeção moderada.</li>
    <li><strong>Quando usar:</strong> Brilha no outono e no inverno, em noites frescas, jantares, encontros e festas.</li>
    <li><strong>Na @LOJABIT:</strong> original, em decants de 5 ml, 10 ml e 30 ml e frasco de 100 ml.</li>
    </ul>

Tudo sai da PRÓPRIA descrição (ficha técnica, "Quanto tempo dura", "Quando usar", "Com que perfume parece"): o bloco
não inventa nada, só junta no topo o que a página já diz mais abaixo, para quem lê rápido e para as buscas com IA
(Google, ChatGPT, Gemini), que preferem a resposta curta logo no começo. Não tem preço (preço muda).

Seguro de rodar de novo: o bloco antigo é trocado pelo novo (nunca duplica). Só mexe em descrição no padrão do site
(tem "Estilo olfativo", "Ficha técnica" e "Perguntas frequentes"); guarda a descrição antiga antes de gravar e confere
depois que nome, url, SEO, categorias, marca e sku não mudaram.

Uso:
  python3 ferramentas/resumo_produtos.py --mostrar ID [ID...]     mostra o bloco (lê pela API, não grava)
  python3 ferramentas/resumo_produtos.py --gravar ID [ID...]      grava pela API (token em ~/.lb/li_token)
  python3 ferramentas/resumo_produtos.py --todos [--max N]        grava nos perfumes da base que ainda não têm o bloco
"""
import html, json, os, re, sys, time

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
import guias_produtos as GP                      # mesma API (_api) e mesma base do concierge

FEITOS = os.path.join(AQUI, 'resumo_produtos_feitos.json')
TITULO = 'Em resumo'
E = lambda s: html.escape(str(s), quote=False)


def _txt(s):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', '', s or '')).split())


def _li(d, rotulo):
    m = re.search(r'<li>\s*<strong>' + re.escape(rotulo) + r':</strong>\s*([\s\S]*?)</li>', d)
    return _txt(m.group(1)) if m else ''


def _lista_e(itens):
    itens = [i for i in itens if i]
    return itens[0] if len(itens) == 1 else ', '.join(itens[:-1]) + ' e ' + itens[-1] if itens else ''


def _sem_fim(s):
    return s.rstrip(' .;,')


# Apelidos do radar que não começam com "perfume" (claude/radar/apelidos-aplicados.json no projeto). Fora isso, só vale
# "conhecido como perfume ...": evita pegar frases como "conhecido como Club de Nuit Blue Iconic" ou "a casa do couro".
APELIDOS_SEM_PERFUME = {'asad preto', 'yara rosa', 'princesa da arábia'}


def campos(d):
    """Lê da descrição os fatos do resumo. Devolve dict (campos vazios ficam de fora do bloco)."""
    f = {}
    m = re.search(r'<strong>Estilo olfativo:</strong>([\s\S]*?)</p>', d)
    estilo = [s.strip().lower() for s in _txt(m.group(1)).split('·')] if m else []
    conc = re.sub(r'\s*\(.*?\)', '', _li(d, 'Concentração')).strip()
    marca = _li(d, 'Marca')
    ano = re.match(r'(\d{4})', _li(d, 'Lançamento'))
    quem = _sem_fim(_li(d, 'Para quem').split(';')[0])
    if len(quem) > 45 and ', ' in quem:          # "mais masculino, ideal para quem..." -> "mais masculino"
        quem = quem.split(', ')[0]
    if conc and marca:
        s = conc + (' ' + _lista_e(estilo) if estilo else '') + ' da ' + marca
        if ano:
            s += ', lançado em ' + ano.group(1)
        if quem:
            s += ', ' + quem
        f['O que é'] = s + '.'
    # apelido ("também é conhecido como perfume da sereia", "conhecido como \"Princesa da Arábia\"")
    t = _txt(d)
    m = re.search(r'conhecid[oa] como "?([^",.;]+?)"?(?:,| ou |\.|;| por )', t)
    if m and len(m.group(1)) < 60 and (m.group(1).lower().startswith('perfume') or m.group(1).strip().lower() in APELIDOS_SEM_PERFUME):
        ap = m.group(1).strip()
        m2 = re.search(r'conhecid[oa] como "?' + re.escape(ap) + r'"? ou "?([^",.;]+?)"?(?:,|\.|;| por )', t)
        f['Conhecido como'] = ap + (' ou ' + m2.group(1).strip() if m2 and len(m2.group(1)) < 60 else '') + '.'
    # comparação ("muito comparado ao L'Interdit (Givenchy)" / "ao Delina, da Parfums de Marly,")
    m = re.search(r'muito comparad[oa] (?:aos?|às?) ([^.;]+)', t)
    if m:
        r = m.group(1)
        m3 = re.match(r'(.+?) \(([^)]+)\)', r)
        prep = 'da'
        if m3:
            nome, casa = m3.group(1), m3.group(2)
        else:
            m4 = re.match(r'(.+?), (d[aoe]s?) ([A-Z][^,]+)', r)     # guarda "do Boticário", "de Jean Paul Gaultier"
            nome, casa, prep = (m4.group(1), m4.group(3), m4.group(2)) if m4 else (re.split(r',', r)[0], '', 'da')
        nome = re.sub(r' e (?:aos?|às?) ', ' e ', nome).strip()
        casa = casa.split(':')[0]
        nome = nome.split(':')[0]
        if 2 < len(nome) < 70 and '@LOJABIT' not in nome:
            f['Parece com'] = nome + (', %s %s' % (prep, casa.strip()) if casa else '') + '.'
    fx, pj = _li(d, 'Fixação'), _li(d, 'Projeção')
    if fx or pj:
        f['Fixação e projeção'] = _lista_e([('fixação ' + fx) if fx else '', ('projeção ' + pj) if pj else '']) + '.'
    m = re.search(r'<h3>Quando usar</h3>\s*<p>([\s\S]*?)</p>', d)
    if m:
        frase = re.split(r'(?<=[.!])\s', _txt(m.group(1)))[0]
        if 10 < len(frase) < 220:
            f['Quando usar'] = frase if frase.endswith('.') else frase + '.'
    else:                                        # modelo em lista: "Dia ou noite:", "Frio ou calor:"
        m = re.search(r'<h3>Quando usar</h3>\s*<ul>([\s\S]*?)</ul>', d)
        if m:
            partes = [_sem_fim(_li(m.group(1), k)) for k in ('Dia ou noite', 'Frio ou calor')]
            frase = '; '.join(p for p in partes if p)
            if 10 < len(frase) < 220:
                f['Quando usar'] = frase[0].upper() + frase[1:] + '.'
    tam = _li(d, 'Tamanhos na @LOJABIT')
    if tam:
        f['Na @LOJABIT'] = 'original, em ' + _sem_fim(tam) + '.'
    return f


ORDEM = ['O que é', 'Conhecido como', 'Parece com', 'Fixação e projeção', 'Quando usar', 'Na @LOJABIT']


def bloco(d):
    f = campos(d)
    if 'O que é' not in f or len(f) < 3:
        return None
    itens = ''.join('\r\n<li><strong>%s:</strong> %s</li>' % (E(k), E(f[k])) for k in ORDEM if k in f)
    return '<h3>%s</h3>\r\n<ul>%s\r\n</ul>' % (TITULO, itens)


def tira(d):
    return re.sub(r'\s*<h3>' + re.escape(TITULO) + r'</h3>\s*<ul>[\s\S]*?</ul>', '', d)


def aplica(d):
    d0 = tira(d or '')
    b = bloco(d0)
    if not b:
        return d0, None
    m = re.search(r'<p>\s*<strong>Estilo olfativo:</strong>[\s\S]*?</p>', d0)
    if not m:
        return d0, None
    # Vai logo ANTES do 1º <h3> depois da abertura (e não colado no "Estilo olfativo"): o concierge.py lê a abertura
    # como o bloco entre o título e o 1º <h3>, e o carrossel_novos.py lê o "Estilo olfativo" no texto corrido até o
    # parágrafo seguinte. Assim os dois continuam lendo igual.
    i = d0.find('<h3', m.end())
    if i < 0:
        return d0, None
    return d0[:i].rstrip() + '\r\n\r\n' + b + '\r\n\r\n' + d0[i:], b


def padrao(d):
    return all(k in d for k in ('<strong>Estilo olfativo:</strong>', '<h3>Ficha técnica</h3>', '<h3>Perguntas frequentes</h3>'))


def feitos():
    return json.load(open(FEITOS, encoding='utf-8')) if os.path.exists(FEITOS) else {}


def grava(req, pid, bk='/tmp/resumo_produtos_antigas', so_mostrar=False):
    c, t = req('GET', f'/produto/{pid}')
    if c != 200:
        return 'erro leitura %s' % c, None
    p = json.loads(t); d = p.get('descricao_completa') or ''
    if not padrao(d):
        return 'descrição fora do padrão: não mexi', None
    nd, b = aplica(d)
    if not b:
        return 'faltam dados na descrição: não mexi', None
    if so_mostrar:
        return 'mostrar', b
    if nd == d:
        return 'já estava igual', b
    os.makedirs(bk, exist_ok=True)
    open(os.path.join(bk, f'{pid}_{int(time.time())}.html'), 'w', newline='').write(d)
    c, t = req('PUT', f'/produto/{pid}', {'descricao_completa': nd})
    c2, t2 = req('GET', f'/produto/{pid}'); q = json.loads(t2)
    mexeu = [k for k in ('nome', 'ativo', 'url', 'seo', 'categorias', 'marca', 'sku') if q.get(k) != p.get(k)]
    r = ('ok' if q.get('descricao_completa') == nd else 'ERRO %s' % c) + (' | MEXEU EM ' + ','.join(mexeu) if mexeu else '')
    return r, b


def roda(req, ids, log=print):
    f = feitos(); res = {}
    for pid in ids:
        r, b = grava(req, pid)
        res[pid] = r
        if r in ('ok', 'já estava igual'):
            f[pid] = time.strftime('%Y-%m-%d')
            json.dump(f, open(FEITOS, 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
        log(f'{pid} {GP.BASE.get(pid, {}).get("n", "")[:40]}: {r}')
    return res


def pendentes():
    f = feitos()
    return [pid for pid in GP.BASE if pid not in f]


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__); return
    req = GP._api()
    if a[0] == '--mostrar':
        for pid in a[1:]:
            r, b = grava(req, pid, so_mostrar=True)
            print(pid, GP.BASE.get(pid, {}).get('n', ''), '->', r); print(b or ''); print()
    elif a[0] == '--gravar':
        roda(req, a[1:])
    elif a[0] == '--todos':
        ids = pendentes()
        if '--max' in a:
            ids = ids[:int(a[a.index('--max') + 1])]
        print(len(ids), 'para gravar')
        roda(req, ids)


if __name__ == '__main__':
    main()
