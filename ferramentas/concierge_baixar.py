#!/usr/bin/env python3
"""Baixa da API da Loja Integrada o que o concierge precisa: produtos ativos (com descrição e categorias), categorias e marcas.

Guarda em RAW_DIR (fora do repositório). O token da API é lido de um arquivo (padrão ~/.lb/li_token; ou a variável
LI_TOKEN_FILE) e nunca é impresso nem gravado. Depois rode:  python3 ferramentas/concierge.py RAW_DIR

Uso:  python3 ferramentas/concierge_baixar.py RAW_DIR
"""
import json, os, subprocess, sys, time

BASE = 'https://api.awsli.com.br/v1'
_ult = [0.0]


def _token():
    arq = os.environ.get('LI_TOKEN_FILE') or os.path.expanduser('~/.lb/li_token')
    try:
        return open(arq, encoding='utf-8').read().strip()
    except OSError:
        sys.exit('não achei o arquivo do token da Loja Integrada (%s)' % arq)


def req(caminho):
    espera = 0.9 - (time.time() - _ult[0])
    if espera > 0:
        time.sleep(espera)
    _ult[0] = time.time()
    cmd = ['curl', '-sS', '-m', '60', '-w', '\n%{http_code}', '-H', 'Authorization: Basic ' + _token(), '-H', 'Content-Type: application/json', BASE + caminho]
    for t in range(4):
        r = subprocess.run(cmd, capture_output=True, text=True)
        txt, _, code = r.stdout.rpartition('\n')
        if code == '429':
            time.sleep(20 * (t + 1)); continue
        try:
            return int(code or 0), json.loads(txt) if txt.strip() else None
        except Exception:
            return int(code or 0), None
    return 429, None


def tudo(caminho, extra=''):
    out, off, lim = [], 0, 100
    while True:
        c, d = req(f'{caminho}?limit={lim}&offset={off}{extra}')
        if c != 200 or not isinstance(d, dict):
            time.sleep(10)
            c, d = req(f'{caminho}?limit={lim}&offset={off}{extra}')
            if c != 200 or not isinstance(d, dict):
                sys.exit(f'API falhou em {caminho} (offset {off}): {c} — nada foi gravado')
        obs = d.get('objects') or []
        out += obs; off += lim
        if not obs or off >= ((d.get('meta') or {}).get('total_count') or 0):
            return out


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    raw = sys.argv[1]
    os.makedirs(raw, exist_ok=True)
    dados = {'categorias': tudo('/categoria'), 'marcas': tudo('/marca'), 'produtos': tudo('/produto', '&ativo=true')}
    if len(dados['produtos']) < 1000:
        sys.exit('a API devolveu só %d produtos — parece incompleto; nada foi gravado' % len(dados['produtos']))
    for k, v in dados.items():
        json.dump(v, open(os.path.join(raw, k + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        print(k, len(v))


if __name__ == '__main__':
    main()
