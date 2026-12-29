# Pedidos do site para a OpenAI (anúncios no ChatGPT)

Criado em 29/12/2026.

## Por que existe

O pixel da OpenAI está no site (painel da Loja Integrada, código "OpenAI Pixel ChatGPT + eventos") e mede página vista,
produto visto e adição ao carrinho. A Loja Integrada só aceita CSS nas páginas de checkout e de pedido finalizado,
então nenhum script roda lá e o pixel não enxerga a compra. O pedido vai pelo servidor, por esta rotina.

## Como funciona

- `pedidos.py` lê na API da Loja Integrada os pedidos criados nos últimos 7 dias, separa os pagos e manda cada um,
  uma única vez, para a OpenAI como `order_created` (na conta de anúncios é a conversão "Pedido no site").
- A data do evento é a hora em que o cliente fez o pedido. O id é sempre `pedido_<número>`, então repetição é descartada pela OpenAI.
- Pedido cancelado, devolvido, em disputa ou com chargeback não é enviado.
- Roda sozinho pelo GitHub (`.github/workflows/pedidos-openai.yml`), duas vezes por hora.
- A lista dos pedidos já enviados fica no cache do GitHub Actions, fora dos arquivos do repositório.

## Privacidade

- Vão para a OpenAI: valor do pedido, itens (código, nome, quantidade, preço) e os dados do cliente embaralhados
  (SHA-256 de e-mail, telefone, primeiro e último nome), mais cidade, estado e CEP da entrega. É assim que a OpenAI liga
  o pedido a quem viu ou clicou no anúncio. E-mail, telefone, nome, CPF e endereço puros nunca saem.
- O repositório é público. O programa não imprime quantidade de pedidos, valores nem dado de cliente; só diz se rodou.

## Chaves (segredos do repositório)

- `LI_TOKEN`: o conteúdo do arquivo `LI.txt`.
- `OPENAI_ADS_KEY`: chave de conversão criada em ads.openai.com > Conversões > Chaves de conversão.

Sem as duas a rotina termina sem fazer nada.

## Testar

- `python3 ferramentas/openai/teste_pedidos.py`: 15 casos com dados inventados, sem falar com ninguém.
- No GitHub, em Actions, rodar a rotina à mão com o modo `validar`: a OpenAI confere o formato e não grava nada.

## Limite conhecido

A Loja Integrada guarda no pedido só o `utm_campaign` (o primeiro que aparece no endereço). O identificador do clique
da OpenAI (`oppref`) não chega ao pedido, então a ligação do pedido com o anúncio é feita pelos dados embaralhados do cliente.
