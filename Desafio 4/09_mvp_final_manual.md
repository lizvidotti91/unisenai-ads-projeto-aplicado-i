# MVP Final — Schulz_Calibracao

**Manual técnico e guia de uso**

UniSENAI · Análise e Desenvolvimento de Sistemas · Projeto Aplicado I

**Integrantes:** Caio Montinegro Barbosa · Elisete Cristina Vidotti da Rocha · Gabriela da Silva Brand · Julio Cesar Braga

**Data:** 30 de novembro de 2026

## Repositório do projeto

O código-fonte e os arquivos utilizados no desenvolvimento do sistema estão disponíveis no GitHub.

**Link do repositório:** <https://github.com/lizvidotti91/unisenai-ads-projeto-aplicado-i/tree/ea21df3932b9cf3ba821f8a0863091ead604b6cb/Desafio%204>

## 1. Apresentação do projeto

Neste projeto, o grupo desenvolveu um sistema com o objetivo de auxiliar no gerenciamento e na validação de dados metrológicos da empresa Schulz S.A.

A proposta consiste em utilizar informações de planilhas Excel para realizar a ingestão, organização, validação e armazenamento dos dados em um banco de dados SQLite. O sistema trabalha com informações de técnicos, equipamentos e medições, facilitando a organização dos registros e realizando consultas relacionadas aos resultados obtidos durante os processos de calibração.

A análise é feita dos resultados das medições, classificando-os conforme os limites estabelecidos. Os registros para cada medição podem apresentar um dos status APROVADO, REPROVADO ou PENDENTE, de acordo com as condições de validação.

O sistema foi desenvolvido em Python, utilizando bibliotecas e módulos responsáveis pela leitura das planilhas, tratamento dos dados, comunicação com o banco de dados e apresentação dos resultados.

## 2. Arquitetura geral do sistema

O sistema foi organizado em módulos, com o objetivo de separar as responsabilidades e facilitar a manutenção do código. A solução utiliza Python para executar os processos, uma planilha Excel como fonte de dados e um banco de dados SQLite para armazenar as informações.

Na versão final, a aplicação também conta com uma interface gráfica desenvolvida com Tkinter, permitindo que o usuário selecione a planilha, realize a importação dos dados e visualize os resultados da calibração.

A estrutura do projeto está dividida nas seguintes partes:

- **database:** contém os módulos responsáveis pela conexão com o banco de dados e pelas operações de consulta e manipulação dos registros.
- **entidade:** reúne as classes que representam os dados do sistema, como técnicos, equipamentos e medições.
- **service:** contém os serviços responsáveis pelas regras e operações do sistema, incluindo ingestão, validação e processamento dos dados.
- **05_main.py:** arquivo principal utilizado para iniciar a execução pelo terminal e organizar os processos de importação e consulta.
- **07_gerador_certificado.py:** módulo responsável pela interface gráfica, importação da planilha, apresentação das medições e emissão do certificado de calibração. Também é utilizado como arquivo principal para gerar o executável.
- **08_resultado_calibracao.py:** realiza consultas dos resultados das calibrações e apresenta as métricas de aprovação, reprovação e pendências.
- **Schulz_Calibracao.exe:** executável disponibilizado para iniciar a aplicação no Windows.

Os certificados são gerados em arquivos HTML, que podem ser abertos no navegador, impressos ou salvos em PDF.

### 2.1 Fluxo geral de processamento

Na versão final, o funcionamento do sistema segue estas etapas:

- O usuário inicia a aplicação pelo executável Schulz_Calibracao.exe ou pela execução do código Python.
- A interface gráfica permite selecionar a planilha Excel que contém os dados de calibração.
- O sistema realiza a leitura, a ingestão e o tratamento dos dados.
- As informações são organizadas e armazenadas no banco de dados SQLite.
- São realizadas consultas para reunir informações de medições, equipamentos e técnicos.
- As medições são analisadas conforme os limites de tolerância estabelecidos.
- A interface apresenta os resultados, destacando as medições reprovadas e o resultado final da calibração.
- O sistema gera um certificado em formato HTML, que pode ser aberto no navegador, impresso ou salvo em PDF.

### 2.2 Diagrama de fluxo ponta a ponta

O diagrama abaixo resume o caminho dos dados, da planilha Excel até o certificado. As cores indicam quem desenvolveu cada parte: interface e integração (Julio), ingestão e saneamento (Elisete), motor de certificados (Caio), documentação, testes e entrega (Gabriela) e a base da AV 03 (entidades, DAOs e banco de dados). A última etapa do diagrama (12) é a documentação e a entrega do projeto, que fecha o fluxo com os certificados e as evidências dos testes.

```mermaid
flowchart LR
    A[Planilha Excel<br/>Registro + Importação] --> B[Interface Tkinter<br/>07_gerador_certificado.py]
    B --> C[IngestaoService]
    C --> D[Services de saneamento<br/>Tecnico / Equipamento / Medicao]
    D --> E[Entidades<br/>validarStatus]
    E --> F[DAOs + ConexaoBanco]
    F --> G[(SQLite<br/>metrologia_schulz.db)]
    G --> H[CalibracaoService<br/>JOIN + métricas]
    H --> I[Resultado final]
    I --> J[Tela do técnico]
    I --> K[Certificado HTML<br/>resultados/]
    K --> L[Documentação e entrega<br/>manual, PDF e ZIP para o AVA]
```

![Diagrama 1 — Fluxo ponta a ponta do Schulz_Calibracao](imagens/diagrama_arquitetura.png)

*Diagrama 1 — Fluxo ponta a ponta do Schulz_Calibracao.*

Como o fluxo funciona:

1. **Entrada.** O técnico seleciona a planilha na interface gráfica. O processamento fica separado da interface, por isso o mesmo fluxo também roda pelo terminal.
2. **Reimportação segura.** Antes de gravar, o sistema apaga as medições da mesma TAG e da mesma data de medição. Assim, importar a mesma planilha duas vezes não duplica os ensaios.
3. **Leitura.** O serviço de ingestão lê a aba Registro (data, cliente solicitante, técnico executante, código/TAG, denominação e fabricante) e a aba Importação (programa, data, hora e a tabela de medições que começa na linha DIMENSION: NOMINAL, +TOL, -TOL, MEAS 1 e MEAS 2).
4. **Saneamento.** Os serviços de técnico, equipamento e medição aplicam as regras de higienização e gravam os cadastros sem duplicar.
5. **Validação.** Cada medição calcula o desvio (valor obtido menos valor nominal) e define o status pela tolerância: APROVADO, REPROVADO ou PENDENTE.
6. **Consulta relacional.** O serviço de calibração faz um JOIN entre medições, equipamento, técnico, padrão e solicitante, e calcula as métricas.
7. **Saída.** A tela mostra o resultado final e o certificado é salvo em `resultados\CERT_<TAG>_<data_hora>.html`.

## 3. Tecnologias utilizadas

Para o desenvolvimento do sistema, foram utilizadas as seguintes tecnologias:

- **Python:** linguagem de programação utilizada para desenvolver a aplicação e implementar as regras de processamento dos dados.
- **SQLite:** banco de dados utilizado para armazenar e organizar as informações de técnicos, equipamentos e medições.
- **Excel:** utilizado como fonte de dados para a importação das informações de calibração.
- **Openpyxl:** biblioteca Python utilizada para realizar a leitura e o trabalho com arquivos de planilhas Excel.
- **Tkinter:** biblioteca utilizada para desenvolver a interface gráfica, permitindo a interação do usuário com o sistema.
- **PyInstaller:** ferramenta utilizada para empacotar a aplicação Python e gerar o executável para Windows.
- **HTML:** formato utilizado para gerar os certificados de calibração, que podem ser visualizados em um navegador.

## 4. Organização dos arquivos e pastas do projeto

O projeto foi organizado em pastas e arquivos separados de acordo com suas responsabilidades. O intuito é facilitar a localização dos códigos e a manutenção do sistema.

### 4.1 Pasta database

A pasta database reúne os arquivos responsáveis pela comunicação com o banco de dados SQLite. Nela estão os módulos de conexão e os arquivos responsáveis pelas operações com técnicos, equipamentos e medições.

### 4.2 Pasta entidade

A pasta entidade contém as classes que representam os principais elementos do sistema:

- **Equipamento.py:** representa os equipamentos utilizados nos processos de calibração.
- **Medicao.py:** representa as medições e contém regras para calcular desvios e verificar os resultados.
- **TecnicoSolicitante.py:** representa os técnicos envolvidos no processo.

### 4.3 Pasta service

A pasta service reúne os módulos responsáveis pelas operações e regras do sistema. Entre os arquivos estão os serviços de calibração, equipamentos, ingestão de dados, medições e técnicos.

### 4.4 Principais arquivos

Na raiz da pasta github estão os seguintes arquivos:

- **04_classes.py:** reúne e disponibiliza as classes e os módulos utilizados no projeto.
- **05_main.py:** arquivo principal responsável por iniciar a execução dos processos pelo terminal.
- **07_gerador_certificado.py:** realiza a ingestão dos dados da planilha e disponibiliza a interface gráfica para acompanhar os resultados e emitir os certificados. Também é o arquivo utilizado como base para gerar o executável.
- **08_resultado_calibracao.py:** apresenta os resultados do processamento das calibrações.
- **metrologia_schulz.db:** arquivo do banco de dados SQLite.
- **planilha_schulz.xlsx:** planilha utilizada como fonte de dados.
- **README.md:** arquivo destinado às informações e instruções de utilização do projeto.
- **requirements.txt:** arquivo que reúne as dependências necessárias para a instalação do ambiente.
- **build_script.bat:** script utilizado para gerar o executável com o PyInstaller.
- **.gitignore:** arquivo utilizado para indicar quais arquivos e pastas não devem ser incluídos no controle de versão.

A pasta **Executavel_e_Resultados**, localizada ao lado da pasta github, reúne os arquivos relacionados à execução e às evidências do projeto, incluindo:

- **Schulz_Calibracao.exe:** executável da aplicação para Windows.
- Certificados emitidos durante os testes.
- **build_log.txt:** arquivo com o registro do processo de geração do executável.
- Capturas de tela utilizadas como evidências do funcionamento do sistema.

A pasta de resultados é utilizada para armazenar os certificados gerados pelo sistema durante sua execução. A pasta `__pycache__` pode aparecer durante a execução do projeto; ela é gerada automaticamente pelo Python e armazena arquivos auxiliares de execução.

### 4.5 Geração do executável (build)

O executável Schulz_Calibracao.exe é gerado pelo script `build_script.bat`, que usa o PyInstaller a partir do arquivo `07_gerador_certificado.py`. Requisitos: Windows com Python 3.10 ou superior no PATH e internet na primeira execução, para baixar o openpyxl e o pyinstaller.

**Passo a passo**

1. Dê dois cliques em `build_script.bat`, na pasta do projeto.
2. Aguarde até aparecer `[OK] Executavel gerado: dist\Schulz_Calibracao.exe`. Se aparecer `[ERRO]`, o motivo está no `build_log.txt`.
3. O executável fica em `dist\Schulz_Calibracao.exe`, junto com a `planilha_schulz.xlsx` e a pasta `resultados`.

**O que o script faz**

- Etapa 1/4: instala as dependências do `requirements.txt` (openpyxl e pyinstaller).
- Etapa 2/4: apaga as pastas `build` e `dist` de builds anteriores.
- Etapa 3/4: compila com o PyInstaller (comando abaixo).
- Etapa 4/4: copia a `planilha_schulz.xlsx` para a pasta `dist` e cria a pasta `dist\resultados`.

Comando de compilação:

```
python -m PyInstaller --noconfirm --clean --onefile --windowed --name Schulz_Calibracao 07_gerador_certificado.py
```

A opção `--onefile` gera um único arquivo `.exe`, e a opção `--windowed` abre só a janela do programa, sem terminal.

**Evidência do build**

O `build_log.txt` registra o build de 29/11/2026, das 20:49:53 às 20:51:42, com Python 3.14.2 e PyInstaller 6.22.3. A saída foi o arquivo `dist\Schulz_Calibracao.exe`, de cerca de 24 MB.

## 5. Dados e regras de validação

O sistema trabalha principalmente com três tipos de informações: técnicos, equipamentos e medições.

### 5.1 Técnicos

Em técnicos os registros armazenam informações como nome, função, turno de trabalho e situação de atividade. As funções previstas incluem METROLOGISTA, SIGNATARIO e SOLICITANTE. O turno pode ser MATUTINO, VESPERTINO ou NOTURNO.

### 5.2 Equipamento

Os equipamentos possuem informações utilizadas para sua identificação e organização, incluindo tipo e fabricante. O sistema considera os tipos MMC e INSTRUMENTO.

### 5.3 Medições

As medições armazenam os valores utilizados na análise da calibração, como o valor nominal, o valor obtido e os limites de tolerância. O desvio é calculado pela diferença entre o valor obtido e o valor nominal.

### 5.4 Classificação dos resultados

Após a análise dos valores e das tolerâncias, as medições podem receber uma das seguintes classificações:

- **APROVADO:** quando o resultado está dentro dos limites de tolerância estabelecidos.
- **REPROVADO:** quando o resultado ultrapassa os limites de tolerância.
- **PENDENTE:** quando não há informações suficientes para concluir a validação.

Essa classificação permite identificar quais medições atendem aos critérios estabelecidos e quais precisam de atenção.

### 5.5 Tratamento dos dados

Durante a importação da planilha, o sistema realiza procedimentos de ingestão e higienização dos dados. Também são apresentados alertas quando são identificadas situações que precisam de atenção, como medições com valores repetidos.

Na identificação do padrão utilizado, o sistema considera o código MMC-500.011, correspondente à máquina Contura G2, da Carl Zeiss, conforme a informação indicada na aba Padrões da planilha da Schulz.

## 6. Testes realizados

Os testes realizados têm como objetivo constatar se o sistema está realizando corretamente a importação, o processamento e a validação dos dados de calibração, além da emissão dos certificados. Também foram usadas uma planilha com dados reais e uma planilha de teste preparada para apresentar um resultado aprovado.

### 6.1 Casos de teste

| Teste | Descrição | Resultado obtido | Situação |
|---|---|---|---|
| 01 | Importação da planilha real da Schulz | 14 medições importadas | Concluído |
| 02 | Validação da planilha real | 8 aprovadas e 6 reprovadas. Resultado final: REPROVADO | Concluído |
| 03 | Importação da planilha de teste | 14 medições importadas | Concluído |
| 04 | Validação da planilha teste | 14 medições aprovadas e nenhuma reprovada. Resultado final: APROVADO | Concluído |
| 05 | Emissão dos certificados | Certificados gerados em formato HTML | Concluído |
| 06 | Reimportação de uma planilha já importada | As medições anteriores do equipamento e da data foram substituídas | Concluído |
| 07 | Geração do executável | Executável Schulz_Calibracao.exe gerado com sucesso | Concluído |

Tabela 1 — Casos de teste realizados para verificar o funcionamento do sistema. Fonte: Elaborado pelo grupo (2026).

### 6.2 Resultados dos testes

No teste realizado com a planilha real da Schulz, o sistema identificou 14 medições, sendo 8 aprovadas e 6 reprovadas. O resultado final da calibração foi REPROVADO, com percentual de aprovação de 57,14%.

No teste realizado com a planilha preparada, foram identificadas 14 medições aprovadas, sem registros reprovados ou pendentes. O resultado final foi APROVADO.

Também foi verificada a emissão dos certificados em HTML e a geração do executável para Windows.

### 6.3 Evidências dos testes

As capturas de tela a seguir demonstram a interface inicial e os resultados obtidos nos testes de calibração.

![Figura 1 — Interface apresentando o resultado REPROVADO](imagens/print_reprovado.png)

*Figura 1 — Interface apresentando o resultado REPROVADO.*

![Figura 2 — Interface apresentando o resultado APROVADO](imagens/print_aprovado.png)

*Figura 2 — Interface apresentando o resultado APROVADO.*

## 7. Manual do usuário

Esta seção apresenta as orientações básicas para utilizar o sistema por meio do executável disponibilizado para Windows.

### 7.1 Arquivos necessários

Para utilizar a aplicação, devem estar disponíveis:

- **Schulz_Calibracao.exe:** executável do sistema.
- **planilha_schulz.xlsx:** planilha de entrada com os dados de calibração.

O banco de dados e a pasta de resultados são utilizados pela aplicação durante a execução.

### 7.2 Iniciando o sistema

- Localize o arquivo Schulz_Calibracao.exe na pasta de distribuição.
- Execute o arquivo para abrir a aplicação.
- Aguarde a abertura da janela inicial do sistema.

A tela inicial apresenta o campo da planilha de entrada, o botão Selecionar planilha..., o botão Importar e emitir certificado e a opção Abrir pasta de resultados. O botão Abrir certificado fica disponível após a emissão de um certificado.

![Figura 3 — Tela inicial da aplicação](imagens/print_tela_inicial.png)

*Figura 3 — Tela inicial da aplicação.*

### 7.3 Selecionando a planilha

- Clique no botão Selecionar planilha....
- Localize o arquivo Excel que contém os dados de calibração.
- Selecione a planilha desejada e confirme a escolha.

O caminho do arquivo selecionado será apresentado na interface.

### 7.4 Importando os dados e emitindo o certificado

- Após selecionar a planilha, clique em Importar e emitir certificado.
- Aguarde o processamento dos dados.
- O sistema apresentará as informações do equipamento, do metrologista, do solicitante e do padrão utilizado.
- As medições serão exibidas na tabela, juntamente com seus valores, desvios, tolerâncias e classificações.
- O resultado final da calibração será destacado na interface.

As medições reprovadas são destacadas em vermelho. O resultado final também recebe destaque visual, permitindo identificar se a calibração foi APROVADA ou REPROVADA.

### 7.5 Visualizando o certificado

Após a emissão, o certificado é salvo na pasta resultados, em formato HTML.

- Clique no botão Abrir certificado para abrir o certificado gerado no navegador.
- Caso queira localizar os arquivos diretamente, clique em Abrir pasta de resultados.
- No navegador, o certificado pode ser impresso ou salvo em PDF.

### 7.6 Alertas de higienização

A interface também apresenta uma área destinada aos alertas de higienização dos dados. Esses alertas indicam situações identificadas durante a importação, como medições repetidas, permitindo que o usuário tenha conhecimento dos registros que precisam de atenção.

### 7.7 Reimportação de uma planilha

Em caso de a mesma planilha ser importada novamente para o mesmo equipamento e data, o sistema substitui as medições anteriores correspondentes, evitando a duplicação desses registros.

## 8. Considerações finais

O sistema MVP desenvolvido pelo grupo reúne funcionalidades para importar, organizar, validar e consultar dados metrológicos decorrentes de planilhas Excel. A solução integra banco de dados SQLite, módulos de processamento e uma interface gráfica que facilita a utilização do sistema.

Os testes realizados mostraram a capacidade de identificar medições aprovadas e reprovadas, apresentar o resultado final da calibração e gerar certificados em formato HTML. Ademais, o executável permite utilizar o sistema no Windows de forma simples, sem ter de executar manualmente os arquivos Python.

Dessa forma, o projeto atende ao objetivo de desenvolver uma solução inicial para apoiar o gerenciamento e a análise de dados de calibração da Schulz S.A.
