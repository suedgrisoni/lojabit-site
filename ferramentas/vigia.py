#!/usr/bin/env python3
"""Vigia do site: confere TODAS as páginas da www.lojabit.com uma vez por dia e só avisa quando acha problema
(09/12/2026, item 10 das melhorias aprovadas pelo Nevander: "ele conseguiria checar todo o site em busca de erros
todos os dias?", "como fazer de forma leve sem prejudicar a experiência de outros usuários?").

Por que não pesa no site: roda FORA da loja (na nuvem, de madrugada), como um visitante que abre as páginas devagar.
Nada é acrescentado às páginas; o cliente não baixa nada a mais.

O que confere
  1. Cada página do sitemap (produtos, categorias, marcas e páginas): responde 200, não é "Página não encontrada",
     tem título e descrição para o Google, e os dados estruturados (JSON-LD) estão válidos.
  2. Produto: tem preço (itemprop="price") maior que zero, ou está marcado como indisponível; a foto principal abre.
  3. Texto velho no que o cliente lê: endereço antigo, parcelamento antigo (5x ou mais sem juros; o tema mostra 4x e o site troca para 3x), "undefined",
     "NaN", "[object Object]".
  4. Links internos dentro das descrições: os que não estão no sitemap são abertos um a um (link quebrado aparece).
  5. Arquivos do site no jsDelivr (cabeçalho, rodapé, concierge, carrosséis): respondem 200.
Compara com a rodada anterior (arquivo --estado) e separa o que é NOVO do que já vinha de antes.

Uso:
  python3 ferramentas/vigia.py [--estado ARQ.json] [--saida RELATORIO.md] [--max N] [--rapido]
  --rapido: só 60 páginas (teste)   --max N: no máximo N páginas
Saída 0 = nada errado; 1 = achou problema (o relatório diz o quê e onde).
"""
import concurrent.futures as cf, html, json, os, re, subprocess, sys, time

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
LOJA = 'https://www.lojabit.com'
UA = 'Mozilla/5.0 (LOJABIT vigia; +https://www.lojabit.com)'
PAUSA = 0.6            # segundos entre páginas por linha de trabalho (3 linhas: ~5 páginas/s no máximo, bem leve)
LINHAS = 3

# Textos que não podem mais aparecer no que o cliente lê (regex, motivo). Acrescente aqui quando algo mudar na loja.
VELHOS = [
    (r'Luiz Alves', 'endereço antigo da loja'),
    (r'\b(?:[5-9]|1[0-2])x de R\$ ?[\d.]+,\d\d sem juros', 'parcelamento antigo (5x ou mais sem juros)'),
    (r'\bundefined\b|\bNaN\b|\[object Object\]', 'texto quebrado de programa'),
]


# Endereços que o próprio site já leva para outro lugar quando dão "não encontrada" (src/1717255.html, mapas M e N).
# Link para um deles não é quebrado para o cliente (o site redireciona), mas vale trocar na descrição: vira AVISO.
def redirecionados():
    try:
        s = open(os.path.join(RAIZ, 'src', '1717255.html'), encoding='utf-8').read()
    except OSError:
        return {}
    return {a.rstrip('/'): b for a, b in re.findall(r"'(/[^']+)'\s*:\s*'(/[^']*)'", s)}


REDIR = redirecionados()
# Endereços do sitemap que dão "não encontrada" de propósito (categoria escondida de uso interno).
IGNORAR = {'/promocao-decants-uso-interno'}


def baixa(url, so_status=False, tempo=40):
    cmd = ['curl', '-sS', '-L', '-m', str(tempo), '-A', UA, '-o', '-' if not so_status else '/dev/null',
           '-w', '\n%{http_code} %{url_effective}', url]
    for tent in range(3):
        r = subprocess.run(cmd, capture_output=True, text=True, errors='replace')
        corpo, _, fim = r.stdout.rpartition('\n')
        cod, _, efetiva = fim.partition(' ')
        try:
            cod = int(cod)
        except ValueError:
            cod = 0
        if cod in (0, 429, 502, 503, 504):
            time.sleep(5 * (tent + 1)); continue
        return cod, corpo, efetiva
    return cod, corpo, efetiva


def sitemap():
    cod, idx, _ = baixa(LOJA + '/sitemap.xml')
    urls = []
    for sm in re.findall(r'<loc>([^<]+)</loc>', idx):
        c, x, _ = baixa(sm.strip())
        urls += [u.strip() for u in re.findall(r'<loc>([^<]+)</loc>', x)]
    return list(dict.fromkeys(urls))


def visivel(h):
    h = re.sub(r'<script[\s\S]*?</script>|<style[\s\S]*?</style>|<!--[\s\S]*?-->|<noscript[\s\S]*?</noscript>', ' ', h)
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', h)).split())


def confere(url):
    """Devolve (problemas [(tipo, detalhe)], links internos da descrição, foto principal)."""
    p = []
    cod, h, efetiva = baixa(url)
    caminho = url.replace(LOJA, '').rstrip('/')
    if cod != 200 and caminho in IGNORAR:
        return [], [], None
    if cod != 200:
        if caminho in REDIR:
            return [('aviso', 'está no sitemap mas dá %s (o site leva para %s; produto fora do ar?)' % (cod, REDIR[caminho]))], [], None
        return [('erro', 'página responde %s' % cod)], [], None
    if re.search(r'class="breadcrumbs[^"]*"[\s\S]{0,600}?P[aá]gina n[aã]o encontrada', h) or \
            re.search(r'<title>\s*@LOJABIT\s*</title>', h) and 'Página não encontrada' in h:
        return [('erro', 'mostra "Página não encontrada"')], [], None
    t = re.search(r'<title>([\s\S]*?)</title>', h)
    if not t or not t.group(1).strip() or t.group(1).strip() == '@LOJABIT':
        p.append(('aviso', 'sem título para o Google'))
    caminho = url.replace(LOJA, '')
    # /marca/ e /pagina/ recebem a descrição pelo código do site (código 1725073), que o curl não roda
    if not caminho.startswith(('/marca/', '/pagina/')) and not re.search(r'<meta name="description" content="[^"]{20,}', h):
        p.append(('aviso', 'sem descrição para o Google'))
    for bloco in re.findall(r'<script[^>]*application/ld\+json[^>]*>([\s\S]*?)</script>', h):
        try:
            json.loads(bloco)
        except Exception:
            p.append(('erro', 'dados estruturados (JSON-LD) com erro'))
            break
    foto = None
    if 'pagina-produto' in h:
        precos = [float(x) for x in re.findall(r'itemprop="price" content="([\d.]+)"', h)]
        indisponivel = bool(re.search(r'indispon[ií]vel|esgotad', h, re.I))
        if not precos and not indisponivel:
            p.append(('erro', 'produto sem preço'))
        elif precos and max(precos) <= 0:
            p.append(('erro', 'produto com preço zero'))
        m = re.search(r'<meta property="og:image" content="([^"]+)"', h)
        foto = m.group(1) if m else None
        if not foto:
            p.append(('aviso', 'produto sem foto de compartilhamento'))
    vis = visivel(h)
    for rx, motivo in VELHOS:
        m = re.search(rx, vis)
        if m:
            ini = max(0, m.start() - 40)
            p.append(('erro', '%s: "…%s…"' % (motivo, vis[ini:m.end() + 20])))
    links = []
    i = h.find('id="descricao"')
    if i >= 0:
        desc = h[i:i + 120000]
        for u in re.findall(r'href="(https?://www\.lojabit\.com[^"#?]*|/[^"#?]*)"', desc):
            u = u if u.startswith('http') else LOJA + u
            if not re.search(r'/(carrinho|conta|checkout|buscar|cdn-cgi)/|\.(jpe?g|png|webp|gif|pdf)$', u):
                links.append(u.rstrip('/'))
    return p, links, foto


def assets():
    """Arquivos do site no jsDelivr que os carregadores do painel e os robôs usam."""
    urls = set()
    for f in ('cabecalho.html', 'rodape.html'):
        try:
            urls |= set(re.findall(r'https://cdn\.jsdelivr\.net/gh/[^"\'\s)]+', open(os.path.join(RAIZ, 'painel', f)).read()))
        except OSError:
            pass
    for vj, chaves in (('v2/v.json', None), ('carrossel/v.json', None)):
        try:
            v = json.load(open(os.path.join(RAIZ, vj)))
        except Exception:
            continue
        if vj == 'carrossel/v.json':
            sha = v.get('h')
            if sha:
                urls.add('https://cdn.jsdelivr.net/gh/suedgrisoni/lojabit-site@%s/carrossel/relogios.json' % sha)
        else:
            sha = v.get('c')
            if sha:
                urls.add('https://cdn.jsdelivr.net/gh/suedgrisoni/lojabit-site@%s/concierge/base.json' % sha)
    out = []
    for u in sorted(urls):
        u = u.rstrip('\\')
        cod, _, _ = baixa(u, so_status=True, tempo=30)
        if cod not in (200, 206):
            out.append((u, cod))
    return out, len(urls)


def main():
    a = sys.argv[1:]
    arg = lambda k, pad=None: a[a.index(k) + 1] if k in a else pad
    estado_arq = arg('--estado')
    saida = arg('--saida')
    t0 = time.time()
    urls = sitemap()
    if len(urls) < 300:
        print('VIGIA: o sitemap veio com só %d endereços; o site pode estar fora do ar ou bloqueando. Nada conferido.' % len(urls))
        sys.exit(1)
    todas = {u.rstrip('/') for u in urls}             # o sitemap inteiro (o --rapido/--max só encurta a conferência)
    if '--rapido' in a:
        urls = urls[:60]
    if arg('--max'):
        urls = urls[:int(arg('--max'))]
    probs, todos_links, fotos = {}, {}, {}

    def tarefa(u):
        time.sleep(PAUSA)
        return u, confere(u)

    with cf.ThreadPoolExecutor(LINHAS) as ex:
        for u, (p, links, foto) in ex.map(tarefa, urls):
            if p:
                probs[u] = p
            for l in links:
                todos_links.setdefault(l, u)
            if foto:
                fotos[foto] = u
    # links internos das descrições que não estão no sitemap
    no_sm = todas | {LOJA}
    fora = [l for l in todos_links if l not in no_sm]

    def tarefa_link(l):
        time.sleep(PAUSA)
        cod, h, ef = baixa(l)
        ruim = cod != 200 or bool(re.search(r'class="breadcrumbs[^"]*"[\s\S]{0,600}?P[aá]gina n[aã]o encontrada', h))
        return l, cod, ruim

    with cf.ThreadPoolExecutor(LINHAS) as ex:
        for l, cod, ruim in ex.map(tarefa_link, fora):
            if ruim:
                c = l.replace(LOJA, '')
                if c in REDIR:
                    probs.setdefault(todos_links[l], []).append(('aviso', 'link na descrição para produto fora do ar: %s (o site leva para %s)' % (c, REDIR[c])))
                else:
                    probs.setdefault(todos_links[l], []).append(('erro', 'link quebrado na descrição: %s' % c))
    # fotos principais (só confere se abrem)
    def tarefa_foto(f):
        cod, _, _ = baixa(f, so_status=True, tempo=30)
        return f, cod

    with cf.ThreadPoolExecutor(6) as ex:
        for f, cod in ex.map(tarefa_foto, list(fotos)):
            if cod not in (200, 206):
                probs.setdefault(fotos[f], []).append(('erro', 'foto principal não abre (%s)' % cod))
    arq_ruins, n_assets = assets()

    # comparação com a rodada anterior
    antes = {}
    if estado_arq and os.path.exists(estado_arq):
        try:
            antes = json.load(open(estado_arq)).get('problemas', {})
        except Exception:
            antes = {}
    chave = lambda u, x: '%s | %s' % (u, x[1])
    agora = {chave(u, x): x[0] for u, ps in probs.items() for x in ps}
    for u, cod in arq_ruins:
        agora['%s | arquivo do site não abre (%s)' % (u, cod)] = 'erro'
    novos = sorted(k for k in agora if k not in antes)
    resolvidos = sorted(k for k in antes if k not in agora)
    erros = sorted(k for k, v in agora.items() if v == 'erro')
    avisos = sorted(k for k, v in agora.items() if v == 'aviso')
    parcial = '--rapido' in a or bool(arg('--max'))
    if estado_arq and not parcial:                       # rodada parcial não troca o estado (senão "resolveria" o resto)
        json.dump({'data': time.strftime('%Y-%m-%d %H:%M'), 'paginas': len(urls), 'problemas': agora},
                  open(estado_arq, 'w'), ensure_ascii=False, indent=0, sort_keys=True)

    mins = (time.time() - t0) / 60
    curto = lambda k: k.replace(LOJA, '')
    linhas = ['# Vigia do site - %s' % time.strftime('%d/%m/%Y %H:%M'), '',
              '%d páginas conferidas em %.0f min, %d links internos das descrições fora do sitemap, %d fotos, %d arquivos do site.'
              % (len(urls), mins, len(fora), len(fotos), n_assets), '',
              '- Erros: %d (novos hoje: %d)' % (len(erros), sum(1 for k in novos if agora[k] == 'erro')),
              '- Avisos: %d (novos hoje: %d)' % (len(avisos), sum(1 for k in novos if agora[k] == 'aviso')),
              '- Resolvidos desde a última rodada: %d' % len(resolvidos), '']
    for tit, lst in (('Erros novos', [k for k in novos if agora[k] == 'erro']),
                     ('Avisos novos', [k for k in novos if agora[k] == 'aviso']),
                     ('Erros que já vinham de antes', [k for k in erros if k not in novos]),
                     ('Avisos que já vinham de antes', [k for k in avisos if k not in novos]),
                     ('Resolvidos', resolvidos)):
        if lst:
            linhas += ['## %s (%d)' % (tit, len(lst))] + ['- ' + curto(k) for k in lst[:200]] + ['']
    txt = '\n'.join(linhas)
    if saida:
        open(saida, 'w').write(txt)
    print(txt)
    sys.exit(1 if erros else 0)


if __name__ == '__main__':
    main()
