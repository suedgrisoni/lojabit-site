#!/usr/bin/env python3
"""Monta v2/v2.css e v2/v2.js (concierge, kits e melhorias do site; no ar para todos desde 06/12/2026) a partir de v2.src.css e v2.src.js.

Fonte limpa, saída blindada:
- "@@" no começo de um seletor vira  html.lbv2:not(#z)  — a classe lbv2 só existe no aparelho que ligou o teste
  (?lbv2=1), e o :not(#z) dá ao seletor o peso de um ID, para vencer as regras do site atual sem depender da ordem.
- toda declaração ganha !important sozinha (menos dentro de @keyframes e variáveis --x).
Uso: python3 v2/build.py   (precisa de Node com terser para compactar o JS; sem ele o JS sai inteiro)
"""
import re, os, subprocess, sys, hashlib
AQUI = os.path.dirname(os.path.abspath(__file__))
PREF = 'html.lbv2:not(#z)'


def css(txt):
    txt = re.sub(r'/\*[\s\S]*?\*/', '', txt)
    out, i, n, pilha = [], 0, len(txt), []          # pilha: 'kf' dentro de @keyframes, 'at' outro @, 'r' regra
    buf = ''
    while i < n:
        ch = txt[i]
        if ch == '{':
            sel = buf.strip(); buf = ''
            if sel.startswith('@') and not sel.startswith('@@'):
                pilha.append('kf' if 'keyframes' in sel else 'at')
                out.append(re.sub(r'\s+', ' ', sel) + '{')
            elif 'kf' in pilha:
                pilha.append('kfr'); out.append(re.sub(r'\s+', ' ', sel) + '{')
            else:
                pilha.append('r')
                sel = ','.join(re.sub(r'\s+', ' ', s.strip()) for s in sel.split(','))
                out.append(sel.replace('@@', PREF) + '{')
        elif ch == '}':
            tipo = pilha.pop() if pilha else ''
            corpo = buf.strip(); buf = ''
            if tipo in ('r', 'kfr'):
                decl = []
                for d in re.split(r';(?![^(]*\))', corpo):
                    d = d.strip()
                    if not d: continue
                    p, _, v = d.partition(':')
                    p, v = p.strip(), re.sub(r'\s+', ' ', v.strip())
                    if tipo == 'r' and not p.startswith('--') and '!important' not in v: v += '!important'
                    decl.append(p + ':' + v)
                out.append(';'.join(decl))
            out.append('}')
        else:
            buf += ch
        i += 1
    return ''.join(out)


def js(txt):
    try:
        r = subprocess.run(['terser', '--compress', '--mangle'], input=txt, capture_output=True, text=True, timeout=120)
        if r.returncode == 0 and r.stdout.strip(): return r.stdout.strip(), True
        print('terser não rodou:', r.stderr[:200])
    except Exception as e:
        print('terser não rodou:', e)
    return txt, False


def main():
    c = css(open(os.path.join(AQUI, 'v2.src.css'), encoding='utf-8').read())
    c = '/* LOJABIT - versão "Vitrine" (teste: ?lbv2=1). Fonte: github.com/suedgrisoni/lojabit-site v2/v2.src.css */\n' + c + '\n'
    open(os.path.join(AQUI, 'v2.css'), 'w', encoding='utf-8').write(c)
    j, m = js(open(os.path.join(AQUI, 'v2.src.js'), encoding='utf-8').read())
    j = '/* LOJABIT - versão "Vitrine" (teste: ?lbv2=1). Fonte: v2/v2.src.js */\n' + j.rstrip().rstrip(';') + ';\n'
    open(os.path.join(AQUI, 'v2.js'), 'w', encoding='utf-8').write(j)
    r = subprocess.run(['node', '--check', os.path.join(AQUI, 'v2.js')], capture_output=True, text=True)
    if r.returncode != 0: sys.exit('ERRO de sintaxe em v2.js: ' + r.stderr[:300])
    # concierge: arquivo à parte, carregado só quando o cliente abre (v2.js chama)
    k, mk = js(open(os.path.join(AQUI, 'concierge.src.js'), encoding='utf-8').read())
    k = '/* LOJABIT - concierge (teste: ?lbv2=1). Fonte: v2/concierge.src.js */\n' + k.rstrip().rstrip(';') + ';\n'
    open(os.path.join(AQUI, 'concierge.js'), 'w', encoding='utf-8').write(k)
    r = subprocess.run(['node', '--check', os.path.join(AQUI, 'concierge.js')], capture_output=True, text=True)
    if r.returncode != 0: sys.exit('ERRO de sintaxe em concierge.js: ' + r.stderr[:300])
    print(f'concierge.js {len(k.encode())/1024:.1f} KB{" (minificado)" if mk else ""}')
    print(f'v2.css {len(c.encode())/1024:.1f} KB · v2.js {len(j.encode())/1024:.1f} KB{" (minificado)" if m else ""} · chaves abertas/fechadas {c.count("{")}/{c.count("}")}')


if __name__ == '__main__':
    main()
