# Reconhecimento Facial com Integração API - FIAP Sprint 4

Este projeto foi desenvolvido para a Sprint 4 da disciplina Phisical Computing na FIAP (Turma 3ESPX). O objetivo é demonstrar a integração de um sistema de reconhecimento facial, desenvolvido em Python com OpenCV, com uma API backend simples criada com Flask. O reconhecimento facial dispara uma ação na API, registrando a ocorrência.

## Integrantes do Grupo

* Felipe Hideki Marques de Melo - RM98323
* Guilherme Dejulio Milheiro - RM550295
* Jhonatan Curci Palomo - RM94188
* Enzo Vasconcelos Dauster - RM550702
* Ricardo Luiz Gavira de Queiroz - RM94241

## Arquitetura da Solução

O projeto é composto por dois módulos principais que rodam de forma independente, mas se comunicam:

1.  **`reconhecedor_integrado_async.py` (Módulo da Câmera):**
    * Utiliza a biblioteca `OpenCV` para acessar a webcam.
    * Emprega o classificador Haar Cascade (`haarcascade_frontalface_default.xml`) para **detectar** faces.
    * Utiliza o reconhecedor LBPH (treinado previamente pelo `treinador.py`) para **identificar** a pessoa.
    * Ao reconhecer um rosto conhecido, usa a biblioteca `requests` para enviar os dados (ID do usuário, Nome, Timestamp) via requisição HTTP POST para a API.
    * A chamada para a API é feita em uma `thread` separada para não congelar a exibição da câmera.

2.  **`api_recebedora.py` (Módulo da API):**
    * Implementado com `Flask`, um microframework web Python.
    * Expõe um endpoint `/api/registrar_face` que aceita requisições POST.
    * Ao receber dados válidos do módulo da câmera:
        * Loga as informações recebidas no terminal onde a API está rodando.
        * **[AÇÃO MÍNIMA EXIGIDA]** Registra a ocorrência adicionando uma linha ao arquivo `registros_faciais.log` com timestamp, ID e nome do usuário reconhecido.
        * Responde ao módulo da câmera com uma mensagem de sucesso (JSON).

## Pré-requisitos

* Python 3.7 ou superior
* Pip (gerenciador de pacotes Python)
* Git (para clonar o repositório)
* Uma webcam conectada e funcionando

## Configuração do Ambiente

1.  **Clonar o Repositório:**
    ```bash
    git clone [https://github.com/GuiMilheiro/projeto-reconhecimento-facial-fiap-sprint4.git](https://github.com/GuiMilheiro/projeto-reconhecimento-facial-fiap-sprint4.git)
    cd projeto-reconhecimento-facial-fiap-sprint4
    ```

2.  **Criar e Ativar um Ambiente Virtual (Recomendado):**
    * No Windows:
        ```bash
        python -m venv venv
        .\venv\Scripts\activate
        ```
    * No macOS/Linux:
        ```bash
        python3 -m venv venv
        source venv/bin/activate
        ```

3.  **Instalar as Dependências:**
    ```bash
    pip install -r requirements.txt
    ```

## Como Executar

A execução envolve três etapas principais: preparar o dataset, treinar o modelo e rodar os dois módulos (API e Reconhecimento) simultaneamente.

**Etapa 1: Preparar o Dataset**

1.  Crie uma pasta chamada `dataset` na raiz do projeto (se ainda não existir).
2.  Dentro da pasta `dataset`, adicione fotos dos rostos que você deseja reconhecer.
3.  **Importante:** Os nomes dos arquivos devem seguir o padrão: `User.ID.Numero.jpg`
    * `ID`: Um número inteiro identificando a pessoa (ex: 1 para Guilherme, 2 para Felipe, etc.).
    * `Numero`: Um número sequencial para cada foto da mesma pessoa (ex: 1, 2, 3...).
    * Exemplos: `User.1.1.jpg`, `User.1.2.jpg`, `User.2.1.jpg`.
4.  Tire fotos variadas (ângulos diferentes, iluminação, com/sem óculos se aplicável) para melhorar a precisão. Cerca de 10-20 fotos por pessoa é um bom começo.

**Etapa 2: Treinar o Modelo**

1.  Execute o script `treinador.py`:
    ```bash
    python treinador.py
    ```
2.  Este script lerá as imagens da pasta `dataset`, treinará o modelo LBPH e salvará o resultado no arquivo `trainer/trainer.yml`. A pasta `trainer` será criada se não existir.

**Etapa 3: Configurar o Reconhecedor (Importante!)**

1.  Abra o arquivo `reconhecedor_integrado_async.py` em um editor de texto.
2.  Localize a lista `names`:
    ```python
    names = ["Desconhecido", "Guilherme", "Pessoa 2", "Pessoa 3"] # Exemplo, ajuste!
    ```
3.  **Ajuste esta lista** para que os nomes correspondam aos IDs que você usou no dataset. O nome no índice `1` deve ser da pessoa com `ID=1`, o nome no índice `2` da pessoa com `ID=2`, e assim por diante. O índice `0` é sempre "Desconhecido".

**Etapa 4: Executar a API e o Reconhecimento**

1.  **Abra um terminal** na pasta do projeto e inicie a API:
    ```bash
    python api_recebedora.py
    ```
    * Você verá logs indicando que a API está rodando em `http://localhost:8080`. Mantenha este terminal aberto.

2.  **Abra um SEGUNDO terminal** na mesma pasta do projeto e inicie o script de reconhecimento:
    ```bash
    python reconhecedor_integrado_async.py
    ```
    * A janela da sua webcam deve abrir.

**Etapa 5: Testar a Integração**

1.  Posicione um rosto **conhecido** (que estava no dataset e foi treinado) na frente da câmera.
2.  Observe:
    * Na janela da câmera: O nome da pessoa reconhecida e a porcentagem de confiança devem aparecer. O retângulo ficará **amarelo** momentaneamente indicando o envio para a API.
    * No terminal do `reconhecedor_integrado_async.py`: Logs indicando a detecção e o início do envio para a API.
    * No terminal da `api_recebedora.py`: Logs detalhados mostrando "DADOS RECEBIDOS DO SCRIPT DA CÂMERA" com o ID, Nome e Timestamp.
    * No arquivo `registros_faciais.log` (que será criado na pasta do projeto): Uma nova linha será adicionada com as informações do reconhecimento.
3.  Posicione um rosto **desconhecido**: Deverá aparecer "Desconhecido" na janela da câmera, e **nenhum** dado será enviado para a API ou registrado no arquivo de log.

## Explicação da Integração

A integração mínima exigida para a Sprint 4 é cumprida da seguinte forma:
* O módulo de reconhecimento facial (`reconhecedor_integrado_async.py`), ao identificar um usuário cadastrado, **dispara uma ação** enviando os dados via HTTP POST.
* A aplicação final (representada pela `api_recebedora.py`) recebe esses dados em seu endpoint `/api/registrar_face`.
* A API então realiza um **fluxo/ação**: ela processa os dados, exibe um log no terminal e **registra** a ocorrência em um arquivo de texto (`registros_faciais.log`), provando a conexão e a funcionalidade integrada.
