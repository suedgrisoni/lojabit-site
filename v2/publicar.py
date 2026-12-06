#!/usr/bin/env python3
"""Publica a Vitrine (v2) no MODO DE TESTE, sem mexer no painel da loja.

O que faz:  1) monta v2.css e v2.js (v2/build.py);  2) commit de v2/;  3) grava o commit em v2/v.json;
            4) commit de v2/v.json;  5) push.
Quem está com o teste ligado (?lbv2=1) recebe a versão nova em até ~5 min (o aparelho recarrega a página uma vez).
Os clientes não veem nada: a Vitrine só carrega no aparelho que abriu www.lojabit.com/?lbv2=1 (?lbv2=0 desliga).

Uso:  python3 v2/publicar.py "o que mudou"  ["linhas extras do commit, ex.: Co-Authored-By: ..."]
"""
import json, os, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)


def git(*a, ok=True):
    r = subprocess.run(['git', *a], cwd=RAIZ, capture_output=True, text=True)
    if ok and r.returncode: sys.exit('git ' + ' '.join(a) + ': ' + (r.stderr or r.stdout)[:400])
    return r.stdout.strip()


def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    msg = 'Vitrine (v2): ' + sys.argv[1]; extra = ('\n\n' + sys.argv[2]) if len(sys.argv) > 2 else ''
    r = subprocess.run([sys.executable, os.path.join(AQUI, 'build.py')], cwd=AQUI)
    if r.returncode: sys.exit('build da Vitrine falhou — nada foi publicado')
    git('add', 'v2', 'concierge')
    if git('status', '--porcelain', '--', 'v2'):
        git('commit', '-q', '-m', msg + extra)
    sha = git('log', '-1', '--format=%H', '--', 'v2/v2.css', 'v2/v2.js', 'v2/concierge.js', 'concierge')
    arq = os.path.join(AQUI, 'v.json')
    atual = json.load(open(arq)).get('c') if os.path.exists(arq) else None
    if atual != sha:
        open(arq, 'w').write(json.dumps({'c': sha}) + '\n')
        git('add', 'v2/v.json'); git('commit', '-q', '-m', 'Vitrine (v2): versão' + extra)
    git('push', 'origin', 'HEAD:main')
    print('Vitrine publicada no modo de teste. Commit dos arquivos:', sha)


if __name__ == '__main__':
    main()
