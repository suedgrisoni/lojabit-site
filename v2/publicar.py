#!/usr/bin/env python3
"""Publica a Vitrine (v2) e o concierge no MODO DE TESTE, sem mexer no painel da loja.

  python3 v2/publicar.py "o que mudou" ["linhas extras do commit, ex.: Co-Authored-By: ..."]
      monta v2.css, v2.js e concierge.js (v2/build.py), faz commit de v2/ e concierge/, aponta v2/v.json e dá push.
  python3 v2/publicar.py --dados "o que mudou" ["linhas extras"]
      só os DADOS do concierge (concierge/): não remonta nada. É o que a tarefa agendada usa depois de
      ferramentas/concierge.py atualizar.

Quem está com o teste ligado (?lbv2=1) recebe a versão nova em até ~5 min (o aparelho recarrega a página uma vez).
Os clientes não veem nada: tudo isto só carrega no aparelho que abriu www.lojabit.com/?lbv2=1 (?lbv2=0 desliga).
"""
import json, os, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
CAMINHOS = ['v2/v2.css', 'v2/v2.js', 'v2/concierge.js', 'concierge']


def git(*a, ok=True):
    r = subprocess.run(['git', *a], cwd=RAIZ, capture_output=True, text=True)
    if ok and r.returncode:
        sys.exit('git ' + ' '.join(a) + ': ' + (r.stderr or r.stdout)[:400])
    return r.stdout.strip() if ok else r


def main():
    args = [a for a in sys.argv[1:] if a != '--dados']
    dados = '--dados' in sys.argv
    if not args:
        sys.exit(__doc__)
    msg = ('Concierge: ' if dados else 'Vitrine (v2): ') + args[0]
    extra = ('\n\n' + args[1]) if len(args) > 1 else ''
    if not dados:
        r = subprocess.run([sys.executable, os.path.join(AQUI, 'build.py')], cwd=AQUI)
        if r.returncode:
            sys.exit('build da Vitrine falhou — nada foi publicado')
        git('add', 'v2')
    git('add', 'concierge')
    if git('diff', '--cached', '--name-only'):
        git('commit', '-q', '-m', msg + extra)
    arq = os.path.join(AQUI, 'v.json')
    for tentativa in range(3):
        git('fetch', '-q', 'origin', 'main')
        if git('rev-list', '--count', 'HEAD..origin/main') != '0':
            r = git('rebase', 'origin/main', ok=False)
            if r.returncode:
                git('rebase', '--abort', ok=False)
                sys.exit('o repositório andou e não deu para juntar sozinho (rebase) — nada foi enviado; rode de novo')
        sha = git('log', '-1', '--format=%H', '--', *CAMINHOS)
        atual = json.load(open(arq)).get('c') if os.path.exists(arq) else None
        # Se o commit que já está no v.json tem exatamente os mesmos arquivos de agora, não há o que apontar de novo.
        # (Em clone raso, "git log" pode devolver o commit mais antigo que veio, e o v.json mudaria à toa.)
        if atual and atual != sha:
            r = git('diff', '--quiet', atual, 'HEAD', '--', *CAMINHOS, ok=False)
            if r.returncode not in (0, 1):
                git('fetch', '-q', '--depth=1', 'origin', atual, ok=False)
                r = git('diff', '--quiet', atual, 'HEAD', '--', *CAMINHOS, ok=False)
            if r.returncode == 0:
                sha = atual
        if atual != sha:
            open(arq, 'w').write(json.dumps({'c': sha}) + '\n')
            git('add', 'v2/v.json'); git('commit', '-q', '-m', 'Vitrine (v2): versão' + extra)
        if git('push', '-q', 'origin', 'HEAD:main', ok=False).returncode == 0:
            print('Publicado (no ar para todos os clientes desde 06/12/2026). Commit dos arquivos:', sha)
            return
    sys.exit('o push foi recusado 3 vezes — nada garantido; confira o repositório')


if __name__ == '__main__':
    main()
