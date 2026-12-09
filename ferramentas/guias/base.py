# Base comum das páginas de dúvida da @LOJABIT (09/12/2026)
import json, re, html as H

SITE = "https://www.lojabit.com"
HOJE = "2026-12-09"
HOJE_TXT = "9 de dezembro de 2026"
LOJA_END = "Rua Primeiro Cabo Luiz Augusto Pereira, 377, Loja 43"
HORARIO = "segunda a sexta, das 10h às 19h; sábado, das 10h às 13h"
ATUAL = '<p><em>Atualizado em %s, pela equipe da @LOJABIT, perfumaria familiar de Volta Redonda (RJ) criada em 2014.</em></p>' % HOJE_TXT


def a(href, txt):
    return '<a href="%s">%s</a>' % (href, txt)


def g(slug, txt):
    """link para uma guia (página de conteúdo)"""
    return a("/pagina/%s.html" % slug, txt)


def texto(s):
    s = re.sub(r"<[^>]+>", "", s)
    return re.sub(r"\s+", " ", H.unescape(s)).strip()


# Assuntos (clusters). Cada item: (slug, título curto do link)
ASSUNTOS = {
    "comprar": ("Comprar original e sem medo", [
        ("guia-perfume-importado-original", "Como comprar perfume importado original"),
        ("guia-perfume-arabe-original", "Perfume árabe é original?"),
        ("guia-codigo-de-lote-do-perfume", "Código de lote: onde fica e o que diz"),
        ("guia-perfume-apc", "Perfume APC: o que é e se vale a pena"),
        ("e-seguro-comprar-na-lojabit", "É seguro comprar na @LOJABIT?"),
    ]),
    "tamanhos": ("Decants e tamanhos", [
        ("guia-decant-de-perfume", "O que é decant"),
        ("guia-tamanho-de-perfume", "Quanto dura cada tamanho, de 5 a 100 ml"),
        ("guia-perfume-apc", "Perfume APC"),
    ]),
    "uso": ("Fixação e uso", [
        ("guia-fixacao-e-projecao", "Fixação e projeção: o que são"),
        ("guia-quantas-borrifadas-de-perfume", "Quantas borrifadas usar e onde passar"),
        ("guia-nao-sinto-meu-perfume", "Não sinto mais o meu perfume"),
        ("guia-edp-edt-extrait-diferenca", "EDT, EDP e Extrait: a diferença"),
    ]),
    "cuidados": ("Validade e cuidados", [
        ("guia-validade-do-perfume", "Perfume vence?"),
        ("guia-perfume-estragou", "Como saber se o perfume estragou"),
        ("guia-onde-guardar-perfume", "Onde guardar perfume"),
        ("guia-codigo-de-lote-do-perfume", "Código de lote e data de fabricação"),
    ]),
    "escolher": ("Escolher e presentear", [
        ("melhores-perfumes-arabes-masculinos", "Melhores árabes masculinos"),
        ("melhores-perfumes-arabes-femininos", "Melhores árabes femininos"),
        ("guia-perfume-arabe-para-o-calor", "Perfume árabe para o calor"),
        ("guia-perfume-de-presente", "Perfume de presente sem errar"),
        ("guia-perfume-com-feromonio", "Perfume com feromônio funciona?"),
    ]),
}


def bloco_assunto(slug, chave):
    nome, itens = ASSUNTOS[chave]
    sel = [(s, t) for s, t in itens if s != slug]
    links = " · ".join(g(s, t) for s, t in sel)
    fim = "" if sel and sel[-1][1].endswith("?") else "."
    return ('<p><strong>Mais sobre %s:</strong> %s%s</p>\n'
            '<p>Todas as dúvidas, por assunto: %s.</p>') % (
        nome.lower(), links, fim, g("guias-de-perfume", "Guias de Perfume"))


def rodape():
    return ('<p><strong>Ficou com dúvida?</strong> Pergunte ao %s, que responde na hora, ou passe na nossa loja física no '
            'Aterrado Center Shopping (%s), em Volta Redonda: %s.</p>') % (
        a("/#concierge", "concierge de perfumes do site"), LOJA_END, HORARIO)


def faq_html(titulo, faq):
    out = ["<h2>%s</h2>" % titulo]
    for q, r in faq:
        out.append("<h3>%s</h3>\n<p>%s</p>" % (q, r))
    return "\n".join(out)


def jsonld(slug, titulo, resumo, faq, itens=None, publicado=HOJE):
    url = "%s/pagina/%s.html" % (SITE, slug)
    gr = [
        {"@type": "Article", "@id": url + "#artigo", "headline": titulo, "description": resumo,
         "inLanguage": "pt-BR", "datePublished": publicado, "dateModified": HOJE,
         "mainEntityOfPage": url, "author": {"@id": SITE + "/#loja"}, "publisher": {"@id": SITE + "/#loja"}},
        {"@type": "BreadcrumbList", "@id": url + "#trilha", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Página inicial", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Guias de perfume", "item": SITE + "/pagina/guias-de-perfume.html"},
            {"@type": "ListItem", "position": 3, "name": titulo, "item": url}]},
    ]
    if itens:
        gr.append({"@type": "ItemList", "@id": url + "#lista", "name": titulo,
                   "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "url": SITE + u}
                                       for i, (n, u) in enumerate(itens)]})
    if faq:
        gr.append({"@type": "FAQPage", "@id": url + "#perguntas", "mainEntity": [
            {"@type": "Question", "name": texto(q), "acceptedAnswer": {"@type": "Answer", "text": texto(r)}}
            for q, r in faq]})
    return '<script type="application/ld+json">' + json.dumps(
        {"@context": "https://schema.org", "@graph": gr}, ensure_ascii=False, separators=(",", ":")) + "</script>"


def pagina(p):
    """p: dict com slug, titulo, meta, resumo, curta, corpo, faq_titulo, faq, assunto, itens"""
    partes = ['<p><strong>Resposta curta:</strong> %s</p>' % p["curta"], ATUAL, p["corpo"].strip(),
              faq_html(p["faq_titulo"], p["faq"]), rodape(), bloco_assunto(p["slug"], p["assunto"]),
              jsonld(p["slug"], p["titulo"], p["resumo"], p["faq"], p.get("itens"))]
    return "\n".join(partes)
