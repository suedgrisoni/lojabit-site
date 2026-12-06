#!/usr/bin/env python3
"""Kits prontos do concierge: combos automáticos de decants e de frascos (06/12/2026).

Pedidos do Nevander: "combo doce, combo cítrico, combo amadeirado, um pouco de tudo, ela de noite, ele de noite, ela de dia,
ele de dia ... feito de forma automática pelo site e, conforme forem acabando os frascos, sendo substituídos por outros, pra
não ter dor de cabeça" e, no mesmo dia, "diversos kits temáticos, vários mesmo, com os mais vendidos, os mais exóticos, uma
de cada família e vários outros ... o importante é que tudo seja atualizado de forma automática".

Como funciona:
- Lê concierge/base.json (só o que está à venda, com os tamanhos em estoque; refeito 5x ao dia pelo concierge.py), a ordem
  "mais vendidos" da própria loja (/encontre-seu-perfume?sort=mais_vendidos, 1ª página) e carrossel/paginas.json (as páginas
  "Perfumes parecidos com X": dão os clássicos importados e os árabes que lembram grifes).
- Cada tema monta, para ela, para ele e "tanto faz" (ou só um gênero, quando o tema já diz), um kit de decants (3 ou 6:
  os 5% ou os 10% da loja entram sozinhos) e, quando faz sentido, um kit de 2 frascos lacrados do mesmo mundo (árabes, ou
  importados se não houver árabes que sirvam), com reservas (alt) para o site trocar na hora se algo esgotar.
- ESTÁVEL: o que já estava no kit continua enquanto tiver estoque e combinar com o tema; só entra outro no lugar do que
  esgotou (os temas "mais vendidos" e "chegaram agora" seguem a loja e mudam quando ela muda).
- Variedade: marcas diferentes no mesmo kit, perfumes que não sejam quase iguais entre si, no máximo 2 do mesmo mundo
  (árabe, importado, nicho) a cada 3 decants, e o mesmo perfume aparece em poucos kits.
- Grava concierge/kits.json (ids de produto públicos, o tema e "lembra o X" das páginas de parecidos; nada de custo ou estoque).

Uso: python3 ferramentas/concierge_kits.py       (o concierge.py atualizar chama sozinho no fim)
"""
import json, math, os, re, subprocess, time

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = os.path.join(RAIZ, 'concierge')
LOJA = 'https://www.lojabit.com'

DOCE = {'doce': 1, 'gourmand': 1, 'baunilha': .95, 'caramelo': .95, 'chocolate': .9, 'mel': .85, 'cacau': .85, 'amêndoa': .8, 'lactônico': .75, 'coco': .75, 'café': .6}
CITRICO = {'cítrico': 1, 'fresco': .85, 'aquático': .8, 'marinho': .75, 'ozônico': .7, 'verde': .7, 'especiado fresco': .5, 'herbal': .5}
MADEIRA = {'amadeirado': 1, 'oud': .95, 'patchouli': .85, 'couro': .8, 'terroso': .8, 'esfumaçado': .8, 'tabaco': .8, 'musgo': .75, 'conífera': .7, 'balsâmico': .6}
FLORAL = {'floral': 1, 'floral branco': 1, 'rosa': .95, 'tuberosa': .95, 'floral amarelo': .9}
QUENTE = {'especiado quente': 1, 'balsâmico': .9, 'canela': .9, 'baunilha': .8, 'tabaco': .8, 'âmbar': 1}
AROMATICO = {'aromático': 1, 'lavanda': .95, 'herbal': .85, 'especiado fresco': .8, 'verde': .7}
EXOTICOS_FORTES = {'oud', 'couro', 'tabaco', 'esfumaçado', 'animálico', 'metálico', 'salgado', 'Coca-Cola', 'cannabis', 'rum', 'cânfora',
                   'terroso', 'mineral', 'champanhe', 'alcoólico', 'cera de abelha', 'castanhas', 'anis'}
EXOTICOS = {'oud', 'couro', 'tabaco', 'esfumaçado', 'animálico', 'metálico', 'salgado', 'Coca-Cola', 'cannabis', 'rum', 'cânfora',
            'terroso', 'mineral', 'champanhe', 'alcoólico', 'cera de abelha', 'castanhas', 'anis', 'chá', 'café', 'conífera', 'tuberosa'}


def T(k, nome, pesos=None, minimo=0, g=None, ocs=None, filtro=None, bonus=None, n_dec=3, fr=True, fixo=True, partes=None, um_mundo=False):
    """g: 'F'/'M' quando o tema já diz o gênero; None = para ela, para ele e "tanto faz". fixo=False: segue a loja (não gruda).
    um_mundo: o tema já é de um mundo só (árabes, nicho, importados): sem o limite de 2 do mesmo mundo."""
    return dict(k=k, nome=nome, pesos=pesos, minimo=minimo, g=g, ocs=ocs, filtro=filtro, bonus=bonus, n_dec=n_dec, fr=fr, fixo=fixo, partes=partes, um_mundo=um_mundo)


TEMAS = [
    # por estilo
    T('doce', 'Combo doce', DOCE, 60),
    T('citrico', 'Combo cítrico', CITRICO, 60, filtro=lambda x: x['ac'].get('cítrico', 0) >= 45 or max(x['ac'].get(a, 0) for a in CITRICO) >= 75,
      bonus=lambda x: -max(0, x['ac'].get('doce', 0) - 60) * .6),
    T('amadeirado', 'Combo amadeirado', MADEIRA, 60, filtro=lambda x: x['ac'].get('amadeirado', 0) >= 55 or max(x['ac'].get(a, 0) for a in MADEIRA) >= 75),
    T('baunilha', 'Baunilha', {'baunilha': 1}, 70),
    T('oud', 'Oud', {'oud': 1}, 60),
    T('floral', 'Florais', FLORAL, 65),
    T('banho', 'Banho tomado', {'sabonete': 1, 'almiscarado': .8, 'aldeídico': .9, 'fresco': .85, 'lavanda': .75, 'chá': .8, 'cítrico': .65, 'atalcado': .85}, 60,
      filtro=lambda x: x['ac'].get('doce', 0) < 45 and x['ac'].get('oud', 0) < 40 and (x['ac'].get('sabonete', 0) >= 35 or x['ac'].get('aldeídico', 0) >= 45
                       or x['ac'].get('atalcado', 0) >= 55 or x['ac'].get('chá', 0) >= 50 or x['ac'].get('lavanda', 0) >= 60
                       or (x['ac'].get('fresco', 0) >= 60 and x['ac'].get('cítrico', 0) >= 40))),
    T('tudo', 'Um pouco de tudo', partes=[('citrico', CITRICO), ('doce', DOCE), ('amadeirado', MADEIRA)]),
    T('familias', 'Uma de cada família', partes=[('citrico', CITRICO), ('floral', FLORAL), ('doce', DOCE), ('amadeirado', MADEIRA), ('quente', QUENTE), ('aromatico', AROMATICO)], n_dec=6, fr=False),
    # por momento
    T('ela_noite', 'Ela de noite', {'doce': 1, 'baunilha': 1, 'floral branco': .9, 'tuberosa': .9, 'rosa': .85, 'especiado quente': .8, 'frutado': .7, 'oud': .7, 'gourmand': .9, 'floral': .7}, 50, 'F', [2, 3]),
    T('ele_noite', 'Ele de noite', {'amadeirado': .9, 'especiado quente': 1, 'couro': .9, 'tabaco': .95, 'doce': .85, 'baunilha': .85, 'oud': .9, 'lavanda': .6, 'balsâmico': .7}, 50, 'M', [2, 3]),
    T('ela_dia', 'Ela de dia', {'floral': 1, 'frutado': .9, 'cítrico': .85, 'fresco': .8, 'almiscarado': .75, 'floral branco': .85, 'rosa': .8, 'verde': .7, 'aquático': .6}, 50, 'F', [0, 1],
      filtro=lambda x: not (2 in x['p']['o'] and 0 not in x['p']['o'] and 1 not in x['p']['o'])),
    T('ele_dia', 'Ele de dia', {'cítrico': 1, 'fresco': 1, 'aromático': .9, 'aquático': .9, 'lavanda': .75, 'verde': .7, 'especiado fresco': .8, 'marinho': .8, 'amadeirado': .45}, 50, 'M', [0, 1],
      filtro=lambda x: x['ac'].get('doce', 0) < 70),
    T('trabalho', 'Para o trabalho', {'fresco': 1, 'cítrico': 1, 'aromático': .9, 'almiscarado': .9, 'floral': .8, 'lavanda': .8, 'chá': .85, 'verde': .8, 'amadeirado': .6, 'sabonete': .9}, 50, ocs=[0, 1],
      filtro=lambda x: (x['p'].get('j') or 3) <= 3 and x['ac'].get('doce', 0) < 70 and x['ac'].get('oud', 0) < 60),
    T('encontros', 'Para encontros', {'doce': 1, 'baunilha': 1, 'especiado quente': .95, 'gourmand': .9, 'tabaco': .85, 'couro': .8, 'oud': .8, 'floral branco': .8, 'âmbar': .9}, 55, ocs=[2, 3],
      bonus=lambda x: 5 if (x['p'].get('j') or 0) >= 4 else 0),
    T('verao', 'Verão', {'cítrico': 1, 'aquático': 1, 'marinho': 1, 'fresco': 1, 'ozônico': .9, 'verde': .85, 'tropical': .85, 'coco': .7, 'frutado': .6}, 55, ocs=[4],
      filtro=lambda x: x['ac'].get('doce', 0) < 70),
    T('frio', 'Noites de frio', {'baunilha': 1, 'especiado quente': 1, 'oud': .95, 'tabaco': .95, 'couro': .9, 'doce': .85, 'gourmand': .9, 'balsâmico': .85, 'canela': .9, 'âmbar': 1}, 55, ocs=[5]),
    # por perfil
    T('vendidos', 'Os mais vendidos', n_dec=6, fixo=False),
    T('exoticos', 'Os mais exóticos'),
    T('longa', 'Duram o dia todo', filtro=lambda x: (x['p'].get('x') or 0) >= 5 or ((x['p'].get('x') or 0) >= 4 and (x['p'].get('j') or 0) >= 4),
      bonus=lambda x: (x['p'].get('x') or 0) * 6 + (x['p'].get('j') or 0) * 3),
    T('arabes_grifes', 'Árabes que lembram grifes', um_mundo=True),
    T('nicho', 'Nicho para começar', fr=False, um_mundo=True),
    T('classicos', 'Clássicos importados', um_mundo=True),
    T('novos', 'Chegaram agora', fixo=False),
    T('casal', 'Kit casal', g='C', n_dec=6),
]
GEN_LIVRE = ['F', 'M', 'U']
CAP_DEC5 = 79.9                       # decant de 5 ml acima disso fica de fora (o kit precisa ser um bom começo)
CAP_FR = {'A': 450.0, 'I': 800.0}     # teto por frasco nos kits de frascos
N_FR, N_ALT = 2, 4


def cos(a, b):
    num = sum(v * b.get(k, 0) for k, v in a.items())
    da = math.sqrt(sum(v * v for v in a.values())); db = math.sqrt(sum(v * v for v in b.values()))
    return num / (da * db) if da and db else 0


def mais_vendidos():
    """Ordem "mais vendidos" da própria loja (1ª página da listagem). Sem resposta: lista vazia (o tema fica de fora)."""
    try:
        r = subprocess.run(['curl', '-sS', '-L', '-m', '40', '-A', 'Mozilla/5.0 (LOJABIT concierge)', LOJA + '/encontre-seu-perfume?sort=mais_vendidos'], capture_output=True, text=True)
        import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import carrossel as CR                # o mesmo leitor de cartões da listagem que os carrosséis usam
        ids = [pid for _, pid, _ in CR.ITEM.findall(r.stdout)]
        out = []
        for i in ids:
            if i not in out: out.append(i)
        return out[:40]
    except Exception:
        return []


def main():
    b = json.load(open(os.path.join(SAIDA, 'base.json'), encoding='utf-8'))
    AC = b['ac']
    try:
        paginas = json.load(open(os.path.join(RAIZ, 'carrossel', 'paginas.json'), encoding='utf-8'))
    except Exception:
        paginas = []
    originais, lembra, famosos = set(), {}, set()
    for pg in paginas:
        orig = [str(x) for x in (pg.get('original') or [])]
        originais.update(orig); famosos.update(orig)
        for x in (pg.get('produtos') or []):
            x = str(x)
            if x not in orig:
                lembra.setdefault(x, pg.get('ref', ''))
        famosos.update(str(x) for x in (pg.get('produtos') or [])[:6])
    P = {}
    for p in b['itens']:
        acs = {AC[i]: f for i, f in p.get('a', [])}
        dec5 = [s for s in p['s'] if s[2] and s[0] == 5]
        frs = [s for s in p['s'] if not s[2]]
        P[p['i']] = {'p': p, 'ac': acs, 'dec5': dec5[0] if dec5 else None, 'fr': min(frs, key=lambda s: s[1]) if frs else None}
    # páginas cujo famoso é árabe (Yara, Khamrah, Asad...): "lembra" vale, mas não conta como grife
    ref_arabe = {pg.get('ref') for pg in paginas if pg.get('original') and all(P.get(str(o), {}).get('p', {}).get('t') == 'A' for o in pg['original'] if str(o) in P)
                 and any(str(o) in P for o in pg['original'])}
    rank = [i for i in mais_vendidos() if i in P]
    if len(rank) < 10:                       # a loja não respondeu: mantém o tema com a lista da rodada anterior
        try:
            rank = [i for i in json.load(open(os.path.join(SAIDA, 'kits.json'), encoding='utf-8')).get('vendidos', []) if i in P]
        except Exception:
            rank = []
    pos_rank = {i: n for n, i in enumerate(rank)}
    novos = sorted(P, key=lambda i: -int(i))[:60]
    pos_novo = {i: n for n, i in enumerate(novos)}
    # quão raro é cada acorde forte no catálogo (para "os mais exóticos")
    freq = {}
    for x in P.values():
        for a, f in x['ac'].items():
            if f >= 50: freq[a] = freq.get(a, 0) + 1
    N = max(1, len(P))

    def exotico(x):
        s = 0
        for a, f in x['ac'].items():
            if f < 40: continue
            rar = 1 - freq.get(a, 0) / N
            s += (f / 100) * rar * rar * 30 + (12 * f / 100 if a in EXOTICOS else 0)
        return s + {'N': 12, 'A': 4, 'I': -8}.get(x['p']['t'], 0)     # o exótico mora mais no nicho e nos árabes

    def estilo(x, pesos):
        return max([x['ac'].get(k, 0) * w for k, w in pesos.items()] or [0])

    def qualidade(x):
        p = x['p']
        return (p.get('x') or 0) * 3 + min(p.get('j') or 0, 4) * 1.5 + (6 if p['i'] in famosos else 0) + (4 if len(x['ac']) >= 4 else 0)

    def nota(x, tema, g, fmt, pesos=None):
        """None = não serve para o tema."""
        p, k = x['p'], tema['k']
        gq = tema['g'] if tema['g'] in ('F', 'M') else g
        if gq == 'F' and p['g'] == 'M': return None
        if gq == 'M' and p['g'] == 'F': return None
        if tema['ocs'] and not any(o in p['o'] for o in tema['ocs']): return None
        if tema['filtro'] and not tema['filtro'](x): return None
        pesos = pesos or tema['pesos']
        s = qualidade(x)
        if pesos:
            e = estilo(x, pesos)
            if e < (tema['minimo'] or 50): return None
            s += e * .8
        if k == 'vendidos':
            if p['i'] not in pos_rank: return None
            s = 150 - pos_rank[p['i']] * 3 + qualidade(x) * .2
        elif k == 'novos':
            if p['i'] not in pos_novo: return None
            s = 150 - pos_novo[p['i']] * 2
        elif k == 'exoticos':                # precisa de um acorde fora do comum forte (couro, tabaco, defumado, oud, salgado, rum...)
            if not any(x['ac'].get(a, 0) >= 55 for a in EXOTICOS_FORTES) or exotico(x) < 18: return None
            s += exotico(x)
        elif k == 'arabes_grifes':
            if p['t'] != 'A' or p['i'] not in lembra or lembra[p['i']] in ref_arabe: return None
            s += 20
        elif k == 'nicho':
            if p['t'] != 'N': return None
            s += 10
        elif k == 'classicos':
            if p['t'] != 'I' or p['i'] not in originais: return None
            s += 20
        if tema['bonus']: s += tema['bonus'](x)
        if gq in ('F', 'M'): s += 12 if p['g'] == gq else 0     # "para ela" e "para ele": o do gênero vem antes do unissex
        else: s += 5 if p['g'] == 'U' else 0
        if fmt == 'dec':
            if not x['dec5'] or x['dec5'][1] > CAP_DEC5: return None
            s -= max(0, x['dec5'][1] - 59.9) / (8 if k == 'nicho' else 4)
        else:
            f = x['fr']
            if not f or p['t'] not in CAP_FR or f[1] > CAP_FR[p['t']]: return None
            s += 3 if f[1] <= 300 else 0
        return s

    usos, UM_MUNDO = {}, [False]

    def cabe(i, lst, fmt, n):
        x = P[i]
        if UM_MUNDO[0] == 'arabes_grifes' and lembra.get(i) and any(lembra.get(j) == lembra.get(i) for j in lst): return False   # cada um lembra uma grife diferente
        if UM_MUNDO[0]: return not any(P[j]['p']['m'] == x['p']['m'] for j in lst) and not any(cos(P[j]['ac'], x['ac']) > .93 for j in lst)
        if any(P[j]['p']['m'] == x['p']['m'] for j in lst): return False
        if any(cos(P[j]['ac'], x['ac']) > .93 for j in lst): return False
        if fmt == 'dec' and sum(1 for j in lst if P[j]['p']['t'] == x['p']['t']) >= max(2, n * 2 // 3): return False
        return True

    def escolhe(c, antes, n, fmt, ja=None):
        """c: [(nota, id)]; antes: ids do kit na rodada anterior (ficam se ainda servem); ja: já escolhidos de outra parte."""
        ok = {i: s for s, i in c}
        base = list(ja or [])
        sel = []
        for i in antes:
            if i in ok and i not in base and i not in sel and len(sel) < n and cabe(i, base + sel, fmt, n + len(base)): sel.append(i)
        ordem = sorted(ok, key=lambda i: -(ok[i] - usos.get(i, 0) * 8))
        for i in ordem:
            if len(sel) >= n: break
            if i not in sel and i not in base and cabe(i, base + sel, fmt, n + len(base)): sel.append(i)
        alt = [i for i in ordem if i not in sel and i not in base and not any(P[j]['p']['m'] == P[i]['p']['m'] for j in sel + base)][:N_ALT]
        for i in sel: usos[i] = usos.get(i, 0) + 1
        return sel, alt

    def melhor_mundo(c, n):
        for mundo in ('A', 'I'):
            cm = [(s, i) for s, i in c if P[i]['p']['t'] == mundo]
            if len(cm) >= n: return cm
        return []

    try:
        velho = {(k['k'], k['g']): k for k in json.load(open(os.path.join(SAIDA, 'kits.json'), encoding='utf-8')).get('kits', [])}
    except Exception:
        velho = {}
    kits = []
    for tema in TEMAS:
        k = tema['k']
        gens = ['C'] if tema['g'] == 'C' else [tema['g']] if tema['g'] else GEN_LIVRE
        UM_MUNDO[0] = k if tema['um_mundo'] else False
        for g in gens:
            v = velho.get((k, g), {}) if tema['fixo'] else {}
            kit = {'k': k, 'g': g, 'n': tema['nome']}
            if tema['partes']:                  # um de cada estilo (frascos: o 1º e o 2º estilo, do mesmo mundo)
                for fmt, partes in (('dec', tema['partes']), ('fr', tema['partes'][:2] if tema['fr'] else [])):
                    sel, alt, vel = [], [], v.get(fmt, [])
                    for _, pesos in partes:
                        sub = dict(tema, pesos=pesos, minimo=60, k=k)
                        c = [(s, i) for i, x in P.items() for s in [nota(x, sub, g, fmt, pesos)] if s is not None and i not in sel]
                        if fmt == 'fr':
                            mundo = P[sel[0]]['p']['t'] if sel else None
                            c = [(s, i) for s, i in c if P[i]['p']['t'] == mundo] if mundo else ([(s, i) for s, i in c if P[i]['p']['t'] == 'A'] or c)
                        c.sort(reverse=True)
                        um, a1 = escolhe(c, vel, 1, fmt, sel)
                        sel += um; alt += [a for a in a1 if a not in alt][:1]
                    kit[fmt] = sel if partes and len(sel) == len(partes) else []
                    kit['alt_' + fmt] = alt
                kits.append(kit)
                continue
            if k == 'casal':                    # 3 para ela + 3 para ele (6 decants = 10%); 1 frasco de cada
                for fmt, n in (('dec', 3), ('fr', 1)):
                    sel, alt = [], []
                    for gg, pesos in (('F', DOCE | FLORAL), ('M', MADEIRA | QUENTE)):
                        sub = dict(tema, g=gg, pesos=None)
                        c = sorted(((s, i) for i, x in P.items() for s in [nota(x, sub, gg, fmt)] if s is not None and x['p']['g'] == gg and i not in sel), reverse=True)
                        if fmt == 'fr' and sel: c = [(s, i) for s, i in c if P[i]['p']['t'] == P[sel[0]]['p']['t']]
                        elif fmt == 'fr': c = [(s, i) for s, i in c if P[i]['p']['t'] == 'A'] or c
                        s1, a1 = escolhe(c, [i for i in v.get(fmt, []) if P.get(i) and P[i]['p']['g'] == gg], n, fmt, sel)
                        sel += s1; alt += a1[:2]
                    kit[fmt] = sel if len(sel) == 2 * n else []
                    kit['alt_' + fmt] = alt
                kits.append(kit)
                continue
            for fmt, n in (('dec', tema['n_dec']), ('fr', N_FR if tema['fr'] else 0)):
                if not n:
                    kit[fmt] = []; kit['alt_' + fmt] = []; continue
                c = sorted(((s, i) for i, x in P.items() for s in [nota(x, tema, g, fmt)] if s is not None), reverse=True)
                if fmt == 'fr':
                    c = melhor_mundo(c, n)
                    if not c: kit[fmt] = []; kit['alt_' + fmt] = []; continue
                sel, alt = escolhe(c, v.get(fmt, []), n, fmt)
                kit[fmt] = sel if len(sel) >= (n if fmt == 'fr' else min(n, 3)) else []
                kit['alt_' + fmt] = alt
            kits.append(kit)
    trocas = 0
    for kt in kits:
        vv = velho.get((kt['k'], kt['g']), {})
        for fmt in ('dec', 'fr'):
            trocas += len(set(vv.get(fmt, [])) - set(kt.get(fmt, []))) if vv else 0
    usados = {i for kt in kits for f in ('dec', 'fr', 'alt_dec', 'alt_fr') for i in kt.get(f, [])}
    # "mini": marca, nome e foto de quem está nos kits (sem preço: o preço o site confere na hora, ao abrir o kit).
    # Serve para a vitrine de kits da página inicial e para o aviso "este perfume está no kit" da página do perfume,
    # que não carregam a base inteira do concierge.
    POR = {str(p['i']): p for p in b['itens']}
    mini = {}
    for kt in kits:
        for f in ('dec', 'fr'):
            for i in kt.get(f, []):
                p = POR.get(i)
                if p and i not in mini:
                    mini[i] = [p.get('m', ''), p.get('n', ''), p.get('f', '')]
    out = {'v': 2, 'gerado': time.strftime('%Y-%m-%d %H:%M'), 'ts': int(time.time()), 'kits': kits, 'vendidos': rank,
           'lembra': {i: r for i, r in lembra.items() if i in usados and r}, 'mini': mini}
    tmp = os.path.join(SAIDA, 'kits.json.tmp')
    json.dump(out, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    os.replace(tmp, os.path.join(SAIDA, 'kits.json'))
    vazios = [kt['k'] + '/' + kt['g'] + '/' + f for kt in kits for f in ('dec', 'fr') if not kt.get(f) and not (f == 'fr' and not dict((t['k'], t) for t in TEMAS)[kt['k']]['fr'])]
    print('kits.json: %d kits em %d temas · mais vendidos lidos: %d · itens trocados desde a última rodada: %d%s' % (
        len(kits), len(TEMAS), len(rank), trocas, (' · sem itens: ' + ', '.join(vazios)) if vazios else ''))
    return out


if __name__ == '__main__':
    main()
