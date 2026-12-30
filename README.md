# Raio-X da Terra — Campo 0.22.0

Aplicativo de campo para consultas territoriais por GPS.

- [Aplicativo web oficial](https://reprogenagenda-rgb.github.io/raio-x-da-terra/)
- [APK Android de teste 0.3.1](https://github.com/reprogenagenda-rgb/raio-x-da-terra/releases/tag/android-v0.3.1) — abre a versão web atualizada, sem reinstalação.

## Novidades 0.22.0

- Cidades do Pará offline, por nome e código IBGE. Coordenadas aproximadas de referência do projeto [Municípios Brasileiros](https://github.com/kelvins/municipios-brasileiros), licença MIT incluída no HTML.
- Rascunhos independentes por medição, pendências de envio e nova tentativa após falha temporária.

## Novidades 0.21.1

- Nuvem: itens leves sobem primeiro, e um imóvel pesado não segura mais os outros. O app diz qual faltou. O tempo de gravação da nuvem foi ampliado (`nuvem/3-tempo.sql`).

## Novidades 0.21.0

- Consultar um lugar no mapa agora pede **segurar e soltar**. Toque rápido fora da propriedade aberta não consulta nada, só fecha a caixa.
- Dentro da propriedade aberta, o toque rápido continua mostrando nome, uso da terra e código do CAR.
- Segurar e arrastar continua girando o mapa.

## Novidades 0.20.0

- Filtro **Mostrar**: ao abrir, aparece só a propriedade. Depois: Com sobreposição, Até 100 m ou Tudo em volta. Vale também para Fundiária e Ambiental, que começam em Com sobreposição.
- **Minhas propriedades**, no painel do mapa: abre só a escolhida, com CAR, uso da terra e medidas.
- Com o app na tela inicial, ele aparece no **Compartilhar** do celular para KML, KMZ, GPX, GeoJSON, CSV e ZIP.

## Novidades 0.19.0

- **Fechar área**, no painel do mapa e no Resultado: limpa a tela para outra consulta ou arquivo. Nada salvo é apagado, e o app não reabre sozinho a área fechada.
- Se o uso da terra ainda não foi salvo, o app pergunta antes de fechar.
- Ao abrir um arquivo novo, a área anterior fica só no limite; ao analisar, as marcas dela saem do mapa.

## Novidades 0.18.0

- O nome da área aparece só ao tocar nela, sempre na horizontal, e some no toque fora.
- Ao segurar um ponto da medida, ele vira alfinete, com a ponta no local exato e acima do dedo. Ao soltar, volta a ser bolinha, menor.

## Novidades 0.17.0

- Convite por link ou QR Code: a pessoa escreve o nome, cria a senha e entra. O convite tem prazo e número máximo de pessoas.
- O app pode ser instalado na tela inicial.

## Novidades 0.16.0

- Área ou linha de arquivo, e área analisada, podem ser salvas em Medidas com nome e fazenda.
- O uso da terra salvo só é reaproveitado quando o CAR cobre 80% ou mais da área consultada; o aviso de mudança diz o CAR.

## Novidades 0.15.1

- Arrumação interna, sem função nova: funções substituídas foram unidas e os testes de tela entraram em `tests/telas`.
- O proprietário anotado volta a aparecer no cartão da fazenda.

## Novidades 0.15.0

- O botão do olho tira as cores e deixa só o limite do imóvel, em linha fina.

## Novidades 0.14.1

- Copiar código do CAR no toque do mapa, no uso da terra, nas fazendas e nos imóveis salvos.

## Novidades 0.14.0

- Uso da terra camada por camada (Reserva Legal, APP, vegetação e outras), pela legenda ou pelo painel, e imóveis salvos puxados para o mapa.
- Uso da terra anexado à fazenda: reconhecida pelo código do CAR ou pela área, ou escolhida na hora.

## Novidades 0.13.0

- Nuvem opcional, com usuário e senha: guarda fazendas, uso da terra, consultas, pontos, trajetos, medidas, notas e vistoria, e leva para outros aparelhos. Fotos e nomes de proprietários ficam só no aparelho.

## Novidades 0.12.0

- Salva no aparelho o uso da terra lido do ZIP do CAR, com desenhos e resultado, e abre sem internet pela aba Consultas.
- Uma nova consulta do mesmo CAR reaproveita o ZIP salvo.
- Compara o CAR salvo com o SICAR e avisa sobre retificação, situação, área e perímetro.

## Novidades 0.11.0

- Arquivos KML, KMZ, GPX, GeoJSON, CSV e ZIP de shapefile: todos os itens aparecem no mapa para conferir e escolher antes da análise.
- Resultado em resumo e seções, uma aberta por vez; toque no mapa em duas etapas; busca única na tela inicial.

## Novidades 0.10.0

- Seletor Consulta, Fundiária e Ambiental: pinta a região visível por situação, com legenda e contagem.

## Novidades 0.9.0

- Geoportal do INCRA como fonte: parcelas em titulação, certificadas e registradas.
- Formas de regularização em terra federal, por perguntas (Lei 11.952/2009).
- Botão do olho: tira os desenhos da tela sem apagar; opção sem mapa de fundo.
- Ficha fundiária, sobreposições em hectares, caminho provável e lista de documentos.
- Busca no ITERPA por nome do imóvel, gleba, processo, lote ou código. O nome do interessado não é consultado.

## Novidades 0.8.0

- Toque no mapa explica Reserva Legal, APP, vegetação, área consolidada e registros oficiais: o que é e o que se pede.
- Avisos do Resultado abrem no mapa o pedaço exato; áreas que pedem providência em vermelho; legenda sobre o mapa.

## Novidades 0.7.0

- Uso da terra declarado: abre o ZIP "Baixar feições" da Consulta Pública do CAR e calcula Reserva Legal, APP, vegetação nativa e área consolidada, com conferências e cruzamento com o PRODES. O arquivo é lido só no aparelho.
- Busca por código do CAR usa a cópia do ITERPA quando o SICAR não responde.

## Novidades 0.4.1

- Aba Medidas: ponto, linha, área livre, retângulo e quadrado orientados pela base; dimensões em tempo real, edição e exportação KML/GeoJSON.
- Botão Atualizar: consulta version.json diretamente no servidor e permite recarregar sem apagar registros locais.

## Novidades 0.4.0

- Aba Fazendas: cadastro local de propriedades, perímetro desenhado, importado ou obtido de consulta, e medições vinculadas.
- Rotação do mapa em incrementos de 15°, com retorno ao norte.
- Medições de distância, área (ha e m²) e perímetro; rótulos de cada segmento, vértices editáveis por toque, pontos GPS e validação de perímetros cruzados.
- Exportação de geometrias em KML/GeoJSON e cadastro em JSON.

## Instalação e dados

Use o APK Android ou abra o endereço web no Chrome e selecione Instalar/Adicionar à tela inicial. O APK usa o conteúdo online do GitHub Pages. Permita localização para GPS. O cadastro e histórico ficam no armazenamento deste aparelho/perfil; não há sincronização central. O APK e o Chrome usam armazenamentos separados. Não limpe os dados do aplicativo sem exportar seus registros.

Mapas e consultas externas exigem acesso à internet e disponibilidade dos servidores. As medidas são estimativas planimétricas SIRGAS 2000/UTM, não levantamentos certificados e não comprovam domínio.

## Desenvolvimento

Execute `python -m http.server 8080` e abra http://localhost:8080/. Atualize a versão do cache em sw.js a cada publicação. Não inclua registros de campo no repositório.
