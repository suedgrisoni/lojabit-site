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
  6. (19/12/2026) Preço e estoque da página batem com o feed do Google Shopping (googlemerchant.xml): preço da
     página = preço do feed (cheio, promocional ou com 10% do Pix); página "indisponível" com feed "in stock" = aviso.
  7. (19/12/2026) Carrinho e checkout: põe 1 produto em estoque no carrinho (sessão só do robô, sem comprar),
     confere que /carrinho/index mostra o produto e que /checkout abre "Finalizar compra" com ele.
Compara com a rodada anterior (arquivo --estado) e separa o que é NOVO do que já vinha de antes.

Modo --diario (19/12/2026, pedido do Nevander: gastar menos): de segunda a sábado confere só 1/7 do site (fatia do dia),
as páginas novas no sitemap, as que tinham problema e as que mudaram de preço/estoque no feed; aos domingos (ou sem
estado anterior) confere tudo. O que não foi conferido hoje mantém a situação da última vez.

Uso:
  python3 ferramentas/vigia.py [--estado ARQ.json] [--saida RELATORIO.md] [--max N] [--rapido]
  --rapido: só 60 páginas (teste)   --max N: no máximo N páginas   --diario: fatia do dia (ver acima)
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
        return [], [], None, None
    if cod != 200:
        if caminho in REDIR:
            return [('aviso', 'está no sitemap mas dá %s (o site leva para %s; produto fora do ar?)' % (cod, REDIR[caminho]))], [], None, None
        return [('erro', 'página responde %s' % cod)], [], None, None
    if re.search(r'class="breadcrumbs[^"]*"[\s\S]{0,600}?P[aá]gina n[aã]o encontrada', h) or \
            re.search(r'<title>\s*@LOJABIT\s*</title>', h) and 'Página não encontrada' in h:
        return [('erro', 'mostra "Página não encontrada"')], [], None, None
    t = re.search(r'<title>([\s\S]*?)</title>', h)
    if not t or not t.group(1).strip() or t.group(1).strip() == '@LOJABIT':
        p.append(('aviso', 'sem título para o Google'))
    caminho = url.replace(LOJA, '')
    # /marca/ e /pagina/ recebem a descrição pelo código do site (código 1725073) e /ofertas pelo 1717284, que o curl não roda
    if not caminho.startswith(('/marca/', '/pagina/')) and caminho.rstrip('/') != '/ofertas' and not re.search(r'<meta name="description" content="[^"]{20,}', h):
        p.append(('aviso', 'sem descrição para o Google'))
    for bloco in re.findall(r'<script[^>]*application/ld\+json[^>]*>([\s\S]*?)</script>', h):
        try:
            json.loads(bloco)
        except Exception:
            p.append(('erro', 'dados estruturados (JSON-LD) com erro'))
            break
    foto = None
    info = None
    if 'pagina-produto' in h:
        precos = [float(x) for x in re.findall(r'itemprop="price" content="([\d.]+)"', h)]
        indisponivel = bool(re.search(r'indispon[ií]vel|esgotad', h, re.I))
        if not precos and not indisponivel:
            p.append(('erro', 'produto sem preço'))
        elif precos and max(precos) <= 0:
            p.append(('erro', 'produto com preço zero'))
        info = (precos, indisponivel)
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
    return p, links, foto, info


def feed():
    """{link sem parâmetros: [(preço, preço promocional ou None, disponível?)]} do feed do Google Shopping."""
    cod, x, _ = baixa(LOJA + '/xml/2cabf/googlemerchant.xml', tempo=120)
    out = {}
    for it in re.findall(r'<item>([\s\S]*?)</item>', x if cod == 200 else ''):
        l = re.search(r'<link><!\[CDATA\[([^?\]]*)', it)
        pr = re.search(r'<g:price>\s*([\d.]+)', it)
        if not l or not pr:
            continue
        sp = re.search(r'<g:sale_price>\s*([\d.]+)', it)
        out.setdefault(l.group(1).rstrip('/'), []).append(
            (float(pr.group(1)), float(sp.group(1)) if sp else None, 'in stock' in it))
    return out


def compara_feed(precos, indisponivel, itens):
    """Problemas entre a página e o feed (só avisos: o feed é refeito de tempos em tempos)."""
    p = []
    ok = set()
    for pr, sp, _ in itens:
        for v in (pr, sp):
            if v:
                ok |= {round(v, 2), round(v * 0.9, 2)}
    ruins = [x for x in precos if x > 0 and not any(abs(x - o) < 0.06 for o in ok)]
    if ruins:
        p.append(('aviso', 'preço da página (R$ %s) diferente do feed do Google (R$ %s)' % (
            ('%.2f' % ruins[0]).replace('.', ','), ('%.2f' % min(sp or pr for pr, sp, _ in itens)).replace('.', ','))))
    if indisponivel and not precos and all(d for _, _, d in itens):
        p.append(('aviso', 'página diz indisponível, mas o feed do Google diz "em estoque"'))
    return p


def carrinho(fd, todas):
    """Põe 1 produto em estoque no carrinho numa sessão só do robô e confere carrinho e checkout. Devolve problemas."""
    import tempfile
    cj = tempfile.mktemp(suffix='.txt')
    cands = [l for l, its in fd.items() if l in todas and any(d for _, _, d in its)][:5]
    for l in cands:
        cod, h, _ = baixa(l)
        ids = re.findall(r'carrinho/produto/(\d+)/adicionar', h)
        nome = re.search(r'<h1[^>]*>([\s\S]*?)</h1>', h)
        if cod != 200 or not ids or not nome:
            continue
        nome = ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', nome.group(1))).split())[:25]
        sess = ['curl', '-sS', '-L', '-m', '40', '-A', UA, '-c', cj, '-b', cj, '-o', '-', '-w', '\n%{http_code}']
        r1 = subprocess.run(sess + [LOJA + '/carrinho/produto/%s/adicionar' % ids[0]], capture_output=True, text=True, errors='replace')
        r2 = subprocess.run(sess + [LOJA + '/carrinho/index'], capture_output=True, text=True, errors='replace')
        r3 = subprocess.run(sess + [LOJA + '/checkout'], capture_output=True, text=True, errors='replace')
        try:
            os.remove(cj)
        except OSError:
            pass
        c2 = r2.stdout.rstrip()[-3:]
        c3 = r3.stdout.rstrip()[-3:]
        prim = ' '.join(nome.split()[:2])
        if c2 != '200' or prim.lower() not in visivel(r2.stdout).lower():
            return [('erro', 'carrinho não mostra o produto adicionado (%s, resposta %s)' % (l.replace(LOJA, ''), c2))], l
        if c3 != '200' or 'Finalizar compra' not in r3.stdout:
            return [('erro', 'checkout não abre "Finalizar compra" com o produto no carrinho (resposta %s)' % c3)], l
        return [], l
    return [('aviso', 'teste do carrinho não rodou (nenhum produto em estoque com botão de comprar achado)')], None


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
        if u.endswith('@'):              # endereço montado pelo código (o commit entra depois do @): não é um arquivo
            continue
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
    antes_est = {}
    if estado_arq and os.path.exists(estado_arq):
        try:
            antes_est = json.load(open(estado_arq))
        except Exception:
            antes_est = {}
    fd = feed()
    assin = {l: str(sorted(v)) for l, v in fd.items()}
    dia = int(time.strftime('%w'))                     # 0 = domingo
    diario = '--diario' in a and dia != 0 and antes_est.get('urls')
    if diario:
        import zlib
        conhecidas = set(antes_est.get('urls', []))
        com_prob = {k.split(' | ')[0] for k in antes_est.get('problemas', {})}
        mudou = {l for l, sg in assin.items() if antes_est.get('feed', {}).get(l) != sg}
        urls = [u for u in urls if zlib.crc32(u.encode()) % 7 == dia % 7 or u.rstrip('/') not in conhecidas
                or u.rstrip('/') in com_prob or u.rstrip('/') in mudou]
    conferidas = {u.rstrip('/') for u in urls}
    probs, todos_links, fotos = {}, {}, {}

    def tarefa(u):
        time.sleep(PAUSA)
        return u, confere(u)

    with cf.ThreadPoolExecutor(LINHAS) as ex:
        for u, (p, links, foto, info) in ex.map(tarefa, urls):
            if info and u.rstrip('/') in fd:
                p = p + compara_feed(info[0], info[1], fd[u.rstrip('/')])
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
    p_car, prod_car = carrinho(fd, todas)
    if p_car:
        probs.setdefault(LOJA + '/carrinho', []).extend(p_car)

    # comparação com a rodada anterior
    antes = antes_est.get('problemas', {})
    chave = lambda u, x: '%s | %s' % (u, x[1])
    agora = {chave(u, x): x[0] for u, ps in probs.items() for x in ps}
    for u, cod in arq_ruins:
        agora['%s | arquivo do site não abre (%s)' % (u, cod)] = 'erro'
    if diario:                                          # o que não foi conferido hoje fica como estava
        for k, v in antes.items():
            u = k.split(' | ')[0]
            if u in todas and u not in conferidas and k not in agora:
                agora[k] = v
    novos = sorted(k for k in agora if k not in antes)
    resolvidos = sorted(k for k in antes if k not in agora)
    erros = sorted(k for k, v in agora.items() if v == 'erro')
    avisos = sorted(k for k, v in agora.items() if v == 'aviso')
    parcial = '--rapido' in a or bool(arg('--max'))
    if estado_arq and not parcial:                       # rodada parcial não troca o estado (senão "resolveria" o resto)
        json.dump({'data': time.strftime('%Y-%m-%d %H:%M'), 'paginas': len(urls), 'problemas': agora,
                   'urls': sorted(todas), 'feed': assin},
                  open(estado_arq, 'w'), ensure_ascii=False, indent=0, sort_keys=True)

    mins = (time.time() - t0) / 60
    curto = lambda k: k.replace(LOJA, '')
    linhas = ['# Vigia do site - %s' % time.strftime('%d/%m/%Y %H:%M'), '',
              '%d páginas conferidas em %.0f min (%s), %d links internos das descrições fora do sitemap, %d fotos, %d arquivos do site, %d produtos no feed do Google, carrinho e checkout %s.'
              % (len(urls), mins, 'fatia do dia de %d no sitemap' % len(todas) if diario else 'site inteiro', len(fora), len(fotos), n_assets,
                 len(fd), 'ok' if not p_car else 'COM PROBLEMA'), '',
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
