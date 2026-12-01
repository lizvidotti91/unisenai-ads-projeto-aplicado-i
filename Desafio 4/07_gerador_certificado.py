"""
07_gerador_certificado.py - Projeto Aplicado I (UniSENAI) - Schulz S.A.
AV 04 - Modulo integrado de Ingestao (ETL) e Gerador de Certificados.

Integra as partes do MVP em uma unica aplicacao:
  1. Ingestao e saneamento da planilha da Schulz (IngestaoService).
  2. Consulta relacional (JOIN) e resultado final APROVADO / REPROVADO (CalibracaoService).
  3. Emissao do certificado de calibracao em arquivo (pasta "resultados").
  4. Interface grafica simples para o tecnico de metrologia (Tkinter).

Como executar:
  - Interface grafica (uso normal):  python 07_gerador_certificado.py
  - Modo terminal (testes):          python 07_gerador_certificado.py --console [planilha.xlsx]
  - Executavel (Windows):            Schulz_Calibracao.exe  (gerado pelo build_script.bat)
"""

import html
import os
import sys
from datetime import datetime


# ---------------------------------------------------------------------------
# Caminhos: funcionam tanto no VS Code (.py) quanto no executavel (.exe)
# ---------------------------------------------------------------------------
def caminho_base() -> str:
    """Pasta onde o programa esta.

    No executavel gerado pelo PyInstaller, __file__ aponta para uma pasta
    temporaria; por isso usamos a pasta do proprio .exe. Assim o banco e os
    certificados ficam ao lado do executavel, e nao se perdem ao fechar.
    """
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


RAIZ = caminho_base()
if not getattr(sys, "frozen", False):
    sys.path.insert(0, RAIZ)

from database import ConexaoBanco  # noqa: E402
from service import IngestaoService, CalibracaoService  # noqa: E402

CAMINHO_BANCO = os.path.join(RAIZ, "metrologia_schulz.db")
PASTA_RESULTADOS = os.path.join(RAIZ, "resultados")
PLANILHA_PADRAO = os.path.join(RAIZ, "planilha_schulz.xlsx")

SQL_RELATORIO = """
SELECT  m.idMedicao,
        m.dtHoraMedicao   AS data_hora,
        e.tagEquipamento  AS tag,
        e.nomeEquipamento AS equipamento,
        p.tagEquipamento  AS padrao_tag,
        t.nome            AS metrologista,
        s.nome            AS solicitante,
        m.codigo, m.parametro, m.unidade,
        m.valorNominal, m.valorObtido, m.desvio,
        m.toleranciaInferior, m.toleranciaSuperior,
        m.status
FROM medicoes m
JOIN equipamentos e       ON e.idEquipamento = m.equipamentoId
JOIN tecnicos     t       ON t.idTecnico     = m.tecnicoId
LEFT JOIN equipamentos p  ON p.idEquipamento = m.padraoId
LEFT JOIN tecnicos     s  ON s.idTecnico     = e.solicitanteId
WHERE e.tagEquipamento = ?
ORDER BY m.codigo
"""


def _fmt_tol(inf, sup) -> str:
    i = "-" if inf is None else f"{inf:+.4f}"
    s = "-" if sup is None else f"{sup:+.4f}"
    return f"{i} / {s}"


# ---------------------------------------------------------------------------
# Parte 1 (Liz) - ingestao + relatorio no terminal (usado pelo 05_main.py)
# ---------------------------------------------------------------------------
def executar_ingestao_e_relatorio(banco: ConexaoBanco, caminho_planilha: str) -> dict:
    """
    Executa a ingestao via Service e imprime o relatorio consolidado no terminal.
    Retorna o resumo da operacao de ingestao.
    """
    print("=" * 100)
    print("2) IMPORTACAO DA PLANILHA EXCEL (IngestaoService)")
    print("=" * 100)

    ingestao = IngestaoService(banco)
    resumo = ingestao.importar_planilha(caminho_planilha)

    tag = resumo["equipamento_tag"]
    print(f"[OK] Equipamento importado (TAG): {tag}")
    print(f"[OK] Registros de medicao salvos: {resumo['registros_salvos']}")

    if resumo["alertas"]:
        print("\n[ALERTAS DE HIGIENIZACAO]:")
        for alerta in resumo["alertas"]:
            print(f"- {alerta}")

    # Consulta os dados validados no banco para exibicao
    linhas = banco.consultar(SQL_RELATORIO, (tag,))
    if not linhas:
        return resumo

    cab = linhas[0]
    total = len(linhas)
    aprovadas = sum(1 for r in linhas if r["status"] == "APROVADO")
    reprovadas = sum(1 for r in linhas if r["status"] == "REPROVADO")
    pendentes = sum(1 for r in linhas if r["status"] == "PENDENTE")

    print("\n" + "=" * 100)
    print("RELATORIO DE CALIBRACAO - SCHULZ S.A. (Dados Importados da Planilha)")
    print("=" * 100)
    print(f"\nEquipamento: {cab['tag']} - {cab['equipamento']}")
    print(
        f"  Solicitante: {cab['solicitante'] or '-'} | "
        f"Padrao utilizado: {cab['padrao_tag'] or '-'} | "
        f"Metrologista: {cab['metrologista']}"
    )
    print(
        f"  {'Cod':<4} {'Parametro':<25} {'Un':<4} {'Nominal':>10} "
        f"{'Obtido':>10} {'Desvio':>10} {'Tol (inf / sup)':>19}  Status"
    )
    print("  " + "-" * 98)

    for r in linhas:
        print(
            f"  {r['codigo']:<4} {r['parametro']:<25} {r['unidade']:<4} "
            f"{r['valorNominal']:>10.4f} {r['valorObtido']:>10.4f} {r['desvio']:>+10.4f} "
            f"{_fmt_tol(r['toleranciaInferior'], r['toleranciaSuperior']):>19}  {r['status']}"
        )

    print("\n" + "-" * 100)
    print(
        f"RESUMO: {total} medicoes | {aprovadas} aprovadas | "
        f"{reprovadas} reprovadas | {pendentes} pendentes"
    )

    return resumo


# ---------------------------------------------------------------------------
# Integracao (Julio) - fluxo completo usado pela interface e pelo executavel
# ---------------------------------------------------------------------------
def _remover_importacao_anterior(banco: ConexaoBanco, caminho_planilha: str) -> int:
    """Se a mesma planilha (mesma TAG e mesma data) ja foi importada, apaga as
    medicoes antigas antes de gravar de novo. Evita duplicar ensaios quando o
    tecnico importa o mesmo arquivo duas vezes."""
    import openpyxl

    ingestao = IngestaoService(banco)
    planilha = openpyxl.load_workbook(caminho_planilha, data_only=True)
    registro = ingestao.ler_aba_registro(planilha)
    cabecalho, _ = ingestao.ler_aba_importacao(planilha)
    planilha.close()

    tag = ingestao.medicao_srv.limpar_nulo(registro["tag"])
    data_hora = ingestao.formatar_data_hora(registro["data"] or cabecalho["date"], cabecalho["time"])
    if not tag or not data_hora:
        return 0  # a propria ingestao vai bloquear e explicar o motivo

    antes = banco.consultar_um(
        "SELECT COUNT(*) AS n FROM medicoes WHERE dtHoraMedicao = ? AND equipamentoId IN "
        "(SELECT idEquipamento FROM equipamentos WHERE tagEquipamento = ?)",
        (data_hora, str(tag)),
    )["n"]
    if antes:
        banco.executar(
            "DELETE FROM medicoes WHERE dtHoraMedicao = ? AND equipamentoId IN "
            "(SELECT idEquipamento FROM equipamentos WHERE tagEquipamento = ?)",
            (data_hora, str(tag)),
        )
    return antes


def gerar_certificado(resultado: dict, linhas, resumo: dict, pasta_saida: str = PASTA_RESULTADOS) -> str:
    """Grava o certificado de calibracao em HTML (abre em qualquer navegador e
    pode ser impresso ou salvo em PDF). Nao exige biblioteca extra."""
    os.makedirs(pasta_saida, exist_ok=True)
    agora = datetime.now()
    tag_arquivo = "".join(c if c.isalnum() or c in "-._" else "_" for c in str(resultado["tag"]))
    caminho = os.path.join(pasta_saida, f"CERT_{tag_arquivo}_{agora:%Y%m%d_%H%M%S}.html")
    seq = 2
    while os.path.exists(caminho):  # duas emissoes no mesmo segundo nao se sobrescrevem
        caminho = os.path.join(pasta_saida, f"CERT_{tag_arquivo}_{agora:%Y%m%d_%H%M%S}_{seq}.html")
        seq += 1

    e = lambda v: html.escape("-" if v is None or v == "" else str(v))  # noqa: E731
    cor = {"APROVADO": "#1e7b34", "REPROVADO": "#b3261e"}.get(resultado["resultado_final"], "#8a6d00")

    linhas_html = []
    for r in linhas:
        classe = r["status"].lower()
        linhas_html.append(
            f"<tr class='{classe}'><td>{e(r['codigo'])}</td><td>{e(r['parametro'])}</td>"
            f"<td>{e(r['unidade'])}</td><td>{r['valorNominal']:.4f}</td>"
            f"<td>{e(_fmt_tol(r['toleranciaInferior'], r['toleranciaSuperior']))}</td>"
            f"<td>{r['valorObtido']:.4f}</td><td>{r['desvio']:+.4f}</td><td>{e(r['status'])}</td></tr>"
        )

    alertas = "".join(f"<li>{e(a)}</li>" for a in resumo.get("alertas", [])) or "<li>Nenhum alerta.</li>"
    erros = "".join(f"<li>{e(a)}</li>" for a in resumo.get("erros", []))

    documento = f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<title>Certificado de Calibração - {e(resultado['tag'])}</title>
<style>
 body{{font-family:Arial,Helvetica,sans-serif;margin:32px;color:#222}}
 h1{{font-size:22px;margin:0}} h2{{font-size:16px;margin-top:28px;border-bottom:1px solid #ccc;padding-bottom:4px}}
 .sub{{color:#666;font-size:13px}}
 table{{border-collapse:collapse;width:100%;font-size:13px;margin-top:8px}}
 th,td{{border:1px solid #ccc;padding:5px 7px;text-align:left}} th{{background:#1f4e79;color:#fff}}
 tr.reprovado td{{background:#fdecea}} tr.pendente td{{background:#fff8e1}}
 .resultado{{margin-top:20px;padding:14px;border:3px solid {cor};color:{cor};font-size:22px;font-weight:bold;text-align:center}}
 .dados td:first-child{{width:28%;font-weight:bold;background:#f4f6f8}}
 @media print{{body{{margin:12mm}}}}
</style></head><body>
<h1>Certificado de Calibração - Schulz S.A.</h1>
<div class="sub">Laboratório de Metrologia · Emitido automaticamente pelo MVP Schulz_Calibracao em {agora:%d/%m/%Y %H:%M}</div>

<h2>Identificação</h2>
<table class="dados">
<tr><td>Equipamento (TAG)</td><td>{e(resultado['tag'])} - {e(resultado['equipamento'])}</td></tr>
<tr><td>Padrão utilizado</td><td>{e(resultado['padrao_tag'])}</td></tr>
<tr><td>Metrologista responsável</td><td>{e(resultado['metrologista'])}</td></tr>
<tr><td>Solicitante</td><td>{e(resultado['solicitante'])}</td></tr>
<tr><td>Data da medição</td><td>{e(resultado['data_hora'])}</td></tr>
<tr><td>Planilha de origem</td><td>{e(resumo.get('arquivo'))}</td></tr>
</table>

<h2>Resultados das medições</h2>
<table><tr><th>Cod</th><th>Característica</th><th>Un</th><th>Nominal</th><th>Tol (inf / sup)</th><th>Obtido</th><th>Desvio</th><th>Status</th></tr>
{''.join(linhas_html)}
</table>

<h2>Métricas</h2>
<table class="dados">
<tr><td>Ensaios</td><td>{resultado['total_ensaios']}</td></tr>
<tr><td>Aprovados / Reprovados / Pendentes</td><td>{resultado['aprovadas']} / {resultado['reprovadas']} / {resultado['pendentes']}</td></tr>
<tr><td>Percentual de aprovação</td><td>{resultado['percentual_aprovacao']}%</td></tr>
<tr><td>Maior desvio absoluto</td><td>{resultado['maior_desvio_absoluto']:.4f}</td></tr>
</table>

<div class="resultado">RESULTADO FINAL DA CALIBRAÇÃO: {e(resultado['resultado_final'])}</div>

<h2>Alertas de higienização (ETL)</h2><ul>{alertas}</ul>
{"<h2>Linhas rejeitadas na importação</h2><ul>" + erros + "</ul>" if erros else ""}
</body></html>"""

    with open(caminho, "w", encoding="utf-8") as arquivo:
        arquivo.write(documento)
    return caminho


def processar_planilha(caminho_planilha: str, caminho_banco: str = CAMINHO_BANCO,
                       pasta_saida: str = PASTA_RESULTADOS) -> dict:
    """Fluxo completo do MVP: ingestao -> SQLite -> JOIN -> resultado -> certificado.
    Nao depende da interface, entao pode ser testado direto pelo terminal."""
    if not os.path.exists(caminho_planilha):
        raise FileNotFoundError(f"Arquivo nao encontrado: {caminho_planilha}")
    with ConexaoBanco(caminho_banco) as banco:
        banco.criar_tabelas()
        substituidas = _remover_importacao_anterior(banco, caminho_planilha)

        resumo = IngestaoService(banco).importar_planilha(caminho_planilha)
        resumo["arquivo"] = os.path.basename(caminho_planilha)
        resumo["medicoes_substituidas"] = substituidas

        calibracao = CalibracaoService(banco)
        tag = resumo["equipamento_tag"]
        linhas = calibracao.consultar_consolidado(tag)
        resultado = calibracao.gerar_resultado_final(tag)

    certificado = gerar_certificado(resultado, linhas, resumo, pasta_saida)
    return {"resumo": resumo, "resultado": resultado, "linhas": linhas, "certificado": certificado}


def abrir_arquivo(caminho: str):
    """Abre um arquivo ou pasta com o programa padrao do sistema."""
    if sys.platform.startswith("win"):
        os.startfile(caminho)  # type: ignore[attr-defined]
    else:
        import webbrowser
        webbrowser.open("file://" + os.path.abspath(caminho))


# ---------------------------------------------------------------------------
# Interface grafica (Tkinter)
# ---------------------------------------------------------------------------
def iniciar_interface():
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox

    janela = tk.Tk()
    janela.title("Schulz S.A. - Emissão de Certificados de Calibração (MVP)")
    janela.geometry("1000x680")
    janela.minsize(860, 560)

    estado = {"planilha": PLANILHA_PADRAO if os.path.exists(PLANILHA_PADRAO) else "", "certificado": None}

    # --- Topo: escolha da planilha
    topo = ttk.Frame(janela, padding=10)
    topo.pack(fill="x")
    ttk.Label(topo, text="Planilha de entrada:", font=("Segoe UI", 10, "bold")).pack(side="left")
    var_planilha = tk.StringVar(value=estado["planilha"] or "(nenhuma selecionada)")
    rotulo_planilha = ttk.Label(topo, textvariable=var_planilha)

    def selecionar():
        caminho = filedialog.askopenfilename(
            title="Selecione a planilha da MMC",
            initialdir=RAIZ,
            filetypes=[("Planilhas Excel", "*.xlsx *.xlsm"), ("Todos os arquivos", "*.*")],
        )
        if caminho:
            estado["planilha"] = caminho
            var_planilha.set(caminho)

    btn_processar = ttk.Button(topo, text="Importar e emitir certificado")
    btn_processar.pack(side="right")
    ttk.Button(topo, text="Selecionar planilha...", command=selecionar).pack(side="right", padx=8)
    rotulo_planilha.pack(side="left", padx=8, fill="x", expand=True)

    # --- Cabecalho do equipamento + resultado
    meio = ttk.Frame(janela, padding=(10, 0))
    meio.pack(fill="x")
    var_info = tk.StringVar(value="Selecione a planilha e clique em \"Importar e emitir certificado\".")
    ttk.Label(meio, textvariable=var_info, justify="left").pack(anchor="w")
    lbl_resultado = tk.Label(meio, text="", font=("Segoe UI", 20, "bold"), pady=6)
    lbl_resultado.pack(fill="x", pady=6)
    var_metricas = tk.StringVar()
    ttk.Label(meio, textvariable=var_metricas).pack(anchor="w")

    # --- Tabela de medicoes
    colunas = ("codigo", "parametro", "un", "nominal", "tol", "obtido", "desvio", "status")
    titulos = ("Cod", "Característica", "Un", "Nominal", "Tol (inf / sup)", "Obtido", "Desvio", "Status")
    larguras = (50, 220, 45, 90, 150, 90, 90, 100)
    quadro_tabela = ttk.Frame(janela, padding=10)
    quadro_tabela.pack(fill="both", expand=True)
    tabela = ttk.Treeview(quadro_tabela, columns=colunas, show="headings", height=12)
    for col, titulo, larg in zip(colunas, titulos, larguras):
        tabela.heading(col, text=titulo)
        tabela.column(col, width=larg, anchor="w" if col == "parametro" else "center")
    rolagem = ttk.Scrollbar(quadro_tabela, orient="vertical", command=tabela.yview)
    tabela.configure(yscrollcommand=rolagem.set)
    tabela.pack(side="left", fill="both", expand=True)
    rolagem.pack(side="right", fill="y")
    tabela.tag_configure("REPROVADO", background="#fdecea")
    tabela.tag_configure("PENDENTE", background="#fff8e1")

    # --- Alertas + botoes de saida
    base = ttk.Frame(janela, padding=(10, 0, 10, 10))
    base.pack(fill="x")
    ttk.Label(base, text="Alertas de higienização (ETL):").pack(anchor="w")
    txt_alertas = tk.Text(base, height=5, wrap="word")
    txt_alertas.pack(fill="x")
    botoes = ttk.Frame(base)
    botoes.pack(fill="x", pady=(8, 0))
    btn_abrir = ttk.Button(botoes, text="Abrir certificado", state="disabled",
                           command=lambda: abrir_arquivo(estado["certificado"]))
    btn_abrir.pack(side="left")

    def abrir_pasta():
        os.makedirs(PASTA_RESULTADOS, exist_ok=True)
        abrir_arquivo(PASTA_RESULTADOS)

    ttk.Button(botoes, text="Abrir pasta de resultados", command=abrir_pasta).pack(side="left", padx=8)
    var_status = tk.StringVar(value=f"Banco: {CAMINHO_BANCO}")
    ttk.Label(botoes, textvariable=var_status, foreground="#666").pack(side="right")

    def processar():
        if not estado["planilha"]:
            messagebox.showwarning("Planilha", "Selecione a planilha de entrada primeiro.")
            return
        janela.config(cursor="watch")
        janela.update()
        try:
            saida = processar_planilha(estado["planilha"])
        except Exception as erro:  # nenhuma falha pode fechar o programa
            messagebox.showerror("Não foi possível processar a planilha", str(erro))
            return
        finally:
            janela.config(cursor="")

        res, resumo = saida["resultado"], saida["resumo"]
        estado["certificado"] = saida["certificado"]

        var_info.set(
            f"Equipamento: {res['tag']} - {res['equipamento']}\n"
            f"Metrologista: {res['metrologista']}   |   Solicitante: {res['solicitante'] or '-'}   |   "
            f"Padrão: {res['padrao_tag'] or '-'}   |   Data: {res['data_hora']}"
        )
        cor = {"APROVADO": "#1e7b34", "REPROVADO": "#b3261e"}.get(res["resultado_final"], "#8a6d00")
        lbl_resultado.config(text=f"RESULTADO FINAL: {res['resultado_final']}", fg="white", bg=cor)
        var_metricas.set(
            f"{res['total_ensaios']} ensaios  |  {res['aprovadas']} aprovados  |  "
            f"{res['reprovadas']} reprovados  |  {res['pendentes']} pendentes  |  "
            f"aprovação {res['percentual_aprovacao']}%  |  maior desvio {res['maior_desvio_absoluto']:.4f}"
        )

        tabela.delete(*tabela.get_children())
        for r in saida["linhas"]:
            tabela.insert("", "end", tags=(r["status"],), values=(
                r["codigo"], r["parametro"], r["unidade"], f"{r['valorNominal']:.4f}",
                _fmt_tol(r["toleranciaInferior"], r["toleranciaSuperior"]),
                f"{r['valorObtido']:.4f}", f"{r['desvio']:+.4f}", r["status"],
            ))

        txt_alertas.delete("1.0", "end")
        linhas_alerta = list(resumo["alertas"]) + [f"[REJEITADA] {x}" for x in resumo.get("erros", [])]
        if resumo.get("medicoes_substituidas"):
            linhas_alerta.insert(0, f"Planilha já importada antes: {resumo['medicoes_substituidas']} "
                                    f"medições antigas foram substituídas.")
        txt_alertas.insert("end", "\n".join(linhas_alerta) or "Nenhum alerta.")

        btn_abrir.config(state="normal")
        var_status.set(f"Certificado salvo em: {saida['certificado']}")

    btn_processar.config(command=processar)
    janela.mainloop()


# ---------------------------------------------------------------------------
# Modo terminal (para testes no VS Code)
# ---------------------------------------------------------------------------
def executar_console(caminho_planilha: str = PLANILHA_PADRAO):
    saida = processar_planilha(caminho_planilha)
    res = saida["resultado"]
    print(f"Planilha: {caminho_planilha}")
    print(f"Equipamento: {res['tag']} - {res['equipamento']}")
    print(f"Ensaios: {res['total_ensaios']} | aprovados {res['aprovadas']} | "
          f"reprovados {res['reprovadas']} | pendentes {res['pendentes']}")
    print(f"RESULTADO FINAL DA CALIBRACAO: {res['resultado_final']}")
    print(f"Certificado: {saida['certificado']}")
    return saida


def main():
    argumentos = sys.argv[1:]
    if "--console" in argumentos:
        resto = [a for a in argumentos if a != "--console"]
        try:
            executar_console(resto[0] if resto else PLANILHA_PADRAO)
        except Exception as erro:
            print(f"[ERRO] {erro}")
            sys.exit(1)
    else:
        iniciar_interface()


if __name__ == "__main__":
    main()