# O que nunca pode sumir

Cada linha com código é conferida por `telas.py`, que falha se algum item não funcionar ou ficar sem teste.
Função nova entra aqui junto com o teste. Para tirar um item, só com pedido do dono do app.

## Abrir e buscar
- E01 Abre sem erro, com a busca única, Onde estou e Abrir arquivo
- E02 Busca por código do CAR faz a análise
- E03 Busca por coordenada marca o ponto
- E04 Abre KML com área e ponto, para conferir antes de analisar
- E05 Guarda os pontos do arquivo na aba Campo

## Resultado
- E06 ZIP do CAR vira resultado com resumo e seções, uma aberta por vez
- E07 Uso da terra mostra Reserva Legal, APP, vegetação e área consolidada em hectares
- E08 Relatório completo abre
- E09 Baixa o KML da consulta
- E10 Consulta fica em Consultas recentes e reabre

## Mapa
- E11 Toque mostra o resumo e Ver mais mostra os registros
- E12 Copia o código do CAR no toque do mapa
- E13 Copia o código do CAR no uso da terra e abre a consulta
- E14 Liga e tira cada tema do uso da terra
- E15 Mostra só um tema e volta a todos
- E16 PRODES aparece no mapa quando há registro
- E17 O olho deixa só o limite em linha fina e devolve as cores
- E18 Fundiária e Ambiental pintam a região
- E19 Desenha uma área e analisa
- E20 O norte volta depois de girar o mapa

## Fazendas e uso da terra salvo
- E21 Cadastra e exclui fazenda
- E22 Vincula o CAR tocado no mapa a uma fazenda
- E23 Salva o uso da terra na fazenda certa pelo código do CAR
- E24 Cartão da fazenda mostra uso da terra, CAR, proprietário anotado e medidas
- E25 Ver tudo no mapa traz as camadas salvas
- E26 Uso da terra salvo abre sem internet, com os desenhos
- E27 Avisa quando o CAR salvo mudou

## Medidas e campo
- E28 Mede área, desfaz, refaz e limpa
- E29 Salva a medida na fazenda e mostra em Medidas
- E30 Edita a forma de uma medida salva
- E31 Pergunta antes de sair com medida não salva
- E32 Recupera medição interrompida
- E33 Mede retângulo, linha e ponto
- E34 Grava, pausa e finaliza trajeto GPS
- E35 Bate ponto GPS na aba Campo
- E36 Checklist e notas da vistoria ficam salvos
- E41 Salva a área do arquivo com nome, em fazenda nova ou reconhecida, e mostra em Medidas
- E42 Salva a área analisada pelo Resultado e pelo toque no mapa
- E43 Uso da terra de um CAR vizinho não entra na área consultada, e o aviso diz de qual CAR é

## Dados
- E37 Exporta tudo em JSON, com o uso da terra
- E38 Backup local das medidas e fazendas
- E39 Mostra a entrada da nuvem e avisa quando ela não responde
- E40 Atualizar o app não apaga os dados
- E44 Convite pelo link abre o cadastro rápido, e dá para experimentar sem cadastro
- E45 O app pode ser instalado na tela inicial
- E46 O nome da área aparece só ao tocar nela, na horizontal, e some no toque fora e na medição
- E47 Ao segurar um ponto da medida ele vira alfinete com a ponta acima do dedo; ao soltar, volta a ser bolinha no lugar da ponta
- E48 Fechar área limpa o mapa, não apaga nada, continua fechada ao reabrir o app e a consulta reabre em Consultas
- E49 Pergunta antes de fechar uso da terra não salvo, e salva e fecha
- E50 Ao abrir arquivo novo, a área anterior sai da frente, e volta se cancelar
- E51 A propriedade abre sozinha; o filtro mostra sobreposição, até 100 m ou tudo em volta
- E52 Fundiária e Ambiental começam só com o que sobrepõe a propriedade, e mostram a região quando não há propriedade aberta
- E53 Minhas propriedades abre só a escolhida, com tudo o que foi guardado
- E54 Arquivo compartilhado por outro aplicativo abre direto na conferência
- E55 Toque rápido fora da propriedade não consulta; segurar e soltar consulta; segurar e arrastar gira; dentro dela o toque rápido continua
