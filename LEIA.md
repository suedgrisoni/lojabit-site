# Ramo "loja" — catálogo das lojas do Facebook, Instagram e WhatsApp da @LOJABIT

Criado em 11/12/2026. Gerado de hora em hora pelo robô `.github/workflows/loja.yml` (ramo main),
com o script `ferramentas/loja/gerar.py`. Não editar à mão: o robô refaz os arquivos.

- `feed.csv` — fonte de dados "Lojas: decants e frascos (site)" do catálogo LOJABIT 2022 no Gerenciador de Comércio.
  Cada perfume vira 2 produtos: "Decant 5, 10 ou 30 ml · <perfume>" (tamanho para escolher) e
  "Frasco lacrado 100 ml · <perfume>". Todos com `disabled_capabilities ['da']`: não entram nos anúncios de catálogo.
- `esconder.csv` — fonte complementar: tira das lojas (`mini_shops`) os produtos antigos de perfume do catálogo
  (um item por perfume, com preço do 5 ml e foto do frasco). Eles continuam valendo nos anúncios.
- `fotos.json` — de onde veio cada foto (`pc` = fotos de decant do PC do Nevander; `gerada` = gerada pelo robô
  no mesmo modelo das fotos do site, para perfume novo ou sem foto no PC).
- `img/<código do perfume>/decant-5ml.jpg`, `decant-10ml.jpg`, `decant-30ml.jpg`, `frasco-100ml.jpg` — 1000 px.
- `status.json` — resumo da última rodada (quantos produtos, fotos geradas, erros).

Para trocar uma foto: substitua o arquivo em `img/...` com o mesmo nome e apague a linha `"h"` dela no `fotos.json`
(o robô recalcula e a Meta baixa a foto nova). Para refazer uma foto gerada: apague a entrada dela no `fotos.json`.
