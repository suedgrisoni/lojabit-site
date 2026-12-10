#!/usr/bin/env python3
"""Aviso aos buscadores (IndexNow) e datas certas no sitemap dos arquivos para IAs — 10/12/2026.

Os arquivos do ramo "ia" são refeitos várias vezes por dia e todos trazem a hora em que foram gerados. Sem cuidado,
o sitemap diria que tudo mudou todo dia e o Bing seria avisado de páginas que não mudaram. Este script:

  comparar  compara a versão nova (--novo) com a publicada (--antigo) ignorando as datas e horas de geração;
            mantém no sitemap.xml a data antiga (lastmod) dos arquivos que não mudaram de verdade e
            grava em --lista os endereços que mudaram, entraram ou saíram.
  enviar    espera a versão nova estar no ar (o llms.txt servido igual ao gerado e a chave no endereço)
            e avisa o IndexNow (Bing, Yandex, Seznam, Naver e outros) dos endereços da lista.
            Se o HTTPS do domínio ainda não funciona, só avisa e sai sem erro: nada é enviado.

Uso no GitHub Actions: veja .github/workflows/ia.yml.
"""
import argparse, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request

EXT = ('.txt', '.md', '.html')
FORA = {'robots.txt', 'CNAME', '.nojekyll', 'sitemap.xml'}
DATA_HORA = re.compile(r'\d{2}/\d{2}/\d{4} às \d{2}:\d{2}')
LEITURA = re.compile(r'\(última leitura do robô: [^)]*\)')
ENDPOINT = 'https://api.indexnow.org/indexnow'


def arquivos(pasta, chave):
    out = {}
    if not os.path.isdir(pasta):
        return out
    for raiz, dirs, nomes in os.walk(pasta):
        dirs[:] = [x for x in dirs if not x.startswith('.')]
        for n in nomes:
            rel = os.path.relpath(os.path.join(raiz, n), pasta).replace(os.sep, '/')
            if rel in FORA or not rel.endswith(EXT) or rel == chave + '.txt':
                continue
            with open(os.path.join(raiz, n), encoding='utf-8', errors='replace') as f:
                out[rel] = f.read()
    return out


def normal(t):
    return LEITURA.sub('', DATA_HORA.sub('', t))


def lastmods(caminho):
    try:
        with open(caminho, encoding='utf-8') as f:
            t = f.read()
    except OSError:
        return {}
    return dict(re.findall(r'<loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>', t))


def url_de(base, rel):
    return base + '/' + ('' if rel == 'index.html' else rel)


def comparar(a):
    base = a.base.rstrip('/')
    velho, novo = arquivos(a.antigo, a.chave), arquivos(a.novo, a.chave)
    mudou = sorted(r for r in novo if r not in velho or normal(novo[r]) != normal(velho[r]))
    saiu = sorted(r for r in velho if r not in novo)
    primeira = not os.path.exists(os.path.join(a.antigo, a.chave + '.txt'))
    if primeira or a.todos:
        lista = sorted(set(novo) | set(saiu))
    else:
        lista = mudou + saiu
    # sitemap: quem não mudou de verdade mantém a data publicada antes
    sm = os.path.join(a.novo, 'sitemap.xml')
    antigos = lastmods(os.path.join(a.antigo, 'sitemap.xml'))
    if os.path.exists(sm):
        with open(sm, encoding='utf-8') as f:
            t = f.read()
        def troca(m):
            loc, data = m.group(1), m.group(2)
            rel = loc[len(base) + 1:] if loc.startswith(base + '/') else None
            if rel and rel in velho and rel not in mudou and loc in antigos:
                data = antigos[loc]
            return '<loc>%s</loc><lastmod>%s</lastmod>' % (loc, data)
        t2 = re.sub(r'<loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>', troca, t)
        with open(sm, 'w', encoding='utf-8', newline='\n') as f:
            f.write(t2)
    urls = [url_de(base, r) for r in lista]
    if lista and 'sitemap.xml' not in lista:
        urls.append(base + '/sitemap.xml')
    with open(a.lista, 'w', encoding='utf-8') as f:
        f.write('\n'.join(urls) + ('\n' if urls else ''))
    print('arquivos: %d publicados antes, %d agora; mudaram de verdade: %d; saíram: %d; %s'
          % (len(velho), len(novo), len(mudou), len(saiu),
             'primeiro aviso: todos os endereços' if primeira else ('aviso de todos (pedido)' if a.todos else 'aviso só dos que mudaram')))
    for r in (mudou + saiu)[:40]:
        print('  ', r)


def baixar(url, tempo=20):
    req = urllib.request.Request(url, headers={'User-Agent': 'lojabit-ia-indexnow/1.0', 'Cache-Control': 'no-cache'})
    with urllib.request.urlopen(req, timeout=tempo) as r:
        return r.status, r.read().decode('utf-8', 'replace')


def enviar(a):
    base = a.base.rstrip('/')
    if not base.startswith('https://'):
        print('::notice::IndexNow: o endereço dos arquivos não é https; nada enviado.')
        return
    with open(a.lista, encoding='utf-8') as f:
        urls = [u.strip() for u in f if u.strip()]
    if not urls:
        print('IndexNow: nenhum arquivo mudou de verdade; nada a avisar.')
        return
    with open(os.path.join(a.novo, 'llms.txt'), encoding='utf-8') as f:
        esperado = f.read()
    chave_url = '%s/%s.txt' % (base, a.chave)
    limite = time.time() + a.espera
    no_ar = False
    ultimo = ''
    while time.time() < limite:
        try:
            s1, chave = baixar(chave_url + '?v=%d' % time.time())
            s2, llms = baixar('%s/llms.txt?v=%d' % (base, time.time()))
            if s1 == 200 and chave.strip() == a.chave and s2 == 200 and llms.strip() == esperado.strip():
                no_ar = True
                break
            ultimo = 'versão nova ainda não está no ar'
        except urllib.error.URLError as e:
            ultimo = 'erro ao abrir %s: %s' % (base, getattr(e, 'reason', e))
            if 'CERTIFICATE' in str(e).upper() or 'SSL' in str(e).upper():
                print('::notice::IndexNow: o HTTPS de %s ainda não funciona (%s); nada enviado.' % (base, ultimo))
                return
        except Exception as e:  # noqa: BLE001 - qualquer falha de rede só adia o aviso
            ultimo = 'erro: %s' % e
        time.sleep(15)
    if not no_ar:
        print('::notice::IndexNow: a versão nova não apareceu no ar em %d s (%s); nada enviado.' % (a.espera, ultimo))
        return
    host = urllib.parse.urlparse(base).hostname
    enviados = 0
    for i in range(0, len(urls), 9000):
        corpo = json.dumps({'host': host, 'key': a.chave, 'keyLocation': chave_url, 'urlList': urls[i:i + 9000]}).encode('utf-8')
        req = urllib.request.Request(ENDPOINT, data=corpo, method='POST',
                                     headers={'Content-Type': 'application/json; charset=utf-8', 'User-Agent': 'lojabit-ia-indexnow/1.0'})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                print('IndexNow: %d endereços enviados (resposta %d).' % (len(urls[i:i + 9000]), r.status))
                enviados += len(urls[i:i + 9000])
        except urllib.error.HTTPError as e:
            significado = {400: 'pedido mal formado', 403: 'chave não confere', 422: 'endereço fora do domínio',
                           429: 'muitos avisos seguidos'}.get(e.code, 'erro')
            print('::warning::IndexNow respondeu %d (%s): %s' % (e.code, significado, e.read()[:300]))
            return
    print('ok: %d endereços avisados' % enviados)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('acao', choices=['comparar', 'enviar'])
    ap.add_argument('--antigo', default='/tmp/ia-antigo')
    ap.add_argument('--novo', default='/tmp/ia')
    ap.add_argument('--base', required=True)
    ap.add_argument('--chave', required=True)
    ap.add_argument('--lista', default='/tmp/ia-mudou.txt')
    ap.add_argument('--todos', action='store_true', help='avisar todos os endereços, não só os que mudaram')
    ap.add_argument('--espera', type=int, default=300, help='segundos esperando a versão nova entrar no ar')
    a = ap.parse_args()
    if not re.fullmatch(r'[0-9a-f]{8,128}', a.chave):
        sys.exit('ERRO: chave do IndexNow inválida')
    comparar(a) if a.acao == 'comparar' else enviar(a)


if __name__ == '__main__':
    main()
