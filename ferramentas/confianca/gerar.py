#!/usr/bin/env python3
# Página "A LojaBit é confiável?" (dossiê de reputação com provas conferíveis) — 19/12/2026
# Uso: python3 gerar.py  ->  out/<slug>.html (conteúdo da página de conteúdo da Loja Integrada) e out/meta.json
import json, os, re, html as H

AQUI = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(AQUI, "dados.json"), encoding="utf-8"))
SITE = "https://www.lojabit.com"
URL = "%s/pagina/%s.html" % (SITE, D["slug"])
G, RA = D["google"], D["reclame_aqui"]
TOTAL = str(G["total"])
TXT = G["com_texto"]


def texto(s):
    return re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", "", s))).strip()


def ext(href, txt, cls="cf-bt"):
    return '<a class="%s" href="%s" target="_blank" rel="noopener">%s <span aria-hidden="true">↗</span></a>' % (cls, href, txt)


def pg(slug, txt):
    return '<a href="/pagina/%s.html">%s</a>' % (slug, txt)


CSS = """
#lbcf{--ink:#0A0A0B;--gold:#C9A55C;--goldt:#8F6E2E;--ivory:#FAF7F2;--line:#ECE5DA;--mut:#6B655C;--tx:#2A2724;--serif:"Cormorant Garamond",Georgia,"Times New Roman",serif;--sans:Jost,"Helvetica Neue",Arial,sans-serif;color:var(--tx);font:400 16px/1.65 var(--sans);text-align:left}
#lbcf *{box-sizing:border-box}
#lbcf p{margin:0 0 14px;font-size:16px;line-height:1.65}
#lbcf strong{font-weight:600;color:var(--ink)}
#lbcf ul,#lbcf ol{margin:0;padding:0;list-style:none}
#lbcf li{margin:0;padding:0;font-size:15px;line-height:1.6;list-style:none}
#lbcf a{color:var(--goldt);text-decoration:underline;text-underline-offset:3px}
#lbcf h2{scroll-margin-top:150px;margin:54px 0 6px!important;font:500 36px/1.12 var(--serif)!important;color:var(--ink)!important;letter-spacing:0!important;text-transform:none!important}
#lbcf h3{margin:0 0 6px!important;font:600 17px/1.35 var(--sans)!important;color:var(--ink)!important;letter-spacing:0!important;text-transform:none!important}
body.pagina-pagina .caixa-sombreada h1.titulo .lbig,#lbcf h2 .lbig{font:inherit;font-weight:500;letter-spacing:.02em;color:#8F6E2E}
#lbcf .cf-cta h2 .lbig{color:#C9A55C}
#lbcf .cf-k{display:block;margin:0 0 4px;font:600 11px/1.3 var(--sans);letter-spacing:2.2px;text-transform:uppercase;color:var(--goldt)}
#lbcf .cf-sub{margin:0 0 20px;color:var(--mut)}
#lbcf .cf-resp{display:grid;grid-template-columns:auto 1fr;gap:6px 22px;align-items:start;margin:6px 0 0}
#lbcf .cf-sim{font:500 84px/.82 var(--serif);color:var(--goldt)}
#lbcf .cf-resp p{margin:0;font-size:18px;line-height:1.6}
#lbcf .cf-nota{grid-column:1/-1;margin-top:14px!important;padding:12px 16px;border-left:3px solid var(--gold);background:var(--ivory);font-size:14.5px!important;color:var(--mut)}
#lbcf .cf-at{margin:14px 0 0;font-size:13px;color:var(--mut)}
#lbcf .cf-pl{display:grid;grid-template-columns:repeat(4,1fr);margin:26px 0 0;border-radius:18px;background:var(--ink);overflow:hidden}
#lbcf .cf-pl a{display:flex;flex-direction:column;gap:4px;padding:24px 18px 20px;border-left:1px solid rgba(201,165,92,.22);color:#EDE6DA;text-decoration:none}
#lbcf .cf-pl a:first-child{border-left:0}
#lbcf .cf-pl b{font:500 50px/1 var(--serif);color:var(--gold)}
#lbcf .cf-pl b small{font:500 19px/1 var(--serif);color:#BFB6A6}
#lbcf .cf-pl span{font-size:13.5px;line-height:1.4}
#lbcf .cf-pl i{margin-top:auto;padding-top:10px;font:500 11px/1 var(--sans);font-style:normal;letter-spacing:1.4px;text-transform:uppercase;color:var(--gold)}
#lbcf .cf-pl a:hover{text-decoration:none}
#lbcf .cf-pl a:hover i{text-decoration:underline;text-underline-offset:3px}
#lbcf .cf-nv{display:flex;gap:8px;margin:16px 0 0;overflow-x:auto;scrollbar-width:none}
#lbcf .cf-nv::-webkit-scrollbar{display:none}
#lbcf .cf-nv a{flex:none;display:inline-flex;align-items:center;height:38px;padding:0 16px;border:1px solid var(--line);border-radius:19px;background:#fff;font:500 13px/1 var(--sans);color:var(--ink);text-decoration:none;white-space:nowrap}
#lbcf .cf-nv a:hover{border-color:var(--gold)}
#lbcf .cf-1f{margin:16px 0 0;padding:18px 20px;border:1px solid var(--line);border-radius:14px;font-size:15.5px}
#lbcf table{width:100%;margin:0;border-collapse:collapse;font-size:15px;background:none}
#lbcf th,#lbcf td{padding:12px 14px;border:0;border-top:1px solid var(--line);text-align:left;vertical-align:top;background:none}
#lbcf tr:first-child th,#lbcf tr:first-child td{border-top:0}
#lbcf th{width:30%;font-weight:600;color:var(--ink)}
#lbcf .cf-tb{border:1px solid var(--line);border-radius:14px;overflow:hidden}
#lbcf .cf-tb thead th{background:var(--ivory);font:600 11px/1.3 var(--sans);letter-spacing:1.6px;text-transform:uppercase;color:var(--goldt)}
#lbcf ol.cf-pv{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:0;padding:0;list-style:none;counter-reset:pv}
#lbcf ol.cf-pv>li{position:relative;display:flex;flex-direction:column;margin:0;padding:22px 20px 20px 66px;border:1px solid var(--line);border-radius:14px;background:#fff;counter-increment:pv}
#lbcf ol.cf-pv>li:before{content:counter(pv);position:absolute;left:20px;top:14px;width:auto;height:auto;transform:none;background:none;font:500 46px/1 var(--serif);color:var(--gold)}
#lbcf ol.cf-pv p{font-size:14.5px;line-height:1.6;color:#4A443D}
#lbcf .cf-ac{display:flex;flex-wrap:wrap;gap:8px;margin-top:auto}
#lbcf a.cf-bt{display:inline-flex;align-items:center;gap:6px;min-height:40px;padding:0 16px;border:1px solid var(--ink);border-radius:20px;font:500 13.5px/1 var(--sans);color:var(--ink);text-decoration:none;white-space:nowrap}
#lbcf a.cf-bt:hover{background:var(--ink);color:var(--gold)}
#lbcf ul.cf-tm{margin:0 0 26px;padding:0;list-style:none}
#lbcf ul.cf-tm li:before{content:none}
#lbcf ul.cf-tm li{display:grid;grid-template-columns:170px 1fr 64px;gap:14px;align-items:center;margin:0;padding:7px 0;font-size:15px}
#lbcf ul.cf-tm span{height:10px;border-radius:5px;background:var(--ivory);overflow:hidden}
#lbcf ul.cf-tm span i{display:block;height:100%;font-size:0;line-height:0;border-radius:5px;background:linear-gradient(90deg,var(--goldt),var(--gold))}
#lbcf ul.cf-tm b{font:500 24px/1 var(--serif);color:var(--ink);text-align:right}
#lbcf .cf-qs{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:0 0 18px}
#lbcf figure{margin:0;padding:20px 20px 16px;border-radius:14px;background:var(--ivory)}
#lbcf figure:before{content:"★★★★★";display:block;margin-bottom:8px;font-size:13px;letter-spacing:2px;color:var(--gold)}
#lbcf blockquote{margin:0;padding:0;border:0;font:500 italic 21px/1.35 var(--serif);color:var(--ink);quotes:"“" "”"}
#lbcf blockquote:before{content:open-quote}
#lbcf blockquote:after{content:close-quote}
#lbcf figcaption{margin-top:10px;font-size:12.5px;color:var(--mut)}
#lbcf .cf-obs{font-size:13.5px;color:var(--mut)}
#lbcf .cf-mt{margin-top:12px}
#lbcf ol.cf-lt{margin:18px 0 0;padding:0;list-style:none;border-left:1px solid var(--gold)}
#lbcf ol.cf-lt li{position:relative;margin:0;padding:0 0 12px 22px;font-size:15px}
#lbcf ol.cf-lt li:before{content:"";position:absolute;left:-4px;top:9px;width:7px;height:7px;transform:none;border-radius:50%;background:var(--gold)}
#lbcf ol.cf-lt b{font:600 19px/1 var(--serif);color:var(--goldt);margin-right:6px}
#lbcf ul.cf-ck{margin:0;padding:0;list-style:none}
#lbcf ul.cf-ck li{position:relative;margin:0;padding:9px 0 9px 30px;border-top:1px solid var(--line)}
#lbcf ul.cf-ck li:first-child{border-top:0}
#lbcf ul.cf-ck li:before{content:"✓";position:absolute;left:4px;top:9px;width:auto;height:auto;transform:none;background:none;font-weight:600;color:var(--goldt)}
#lbcf .cf-fq>div{padding:18px 0;border-top:1px solid var(--line)}
#lbcf .cf-fq>div:first-child{border-top:0;padding-top:6px}
#lbcf .cf-fq p{margin:0}
#lbcf .cf-cta{margin:54px 0 0;padding:36px 32px;border-radius:18px;background:var(--ink);color:#EDE6DA}
#lbcf .cf-cta h2{margin:0 0 8px!important;color:#fff!important}
#lbcf .cf-cta p{max-width:560px;color:#CFC7B8}
#lbcf .cf-cta a.cf-bt:hover{background:#fff;border-color:#fff;color:var(--ink)}
#lbcf .cf-cta .cf-ac{margin-top:18px}
#lbcf .cf-cta a.cf-bt{border-color:var(--gold);background:var(--gold);color:var(--ink);min-height:46px;padding:0 22px;border-radius:23px;font-weight:600}
#lbcf .cf-cta a.cf-bt+a.cf-bt{background:none;color:var(--gold)}
#lbcf ol.cf-ft{margin:0;padding:0;list-style:none;counter-reset:ft}
#lbcf ol.cf-ft li{position:relative;margin:0 0 6px;padding:0 0 0 26px;font-size:14px;line-height:1.6;color:var(--mut);counter-increment:ft}
#lbcf ol.cf-ft li:before{content:counter(ft) ".";position:absolute;left:0;top:0;width:auto;height:auto;transform:none;background:none;font-weight:600;color:var(--goldt)}
@media(max-width:767px){
#lbcf{font-size:15.5px}
#lbcf h2{margin-top:42px!important;font-size:29px!important}
#lbcf .cf-resp{grid-template-columns:1fr;gap:10px}
#lbcf .cf-sim{font-size:68px}
#lbcf .cf-resp p{font-size:16.5px}
#lbcf .cf-pl{grid-template-columns:1fr 1fr;border-radius:16px}
#lbcf .cf-pl a{padding:20px 14px 16px}
#lbcf .cf-pl a:nth-child(3){border-left:0}
#lbcf .cf-pl a:nth-child(n+3){border-top:1px solid rgba(201,165,92,.22)}
#lbcf .cf-pl b{font-size:42px}
#lbcf .cf-pl span{font-size:12.5px}
#lbcf ol.cf-pv,#lbcf .cf-qs{grid-template-columns:1fr}
#lbcf ol.cf-pv>li{padding:20px 16px 18px 58px}
#lbcf ol.cf-pv>li:before{left:16px}
#lbcf th,#lbcf td{display:block;width:auto;padding:4px 14px 12px}
#lbcf th{padding:12px 14px 0}
#lbcf td{border-top:0}
#lbcf .cf-tb thead{display:none}
#lbcf ul.cf-tm li{grid-template-columns:128px 1fr 46px;gap:10px;font-size:14px}
#lbcf blockquote{font-size:19px}
#lbcf .cf-cta{padding:28px 20px;border-radius:16px}
#lbcf a.cf-bt{min-height:44px}
}
"""

# ---------- blocos ----------

def placar():
    return (
        '<div class="cf-pl">'
        '<a href="%(m)s" target="_blank" rel="noopener"><b><data data-lbnota>%(n)s</data><small> /5</small></b><span>nota média da loja no Google</span><i>Conferir no Google ↗</i></a>'
        '<a href="%(m)s" target="_blank" rel="noopener"><b><data data-lbav>%(t)s</data></b><span>avaliações públicas no Google</span><i>Ler as avaliações ↗</i></a>'
        '<a href="/pagina/sobre-nos.html"><b><data data-cf-anos>12</data><small> anos</small></b><span>de loja, aberta em 14 de dezembro de 2014</span><i>Nossa história ›</i></a>'
        '<a href="%(r)s" target="_blank" rel="noopener"><b>%(z)s</b><span>reclamações no Reclame Aqui nos últimos 6 meses</span><i>Conferir no Reclame Aqui ↗</i></a>'
        '</div>') % {"m": G["mapa"], "n": G["nota"], "t": TOTAL, "r": RA["url"], "z": RA["recebidas_6_meses"]}


FICHA = [
    ("Nome", "@LOJABIT, também escrita <span class=\"lbl\">LojaBit, Lojabit ou Loja Bit</span>. Nome completo: <span class=\"lbl\">Lojabit Perfumes Importados e Relógios</span>"),
    ("O que é", "Perfumaria familiar e independente, sem franquia e sem investidor"),
    ("Quem atende", "Os fundadores, Nevander B. Grisoni e Carla F. Neves. Só os dois trabalham na loja"),
    ("Responsável legal", "Nevander B. Grisoni, CPF 118.948.757-88"),
    ("Desde quando", "Aberta em 14 de dezembro de 2014. Loja física no mesmo endereço desde 2015"),
    ("Loja física", "R. Primeiro Cabo Luiz Augusto Pereira, 377, loja 43, Aterrado Center Shopping, Aterrado, Volta Redonda/RJ, CEP 27213-140"),
    ("Horário", "Segunda a sexta, das 10h às 19h. Sábado, das 10h às 13h"),
    ("O que vende", "Perfumes árabes, de nicho e importados, todos originais, em frasco lacrado ou em decant de 5, 10 e 30 ml. Também relógios, hidratantes, body splash e skincare coreano"),
    ("Site oficial", "www.lojabit.com (domínio registrado em %s)" % D["dominio"]["registro"]),
    ("Contato oficial", "WhatsApp (24) 98122-6521, o único número da loja, e contato@lojabit.com"),
    ("Redes", "<span class=\"lbl\">@lojabit</span> no Instagram, TikTok, YouTube, Threads, Kwai e X"),
]

PROVAS = [
    ("Nota <data data-lbnota>%s</data> em <data data-lbav>%s</data> avaliações no Google" % (G["nota"], TOTAL),
     "As avaliações ficam no perfil da loja no Google, que a loja não consegue editar nem apagar. Leia das mais recentes às mais antigas, inclusive as de nota baixa. Respondemos às avaliações por lá.",
     ext(G["mapa"], "Ver no Google")),
    ("Histórico no Reclame Aqui",
     "O perfil <span class=\"lbl\">“LojaBit Perfumes Importados”</span> recebeu %d reclamações em 3 anos (%s), todas respondidas, e nenhuma nos últimos 6 meses. Por ter menos de 10 reclamações avaliadas, o Reclame Aqui mostra “Sem reputação definida”. Isso não é nota baixa: faltam reclamações para o cálculo."
     % (RA["recebidas_3_anos"], RA["periodo"]),
     ext(RA["url"], "Ver no Reclame Aqui")),
    ("Loja física aberta ao público",
     "Desde 2015 no mesmo endereço, no Aterrado Center Shopping, em Volta Redonda (RJ). Você pode visitar, retirar o pedido pessoalmente e falar com os donos.",
     '<a class="cf-bt" href="/pagina/loja-de-perfumes-em-volta-redonda.html">Endereço, fotos e mapa ›</a>'),
    ("O mesmo site desde 2014",
     "O domínio lojabit.com, endereço oficial da loja, foi registrado em %s. A consulta pública de domínios mostra essa data para qualquer pessoa." % D["dominio"]["registro"],
     ext(D["dominio"]["consulta"], "Consultar o domínio")),
    ("Redes sociais com anos de história",
     "O Instagram <span class=\"lbl\">@lojabit</span> tem mais de %s seguidores e anos de publicações. Perfil falso não tem esse histórico." % D["instagram_seguidores"],
     ext("https://www.instagram.com/lojabit/", "Instagram") + ext("https://www.youtube.com/@lojabit", "YouTube")),
    ("Originalidade que você mesmo confere",
     "Perfumes de grife vêm de distribuidores oficiais, e os importados por associados da ADIPEC trazem o selo holográfico, que pode ser conferido no aplicativo Selo ADIPEC. Em todo perfume, o código de lote da caixa é igual ao do frasco. Se quiser, mandamos foto ou vídeo do seu frasco antes do envio.",
     '<a class="cf-bt" href="/pagina/guia-perfume-importado-original.html">Como conferir um original ›</a>'),
]

PROBLEMAS = [
    ("Não gostei ou desisti da compra", "Devolução em até 30 dias depois de receber, sem custo: a etiqueta dos Correios é por nossa conta e todo o valor volta, frete incluído. Vale para produto lacrado e sem uso."),
    ("Quero testar antes de abrir o frasco", "Quem compra um frasco lacrado pode pedir, grátis, um decant de 3 ml do mesmo perfume para testar na pele sem romper o lacre."),
    ("O produto chegou com defeito", "O prazo para reclamar é de 30 dias para perfumes e cosméticos e de 90 dias para relógios. Confirmado o defeito, trocamos o produto ou devolvemos o valor."),
    ("O pedido atrasou ou extraviou", "Abrimos a reclamação com a transportadora. Confirmado o extravio, reenviamos o pedido ou devolvemos o valor pago."),
    ("Veio o produto errado", "Enviamos o certo, se houver estoque, ou devolvemos o valor."),
    ("O que não tem devolução", "Decant aberto ou borrifado e frasco com o lacre rompido, salvo defeito. Avisamos antes da compra: o decant existe justamente para testar."),
]

LINHA = [
    ("2014", "A @LOJABIT nasce em 14 de dezembro, começando com entregas."),
    ("2015", "Abre a loja física no Aterrado, em Volta Redonda, no mesmo endereço até hoje."),
    ("2016", "Começa a vender também pela Amazon, como parceira."),
    ("2017", "A loja começa a trabalhar com perfumes árabes."),
    ("2018", "A loja passa a vender também nas Americanas."),
    ("2025", "O primeiro perfume de nicho chega à loja."),
    ("2026", "O Dia dos Namorados vira o maior dia de vendas da história da loja."),
]

FAQ = [
    ("A LojaBit é confiável?",
     "Sim. A LojaBit é uma perfumaria familiar com loja física em Volta Redonda (RJ) desde 2015 e nota %s de 5 no Google, em %s avaliações de clientes. Os números podem ser conferidos no perfil da loja no Google e no Reclame Aqui." % (G["nota"], TOTAL)),
    ("Os perfumes da LojaBit são originais?",
     "Sim. A loja só vende produtos originais, comprados de distribuidores oficiais e de importação própria. Os perfumes de grife importados por associados da ADIPEC trazem o selo holográfico da associação, e o código de lote da caixa é igual ao do frasco. Em %d avaliações no Google os clientes citam a originalidade dos produtos." % G["temas"][2][1]),
    ("A LojaBit tem loja física?",
     "Sim. Fica na R. Primeiro Cabo Luiz Augusto Pereira, 377, loja 43, no Aterrado Center Shopping, em Volta Redonda (RJ). Abre de segunda a sexta, das 10h às 19h, e aos sábados, das 10h às 13h."),
    ("A LojaBit tem reclamações no Reclame Aqui?",
     "Poucas. Foram %d reclamações em 3 anos (%s), todas respondidas, e nenhuma nos últimos 6 meses. O Reclame Aqui mostra “Sem reputação definida” porque só calcula nota a partir de 10 reclamações avaliadas." % (RA["recebidas_3_anos"], RA["periodo"])),
    ("A LojaBit entrega mesmo? Em quanto tempo?",
     "Sim, para todo o Brasil. Pagamento aprovado até as 13h, de segunda a sexta, é enviado no mesmo dia, e o código de rastreio chega por e-mail e por WhatsApp. A entrega rápida é citada em %d avaliações no Google." % G["temas"][1][1]),
    ("Os decants da LojaBit são originais?",
     "Sim. Cada decant é retirado do mesmo frasco original que a loja vende lacrado e vai em um frasco de vidro novo, com borrifador e etiqueta."),
    ("Posso devolver se eu não gostar?",
     "Sim, em até 30 dias depois de receber, sem custo, se o produto estiver lacrado e sem uso. Para testar antes de abrir um frasco, peça grátis o decant de 3 ml do mesmo perfume."),
    ("É seguro pagar no site da LojaBit?",
     "Sim. O pagamento é processado por intermediários como Mercado Pago, Pagali, Appmax e Pagaleve. O cartão é digitado no ambiente deles, e a loja não vê nem guarda o número."),
    ("<span class=\"lbl\">LojaBit, Loja Bit e @LOJABIT</span> são a mesma loja?",
     "Sim. São formas de escrever o nome da mesma perfumaria. O site oficial é www.lojabit.com, o único WhatsApp é (24) 98122-6521 e as redes são @lojabit."),
    ("Onde vejo todas as avaliações da LojaBit?",
     "No perfil da loja no Google Maps, onde estão todas as %s avaliações, com data e nome de quem escreveu. Esta página mostra só trechos curtos." % TOTAL),
]

FONTES = [
    ('<a href="%s" target="_blank" rel="noopener">Perfil da @LOJABIT no Google</a>: nota, total de avaliações e textos dos clientes.' % G["mapa"]),
    ('<a href="%s" target="_blank" rel="noopener">Perfil “LojaBit Perfumes Importados” no Reclame Aqui</a>: reclamações recebidas e respondidas.' % RA["url"]),
    ('<a href="https://avaliacoeslojabit.com.br/" target="_blank" rel="noopener">Mural de avaliações da @LOJABIT</a>: trechos das avaliações do Google, por assunto, atualizado todos os dias.'),
    ('<a href="%s" target="_blank" rel="noopener">Consulta pública do domínio lojabit.com (ICANN)</a>: data de registro.' % D["dominio"]["consulta"]),
    ('<a href="https://www.instagram.com/lojabit/" target="_blank" rel="noopener">Instagram @lojabit</a> e <a href="https://www.youtube.com/@lojabit" target="_blank" rel="noopener">canal no YouTube</a>: histórico de publicações.'),
    ("Políticas da própria loja: %s, %s e %s." % (pg("trocas-devolucoes-e-garantia", "Trocas, Devoluções e Garantia"), pg("entrega-e-frete", "Entrega e Frete"), pg("politica-de-seguranca", "Política de Segurança"))),
]


def corpo():
    o = []
    A = o.append
    A('<div id="lbcf">')
    A('<div class="cf-resp"><span class="cf-sim" aria-hidden="true">Sim.</span><p><strong>Resposta curta:</strong> sim, a LojaBit é confiável. '
      'É uma perfumaria familiar com loja física em Volta Redonda (RJ) desde 2015, nota <strong><data data-lbnota>%s</data> de 5 no Google</strong> '
      'em <strong><data data-lbav>%s</data> avaliações</strong> de clientes, e só vende produtos originais.</p>'
      '<p class="cf-nota">Esta página é escrita pela própria @LOJABIT. Por isso, em vez de pedir que você acredite na gente, '
      'cada número abaixo tem um link para você conferir na fonte, fora do nosso site.</p></div>' % (G["nota"], TOTAL))
    A('<p class="cf-at">Dados conferidos em <time datetime="%s">%s</time>. Página mantida por Nevander B. Grisoni e Carla F. Neves, fundadores da @LOJABIT.</p>' % (D["conferido"], D["conferido_txt"]))
    A(placar())
    A('<nav class="cf-nv" aria-label="Nesta página"><a href="#cf-provas">6 provas</a><a href="#cf-avaliacoes">Avaliações</a><a href="#cf-problemas">Se der problema</a><a href="#cf-quem">Quem atende</a><a href="#cf-perguntas">Perguntas</a></nav>')
    A('<p class="cf-1f"><strong>Em uma frase:</strong> a @LOJABIT (<span class="lbl">LojaBit</span>) é uma perfumaria familiar de Volta Redonda (RJ), aberta em 14 de dezembro de 2014, '
      'que vende perfumes árabes, de nicho e importados originais pelo site www.lojabit.com e na loja física, com nota %s de 5 no Google em %s avaliações.</p>' % (G["nota"], TOTAL))

    A('<h2 id="cf-ficha"><span class="cf-k">Quem é</span>A ficha da loja</h2>')
    A('<div class="cf-tb"><table><tbody>' + "".join('<tr><th scope="row">%s</th><td>%s</td></tr>' % x for x in FICHA) + '</tbody></table></div>')

    A('<h2 id="cf-provas"><span class="cf-k">Não acredite só na gente</span>6 provas para você mesmo conferir</h2>')
    A('<p class="cf-sub">Cada item traz o que afirmamos e onde conferir. Nenhum depende da nossa palavra.</p>')
    A('<ol class="cf-pv">' + "".join('<li><h3>%s</h3><p>%s</p><div class="cf-ac">%s</div></li>' % x for x in PROVAS) + '</ol>')

    A('<h2 id="cf-avaliacoes"><span class="cf-k">Avaliações de clientes</span>O que dizem as <data data-lbav>%s</data> avaliações</h2>' % TOTAL)
    A('<p class="cf-sub">Das <data data-cf-txt>%d</data> avaliações com texto no Google, estes são os assuntos que os clientes mais citam. '
      'A contagem é feita por leitura automática dos textos e se atualiza sozinha.</p>' % TXT)
    A('<ul class="cf-tm">' + "".join(
        '<li data-cf-tema="%s">%s <span><i style="width:%d%%">&nbsp;</i></span><b>%d</b></li>' % (t, t, round(n * 100 / TXT), n)
        for t, n in G["temas"]) + '</ul>')
    A('<div class="cf-qs">' + "".join(
        '<figure><blockquote>%s</blockquote><figcaption>%s · %s · avaliação no Google</figcaption></figure>' % (q, a, d)
        for a, d, q in D["trechos"]) + '</div>')
    A('<p class="cf-obs">Trechos curtos de avaliações públicas, com o primeiro nome e a inicial de quem escreveu. '
      'Os textos completos, com data, estão no <a href="%s" target="_blank" rel="noopener">perfil da loja no Google</a>. '
      'Mais trechos, separados por assunto, ficam no <a href="https://avaliacoeslojabit.com.br/" target="_blank" rel="noopener">mural de avaliações da @LOJABIT</a>.</p>' % G["mapa"])

    A('<h2 id="cf-problemas"><span class="cf-k">Sem letra miúda</span>E quando algo dá errado?</h2>')
    A('<p class="cf-sub">Loja confiável não é a que nunca tem problema. É a que resolve. Veja o que fazemos em cada caso.</p>')
    A('<div class="cf-tb"><table><thead><tr><th scope="col">Situação</th><th scope="col">O que a @LOJABIT faz</th></tr></thead><tbody>'
      + "".join('<tr><th scope="row">%s</th><td>%s</td></tr>' % x for x in PROBLEMAS) + '</tbody></table></div>')
    A('<p class="cf-obs cf-mt">As regras completas estão em %s.</p>' % pg("trocas-devolucoes-e-garantia", "Trocas, Devoluções e Garantia"))

    A('<h2 id="cf-quem"><span class="cf-k">Gente de verdade</span>Quem atende você</h2>')
    A('<p>A @LOJABIT é tocada por um casal, Nevander e Carla. São eles que respondem as mensagens, separam, conferem e embalam cada pedido. '
      'Não existe central de atendimento: quem compra fala direto com os donos.</p>')
    A('<ol class="cf-lt">' + "".join('<li><b>%s</b> %s</li>' % x for x in LINHA) + '</ol>')
    A('<p class="cf-obs">A história completa está em %s.</p>' % pg("sobre-nos", "Sobre Nós"))

    A('<h2 id="cf-oficial"><span class="cf-k">Contra golpes</span>Como reconhecer a @LOJABIT verdadeira</h2>')
    A('<ul class="cf-ck">'
      '<li>O endereço do site sempre termina em <strong class="lbl">lojabit.com</strong>.</li>'
      '<li>O único WhatsApp é <strong>(24) 98122-6521</strong>. A loja não tem outro número.</li>'
      '<li>Nas redes, o perfil é sempre <strong class="lbl">@lojabit</strong>.</li>'
      '<li>O Pix feito pelo site sai em nome da Pagali. Pelo WhatsApp, a única chave é o celular (24) 98122-6521, em nome de Nevander B Grisoni.</li>'
      '<li>A loja nunca pede senha, código recebido por SMS ou foto do cartão.</li>'
      '</ul>')
    A('<p class="cf-obs cf-mt">Pagamento, envio e proteção de dados, passo a passo: %s.</p>' % pg("e-seguro-comprar-na-lojabit", "É seguro comprar na @LOJABIT?"))

    A('<h2 id="cf-perguntas"><span class="cf-k">Direto ao ponto</span>Perguntas frequentes sobre a LojaBit</h2>')
    A('<div class="cf-fq">' + "".join('<div><h3>%s</h3><p>%s</p></div>' % x for x in FAQ) + '</div>')

    A('<div class="cf-cta"><h2>Ainda em dúvida? Comece pequeno.</h2>'
      '<p>Peça um decant de 5 ml, veja como a gente embala e entrega, e só depois decida pelo frasco. '
      'Se você já é cliente, sua avaliação ajuda a próxima pessoa a decidir.</p>'
      '<div class="cf-ac"><a class="cf-bt" href="/decants">Ver os decants ›</a>%s</div></div>' % ext(G["avaliar"], "Avaliar a loja no Google"))

    A('<h2 id="cf-fontes"><span class="cf-k">Transparência</span>Fontes desta página</h2>')
    A('<ol class="cf-ft">' + "".join("<li>%s</li>" % x for x in FONTES) + '</ol>')
    A('<p class="cf-obs cf-mt">Nota e total de avaliações se atualizam sozinhos. Os demais dados foram conferidos em %s.</p>' % D["conferido_txt"])
    A('</div>')
    return "\n".join(o)


def meta():
    return ("A LojaBit é confiável? Nota %s no Google em %s avaliações, loja física em Volta Redonda desde 2015 e histórico no Reclame Aqui. Confira cada prova na fonte."
            % (G["nota"], TOTAL))


def jsonld():
    gr = [
        {"@type": ["WebPage", "AboutPage"], "@id": URL + "#pagina", "url": URL, "name": D["titulo"], "description": meta(),
         "inLanguage": "pt-BR", "datePublished": "2026-12-19", "dateModified": D["conferido"], "lastReviewed": D["conferido"],
         "about": {"@id": SITE + "/#loja"}, "mainEntity": {"@id": SITE + "/#loja"},
         "author": {"@id": SITE + "/#loja"}, "publisher": {"@id": SITE + "/#loja"},
         "breadcrumb": {"@id": URL + "#trilha"},
         "citation": [G["mapa"].split("?")[0], RA["url"], D["dominio"]["consulta"]],
         "significantLink": [SITE + "/pagina/e-seguro-comprar-na-lojabit.html", SITE + "/pagina/trocas-devolucoes-e-garantia.html",
                             SITE + "/pagina/sobre-nos.html", SITE + "/pagina/loja-de-perfumes-em-volta-redonda.html"],
         "relatedLink": ["https://avaliacoeslojabit.com.br/"]},
        {"@type": "BreadcrumbList", "@id": URL + "#trilha", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Página inicial", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "A LojaBit é confiável?", "item": URL}]},
        {"@type": "FAQPage", "@id": URL + "#perguntas", "mainEntity": [
            {"@type": "Question", "name": texto(q), "acceptedAnswer": {"@type": "Answer", "text": texto(r)}} for q, r in FAQ]},
    ]
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": gr}, ensure_ascii=False, separators=(",", ":")) + "</script>"


JS = r"""
(function(){try{var r=document.getElementById("lbcf");if(!r)return;
var n=new Date(),a=n.getFullYear()-2014-(n<new Date(n.getFullYear(),11,14)?1:0);
function set(s,v){[].forEach.call(r.querySelectorAll(s),function(e){if(e.textContent!==v)e.textContent=v})}
set("[data-cf-anos]",String(a));
function meta(t){var m=document.querySelector('meta[name="description"]');if(!m){m=document.createElement("meta");m.setAttribute("name","description");document.head.appendChild(m)}m.setAttribute("content",t)}
function desc(nota,tot){return "A LojaBit é confiável? Nota "+nota+" no Google em "+tot+" avaliações, loja física em Volta Redonda desde 2015 e histórico no Reclame Aqui. Confira cada prova na fonte."}
meta(desc("__NOTA__","__TOTAL__"));
if(!document.querySelector('link[rel="canonical"]')){var c=document.createElement("link");c.rel="canonical";c.href="__URL__";document.head.appendChild(c)}
function dados(){var g=window.__lbx&&window.__lbx.avG;if(!g||!g.total)try{var t=JSON.parse(localStorage.getItem("lbVitrine1")||"null");g=t&&t.d&&t.d.google}catch(e){}return g&&g.total?g:null}
var k=0;(function vivo(){var g=dados();if(!g){if(++k<15)setTimeout(vivo,800);return}
var tot=String(g.total).replace(/\B(?=(\d{3})+(?!\d))/g,"."),nota=Number(g.nota||4.9).toFixed(1).replace(".",",");
set("[data-lbav]",tot);set("[data-lbnota]",nota);meta(desc(nota,tot));
var ct=g.comTexto;if(ct&&g.temas&&g.temas.length){set("[data-cf-txt]",String(ct));
g.temas.forEach(function(t){var li=r.querySelector('[data-cf-tema="'+t.t+'"]');if(!li||!t.n)return;li.querySelector("b").textContent=t.n;li.querySelector("i").style.width=Math.min(100,Math.round(t.n*100/ct))+"%"})}
})();
}catch(e){}})();
"""


def pagina():
    js = JS.replace("__NOTA__", G["nota"]).replace("__TOTAL__", TOTAL).replace("__URL__", URL)
    js = re.sub(r"\n\s*", "", js.strip())
    css = re.sub(r"\n\s*", "", CSS.strip())
    css = re.sub(r"(?<=[{;])([^{};]+:[^{};]+?)(?=[;}])", lambda m: m.group(1) if (m.group(1).lstrip().startswith("--") or "!important" in m.group(1)) else m.group(1) + "!important", css)
    return "<style>%s</style>\n%s\n%s\n<script>%s</script>" % (css, corpo(), jsonld(), js)


if __name__ == "__main__":
    p = pagina()
    for ruim in ("réplica", "contratipo", "clone", "dupe"):
        assert ruim not in p.lower(), ruim
    os.makedirs(os.path.join(AQUI, "out"), exist_ok=True)
    open(os.path.join(AQUI, "out", D["slug"] + ".html"), "w", encoding="utf-8").write(p)
    json.dump({"slug": D["slug"], "titulo": D["titulo"], "meta": meta(), "url": URL, "bytes": len(p.encode("utf-8")), "meta_len": len(meta())},
              open(os.path.join(AQUI, "out", "meta.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(p.encode("utf-8")), "bytes;", "meta", len(meta()), "caracteres;", len(texto(corpo()).split()), "palavras")
