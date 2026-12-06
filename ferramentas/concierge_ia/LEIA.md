# Concierge com IA — o intermediário (Google Apps Script)

O concierge do site conversa com a IA por meio deste script, que fica no Google do Nevander (Apps Script).

**Conta: suedgrisoni@gmail.com** (tudo da LOJABIT fica nela; nada na nevanderg@gmail.com).
- Projeto: "Concierge LOJABIT (IA)" — https://script.google.com/u/1/home/projects/1T7FeNAHwNhAkZQuuNevs0rJmFyswNG0VUF1EPMX6gXYvn7TZyADcdrzt/edit
- Implantação "Concierge v1 - site" (versão 1, 06/12/2026): https://script.google.com/macros/s/AKfycbyadrUq7cZc4qD_aqr1KIREPKLbpihRR_V7DqlmkDlmMeTTEiLEJUpfG8Ds_kRFqxRKjQ/exec
- Planilha das perguntas: https://docs.google.com/spreadsheets/d/1KZVsC7kXj5tck0WWEvTat0RRwNcGJT4DhB74HScy91o
A chave da IA fica só nas Propriedades do script; nunca no site nem neste repositório.

## Como ele pensa (desde a versão 4, 06/12/2026)
1. **Triagem** (Claude Haiku 5.5, rápido e barato): lê o CATÁLOGO INTEIRO (todos os perfumes ativos, com acordes, notas,
   fixação, projeção, ocasiões, preço "a partir de" e os perfumes famosos que cada um lembra) e escolhe até 12 candidatos
   pelo sentido do pedido. Também anota em 1 ou 2 frases o que o cliente quer de fato.
2. **Consultor** (Claude Sonnet 5.5): recebe as FICHAS completas dos 6 melhores (o que a loja escreveu + pirâmide + como evolui +
   tamanhos e preços + **o que quem usa diz**: prós, contras, "lembra" com % de quem concorda, estações, avaliação) e pode pedir
   mais fichas sozinho (ferramenta `fichas`). Responde com texto, perfumes, rótulo de cada um ("Mais parecido", "Para o dia"...),
   sugestões de próxima pergunta e um **perfil** do gosto do cliente, que o site devolve na pergunta seguinte.
3. Perfume famoso citado que a loja não tem ("uso Bianco Latte", "Baccarat Rouge"): o código acha, na base de semelhança,
   os perfumes da loja que a comunidade compara com ele e entrega as fichas deles ao consultor.

**Base de conhecimento (privada):** planilha "Concierge LOJABIT - conhecimento dos perfumes (privado)" no Drive da conta
suedgrisoni (id na propriedade `CONHECIMENTO_ID`; padrão no código). Feita com `ferramentas/concierge_conhecimento.py` a partir
das bases que a loja já puxou (ScentRev, Fragella e base compilada, na pasta Projetos Claude do PC). Os dados de terceiros
NÃO vão para o GitHub. Para atualizar: rodar o script e subir o CSV como planilha nova (ou substituir o conteúdo) e trocar o id.

**A base se atualiza sozinha (desde 06/12/2026):**
- Robô diário no próprio Apps Script (`atualizarConhecimento`, gatilho das 6h criado por `instalarRobo`): perfume à venda que
  ainda não está na planilha é buscado na Fragella (`FRAGELLA_KEY` nas Propriedades, colada pelo Nevander), o Claude Haiku confere
  se é MESMO aquele perfume (flanker, concentração, gênero) e a linha entra na planilha. Não achou: `{"sem_dados": data}` e tenta
  de novo em 30 dias. Relatório de cada rodada na aba "robô" da planilha. Até 20 perfumes por dia (`ROBO_POR_DIA`).
  O robô também junta a aba **"entrada"** (o que a tarefa semanal gravou) e escreve a aba **"falta_scentrev"** (perfumes à venda
  sem "lembra", não tentados nos últimos 60 dias, até 60), que é a fila da tarefa semanal.
- Tarefa semanal do Claude ("Concierge: parecidos da ScentRev (semanal)", quintas 15h37): no Chrome do Nevander (Playground da
  ScentRev logado), lê "falta_scentrev", cola `ferramentas/concierge_scentrev.js` na aba do Playground (que precisa ficar visível),
  busca, casa pelas regras de flanker, puxa os perfis e grava as linhas na aba "entrada". Uma conta só, até 290 consultas por dia,
  uma por vez com pausa; nunca faz login nem cria conta. Quem não foi achado ganha `sr_tentado` e volta em 60 dias.
- Por que isso existe: os perfumes novos dependiam da tarefa "Dossiê diário dos perfumes novos", pausada em 24/11/2026 a pedido do
  Nevander (limite de uso do Claude). Em 06/12 havia 103 perfumes ativos sem dados.

**Regras de venda pedidas pelo Nevander (06/12/2026, versão 9):**
- Frasco lacrado primeiro: a triagem vê no catálogo "F" (tem frasco, preço do frasco) ou "D" (só decant) e o consultor sugere
  o ml do frasco. Decant só quando o cliente quer provar, pede decant/kit, o valor não alcança o frasco ou recusa o frasco;
  na primeira vez explica o que é decant com o texto da loja. No site (v2/concierge.src.js) os cartões mostram só os
  tamanhos de frasco, com "Prefere provar antes? Ver decants"; ao escolher um decant a foto vira a do decant do anúncio.
- Só o lado bom: os contras não vão para a ficha; avaliação só quando é boa (`positivos()`); comparações pelo ponto forte.
- A ficha usa também o compilado da loja (resumo, ano, perfumista, origem da marca, público, fixação com horas, projeção,
  frio/calor, popularidade, nota), gravado na planilha por `concierge_conhecimento.py ... --campos resumo,ano,...`
  (passa pela aba "entrada"). Termos em inglês das bases viram português na hora (`pt()`).

Custo médio: ~US$ 0,03 por pergunta (triagem ~US$ 0,005 + consultor ~US$ 0,025); tempo ~10 a 12 s. A planilha das perguntas
mostra o custo e o tempo de cada etapa (coluna "Etapas").

## O que ele faz em cada pergunta
1. Tira dados pessoais da pergunta (CPF, CNPJ, e-mail, telefone, cartão, CEP).
2. Triagem + fichas (acima), sempre só com perfumes à venda (catálogo `concierge/base.json`, o mesmo do site).
3. Chama a IA (Claude; Gemini só se não houver chave do Claude) com regras fixas: só esses perfumes, explicar o porquê,
   borrifadas e tamanhos da casa, sem preço exato, sem "réplica/contratipo/inspirado", sem pedir dados pessoais.
4. Confere a resposta: só ids da lista, tamanho válido, palavras proibidas trocadas, texto curto.
5. Grava a pergunta sem identificação na planilha "Concierge LOJABIT - perguntas dos clientes (sem identificação)".

Preço e estoque: quem mostra é o site, conferindo na página do perfume na hora. Sacola: só com o toque do cliente.

## Custos e travas
- `ORCAMENTO_DIA_USD` (padrão 3): passou de 80% no dia, troca para o `MODELO_RESERVA` (Haiku); passou de 100%, a IA para
  até o dia seguinte e o site segue só com as regras da casa.
- `LIMITE_SESSAO` (padrão 25): perguntas por visitante a cada 6 horas.
- `LIGADO=0` desliga a IA na hora, sem mexer no site.
- Créditos do plano Max (US$ 100 por mês na API do Claude): quando acabam, a API para; nada é cobrado no plano.

## Instalar / atualizar
1. script.google.com → projeto "Concierge LOJABIT (IA)" → colar `Code.gs`.
2. Executar `setup` uma vez (cria a planilha e pede as permissões).
3. Configurações do projeto → Propriedades do script → `CLAUDE_KEY` = chave do Console (quem cola é o Nevander).
4. Implantar → Nova implantação → App da Web · Executar como: eu · Quem pode acessar: qualquer pessoa.
   Para atualizar o código: Implantar → Gerenciar implantações → editar → Nova versão (o endereço não muda).
5. O endereço `/exec` vai em `v2/concierge.src.js` (variável `IA`) → `python3 v2/publicar.py "..."`.
6. Teste: executar `testar` no editor, ou `curl -L -d '{"q":"doce para a noite"}' <endereço>`.
