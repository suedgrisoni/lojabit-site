#!/usr/bin/env python3
"""Coleta da ScentRev para a base de conhecimento PRIVADA do concierge (planilha no Drive da conta suedgrisoni).

DESDE 06/12/2026 A TAREFA SEMANAL NÃO PRECISA MAIS DESTE ARQUIVO: o robô do Apps Script publica a fila na aba
"falta_scentrev" da planilha, o coletor (concierge_scentrev.js) casa, converte e mostra as linhas na página, e a tarefa só grava
essas linhas na aba "entrada" (o robô junta na base na manhã seguinte). Este arquivo fica para coletas feitas no computador.

A ScentRev traz o que o site não tem: os perfumes famosos que cada perfume "lembra" (com a % de quem concorda) e os prós e
contras citados por quem usa. Ela só funciona no Chrome do Nevander (Playground logado), então a coleta é feita em 3 passos,
com o coletor ferramentas/concierge_scentrev.js colado na aba do Playground:

  1) python3 ferramentas/concierge_scentrev.py fila VALORES.json fila.json [--max 60]
       VALORES.json = resultado do get_values da planilha de conhecimento (aba 1, A1:B3000).
       Gera a fila [[id, consulta], ...] dos perfumes À VENDA (concierge/base.json) que ainda não têm "lembra"
       e não foram tentados na ScentRev nos últimos 60 dias. Na aba: LB.limpar(); LB.buscar(<fila>).
  2) python3 ferramentas/concierge_scentrev.py casar busca.json escolhas.json
       busca.json = LB.exportar('LB_busca'). Escolhe sozinho quando o nome e a marca batem exatamente; o resto sai como
       "?" com os candidatos, para decidir com as regras de flanker (Intense, Elixir, Extrait, Noir... são outros perfumes;
       na dúvida, null). Depois: LB.perfis([[id, slug], ...]) com os escolhidos.
  3) python3 ferramentas/concierge_scentrev.py linhas perfis.json escolhas.json VALORES.json linhas.json
       perfis.json = LB.exportar('LB_perfis'). Gera {"atualizar": [{linha, id, json}], "novas": [[id, json]]} já juntando com
       o que a linha tinha (nada é apagado). Quem não foi achado ganha "sr_tentado" com a data (tenta de novo em 60 dias).
"""
import datetime, json, os, re, sys, unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
from concierge_conhecimento import campos_scentrev  # noqa: E402

CONC = r'\b(eau de parfum intense|eau de parfum|eau de toilette intense|eau de toilette|eau de cologne|extrait de parfum|extrait|parfum|edp|edt)\b'
GEN = r'\b(for women and men|for women|for men|pour homme|pour femme)\b'


def sa(s):
    return unicodedata.normalize('NFKD', str(s or '')).encode('ascii', 'ignore').decode()


def norm(s):
    return re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9]+', ' ', sa(s).lower().replace('&', ' and '))).strip()


def nucleo(nome, marca=''):
    t = re.sub(GEN, ' ', re.sub(CONC, ' ', norm(nome)))
    for w in norm(marca).split():
        if len(w) > 2:
            t = re.sub(r'\b' + re.escape(w) + r'\b', ' ', t)
    return re.sub(r'\s+', ' ', t).strip()


def le_valores(arq):
    d = json.load(open(arq, encoding='utf-8'))
    vals = d.get('values', d) if isinstance(d, dict) else d
    linhas = {}
    for n, v in enumerate(vals, start=1):
        if n == 1 or not v:
            continue
        pid = re.sub(r'\D', '', str(v[0]))
        if not pid:
            continue
        try:
            js = json.loads(v[1]) if len(v) > 1 and v[1] else {}
        except Exception:
            js = {}
        linhas[pid] = (n, js)
    return linhas


def base():
    return json.load(open(os.path.join(RAIZ, 'concierge', 'base.json'), encoding='utf-8'))


def consulta(p):
    nome = re.sub(r'\b(Eau de Parfum|Eau de Toilette|Eau de Cologne|Extrait de Parfum|Parfum|EDP|EDT)\b', '', p['n'], flags=re.I)
    q = sa(re.sub(r'\s+', ' ', re.sub(r'\(.*?\)', '', nome)).strip()).replace('Nº', 'No ').replace('N°', 'No ')
    q = re.sub(r'\s+', ' ', q).strip()
    if len(q) < 7 or len(q.split()) == 1:        # nome curto ou de uma palavra: busca com a marca junto
        q = sa(p['m']) + ' ' + q
    return q


def cmd_fila(valores, saida, maximo=60):
    linhas = le_valores(valores)
    hoje = datetime.date.today()
    fila = []
    for p in base()['itens']:
        js = (linhas.get(p['i']) or (0, {}))[1]
        if js.get('lembra'):
            continue
        t = js.get('sr_tentado')
        if t:
            try:
                if (hoje - datetime.date.fromisoformat(t)).days < 60:
                    continue
            except Exception:
                pass
        fila.append([p['i'], consulta(p)])
    fila = fila[:maximo]
    json.dump(fila, open(saida, 'w', encoding='utf-8'), ensure_ascii=False)
    print('fila: %d perfumes' % len(fila))


def cmd_casar(busca_arq, saida):
    por = {p['i']: p for p in base()['itens']}
    busca = json.load(open(busca_arq, encoding='utf-8'))
    esc, duv = {}, []
    for pid, r in busca.items():
        p = por.get(pid)
        if not p:
            continue
        alvo = nucleo(p['n'], p['m'])
        bate = []
        for c in r.get('c') or []:
            slug, nome, marca_slug = c[0], c[1], c[2] or ''
            marca_ok = bool((set(norm(p['m']).split()) - {'parfums', 'perfumes', 'paris', 'de', 'la', 'le'}) & set(norm(marca_slug).split())) or \
                (p['m'] == 'Paco Rabanne' and 'rabanne' in marca_slug) or (p['m'].startswith('Lattafa') and 'lattafa' in marca_slug)
            if marca_ok and nucleo(nome, marca_slug.replace('-', ' ')) == alvo:
                bate.append(slug)
        if len(bate) == 1:
            esc[pid] = bate[0]
        else:
            esc[pid] = '?'
            duv.append((pid, '%s %s' % (p['m'], p['n']), p.get('c'), p['g'], r.get('c') or []))
    json.dump(esc, open(saida, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print('escolhidos sozinhos: %d · para decidir: %d' % (sum(1 for v in esc.values() if v != '?'), len(duv)))
    for pid, nome, conc, g, cs in duv:
        print('\n## %s  %s [%s, %s]' % (pid, nome, conc or '?', g))
        for c in cs[:10]:
            print('   %s | %s | %s | %s | %s' % (c[0], c[1], c[2], c[3], c[4]))


def cmd_linhas(perfis_arq, escolhas_arq, valores, saida):
    perfis = json.load(open(perfis_arq, encoding='utf-8'))
    esc = json.load(open(escolhas_arq, encoding='utf-8'))
    linhas = le_valores(valores)
    hoje = datetime.date.today().isoformat()
    atualizar, novas, ok, sem = [], [], 0, 0
    for pid, slug in esc.items():
        n, js = linhas.get(pid, (0, {}))
        js = dict(js)
        pf = (perfis.get(pid) or {}).get('perfil') if slug and slug != '?' else None
        if pf and isinstance(pf, dict) and not pf.get('error'):
            novo = campos_scentrev(pf)
            for k, v in novo.items():
                if v and (k in ('lembra', 'pros', 'contras', 'avaliacao') or k not in js):
                    js[k] = v
            js.pop('sr_tentado', None)
            js['fonte_scentrev'] = '%s · %s' % (slug, hoje)
            ok += 1
        else:
            js['sr_tentado'] = hoje
            sem += 1
        txt = json.dumps(js, ensure_ascii=False, separators=(',', ':'))
        if n:
            atualizar.append({'linha': n, 'id': pid, 'json': txt})
        else:
            novas.append([pid, txt])
    json.dump({'atualizar': atualizar, 'novas': novas}, open(saida, 'w', encoding='utf-8'), ensure_ascii=False)
    print('com dados da ScentRev: %d · sem (tenta de novo em 60 dias): %d · linhas a atualizar: %d · linhas novas: %d' % (ok, sem, len(atualizar), len(novas)))


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == 'fila':
        mx = int(a[a.index('--max') + 1]) if '--max' in a else 60
        cmd_fila(a[1], a[2], mx)
    elif a[0] == 'casar':
        cmd_casar(a[1], a[2])
    elif a[0] == 'linhas':
        cmd_linhas(a[1], a[2], a[3], a[4])
    else:
        sys.exit(__doc__)
