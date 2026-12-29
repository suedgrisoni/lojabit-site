#!/usr/bin/env python3
"""Manda os pedidos pagos do site (Loja Integrada) para a OpenAI Ads, pela API de conversões (29/12/2026).

Por que existe: a Loja Integrada não deixa colocar script nas páginas de checkout e de pedido finalizado,
então o pixel da OpenAI no site só enxerga página, produto e carrinho. O pedido vai por aqui, pelo servidor.

O que faz a cada rodada:
  1. lê na API da Loja Integrada os pedidos criados nos últimos 7 dias (limite da OpenAI para a data do evento);
  2. separa os que estão pagos (situação aprovada, sem cancelamento, devolução, disputa ou chargeback);
  3. manda cada pedido novo como "order_created" (evento "Pedido no site" na OpenAI), com o valor, os itens e os dados
     do cliente EMBARALHADOS (SHA-256 de e-mail, telefone e nome; cidade, estado e CEP), que é como a OpenAI liga
     o pedido a quem viu ou clicou no anúncio. Dado puro do cliente nunca é enviado, gravado nem impresso;
  4. anota os números dos pedidos já enviados (arquivo de estado) para não repetir. Se o estado se perder,
     a OpenAI ainda descarta a repetição: o id do evento é sempre "pedido_<número>".

O repositório é público e o registro das rodadas também: por isso este programa NÃO imprime quantidade de pedidos,
valores nem dado de cliente. Só diz se rodou, se houve novidade e o código de erro, se houver.

Chaves (variáveis de ambiente; no GitHub são os segredos do repositório):
  LI_TOKEN          o conteúdo do arquivo LI.txt (token da API da Loja Integrada)
  OPENAI_ADS_KEY    chave de conversão criada em ads.openai.com > Conversões > Chaves de conversão
Sem uma delas a rodada termina sem fazer nada e sem erro.

Uso:
  python3 ferramentas/openai/pedidos.py --estado DIR            manda os pedidos novos
  python3 ferramentas/openai/pedidos.py --estado DIR --validar  a OpenAI só confere o formato, não grava nada
  python3 ferramentas/openai/pedidos.py --estado DIR --seco     não fala com a OpenAI (monta e confere aqui)
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import string
import sys
import time
import urllib.error
import urllib.request

PIXEL = os.environ.get('OPENAI_PIXEL_ID') or 'W3ABoEMpb6hZuVGxSqxRnq'  # público: é o mesmo que aparece no código do site
LI = 'https://api.awsli.com.br/v1'
OAI = 'https://bzr.openai.com/v1/events'
SITE = 'https://www.lojabit.com/'
FUSO = dt.timezone(dt.timedelta(hours=-3))  # as datas da Loja Integrada vêm no horário de Brasília, sem fuso
JANELA = dt.timedelta(days=7) - dt.timedelta(minutes=30)  # a OpenAI recusa evento com mais de 7 dias
GUARDAR_DIAS = 30
MAX_FALHAS = 6
RUINS = ('cancel', 'devolvid', 'chargeback', 'disputa', 'estorn', 'fraude')
_ult = [0.0]


class Erro(Exception):
    """Falha que encerra a rodada. A mensagem nunca leva dado de cliente."""

    def __init__(self, msg, grave=False):
        super().__init__(msg)
        self.grave = grave


def agora():
    return dt.datetime.now(dt.timezone.utc)


def http(metodo, url, cabecalhos, corpo=None, tentativas=4, pausa=5):
    """Devolve (código, texto). 0 = não conseguiu falar com o servidor."""
    for t in range(tentativas):
        try:
            req = urllib.request.Request(url, data=corpo, method=metodo, headers=cabecalhos)
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status, r.read().decode('utf-8', 'replace')
        except urllib.error.HTTPError as e:
            try:
                txt = e.read().decode('utf-8', 'replace')
            except Exception:
                txt = ''
            if e.code in (429, 500, 502, 503, 504) and t < tentativas - 1:
                time.sleep(pausa * (t + 1) * (4 if e.code == 429 else 1))
                continue
            return e.code, txt
        except Exception:
            if t < tentativas - 1:
                time.sleep(pausa * (t + 1))
                continue
            return 0, ''
    return 0, ''


# ---------------------------------------------------------------- Loja Integrada

def li(caminho, token):
    espera = 1.0 - (time.time() - _ult[0])
    if espera > 0:
        time.sleep(espera)
    _ult[0] = time.time()
    cod, txt = http('GET', LI + caminho, {'Authorization': 'Basic ' + token, 'Content-Type': 'application/json',
                                          'Accept': 'application/json', 'User-Agent': 'lojabit-pedidos-openai/1.0'})
    if cod in (401, 403):
        raise Erro('a Loja Integrada recusou o token (HTTP %d)' % cod, grave=True)
    if cod != 200:
        raise Erro('a Loja Integrada não respondeu (HTTP %d)' % cod)
    try:
        return json.loads(txt)
    except Exception:
        raise Erro('a Loja Integrada respondeu algo que não é JSON')


def data_li(s):
    """'2026-12-29T10:11:48.210493' (Brasília) -> datetime com fuso. None se vier estranho."""
    try:
        d = dt.datetime.fromisoformat(str(s).strip().replace('Z', ''))
    except Exception:
        return None
    return d.replace(tzinfo=FUSO) if d.tzinfo is None else d


def pago(situacao):
    s = situacao or {}
    cod = str(s.get('codigo') or '').lower()
    if not s.get('aprovado') or s.get('cancelado'):
        return False
    return not any(r in cod for r in RUINS)


def listar_recentes(token, limite):
    """Pedidos (resumo) criados depois de `limite`, do mais novo para o mais antigo."""
    saida, offset = [], 0
    while offset < 5000:  # trava de segurança
        d = li('/pedido/search/?limit=50&offset=%d&order_by=-numero' % offset, token)
        objs = d.get('objects') or []
        if not objs:
            break
        parar = False
        for o in objs:
            criado = data_li(o.get('data_criacao'))
            if criado is None:
                continue
            if criado < limite:
                parar = True
                continue
            saida.append(o)
        offset += len(objs)
        if parar or len(objs) < 50:
            break
    return saida


# ---------------------------------------------------------------- montagem do evento

def sha(txt):
    return hashlib.sha256(txt.encode('utf-8')).hexdigest()


def norm_email(v):
    e = str(v or '').strip().lower()
    return e if re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', e) else ''


def norm_fone(v):
    """Regra da OpenAI: com o código do país, só dígitos, sem + e sem zeros à esquerda, de 8 a 15 dígitos."""
    d = re.sub(r'\D', '', str(v or '')).lstrip('0')
    if len(d) in (10, 11):  # DDD + número, sem o 55
        d = '55' + d
    if d.startswith('55'):
        return d if len(d) in (12, 13) else ''  # 55 + DDD + 8 ou 9 dígitos
    return d if 12 <= len(d) <= 15 else ''  # número de fora do Brasil, já com o código do país


_PONT = set(string.punctuation) | set(string.whitespace)


def norm_nome(v):
    """Regra da OpenAI: minúsculas, sem espaços e sem pontuação ASCII; acentos ficam."""
    return ''.join(c for c in str(v or '').lower() if c not in _PONT)


def centavos(v):
    try:
        c = int(round(float(str(v).replace(',', '.')) * 100))
    except Exception:
        return 0
    return c if c > 0 else 0


def unicos(lista, maximo=3):
    visto, out = set(), []
    for x in lista:
        if x and x not in visto:
            visto.add(x)
            out.append(x)
    return out[:maximo]  # a OpenAI aceita no máximo 3 valores por lista


def montar(p):
    """Pedido completo da Loja Integrada -> evento da OpenAI. None se faltar o essencial."""
    numero = p.get('numero')
    criado = data_li(p.get('data_criacao'))
    if not numero or criado is None:
        return None
    cli = p.get('cliente') or {}
    end = p.get('endereco_entrega') or {}
    user = {}
    emails = unicos([sha(e) for e in [norm_email(cli.get('email'))] if e])
    fones = unicos([sha(f) for f in [norm_fone(cli.get('telefone_celular')), norm_fone(cli.get('telefone_principal'))] if f])
    partes = str(cli.get('nome') or '').split()
    if emails:
        user['emails_sha256'] = emails
    if fones:
        user['phone_numbers_sha256'] = fones
    if partes and norm_nome(partes[0]):
        user['first_names_sha256'] = [sha(norm_nome(partes[0]))]
    if len(partes) > 1 and norm_nome(partes[-1]):
        user['last_names_sha256'] = [sha(norm_nome(partes[-1]))]
    cidade, uf = str(end.get('cidade') or '').strip(), str(end.get('estado') or '').strip().upper()
    cep = re.sub(r'\D', '', str(end.get('cep') or ''))
    pais = str(end.get('pais') or '').strip().lower()
    if cidade:
        user['cities'] = [cidade[:128]]
    if re.fullmatch(r'[A-Z]{2}', uf):
        user['regions'] = [uf]
    if len(cep) == 8:
        user['postal_codes'] = [cep]
    if pais in ('', 'brasil', 'brazil', 'br'):
        user['countries'] = ['BR']

    itens, soma = [], 0
    for it in (p.get('itens') or [])[:100]:
        it = it or {}
        try:
            qtd = max(1, int(round(float(str(it.get('quantidade') or 1).replace(',', '.')))))
        except Exception:
            qtd = 1
        preco = centavos(it.get('preco_venda'))
        c = {'content_type': 'product', 'quantity': qtd}
        sku = str(it.get('sku') or '').strip()
        nome = str(it.get('nome') or '').strip()
        if sku:
            c['id'] = sku[:100]
        if nome:
            c['name'] = nome[:200]
        if preco:
            c['amount'] = preco
            c['currency'] = 'BRL'
        soma += preco * qtd
        itens.append(c)
    total = centavos(p.get('valor_total')) or soma
    data = {'type': 'contents'}
    if total:
        data['amount'] = total
        data['currency'] = 'BRL'
    if itens:
        data['contents'] = itens
    ev = {'id': 'pedido_%s' % numero, 'type': 'order_created',
          'timestamp_ms': int(criado.timestamp() * 1000), 'action_source': 'web', 'source_url': SITE, 'data': data}
    if user:
        ev['user'] = user
    return ev


HEX64 = re.compile(r'^[0-9a-f]{64}$')


def conferir(ev, quando=None):
    """Confere o evento contra as regras da OpenAI. Devolve a lista de problemas (vazia = certo)."""
    quando = quando or agora()
    prob = []
    if set(ev) - {'id', 'type', 'timestamp_ms', 'action_source', 'source_url', 'data', 'user'}:
        prob.append('campo a mais no evento')
    if not re.fullmatch(r'pedido_\d+', str(ev.get('id'))):
        prob.append('id')
    if ev.get('type') != 'order_created' or ev.get('action_source') != 'web' or not str(ev.get('source_url', '')).startswith('https://'):
        prob.append('tipo/origem')
    ts = ev.get('timestamp_ms')
    if not isinstance(ts, int):
        prob.append('data')
    else:
        idade = quando - dt.datetime.fromtimestamp(ts / 1000, dt.timezone.utc)
        if idade > dt.timedelta(days=7) or idade < dt.timedelta(minutes=-10):
            prob.append('data fora da janela')
    d = ev.get('data') or {}
    if d.get('type') != 'contents' or set(d) - {'type', 'amount', 'currency', 'contents'}:
        prob.append('data.type')
    if 'amount' in d and not (isinstance(d['amount'], int) and d['amount'] > 0 and d.get('currency') == 'BRL'):
        prob.append('valor')
    for c in d.get('contents') or []:
        if set(c) - {'id', 'name', 'content_type', 'quantity', 'amount', 'currency'} or not isinstance(c.get('quantity'), int) or c['quantity'] < 1:
            prob.append('item')
        if 'amount' in c and not (isinstance(c['amount'], int) and c['amount'] > 0 and c.get('currency') == 'BRL'):
            prob.append('valor do item')
    u = ev.get('user') or {}
    if set(u) - {'emails_sha256', 'phone_numbers_sha256', 'first_names_sha256', 'last_names_sha256', 'cities', 'regions', 'postal_codes', 'countries'}:
        prob.append('campo a mais no cliente')
    for k, v in u.items():
        if not isinstance(v, list) or not 1 <= len(v) <= 3:
            prob.append('lista ' + k)
        elif k.endswith('_sha256') and not all(isinstance(x, str) and HEX64.match(x) for x in v):
            prob.append('embaralhamento ' + k)
    return prob


# ---------------------------------------------------------------- OpenAI

def limpo(txt):
    """Trecho curto da resposta de erro, sem nada que pareça dado: serve só para achar o motivo."""
    t = re.sub(r'[\w.+-]+@[\w.-]+', '[email]', str(txt or ''))
    t = re.sub(r'[0-9a-fA-F]{24,}', '[hash]', t)
    t = re.sub(r'\d{3,}', '[n]', t)
    return re.sub(r'\s+', ' ', t)[:240]


def enviar(eventos, chave, validar=False):
    corpo = json.dumps({'validate_only': bool(validar), 'integration_source': 'lojabit-loja-integrada', 'events': eventos},
                       ensure_ascii=False).encode('utf-8')
    return http('POST', '%s?pid=%s' % (OAI, PIXEL), {'Authorization': 'Bearer ' + chave, 'Content-Type': 'application/json',
                                                   'User-Agent': 'lojabit-pedidos-openai/1.0'}, corpo)


# ---------------------------------------------------------------- estado

def ler_estado(pasta):
    try:
        e = json.load(open(os.path.join(pasta, 'estado.json'), encoding='utf-8'))
        if isinstance(e, dict) and isinstance(e.get('enviados'), dict):
            e.setdefault('falhas', {})
            return e
    except Exception:
        pass
    return {'versao': 1, 'enviados': {}, 'falhas': {}}


def gravar_estado(pasta, e):
    corte = (agora() - dt.timedelta(days=GUARDAR_DIAS)).date().isoformat()
    e['enviados'] = {k: v for k, v in e['enviados'].items() if str(v) >= corte}
    e['falhas'] = {k: v for k, v in e['falhas'].items() if k not in e['enviados']}
    os.makedirs(pasta, exist_ok=True)
    tmp = os.path.join(pasta, 'estado.json.tmp')
    json.dump(e, open(tmp, 'w', encoding='utf-8'))
    os.replace(tmp, os.path.join(pasta, 'estado.json'))


# ---------------------------------------------------------------- rodada

def rodar(pasta, validar=False, seco=False, token=None, chave=None):
    """Devolve (mudou_estado, mensagem, código de saída). A mensagem é pública: sem números e sem dado de cliente."""
    token = (token if token is not None else os.environ.get('LI_TOKEN') or '').strip()
    chave = (chave if chave is not None else os.environ.get('OPENAI_ADS_KEY') or '').strip()
    if not token or (not chave and not seco):
        return False, 'Chaves ainda não cadastradas: nada a fazer.', 0
    estado = ler_estado(pasta)
    limite = agora() - JANELA
    novos, tropecou = [], False
    for o in listar_recentes(token, limite):
        n = str(o.get('numero'))
        if n in estado['enviados'] or estado['falhas'].get(n, 0) >= MAX_FALHAS or not pago(o.get('situacao')):
            continue
        try:
            p = li('/pedido/%s' % n, token)
        except Erro as e:
            if e.grave:
                raise
            p = None  # este pedido fica para a próxima rodada; os outros seguem
        if p is not None and not pago(p.get('situacao')):
            continue
        ev = montar(p) if p is not None else None
        if ev is None or conferir(ev):
            estado['falhas'][n] = estado['falhas'].get(n, 0) + 1
            tropecou = True
            continue
        novos.append((n, ev))
    if seco:
        return False, ('Rodada de conferência (sem envio): eventos montados e dentro das regras.' if novos
                       else 'Rodada de conferência (sem envio): sem novidades.'), 0
    if not novos:
        if tropecou and not validar:
            gravar_estado(pasta, estado)
        return tropecou and not validar, 'Rodada concluída: sem novidades.', 0

    hoje = agora().date().isoformat()
    ok, falhou, erro, formato, resposta = [], [], '', False, ''
    for i in range(0, len(novos), 200):
        lote = novos[i:i + 200]
        cod, txt = enviar([ev for _, ev in lote], chave, validar)
        if 200 <= cod < 300:
            ok += [n for n, _ in lote]
            resposta = limpo(txt)[:160]
            continue
        if cod in (401, 403):
            raise Erro('a OpenAI recusou a chave (HTTP %d)' % cod, grave=True)
        if cod == 400 and len(lote) > 1:  # um evento ruim derruba o lote: tenta um por um para achar qual
            for n, ev in lote:
                c1, t1 = enviar([ev], chave, validar)
                if 200 <= c1 < 300:
                    ok.append(n)
                else:
                    falhou.append(n)
                    formato = formato or c1 == 400
                    erro = 'HTTP %d %s' % (c1, limpo(t1))
            continue
        if cod == 400:
            falhou += [n for n, _ in lote]
            formato = True
        erro = 'HTTP %d %s' % (cod, limpo(txt))  # 0, 429 ou 5xx: tenta de novo na próxima rodada, sem contar falha
    if validar:
        if erro:
            return False, 'Validação: a OpenAI recusou (%s).' % erro, 1
        return False, 'Validação: a OpenAI aceitou o formato dos eventos (resposta: %s).' % (resposta or 'vazia'), 0
    for n in ok:
        estado['enviados'][n] = hoje
    for n in falhou:
        estado['falhas'][n] = estado['falhas'].get(n, 0) + 1
    gravar_estado(pasta, estado)
    if erro:  # erro de formato (400) avisa com falha; queda passageira só tenta de novo na próxima rodada
        return True, 'Rodada concluída com falha em parte do envio (%s).' % erro, (1 if formato else 0)
    return True, 'Rodada concluída: novidades enviadas.', 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--estado', required=True, help='pasta do arquivo de estado (pedidos já enviados)')
    ap.add_argument('--validar', action='store_true', help='a OpenAI só confere o formato; nada é gravado')
    ap.add_argument('--seco', action='store_true', help='não fala com a OpenAI')
    a = ap.parse_args()
    try:
        mudou, msg, saida_cod = rodar(a.estado, a.validar, a.seco)
    except Erro as e:
        print('Rodada interrompida: %s.' % e)
        sys.exit(1 if e.grave else 0)
    except Exception as e:  # nunca imprime o conteúdo do erro: pode ter dado de cliente
        print('Rodada interrompida por erro inesperado (%s).' % type(e).__name__)
        sys.exit(1)
    print(msg)
    saida = os.environ.get('GITHUB_OUTPUT')
    if saida:
        open(saida, 'a').write('mudou=%s\n' % ('true' if mudou else 'false'))
    sys.exit(saida_cod)


if __name__ == '__main__':
    main()
