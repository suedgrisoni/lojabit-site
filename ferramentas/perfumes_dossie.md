# Dossiê robusto dos perfumes: como pesquisar e escrever

Pedido do Nevander (06/12/2026): cada perfume ganha um dossiê cheio de informação e curiosidades sobre:

- o perfume;
- quem criou;
- a casa.

O dossiê aparece na página do perfume e no concierge. Vale para os perfumes novos e, aos poucos, para todos os antigos: todo dia, os novos e mais um lote.

## O que aparece na página (antes de "Perguntas frequentes")

| Seção | De onde vem |
|---|---|
| **A história do {perfume}** | `hist` em `perfumes_dossie_perfumes.json` |
| **Quem criou o {perfume}** | `perfumes_dossie_perfumistas.json` (só quando o perfumista é conhecido) |
| **A {casa} em N momentos** ou **Conheça a {casa}** | `perfumes_dossie_casas.json` (linha do tempo com 4 datas ou mais; senão um parágrafo) |
| **Você sabia?** | curiosidades do perfume + 1 do perfumista + 1 da casa, em rodízio |

`ferramentas/perfumes_dossie.py` monta e grava as seções; o concierge (`ferramentas/concierge.py`, função `dossie_em_dia`) lê os mesmos arquivos.

## Rotina do dia

1. Rode `python3 ferramentas/perfumes_dossie.py --fila 20`.
   - Mostra os próximos perfumes sem dossiê, os mais novos primeiro.
   - Mostra as casas que faltam.
   - Os perfumes que entraram no site hoje vêm sempre no topo; faça todos eles e complete com os antigos até 20.
2. Para cada casa que falta, pesquise e escreva a ficha da casa (uma vez por marca; serve para todos os perfumes dela).
3. Para cada perfume:
   - Confira o perfumista na Ficha técnica da página e numa fonte.
   - Se ele ainda não tem ficha em `perfumes_dossie_perfumistas.json`, escreva a dele.
   - Escreva a ficha do perfume.
4. Rode `python3 ferramentas/perfumes_dossie.py --conferir` (tem de dar "ok") e `--mostrar ID` em 2 ou 3 perfumes para ler o resultado.
5. Grave: `python3 ferramentas/perfumes_dossie.py --gravar ID ID ...`. Ele confere e guarda a descrição antiga.
   - Resposta "ok": gravou.
   - Resposta "fora do padrão": a página ainda não tem o dossiê básico; deixe para o dia seguinte.
6. Confira 1 ou 2 páginas públicas (curl) e faça commit só dos 3 JSONs: `git add ferramentas/perfumes_dossie_*.json`.
   - Mensagem: "Dossiê dos perfumes: N perfumes (AAAA-MM-DD)".
   - Depois: git fetch + rebase origin/main e push.
   - O concierge pega sozinho na próxima rodada do robô dos carrosséis (5x ao dia).

## Fontes

Use só fatos com fonte e anote as URLs em `fontes`.

| Use | Não use |
|---|---|
| Wikipédia (pt, en, fr) | comentários de usuários e fóruns |
| site oficial da marca (história, sobre, página do perfume) | "dizem que" |
| revistas de moda e beleza (Vogue, Harper's Bazaar, Elle, GQ, WWD) | IA |
| revistas de perfumaria (Nez, Osmoz, Fragrantica: só as matérias, não os comentários) | blogs sem autor |
| entrevistas com o perfumista | |
| para casas árabes: Gulf News, The National, Khaleej Times | |

Regras sobre as fontes:

- **Fontes que discordam:** deixe o fato de fora. Ex.: o número da rua da primeira loja da Chanel aparece diferente em duas fontes, então ficou só "na Rue Cambon".
- **Perfume sem nada confiável:** grave `{"pular": "AAAA-MM-DD"}` no lugar da ficha. Ele volta para a fila em 60 dias.

## Formato

### Casa: `perfumes_dossie_casas.json`, chave = marca exatamente como no site

- `intro`: 1 a 3 frases (de onde vem, quem fundou, o que a casa tem de especial).
- `linha`: de 4 a 12 momentos `["ano", "fato"]`, do mais antigo para o mais novo; o primeiro é a fundação.
  - Pode `"anos 1980"`.
  - Sem datas confiáveis, deixe `[]`: a página mostra "Conheça a {casa}" com a `intro` (por isso ela pode ter 3 frases).
- `vs`: 2 a 5 curiosidades `["Título curto", "Uma ou duas frases."]`.
- `fontes`.

### Perfumista: `perfumes_dossie_perfumistas.json`, chave = nome completo

- `quem`: 2 ou 3 frases (de onde é, formação, casa onde trabalha ou trabalhou, estilo).
- `obras`: até 5 criações mais conhecidas, `"Nome (ano)"`.
- `vs`: 1 a 3 curiosidades.
- `fontes`.

### Perfume: `perfumes_dossie_perfumes.json`, em `produtos`, chave = id do produto no site

- `curto`: o nome curto do perfume, como na página.
- `casa`: a marca, exatamente como em `--fila`.
- `art`: `"a"` quando o nome pede "a" (ex.: "a La Vie Est Belle"); senão `"o"`.
- `perf`: lista com os nomes exatos dos perfumistas que têm ficha, ou `[]`.
- `hist`: 2 parágrafos de até 600 caracteres.
  - O primeiro conta quando e como nasceu (ano, a ideia, o nome).
  - O segundo conta o que ele tem de especial (campanha, rosto, prêmio, ingrediente, sucesso, versões da linha).
- `vs`: 2 a 4 curiosidades do perfume.
- `fontes`, `data` (AAAA-MM-DD).

## Regras do texto

- **Língua e tom:**
  - Português do Brasil, frases curtas.
  - Tom de especialista que conversa com o cliente.
  - Sempre pelo lado positivo.
- **Proibido:** "réplica", "contratipo", "clone", "cópia", "imitação", "dupe", "inspirado", preço, "barato", emojis e exclamações.
  - Para falar de origem use "nasceu de", "a ideia veio de".
- **Sem polêmica:** nada de política, guerra, processo judicial ou escândalo, nem de críticas ou notas baixas. Morte de fundador só como fato, sem drama.
- **Outros perfumes:**
  - Pode citar as obras do perfumista e as versões da mesma linha.
  - Não compare com perfume de outra marca como se fosse cópia.
- **Notas:** não invente nem contradiga a pirâmide da página. Na história, cite no máximo 3 ou 4 notas, e só as que estão na página.
- **Fontes:** não cite o nome delas no texto ("segundo a Fragella").
- **Nomes:** sem letras com mácron (escreva "Kintaro", não "Kintarō").
- **Conferência:** `--conferir` barra palavras proibidas e parágrafos longos demais.

## Cremes, body splash e skincare (desde 06/12/2026)

- Fila: `python3 ferramentas/perfumes_dossie.py --fila-outros 10` (itens de `concierge/outros.json` sem dossiê e marcas que faltam).
- Na página entram 2 seções antes de "Perguntas frequentes": a marca ("A {marca} em N momentos" ou "Conheça a {marca}", da mesma
  `perfumes_dossie_casas.json`) e "Você sabia?" (curiosidades do item + 1 da marca).
- Item em `perfumes_dossie_perfumes.json`: `curto`, `casa`, `art: "o"`, `perf: []`, `hist: []`, `vs` (1 a 3), `fontes`, `data`.
  - Boas curiosidades: a linha ou o perfume que dá nome à fragrância (quando é da mesma marca ou a página já cita), o ativo do
    skincare (o que é, de onde vem, quando surgiu).
  - Sem promessa de resultado de saúde e sem comparar com marca de outra empresa como cópia.
- O concierge mostra a 1ª curiosidade nos cartões desses itens (`concierge/outros.json`, campo `vs`).
- Já feitos em 06/12/2026: Medicube (5 itens) e o Creme Corporal Angel (Mugler); marcas com ficha: Medicube, Victoria's Secret,
  Mugler, Armaf. Sem fonte confiável ainda: Maison Alhambra, Ard Al Zaafaran, Isabelle La Belle.
