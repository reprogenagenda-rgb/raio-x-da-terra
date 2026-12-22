# Testes

Rodar antes de publicar qualquer versão. Todos os dados são inventados; nunca coloque aqui ZIP, CAR ou nome de gente de verdade.

- Cálculos e regras: `for t in tests/*.cjs; do node $t; done`
- Telas: `pip install playwright pyshp` e `python3 tests/telas/telas.py`. Confere, item por item, a lista [ESSENCIAIS.md](telas/ESSENCIAIS.md).
- Nuvem: `python3 tests/telas/nuvem.py`, com um PostgreSQL local de ensaio (instruções no arquivo).
