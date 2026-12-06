#!/usr/bin/env python3
"""Kits prontos do concierge: combos automáticos de decants e de frascos (06/12/2026).

Pedido do Nevander: "combo doce, combo cítrico, combo amadeirado, um pouco de tudo, ela de noite, ele de noite, ela de dia,
ele de dia ... feito de forma automática pelo site e, conforme forem acabando os frascos, sendo substituídos por outros,
pra não ter dor de cabeça".

Como funciona:
- Lê concierge/base.json (só tem o que está à venda, com os tamanhos em estoque; é refeito 5x ao dia pelo concierge.py).
- Para cada tema (e, nos temas sem gênero, para ela, para ele e "tanto faz") monta:
    dec: 3 perfumes em decant (5 ml ou 10 ml, a pessoa escolhe no site) — 3 decants já dão os 5% da loja;
    fr:  2 frascos lacrados que se completam (do mesmo mundo: árabes, ou importados se não houver árabes que sirvam);
  e guarda reservas (alt) para o site trocar na hora se um item esgotar entre uma rodada e outra.
- ESTÁVEL: o que já estava no kit continua enquanto tiver estoque e combinar com o tema; só entra outro no lugar do que
  esgotou. Assim o kit não muda toda hora.
- Variedade: marcas diferentes no mesmo kit, perfumes que não sejam quase iguais entre si, no máximo 2 do mesmo mundo
  (árabe, importado, nicho) nos decants, e o mesmo perfume aparece em poucos kits.
- Grava concierge/kits.json (só ids de produto públicos e o nome do tema; nada de custo ou estoque).

Uso: python3 ferramentas/concierge_kits.py       (o concierge.py atualizar chama sozinho no fim)
"""
import json, math, os, time

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAIDA = os.path.join(RAIZ, 'concierge')

# tema: (nome, acordes do estilo com peso, mínimo do estilo, gênero fixo, ocasiões exigidas)
TEMAS = [
    ('doce', 'Combo doce', {'doce': 1, 'gourmand': 1, 'baunilha': .95, 'caramelo': .95, 'chocolate': .9, 'mel': .85, 'cacau': .85, 'amêndoa': .8, 'lactônico': .75, 'coco': .75, 'café': .6}, 60, '', None),
    ('citrico', 'Combo cítrico', {'cítrico': 1, 'fresco': .85, 'aquático': .8, 'marinho': .75, 'ozônico': .7, 'verde': .7, 'especiado fresco': .5, 'herbal': .5}, 60, '', None),
    ('amadeirado', 'Combo amadeirado', {'amadeirado': 1, 'oud': .95, 'patchouli': .85, 'couro': .8, 'terroso': .8, 'esfumaçado': .8, 'tabaco': .8, 'musgo': .75, 'conífera': .7, 'balsâmico': .6}, 60, '', None),
    ('tudo', 'Um pouco de tudo', None, 0, '', None),
    ('ela_noite', 'Ela de noite', {'doce': 1, 'baunilha': 1, 'floral branco': .9, 'tuberosa': .9, 'rosa': .85, 'especiado quente': .8, 'frutado': .7, 'oud': .7, 'gourmand': .9, 'floral': .7}, 50, 'F', [2, 3]),
    ('ele_noite', 'Ele de noite', {'amadeirado': .9, 'especiado quente': 1, 'couro': .9, 'tabaco': .95, 'doce': .85, 'baunilha': .85, 'oud': .9, 'lavanda': .6, 'balsâmico': .7}, 50, 'M', [2, 3]),
    ('ela_dia', 'Ela de dia', {'floral': 1, 'frutado': .9, 'cítrico': .85, 'fresco': .8, 'almiscarado': .75, 'floral branco': .85, 'rosa': .8, 'verde': .7, 'aquático': .6}, 50, 'F', [0, 1]),
    ('ele_dia', 'Ele de dia', {'cítrico': 1, 'fresco': 1, 'aromático': .9, 'aquático': .9, 'lavanda': .75, 'verde': .7, 'especiado fresco': .8, 'marinho': .8, 'amadeirado': .45}, 50, 'M', [0, 1]),
]
GEN_LIVRE = ['F', 'M', 'U']          # temas sem gênero: para ela, para ele e "tanto faz"
CAP_DEC5 = 79.9                       # decant de 5 ml acima disso fica de fora dos kits (o kit precisa ser um bom começo)
CAP_FR = {'A': 450.0, 'I': 800.0}     # teto por frasco nos kits de frascos
N_DEC, N_FR, N_ALT = 3, 2, 3


def cos(a, b):
    num = sum(v * b.get(k, 0) for k, v in a.items())
    da = math.sqrt(sum(v * v for v in a.values())); db = math.sqrt(sum(v * v for v in b.values()))
    return num / (da * db) if da and db else 0


def main():
    b = json.load(open(os.path.join(SAIDA, 'base.json'), encoding='utf-8'))
    AC = b['ac']
    try:
        famosos = set()
        for pg in json.load(open(os.path.join(RAIZ, 'carrossel', 'paginas.json'), encoding='utf-8')):
            famosos.update(str(x) for x in (pg.get('original') or []))
            famosos.update(str(x) for x in (pg.get('produtos') or [])[:6])
    except Exception:
        famosos = set()
    P = {}
    for p in b['itens']:
        acs = {AC[i]: f for i, f in p.get('a', [])}
        dec5 = [s for s in p['s'] if s[2] and s[0] == 5]
        dec10 = [s for s in p['s'] if s[2] and s[0] == 10]
        frs = [s for s in p['s'] if not s[2]]
        P[p['i']] = {'p': p, 'ac': acs, 'dec5': dec5[0] if dec5 else None, 'dec10': dec10[0] if dec10 else None,
                     'fr': min(frs, key=lambda s: s[1]) if frs else None}

    def estilo(x, pesos):
        return max([x['ac'].get(k, 0) * w for k, w in pesos.items()] or [0])

    def qualidade(x):
        p = x['p']
        q = (p.get('x') or 0) * 3 + min(p.get('j') or 0, 4) * 1.5 + (6 if p['i'] in famosos else 0)
        return q + (4 if len(x['ac']) >= 4 else 0)

    def nota(x, tema, g, fmt):
        k, nome, pesos, minimo, gfix, ocs = tema
        p = x['p']
        gq = gfix or g
        if gq == 'F' and p['g'] == 'M': return None
        if gq == 'M' and p['g'] == 'F': return None
        if ocs and not any(o in p['o'] for o in ocs): return None
        e = estilo(x, pesos)
        if k == 'citrico':
            if x['ac'].get('cítrico', 0) < 45 and e < 75: return None
            e -= max(0, x['ac'].get('doce', 0) - 60) * .6
        if k == 'amadeirado' and x['ac'].get('amadeirado', 0) < 55 and e < 75: return None
        if k == 'ele_dia' and x['ac'].get('doce', 0) >= 70: return None
        if k == 'ela_dia' and 2 in p['o'] and 0 not in p['o'] and 1 not in p['o']: return None
        if e < minimo: return None
        s = e * .8 + qualidade(x)
        if gq in ('F', 'M'): s += 12 if p['g'] == gq else 0     # "para ela" e "para ele": o do gênero vem antes do unissex
        else: s += 5 if p['g'] == 'U' else 0
        if fmt == 'dec':
            if not x['dec5'] or x['dec5'][1] > CAP_DEC5: return None
            s -= max(0, x['dec5'][1] - 59.9) / 4
        else:
            f = x['fr']
            if not f or p['t'] not in CAP_FR or f[1] > CAP_FR[p['t']]: return None
            s += 3 if f[1] <= 300 else 0
        return s

    usos = {}

    def escolhe(cands, antes, n, fmt, mundo=None):
        """cands: [(nota, id)] do maior para o menor; antes: ids que já estavam no kit (ficam se ainda servem)."""
        ok = {i: s for s, i in cands}
        sel = [i for i in antes if i in ok][:n]
        def cabe(i, lst):
            x = P[i]
            if any(P[j]['p']['m'] == x['p']['m'] for j in lst): return False
            if any(cos(P[j]['ac'], x['ac']) > .93 for j in lst): return False
            if fmt == 'dec' and sum(1 for j in lst if P[j]['p']['t'] == x['p']['t']) >= 2: return False
            if mundo and x['p']['t'] != mundo: return False
            return True
        sel2 = []
        for i in sel:
            if cabe(i, sel2): sel2.append(i)
        sel = sel2
        ordem = sorted(ok, key=lambda i: -(ok[i] - usos.get(i, 0) * 8))
        for i in ordem:
            if len(sel) >= n: break
            if i not in sel and cabe(i, sel): sel.append(i)
        alt = [i for i in ordem if i not in sel and not any(P[j]['p']['m'] == P[i]['p']['m'] for j in sel)][:N_ALT]
        for i in sel: usos[i] = usos.get(i, 0) + 1
        return sel, alt

    def escolhe_um(c, antes, ja, fmt):
        ids = [i for _, i in c]
        for i in antes:                     # o que já estava continua, se ainda serve
            if i in ids and i not in ja and cabe_em(i, ja, fmt): return i
        for s, i in sorted(c, key=lambda t: -(t[0] - usos.get(t[1], 0) * 8)):
            if cabe_em(i, ja, fmt): return i
        return None

    def cabe_em(i, lst, fmt):
        x = P[i]
        if any(P[j]['p']['m'] == x['p']['m'] for j in lst): return False
        if any(cos(P[j]['ac'], x['ac']) > .93 for j in lst): return False
        if fmt == 'dec' and sum(1 for j in lst if P[j]['p']['t'] == x['p']['t']) >= 2: return False
        return True

    try:
        velho = {(k['k'], k['g']): k for k in json.load(open(os.path.join(SAIDA, 'kits.json'), encoding='utf-8')).get('kits', [])}
    except Exception:
        velho = {}
    kits = []
    for tema in TEMAS:
        k, nome, pesos, minimo, gfix, ocs = tema
        for g in ([gfix] if gfix else GEN_LIVRE):
            v = velho.get((k, g), {})
            kit = {'k': k, 'g': g, 'n': nome}
            if k == 'tudo':                     # um de cada estilo: cítrico, doce e amadeirado (frascos: um fresco e um doce)
                partes = {t[0]: t for t in TEMAS}
                for fmt, quais in (('dec', ['citrico', 'doce', 'amadeirado']), ('fr', ['citrico', 'doce'])):
                    sel, alt, vel = [], [], v.get(fmt, [])
                    for q in quais:
                        mundo = P[sel[0]]['p']['t'] if fmt == 'fr' and sel else None
                        c = [(s, i) for i, x in P.items() for s in [nota(x, partes[q], g, fmt)] if s is not None and i not in sel]
                        if mundo: c = [(s, i) for s, i in c if P[i]['p']['t'] == mundo]
                        elif fmt == 'fr': c = [(s, i) for s, i in c if P[i]['p']['t'] == 'A'] or c
                        c.sort(reverse=True)
                        um = escolhe_um(c, vel, sel, fmt)
                        if um: sel.append(um); usos[um] = usos.get(um, 0) + 1
                        alt += [i for s, i in c if i not in sel and i not in alt][:1]
                    kit[fmt] = sel if len(sel) == len(quais) else []
                    kit['alt_' + fmt] = alt
                kits.append(kit)
                continue
            for fmt, n in (('dec', N_DEC), ('fr', N_FR)):
                c = sorted(((s, i) for i, x in P.items() for s in [nota(x, tema, g, fmt)] if s is not None), reverse=True)
                if fmt == 'fr':                 # frascos do mesmo mundo: árabes primeiro, importados se não houver árabes que sirvam
                    melhor = None
                    for mundo in ('A', 'I'):
                        cm = [(s, i) for s, i in c if P[i]['p']['t'] == mundo]
                        if len(cm) >= n:
                            melhor = mundo; c = cm; break
                    if not melhor: kit[fmt] = []; kit['alt_' + fmt] = []; continue
                sel, alt = escolhe(c, v.get(fmt, []), n, fmt)
                kit[fmt] = sel if len(sel) >= (2 if fmt == 'dec' else n) else []
                kit['alt_' + fmt] = alt
            kits.append(kit)
    trocas = 0
    for kt in kits:
        vv = velho.get((kt['k'], kt['g']), {})
        for fmt in ('dec', 'fr'):
            trocas += len(set(vv.get(fmt, [])) - set(kt.get(fmt, []))) if vv else 0
    out = {'v': 1, 'gerado': time.strftime('%Y-%m-%d %H:%M'), 'kits': kits}
    tmp = os.path.join(SAIDA, 'kits.json.tmp')
    json.dump(out, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    os.replace(tmp, os.path.join(SAIDA, 'kits.json'))
    vazios = [kt['k'] + '/' + kt['g'] + '/' + f for kt in kits for f in ('dec', 'fr') if not kt.get(f)]
    print('kits.json: %d kits · itens trocados desde a última rodada: %d%s' % (len(kits), trocas, (' · sem itens: ' + ', '.join(vazios)) if vazios else ''))
    return out


if __name__ == '__main__':
    main()
