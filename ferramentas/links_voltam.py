#!/usr/bin/env python3
"""Devolve sozinho, nas descrições, os links dos perfumes que voltaram à loja (26/12/2026, pedido do Nevander).

ferramentas/links/retirados.json guarda cada trecho que perdeu o link porque o perfume saiu do ar:
  "onde" (produto/ID ou categoria/ID), "esperando" (perfumes que precisam voltar), "sem" (como está hoje) e "com" (como volta).
O trecho só volta quando TODOS os perfumes de "esperando" estão ativos, não excluídos, com estoque e com a página abrindo.
Se alguém mexeu no trecho depois, a ferramenta não toca nele: só avisa. Só muda descrição; nunca preço, estoque ou situação.

Uso (na raiz do repositório, com o token em ~/.lb/li_token):
  python3 ferramentas/links_voltam.py            # só mostra
  python3 ferramentas/links_voltam.py --gravar   # grava no site e marca "voltou" no retirados.json (depois: commit do arquivo)
"""
import datetime, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guias_produtos import _api

ARQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'links', 'retirados.json')
LOJA = 'https://www.lojabit.com/'
CAMPO = {'produto': 'descricao_completa', 'categoria': 'descricao'}


def ler(req, caminho):
    c, t = req('GET', caminho)
    if c != 200:
        raise RuntimeError('leitura de %s: %s' % (caminho, c))
    return json.loads(t)


def tem_estoque(req, pid):
    e = ler(req, '/produto_estoque/%s' % pid)
    return not e.get('gerenciado') or float(e.get('quantidade_disponivel') or 0) > 0 or int(e.get('situacao_sem_estoque', -1)) >= 0


def a_venda(req, slug, pid):
    p = ler(req, '/produto/%s' % pid)
    if not p.get('ativo') or p.get('removido') or p.get('bloqueado'):
        return False
    if (p.get('url') or '').rstrip('/').split('/')[-1] != slug:      # voltou com outro endereço: o link antigo não serve
        print('aviso: %s voltou com outro endereço (%s)' % (p.get('nome'), p.get('url')))
        return False
    filhos = [str(f).rstrip('/').split('/')[-1] for f in (p.get('filhos') or [])]
    if filhos:
        if not any(ler(req, '/produto/%s' % f).get('ativo') and tem_estoque(req, f) for f in filhos):
            return False
    elif not tem_estoque(req, pid):
        return False
    r = subprocess.run(['curl', '-sS', '-m', '40', '-A', 'Mozilla/5.0 (LOJABIT vigia; +https://www.lojabit.com)', '-o', '/dev/null',
                        '-w', '%{http_code}', LOJA + slug], capture_output=True, text=True).stdout
    return r == '200'


def devolve(texto, trecho):
    """Texto com o trecho de volta, ou None se o trecho mudou e não dá para trocar com segurança."""
    if texto.count(trecho['sem']) != trecho.get('vezes', 1):
        return None
    return texto.replace(trecho['sem'], trecho['com'])


def main():
    gravar = '--gravar' in sys.argv
    base = json.load(open(ARQ, encoding='utf-8'))
    req = _api()
    abertos = [t for t in base['trechos'] if not t.get('voltou') and not t.get('desistiu')]
    volta = {s for s in sorted({s for t in abertos for s in t['esperando']}) if a_venda(req, s, base['perfumes'][s]['id'])}
    print('perfumes de volta: ' + (', '.join(base['perfumes'][s]['nome'] for s in sorted(volta)) or 'nenhum'))
    lugares, feitos, avisos = {}, 0, []
    for t in abertos:
        if set(t['esperando']) <= volta:
            lugares.setdefault(t['onde'], []).append(t)
    for onde, ts in lugares.items():
        campo = CAMPO[onde.split('/')[0]]
        antigo = ler(req, '/' + onde).get(campo) or ''
        novo, ok = antigo, []
        for t in ts:
            n = devolve(novo, t)
            if n is None:
                avisos.append('%s (%s): o trecho mudou, confira à mão' % (t['nome'], onde))
            else:
                novo = n; ok.append(t)
        if not ok:
            continue
        print(('volta: ' if gravar else 'voltaria: ') + ts[0]['nome'])
        if gravar:
            c, _ = req('PUT', '/' + onde, {campo: novo})
            if c != 200 or (ler(req, '/' + onde).get(campo) or '') != novo:
                avisos.append('%s (%s): a gravação não conferiu (%s)' % (ts[0]['nome'], onde, c)); continue
            for t in ok:
                t['voltou'] = datetime.date.today().isoformat()
            json.dump(base, open(ARQ, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        feitos += len(ok)
    print('%d trecho(s) %s; %d esperando' % (feitos, 'devolvidos' if gravar else 'prontos para voltar', len(abertos) - feitos))
    for a in avisos:
        print('AVISO: ' + a)


if __name__ == '__main__':
    main()
