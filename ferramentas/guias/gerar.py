# Gera as páginas novas, a página Guias de Perfume e as edições das guias antigas (09/12/2026)
import json, os, re
from base import a, g, ASSUNTOS, bloco_assunto, jsonld, pagina, ATUAL, SITE, HOJE, texto
from novas import P

OUT = "out"
os.makedirs(OUT + "/novas", exist_ok=True)

man = []
for p in P:
    html = pagina(p)
    open("%s/novas/%s.html" % (OUT, p["slug"]), "w").write(html)
    man.append({"slug": p["slug"], "titulo": p["titulo"], "meta": p["meta"], "assunto": p["assunto"], "tipo": p["tipo"]})

# ------------------------------------------------------------ página Guias de Perfume (hub)
UMA = {
    "guia-perfume-importado-original": "loja com endereço e nota fiscal, lote igual na caixa e no frasco e preço coerente.",
    "guia-perfume-arabe-original": "é original da marca árabe; falsa é a cópia do próprio perfume árabe.",
    "guia-codigo-de-lote-do-perfume": "onde fica, o que não é lote e como ver a data de fabricação.",
    "guia-perfume-apc": "o frasco original já usado em parte, com caixa e tampa, por menos que o lacrado.",
    "e-seguro-comprar-na-lojabit": "loja física em Volta Redonda desde 2015 e só produtos originais.",
    "guia-decant-de-perfume": "uma porção do perfume original num frasco menor, para provar antes do frasco.",
    "guia-tamanho-de-perfume": "5 ml rendem de 50 a 70 borrifadas; 100 ml, de 1.000 a 1.400.",
    "guia-fixacao-e-projecao": "fixação é quanto o perfume dura; projeção é até onde ele chega.",
    "guia-quantas-borrifadas-de-perfume": "de 2 a 4 para a maioria, nos pontos quentes e na roupa.",
    "guia-nao-sinto-meu-perfume": "é a adaptação do olfato; quem chega perto continua sentindo.",
    "guia-edp-edt-extrait-diferenca": "quanto de essência cada um tem e qual costuma durar mais.",
    "guia-validade-do-perfume": "fechado, dura anos; aberto, muitos fabricantes indicam até 36 meses.",
    "guia-perfume-estragou": "saída azeda, álcool que não passa e notas frescas que sumiram.",
    "guia-onde-guardar-perfume": "no armário, de preferência na caixa; nunca no banheiro ou no carro.",
    "melhores-perfumes-arabes-masculinos": "8 escolhas originais, do dia a dia à noite.",
    "melhores-perfumes-arabes-femininos": "7 escolhas originais, dos florais aos doces.",
    "guia-perfume-arabe-para-o-calor": "cítricos, aquáticos e almíscares limpos que funcionam no verão.",
    "guia-perfume-de-presente": "as pistas para acertar e por que o kit de decants é a escolha mais segura.",
    "guia-perfume-com-feromonio": "o que os estudos dizem e o que realmente atrai.",
}
TIT = {}
for k, (nome, itens) in ASSUNTOS.items():
    for s, t in itens:
        TIT.setdefault(s, t)
TIT.update({p["slug"]: p["titulo"].split(":")[0] if p["slug"] in ("guia-perfume-apc",) else TIT.get(p["slug"]) for p in P})
TIT.update({
    "guia-perfume-importado-original": "Como comprar perfume importado original sem cair em golpe",
    "guia-perfume-arabe-original": "Perfume árabe é original? Como saber e onde comprar",
    "guia-codigo-de-lote-do-perfume": "Código de lote do perfume",
    "guia-perfume-apc": "Perfume APC: o que é e se vale a pena",
    "e-seguro-comprar-na-lojabit": "É seguro comprar na @LOJABIT?",
    "guia-decant-de-perfume": "O que é decant de perfume?",
    "guia-tamanho-de-perfume": "Quanto dura um perfume de 5, 10, 30 e 100 ml",
    "guia-fixacao-e-projecao": "Fixação e projeção: o que são",
    "guia-quantas-borrifadas-de-perfume": "Quantas borrifadas usar e onde passar",
    "guia-nao-sinto-meu-perfume": "Não sinto mais o cheiro do meu perfume",
    "guia-edp-edt-extrait-diferenca": "EDT, EDP, Parfum, Extrait e Elixir: a diferença",
    "guia-validade-do-perfume": "Perfume vence? Quanto tempo dura fechado e aberto",
    "guia-perfume-estragou": "Perfume estragou? Os 6 sinais",
    "guia-onde-guardar-perfume": "Onde guardar perfume",
    "melhores-perfumes-arabes-masculinos": "Melhores perfumes árabes masculinos",
    "melhores-perfumes-arabes-femininos": "Melhores perfumes árabes femininos",
    "guia-perfume-arabe-para-o-calor": "Perfume árabe para o calor",
    "guia-perfume-de-presente": "Como escolher perfume de presente sem errar",
    "guia-perfume-com-feromonio": "Perfume com feromônio funciona?",
})
ORDEM_HUB = [
    ("Antes de comprar: original e sem medo", ["guia-perfume-importado-original", "guia-perfume-arabe-original", "guia-codigo-de-lote-do-perfume", "e-seguro-comprar-na-lojabit"]),
    ("Decants, tamanhos e preço", ["guia-decant-de-perfume", "guia-tamanho-de-perfume", "guia-perfume-apc"]),
    ("Escolher e presentear", ["melhores-perfumes-arabes-masculinos", "melhores-perfumes-arabes-femininos", "guia-perfume-arabe-para-o-calor", "guia-edp-edt-extrait-diferenca", "guia-perfume-de-presente", "guia-perfume-com-feromonio"]),
    ("Depois da compra: fixação e uso", ["guia-fixacao-e-projecao", "guia-quantas-borrifadas-de-perfume", "guia-nao-sinto-meu-perfume"]),
    ("Depois da compra: validade e cuidados", ["guia-validade-do-perfume", "guia-perfume-estragou", "guia-onde-guardar-perfume"]),
]
CIDADES = [
    ("Barra Mansa", "perfume-arabe-e-lattafa-em-barra-mansa-envio-no-mesmo-dia"),
    ("Resende", "perfume-arabe-e-importado-em-resende-envio-no-mesmo-dia"),
    ("Pinheiral", "perfume-arabe-e-importado-em-pinheiral-envio-no-mesmo-dia"),
    ("Porto Real", "perfume-arabe-e-importado-em-porto-real-envio-no-mesmo-dia"),
    ("Quatis", "perfume-arabe-e-importado-em-quatis-envio-no-mesmo-dia"),
    ("Piraí", "perfume-arabe-e-importado-em-pirai-envio-no-mesmo-dia"),
    ("Arrozal", "perfume-arabe-e-importado-em-arrozal-pirai-envio-no-mesmo-dia"),
    ("Barra do Piraí", "perfume-arabe-e-importado-em-barra-do-pirai-envio-no-mesmo-dia"),
    ("Itatiaia e Penedo", "perfume-arabe-e-importado-em-itatiaia-e-penedo-envio-no-mesmo-dia"),
    ("Rio Claro", "perfume-arabe-e-importado-em-rio-claro-rj-envio-no-mesmo-dia"),
    ("Valença", "perfume-arabe-e-importado-em-valenca-rj-envio-no-mesmo-dia"),
    ("Vassouras", "perfume-arabe-e-importado-em-vassouras-envio-no-mesmo-dia"),
]
hub = ['<p>Respostas diretas para as dúvidas que os clientes mais mandam para a @LOJABIT, perfumaria familiar de Volta Redonda (RJ) '
       'criada em 2014. Estão organizadas por assunto, de antes da compra até o dia a dia com o perfume.</p>', ATUAL]
itens_hub = []
for nome, slugs in ORDEM_HUB:
    hub.append("<h2>%s</h2>\n<ul>" % nome)
    for s in slugs:
        hub.append("<li>%s: %s</li>" % (g(s, TIT[s]), UMA[s]))
        itens_hub.append((TIT[s], "/pagina/%s.html" % s))
    if nome.startswith("Escolher"):
        hub.append("<li>%s: o original e as opções da loja mais comparadas a ele.</li>" % a("/perfumes-parecidos-com-famosos", "Perfumes parecidos com os famosos"))
    hub.append("</ul>")
hub.append("<h2>Na nossa região</h2>\n<ul>")
hub.append("<li>%s · %s · %s · %s</li>" % (g("loja-de-perfumes-em-volta-redonda", "Loja de perfumes em Volta Redonda"),
           g("perfume-arabe-em-volta-redonda", "Perfume árabe em Volta Redonda"), g("decants-em-volta-redonda", "Decants em Volta Redonda"),
           g("relogios-originais-em-volta-redonda", "Relógios em Volta Redonda")))
hub.append("<li>Cidades vizinhas, com postagem no mesmo dia: %s</li>\n</ul>" % " · ".join(g(s, n) for n, s in CIDADES))
hub.append('<p><strong>Não achou a sua dúvida?</strong> Pergunte ao %s, que responde na hora.</p>' % a("/#concierge", "concierge de perfumes do site"))
url = SITE + "/pagina/guias-de-perfume.html"
hub.append('<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": [
    {"@type": "CollectionPage", "@id": url + "#pagina", "name": "Guias de Perfume", "url": url, "inLanguage": "pt-BR",
     "dateModified": HOJE, "publisher": {"@id": SITE + "/#loja"}},
    {"@type": "BreadcrumbList", "@id": url + "#trilha", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Página inicial", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Guias de perfume", "item": url}]},
    {"@type": "ItemList", "@id": url + "#lista", "name": "Guias de Perfume da @LOJABIT", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "url": SITE + u} for i, (n, u) in enumerate(itens_hub)]},
]}, ensure_ascii=False, separators=(",", ":")) + "</script>")
open(OUT + "/hub.html", "w").write("\n".join(hub))

# ------------------------------------------------------------ edições das guias antigas
# op: ["depois_bloco", "<h2>…</h2>", html]  insere html depois do primeiro </ul>, </ol> ou </p> que vem depois do h2
#     ["depois", "trecho exato", html]       insere html logo depois do trecho
#     ["trocar", "trecho exato", "novo"]    troca todas as ocorrências (precisa existir pelo menos 1)
#     ["leia", assunto]                      troca o parágrafo "Leia também" pelo bloco do assunto
COMUM = [
    ["trocar", "R. Luiz Alves Pereira, 377", "Rua Primeiro Cabo Luiz Augusto Pereira, 377"],
    ["trocar_opc", "Atualizado em 16 de novembro de 2026", "Atualizado em 9 de dezembro de 2026"],
    ["trocar_opc", '"dateModified":"2026-11-16"', '"dateModified":"2026-12-09"'],
]
P_ = lambda x: "<p>%s</p>" % x
ED = {
    "guia-validade-do-perfume": [
        ["depois_bloco", "<h2>Como ler a validade na caixa</h2>", P_("O código do lote também mostra quando o perfume foi feito. Veja %s." % g("guia-codigo-de-lote-do-perfume", "onde fica o código de lote e como ler a data de fabricação"))],
        ["depois_bloco", "<h2>Sinais de que o perfume estragou</h2>", P_("Veja os 6 sinais em detalhes e como testar em 1 hora em %s." % g("guia-perfume-estragou", "perfume estragou: como saber"))],
        ["depois_bloco", "<h2>Como guardar para durar mais</h2>", P_("Banheiro, carro, geladeira ou armário? Explicamos lugar por lugar em %s." % g("guia-onde-guardar-perfume", "onde guardar perfume"))],
        ["depois_bloco", "<h2>Perfume original e validade</h2>", P_("Quer terminar o frasco antes de ele envelhecer? Veja %s." % g("guia-tamanho-de-perfume", "quanto dura cada tamanho, do decant de 5 ml ao frasco de 100 ml"))],
        ["leia", "cuidados"],
    ],
    "guia-decant-de-perfume": [
        ["depois_bloco", "<h2>Quanto dura um decant</h2>", P_("Compare o rendimento e o preço por ml de cada tamanho em %s, e veja %s para o decant render mais." % (
            g("guia-tamanho-de-perfume", "quanto dura um perfume de 5, 10, 30 e 100 ml"), g("guia-quantas-borrifadas-de-perfume", "quantas borrifadas usar")))],
        ["depois_bloco", "<h2>Testar na loja</h2>", P_("Quando o frasco que usamos para os decants chega perto de 50, 40 ou 35 ml, paramos de tirar decants e vendemos o frasco com caixa e tampa, por menos: é a %s." % g("guia-perfume-apc", "APC (apresentação completa)"))],
        ["leia", "tamanhos"],
    ],
    "guia-perfume-arabe-original": [
        ["depois_bloco", "<h2>Como saber se o perfume árabe é original</h2>", P_("Para achar o lote e descobrir a data de fabricação, veja %s." % g("guia-codigo-de-lote-do-perfume", "onde fica o código de lote do perfume"))],
        ["depois_bloco", "<h2>Marcas árabes que a @LOJABIT trabalha</h2>", P_("Perfume árabe não é só doce e pesado: veja %s." % g("guia-perfume-arabe-para-o-calor", "8 perfumes árabes frescos para o calor"))],
        ["depois", "<h3>Perfume árabe fixa bem?</h3>", ""],
        ["trocar", "Entrega por motoboy em 1 dia útil em Volta Redonda e região e envia para todo o Brasil.",
         "Entrega por motoboy em Volta Redonda, posta no mesmo dia para as cidades vizinhas e envia para todo o Brasil."],
        ["leia", "comprar"],
    ],
    "guia-perfume-importado-original": [
        ["depois_bloco", "<h2>Sinais de alerta</h2>", P_("Vai comprar um frasco usado com caixa? Veja %s." % g("guia-perfume-apc", "o que é perfume APC e como conferir"))],
        ["depois_bloco", "<h2>Como conferir o frasco quando chegar</h2>", P_("Não sabe onde fica o lote? Veja %s." % g("guia-codigo-de-lote-do-perfume", "código de lote do perfume: onde fica e como ver a data de fabricação"))],
        ["trocar", "Entrega por motoboy em 1 dia útil em Volta Redonda e região, e envio para todo o Brasil.",
         "Entrega por motoboy em Volta Redonda, postagem no mesmo dia para as cidades vizinhas e envio para todo o Brasil."],
        ["leia", "comprar"],
    ],
    "melhores-perfumes-arabes-masculinos": [
        ["depois_bloco", "<h2>Como escolher</h2>", P_("Para o verão, veja %s. Vai dar de presente? Veja %s." % (
            g("guia-perfume-arabe-para-o-calor", "8 perfumes árabes frescos para o calor"), g("guia-perfume-de-presente", "como escolher perfume de presente sem errar")))],
        ["trocar", "entrega por motoboy em 1 dia útil em Volta Redonda e região,", "entrega por motoboy em Volta Redonda, postagem no mesmo dia para as cidades vizinhas"],
        ["leia", "escolher"],
    ],
    "melhores-perfumes-arabes-femininos": [
        ["depois_bloco", "<h2>Como escolher</h2>", P_("Para o verão, veja %s. Vai dar de presente? Veja %s." % (
            g("guia-perfume-arabe-para-o-calor", "8 perfumes árabes frescos para o calor"), g("guia-perfume-de-presente", "como escolher perfume de presente sem errar")))],
        ["trocar", "entrega por motoboy em 1 dia útil em Volta Redonda e região,", "entrega por motoboy em Volta Redonda, postagem no mesmo dia para as cidades vizinhas"],
        ["leia", "escolher"],
    ],
    "e-seguro-comprar-na-lojabit": [],
}
# o "depois" vazio acima é só marcador; a pergunta de fixação ganha o link no fim da resposta:
ED["guia-perfume-arabe-original"][2] = ["trocar", "A fixação muda de pele para pele, por isso vale provar em decant antes.</p>",
    "A fixação muda de pele para pele, por isso vale provar em decant antes. Entenda %s e %s.</p>" % (
        g("guia-fixacao-e-projecao", "a diferença entre fixação e projeção"), g("guia-edp-edt-extrait-diferenca", "entre Eau de Parfum e Extrait"))]
for s, ops in ED.items():
    ops[:0] = [list(x) for x in COMUM]
    for op in ops:
        if op[0] == "leia":
            op[1] = bloco_assunto(s, op[1])
json.dump(ED, open(OUT + "/edits.json", "w"), ensure_ascii=False, indent=1)

# ------------------------------------------------------------ meta descrições (código do painel 1725073)
META = {m["slug"]: m["meta"] for m in man}
META["guia-validade-do-perfume"] = "Perfume vence, mas devagar: fechado dura anos e aberto, em geral, até 36 meses. Veja como ler a validade, os sinais de que estragou e onde guardar."
META["guias-de-perfume"] = "Dúvidas de perfume respondidas por assunto: original e lote, decants e tamanhos, fixação, validade, presente e perfume árabe para o calor."
json.dump(META, open(OUT + "/meta.json", "w"), ensure_ascii=False, indent=1)
json.dump(man, open(OUT + "/manifesto.json", "w"), ensure_ascii=False, indent=1)
for m in man:
    print(len(open("%s/novas/%s.html" % (OUT, m["slug"])).read()), m["slug"], len(m["meta"]), len(m["titulo"]))
print("hub", len(open(OUT + "/hub.html").read()))
