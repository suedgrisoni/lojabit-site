#!/usr/bin/env python3
"""Páginas "Perfumes Parecidos com X" automáticas (06/12/2026).

Item 7 aprovado pelo Nevander ("sim, vamos fazer"): os perfumes famosos que os clientes mais procuram na busca do site e
pedem ao concierge ganham página própria na loja, como as 82 que já existem (/perfumes-parecidos-com-bleu-de-chanel...).

Quem faz o quê:
- Apps Script do concierge (paginasParecidos, toda segunda): monta a fila na aba "páginas parecidos" da planilha das
  perguntas: o famoso, quantas vezes foi procurado e os perfumes da loja à venda que lembram ele (do mais parecido).
- Tarefa diária do dossiê (Claude): pega até 2 da fila, pesquisa o original e escreve o texto num JSON de entrada; este
  programa confere, monta a página no padrão das outras e cria pela API da loja (só ACRESCENTA: categoria nova e o vínculo
  dos perfumes a ela; não mexe em nome, preço, foto ou outra categoria). Depois põe a página em carrossel/paginas.json, e o
  robô dos carrosséis passa a apontar para ela sozinho.

Entrada (JSON):
  {"ref": "Ombré Nomade", "marca": "Louis Vuitton",
   "intro": "2 a 4 frases sobre o original, fatos com fonte (ano, casa, perfumista, notas, por que ficou famoso)",
   "fontes": ["https://..."],
   "originais": ["id da loja", ...]              (opcional: o próprio famoso à venda na loja, em qualquer concentração)
   "itens": [["id", "o porquê, curto"], ...]     (4 a 10 perfumes da loja, do mais parecido; porquê vazio = automático)
   "como_escolher": "1 parágrafo",               (opcional; sem ele sai um automático)
   "faq": [["pergunta", "resposta"], ...]        (opcional; sem ele saem 3 automáticas)}

Uso:
  python3 ferramentas/parecidos_paginas.py --mostrar entrada.json     monta e confere, sem gravar (mostra o texto)
  python3 ferramentas/parecidos_paginas.py --criar entrada.json       cria a página na loja (precisa de ~/.lb/li_token)
"""
import html, json, os, re, subprocess, sys, time, unicodedata

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = 'https://api.awsli.com.br/v1'
LOJA = 'https://www.lojabit.com'
PAI = 24486792                                   # "Perfumes Parecidos com Famosos"
PROIBIDO = re.compile(r'r[ée]plica|contratipo|clone|c[óo]pia|imita[çc][ãa]o|\bdupe|inspirad[oa]|falsificad', re.I)
TIPO = {'A': 'árabe', 'I': 'importado', 'N': 'de nicho'}
_ult = [0.0]


def slug(t):
    t = unicodedata.normalize('NFKD', t or '').encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')


def req(metodo, caminho, corpo=None):
    tok = open(os.path.expanduser('~/.lb/li_token')).read().strip()
    espera = 1.5 - (time.time() - _ult[0])
    if espera > 0:
        time.sleep(espera)
    _ult[0] = time.time()
    cmd = ['curl', '-sS', '-m', '60', '-X', metodo, '-w', '\n%{http_code}', '-H', 'Authorization: Basic ' + tok,
           '-H', 'Content-Type: application/json', API + caminho]
    if corpo is not None:
        cmd += ['--data-binary', '@-']
    for t in range(4):
        r = subprocess.run(cmd, input=json.dumps(corpo, ensure_ascii=False) if corpo is not None else None, capture_output=True, text=True)
        txt, _, code = r.stdout.rpartition('\n')
        if code == '429':
            time.sleep(20 * (t + 1)); continue
        return int(code or 0), txt
    return 429, ''


def base():
    b = json.load(open(os.path.join(RAIZ, 'concierge', 'base.json'), encoding='utf-8'))
    fam = b['fam']
    P = {}
    for p in b['itens']:
        p['acs'] = sorted(((b['ac'][i], f) for i, f in p.get('a', [])), key=lambda x: -x[1])
        p['fams'] = [fam[i] for i in p.get('fa', [])]
        P[p['i']] = p
    return P


def nome(p):
    return (p['m'] + ' ' + p['n']).strip() + (' ' + p['c'] if p.get('c') else '')


def porque_auto(p, i):
    a = [x[0] for x in p['acs'][:3]]
    tam = 'frasco lacrado e decants' if any(not s[2] for s in p['s']) and any(s[2] for s in p['s']) else ('em decant' if all(s[2] for s in p['s']) else 'frasco lacrado')
    ini = 'o mais próximo nos acordes' if i == 0 else 'perfume ' + TIPO.get(p['t'], '')
    return '%s, %s, %s.' % (ini, ', '.join(a[:-1]) + ' e ' + a[-1] if len(a) > 1 else (a[0] if a else 'na mesma linha'), tam)


def montar(e, P):
    ref, marca = e['ref'].strip(), (e.get('marca') or '').strip()
    erros = []
    orig = [i for i in e.get('originais', []) if i in P]
    itens = [(i, (m or '').strip()) for i, m in e.get('itens', []) if i in P and i not in orig]
    fora = [i for i, _ in e.get('itens', []) if i not in P]
    if fora:
        erros.append('fora da base do concierge (sem estoque?): ' + ', '.join(fora))
    if len(itens) < 4:
        erros.append('precisa de pelo menos 4 perfumes da loja à venda (tem %d)' % len(itens))
    intro = (e.get('intro') or '').strip()
    if len(intro) < 120:
        erros.append('a introdução está curta (escreva 2 a 4 frases sobre o original)')
    if not e.get('fontes'):
        erros.append('faltam as fontes da introdução')
    link = lambda p: '<a href="%s%s">%s</a>' % (LOJA, p['u'], html.escape(nome(p)))
    h = '<h2>Perfume parecido com %s</h2>\n\n<p>%s Nesta página reunimos %sos perfumes que a comunidade internacional de perfumaria e a equipe da <strong>@LOJABIT</strong> mais comparam a ele, todos originais.</p>\n\n' % (
        html.escape(ref), html.escape(intro), 'o original e ' if orig else '')
    if orig:
        h += '<h2>O original na @LOJABIT</h2>\n\n<ul>\n' + ''.join('\t<li>%s</li>\n' % link(P[i]) for i in orig) + '</ul>\n\n'
    h += '<h2>Os mais parecidos</h2>\n\n<ul>\n' + ''.join('\t<li>%s: %s</li>\n' % (link(P[i]), html.escape(m or porque_auto(P[i], k))) for k, (i, m) in enumerate(itens)) + '</ul>\n\n'
    ps = [P[i] for i, _ in itens]
    arabes = [p for p in ps if p['t'] == 'A']
    como = (e.get('como_escolher') or '').strip() or (
        'Se a ideia é chegar o mais perto do %s, comece pelo %s%s. Na dúvida, o <a href="/decants">decant de 5 ml</a> deixa você comparar dois ou três na sua pele antes do frasco.' % (
            html.escape(ref), html.escape(ps[0]['n']), (' ou pelo ' + html.escape(ps[1]['n'])) if len(ps) > 1 else ''))
    h += '<h2>Como escolher</h2>\n\n<p>%s</p>\n\n' % como
    faq = e.get('faq') or [
        ['Qual perfume é mais parecido com o %s?' % ref, 'Entre os perfumes da @LOJABIT, o %s, da %s, e o %s, da %s, são os mais apontados como parecidos.' % (ps[0]['n'], ps[0]['m'], ps[1]['n'], ps[1]['m'])],
        ['Qual perfume árabe é parecido com o %s?' % ref, ('O %s, da %s, segue a mesma linha.' % (arabes[0]['n'], arabes[0]['m'])) if arabes else 'Veja a lista acima: ela traz os árabes, importados e de nicho que seguem a mesma linha.'],
        ['Os parecidos são iguais ao %s?' % ref, 'Não. São perfumes originais de outras casas que seguem a mesma ideia olfativa; mudam a intensidade, o fundo e a fixação. Por isso vale testar pelo decant.']]
    h += '<h2>Perguntas frequentes</h2>\n\n' + ''.join('<p><strong>%s</strong><br />\n%s</p>\n\n' % (html.escape(q), html.escape(r)) for q, r in faq)
    cont = {}
    for p in ps:
        for f in p['fams'][:3]:
            cont[f[0]] = (cont.get(f[0], (0, f[1]))[0] + 1, f[1])
    fams = sorted(cont.items(), key=lambda x: -x[1][0])[:3]
    if fams:
        h += '<!-- lb-estilo --><h2>Explore pelo estilo</h2>\n\n<p>Os perfumes desta página são, na maioria, %s. Clique no estilo para ver outros perfumes com a mesma pegada, além dos parecidos desta página.</p>\n<!-- /lb-estilo -->\n\n' % (
            ', '.join('<a href="%s">%s</a>' % (u, html.escape(n.lower())) for n, (_, u) in fams[:-1]) + (' e ' if len(fams) > 1 else '') + '<a href="%s">%s</a>' % (fams[-1][1][1], html.escape(fams[-1][0].lower())))
    h += ('<h2>Por que comprar na <strong>@LOJABIT</strong></h2>\n\n<ul>\n\t<li>Perfumes 100% originais, de distribuidores oficiais e importação própria.</li>\n'
          '\t<li>Perfumaria familiar e independente desde 2014, em Volta Redonda (RJ).</li>\n\t<li>10% off no Pix ou até 3x sem juros no cartão.</li>\n'
          '\t<li>Frete grátis acima de R$ 200 no Sudeste e de R$ 400 no resto do Brasil, motoboy em Volta Redonda e Barra Mansa e retirada na loja.</li>\n</ul>\n')
    texto = re.sub(r'<[^>]+>', ' ', h)
    if PROIBIDO.search(texto):
        erros.append('palavra proibida no texto: ' + PROIBIDO.search(texto).group(0))
    curtos = ', '.join(p['n'] for p in ps[:3])
    seo = {'title': ('Perfumes Parecidos com %s | @LOJABIT' % ref)[:70],
           'description': ('Perfumes parecidos com %s: %s e mais, todos originais. Frascos e decants de 5, 10 e 30 ml.' % (ref, curtos))[:160]}
    url = '/perfumes-parecidos-com-' + slug(ref)
    return {'ref': ref, 'url': url, 'html': h, 'seo': seo, 'orig': orig, 'itens': [i for i, _ in itens], 'erros': erros}


def criar(m):
    pg_arq = os.path.join(RAIZ, 'carrossel', 'paginas.json')
    paginas = json.load(open(pg_arq, encoding='utf-8'))
    if any(slug(p['ref']) == slug(m['ref']) or p['u'] == m['url'] for p in paginas):
        sys.exit('já existe página para ' + m['ref'])
    prov = ' '.join(w.capitalize() for w in m['url'].strip('/').split('-'))       # nome sem acento: o link nasce dele
    st, t = req('POST', '/categoria/', {'nome': prov, 'categoria_pai': '/api/v1/categoria/%d' % PAI, 'descricao': m['html']})
    if st != 201:
        sys.exit('ERRO ao criar a categoria: %s %s' % (st, t[:200]))
    cid = json.loads(t)['id']
    st, t = req('GET', '/categoria/%d' % cid)
    d = json.loads(t)
    if not d.get('url', '').endswith(m['url']):
        req('PUT', '/categoria/%d' % cid, {'nome': 'Criada por engano %d (pode apagar)' % cid, 'categoria_pai': '/api/v1/categoria/977544', 'descricao': ''})
        sys.exit('o link saiu diferente (%s); a categoria foi escondida como "Criada por engano"' % d.get('url'))
    st1, _ = req('PUT', '/categoria/%d' % cid, {'nome': 'Perfumes Parecidos com ' + m['ref']})
    sid = (d.get('seo') or '').rstrip('/').split('/')[-1]
    st2, _ = req('PUT', '/seo/%s' % sid, m['seo']) if sid else (0, '')
    lig = []
    for pid in m['orig'] + m['itens']:                # só acrescenta a categoria nova; as que o perfume já tem ficam
        st, t = req('GET', '/produto/%s' % pid)
        if st != 200:
            lig.append('%s: erro de leitura %s' % (pid, st)); continue
        atuais = [c for c in (json.loads(t).get('categorias') or [])]
        ids = [c.rstrip('/').split('/')[-1] for c in atuais]
        if str(cid) in ids:
            continue
        st, t = req('PUT', '/produto/%s' % pid, {'categorias': ['/api/v1/categoria/%s' % x for x in ids] + ['/api/v1/categoria/%d' % cid]})
        if st != 200:
            lig.append('%s: erro %s' % (pid, st))
    paginas.append({'cat': str(cid), 'u': m['url'], 'ref': m['ref'], 'produtos': m['orig'] + m['itens'], 'original': m['orig']})
    json.dump(paginas, open(pg_arq, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('criada: %s%s (categoria %d; nome %s, SEO %s; %d perfumes ligados%s)' % (LOJA, m['url'], cid, st1, st2, len(m['orig'] + m['itens']) - len(lig), ('; ' + '; '.join(lig)) if lig else ''))


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ('--mostrar', '--criar'):
        sys.exit(__doc__)
    e = json.load(open(sys.argv[2], encoding='utf-8'))
    m = montar(e, base())
    if m['erros']:
        sys.exit('NÃO ESTÁ PRONTA:\n- ' + '\n- '.join(m['erros']))
    if sys.argv[1] == '--mostrar':
        print(m['url']); print(json.dumps(m['seo'], ensure_ascii=False)); print(re.sub(r'\n{3,}', '\n\n', re.sub(r'<[^>]+>', '', m['html'])))
        return
    criar(m)


if __name__ == '__main__':
    main()
