# Testes

Rodar antes de publicar qualquer versão. Todos os dados são inventados; nunca coloque aqui ZIP, CAR ou nome de gente de verdade.

- Cálculos e regras: `for t in tests/*.cjs; do node $t; done`
- Telas: `pip install playwright pyshp` e `python3 tests/telas/telas.py`. Confere, item por item, a lista [ESSENCIAIS.md](telas/ESSENCIAIS.md).
- Nuvem: `python3 tests/telas/nuvem.py`, com um PostgreSQL local de ensaio (instruções no arquivo).

## Antes de publicar

1. `BANCO="..." tests/publicar.sh` precisa terminar em **LIBERADO**. Inclui `nuvem-cobertura.cjs`, que barra dado novo sem decisão (sobe ou fica no aparelho), tipo que o banco recusa e versão desencontrada.
2. Rodar `nuvem/conferir.sql` no banco real (só leitura). A impressão tem de ser igual à do ensaio. Se a versão muda o banco, primeiro o banco, depois o app.
3. Depois de publicar, comparar os arquivos no ar e ver nos registros da API se há envio (`raiox_enviar`) com erro.

## Cidades e recuperação (0.22.0)

Rode também `python3 tests/telas/cidades.py`. Simula a consulta municipal sem rede, a recuperação de dois rascunhos após recarga, recusa HTTP 413 e indisponibilidade HTTP 503 seguida de sucesso. Use CHROME para indicar o executável do Chromium.
Para repetir a transição, indique o index.html original da 0.21.1 em HTML_ANTERIOR e rode python3 tests/telas/atualizacao.py.
