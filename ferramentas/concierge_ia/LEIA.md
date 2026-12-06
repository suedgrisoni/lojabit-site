# Concierge com IA — o intermediário (Google Apps Script)

O concierge do site conversa com a IA por meio deste script, que fica no Google do Nevander (Apps Script).
A chave da IA fica só nas Propriedades do script; nunca no site nem neste repositório.

## O que ele faz em cada pergunta
1. Tira dados pessoais da pergunta (CPF, CNPJ, e-mail, telefone, cartão, CEP).
2. Escolhe até 30 perfumes à venda que têm a ver com a pergunta (catálogo `concierge/base.json`, o mesmo do site).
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
