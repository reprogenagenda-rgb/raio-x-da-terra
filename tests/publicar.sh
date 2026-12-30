#!/bin/bash
# Conferência completa antes de publicar. Só está liberado se terminar em LIBERADO.
# Uso: BANCO="host=127.0.0.1 user=postgres password=x dbname=ensaio" tests/publicar.sh
cd "$(dirname "$0")/.." || exit 1; ruim=0
for t in tests/*.cjs; do node "$t" > /tmp/saida.txt 2>&1 && echo "ok    $t" || { echo "FALHA $t"; tail -5 /tmp/saida.txt; ruim=1; }; done
python3 -W ignore tests/telas/nuvem.py > /tmp/saida.txt 2>&1 || ruim=1; grep -E "FALHA|NUVEM|impressão|Error" /tmp/saida.txt || ruim=1
python3 -W ignore tests/telas/cidades.py || ruim=1
python3 -W ignore tests/telas/telas.py > /tmp/saida.txt 2>&1 || ruim=1; tail -4 /tmp/saida.txt
[ $ruim = 0 ] && echo "LIBERADO no ensaio. Falta comparar a impressão com o banco real (nuvem/conferir.sql)." || { echo "NÃO PUBLICAR"; exit 1; }
