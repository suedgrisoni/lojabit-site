#!/usr/bin/env python3
"""Refaz no padrão da loja a página de relógio e de creme/body splash antigos (os perfumes são no refazer.py).

O texto vem num arquivo, um bloco por produto:
  Creme ou body splash
    #ID|S ou C|Marca|Fragrância|ml|família da fragrância|para quem
    h: subtítulo  i: abertura (continua a frase "O Body Splash X ...")  s: sensação  n: notas  u: como usar  c: combine com (aceita link)
    f: pergunta?|resposta   (3 linhas)
  Relógio
    @ID|Marca|Nome completo do produto|Nome curto|Referência|auto/quartzo/solar|espessura mm|água m|couro/metal|funções (d data, c cronógrafo, l luminoso, g GMT)|reserva h|família do dossiê (ou =social, =campo... quando não há família)
    h: subtítulo  i: abertura  d: segundo parágrafo  b: destaques separados por |  e: ficha Chave=valor;Chave=valor  k: para quem é
    f: pergunta?|resposta   (3 linhas)
A história da marca, o "Você sabia?" e o dossiê do modelo saem dos arquivos de dossiê que já existem.

Uso:  python3 ferramentas/refazer_outros.py ARQ --conferir | --mostrar ID | --gravar [ID ...]
Nunca mexe em link, preço, foto ou estoque. Cópia do produto antigo em ~/backup-refazer.
"""
import html, json, os, re, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import guias_produtos as GP, perfumes_dossie as PD, relogios_dossie as RD
from refazer import FORA, PAIS
E = lambda t: html.escape(t, quote=False)
H = lambda t: '<h3>%s</h3>\n' % E(t)
UL = lambda L: '<ul>\n' + ''.join('<li>%s</li>\n' % i for i in L) + '</ul>\n\n'
B = lambda k, v: '<strong>%s:</strong> %s' % (E(k), v)
_inf = RD.infere_cats; RD.infere_cats = lambda x: x.get('cats') or _inf(x)
PAIS = dict(PAIS, **{"Victoria's Secret": 'Estados Unidos', 'Isabelle La Belle': 'Emirados Árabes Unidos', 'Seiko': 'Japão', 'Orient': 'Japão', 'Tissot': 'Suíça', 'Invicta': 'marca fundada na Suíça, hoje com sede nos Estados Unidos'})
MARCA_PG = {"Victoria's Secret": 'hidratante-victorias-secret'}
PQ = ['Frete grátis em compras acima de R$ 200 para o Sudeste e acima de R$ 400 para as demais regiões. Envio por Correios (PAC e SEDEX), J&amp;T e transportadoras, com o código de rastreio também no WhatsApp.',
      'Retirada na loja em Volta Redonda (RJ) e entrega por motoboy na cidade e região.', 'Se quiser, enviamos foto ou vídeo do seu produto antes do envio.']


def ler(arq):
    X = []
    for l in open(arq, encoding='utf-8'):
        l = l.rstrip('\n')
        if l[:1] == '#':
            i, t, m, n, ml, fr, pq = l[1:].split('|'); X.append({'id': i, 'k': 'corpo', 't': t, 'm': m, 'n': n, 'ml': ml, 'fr': fr, 'pq': pq, 'f': []})
        elif l[:1] == '@':
            i, m, nome, n, ref, tipo, esp, agua, pul, fn, res, fam = l[1:].split('|')
            X.append({'id': i, 'k': 'relogio', 'm': m, 'nome': nome, 'n': n, 'ref': ref, 'f': [], 'fam': fam,
                      'x': {'n': nome, 'mk': m, 'tipo': tipo, 'esp': float(esp or 0) or None, 'agua': int(agua or 0), 'pul': pul, 'fn': fn, 'res': int(res or 0)}})
        elif re.match(r'[a-z]: ', l):
            if l[0] == 'f': X[-1]['f'].append(l[3:].split('|', 1))
            else: X[-1]['_' + l[0]] = l[3:]
    return X


def nome(x):
    if x['k'] == 'relogio': return x['nome']
    un = 'g' if x['m'] == 'Isabelle La Belle' else 'ml'
    return '%s %s %s %s%s' % ('Body Splash' if x['t'] == 'S' else 'Creme Hidratante', x['m'], x['n'], x['ml'], un)


def faq(x): return H('Perguntas frequentes') + ''.join('<p><strong>%s</strong><br />\n%s</p>\n\n' % (E(a), E(b)) for a, b in x['f'])


def monta(x):
    pid, N = x['id'], nome(x)
    if x['k'] == 'corpo':
        mk = '<a href="https://www.lojabit.com/%s">%s</a>' % (MARCA_PG[x['m']], E(x['m'])) if x['m'] in MARCA_PG else E(x['m'])
        tipo = 'body splash (névoa corporal perfumada)' if x['t'] == 'S' else 'creme hidratante corporal perfumado'
        d = '<h2>%s: %s</h2>\n\n<p>O <strong>%s</strong>, da %s, %s</p>\n\n' % (E(x['n']), E(x['_h']), E(N), mk, E(x['_i']))
        d += H('Qual é a sensação do %s?' % x['n']) + '<p>%s</p>\n\n' % E(x['_s']) + H('Notas da fragrância') + '<p>%s.</p>\n\n' % E(x['_n'][0].upper() + x['_n'][1:])
        d += H('Como usar') + '<p>%s</p>\n\n<p>%s</p>\n\n' % (E(x['_u']), x['_c'])
        d += H('Ficha técnica') + UL([B('Marca', E('%s (%s)' % (x['m'], PAIS[x['m']]))), B('Tipo', tipo), B('Volume', '%s %s' % (x['ml'], 'g' if x['m'] == 'Isabelle La Belle' else 'ml')), B('Fragrância', E(x['fr'])), B('Para quem', E(x['pq']))])
        d += faq(x) + H('Por que comprar na @LOJABIT') + UL(['Produto original, de distribuidores oficiais.'] + PQ)
        if x['m'] in PD.CASAS:
            PD.PERFUMES['produtos'].setdefault(pid, {}).update({'curto': x['n'], 'art': 'o', 'casa': x['m'], 'corpo': True, 'perf': [], 'vs': PD.PERFUMES['produtos'].get(pid, {}).get('vs', []), 'so_casa': time.strftime('%Y-%m-%d')})
            S = PD.secoes(pid)
            if S: d = PD.aplica(d, S)
        return d
    ficha = [B('Marca', '%s (%s)' % (E(x['m']), PAIS[x['m']]))] + [B(*[E(t.strip()) for t in kv.split('=', 1)]) for kv in x['_e'].split(';')]
    d = '<h2>%s %s: %s</h2>\n\n<p>%s</p>\n\n<p>%s</p>\n\n' % (E(x['m']), E(x['n']), E(x['_h']), E(x['_i']), E(x['_d']))
    d += H('Destaques') + UL([E(t.strip()) for t in x['_b'].split('|')]) + H('Ficha técnica') + UL(ficha) + H('Para quem é') + '<p>%s</p>\n\n' % E(x['_k'])
    d += faq(x) + H('Por que comprar na @LOJABIT') + UL(['Relógio original, com foto ou vídeo do produto antes do envio, se você quiser.'] + PQ[:2])
    if x['fam'][:1] == '=': x['x']['cats'] = x['fam'][1:].split('+')
    elif x['fam']: RD.MODELOS['produtos'].setdefault(pid, {})['f'] = x['fam']
    return RD.aplica(d, RD.secoes(pid, x['x']))


def seo(x):
    N = nome(x)
    T = N
    if x['k'] == 'relogio':
        T = 'Relógio %s %s' % (x['m'], x['n']) + (' ' + x['ref'] if x['ref'] and x['ref'] not in x['n'] else '')
        T += ' - @LOJABIT' if len(T) <= 49 else ''
    if len(T) > 65: T = T[:65].rsplit(' ', 1)[0]
    D = '%s original: %s. Veja a ficha completa, para que ele serve e modelos parecidos na @LOJABIT.' if x['k'] == 'relogio' else '%s original: %s. Veja notas, como usar e opções parecidas na @LOJABIT.'
    return T, D % (('%s %s' % (x['m'], x['n'])) if x['k'] == 'relogio' else N, x['_h'])


def conferir(X):
    er = []
    for x in X:
        for k in ('hisnuc' if x['k'] == 'corpo' else 'hidbek'):
            if not x.get('_' + k): er.append('%s %s: falta %s' % (x['id'], x['n'], k))
        if len(x['f']) != 3 or any(len(q) != 2 for q in x['f']): er.append('%s: são 3 perguntas' % x['n'])
        m = FORA.search(' '.join(str(v) for k, v in x.items() if k[0] == '_') + ' '.join(' '.join(q) for q in x['f']))
        if m: er.append('%s: palavra a evitar (%s)' % (x['n'], m.group(0)))
        if x['m'] not in PAIS: er.append('%s: marca sem país' % x['n'])
        elif not er: monta(x)
    return er


def main():
    a = sys.argv[1:]
    if len(a) < 2: sys.exit(__doc__)
    X = ler(a[0]); er = conferir(X); ids = [i for i in a[2:] if i.isdigit()]
    if a[1] == '--conferir' or er: print(len(X), 'blocos;', len(er), 'problemas'); print('\n'.join(er)); return
    if a[1] == '--mostrar':
        for x in X:
            if x['id'] in ids: print(nome(x)); print(seo(x)); print(monta(x))
        return
    if a[1] != '--gravar': sys.exit(__doc__)
    req = GP._api(); bk = os.path.expanduser('~/backup-refazer'); os.makedirs(bk, exist_ok=True)
    for x in X:
        if ids and x['id'] not in ids: continue
        p = json.loads(req('GET', '/produto/' + x['id'])[1])
        if p.get('removido'): print(x['id'], x['n'], '| excluído no painel'); continue
        if not os.path.exists(os.path.join(bk, x['id'] + '.json')): json.dump(p, open(os.path.join(bk, x['id'] + '.json'), 'w'), ensure_ascii=False)
        d, (T, D) = monta(x), seo(x)
        c, _ = req('PUT', '/produto/' + x['id'], {'nome': nome(x), 'descricao_completa': d})
        c2, _ = req('PUT', '/seo/' + str(p['seo']).rstrip('/').split('/')[-1], {'title': T, 'description': D})
        q = json.loads(req('GET', '/produto/' + x['id'])[1])
        ok = q['nome'] == nome(x) and q['descricao_completa'] == d and q['url'] == p['url'] and q['ativo'] == p['ativo']
        print(x['id'], nome(x), '|', 'ok' if ok else 'ERRO %s' % c, '| seo %s' % c2, '| %d letras' % len(d), flush=True)
    json.dump(PD.PERFUMES, open(os.path.join(AQUI, 'perfumes_dossie_perfumes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
