#!/usr/bin/env python3
"""Base de CONHECIMENTO do concierge com IA (o que a comunidade diz de cada perfume da loja).

Junta, para cada perfume ATIVO do site (concierge/base.json), os dados das bases que a @LOJABIT já puxou:
  - ScentRev: "lembra" (perfumes parecidos, com % de quem concorda), prós e contras citados pela comunidade,
    estações, fixação, rastro, projeção, nota, apreciação, custo-benefício;
  - Fragella: fixação, rastro, popularidade, custo-benefício, ranking de estações e de ocasiões, perfumistas;
  - base compilada (23/10): resumo, pontos fortes, fixação em horas, dia/noite.

Os dados das bases externas NÃO vão para o GitHub (o repositório é público): este script gera um CSV
que vira uma planilha PRIVADA no Google Drive da conta suedgrisoni@gmail.com; o intermediário no Apps Script
lê essa planilha (mesma permissão de planilhas que ele já tem).

Uso:
  python3 ferramentas/concierge_conhecimento.py PASTA_DAS_BASES SAIDA.csv [--dossie PASTA] [--fragella ARQ.json ...] [--scentrev ARQ.json ...]
  PASTA_DAS_BASES = a pasta "Projetos Claude" do PC (precisa de bases-perfumes/*.json e scentrev-coleta*.json)
  --dossie   = pasta LOJABIT-dossie descompactada (usa dados/base-fragella-novos.json e dados/consolidado.json, mais novos que as bases)
  --fragella = listas extras no formato da base Fragella ([{id_loja, casamento_confianca, fragella}]), ex.: coletas novas
  --scentrev = coletas extras da ScentRev no formato {"registros": [{id, st, perfil}]} (o mesmo da scentrev-coleta.json)
  --campos   = só estes campos na saída (ex.: resumo,ano,perfumista), para juntar na planilha pela aba "entrada" sem mexer no resto
"""
import csv, json, os, re, sys, unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.dirname(AQUI)
EST = {'winter': 'inverno', 'fall': 'outono', 'autumn': 'outono', 'spring': 'primavera', 'summer': 'verão'}
OCA = {'night out': 'noite', 'professional': 'trabalho', 'casual': 'casual'}
CAT = {'excellent': 'excelente', 'good': 'bom', 'fair': 'razoável', 'poor': 'fraco', 'average': 'médio',
       'moderate': 'moderada', 'long_lasting': 'longa', 'eternal': 'eterna', 'weak': 'fraca', 'very_weak': 'muito fraca',
       'strong': 'forte', 'enormous': 'enorme', 'intimate': 'discreta', 'beloved': 'muito amado', 'liked': 'gostado',
       'loved': 'amado', 'mixed': 'divide opiniões', 'disliked': 'pouco gostado', 'excellent_value': 'ótimo custo-benefício',
       'good_value': 'bom custo-benefício', 'fair_value': 'custo-benefício razoável', 'poor_value': 'caro pelo que entrega',
       'overpriced': 'caro pelo que entrega', 'feminine': 'feminino', 'masculine': 'masculino', 'unisex': 'compartilhável',
       'below_average': 'abaixo da média', 'above_average': 'acima da média', 'positive': 'bem avaliado', 'negative': 'pouco gostado',
       'very_long_lasting': 'muito longa', 'soft': 'suave', 'very_strong': 'muito forte'}


def sa(s):
    return unicodedata.normalize('NFD', str(s or '')).encode('ascii', 'ignore').decode().lower()


def cat(v):
    v = str(v or '').strip()
    return CAT.get(v, v.replace('_', ' '))


def carrega(caminho):
    with open(caminho, encoding='utf-8') as f:
        return json.load(f)


def campos_scentrev(pf):
    """Campos do conhecimento a partir de um perfil da ScentRev (get_fragrance_profile). Usado também pela coleta semanal."""
    k = {}
    lem = ((pf.get('reminds_of') or {}).get('reminds_of') or [])
    def marca(x):
        slug = x.get('fragrance_slug') or ''
        for suf in ('-' + sa(x.get('name', '')).replace(' ', '-'), '-' + re.sub(r'[^a-z0-9]+', '-', str(x.get('name', '')).lower()).strip('-')):
            if len(slug) > len(suf) and slug.endswith(suf):
                return slug[:-len(suf)].replace('-', ' ')
        return slug.replace('-', ' ')
    k['lembra'] = [[x.get('name', ''), marca(x), round(float(x.get('like_ratio') or 0), 2)] for x in lem if x.get('name')][:10]
    pc = pf.get('pros_cons') or {}
    k['pros'] = [x['text'] for x in pc.get('pros', []) if x.get('text')][:7]
    k['contras'] = [x['text'] for x in pc.get('cons', []) if x.get('text')][:6]
    perf = pf.get('performance') or {}
    bs = ((perf.get('season') or {}).get('by_season') or {})
    if bs:
        k['estacoes'] = ', '.join('%s %s' % (EST.get(s, s), cat(v.get('category'))) for s, v in sorted(bs.items(), key=lambda kv: -(kv[1].get('score') or 0)))
    dz = []
    for chave, rot in (('longevity', 'fixação'), ('projection', 'projeção'), ('sillage', 'rastro')):
        v = perf.get(chave) or {}
        if v.get('category'):
            t = cat(v['category'])
            if rot == 'rastro':
                t = re.sub(r'moderada$', 'moderado', re.sub(r'fraca$', 'fraco', re.sub(r'discreta$', 'discreto', t)))
            dz.append('%s %s' % (rot, t))
    if dz:
        k['desempenho'] = ', '.join(dz)
    ide = pf.get('identity') or {}
    av = []
    rt = ide.get('rating') or {}
    if rt.get('score') is not None:
        av.append('nota %.1f/5 (%s votos)' % (float(rt['score']) * 5, rt.get('n_records', '?')))
    ap = (pf.get('appreciation') or {}).get('appreciation') or {}
    if ap.get('category'):
        av.append(cat(ap['category']))
    pv = pf.get('price_value') or {}
    if pv.get('category'):
        av.append(cat(pv['category']))
    if av:
        k['avaliacao'] = ', '.join(av)
    return k


def campos_compilada(velha, nova):
    """Campos da base compilada (a mesma que gerou as descrições do site): resumo, ano, perfumista, origem da marca,
    para quem, fixação com horas, projeção, frio ou calor, popularidade e nota. 'nova' = consolidado do dossiê (23/11),
    'velha' = compilada de 23/10 (a única com os textos); vale o valor mais novo."""
    k = {}
    def pega(*cam):
        for x in (nova, velha):
            v = x or {}
            for c in cam:
                v = v.get(c) if isinstance(v, dict) else None
            if v not in (None, '', [], {}):
                return v
        return None
    tx = (velha or {}).get('textos') or {}
    if tx.get('resumo'):
        k['resumo'] = tx['resumo']
    if tx.get('pontos_fortes'):
        k['fortes'] = tx['pontos_fortes'][:5]
    ano = pega('lancamento', 'final')
    if ano:
        k['ano'] = str(ano)
    pf = pega('perfumista', 'final')
    if pf and not re.search(r'n[ãa]o divulg|desconhec', str(pf), re.I):
        k['perfumista'] = pf
    pais, fund = pega('pais_marca'), pega('fundador_marca')
    if pais or fund:
        k['marca_origem'] = ', '.join(x for x in (('marca de ' + pais) if pais else '', ('fundada por ' + fund) if fund else '') if x)
    g = pega('genero', 'final')
    if g:
        k['publico'] = g
    fx, hs = pega('fixacao', 'final'), pega('fixacao', 'horas')
    if fx:
        k['fixacao'] = fx + (' (' + hs + ')' if hs else '')
    if hs:
        k['horas'] = hs
    pj = pega('projecao', 'final')
    if pj:
        k['projecao'] = pj
    dn = pega('dia_noite', 'final')
    if dn:
        k['dia_noite'] = dn
    fc = pega('estacoes', 'frio_ou_calor')
    if fc:
        k['frio_calor'] = fc
    po = pega('avaliacao', 'popularidade')
    if po:
        k['popularidade'] = po
    ap = pega('avaliacao', 'apreciacao')
    if ap:
        k['apreciacao'] = ap
    nt, vt = pega('avaliacao', 'media_fontes'), pega('avaliacao', 'scentrev_votos')
    if nt:
        k['nota'] = ('%.1f/5' % float(nt)) + (' (%s votos)' % vt if vt else '')
    oc = pega('ocasioes', 'final')
    if oc:
        k['ocasioes_loja'] = '; '.join(oc)
    return k


def registros_scentrev(pasta, extras=()):
    """Perfis completos da ScentRev, por id da loja (só os casamentos 'ok')."""
    out = {}
    for nome in ['scentrev-coleta.json', 'scentrev-coleta-3.json'] + list(extras):
        c = nome if os.path.isabs(nome) else os.path.join(pasta, nome)
        if not os.path.exists(c):
            continue
        r = carrega(c)['registros']
        for x in (r if isinstance(r, list) else r.values()):
            if not str(x.get('st', '')).startswith('ok') or not x.get('perfil'):
                continue
            out[str(x['id'])] = x['perfil']
    return out


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    pasta, saida = sys.argv[1], sys.argv[2]
    op = {'--dossie': [], '--fragella': [], '--scentrev': [], '--campos': []}; atual = None
    for a in sys.argv[3:]:
        if a in op:
            atual = a
        elif atual:
            op[atual].append(a if atual == '--campos' else os.path.abspath(a))
    base = carrega(os.path.join(RAIZ, 'concierge', 'base.json'))
    ativos = {p['i']: p for p in base['itens']}

    perfis = registros_scentrev(pasta, op['--scentrev'])
    sr_base = {str(x.get('id_loja')): x for x in carrega(os.path.join(pasta, 'bases-perfumes', 'base-scentrev-2026-10-20.json'))
               if str(x.get('status', '')).startswith('ok')}
    listas_fr = [os.path.join(pasta, 'bases-perfumes', 'base-fragella-2026-10-20.json')]
    for d in op['--dossie']:
        listas_fr.append(os.path.join(d, 'dados', 'base-fragella-novos.json'))
    listas_fr += op['--fragella']
    fr = {}
    for arq in listas_fr:
        for x in carrega(arq):
            if x.get('casamento_confianca') in ('alta', 'media') and x.get('fragella'):
                fr[str(x.get('id_loja'))] = x
    comp = {str(x.get('id')): x for x in carrega(os.path.join(pasta, 'bases-perfumes', 'base-perfumes-compilada-2026-10-23.json'))}
    velha = dict(comp)
    cons = {}
    for d in op['--dossie']:   # o consolidado do dossiê (até 23/11) completa o que a compilada de outubro não tem
        for k, x in carrega(os.path.join(d, 'dados', 'consolidado.json')).items():
            cons[str(k)] = x
            if str(k) not in comp:
                comp[str(k)] = x
    so = set(','.join(op['--campos']).split(',')) - {''} if op['--campos'] else None

    linhas, cont = [], {'scentrev': 0, 'fragella': 0, 'compilada': 0, 'lembra': 0}
    for pid in ativos:
        k = {}
        pf = perfis.get(pid)
        sb = sr_base.get(pid)
        # ---- ScentRev (perfil completo da coleta; senão a base de 20/10) ----
        if pf:
            cont['scentrev'] += 1
            k.update(campos_scentrev(pf))
        elif sb:
            cont['scentrev'] += 1
            k['lembra'] = [[x[0], (x[1] if len(x) > 1 else '').replace('-', ' '), None] for x in (sb.get('parecidos') or []) if x][:10]
            k['pros'] = (sb.get('pros') or [])[:7]
            k['contras'] = (sb.get('contras') or [])[:6]
        # ---- Fragella ----
        f = (fr.get(pid) or {}).get('fragella')
        if f:
            cont['fragella'] += 1
            sr = sorted(f.get('Season Ranking') or [], key=lambda x: -(x.get('score') or 0))
            if sr and 'estacoes' not in k:
                k['estacoes'] = ', '.join(EST.get(x['name'], x['name']) for x in sr if (x.get('score') or 0) > 0.5)
            orr = sorted(f.get('Occasion Ranking') or [], key=lambda x: -(x.get('score') or 0))
            if orr:
                k['ocasioes'] = ', '.join(OCA.get(x['name'], x['name']) for x in orr if (x.get('score') or 0) > 0.6)
            if 'desempenho' not in k and (f.get('Longevity') or f.get('Sillage')):
                k['desempenho'] = 'fixação %s, rastro %s' % (f.get('Longevity', '?'), f.get('Sillage', '?'))
            extra = [x for x in (('popularidade ' + f['Popularity']) if f.get('Popularity') else '',
                                 ('custo-benefício ' + f['Price Value']) if f.get('Price Value') else '') if x]
            if extra:
                k['fragella'] = ', '.join(extra)
            if f.get('perfumers'):
                k['perfumistas'] = f['perfumers']
        # ---- base compilada ----
        c = comp.get(pid)
        if c:
            cont['compilada'] += 1
            tx = c.get('textos') or {}
            if tx.get('pontos_fortes'):
                k['fortes'] = tx['pontos_fortes'][:5]
            fx = c.get('fixacao') or {}
            if fx.get('horas'):
                k['horas'] = fx['horas']
            dn = c.get('dia_noite') or {}
            if dn.get('final'):
                k['dia_noite'] = dn['final']
            es = c.get('estacoes') or {}
            if 'estacoes' not in k and es.get('melhores'):
                k['estacoes'] = ', '.join(es['melhores'])
            oc = c.get('ocasioes') or {}
            if 'ocasioes' not in k and oc.get('final'):
                k['ocasioes'] = '; '.join(oc['final'])
            if not k.get('pros') and c.get('pros_en'):
                k['pros'] = c['pros_en'][:7]
            if not k.get('contras') and c.get('contras_en'):
                k['contras'] = c['contras_en'][:6]
        # ---- compilado do concierge (resumo, ano, perfumista, origem da marca, fixação com horas...) ----
        for ck, cv in campos_compilada(velha.get(pid), cons.get(pid)).items():
            if ck not in k or ck in ('fixacao', 'projecao', 'resumo'):
                k[ck] = cv
        if k.get('lembra'):
            cont['lembra'] += 1
        if so is not None:
            k = {ck: cv for ck, cv in k.items() if ck in so}
        if k:
            linhas.append([pid, json.dumps(k, ensure_ascii=False, separators=(',', ':'))])

    with open(saida, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(['id', 'dados'])
        w.writerows(linhas)
    print('ativos %d · com conhecimento %d · ScentRev %d · Fragella %d · compilada %d · com "lembra" %d · %s (%d KB)' % (
        len(ativos), len(linhas), cont['scentrev'], cont['fragella'], cont['compilada'], cont['lembra'], saida, os.path.getsize(saida) // 1024))


if __name__ == '__main__':
    main()
