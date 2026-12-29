#!/usr/bin/env python3
"""Arquivos para IAs e agentes de compra da @LOJABIT (llms.txt, llms-full.txt, agents.md e catálogos) — 09/12/2026.

Pedido do Nevander: "llms.txt [...] algo realmente elaborado seguindo as recomendações, pra facilitar muito o trabalho de
toda e qualquer IA que procurar saber algo da lojabit".

O que segue (pesquisa de 09/12/2026):
  - formato llms.txt v2 (llmstxt.org): H1 com o nome, citação (>) com o resumo, linha "Base URL:", blocos de detalhe
    (listas e H3) e seções H2 com listas de links "- [nome](url): descrição"; linguagem direta, sem propaganda;
  - agents.md: instruções para agentes de compra (como achar produto, como pôr na sacola, regras: confirmar com a pessoa
    antes de comprar, usar o preço da página, não inventar);
  - preço e estoque mudam: os arquivos dizem quando foram gerados e mandam conferir a página do produto.

Fontes (todas já públicas no site; nada de custo, estoque em unidades ou dado pessoal de cliente):
  concierge/base.json e concierge/p/<id>.json   perfumes à venda: tamanhos, preços, famílias, notas e textos da loja
  concierge/outros.json                          hidratantes e body splash
  carrossel/relogios.json                        relógios e páginas-guia dos relógios
  carrossel/paginas.json                         páginas "Perfumes parecidos com..."
  ferramentas/perfumes_dossie_*.json             história das casas e perfumistas (só fatos com fonte)
  ferramentas/guias/base.py e out/manifesto.json páginas de dúvida
  ferramentas/ia/resumo.md, fatos.md, paginas.json   texto fixo da loja (conferido no site em 09/12/2026): EDITAR AQUI
                                                      quando mudar política, endereço, pagamento ou frete

Uso:
  python3 ferramentas/ia_arquivos.py --saida /tmp/ia [--base-ia https://ia.lojabit.com] [--online]
  --online lê o sitemap de categorias do site para saber quais páginas de marca existem (no GitHub Actions); sem ele,
  usa ferramentas/ia/categorias_site.txt.
"""
import argparse, collections, datetime, html, importlib.util, json, math, os, re, sys, unicodedata, urllib.parse, urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IA = os.path.join(RAIZ, 'ferramentas', 'ia')
SITE = 'https://www.lojabit.com'
def _endereco():
    try:
        return open(os.path.join(IA, 'endereco.txt'), encoding='utf-8').read().strip() or None
    except Exception:
        return None


BASE_IA_PADRAO = _endereco() or 'https://raw.githubusercontent.com/suedgrisoni/lojabit-site/ia'
BRT = datetime.timezone(datetime.timedelta(hours=-3))
TIPO = {'A': 'Perfume árabe', 'N': 'Perfume de nicho', 'I': 'Perfume importado de grife'}
TIPO_PL = {'A': 'perfumes árabes', 'N': 'perfumes de nicho', 'I': 'perfumes importados de grife'}
TIPO_SG = {'A': 'perfume árabe', 'N': 'perfume de nicho', 'I': 'perfume importado de grife'}
ARQ_TIPO = {'A': 'perfumes-arabes', 'N': 'perfumes-de-nicho', 'I': 'perfumes-importados'}
GEN = {'F': 'feminino', 'M': 'masculino', 'U': 'compartilhável (unissex)'}
OCASIAO = {'dia': 'dia a dia', 'versatil': 'versátil', 'noite': 'noite', 'marcante': 'marcante', 'calor': 'calor',
           'frio': 'frio', 'longa': 'longa duração'}
FIX = {5: 'muito longa', 4: 'longa', 3: 'moderada', 2: 'curta', 1: 'curta'}
PROJ = {5: 'muito forte', 4: 'forte', 3: 'moderada', 2: 'suave', 1: 'suave'}
REL_TIPO = {'auto': 'automático', 'quartzo': 'quartzo', 'quartz': 'quartzo', 'solar': 'solar (Eco-Drive/solar)',
            'kinetic': 'kinetic', 'manual': 'corda manual', 'cron': 'cronógrafo de quartzo'}
REL_VIDRO = {'safira': 'safira', 'mineral': 'mineral', 'hardlex': 'Hardlex (mineral reforçado)', 'acrilico': 'acrílico'}
REL_MAT = {'aco': 'aço inoxidável', 'titanio': 'titânio', 'resina': 'resina', 'ceramica': 'cerâmica'}
REL_PUL = {'couro': 'couro', 'aco': 'aço', 'borracha': 'borracha', 'silicone': 'silicone', 'tecido': 'tecido/nylon',
           'nylon': 'nylon', 'resina': 'resina', 'titanio': 'titânio'}
PROIBIDO = re.compile(r'r[ée]plica|contratip|\bclone\b|\bdupe\b|inspirad[oa] n', re.I)


# ---------------------------------------------------------------- utilidades
def sem_acento(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s or '') if unicodedata.category(c) != 'Mn').lower()


def slug(s):
    return re.sub(r'[^a-z0-9]+', '-', sem_acento(s).replace('&', ' and ').replace("'", '')).strip('-')


def brl(v):
    inteiro, cent = ('%.2f' % v).split('.')
    return 'R$ ' + re.sub(r'(?<=\d)(?=(\d{3})+$)', '.', inteiro) + ',' + cent


def pix(v):
    return math.floor(v * 90 + 0.5) / 100        # a mesma conta do site (10% off)


def frases(t, limite):
    t = re.sub(r'\s+', ' ', html.unescape(t or '')).strip()
    if len(t) <= limite:
        return t
    corte = t[:limite]
    p = max(corte.rfind('. '), corte.rfind('! '), corte.rfind('? '))
    return (corte[:p + 1] if p > limite * 0.4 else corte.rsplit(' ', 1)[0] + '…').strip()


def lista_pt(itens):
    itens = [i for i in itens if i]
    if len(itens) <= 1:
        return ''.join(itens)
    return ', '.join(itens[:-1]) + ' e ' + itens[-1]


def ler(caminho, padrao=None):
    try:
        with open(os.path.join(RAIZ, caminho), encoding='utf-8') as f:
            return json.load(f) if caminho.endswith('.json') else f.read()
    except Exception:
        return padrao


def url(caminho):
    caminho = caminho or ''
    if caminho.startswith('http'):
        return caminho
    return SITE + '/' + caminho.lstrip('/')


# ---------------------------------------------------------------- dados
class Dados:
    def __init__(self, online):
        self.base = ler('concierge/base.json', {'itens': []})
        self.fam = self.base.get('fam', [])
        self.oc = self.base.get('oc', [])
        self.nl = self.base.get('nl', [])
        self.perfumes = self.base.get('itens', [])
        self.por_id = {p['i']: p for p in self.perfumes}
        self.outros = [o for o in (ler('concierge/outros.json', {}) or {}).get('itens', []) if o.get('t') in ('creme', 'body') and o.get('disp')]
        rel = ler('carrossel/relogios.json', {}) or {}
        self.relogios = [r for r in rel.get('r', []) if r.get('disp')]
        self.rel_guias = rel.get('g', [])
        self.parecidos = ler('carrossel/paginas.json', []) or []
        self.casas = ler('ferramentas/perfumes_dossie_casas.json', {}) or {}
        self.perfumistas = ler('ferramentas/perfumes_dossie_perfumistas.json', {}) or {}
        self.dossie = (ler('ferramentas/perfumes_dossie_perfumes.json', {}) or {}).get('produtos', {})
        self.paginas = ler('ferramentas/ia/paginas.json', {}) or {}
        self.resumo = ler('ferramentas/ia/resumo.md', '') or ''
        self.fatos = ler('ferramentas/ia/fatos.md', '') or ''
        self.gerado_dados = max([(ler('concierge/outros.json', {}) or {}).get('gerado', ''), rel.get('gerado', '')])
        self.cats = self._categorias(online)
        self.guias = self._guias()
        self._p = {}
        self.arq_marca = {}

    def _categorias(self, online):
        cats = set((ler('ferramentas/ia/categorias_site.txt', '') or '').split())
        if online:
            try:
                req = urllib.request.Request(SITE + '/sitemap/category-1.xml', headers={'User-Agent': 'lojabit-ia/1.0'})
                xml = urllib.request.urlopen(req, timeout=30).read().decode('utf-8', 'replace')
                novas = {u.split('lojabit.com/')[-1].replace('.html', '') for u in re.findall(r'<loc>([^<]+)</loc>', xml)}
                if len(novas) > 50:
                    cats = novas
            except Exception as e:
                print('aviso: sitemap de categorias indisponível (%s); usando a lista guardada' % e, file=sys.stderr)
        return cats

    def _guias(self):
        grupos = []
        try:
            esp = importlib.util.spec_from_file_location('guias_base', os.path.join(RAIZ, 'ferramentas', 'guias', 'base.py'))
            mod = importlib.util.module_from_spec(esp)
            esp.loader.exec_module(mod)
            grupos = [(nome, itens) for nome, itens in mod.ASSUNTOS.values()]
        except Exception as e:
            print('aviso: não li ferramentas/guias/base.py (%s)' % e, file=sys.stderr)
        meta = {m['slug']: m for m in (ler('ferramentas/guias/out/manifesto.json', []) or [])}
        return grupos, meta

    def p(self, pid):
        if pid not in self._p:
            self._p[pid] = ler('concierge/p/%s.json' % pid, {}) or {}
        return self._p[pid]

    def marca_url(self, marca):
        s = (self.paginas.get('marcas_slug') or {}).get(marca) or slug(marca)
        return '/' + s if s in self.cats else None


# ---------------------------------------------------------------- textos de produto
def tamanhos(p, com_id=False):
    out = []
    for s in p['s']:
        ml, preco, dec, vid = s[0], s[1], s[2], s[3]
        nome = ('decant %s ml' if dec else 'frasco %s ml') % ml
        t = '%s %s' % (nome, brl(preco))
        if len(s) > 4 and s[4] and s[4] > preco:
            t += ' (de %s)' % brl(s[4])
        if com_id:
            t += ' [id %s]' % vid
        out.append(t)
    return out


def familias(d, p):
    return [d.fam[i][0] for i in p.get('fa', []) if i < len(d.fam)]


def ocasioes(d, p):
    return [OCASIAO.get(d.oc[i], d.oc[i]) for i in p.get('o', []) if i < len(d.oc)]


def notas(d, p, det):
    pir = det.get('pir') or {}
    if pir:
        return pir.get('t') or [], pir.get('c') or [], pir.get('f') or []
    nt = p.get('nt') or [[], [], []]
    return tuple([d.nl[i] for i in camada if i < len(d.nl)] for camada in nt)


def linha_curta(d, p):
    """Uma linha por perfume, para a lista de preços."""
    return '- [%s — %s](%s): %s, %s. %s' % (
        p['n'], p['m'], p['u'], TIPO[p['t']].lower(), GEN.get(p['g'], 'compartilhável (unissex)'),
        '; '.join(tamanhos(p)) + '.')


def bloco_perfume(d, p):
    det = d.p(p['i'])
    ficha = det.get('ficha') or {}
    dos = d.dossie.get(p['i']) or {}
    cab = [TIPO[p['t']], 'classificação: ' + GEN.get(p['g'], 'compartilhável (unissex)')]
    if p.get('c'):
        cab.append(p['c'])
    if ficha.get('ano'):
        cab.append('lançado em %s' % ficha['ano'])
    if ficha.get('marca'):
        m = re.search(r'\(([^)]+)\)', ficha['marca'])
        if m:
            cab.append('casa de origem: %s' % m.group(1))
    if dos.get('perf'):
        cab.append('perfumista: ' + lista_pt(dos['perf']))
    linhas = ['### %s — %s' % (p['n'], p['m']), '', ' · '.join(cab) + '.',
              '- Página: %s' % p['u'],
              '- À venda hoje: %s.' % '; '.join(tamanhos(p, com_id=True))]
    fams, ocs = familias(d, p), ocasioes(d, p)
    if fams:
        linhas.append('- Famílias olfativas: %s.' % lista_pt(fams))
    if ocs:
        linhas.append('- Ocasião e clima: %s.' % lista_pt(ocs))
    dura = det.get('dura') or {}
    fx = dura.get('fix') or FIX.get(p.get('x'))
    pj = dura.get('proj') or PROJ.get(p.get('j'))
    if fx or pj:
        linhas.append('- Fixação: %s. Projeção: %s.' % (fx or 'sem informação', pj or 'sem informação'))
    t, c, f = notas(d, p, det)
    if t or c or f:
        linhas.append('- Notas de saída: %s. Coração: %s. Fundo: %s.' % (lista_pt(t) or '—', lista_pt(c) or '—', lista_pt(f) or '—'))
    if det.get('sen'):
        linhas.append('- Como é: %s' % frases(det['sen'], 280))
    if det.get('qd'):
        linhas.append('- Quando usar: %s' % frases(det['qd'], 200))
    if det.get('par'):
        linhas.append('- Comparações: %s' % frases(det['par'], 220))
    par = [d.por_id[i] for i in det.get('par_ids', []) if i in d.por_id][:4]
    if par:
        linhas.append('- Parecidos à venda na loja: %s.' % '; '.join('[%s (%s)](%s)' % (x['n'], x['m'], x['u']) for x in par))
    hist = det.get('hist') or ' '.join(dos.get('hist') or [])
    if hist:
        linhas.append('- História: %s' % frases(hist, 200))
    return '\n'.join(linhas)


def num_br(v):
    return ('%g' % v).replace('.', ',')


def bloco_relogio(r):
    det = []
    if r.get('tipo'):
        det.append('movimento ' + REL_TIPO.get(r['tipo'], r['tipo']))
    if r.get('diam'):
        det.append('caixa de %s mm' % num_br(r['diam']))
    if r.get('esp'):
        det.append('espessura de %s mm' % num_br(r['esp']))
    if r.get('agua'):
        det.append('resistência à água de %s m' % r['agua'])
    if r.get('vidro'):
        det.append('vidro ' + REL_VIDRO.get(r['vidro'], r['vidro']))
    if r.get('mat'):
        det.append('caixa em ' + REL_MAT.get(r['mat'], r['mat']))
    if r.get('pul'):
        det.append('pulseira de ' + REL_PUL.get(r['pul'], r['pul']))
    if r.get('res'):
        det.append('reserva de marcha de %s h' % r['res'])
    return '- [%s](%s): %s. %s. Marca: %s. [id %s]' % (r['n'], url(r['u']), brl(r['p']), lista_pt(det).capitalize() if det else '', r.get('mk', ''), r['id'])


def bloco_outro(o):
    tipo = {'creme': 'Hidratante perfumado', 'body': 'Body splash'}.get(o['t'], o['t'])
    partes = [tipo, 'marca %s' % o.get('m', ''), brl(o['p'])]
    txt = '- [%s](%s): %s.' % (o['n'], url(o['u']), ', '.join(partes))
    if o.get('fr'):
        txt += ' Fragrância: %s.' % frases(o['fr'], 140).rstrip('.')
    if o.get('quem'):
        txt += ' Para %s.' % frases(o['quem'], 140).rstrip('.')
    return txt + ' [id %s]' % o['i']


# ---------------------------------------------------------------- números
def numeros(d):
    n = collections.Counter(p['t'] for p in d.perfumes)
    com_dec = sum(1 for p in d.perfumes if any(s[2] for s in p['s']))
    com_frasco = sum(1 for p in d.perfumes if any(not s[2] for s in p['s']))
    marcas = {p['m'] for p in d.perfumes}
    dec5 = [s[1] for p in d.perfumes for s in p['s'] if s[2] and s[0] == 5]
    return {'n': n, 'total': len(d.perfumes), 'com_dec': com_dec, 'com_frasco': com_frasco, 'marcas': len(marcas),
            'dec5_min': min(dec5) if dec5 else None, 'relogios': len(d.relogios),
            'cremes': sum(1 for o in d.outros if o['t'] == 'creme'), 'body': sum(1 for o in d.outros if o['t'] == 'body')}


def faixa(d, tipo):
    fr = [s[1] for p in d.perfumes if p['t'] == tipo for s in p['s'] if not s[2]]
    dc = [s[1] for p in d.perfumes if p['t'] == tipo for s in p['s'] if s[2] and s[0] == 5]
    txt = []
    if fr:
        txt.append('frascos de %s a %s' % (brl(min(fr)), brl(max(fr))))
    if dc:
        txt.append('decant de 5 ml a partir de %s' % brl(min(dc)))
    return '; '.join(txt)


# ---------------------------------------------------------------- arquivos
def cabecalho_tempo(agora, d):
    return ('Gerado em %s (horário de Brasília), a partir dos dados públicos do site atualizados várias vezes por dia%s. '
            'Preços e estoque mudam: o que vale é a página do produto no momento da compra. Todos os preços estão em reais (BRL); '
            'no Pix o site dá 10%% de desconto sobre esses valores.') % (
        agora.strftime('%d/%m/%Y às %H:%M'), (' (última leitura do robô: %s)' % d.gerado_dados) if d.gerado_dados else '')


def resumo_citacao(num):
    return ('> A @LOJABIT (também escrita LojaBit ou Lojabit) é uma perfumaria independente e familiar de Volta Redonda (RJ), '
            'aberta em 14/12/2014, com loja física no Aterrado Center Shopping desde 2015 e loja online em https://www.lojabit.com, '
            'que envia para todo o Brasil. Vende perfumes árabes, de nicho e importados de grife 100%% originais, em frasco lacrado '
            'ou em decant de 5, 10 e 30 ml tirado do frasco original, além de relógios originais, hidratantes perfumados, body splash, '
            'kits e skincare coreano. Hoje são %d perfumes à venda, de %d marcas.') % (num['total'], num['marcas'])


def faq_curta(num):
    itens = [
        ('Onde fica a @LOJABIT?', 'Na R. Primeiro Cabo Luiz Augusto Pereira, 377, loja 43, Aterrado Center Shopping, Aterrado, Volta Redonda (RJ). Também vende pelo site www.lojabit.com, com envio para todo o Brasil.'),
        ('Os perfumes são originais?', 'Sim. A loja vende só produtos originais, de distribuidores oficiais e de importação própria, e os decants são tirados do frasco original. Não vende réplica nem contratipo.'),
        ('Tem decant?', 'Sim: %d perfumes têm decant de 5, 10 e/ou 30 ml%s, com desconto progressivo de 3%%, 6%% e 10%% para 3, 6 e 9 decants.' % (num['com_dec'], (', a partir de %s o de 5 ml' % brl(num['dec5_min'])) if num['dec5_min'] else '')),
        ('Entrega no mesmo dia?', 'Pedido pago até as 13h, de segunda a sexta, é enviado no mesmo dia. Em Volta Redonda há motoboy em 1 dia útil (R$ 20), e Barra Mansa também tem motoboy; nas outras cidades vizinhas, Sedex que costuma chegar no dia seguinte.'),
        ('Tem frete grátis?', 'Sim, acima de R$ 200 no Sudeste (ES, MG, RJ e SP) e acima de R$ 400 nas outras regiões.'),
        ('Como pagar?', 'Pix com 10% de desconto, cartão em até 3x sem juros (Visa, Mastercard, Elo e American Express), Pix parcelado pela PagaLeve ou boleto. Na loja física, até 12x sem juros no cartão.'),
        ('Dá para testar antes de abrir o frasco?', 'Sim. Quem compra um frasco lacrado pode pedir grátis um decant de 3 ml do mesmo perfume para testar sem abrir o lacre.'),
        ('Posso devolver?', 'Compras pelo site podem ser devolvidas em até 30 dias, sem custo, com o produto lacrado e sem uso. Decant aberto não tem devolução, salvo defeito.'),
        ('A loja tem o perfume X?', 'Procure o nome na lista de preços (link abaixo) ou na busca do site: https://www.lojabit.com/buscar?q=nome-do-perfume. Só aparecem nos arquivos os produtos à venda no momento da geração.'),
    ]
    return '### Perguntas frequentes (respostas curtas)\n\n' + '\n'.join('- **%s** %s' % (q, r) for q, r in itens)


def gerar_llms(d, base_ia, agora):
    num = numeros(d)
    L = ['# @LOJABIT: perfumes árabes, de nicho e importados originais, decants e relógios em Volta Redonda (RJ)', '',
         resumo_citacao(num), '', 'Base URL: %s/' % SITE, '', cabecalho_tempo(agora, d), '', d.resumo.strip(), '',
         '### Números de hoje', '',
         '- %d perfumes à venda: %d árabes, %d de nicho e %d importados de grife, de %d marcas.' % (
             num['total'], num['n']['A'], num['n']['N'], num['n']['I'], num['marcas']),
         '- %d perfumes com decant e %d com frasco à venda.' % (num['com_dec'], num['com_frasco']),
         '- %d relógios, %d hidratantes perfumados e %d body splash à venda.' % (num['relogios'], num['cremes'], num['body']),
         '', faq_curta(num), '',
         '## Arquivos para IAs e agentes', '',
         'Arquivos em texto (Markdown) gerados a partir do site e atualizados sozinhos quando preços, estoque ou produtos mudam.', '',
         '- [Instruções para agentes de compra](%s/agents.md): como encontrar produtos, pôr na sacola e finalizar; regras para agentes.' % base_ia,
         '- [Tudo em um arquivo](%s/llms-full.txt): informações completas da loja e lista de preços de todos os produtos.' % base_ia,
         '- [Informações completas da loja](%s/loja.md): história, decants, pagamento, entrega, trocas, segurança e loja física.' % base_ia,
         '- [Preços dos perfumes árabes](%s/precos/perfumes-arabes.md): uma linha por perfume, com tamanhos e preços.' % base_ia,
         '- [Preços dos perfumes de nicho](%s/precos/perfumes-de-nicho.md): o mesmo para a alta perfumaria.' % base_ia,
         '- [Preços dos perfumes importados](%s/precos/perfumes-importados.md): o mesmo para os perfumes de grife.' % base_ia,
         '- [Preços de relógios, hidratantes e body splash](%s/precos/relogios-hidratantes-e-body-splash.md)' % base_ia,
         '- [Relógios](%s/catalogo/relogios.md): ficha técnica e preço de cada relógio.' % base_ia,
         '- [Hidratantes e body splash](%s/catalogo/hidratantes-e-body-splash.md): fragrância e preço de cada item.' % base_ia,
         '- [Casas e marcas](%s/catalogo/casas.md): quem é cada casa de perfume vendida na loja.' % base_ia,
         '', 'Cada marca também tem um catálogo detalhado, com notas, famílias, fixação, ocasião, preços, comparações e história de cada perfume. O link fica ao lado da marca, na seção "Marcas de perfume".',
         '', '## Comprar', '',
         '- [Página inicial](/): vitrine, mais vendidos e o concierge de perfumes.',
         '- [Busca](buscar?q=termo): busca por nome, marca ou apelido; troque "termo" pelo que procura.',
         '- [Concierge de perfumes](/#concierge): indica perfumes pelo gosto, pela ocasião e para presente, e explica o porquê.',
         '- [Sacola](carrinho/index): mostra frete e prazo pelo CEP antes de finalizar.',
         '', '## Confiança e políticas', '']
    L += ['- [%s](%s): %s.' % (t, u, desc) for u, t, desc in d.paginas.get('confianca', [])]
    L += ['', '## Departamentos', '']
    for u, t, tipo in d.paginas.get('departamentos', []):
        extra = ''
        if tipo in TIPO:
            extra = ' %d à venda; %s.' % (num['n'][tipo], faixa(d, tipo))
        elif tipo == 'decants':
            extra = ' %d perfumes com decant.' % num['com_dec']
        elif tipo == 'relogio':
            extra = ' %d à venda.' % num['relogios']
        elif tipo in ('creme', 'body'):
            extra = ' %d à venda.' % num['cremes' if tipo == 'creme' else 'body']
        L.append('- [%s](%s):%s' % (t, u, extra or ' consulte a página.'))
    L += ['- [%s](%s)' % (t, u) for u, t in d.paginas.get('subdepartamentos', [])]
    cont_fam = collections.Counter(n for p in d.perfumes for n in familias(d, p))
    L += ['', '## Famílias olfativas', '']
    L += ['- [%s](%s): %d perfumes.' % (nome, u, cont_fam[nome]) for nome, u in d.fam if cont_fam[nome]]
    cont_oc = collections.Counter(c for p in d.perfumes for c in p.get('o', []))
    oc_idx = {o: i for i, o in enumerate(d.oc)}
    L += ['', '## Ocasião e clima', '']
    L += ['- [%s](%s): %d perfumes.' % (t, u, cont_oc.get(oc_idx.get(k, -1), 0)) for u, t, k in d.paginas.get('ocasioes', [])]
    marcas = collections.defaultdict(lambda: collections.Counter())
    for p in d.perfumes:
        marcas[p['m']][p['t']] += 1
    L += ['', '## Marcas de perfume', '']
    for m in sorted(marcas, key=sem_acento):
        tipos = lista_pt(['%d %s' % (n, TIPO_PL[t] if n > 1 else TIPO_SG[t]) for t, n in sorted(marcas[m].items())])
        u = d.marca_url(m) or 'buscar?q=' + urllib.parse.quote_plus(m)
        arqs = d.arq_marca.get(m, [])
        cat = (' [Catálogo detalhado](%s/%s).' % (base_ia, arqs[0]) if len(arqs) == 1 else
               ' Catálogo detalhado: ' + ', '.join('[parte %d](%s/%s)' % (i + 1, base_ia, a) for i, a in enumerate(arqs)) + '.') if arqs else ''
        L.append('- [%s](%s): %s.%s' % (m, u, tipos, cat))
    L += ['', '## Relógios', '']
    L += ['- [Relógios originais](relogios-originais): %d à venda, com caixa, manual e certificado e 90 dias de garantia.' % num['relogios']]
    L += ['- [%s](%s)' % (nome, u) for nome, u in d.rel_guias]
    grupos, meta = d.guias
    if grupos:
        L += ['', '## Guias de dúvidas', '']
        L += ['- [%s](%s): %s' % (t, u, desc + '.') for u, t, desc in d.paginas.get('guias_extra', [])]
        vistos = set()
        for nome, itens in grupos:
            for s, t in itens:
                if s in vistos:
                    continue
                vistos.add(s)
                desc = (meta.get(s) or {}).get('meta') or (d.paginas.get('guias_desc') or {}).get(s) or nome
                L.append('- [%s](pagina/%s.html): %s' % (t, s, desc.rstrip('.') + '.'))
    if d.parecidos:
        L += ['', '## Perfumes parecidos com famosos', '',
              'Cada página lista perfumes originais à venda com estilo parecido com um perfume famoso (e o próprio famoso, quando a loja vende).', '']
        for pg in sorted(d.parecidos, key=lambda x: sem_acento(x.get('ref', ''))):
            n_ok = sum(1 for i in pg.get('produtos', []) if i in d.por_id)
            orig = ' (o original também está à venda)' if any(i in d.por_id for i in pg.get('original', [])) else ''
            L.append('- [Parecidos com %s](%s): %d perfumes%s.' % (pg.get('ref'), pg.get('u'), n_ok, orig))
    L += ['', '## Cidades atendidas', '']
    L += ['- [%s](%s): %s.' % (t, u, desc) for u, t, desc in d.paginas.get('cidades', [])]
    L += ['', '## Outros endereços úteis', '',
          '- [Feed de produtos (XML do Google Merchant)](xml/2cabf/googlemerchant.xml): todos os produtos ativos, com preço e disponibilidade, em formato de máquina.',
          '- [Mapa do site](sitemap.xml): todas as páginas de produtos, marcas, categorias e conteúdo.',
          '- [Localização no Google Maps](https://maps.app.goo.gl/39qh4fCFyPqTUp539): a loja física.', '']
    return '\n'.join(L)


def gerar_precos_tipo(d, tipo, agora):
    itens = sorted([p for p in d.perfumes if p['t'] == tipo], key=lambda p: (sem_acento(p['m']), sem_acento(p['n'])))
    return '\n'.join(['# Preços: %s da @LOJABIT' % TIPO_PL[tipo], '', '> %d %s à venda no site www.lojabit.com, com os tamanhos e preços de cada um. '
                      'Decant é uma parte do perfume original em frasco menor com borrifador.' % (len(itens), TIPO_PL[tipo]), '',
                      'Base URL: %s/' % SITE, '', cabecalho_tempo(agora, d), '', '## Perfumes', ''] + [linha_curta(d, p) for p in itens]) + '\n'


def gerar_precos_outros(d, agora):
    L = ['# Preços: relógios, hidratantes e body splash da @LOJABIT', '', '> Relógios originais, hidratantes perfumados e body splash à venda no site www.lojabit.com.', '',
         'Base URL: %s/' % SITE, '', cabecalho_tempo(agora, d), '', '## Relógios (%d)' % len(d.relogios), '']
    L += ['- [%s](%s): %s.' % (r['n'], r['u'], brl(r['p'])) for r in sorted(d.relogios, key=lambda r: r['p'])]
    L += ['', '## Hidratantes e body splash (%d)' % len(d.outros), '']
    L += ['- [%s](%s): %s.' % (o['n'], o['u'], brl(o['p'])) for o in sorted(d.outros, key=lambda o: (o['t'], sem_acento(o['n'])))]
    return '\n'.join(L) + '\n'


def gerar_precos(d, agora):
    L = ['# Lista de preços da @LOJABIT', '', '> Todos os perfumes, relógios, hidratantes e body splash à venda no site www.lojabit.com, '
         'com os tamanhos e preços de cada um. Decant é uma parte do perfume original em frasco menor com borrifador.', '',
         'Base URL: %s/' % SITE, '', cabecalho_tempo(agora, d), '']
    for t in ('A', 'N', 'I'):
        itens = sorted([p for p in d.perfumes if p['t'] == t], key=lambda p: (sem_acento(p['m']), sem_acento(p['n'])))
        L += ['## %s (%d)' % (TIPO_PL[t].capitalize(), len(itens)), '']
        L += [linha_curta(d, p) for p in itens]
        L.append('')
    L += ['## Relógios (%d)' % len(d.relogios), '']
    L += ['- [%s](%s): %s.' % (r['n'], url(r['u']), brl(r['p'])) for r in sorted(d.relogios, key=lambda r: r['p'])]
    L += ['', '## Hidratantes e body splash (%d)' % len(d.outros), '']
    L += ['- [%s](%s): %s.' % (o['n'], url(o['u']), brl(o['p'])) for o in sorted(d.outros, key=lambda o: (o['t'], sem_acento(o['n'])))]
    return '\n'.join(L) + '\n'


def gerar_loja(d, agora):
    return '\n'.join(['# Informações completas da @LOJABIT', '',
                      '> História, produtos, decants, como comprar, pagamento, entrega, trocas, segurança e loja física da @LOJABIT, '
                      'perfumaria de Volta Redonda (RJ). Texto conferido nas páginas oficiais do site.', '',
                      'Base URL: %s/' % SITE, '', 'Gerado em %s (horário de Brasília).' % agora.strftime('%d/%m/%Y às %H:%M'), '',
                      d.fatos.strip(), ''])


LIMITE = 90 * 1024


def arquivo_marca(marca):
    return 'catalogo/%s.md' % slug(marca)


def gerar_marcas(d, base_ia, agora):
    """Um arquivo por marca (dividido em partes de até ~90 KB), com o bloco completo de cada perfume."""
    por_marca = collections.defaultdict(list)
    for p in d.perfumes:
        por_marca[p['m']].append(p)
    saida = {}
    for marca, itens in por_marca.items():
        itens.sort(key=lambda p: sem_acento(p['n']))
        tipos = collections.Counter(p['t'] for p in itens)
        desc = lista_pt(['%d %s' % (n, TIPO_PL[t] if n > 1 else TIPO_SG[t]) for t, n in sorted(tipos.items())])
        u = d.marca_url(marca)
        topo = ['Base URL: %s/' % SITE, '', cabecalho_tempo(agora, d), '',
                'O número entre colchetes [id ...] de cada tamanho é o que se usa para pôr na sacola: '
                'https://www.lojabit.com/carrinho/produto/ID/adicionar.', '']
        intro = (d.casas.get(marca) or {}).get('intro')
        if intro:
            topo += ['## A casa', '', frases(intro, 400), '']
        if u:
            topo += ['Página da marca na loja: %s' % url(u), '']
        blocos = [bloco_perfume(d, p) for p in itens]
        partes, atual, tam = [], [], 0
        for b in blocos:
            if atual and tam + len(b.encode('utf-8')) > LIMITE:
                partes.append(atual)
                atual, tam = [], 0
            atual.append(b)
            tam += len(b.encode('utf-8')) + 2
        partes.append(atual)
        base = arquivo_marca(marca)[:-3]
        for i, parte in enumerate(partes):
            nome = base + ('' if len(partes) == 1 else '-%d' % (i + 1)) + '.md'
            titulo = '# %s na @LOJABIT%s' % (marca, '' if len(partes) == 1 else ' (parte %d de %d)' % (i + 1, len(partes)))
            resumo = '> %s à venda no site www.lojabit.com: %s. Para cada um: tamanhos e preços, famílias olfativas, ocasião, fixação, notas e os textos da própria loja.' % (
                marca, desc)
            outras = []
            if len(partes) > 1:
                outras = ['Partes deste catálogo: ' + ', '.join('[parte %d](%s/%s-%d.md)' % (j + 1, base_ia, base, j + 1) for j in range(len(partes))) + '.', '']
            saida[nome] = '\n'.join([titulo, '', resumo, ''] + topo + outras + ['## Perfumes', ''] + ['\n\n'.join(parte), ''])
        d.arq_marca[marca] = [base + ('' if len(partes) == 1 else '-%d' % (j + 1)) + '.md' for j in range(len(partes))]
    return saida


def gerar_relogios(d, agora):
    L = ['# Relógios da @LOJABIT', '', '> %d relógios originais à venda no site www.lojabit.com, todos com caixa, manual e certificado e '
         '90 dias de garantia legal.' % len(d.relogios), '', 'Base URL: %s/' % SITE, '', cabecalho_tempo(agora, d), '',
         '## Páginas-guia', '']
    L += ['- [%s](%s)' % (nome, u) for nome, u in d.rel_guias]
    por_marca = collections.defaultdict(list)
    for r in d.relogios:
        por_marca[r.get('mk') or 'Outras'].append(r)
    for m in sorted(por_marca, key=sem_acento):
        L += ['', '## %s' % m, '']
        L += [bloco_relogio(r) for r in sorted(por_marca[m], key=lambda r: r['p'])]
    return '\n'.join(L) + '\n'


def gerar_outros(d, agora):
    L = ['# Hidratantes perfumados e body splash da @LOJABIT', '', '> %d itens à venda no site www.lojabit.com.' % len(d.outros), '',
         'Base URL: %s/' % SITE, '', cabecalho_tempo(agora, d), '']
    for t, nome in (('creme', 'Hidratantes perfumados'), ('body', 'Body splash')):
        itens = sorted([o for o in d.outros if o['t'] == t], key=lambda o: (sem_acento(o.get('m', '')), sem_acento(o['n'])))
        L += ['## %s (%d)' % (nome, len(itens)), '']
        L += [bloco_outro(o) for o in itens]
        L.append('')
    return '\n'.join(L)


def gerar_casas(d, base_ia, agora):
    vendidas = collections.Counter(p['m'] for p in d.perfumes)
    L = ['# Casas e marcas de perfume da @LOJABIT', '',
         '> Quem é cada casa de perfume à venda na loja, com marcos da história e as criações mais conhecidas. Só fatos com fonte, '
         'reunidos pela loja.', '', 'Base URL: %s/' % SITE, '', 'Gerado em %s (horário de Brasília).' % agora.strftime('%d/%m/%Y às %H:%M'), '']
    for m in sorted(vendidas, key=sem_acento):
        c = d.casas.get(m)
        if not isinstance(c, dict) or not c.get('intro'):
            continue
        u = d.marca_url(m)
        L += ['## %s' % m, '', frases(c['intro'], 500)]
        linha = c.get('linha') or []
        if linha:
            L += [''] + ['- %s: %s' % (a, frases(t, 220)) for a, t in linha[:6]]
        cri = c.get('criador') or c.get('criacoes')
        if isinstance(cri, str) and cri:
            L += ['', frases(cri, 300)]
        arqs = d.arq_marca.get(m, [])
        L += ['', '%d %s à venda%s.%s' % (vendidas[m], 'perfumes desta casa' if vendidas[m] > 1 else 'perfume desta casa',
                                          (' em %s' % url(u)) if u else '',
                                          (' Catálogo detalhado: [%s](%s/%s).' % (m, base_ia, arqs[0])) if arqs else ''), '']
    return '\n'.join(L)


def gerar_agents(d, base_ia, agora):
    num = numeros(d)
    return '\n'.join([
        '# Instruções para agentes de IA: @LOJABIT', '',
        '> Loja online https://www.lojabit.com da @LOJABIT, perfumaria independente de Volta Redonda (RJ) com loja física desde 2015. '
        'Vende perfumes árabes, de nicho e importados originais (frasco lacrado e decant de 5, 10 e 30 ml), relógios, hidratantes '
        'e body splash. Moeda: real (BRL). Idioma: português do Brasil. Envia para todo o Brasil.', '',
        'Base URL: %s/' % SITE, '', 'Gerado em %s (horário de Brasília). %d perfumes, %d relógios e %d hidratantes e body splash à venda.' % (
            agora.strftime('%d/%m/%Y às %H:%M'), num['total'], num['relogios'], len(d.outros)), '',
        '## Encontrar produtos (só leitura)', '',
        '- [Índice para IAs](%s/llms.txt): resumo da loja e links para os preços e os catálogos detalhados de cada marca.' % base_ia,
        '- [Preços dos perfumes árabes](%s/precos/perfumes-arabes.md), [de nicho](%s/precos/perfumes-de-nicho.md) e [importados](%s/precos/perfumes-importados.md): uma linha por perfume, com tamanhos, preços e link.' % (base_ia, base_ia, base_ia),
        '- [Relógios](%s/catalogo/relogios.md) e [hidratantes e body splash](%s/catalogo/hidratantes-e-body-splash.md): ficha e preço com o [id ...] de cada item.' % (base_ia, base_ia),
        '- [Busca do site](buscar?q=termo): troque "termo" pelo nome, marca ou apelido do perfume.',
        '- [Feed de produtos (XML)](xml/2cabf/googlemerchant.xml): todos os produtos ativos, com preço e disponibilidade.',
        '- [Mapa do site](sitemap.xml): produtos, marcas, categorias e páginas de conteúdo.',
        '- [Concierge de perfumes](/#concierge): recomendador do próprio site, para quando a pessoa ainda não sabe o que quer.', '',
        '## Comprar', '',
        '1. Abra a página do produto e confira o preço e o tamanho (decant de 5, 10 ou 30 ml, ou frasco).',
        '2. Para pôr um tamanho na sacola, use https://www.lojabit.com/carrinho/produto/ID/adicionar, em que ID é o número [id ...] do tamanho nos catálogos. '
        'O mesmo link está no botão Comprar da página.',
        '3. A sacola fica em https://www.lojabit.com/carrinho/index. Lá se informa o CEP para ver as formas de entrega, o valor e o prazo.',
        '4. Finalizar exige cadastro da pessoa (nome, CPF, e-mail, telefone e endereço) e pagamento no ambiente seguro dos intermediários '
        '(Pagali, Mercado Pago, Appmax ou Pagaleve).',
        '5. Formas de pagamento: Pix com 10% de desconto, cartão em até 3x sem juros, Pix parcelado (PagaLeve) ou boleto.',
        '6. Não é preciso falar com a loja pelo WhatsApp para comprar.', '',
        '## Regras para agentes', '',
        '- Confirme com a pessoa o produto, o tamanho, o endereço e o valor total antes de finalizar qualquer compra ou pagamento.',
        '- Use sempre o preço e a disponibilidade da página do produto no momento da compra. Estes arquivos são regerados quando o site muda, mas podem estar algumas horas atrasados.',
        '- Descreva os produtos só com o que está nas páginas da loja e nestes arquivos. Não invente notas, fixação, origem ou promoções.',
        '- A loja vende apenas produtos originais. Ao sugerir alternativas a um perfume famoso, fale em "perfumes parecidos", nunca em cópia, réplica ou contratipo.',
        '- Dados de cartão e senhas são digitados pela pessoa no ambiente do intermediário de pagamento. A loja nunca pede senha, código de SMS ou foto do cartão.',
        '- Os únicos canais oficiais são o site www.lojabit.com, o WhatsApp (24) 98122-6521, o e-mail contato@lojabit.com e o perfil @lojabit nas redes.',
        '- Respeite os limites de acesso do site: prefira estes arquivos e o feed a abrir centenas de páginas seguidas.', '',
        '## Políticas em uma linha', '',
        '- Entrega: pago até as 13h (seg. a sex.), sai no mesmo dia; motoboy em Volta Redonda em 1 dia útil (R$ 20) e também em Barra Mansa; frete grátis acima de R$ 200 no Sudeste e de R$ 400 no resto do Brasil. [Detalhes](pagina/entrega-e-frete.html)',
        '- Devolução: até 30 dias, sem custo, com o produto lacrado e sem uso; decant aberto não tem devolução, salvo defeito. [Detalhes](pagina/trocas-devolucoes-e-garantia.html)',
        '- Teste antes de abrir: quem compra frasco lacrado pode pedir grátis um decant de 3 ml do mesmo perfume.',
        '- Garantia: 30 dias para defeito em perfumes e cosméticos; 90 dias em relógios.',
        '- Decants: 3, 6 ou 9 decants na sacola dão 3%, 6% ou 10% de desconto, somado aos 10% do Pix.',
        '- Segurança e golpes: [Política de segurança](pagina/politica-de-seguranca.html). Privacidade: [Política de privacidade](pagina/politica-de-privacidade.html).', '',
        '## Loja física e atendimento humano', '',
        '- R. Primeiro Cabo Luiz Augusto Pereira, 377, loja 43, Aterrado Center Shopping, Aterrado, Volta Redonda/RJ, CEP 27213-140 ([mapa](https://maps.app.goo.gl/39qh4fCFyPqTUp539)).',
        '- Segunda a sexta, das 10h às 19h; sábado, das 10h às 13h. Retirada de pedidos do site sem frete.',
        '- Para o que o site não responde: WhatsApp (24) 98122-6521 ou contato@lojabit.com.', ''])


def gerar_full(d, base_ia, agora):
    return '\n'.join([gerar_llms(d, base_ia, agora), '', '---', '', '# Informações completas da loja', '', d.fatos.strip(), '',
                      '---', '', gerar_precos(d, agora).replace('# Lista de preços da @LOJABIT', '# Lista de preços de todos os produtos', 1)])


def gerar_index(base_ia, agora, num):
    arqs = [('llms.txt', 'Resumo da loja e índice para IAs'), ('agents.md', 'Instruções para agentes de compra'),
            ('llms-full.txt', 'Tudo em um arquivo'), ('loja.md', 'Informações completas da loja'),
            ('precos/perfumes-arabes.md', 'Preços dos perfumes árabes'), ('precos/perfumes-de-nicho.md', 'Preços dos perfumes de nicho'),
            ('precos/perfumes-importados.md', 'Preços dos perfumes importados'),
            ('precos/relogios-hidratantes-e-body-splash.md', 'Preços de relógios, hidratantes e body splash'),
            ('catalogo/relogios.md', 'Relógios'), ('catalogo/hidratantes-e-body-splash.md', 'Hidratantes e body splash'),
            ('catalogo/casas.md', 'Casas e marcas')]
    li = '\n'.join('<li><a href="%s">%s</a> — %s</li>' % (a, a, html.escape(t)) for a, t in arqs)
    return ('<!DOCTYPE html>\n<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>@LOJABIT: informações para IAs e agentes</title>'
            '<meta name="description" content="Arquivos em texto com as informações e o catálogo da @LOJABIT, perfumaria de Volta Redonda (RJ), para assistentes de IA.">'
            '<link rel="alternate" type="text/markdown" href="llms.txt"><link rel="canonical" href="%s/">'
            '<style>body{font:16px/1.6 system-ui,sans-serif;max-width:720px;margin:40px auto;padding:0 20px;color:#222}a{color:#7a5a1e}</style>'
            '</head><body><h1>@LOJABIT: informações para IAs e agentes</h1>'
            '<p>Perfumaria independente de Volta Redonda (RJ), desde 2014. Loja online: <a href="https://www.lojabit.com">www.lojabit.com</a>. '
            'Estes arquivos resumem a loja e o catálogo (%d perfumes à venda) para assistentes de IA. Atualizados em %s.</p><ul>%s</ul></body></html>\n') % (
        base_ia, num['total'], agora.strftime('%d/%m/%Y às %H:%M'), li)


def checar(nome, txt):
    """Confere o básico do formato e as palavras que a loja nunca usa (fora das frases que negam)."""
    erros = []
    if nome.endswith(('.txt', '.md')) and nome != 'robots.txt':
        if not txt.startswith('# '):
            erros.append('%s não começa com um título H1' % nome)
        if txt.count('\n# ') and nome != 'llms-full.txt':
            erros.append('%s tem mais de um H1' % nome)
        for linha in txt.splitlines():
            if PROIBIDO.search(linha) and not re.search(r'\bn[ãa]o\b|nunca', linha, re.I):
                erros.append('%s: palavra proibida em "%s"' % (nome, linha[:120]))
    return erros


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--saida', required=True)
    ap.add_argument('--base-ia', default=BASE_IA_PADRAO)
    ap.add_argument('--online', action='store_true')
    a = ap.parse_args()
    base_ia = a.base_ia.rstrip('/')
    d = Dados(a.online)
    if len(d.perfumes) < 300:
        sys.exit('ERRO: a base tem só %d perfumes; nada foi gerado' % len(d.perfumes))
    agora = datetime.datetime.now(BRT)
    num = numeros(d)
    marcas = gerar_marcas(d, base_ia, agora)
    arquivos = {
        'llms.txt': gerar_llms(d, base_ia, agora),
        'agents.md': gerar_agents(d, base_ia, agora),
        'llms-full.txt': gerar_full(d, base_ia, agora),
        'loja.md': gerar_loja(d, agora),
        'precos/perfumes-arabes.md': gerar_precos_tipo(d, 'A', agora),
        'precos/perfumes-de-nicho.md': gerar_precos_tipo(d, 'N', agora),
        'precos/perfumes-importados.md': gerar_precos_tipo(d, 'I', agora),
        'precos/relogios-hidratantes-e-body-splash.md': gerar_precos_outros(d, agora),
        'catalogo/relogios.md': gerar_relogios(d, agora),
        'catalogo/hidratantes-e-body-splash.md': gerar_outros(d, agora),
        'catalogo/casas.md': gerar_casas(d, base_ia, agora),
        'index.html': gerar_index(base_ia, agora, num),
        'robots.txt': 'User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n' % base_ia,
        '.nojekyll': '',
    }
    arquivos.update(marcas)
    arquivos['sitemap.xml'] = ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
                               ''.join('  <url><loc>%s/%s</loc><lastmod>%s</lastmod></url>\n' % (base_ia, n, agora.strftime('%Y-%m-%d'))
                                       for n in arquivos if n.endswith(('.txt', '.md')) and n != 'robots.txt') + '</urlset>\n')
    erros = [e for n, t in arquivos.items() for e in checar(n, t)]
    if erros:
        print('\n'.join(erros[:30]), file=sys.stderr)
        sys.exit('ERRO: %d problemas; nada foi gravado' % len(erros))
    for n, t in arquivos.items():
        caminho = os.path.join(a.saida, n)
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        with open(caminho, 'w', encoding='utf-8', newline='\n') as f:
            f.write(t if t.endswith('\n') or not t else t + '\n')
    for n in sorted(arquivos):
        print('%-40s %8.1f KB' % (n, len(arquivos[n].encode('utf-8')) / 1024))
    print('ok: %d perfumes, %d relógios, %d hidratantes e body splash' % (num['total'], num['relogios'], len(d.outros)))


if __name__ == '__main__':
    main()
