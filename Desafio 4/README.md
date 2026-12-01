# Desafio 04 — MVP final e executável (Schulz S.A.)

Aplicação que importa a planilha da MMC da Schulz S.A., higieniza os dados, grava no banco SQLite, consulta as medições com JOIN e emite o certificado de calibração com o resultado final **APROVADO / REPROVADO**.

## Requerimentos
- openpyxl>=3.1
- pyinstaller>=6.0


## Estrutura

| Arquivo / pasta | Função |
|---|---|
| `07_gerador_certificado.py` | Módulo integrado: ingestão (ETL) + resultado de calibração + certificado + interface gráfica. **Ponto de entrada do executável.** |
| `08_resultado_calibracao.py` | Consulta relacional e resultado final no terminal (motor de certificados). |
| `05_main.py` | Demonstração completa pelo terminal (recria o banco, importa e mostra o resultado). |
| `service/` | Regras de negócio: `IngestaoService` (leitura e saneamento da planilha), `CalibracaoService` (JOIN e resultado final), serviços de técnico, equipamento e medição. |
| `entidade/` | Classes de domínio da AV 03 (`TecnicoSolicitante`, `Equipamento`, `Medicao`). |
| `database/` | Conexão SQLite e DAOs da AV 03. |
| `planilha_schulz.xlsx` | Planilha de entrada (Dispositivo de controle — abas Registro e Importação). |
| `build_script.bat` | Gera o `Schulz_Calibracao.exe` no Windows. |
| `requirements.txt` | Dependências (`openpyxl`, `pyinstaller`). |

## Como executar pelo VS Code

```powershell
pip install -r requirements.txt
python 07_gerador_certificado.py            # abre a interface gráfica
python 07_gerador_certificado.py --console  # mesmo fluxo, só no terminal
python 05_main.py                           # demonstração completa no terminal
```

## Como gerar o executável (Windows)

1. Ter o Python 3.10 ou superior instalado (marcar "Add Python to PATH").
2. Dar dois cliques em `build_script.bat`.
3. O executável fica em `dist\Schulz_Calibracao.exe`, junto com `planilha_schulz.xlsx` e a pasta `resultados\`. O log do build fica em `build_log.txt`.

## Como usar o executável

1. Abrir `Schulz_Calibracao.exe`.
2. **Selecionar planilha...** (a planilha de exemplo já vem selecionada se estiver na mesma pasta).
3. **Importar e emitir certificado**.
4. A tela mostra o equipamento, as medições (reprovadas em vermelho), as métricas e o **RESULTADO FINAL**.
5. O certificado é salvo automaticamente em `resultados\CERT_<TAG>_<data_hora>.html`. Use **Abrir certificado** para ver ou imprimir (Ctrl+P → Salvar como PDF).

O banco `metrologia_schulz.db` é criado na mesma pasta do executável. Importar a mesma planilha de novo substitui as medições anteriores, sem duplicar.

## Regra do resultado final

- Medição **APROVADA** quando o desvio (obtido − nominal) está dentro das tolerâncias; **REPROVADA** quando passa de alguma.
- Certificado **REPROVADO** se houver ao menos uma medição reprovada; **PENDENTE** se houver medição sem tolerância; **APROVADO** se todas estiverem aprovadas.
