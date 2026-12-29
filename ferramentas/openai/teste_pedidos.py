#!/usr/bin/env python3
"""Teste do pedidos.py com dados inventados. Não fala com a Loja Integrada nem com a OpenAI.

Uso:  python3 ferramentas/openai/teste_pedidos.py
"""
import datetime as dt
import hashlib
import io
import json
import os
import sys
import tempfile
import contextlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pedidos as P

AGORA = dt.datetime(2026, 12, 29, 15, 30, tzinfo=dt.timezone.utc)  # 12h30 em Brasília
P.agora = lambda: AGORA
P.time.sleep = lambda s: None


def sit(codigo, aprovado=True, cancelado=False):
    return {'codigo': codigo, 'aprovado': aprovado, 'cancelado': cancelado}


def pedido(numero, criado, situacao, email='Maria.Silva@Exemplo.com ', cel='24999990000', nome='Maria da Silva', total='235.45'):
    return {'numero': numero, 'data_criacao': criado, 'situacao': situacao, 'valor_total': total, 'valor_subtotal': '269.70',
            'utm_campaign': 'catalogo_chatgpt',
            'cliente': {'id': 1, 'nome': nome, 'email': email, 'telefone_celular': cel, 'telefone_principal': None, 'cpf': '00000000000'},
            'endereco_entrega': {'cidade': ' Volta Redonda ', 'estado': 'rj', 'cep': '27251-000', 'pais': 'Brasil', 'endereco': 'Rua Tal', 'cpf': '00000000000'},
            'itens': [{'sku': 'A4SHPC9SE-5ml', 'nome': 'Decant X', 'quantidade': '2.000', 'preco_venda': '39.9000', 'preco_custo': '10.0'},
                      {'sku': 'B1-100ml', 'nome': 'Frasco Y', 'quantidade': '1.000', 'preco_venda': '189.90'}]}


class Mundo:
    """Loja Integrada e OpenAI de mentira."""

    def __init__(self, pedidos_):
        self.pedidos = {p['numero']: p for p in pedidos_}
        self.oai = []            # corpos recebidos
        self.oai_resposta = lambda corpo: (200, '{}')
        self.li_codigo = 200
        self.detalhe_ruim = set()
        self.chamadas_li = 0
        P.http = self.http

    def http(self, metodo, url, cab, corpo=None, tentativas=4, pausa=5):
        if url.startswith(P.LI):
            self.chamadas_li += 1
            assert cab['Authorization'] == 'Basic TOKEN-LI'
            if self.li_codigo != 200:
                return self.li_codigo, ''
            if '/pedido/search/' in url:
                off = int(url.split('offset=')[1].split('&')[0])
                todos = sorted(self.pedidos.values(), key=lambda p: -p['numero'])
                resumo = [{k: p[k] for k in ('numero', 'data_criacao', 'situacao', 'utm_campaign', 'valor_total')} for p in todos[off:off + 50]]
                return 200, json.dumps({'meta': {}, 'objects': resumo})
            n = int(url.rsplit('/', 1)[1])
            if n in self.detalhe_ruim:
                return 500, ''
            return 200, json.dumps(self.pedidos[n])
        assert url == P.OAI + '?pid=' + P.PIXEL and metodo == 'POST'
        assert cab['Authorization'] == 'Bearer CHAVE-OAI'
        c = json.loads(corpo.decode('utf-8'))
        self.oai.append(c)
        return self.oai_resposta(c)


def rodar(pasta, **k):
    return P.rodar(pasta, token='TOKEN-LI', chave='CHAVE-OAI', **k)


n = 0


def caso(nome, f):
    global n
    f()
    n += 1
    print('ok  ' + nome)


def t_normalizacao():
    assert P.norm_email('  Maria.Silva@Exemplo.COM ') == 'maria.silva@exemplo.com'
    assert P.norm_email('sem-arroba') == '' and P.norm_email(None) == '' and P.norm_email('a@b') == ''
    assert P.norm_fone('24999990000') == '5524999990000'
    assert P.norm_fone('(24) 99999-0000') == '5524999990000'
    assert P.norm_fone('+55 24 99999-0000') == '5524999990000'
    assert P.norm_fone('024999990000') == '5524999990000'
    assert P.norm_fone('2433334444') == '552433334444'
    # a loja só vende no Brasil: 10 ou 11 dígitos é sempre DDD + número, e recebe o 55 na frente
    assert P.norm_fone('+1 (415) 555-2671') == '5514155552671'
    assert P.norm_fone('+351 912 345 678') == '351912345678'
    assert P.norm_fone('999990000') == '' and P.norm_fone('') == '' and P.norm_fone(None) == '' and P.norm_fone('5524') == ''
    assert P.norm_nome("O'Connor") == 'oconnor' and P.norm_nome('Mary Jane') == 'maryjane' and P.norm_nome('José') == 'josé'
    assert P.centavos('235.45') == 23545 and P.centavos('39.9000') == 3990 and P.centavos('abc') == 0 and P.centavos('-5') == 0
    assert P.centavos('0.07') == 7 and P.centavos('1114.86') == 111486
    # exemplo de nome da documentação da OpenAI (sha256 de "oconnor")
    assert P.sha('oconnor') == hashlib.sha256(b'oconnor').hexdigest()


def t_montar():
    ev = P.montar(pedido(5001, '2026-12-29T10:11:48.210493', sit('pedido_pago')))
    assert ev['id'] == 'pedido_5001' and ev['type'] == 'order_created' and ev['action_source'] == 'web'
    assert ev['source_url'] == 'https://www.lojabit.com/'
    esperado = int(dt.datetime(2026, 12, 29, 13, 11, 48, 210493, tzinfo=dt.timezone.utc).timestamp() * 1000)
    assert ev['timestamp_ms'] == esperado, (ev['timestamp_ms'], esperado)
    assert ev['data'] == {'type': 'contents', 'amount': 23545, 'currency': 'BRL', 'contents': [
        {'content_type': 'product', 'quantity': 2, 'id': 'A4SHPC9SE-5ml', 'name': 'Decant X', 'amount': 3990, 'currency': 'BRL'},
        {'content_type': 'product', 'quantity': 1, 'id': 'B1-100ml', 'name': 'Frasco Y', 'amount': 18990, 'currency': 'BRL'}]}
    u = ev['user']
    assert u['emails_sha256'] == [hashlib.sha256(b'maria.silva@exemplo.com').hexdigest()]
    assert u['phone_numbers_sha256'] == [hashlib.sha256(b'5524999990000').hexdigest()]
    assert u['first_names_sha256'] == [hashlib.sha256(b'maria').hexdigest()]
    assert u['last_names_sha256'] == [hashlib.sha256(b'silva').hexdigest()]
    assert u['cities'] == ['Volta Redonda'] and u['regions'] == ['RJ'] and u['postal_codes'] == ['27251000'] and u['countries'] == ['BR']
    assert P.conferir(ev) == []
    txt = json.dumps(ev)
    for puro in ('Maria', 'Silva', 'exemplo.com', '24999990000', '00000000000', 'Rua Tal', 'preco_custo'):
        assert puro not in txt, puro  # nada puro do cliente, nem CPF, endereço ou custo
    # cliente sem dados e pedido sem itens ainda vira evento válido
    vazio = pedido(5002, '2026-12-29T09:00:00', sit('pedido_pago'), email='', cel='', nome='')
    vazio['itens'] = []
    vazio['endereco_entrega'] = None
    ev2 = P.montar(vazio)
    assert 'emails_sha256' not in ev2['user'] and ev2['user'] == {'countries': ['BR']} and 'contents' not in ev2['data']
    assert P.conferir(ev2) == []
    assert P.montar({'numero': None}) is None and P.montar({'numero': 1, 'data_criacao': 'ontem'}) is None


def t_pago():
    for cod in ('pedido_pago', 'pronto_para_retirada', 'pedido_enviado', 'pedido_entregue', 'faturado', 'pedido_em_separacao'):
        assert P.pago(sit(cod)), cod
    assert not P.pago(sit('pedido_cancelado', aprovado=False, cancelado=True))
    assert not P.pago(sit('aguardando_pagamento', aprovado=False))
    for cod in ('pagamento_devolvido_sem_retorno', 'pedido_chargeback', 'pagamento_em_disputa'):
        assert not P.pago(sit(cod)), cod  # a API marca como aprovado, mas não é venda
    assert not P.pago(None) and not P.pago({})


def base():
    return [
        pedido(5010, '2026-12-29T11:50:00', sit('pedido_pago')),
        pedido(5009, '2026-12-29T09:00:00', sit('pedido_cancelado', aprovado=False, cancelado=True)),
        pedido(5008, '2026-12-28T22:10:00', sit('aguardando_pagamento', aprovado=False)),
        pedido(5007, '2026-12-27T15:00:00', sit('pedido_enviado'), email='joao@exemplo.com', cel='(11) 98888-7777', nome='João Souza'),
        pedido(5006, '2026-12-26T08:00:00', sit('pedido_chargeback')),
        pedido(5005, '2026-12-23T10:00:00', sit('pedido_entregue')),
        pedido(5004, '2026-12-22T12:00:00', sit('pedido_entregue')),   # passou dos 7 dias
        pedido(5003, '2026-12-01T12:00:00', sit('pedido_entregue')),
    ]


def t_rodada_normal():
    with tempfile.TemporaryDirectory() as pasta:
        m = Mundo(base())
        mudou, msg, cod = rodar(pasta)
        assert (mudou, cod) == (True, 0) and msg == 'Rodada concluída: novidades enviadas.', msg
        assert len(m.oai) == 1 and m.oai[0]['validate_only'] is False
        assert [e['id'] for e in m.oai[0]['events']] == ['pedido_5010', 'pedido_5007', 'pedido_5005']
        assert all(P.conferir(e) == [] for e in m.oai[0]['events'])
        est = json.load(open(os.path.join(pasta, 'estado.json')))
        assert sorted(est['enviados']) == ['5005', '5007', '5010']
        # segunda rodada: nada novo, nenhuma chamada à OpenAI e nenhum detalhe de pedido relido
        antes = m.chamadas_li
        assert rodar(pasta) == (False, 'Rodada concluída: sem novidades.', 0)
        assert len(m.oai) == 1 and m.chamadas_li - antes == 1
        # o Pix do 5008 foi pago depois: entra na rodada seguinte, com a data em que o pedido foi feito
        m.pedidos[5008]['situacao'] = sit('pedido_pago')
        assert rodar(pasta)[0] is True
        assert [e['id'] for e in m.oai[1]['events']] == ['pedido_5008']
        assert m.oai[1]['events'][0]['timestamp_ms'] == int(dt.datetime(2026, 12, 29, 1, 10, tzinfo=dt.timezone.utc).timestamp() * 1000)


def t_estado_perdido():
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        m = Mundo(base())
        rodar(a)
        rodar(b)  # estado novo: reenvia com os mesmos ids, e a OpenAI descarta a repetição
        assert [e['id'] for e in m.oai[0]['events']] == [e['id'] for e in m.oai[1]['events']]
        open(os.path.join(a, 'estado.json'), 'w').write('{quebrado')
        assert rodar(a)[2] == 0  # arquivo estragado não derruba a rodada


def t_lote_com_evento_ruim():
    with tempfile.TemporaryDirectory() as pasta:
        m = Mundo(base())
        m.oai_resposta = lambda c: (400, 'invalid event pedido_5007 for maria.silva@exemplo.com 5524999990000 ' + 'a' * 64) if any(e['id'] == 'pedido_5007' for e in c['events']) else (200, '{}')
        mudou, msg, cod = rodar(pasta)
        assert mudou and cod == 1 and 'HTTP 400' in msg
        assert 'exemplo.com' not in msg and '5524999990000' not in msg and 'aaaaaaaa' not in msg and '5007' not in msg, msg
        est = json.load(open(os.path.join(pasta, 'estado.json')))
        assert sorted(est['enviados']) == ['5005', '5010'] and est['falhas'] == {'5007': 1}
        assert len(m.oai) == 4  # o lote e depois um por um
        for _ in range(10):
            rodar(pasta)
        est = json.load(open(os.path.join(pasta, 'estado.json')))
        assert est['falhas']['5007'] == P.MAX_FALHAS  # desiste depois de algumas tentativas
        antes = len(m.oai)
        assert rodar(pasta) == (False, 'Rodada concluída: sem novidades.', 0) and len(m.oai) == antes


def t_queda_passageira():
    with tempfile.TemporaryDirectory() as pasta:
        m = Mundo(base())
        m.oai_resposta = lambda c: (503, 'fora do ar')
        mudou, msg, cod = rodar(pasta)
        assert cod == 0 and 'HTTP 503' in msg
        est = json.load(open(os.path.join(pasta, 'estado.json')))
        assert est['enviados'] == {} and est['falhas'] == {}
        m.oai_resposta = lambda c: (200, '{}')
        assert rodar(pasta) == (True, 'Rodada concluída: novidades enviadas.', 0)


def t_chaves_recusadas():
    with tempfile.TemporaryDirectory() as pasta:
        m = Mundo(base())
        m.oai_resposta = lambda c: (401, 'unauthorized')
        try:
            rodar(pasta)
            assert False
        except P.Erro as e:
            assert e.grave and 'OpenAI' in str(e)
        assert not os.path.exists(os.path.join(pasta, 'estado.json'))
        m.li_codigo = 401
        try:
            rodar(pasta)
            assert False
        except P.Erro as e:
            assert e.grave and 'Loja Integrada' in str(e)
        m.li_codigo = 502
        try:
            rodar(pasta)
            assert False
        except P.Erro as e:
            assert not e.grave


def t_validar_e_seco():
    with tempfile.TemporaryDirectory() as pasta:
        m = Mundo(base())
        mudou, msg, cod = rodar(pasta, validar=True)
        assert (mudou, cod) == (False, 0) and msg.startswith('Validação: a OpenAI aceitou'), msg
        assert m.oai[0]['validate_only'] is True and not os.path.exists(os.path.join(pasta, 'estado.json'))
        m.oai_resposta = lambda c: (400, 'bad')
        assert rodar(pasta, validar=True)[2] == 1 and not os.path.exists(os.path.join(pasta, 'estado.json'))
        antes = len(m.oai)
        assert P.rodar(pasta, seco=True, token='TOKEN-LI', chave='')[1].startswith('Rodada de conferência')
        assert len(m.oai) == antes


def t_sem_chaves():
    with tempfile.TemporaryDirectory() as pasta:
        m = Mundo(base())
        assert P.rodar(pasta, token='', chave='x') == (False, 'Chaves ainda não cadastradas: nada a fazer.', 0)
        assert P.rodar(pasta, token='TOKEN-LI', chave='') == (False, 'Chaves ainda não cadastradas: nada a fazer.', 0)
        assert m.chamadas_li == 0 and m.oai == []


def t_detalhe_fora_do_ar():
    with tempfile.TemporaryDirectory() as pasta:
        m = Mundo(base())
        m.detalhe_ruim = {5007}
        assert rodar(pasta)[0] is True
        assert [e['id'] for e in m.oai[0]['events']] == ['pedido_5010', 'pedido_5005']
        m.detalhe_ruim = set()
        rodar(pasta)
        assert [e['id'] for e in m.oai[1]['events']] == ['pedido_5007']


def t_muitos_pedidos_e_paginas():
    with tempfile.TemporaryDirectory() as pasta:
        muitos = [pedido(7000 + i, '2026-12-28T10:00:00', sit('pedido_pago')) for i in range(230)] + [pedido(6000 + i, '2026-12-10T10:00:00', sit('pedido_pago')) for i in range(120)]
        m = Mundo(muitos)
        assert rodar(pasta)[0] is True
        assert [len(c['events']) for c in m.oai] == [200, 30]
        assert len(json.load(open(os.path.join(pasta, 'estado.json')))['enviados']) == 230


def t_estado_antigo_some():
    with tempfile.TemporaryDirectory() as pasta:
        json.dump({'versao': 1, 'enviados': {'10': '2026-11-01', '11': '2026-12-20'}, 'falhas': {'11': 2, '12': 1}}, open(os.path.join(pasta, 'estado.json'), 'w'))
        Mundo(base())
        rodar(pasta)
        est = json.load(open(os.path.join(pasta, 'estado.json')))
        assert '10' not in est['enviados'] and '11' in est['enviados'] and est['falhas'] == {'12': 1}


def t_conferir_pega_erro():
    ev = P.montar(pedido(5001, '2026-12-29T10:11:48', sit('pedido_pago')))
    for mexe, esperado in ((lambda e: e.__setitem__('extra', 1), 'campo a mais no evento'),
                           (lambda e: e['data'].__setitem__('amount', 12.5), 'valor'),
                           (lambda e: e['user'].__setitem__('emails_sha256', ['maria@exemplo.com']), 'embaralhamento emails_sha256'),
                           (lambda e: e['user'].__setitem__('cities', ['a', 'b', 'c', 'd']), 'lista cities'),
                           (lambda e: e.__setitem__('timestamp_ms', e['timestamp_ms'] - 8 * 86400000), 'data fora da janela'),
                           (lambda e: e['data']['contents'][0].__setitem__('quantity', '2'), 'item')):
        c = json.loads(json.dumps(ev))
        mexe(c)
        assert esperado in P.conferir(c), (esperado, P.conferir(c))


def t_saida_publica():
    """O que vai para o registro público não leva número de pedido, quantidade, valor nem dado de cliente."""
    with tempfile.TemporaryDirectory() as pasta:
        m = Mundo(base())
        buf = io.StringIO()
        os.environ['LI_TOKEN'], os.environ['OPENAI_ADS_KEY'] = 'TOKEN-LI', 'CHAVE-OAI'
        argv = sys.argv
        for extra in ([], [], ['--validar'], ['--seco']):
            sys.argv = ['pedidos.py', '--estado', pasta] + extra
            with contextlib.redirect_stdout(buf):
                try:
                    P.main()
                except SystemExit as e:
                    assert e.code == 0
        sys.argv = argv
        del os.environ['LI_TOKEN'], os.environ['OPENAI_ADS_KEY']
        txt = buf.getvalue()
        assert txt.count('\n') == 4, txt
        import re
        assert not re.search(r'\d', txt.replace('SHA-256', '')), txt
        for puro in ('TOKEN', 'CHAVE', 'exemplo', 'Maria', 'pedido_'):
            assert puro not in txt


for nome, f in list(globals().items()):
    if nome.startswith('t_'):
        caso(nome[2:].replace('_', ' '), f)
print('%d casos passaram' % n)
# o exemplo de telefone da documentação da OpenAI: "+1 (415) 555-2671" vira "14155552671" e este é o SHA-256 publicado
assert P.sha('14155552671') == '758fbf68945f21c416814c539ab578876c8d98fb69e6da692def92cd52417fe0'
print('embaralhamento confere com o exemplo de telefone da documentação da OpenAI')
