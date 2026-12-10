#!/usr/bin/env python3
"""Links das guias de dúvida na página de cada perfume (09/12/2026, pedido do Nevander depois do vídeo "uma página por
dúvida, ligadas no meio do texto": "1 sim, vamos fazer, e seria bom também fazer nos novos produtos que virão").

Cada perfume ganha, logo antes de "Perguntas frequentes", a seção
    <h3>Dúvidas de quem compra o <perfume></h3>
com 3 frases curtas, cada uma com um link no meio do texto para a guia que responde aquela dúvida. As 3 guias são
escolhidas pelo perfil do perfume na base do concierge (concierge/base.json): tipo (árabe, nicho, importado),
concentração, fixação (x), projeção (j), famílias, ocasiões e tamanhos à venda. Ex.: árabe fresco de dia -> "perfume
árabe para o calor"; projeção forte -> "quantas borrifadas"; nicho -> "quanto dura cada tamanho" (provar em decant).

Seguro de rodar de novo: a seção antiga é trocada pela nova (nunca duplica). Só mexe em descrição no padrão do site
(tem "Pirâmide olfativa" e "Perguntas frequentes"); guarda a descrição antiga antes de gravar e confere depois que nome,
url, SEO, categorias, marca e sku não mudaram.

Perfume novo entra sozinho: o verificador diário (item 12) chama `pendentes()` e grava os que ainda não têm a seção ou
cujo perfil mudou (o registro fica em ferramentas/guias_produtos_feitos.json).

Uso:
  python3 ferramentas/guias_produtos.py --mostrar ID            mostra a seção (não grava)
  python3 ferramentas/guias_produtos.py --gravar ID [ID...]     grava pela API (token em ~/.lb/li_token)
  python3 ferramentas/guias_produtos.py --pendentes [--max N]   grava os que faltam (novos ou com perfil mudado)
  python3 ferramentas/guias_produtos.py --resumo                quantos perfumes recebem cada guia (não grava)
"""
import hashlib, html, json, os, re, sys, time

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
API = 'https://api.awsli.com.br/v1'
FEITOS = os.path.join(AQUI, 'guias_produtos_feitos.json')
TITULO = 'Dúvidas de quem compra'
E = lambda s: html.escape(str(s), quote=False)
G = lambda slug, txt: '<a href="https://www.lojabit.com/pagina/%s.html">%s</a>' % (slug, txt)

_B = json.load(open(os.path.join(RAIZ, 'concierge', 'base.json'), encoding='utf-8'))
FAM = [f[0] for f in _B['fam']]
OC = _B['oc']                                    # dia, versatil, noite, marcante, calor, frio, longa
BASE = {p['i']: p for p in _B['itens']}
FRESCAS = {'Aquáticos e Marinhos', 'Aromáticos e de Lavanda', 'Cítricos', 'Frescos e Cítricos', 'Verdes'}
PESADAS = {'Ambarados', 'Baunilha', 'Doces', 'Oud', 'Tabaco', 'Couro'}
# marcas vendidas como perfume árabe que não são casas árabes: a frase da originalidade diz a origem certa
# (09/12/2026: a Mast Perfume é da Bharara Beauty, dos Estados Unidos; fonte: bhararabeauty.com/pages/about-us)
NAO_ARABES = {'Mast Perfume': 'uma marca americana, da Bharara, com perfumes próprios'}
CONC = {'Eau de Parfum': 'eau de parfum', 'Eau de Toilette': 'eau de toilette', 'Extrait de Parfum': 'extrait de parfum',
        'Parfum': 'parfum', 'Eau de Parfum Intense': 'eau de parfum intense', 'Eau de Cologne': 'eau de cologne',
        'Parfum Intense': 'parfum intense'}


def _perfil(p):
    fam = {FAM[i] for i in p.get('fa') or [] if i < len(FAM)}
    oc = {OC[i] for i in p.get('o') or [] if i < len(OC)}
    dec = any(s[0] in (3, 5) and s[2] for s in p.get('s') or [])
    return fam, oc, dec


def frases(p):
    """Lista de (pontos, guia, frase). Maior pontuação = mais útil para este perfume."""
    n, m, t = E(p['n']), E(p['m']), p['t']
    fam, oc, dec = _perfil(p)
    x, j, c = p.get('x') or 0, p.get('j') or 0, p.get('c') or ''
    out = []
    # concentração
    if c in CONC:
        out.append((2, 'conc', 'O %s é %s. Veja %s e o que isso muda na fixação.' % (
            n, CONC[c], G('guia-edp-edt-extrait-diferenca', 'a diferença entre EDT, EDP e Extrait'))))
    # borrifadas, pela projeção
    if j >= 4 or 'marcante' in oc:
        out.append((4, 'borr', 'A projeção é forte: de 1 a 3 borrifadas costumam bastar. Veja %s.' % G(
            'guia-quantas-borrifadas-de-perfume', 'quantas borrifadas usar e onde passar')))
    elif j and j <= 2:
        out.append((3, 'borr', 'Ele fica mais perto da pele: de 3 a 5 borrifadas, com parte na roupa, rendem melhor. Veja %s.' % G(
            'guia-quantas-borrifadas-de-perfume', 'quantas borrifadas usar e onde passar')))
    else:
        out.append((2, 'borr', 'Na maioria das ocasiões, de 2 a 4 borrifadas bastam. Veja %s.' % G(
            'guia-quantas-borrifadas-de-perfume', 'quantas borrifadas usar e onde passar')))
    # fixação
    if x and x <= 3:
        out.append((3, 'fix', 'Quer que ele dure mais na pele? Veja %s.' % G('guia-fixacao-e-projecao', 'como fazer o perfume fixar mais')))
    elif x >= 4:
        out.append((1, 'fix', 'A fixação é longa. Entenda %s.' % G('guia-fixacao-e-projecao', 'a diferença entre fixação e projeção')))
    # calor (só árabes: a guia é de perfumes árabes)
    if t == 'A' and 'calor' in oc and fam & FRESCAS:
        out.append((4, 'calor', 'É uma ótima escolha árabe para dias quentes. Veja %s.' % G(
            'guia-perfume-arabe-para-o-calor', 'os perfumes árabes mais frescos para o calor')))
    elif t == 'A' and fam & PESADAS and 'calor' not in oc:
        out.append((2, 'calor', 'No verão, prefira usá-lo à noite ou no ar-condicionado. Para o dia quente, veja %s.' % G(
            'guia-perfume-arabe-para-o-calor', 'os perfumes árabes mais frescos')))
    # originalidade
    if t == 'A':
        out.append((3, 'orig', 'A %s é %s. Veja %s.' % (
            m, NAO_ARABES.get(m, 'uma casa árabe com perfumes próprios'),
            G('guia-perfume-arabe-original', 'como saber se um perfume árabe é original'))))
    elif t == 'I':
        out.append((3, 'orig', 'Comprando perfume importado, confira a origem. Veja %s.' % G(
            'guia-perfume-importado-original', 'como comprar perfume importado original sem cair em golpe')))
    else:
        out.append((2, 'orig', 'Para conferir a fabricação do frasco, veja %s.' % G(
            'guia-codigo-de-lote-do-perfume', 'onde fica o código de lote e como ler a data')))
    # decant
    if dec:
        out.append((4 if t == 'N' else 3, 'dec', 'Para provar antes do frasco, o decant de 5 ml rende de 50 a 70 borrifadas. Veja %s.' % G(
            'guia-tamanho-de-perfume', 'quanto dura cada tamanho, de 5 a 100 ml')))
    # cuidados
    out.append((1, 'guarda', 'Para ele durar anos no frasco, veja %s.' % G('guia-onde-guardar-perfume', 'onde guardar perfume')))
    return out


def bloco(pid):
    """(título, html) da seção, ou None se o perfume não está na base do concierge."""
    p = BASE.get(str(pid))
    if not p:
        return None
    fr = frases(p)
    # desempate estável por perfume: a ordem muda de um perfume para outro, para as páginas não ficarem iguais
    h = int(hashlib.md5(str(pid).encode()).hexdigest(), 16)
    fr.sort(key=lambda f: (-f[0], (hash_k(f[1]) + h) % 7))
    pega, usados = [], set()
    for pts, k, txt in fr:
        if k in usados:
            continue
        pega.append(txt); usados.add(k)
        if len(pega) == 3:
            break
    titulo = '%s o %s' % (TITULO, p['n'])
    corpo = '<ul>%s\r\n</ul>' % ''.join('\r\n<li>%s</li>' % t for t in pega)
    return titulo, corpo


def hash_k(k):
    return sum(map(ord, k))


def tira(d):
    return re.sub(r'\s*<h3>' + re.escape(TITULO) + r'[^<]*</h3>[\s\S]*?(?=<h[234][ >]|$)', '\r\n', d)


def aplica(d, b):
    titulo, corpo = b
    d = tira(d or '')
    sec = '<h3>%s</h3>\r\n%s' % (E(titulo), corpo)
    i = d.find('<h3>Perguntas frequentes</h3>')
    return d[:i].rstrip() + '\r\n' + sec + '\r\n' + d[i:] if i >= 0 else d


def assinatura(b):
    return hashlib.sha1(json.dumps(b, ensure_ascii=False).encode()).hexdigest()[:10]


def feitos():
    return json.load(open(FEITOS, encoding='utf-8')) if os.path.exists(FEITOS) else {}


def grava(req, pid, bk='/tmp/guias_produtos_antigas'):
    b = bloco(pid)
    if not b:
        return 'fora da base do concierge'
    c, t = req('GET', f'/produto/{pid}')
    if c != 200:
        return 'erro leitura %s' % c
    p = json.loads(t); d = p.get('descricao_completa') or ''
    if 'Pirâmide olfativa' not in d or '<h3>Perguntas frequentes</h3>' not in d:
        return 'descrição fora do padrão: não mexi'
    nd = aplica(d, b)
    if nd == d:
        return 'já estava igual'
    os.makedirs(bk, exist_ok=True)
    open(os.path.join(bk, f'{pid}_{int(time.time())}.html'), 'w', newline='').write(d)
    c, t = req('PUT', f'/produto/{pid}', {'descricao_completa': nd})
    c2, t2 = req('GET', f'/produto/{pid}'); q = json.loads(t2)
    mexeu = [k for k in ('nome', 'ativo', 'url', 'seo', 'categorias', 'marca', 'sku') if q.get(k) != p.get(k)]
    return ('ok' if q.get('descricao_completa') == nd else 'ERRO %s' % c) + (' | MEXEU EM ' + ','.join(mexeu) if mexeu else '')


def pendentes():
    """Perfumes da base sem a seção registrada ou com a seção diferente da que a regra dá hoje."""
    f = feitos()
    return [pid for pid in BASE if f.get(pid) != assinatura(bloco(pid))]


def roda(req, ids, log=print):
    f = feitos(); res = {}
    for pid in ids:
        r = grava(req, pid)
        res[pid] = r
        if r in ('ok', 'já estava igual'):
            f[pid] = assinatura(bloco(pid))
            json.dump(f, open(FEITOS, 'w', encoding='utf-8'), ensure_ascii=False, indent=0, sort_keys=True)
        log(f'{pid} {BASE.get(pid, {}).get("n", "")[:40]}: {r}')
    return res


def _api():
    import subprocess
    tok = open(os.path.expanduser('~/.lb/li_token')).read().strip()
    ult = [0.0]

    def req(metodo, caminho, corpo=None):
        espera = 1.5 - (time.time() - ult[0])
        if espera > 0:
            time.sleep(espera)
        ult[0] = time.time()
        cmd = ['curl', '-sS', '-m', '60', '-X', metodo, '-w', '\n%{http_code}', '-H', 'Authorization: Basic ' + tok,
               '-H', 'Content-Type: application/json', API + caminho]
        if corpo is not None:
            cmd += ['--data-binary', '@-']
        for tent in range(4):
            r = subprocess.run(cmd, input=json.dumps(corpo) if corpo is not None else None, capture_output=True, text=True)
            txt, _, code = r.stdout.rpartition('\n')
            if code == '429':
                time.sleep(20 * (tent + 1)); continue
            return int(code or 0), txt
        return 429, ''
    return req


def main():
    a = sys.argv[1:]
    if not a or a[0] == '--resumo':
        from collections import Counter
        cont = Counter()
        for pid in BASE:
            b = bloco(pid)
            for k in ('conc', 'borr', 'fix', 'calor', 'orig', 'dec', 'guarda'):
                pass
            for slug in re.findall(r'/pagina/([\w-]+)\.html', b[1]):
                cont[slug] += 1
        print(len(BASE), 'perfumes'); [print(f'  {v:4d}  {k}') for k, v in cont.most_common()]
        print('pendentes:', len(pendentes()))
    elif a[0] == '--mostrar':
        for pid in a[1:]:
            b = bloco(pid); print(b[0]); print(b[1]); print()
    elif a[0] == '--gravar':
        roda(_api(), a[1:])
    elif a[0] == '--pendentes':
        ids = pendentes()
        if '--max' in a:
            ids = ids[:int(a[a.index('--max') + 1])]
        print(len(ids), 'para gravar')
        roda(_api(), ids)


if __name__ == '__main__':
    main()
