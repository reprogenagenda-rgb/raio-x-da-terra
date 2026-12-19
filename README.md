# Raio-X da Terra — Campo 0.2.1

Aplicativo web instalável para consultas territoriais de campo.

## Instalação no Android

Após publicar a raiz da branch main no GitHub Pages, abra https://reprogenagenda-rgb.github.io/raio-x-da-terra/ no Chrome. Toque em **Instalar** ou abra o menu ⋮ e selecione **Adicionar à tela inicial** e confirme a instalação. Permita o acesso à localização para usar o GPS.

A interface fica disponível após o primeiro carregamento completo. Consultas novas às bases externas e mapas online dependem de conexão e da disponibilidade dos servidores. O histórico do HTML aberto como arquivo local não é transferido automaticamente. Evite limpar os dados do site sem salvar seus registros.

## Desenvolvimento

Execute `python -m http.server 8080` e abra http://localhost:8080/. Atualize a versão do cache em sw.js a cada publicação. Não inclua registros de campo no repositório.
