#!/usr/bin/env python3
"""Avisa o Bing das páginas do www.lojabit.com que mudaram — 10/12/2026.

Pedido do Nevander (plano para dominar as citações no Copilot): o Bing tem de saber na hora quando um produto
muda de preço, acaba, volta ou entra no site, e quando sai uma página nova ("parecidos com", guias).
O IndexNow não serve para o www.lojabit.com porque a Loja Integrada não deixa pôr o arquivo da chave na raiz,
então este script usa a API de envio de URLs do Bing Webmaster Tools (chave no segredo BING_API_KEY do GitHub).

Como funciona:
  - monta a "assinatura" de cada página a partir dos dados que os robôs já mantêm no repositório
    (concierge/base.json, concierge/outros.json, carrossel/relogios.json, carrossel/paginas.json e o manifesto das guias);
  - compara com o estado da rodada anterior (guardado no ramo "ia", em estado/bing.json);
  - avisa o Bing das páginas novas, das que mudaram (nome, tamanhos, preço, estoque) e das que saíram (esgotaram);
  - respeita a cota diária do Bing: o que não couber fica na fila para a próxima rodada;
  - sem a chave, não envia nada e só guarda a fila (nada se perde).

Uso: BING_API_KEY=... python3 ferramentas/bing_aviso.py --antigo /tmp/ia-antigo/estado/bing.json --novo /tmp/ia/estado/bing.json
"""
import argparse, hashlib, json, os, sys, time, urllib.error, urllib.parse, urllib.request

SITE = 'https://www.lojabit.com'
API = 'https://ssl.bing.com/webmaster/api.svc/json/'
SITES_CANDIDATOS = ['https://www.lojabit.com/', 'https://lojabit.com/', 'http://www.lojabit.com/', 'lojabit.com']
LOTE = 500
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ordem de prioridade quando a cota não dá para tudo (as mais citadas pelo Copilot primeiro)
PRIORIDADE = {'parecidos': 0, 'guia': 1, 'perfume': 2, 'relogio': 3, 'outro': 4}


def ler_json(rel, padrao):
    try:
        with open(os.path.join(RAIZ, rel), encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return padrao


def assinatura(obj):
    return hashlib.sha1(json.dumps(obj, ensure_ascii=False, sort_keys=True).encode('utf-8')).hexdigest()[:16]


def endereco(caminho):
    if caminho.startswith('http'):
        return caminho
    return SITE + (caminho if caminho.startswith('/') else '/' + caminho)


def paginas_atuais():
    """{url: [tipo, assinatura]} de tudo o que vale avisar."""
    pg = {}
    base = ler_json('concierge/base.json', {})
    for it in base.get('itens', []):
        if it.get('u'):
            pg[endereco(it['u'])] = ['perfume', assinatura([it.get('n'), it.get('s')])]
    for it in ler_json('concierge/outros.json', {}).get('itens', []):
        if it.get('u'):
            pg[endereco(it['u'])] = ['outro', assinatura([it.get('n'), it.get('p'), it.get('disp')])]
    rel = ler_json('carrossel/relogios.json', {}).get('r', [])
    for it in (rel if isinstance(rel, list) else rel.values()):
        if isinstance(it, dict) and it.get('u'):
            pg[endereco(it['u'])] = ['relogio', assinatura([it.get('n'), it.get('p'), it.get('disp')])]
    for it in ler_json('carrossel/paginas.json', []):
        if isinstance(it, dict) and it.get('u'):
            pg[endereco(it['u'])] = ['parecidos', assinatura([it.get('ref'), it.get('produtos')])]
    for it in ler_json('ferramentas/guias/out/manifesto.json', []):
        if isinstance(it, dict) and it.get('slug'):
            pg[endereco('/pagina/%s.html' % it['slug'])] = ['guia', assinatura([it.get('titulo'), it.get('meta')])]
    return pg


def chamar(metodo, chave, corpo=None, params=None):
    q = {'apikey': chave}
    q.update(params or {})
    url = API + metodo + '?' + urllib.parse.urlencode(q)
    dados = json.dumps(corpo).encode('utf-8') if corpo is not None else None
    req = urllib.request.Request(url, data=dados, method='POST' if dados else 'GET',
                                 headers={'Content-Type': 'application/json; charset=utf-8', 'User-Agent': 'lojabit-bing-aviso/1.0'})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            t = r.read().decode('utf-8', 'replace')
            return r.status, (json.loads(t) if t.strip() else {})
    except urllib.error.HTTPError as e:
        # nunca mostrar o endereço (tem a chave): só o código e o começo da resposta
        return e.code, {'erro': e.read()[:300].decode('utf-8', 'replace')}
    except Exception as e:  # noqa: BLE001
        return 0, {'erro': type(e).__name__}


def descobrir_site(chave):
    for s in SITES_CANDIDATOS:
        st, r = chamar('GetUrlSubmissionQuota', chave, params={'siteUrl': s})
        d = r.get('d') if isinstance(r, dict) else None
        if st == 200 and isinstance(d, dict) and 'DailyQuota' in d:
            return s, int(d.get('DailyQuota') or 0)
    return None, 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--antigo', required=True)
    ap.add_argument('--novo', required=True)
    ap.add_argument('--todos', action='store_true', help='pôr todas as páginas na fila')
    a = ap.parse_args()

    try:
        with open(a.antigo, encoding='utf-8') as f:
            velho = json.load(f)
    except (OSError, ValueError):
        velho = {}
    assin_velha = velho.get('assin', {})
    fila_velha = velho.get('fila', [])

    atuais = paginas_atuais()
    if len(atuais) < 300:
        # dados incompletos (robô falhou?): não mexe em nada, só repete o estado anterior
        print('::warning::Bing: só %d páginas nos dados; nada foi avisado e o estado anterior foi mantido.' % len(atuais))
        estado = velho
    else:
        primeira = not assin_velha
        if primeira or a.todos:
            mudou = list(atuais)
        else:
            mudou = [u for u, (t, s) in atuais.items() if assin_velha.get(u) != s]
        saiu = [u for u in assin_velha if u not in atuais]
        tipo = {u: t for u, (t, s) in atuais.items()}
        novos = sorted(set(mudou) | set(saiu), key=lambda u: (PRIORIDADE.get(tipo.get(u), 5), u))
        fila = list(dict.fromkeys(fila_velha + novos))  # o que já esperava vai primeiro
        print('Bing: %d páginas conhecidas; %d mudaram ou são novas, %d saíram; fila agora: %d%s'
              % (len(atuais), len(mudou), len(saiu), len(fila), ' (primeira rodada: todas)' if primeira else ''))

        chave = os.environ.get('BING_API_KEY', '').strip()
        enviados = 0
        site = None
        if not chave:
            print('::notice::Bing: segredo BING_API_KEY ainda não existe; a fila fica guardada para quando existir.')
        elif fila:
            site, cota = descobrir_site(chave)
            if not site:
                print('::warning::Bing: a chave não abriu nenhum dos endereços do site na API; nada enviado.')
            else:
                print('Bing: site %s, cota de hoje: %d' % (site, cota))
                vez = fila[:max(0, cota)]
                for i in range(0, len(vez), LOTE):
                    lote = vez[i:i + LOTE]
                    st, r = chamar('SubmitUrlbatch', chave, corpo={'siteUrl': site, 'urlList': lote})
                    if st != 200:
                        print('::warning::Bing respondeu %s ao enviar %d páginas: %s' % (st, len(lote), str(r.get('erro', ''))[:200]))
                        break
                    enviados += len(lote)
                    time.sleep(1)
                fila = fila[enviados:]
                print('ok: %d páginas avisadas ao Bing; ficaram %d na fila' % (enviados, len(fila)))
        estado = {
            'gerado': time.strftime('%Y-%m-%d %H:%M', time.gmtime(time.time() - 3 * 3600)),
            'site_api': site or velho.get('site_api'),
            'ultimo_envio': {'quando': time.strftime('%Y-%m-%d %H:%M', time.gmtime(time.time() - 3 * 3600)), 'paginas': enviados}
            if enviados else velho.get('ultimo_envio'),
            'assin': {u: s for u, (t, s) in atuais.items()},
            'fila': fila,
        }
    os.makedirs(os.path.dirname(a.novo), exist_ok=True)
    with open(a.novo, 'w', encoding='utf-8') as f:
        json.dump(estado, f, ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    try:
        main()
    except Exception as e:  # noqa: BLE001 - nunca derrubar a publicação dos arquivos por causa do aviso
        print('::warning::Bing: erro inesperado (%s); o estado anterior foi mantido.' % type(e).__name__)
        ap = sys.argv
        try:
            i, j = ap.index('--antigo') + 1, ap.index('--novo') + 1
            os.makedirs(os.path.dirname(ap[j]), exist_ok=True)
            with open(ap[i], encoding='utf-8') as f, open(ap[j], 'w', encoding='utf-8') as g:
                g.write(f.read())
        except Exception:  # noqa: BLE001
            pass
