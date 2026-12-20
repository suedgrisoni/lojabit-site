#!/usr/bin/env python3
"""As ~300 perguntas mais comuns sobre perfumes, respondidas ANTES pelo mordomo do concierge (pedido do Nevander, 20/12/2026).

Gera concierge/presets.json: {"v": 1, "q": [[grupo, pergunta], ...]}.
- O intermediário (Apps Script, função aquecerPresets) lê esta lista no commit publicado, pergunta cada uma à IA no modo mordomo
  e guarda a resposta na memória (aba "respostas"). Cliente que faz a mesma pergunta (com outras palavras, em outra ordem,
  "homem" ou "masculino"...) recebe na hora. Se um perfume indicado esgotar ou perder o frasco lacrado, a pergunta é refeita
  sozinha na próxima rodada.
- O site usa a lista para sugerir perguntas no concierge.
Para mudar: edite as listas abaixo e rode  python3 ferramentas/concierge_presets.py
"""
import json, os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PUB = [('masculino', 'masculino'), ('feminino', 'feminino')]
ESTILOS = ['fresco', 'doce', 'amadeirado', 'cítrico', 'aquático', 'floral', 'gourmand', 'de baunilha', 'oriental', 'especiado',
           'com oud', 'atalcado', 'almiscarado', 'frutado', 'de couro', 'com tabaco', 'aromático', 'verde', 'ambarado', 'com café']
SO_FEM = {'floral', 'frutado'}
SO_MASC = {'de couro', 'com tabaco', 'aromático'}

q = []
def add(g, t):
    if t not in [x[1] for x in q]:
        q.append([g, t])

# estilo x público (o pedido clássico: "perfume fresco masculino")
for e in ESTILOS:
    for nome, p in PUB:
        if (e in SO_FEM and p == 'masculino') or (e in SO_MASC and p == 'feminino'):
            continue
        add('Estilo', 'Perfume %s %s' % (e, p))
for e in ['fresco', 'doce', 'amadeirado', 'cítrico', 'com oud', 'de baunilha', 'almiscarado', 'aquático']:
    add('Estilo', 'Perfume %s compartilhável (unissex)' % e)

# ocasião x público
OCAS = ['para o dia a dia', 'para trabalhar', 'para a noite', 'para balada', 'para encontro', 'para casamento', 'para a academia',
        'para ir à igreja', 'para reunião de negócios', 'para usar no escritório', 'para festa', 'para viagem', 'para a praia',
        'para jantar romântico', 'para formatura', 'para entrevista de emprego', 'para final de semana', 'para usar de dia',
        'para um evento chique', 'para o Réveillon']
for o in OCAS:
    for _, p in PUB:
        add('Ocasião', 'Perfume %s %s' % (p, o))

# clima e estação
for c in ['para o calor', 'para o verão', 'para o inverno', 'para o frio', 'para o outono', 'para a primavera', 'para dias chuvosos', 'para o calor do Rio de Janeiro']:
    for _, p in PUB:
        add('Clima', 'Perfume %s %s' % (p, c))

# desempenho
for d in ['que dura o dia todo', 'que fixa muito', 'que projeta muito', 'com rastro marcante', 'discreto para ambiente fechado',
          'que fixa na roupa', 'que rende elogios', 'que chama atenção', 'mais elogiado', 'potente que dura mais de 10 horas']:
    for _, p in PUB:
        add('Desempenho', 'Perfume %s %s' % (p, d))

# sensação, imagem e apelidos
for s in ['com cheiro de banho tomado', 'com cheiro de rico', 'com cheiro de limpo', 'elegante e sofisticado', 'sedutor',
          'com cheiro de homem de sucesso' , 'misterioso', 'confortável e aconchegante', 'jovem e moderno', 'clássico e atemporal',
          'com cheiro de pele', 'marcante e intenso', 'leve e suave', 'exótico', 'luxuoso', 'sensual para a noite']:
    if 'homem' in s:
        add('Sensação', 'Perfume ' + s)
        continue
    for _, p in PUB:
        add('Sensação', 'Perfume %s %s' % (p, s))
for s in ['Perfume com cheiro de bebê', 'Perfume com cheiro de sabonete', 'Perfume com cheiro de mulher cheirosa',
          'Perfume feminino com cheiro de doce de padaria', 'Perfume feminino com cheiro de pistache', 'Perfume com cheiro de chocolate',
          'Perfume com cheiro de coco', 'Perfume com cheiro de rosas', 'Perfume com cheiro de lavanda', 'Perfume com cheiro de canela',
          'Perfume com cheiro de mar', 'Perfume com cheiro de chiclete', 'Perfume com cheiro de caramelo', 'Perfume com cheiro de mel',
          'Perfume com cheiro de couro', 'Perfume com cheiro de madeira', 'Perfume com cheiro de incenso', 'Perfume com cheiro de frutas vermelhas']:
    add('Sensação', s)

# os mais famosos e desejados
for t in ['Os perfumes masculinos mais vendidos do mundo', 'Os perfumes femininos mais vendidos do mundo', 'O melhor perfume masculino de todos os tempos',
          'O melhor perfume feminino de todos os tempos', 'Perfume masculino mais elogiado pelas mulheres', 'Perfume feminino mais elogiado pelos homens',
          'Perfumes masculinos clássicos que todo homem deveria ter', 'Perfumes femininos clássicos que toda mulher deveria ter',
          'Os perfumes árabes mais famosos', 'O melhor perfume árabe masculino', 'O melhor perfume árabe feminino', 'Perfume árabe que parece de grife',
          'Os perfumes de nicho mais desejados', 'Perfume de nicho masculino para começar', 'Perfume de nicho feminino para começar',
          'Perfume masculino que está em alta', 'Perfume feminino que está em alta', 'Perfumes virais do TikTok', 'Perfume com melhor custo-benefício masculino',
          'Perfume com melhor custo-benefício feminino', 'Perfume árabe barato e bom', 'Perfume importado masculino que vale a pena',
          'Perfume importado feminino que vale a pena', 'Perfume masculino para quem nunca teve perfume importado', 'Perfume feminino para quem nunca teve perfume importado',
          'Os perfumes árabes que mais duram', 'Perfumes árabes doces mais famosos', 'Perfumes árabes frescos mais famosos', 'Perfume árabe para o calor',
          'Perfume árabe para a noite', 'Perfume árabe compartilhável', 'Perfume masculino assinatura', 'Perfume feminino assinatura',
          'Perfume masculino versátil para qualquer ocasião', 'Perfume feminino versátil para qualquer ocasião']:
    add('Os mais desejados', t)

# perfil de quem usa
for t in ['Perfume para homem de 20 anos', 'Perfume para homem de 30 anos', 'Perfume para homem de 40 anos', 'Perfume para homem de 50 anos ou mais',
          'Perfume para mulher de 20 anos', 'Perfume para mulher de 30 anos', 'Perfume para mulher de 40 anos', 'Perfume para mulher de 50 anos ou mais',
          'Perfume para adolescente masculino', 'Perfume para adolescente feminino', 'Perfume masculino para advogado', 'Perfume feminino para advogada',
          'Perfume masculino para médico', 'Perfume feminino para médica', 'Perfume para executivo', 'Perfume para executiva',
          'Perfume para quem trabalha em hospital', 'Perfume para professor', 'Perfume para professora', 'Perfume para quem tem pele oleosa',
          'Perfume para quem tem pele seca', 'Perfume para quem não gosta de perfume doce', 'Perfume para quem não gosta de perfume forte',
          'Perfume para quem tem rinite (suave)', 'Perfume masculino para homem estiloso', 'Perfume feminino para mulher poderosa',
          'Perfume feminino para mulher romântica', 'Perfume masculino para homem romântico', 'Perfume para quem gosta de perfume diferente',
          'Perfume para colecionador']:
    add('Para quem', t)

# presente
for t in ['Presente de Natal para homem', 'Presente de Natal para mulher', 'Presente para namorado', 'Presente para namorada', 'Presente para marido',
          'Presente para esposa', 'Presente para mãe', 'Presente para pai', 'Presente para sogra', 'Presente para sogro', 'Presente para avó',
          'Presente para amiga', 'Presente para amigo', 'Presente para chefe', 'Presente de aniversário feminino', 'Presente de aniversário masculino',
          'Presente de Dia dos Namorados para ele', 'Presente de Dia dos Namorados para ela', 'Presente de Dia das Mães', 'Presente de Dia dos Pais',
          'Presente de amigo secreto até 200 reais', 'Presente para quem já tem muitos perfumes', 'Presente de luxo para ela', 'Presente de luxo para ele',
          'Presente para quem gosta de perfume doce', 'Presente para quem gosta de perfume fresco', 'Presente para adolescente', 'Presente de casamento',
          'Presente para quem eu não sei o gosto', 'Presente de formatura']:
    add('Presente', t)

# faixa de preço
for v in [150, 200, 300, 400, 500, 800, 1000]:
    for _, p in PUB:
        add('Valor', 'Melhor perfume %s até %d reais' % (p, v))

# lembra os famosos (o cliente cita o famoso que conhece)
for f in ['Sauvage', 'Bleu de Chanel', '212 VIP Black', 'Invictus', 'One Million', 'Eros', 'Le Male', 'Aventus', 'Acqua di Giò', 'Stronger With You',
          'Good Girl', 'La Vie Est Belle', 'Baccarat Rouge 540', 'Libre', 'Black Opium', 'Scandal', 'Angel', 'Olympéa', 'Fantasy', 'Delina',
          'Coco Mademoiselle', 'Light Blue', 'Kenzo Flower', 'Erba Pura', 'Tobacco Vanille', 'Spicebomb', 'Y', 'Dylan Blue', 'Lady Million', 'Paradoxe']:
    add('Parecidos com famosos', 'Perfume parecido com o %s' % f)

# dúvidas de compra que pedem indicação
for t in ['Perfume para usar todo dia sem enjoar', 'Primeiro perfume árabe para começar', 'Perfume para começar uma coleção masculina',
          'Perfume para começar uma coleção feminina', 'Trio de perfumes masculinos para dia, noite e trabalho', 'Trio de perfumes femininos para dia, noite e trabalho',
          'Perfume para usar por baixo de outro (camadas)', 'Perfume casal (combina com os dois)', 'Perfume para dormir', 'Perfume que lembra infância',
          'Perfume com cheiro de viagem', 'Perfume com cheiro de natureza', 'Perfume que não incomoda ninguém', 'Perfume que as pessoas perguntam o nome',
          'Perfume masculino com cheiro caro', 'Perfume feminino com cheiro caro']:
    add('Dúvidas', t)

if __name__ == '__main__':
    out = os.path.join(RAIZ, 'concierge', 'presets.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump({'v': 1, 'q': q}, f, ensure_ascii=False, separators=(',', ':'))
    print('presets.json: %d perguntas' % len(q))
