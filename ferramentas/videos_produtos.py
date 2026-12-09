#!/usr/bin/env python3
"""Vídeo do canal @lojabit (YouTube Shorts) na descrição do perfume (09/12/2026, item 7 das melhorias aprovadas pelo
Nevander: "já tenho diversos vídeos assim no insta e youtube, acha que dá pra reaproveitar?"; "precisa ser feito com
cuidado, inteligência e bem feito").

Cada perfume de ferramentas/videos_produtos.json ganha, logo depois do "Em resumo" (ou da abertura, se não houver):

    <h3>Veja em vídeo</h3>
    <p><a href="https://www.youtube.com/shorts/ID" data-data="AAAA-MM-DD" data-dur="SEG"><img src="https://i.ytimg.com/vi/ID/hqdefault.jpg" alt="LEGENDA" loading="lazy" width="480" height="360"></a></p>
    <p>LEGENDA. Mais vídeos no canal <a href="https://www.youtube.com/@lojabit">@lojabit no YouTube</a>.</p>

Leve: na página vai só a capa pequena (~13 KB, carregada quando a pessoa rola até ela). O código 1799015 (dist/rod.js)
põe o botão de play, faz o vídeo tocar ali mesmo quando a pessoa toca na capa (o player do YouTube só é baixado nessa
hora) e entrega ao Google os dados do vídeo (VideoObject). Sem o código, a capa continua sendo um link para o vídeo.

Seguro de rodar de novo (troca o bloco antigo, nunca duplica); só mexe em descrição no padrão do site; guarda a
descrição antiga e confere depois que nome, url, SEO, categorias, marca e sku não mudaram.

Uso:
  python3 ferramentas/videos_produtos.py --mostrar ID      mostra o bloco (não grava)
  python3 ferramentas/videos_produtos.py --gravar ID ...   grava pela API
  python3 ferramentas/videos_produtos.py --todos           grava todos os da lista que ainda não estão iguais
"""
import html, json, os, re, sys, time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import guias_produtos as GP
import resumo_produtos as RP

LISTA = os.path.join(AQUI, 'videos_produtos.json')
TITULO = 'Veja em vídeo'
E = lambda s: html.escape(str(s), quote=True)


def lista():
    return {k: v for k, v in json.load(open(LISTA, encoding='utf-8')).items() if not k.startswith('_')}


def bloco(pid):
    x = lista().get(pid)
    if not x:
        return None
    v, leg = x['v'], x['legenda'].rstrip('.')
    return ('<h3>%s</h3>\r\n<p><a href="https://www.youtube.com/shorts/%s" data-data="%s" data-dur="%d">'
            '<img src="https://i.ytimg.com/vi/%s/hqdefault.jpg" alt="%s" loading="lazy" width="480" height="360"></a></p>\r\n'
            '<p>%s. Mais vídeos no canal <a href="https://www.youtube.com/@lojabit">@lojabit no YouTube</a>.</p>'
            % (TITULO, v, x['data'], int(x['dur']), v, E(leg), html.escape(leg, quote=False)))


def tira(d):
    return re.sub(r'\s*<h3>' + re.escape(TITULO) + r'</h3>[\s\S]*?(?=<h[234][ >]|$)', '\r\n', d)


def aplica(d, b):
    d0 = tira(d or '')
    m = re.search(r'<h3>Em resumo</h3>\s*<ul>[\s\S]*?</ul>', d0)
    if m:
        i = m.end()
    else:
        e = re.search(r'<p>\s*<strong>Estilo olfativo:</strong>[\s\S]*?</p>', d0)
        if not e:
            return d0
        i = d0.find('<h3', e.end())
        if i < 0:
            return d0
    return d0[:i].rstrip() + '\r\n\r\n' + b + '\r\n\r\n' + d0[i:].lstrip()


def grava(req, pid, so_mostrar=False, bk='/tmp/videos_produtos_antigas'):
    b = bloco(pid)
    if not b:
        return 'sem vídeo na lista'
    c, t = req('GET', f'/produto/{pid}')
    if c != 200:
        return 'erro leitura %s' % c
    p = json.loads(t); d = p.get('descricao_completa') or ''
    if not RP.padrao(d):
        return 'descrição fora do padrão: não mexi'
    nd = aplica(d, b)
    if so_mostrar:
        return b
    if nd == d:
        return 'já estava igual'
    os.makedirs(bk, exist_ok=True)
    open(os.path.join(bk, f'{pid}_{int(time.time())}.html'), 'w', newline='').write(d)
    c, t = req('PUT', f'/produto/{pid}', {'descricao_completa': nd})
    c2, t2 = req('GET', f'/produto/{pid}'); q = json.loads(t2)
    mexeu = [k for k in ('nome', 'ativo', 'url', 'seo', 'categorias', 'marca', 'sku') if q.get(k) != p.get(k)]
    return ('ok' if q.get('descricao_completa') == nd else 'ERRO %s' % c) + (' | MEXEU EM ' + ','.join(mexeu) if mexeu else '')


def main():
    a = sys.argv[1:]
    if not a:
        print(__doc__); return
    req = GP._api()
    if a[0] == '--mostrar':
        for pid in a[1:]:
            print(grava(req, pid, so_mostrar=True)); print()
    elif a[0] in ('--gravar', '--todos'):
        ids = a[1:] if a[0] == '--gravar' else list(lista())
        for pid in ids:
            print(pid, GP.BASE.get(pid, {}).get('n', ''), '->', grava(req, pid))


if __name__ == '__main__':
    main()
