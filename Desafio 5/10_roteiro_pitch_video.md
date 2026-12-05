# Ficha de Entrega e Roteiro — AV 05 (Pitch Técnico-Comercial e Vídeo Demonstrativo)

**Projeto Aplicado I — UniSENAI
**Docentes:** Prof. MSc. Hugo Menezes Barra e Prof. Rodrigo Losina  
**Solução:** Sistema Automatizado de Ingestão Metrológica e Emissão de Certificados de Calibração  
**Integrantes:**
* [Caio Montinegro Barbosa](https://github.com/caiomsenai)
* [Elisete Cristina Vidotti da Rocha](https://github.com/lizvidotti91)
* Gabriela da Silva Brand
* Julio Cesar Braga

---

## 1. Links Oficiais da Entrega

* **Vídeo Demonstrativo (YouTube — Não Listado):** `[INSERIR_LINK_DO_YOUTUBE_AQUI]`
* **Repositório GitHub Consolidado (AV 01 a AV 05):** `https://github.com/lizvidotti91/unisenai-ads-projeto-aplicado-i`
* **Apresentação Executiva (Slides):** Disponível em `Desafio 5/09_pitch_schulz.pdf` (e `.pptx`)

---

## 2. Divisão de Papéis da Equipe

| Integrante | Papel no Vídeo Demonstrativo | Entregas Técnicas e Documentais |
| :--- | :--- | :--- |
| **Gabriela** | **Momento 1 (1 min):** Abertura, apresentação da equipe e diagnóstico do problema na Schulz S.A. | Slides de negócio (01–05, 10 e 11), montagem visual final do `09_pitch_schulz.pdf` / `.pptx`, fechamento do `.ZIP` e submissão no AVA. |
| **Elisete** | **Momento 2 (1 min 30 s):** Tour pelo repositório GitHub (AV 01 a AV 05) e explicação da arquitetura em camadas do código. | Elaboração do `10_roteiro_pitch_video.md`, versionamento final do repositório GitHub e atualização do `README.md`. |
| **Julio** | **Momento 3 (1 min 30 s) e Momento 5 (1 min 30 s):** Execução ao vivo do `.exe` no Windows e emissão dos cenários `APROVADO` e `REPROVADO`. | Gravação de tela, edição e junção dos 5 trechos, publicação no YouTube (modo Não Listado) e validação do link em janela anônima. |
| **Caio** | **Momento 4 (2 min):** Demonstração da ingestão de planilha inconsistente ("suja") e comprovação do saneamento via consultas SQL no SQLite. | Criação da `planilha_demo_inconsistente.xlsx` e elaboração dos slides técnicos de arquitetura e evidências (06–09). |

---

## 3. Roteiro Resumido do Pitch Técnico-Comercial (Slides 01 a 11)

* **Slide 01 — Capa e Identificação:** Apresentação do nome da solução desenvolvida para a Schulz S.A., integrantes da equipe, unidade curricular e link clicável para o vídeo no YouTube.
* **Slides 02 e 03 — O Problema e o Custo da Ineficiência:** Contexto operacional diagnosticado na AV 01: dispersão de dados em planilhas manuais, retrabalho na transcrição de medidas da máquina de coordenadas (MMC), risco de erro humano na análise de tolerâncias e vulnerabilidade em auditorias de qualidade (ISO 9001).
* **Slides 04 e 05 — A Solução e Proposta de Valor:** Apresentação do software como produto de ponta a ponta: entrada de planilha bruta -> higienização automatizada -> persistência relacional em SQLite -> emissão de certificados via executável.
* **Slides 06 e 07 — Arquitetura Técnica e Engenharia:** Detalhamento da separação em camadas (`entidade`, `database`, `service`), regras de saneamento de dados (conversão decimal, normalização de nomes, deduplicação e alertas RN-10), modelagem normalizada em 3 tabelas com chaves estrangeiras e algoritmo determinístico de aprovação/reprovação.
* **Slides 08 e 09 — Demonstração de Resultados e Evidências:** Evidências reais da interface gráfica (`Schulz_Calibracao.exe`), certificados emitidos nos cenários `APROVADO` e `REPROVADO` e consultas relacionais (`JOIN`) comprovando a integridade dos registros no banco `metrologia_schulz.db`.
* **Slide 10 — Ganhos Operacionais e ROI Estimado:** Comparativo *Antes vs. Depois* destacando a redução drástica no tempo de emissão por certificado, eliminação de inconsistências de nomenclatura/nulos e rastreabilidade histórica completa por equipamento e metrologista.
* **Slide 11 — Roadmap de Evolução e Encerramento:** Próximos passos para implantação em ambiente produtivo na Schulz S.A. (integração via API com ERP/MES, assinatura digital de certificados e dashboard gerencial de indicadores metrológicos) e encerramento comercial.

---

## 4. Roteiro da Demonstração em Vídeo (5 a 10 minutos)

1. **Abertura e Problema (00:00 – 01:00 | Gabriela):** Apresentação da equipe e exposição dos gargalos do fluxo manual de calibração da Schulz S.A. sobre os slides iniciais.
2. **Estrutura do Projeto e Repositório (01:00 – 02:30 | Elisete):** Navegação pelo repositório consolidado no GitHub (`Desafio 1` ao `Desafio 5`), detalhando a arquitetura em camadas inspirada no MVC:
   * **Model (`entidade/` e `database/`):** Classes de domínio (`TecnicoSolicitante`, `Equipamento`, `Medicao`), conexão SQLite (`ConexaoBanco`) e DAOs.
   * **Service (`service/`):** Regras de negócio isoladas para ETL/higienização (`IngestaoService`) e cálculo determinístico de tolerâncias (`CalibracaoService`).
   * **Controller e View (`05_main.py`, `07_gerador_certificado.py` e `08_resultado_calibracao.py`):** Orquestração do fluxo, relatórios analíticos no terminal, interface gráfica e emissão do certificado final.
3. **Execução ao Vivo do Aplicativo (02:30 – 04:00 | Julio):** Abertura do executável `Schulz_Calibracao.exe` diretamente no Windows (sem necessidade de IDE ou terminal), demonstrando a usabilidade para o operador final.
4. **Saneamento de Dados e Banco SQLite (04:00 – 06:00 | Caio):** Importação de uma planilha contendo inconsistências propositais (vírgulas decimais, espaços/acentos, falhas de célula e características duplicadas) e inspeção das tabelas no *DB Browser for SQLite* comprovando a limpeza e integridade relacional.
5. **Cenários APROVADO e REPROVADO (06:00 – 07:30 | Julio):** Processamento da planilha real da Schulz (resultado `REPROVADO`, com 8 características aprovadas e 6 reprovadas) e da planilha de conformidade (resultado `APROVADO`, 14 de 14), exibindo os certificados finais gerados.