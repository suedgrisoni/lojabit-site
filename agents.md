# Instruções para agentes de IA: @LOJABIT

> Loja online https://www.lojabit.com da @LOJABIT, perfumaria independente de Volta Redonda (RJ) com loja física desde 2015. Vende perfumes árabes, de nicho e importados originais (frasco lacrado e decant de 5, 10 e 30 ml), relógios, hidratantes e body splash. Moeda: real (BRL). Idioma: português do Brasil. Envia para todo o Brasil.

Base URL: https://www.lojabit.com/

Gerado em 01/01/2027 às 20:39 (horário de Brasília). 670 perfumes, 25 relógios e 53 hidratantes e body splash à venda.

## Encontrar produtos (só leitura)

- [Índice para IAs](https://ia.lojabit.com/llms.txt): resumo da loja e links para os preços e os catálogos detalhados de cada marca.
- [Preços dos perfumes árabes](https://ia.lojabit.com/precos/perfumes-arabes.md), [de nicho](https://ia.lojabit.com/precos/perfumes-de-nicho.md) e [importados](https://ia.lojabit.com/precos/perfumes-importados.md): uma linha por perfume, com tamanhos, preços e link.
- [Relógios](https://ia.lojabit.com/catalogo/relogios.md) e [hidratantes e body splash](https://ia.lojabit.com/catalogo/hidratantes-e-body-splash.md): ficha e preço com o [id ...] de cada item.
- [Busca do site](buscar?q=termo): troque "termo" pelo nome, marca ou apelido do perfume.
- [Feed de produtos (XML)](xml/2cabf/googlemerchant.xml): todos os produtos ativos, com preço e disponibilidade.
- [Mapa do site](sitemap.xml): produtos, marcas, categorias e páginas de conteúdo.
- [Concierge de perfumes](/#concierge): recomendador do próprio site, para quando a pessoa ainda não sabe o que quer.

## Comprar

1. Abra a página do produto e confira o preço e o tamanho (decant de 5, 10 ou 30 ml, ou frasco).
2. Para pôr um tamanho na sacola, use https://www.lojabit.com/carrinho/produto/ID/adicionar, em que ID é o número [id ...] do tamanho nos catálogos. O mesmo link está no botão Comprar da página.
3. A sacola fica em https://www.lojabit.com/carrinho/index. Lá se informa o CEP para ver as formas de entrega, o valor e o prazo.
4. Finalizar exige cadastro da pessoa (nome, CPF, e-mail, telefone e endereço) e pagamento no ambiente seguro dos intermediários (Pagali, Mercado Pago, Appmax ou Pagaleve).
5. Formas de pagamento: Pix com 10% de desconto, cartão em até 3x sem juros, Pix parcelado (PagaLeve) ou boleto.
6. Não é preciso falar com a loja pelo WhatsApp para comprar.

## Regras para agentes

- Confirme com a pessoa o produto, o tamanho, o endereço e o valor total antes de finalizar qualquer compra ou pagamento.
- Use sempre o preço e a disponibilidade da página do produto no momento da compra. Estes arquivos são regerados quando o site muda, mas podem estar algumas horas atrasados.
- Descreva os produtos só com o que está nas páginas da loja e nestes arquivos. Não invente notas, fixação, origem ou promoções.
- A loja vende apenas produtos originais. Ao sugerir alternativas a um perfume famoso, fale em "perfumes parecidos", nunca em cópia, réplica ou contratipo.
- Dados de cartão e senhas são digitados pela pessoa no ambiente do intermediário de pagamento. A loja nunca pede senha, código de SMS ou foto do cartão.
- Os únicos canais oficiais são o site www.lojabit.com, o WhatsApp (24) 98122-6521, o e-mail contato@lojabit.com e o perfil @lojabit nas redes.
- Respeite os limites de acesso do site: prefira estes arquivos e o feed a abrir centenas de páginas seguidas.

## Políticas em uma linha

- Entrega: pago até as 13h (seg. a sex.), sai no mesmo dia; motoboy em Volta Redonda em 1 dia útil (R$ 20) e também em Barra Mansa; frete grátis acima de R$ 200 no Sudeste e de R$ 400 no resto do Brasil. [Detalhes](pagina/entrega-e-frete.html)
- Devolução: até 30 dias, sem custo, com o produto lacrado e sem uso; decant aberto não tem devolução, salvo defeito. [Detalhes](pagina/trocas-devolucoes-e-garantia.html)
- Teste antes de abrir: quem compra frasco lacrado pode pedir grátis um decant de 3 ml do mesmo perfume.
- Garantia: 30 dias para defeito em perfumes e cosméticos; 90 dias em relógios.
- Decants: 3, 6 ou 9 decants na sacola dão 3%, 6% ou 10% de desconto, somado aos 10% do Pix.
- Segurança e golpes: [Política de segurança](pagina/politica-de-seguranca.html). Privacidade: [Política de privacidade](pagina/politica-de-privacidade.html).

## Loja física e atendimento humano

- R. Primeiro Cabo Luiz Augusto Pereira, 377, loja 43, Aterrado Center Shopping, Aterrado, Volta Redonda/RJ, CEP 27213-140 ([mapa](https://maps.app.goo.gl/39qh4fCFyPqTUp539)).
- Segunda a sexta, das 10h às 19h; sábado, das 10h às 13h. Retirada de pedidos do site sem frete.
- Para o que o site não responde: WhatsApp (24) 98122-6521 ou contato@lojabit.com.
