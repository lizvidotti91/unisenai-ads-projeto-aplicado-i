# Projeto Aplicado I — Automação do Processo Metrológico (Schulz S.A.)
* **Curso:** Análise e Desenvolvimento de Sistemas (ADS)
* **Instituição:** UniSENAI
* **Disciplina:** Projeto Aplicado I
* **Professor(a):** Hugo Menezes Barra

### Integrantes
* [Caio Montinegro Barbosa](https://github.com/caiomsenai)
* [Elisete Cristina Vidotti da Rocha](https://github.com/lizvidotti91)
* Gabriela da Silva Brand
* Julio Cesar Braga

## Escopo das Entregas
* [**Desafio 01 — Identificação do Problema e Levantamento de requisitos**](./Desafio%201/Desafio%201.pdf)

* [**Desafio 02 — Modelagem e estruturação do banco de dados**](./Desafio%202/)
    * `01_estrutura.md`: Apresenta a divisão do banco entre as três entidades
    * `02_dicionario.md`: Dicionário de dados mapeando tipos, restrições e regras de negócio de cada campo.
    * `03_banco.sql`: Script DDL executável para criação do banco de dados `schulz.db`.

* [**Desafio 03 — Construção MVP Parte 1**](./Desafio%203/)
    - `classes/`: Apresenta as classes principais (`TecnicoSolicitante`, `Equipamento`, `Medicao`) com as respectivas regras de negócio de cada uma
    - `database/`: Apresenta as classes de conexão com o banco baseadas no padrão DAO (`TecnicoDAO`, `EquipamentoDAO`, `MedicaoDAO`), onde cada classe tem responsabilidade única
  - **`04_classes.py`**: Ponto único de importação centralizada para todas as classes (principais e de conexão com o banco de dados).
  - **`05_main.py`**: Script de demonstração que executa o fluxo funcional completo (criação do banco, injeção de dados de teste, validação metrológica de status, atualização de registos reprovados, tratamento de erros de SQL e impressão do Relatório de Calibração).

* [**Desafio 04 — Finalizacao da construcao do MVP e Geracao do Executável**](./Desafio%204/)
    - `07_gerador_certificado.py`: Módulo integrado: ingestão (ETL) + resultado de calibração + certificado + interface gráfica.
    - `08_resultado_calibracao.py`: Consulta relacional e resultado final no terminal (motor de certificados)
    - `05_main.py`: Demonstração completa pelo terminal (recria o banco, importa e mostra o resultado)
    - `service/`: Regras de negócio: `IngestaoService` (leitura e saneamento da planilha), `CalibracaoService` (JOIN e resultado final), serviços de técnico, equipamento e medição.
    - `entidade/`: Classes de domínio da AV 03 (`TecnicoSolicitante`, `Equipamento`, `Medicao`)
    - `database/`: Conexão SQLite e DAOs da AV 03
    - `planilha_schulz.xlsx`: Planilha de entrada (Dispositivo de controle — abas Registro e Importação)
    - `build_script.bat`: Gera o `Schulz_Calibracao.exe` no Windows

* [**Desafio 05 - Pitch Técnico-Comercial e Demonstração Executiva em Vídeo: Solução Automatizada de Emissão de Certificados de Calibração**](./Desafio%205/)
    - `09_pitch_schulz.pdf e .pptx`: Slides estruturados conforme: problema, proposta de valor, arquitetura, evidências de tela, ganhos operacionais e roadmap
    - `10_roteiro_pitch_video.md`: Documento contendo link do vídeo pitch no YouTube, o link do repositório GiHub final consolidado, a divisão de papeis dos integrantes na apresentação e o roteiro resumido do pitch.

## Tecnologias Utilizadas
* **SGBD:** SQLite
* **Linguagem SQL:** DDL (Data Definition Language)
* **Programação Orientada a Objetos** Python