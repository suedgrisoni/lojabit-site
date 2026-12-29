#!/usr/bin/env python3
"""Grava no padrão da loja as páginas de kit que estavam com texto antigo (nome, descrição e SEO; nada de preço, link, foto ou estoque).
Uso: python3 ferramentas/kits_paginas.py --mostrar ID | --gravar [ID ...]      Cópia do produto antigo em ~/backup-refazer."""
import json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import guias_produtos as GP
from refazer import FORA
L = 'https://www.lojabit.com/'
A = lambda t, u: '<a href="%s%s"><strong>%s</strong></a>' % (L, u, t)
H = lambda t: '\n<h3>%s</h3>\n\n' % t
P = lambda t: '<p>%s</p>\n' % t
U = lambda v: '<ul>\n%s\n</ul>\n' % '\n'.join('\t<li>%s</li>' % (i if isinstance(i, str) else '<strong>%s:</strong> %s' % i) for i in v)
PQ = ['Perfume original, de distribuidores oficiais e de importação própria.',
      'Frete grátis em compras acima de R$ 200 para o Sudeste e acima de R$ 400 para as demais regiões. Envio por Correios (PAC e SEDEX), J&amp;T e transportadoras, com o código de rastreio também no WhatsApp.',
      'Retirada na loja em Volta Redonda (RJ) e entrega por motoboy em Volta Redonda e Barra Mansa; nas outras cidades vizinhas, Sedex.', 'Se quiser, enviamos foto ou vídeo do seu produto antes do envio.']
LAT = '<a href="%slattafa">Lattafa</a>' % L

K = {
 '400989449': {
  'nome': 'Kit Perfume Árabe Lattafa Asad Collection 4x25ml Eau de Parfum',
  't': 'Kit Asad Collection Lattafa 4x25ml | Perfume Árabe do Leão',
  'd': 'Kit Asad Collection Lattafa original: Asad, Zanzibar, Bourbon e Elixir em frascos de 25ml. Tabaco, água de coco, cacau e baunilha. Ótimo para presente.',
  'h2': 'Kit Asad Collection: os quatro leões da Lattafa em frascos de 25 ml',
  'i': 'Asad quer dizer leão em árabe, e o <strong>Kit Perfume Árabe Lattafa Asad Collection 4x25ml Eau de Parfum</strong> põe quatro deles na mesma caixa. São o Asad tradicional, o Zanzibar, o Bourbon e o Elixir, todos da %s, em frascos de 25 ml com spray. Dá para levar um para o trabalho, outro para a viagem e deixar o mais quente para a noite.' % LAT,
  'r': [('O que é', 'kit com 4 Eaux de Parfum de 25 ml da Lattafa (Emirados Árabes Unidos), apresentados como masculinos.'), ('Conhecido como', 'kit do perfume do leão.'), ('Fixação e projeção', 'boa fixação nos quatro; Asad, Bourbon e Elixir projetam mais, e o Zanzibar é o mais leve.'), ('Quando usar', 'Zanzibar de dia e no calor; Asad, Bourbon e Elixir à noite e no frio.'), ('Na @LOJABIT', 'original, em caixa pronta para presente.')],
  's': 'São quatro temperamentos do mesmo bicho. O Asad é noite fria, tabaco e café. O Zanzibar tirou férias: água de coco, lavanda e pele salgada. O Bourbon senta no sofá com cacau e baunilha. O Elixir chega de surpresa, com açafrão, flor de tabaco e resina quente.',
  'l': [(A('Asad', 'perfume-arabe-asad-eau-de-parfum-100ml-lattafa') + ' (2021)', 'pimenta-preta, tabaco e abacaxi, com café, patchouli e íris, sobre baunilha, âmbar e benjoim. Quente, especiado e marcante.'),
        (A('Asad Zanzibar', 'perfume-arabe-lattafa-asad-zanzibar') + ' (2024)', 'lavanda e pimenta-do-reino, água de coco, íris e sal, sobre baunilha e incenso. Cremoso e com clima de praia.'),
        (A('Asad Bourbon', 'perfume-arabe-asad-bourbon-100ml-lattafa-eau-de-parfum') + ' (2025)', 'lavanda, ameixa-mirabela e pimenta-rosa, com cacau, noz-moscada e davana, sobre baunilha-bourbon, âmbar e vetiver. Doce, escuro e aveludado.'),
        (A('Asad Elixir', 'perfume-arabe-asad-elixir-100ml-lattafa-eau-de-parfum') + ' (2025)', 'pimenta-rosa, açafrão e toranja, flor de tabaco e baunilha, sobre âmbar, olíbano e patchouli. O mais resinoso dos quatro.')],
  'p': 'O Asad tradicional é o mais comentado como parecido com o Sauvage Elixir, da Dior, pelo jeito especiado e escuro. Quer se aprofundar? Veja a página de <a href="%sperfumes-parecidos-com-asad">perfumes parecidos com Asad</a> e a de <a href="%sperfumes-parecidos-com-asad-bourbon">perfumes parecidos com Asad Bourbon</a>.' % (L, L),
  'q': 'De dia, no calor e em viagem de praia, o Zanzibar. No escritório com ar-condicionado, o Asad com uma borrifada só. Para jantares, encontros e festas no frio, Bourbon e Elixir. Os 25 ml cabem na mochila e na mala de mão.',
  'f': [('Marca', 'Lattafa (Emirados Árabes Unidos)'), ('Composição do kit', 'Asad, Asad Zanzibar, Asad Bourbon e Asad Elixir'), ('Perfumistas', 'Fanny Bal (Zanzibar) e Jean-Louis Sieuzac (Bourbon); os outros não são divulgados pela marca'), ('Família olfativa', 'oriental especiada e aromática'), ('Acordes principais', 'especiado, baunilha, tabaco, ambarado e aromático'), ('Concentração', 'Eau de Parfum'), ('Para quem', 'os quatro são apresentados como masculinos; quem gosta de baunilha com especiarias também aproveita'), ('Volume', '4 frascos de 25 ml (100 ml no total)')],
  'a': [('Quais perfumes vêm no kit Asad Collection?', 'Asad, Asad Zanzibar, Asad Bourbon e Asad Elixir, cada um em frasco de 25 ml com spray.'), ('Qual Asad é o mais forte?', 'O Asad tradicional e o Elixir são os mais marcantes. O Zanzibar é o mais leve e o melhor para o calor.'), ('O kit Asad é um bom presente?', 'É. Vem em caixa com visor e resolve a dúvida de quem não sabe qual Asad escolher.')]},
 '400989489': {
  'nome': 'Kit Perfume Árabe Lattafa Yara Collection 4x25ml Eau de Parfum',
  't': 'Kit Yara Collection Lattafa 4x25ml | Perfume Árabe Feminino',
  'd': 'Kit Yara Collection Lattafa original: Yara, Yara Moi, Yara Tous e Yara Candy em frascos de 25ml. Baunilha, manga, caramelo e morango para presentear.',
  'h2': 'Kit Yara Collection 4x25 ml: as quatro Yaras em tamanho de bolsa',
  'i': 'Rosa, branco, laranja e vermelho: cada cor desta caixa é uma Yara. O <strong>Kit Perfume Árabe Lattafa Yara Collection 4x25ml Eau de Parfum</strong> traz a original e as versões Moi, Tous e Candy, da %s, em frascos de 25 ml. É cinco vezes mais perfume que o kit de miniaturas de 5 ml, então dá para usar de verdade, no dia a dia.' % LAT,
  'r': [('O que é', 'kit com 4 Eaux de Parfum de 25 ml da Lattafa (Emirados Árabes Unidos), classificados como femininos.'), ('Fixação e projeção', 'fixação moderada a boa; por serem doces, os quatro aparecem bem com poucas borrifadas.'), ('Quando usar', 'Yara e Yara Moi no dia a dia; Yara Tous e Yara Candy no calor, em passeios e festas.'), ('Na @LOJABIT', 'original, em caixa pronta para presente.')],
  's': 'A Yara original é milk-shake cor-de-rosa, cremosa e fofa. A Moi vestiu branco e pôs caramelo com flores. A Tous foi para a praia com manga, coco e maracujá. A Candy abriu um saquinho de bala de morango. Todas doces, nenhuma igual.',
  'l': [(A('Yara', 'perfumes-arabe-lattafa-yara-100ml-eau-de-parfum') + ' (2020)', 'orquídea, heliotrópio e tangerina, com frutas tropicais e acorde gourmand, sobre baunilha, sândalo e almíscar. A mais famosa da família.'),
        ('Yara Moi (2022)', 'flores brancas, caramelo quente e âmbar, sobre madeiras e patchouli. A mais elegante.'),
        (A('Yara Tous', 'perfumes-arabes-yara-tous-100ml-eau-de-parfum-lattafa') + ' (2023)', 'manga, coco e maracujá, com jasmim e flor de laranjeira, sobre baunilha, almíscar e cashmeran. A mais tropical.'),
        (A('Yara Candy', 'perfume-arabe-yara-candy-100ml-lattafa-eau-de-parfum') + ' (2024)', 'groselha-preta e tangerina-verde, bala de morango e gardênia, sobre baunilha, âmbar e sândalo. A mais brincalhona.')],
  'p': 'Para comparar com outros perfumes cremosos e frutados, veja a página de <a href="%sperfumes-parecidos-com-yara">perfumes parecidos com Yara</a>. Quem gosta da Yara Moi, mais floral, pode ver também o J\'adore, da Dior, e quem prefere a Candy vai gostar do Eclaire, da mesma Lattafa, mais lácteo.' % L,
  'q': 'Trabalho e faculdade pedem Yara ou Yara Moi. Praia, piscina e almoço de domingo combinam com Tous. Festa, cinema e aniversário são da Candy. Também vale misturar: Yara com Tous deixa a manga mais cremosa.',
  'f': [('Marca', 'Lattafa (Emirados Árabes Unidos)'), ('Composição do kit', 'Yara, Yara Moi, Yara Tous e Yara Candy'), ('Perfumista', 'não divulgado pela marca'), ('Família olfativa', 'oriental baunilha, floral frutada e gourmand'), ('Acordes principais', 'doce, baunilha, frutado, tropical, floral branco e atalcado'), ('Concentração', 'Eau de Parfum'), ('Para quem', 'as quatro são classificadas como femininas; agradam a quem gosta de perfumes doces e macios'), ('Volume', '4 frascos de 25 ml (100 ml no total)')],
  'a': [('Quais perfumes vêm no kit Yara Collection de 25 ml?', 'Yara, Yara Moi, Yara Tous e Yara Candy, cada um em frasco de 25 ml com spray.'), ('Qual a diferença para o kit de 5 ml?', 'As fragrâncias são as mesmas. O de 5 ml serve para conhecer; o de 25 ml dá para usar por semanas e levar na bolsa.'), ('Qual Yara é a mais doce?', 'A Yara Candy, de bala de morango com baunilha. A menos doce é a Yara Moi, mais floral.')]},
 '369991213': {
  'nome': 'Kit Perfume Árabe Afnan Turathi Blue 90ml Eau de Parfum com Gel de Banho e Pós-Barba',
  't': 'Kit Turathi Blue Afnan 90ml com Gel de Banho e Pós-Barba',
  'd': 'Kit Afnan Turathi Blue original: perfume 90ml, gel de banho e bálsamo pós-barba. Cítrico, amadeirado e fresco, em caixa pronta para presente.',
  'h2': 'Kit Turathi Blue: banho, barba e perfume com o mesmo cheiro azul',
  'i': 'Turathi significa "minha herança", e o frasco azul com moldura de palácio é um dos mais bonitos da <a href="%safnan">Afnan</a>. O <strong>Kit Perfume Árabe Afnan Turathi Blue 90ml Eau de Parfum com Gel de Banho e Pós-Barba</strong> junta o perfume de 90 ml a dois produtos de cuidado da mesma linha, numa caixa azul-marinho que já serve de embrulho.' % L,
  'r': [('O que é', 'kit masculino da Afnan (Emirados Árabes Unidos) com Eau de Parfum, gel de banho e bálsamo pós-barba.'), ('Estilo', 'cítrico, ambarado e amadeirado, com cara de limpeza.'), ('Quando usar', 'o ano todo, com destaque para o calor e para o trabalho.'), ('Na @LOJABIT', 'original, em caixa pronta para presente.')],
  'l0': 'O que vem no kit',
  's': 'É aquela sensação de sair do banho e vestir camisa nova. A tangerina com bergamota brilha, o âmbar com madeira deixa a pele morna, e o almíscar com patchouli segura um rastro limpo, de homem arrumado.',
  'l': [(A('Perfume Turathi Blue', 'perfume-arabe-armaf-turathi-eau-de-parfum-90ml') + ' 90 ml', 'Eau de Parfum de 2021, cítrico na saída, ambarado no meio e almiscarado no fim.'),
        ('Energizing Shower Gel 100 ml', 'gel de banho energizante, com a fragrância da linha.'),
        ('Soothing After Shave Balm 100 ml', 'bálsamo calmante para passar depois de fazer a barba.')],
  'n': [('Notas de topo', 'bergamota e tangerina'), ('Notas de coração', 'âmbar e notas amadeiradas'), ('Notas de fundo', 'almíscar, especiarias e patchouli')],
  'p': 'O Turathi Blue agrada a quem gosta de cítrico elegante, na linha do Tygar, da Bvlgari: veja a página de <a href="%sperfumes-parecidos-com-tygar">perfumes parecidos com Tygar</a>. Na mesma Afnan, o Supremacy Not Only Intense é mais frutado e denso, e o 9 PM, mais doce e noturno.' % L,
  'q': 'Comece pelo gel no banho, passe o bálsamo depois da barba e termine com o perfume no pescoço e nos pulsos. Cada etapa deixa uma camada, e o cheiro rende mais. Fica ótimo para trabalho, almoços, viagens e datas como Dia dos Pais e aniversário.',
  'f': [('Marca', 'Afnan (Emirados Árabes Unidos)'), ('Conteúdo', 'perfume de 90 ml, gel de banho e bálsamo pós-barba'), ('Perfumista', 'Imran Fazlani, fundador da Afnan'), ('Lançamento do perfume', '2021'), ('Família olfativa', 'aromático aquático'), ('Acordes principais', 'cítrico, ambarado, amadeirado e almiscarado'), ('Concentração do perfume', 'Eau de Parfum'), ('Para quem', 'apresentado como masculino')],
  'a': [('O perfume do kit é o mesmo vendido separado?', 'Sim. É o Turathi Blue de 90 ml, acompanhado do gel de banho e do pós-barba.'), ('Em que ordem usar os produtos?', 'Gel no banho, bálsamo depois da barba e perfume por último.'), ('O kit Turathi serve para presente?', 'Serve. A caixa azul já vem pronta e reúne a rotina completa.')]},
}


def monta(k):
    curto = {'400989449': 'kit Asad Collection', '400989489': 'kit Yara Collection', '369991213': 'kit Turathi Blue'}[k]; x = K[k]
    d = '<h2>%s</h2>\n\n' % x['h2'] + P(x['i']) + H('Em resumo') + U(x['r']) + H('Qual é a sensação do %s?' % curto) + P(x['s']) + H(x.get('l0', 'Os perfumes do kit')) + U(x['l'])
    if 'n' in x: d += H('Pirâmide olfativa') + U(x['n'])
    d += H('Com que perfumes o kit parece?') + P(x['p']) + H('Quando usar') + P(x['q']) + H('Ficha técnica') + U(x['f'])
    d += H('Perguntas frequentes') + '\n'.join('<p><strong>%s</strong><br />\n%s</p>\n' % q for q in x['a']) + H('Por que comprar na @LOJABIT') + U(PQ)
    m = FORA.search(__import__('re').sub('<[^>]+>', ' ', d))
    if m: sys.exit('%s: palavra a evitar (%s)' % (k, m.group(0)))
    return d


if __name__ == '__main__':
    a = sys.argv[1:]; ids = [i for i in a if i.isdigit()] or list(K)
    if '--gravar' not in a:
        for i in ids: print(K[i]['nome'], len(K[i]['t']), len(K[i]['d'])); print(monta(i))
        sys.exit()
    req = GP._api(); bk = os.path.expanduser('~/backup-refazer'); os.makedirs(bk, exist_ok=True)
    for i in ids:
        p = json.loads(req('GET', '/produto/' + i)[1]); x = K[i]
        if p.get('removido'): print(i, 'excluído no painel'); continue
        if not os.path.exists(os.path.join(bk, i + '.json')): json.dump(p, open(os.path.join(bk, i + '.json'), 'w'), ensure_ascii=False)
        c, _ = req('PUT', '/produto/' + i, {'nome': x['nome'], 'descricao_completa': monta(i)}); c2, _ = req('PUT', '/seo/' + str(p['seo']).rstrip('/').split('/')[-1], {'title': x['t'], 'description': x['d']})
        q = json.loads(req('GET', '/produto/' + i)[1]); print(i, x['nome'], '|', 'ok' if q['nome'] == x['nome'] and 'Em resumo' in q['descricao_completa'] and q['url'] == p['url'] else 'ERRO %s' % c, '| seo', c2, flush=True)
