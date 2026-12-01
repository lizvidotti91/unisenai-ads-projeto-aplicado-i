"""
08_resultado_calibracao.py - Projeto Aplicado I (UniSENAI) - Schulz S.A.
Consulta relacional (JOIN) no SQLite, consulta dos ensaios aprovados/reprovados 
e geracao automatica do resultado final de calibracao.
"""

import os
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, RAIZ)

from database import ConexaoBanco
from service import CalibracaoService

CAMINHO_BANCO = os.path.join(RAIZ, "metrologia_schulz.db")


def _fmt_tol(inf, sup) -> str:
    i = "-" if inf is None else f"{inf:+.4f}"
    s = "-" if sup is None else f"{sup:+.4f}"
    return f"{i} / {s}"


def exibir_resultado_final(banco: ConexaoBanco, tag: str) -> dict:
    servico = CalibracaoService(banco)

    print("\n" + "=" * 100)
    print("RESULTADO FINAL DE CALIBRACAO (consulta relacional no SQLite)")
    print("=" * 100)

    # Consulta relacional (JOIN): equipamento + tecnico + medicoes
    consolidado = servico.consultar_consolidado(tag)
    if not consolidado:
        print(f"[ERRO] Nenhuma medicao encontrada para o equipamento '{tag}'.")
        return {}

    # Consulta dos ensaios aprovados e reprovados
    aprovados = servico.consultar_ensaios_por_status(tag, "APROVADO")
    reprovados = servico.consultar_ensaios_por_status(tag, "REPROVADO")

    print("\n--- ENSAIOS APROVADOS " + "-" * 78)
    if aprovados:
        for r in aprovados:
            print(
                f"  {r['codigo']:<4} {r['parametro']:<25} "
                f"desvio {r['desvio']:+.4f} {r['unidade']}  "
                f"tol {_fmt_tol(r['toleranciaInferior'], r['toleranciaSuperior'])}"
            )
    else:
        print("  (nenhum ensaio aprovado)")

    print("\n--- ENSAIOS REPROVADOS " + "-" * 77)
    if reprovados:
        for r in reprovados:
            print(
                f"  {r['codigo']:<4} {r['parametro']:<25} "
                f"desvio {r['desvio']:+.4f} {r['unidade']}  "
                f"tol {_fmt_tol(r['toleranciaInferior'], r['toleranciaSuperior'])}"
            )
    else:
        print("  (nenhum ensaio reprovado)")

    # Resultado final gerado automaticamente a partir das metricas
    resultado = servico.gerar_resultado_final(tag)

    print("\n" + "-" * 100)
    print(f"Equipamento: {resultado['tag']} - {resultado['equipamento']}")
    print(
        f"  Metrologista: {resultado['metrologista']} | "
        f"Solicitante: {resultado['solicitante'] or '-'} | "
        f"Padrao: {resultado['padrao_tag'] or '-'} | Data: {resultado['data_hora']}"
    )
    print(
        f"  Metricas: {resultado['total_ensaios']} ensaios | "
        f"{resultado['aprovadas']} aprovados | {resultado['reprovadas']} reprovados | "
        f"{resultado['pendentes']} pendentes | "
        f"aprovacao {resultado['percentual_aprovacao']}% | "
        f"maior desvio absoluto {resultado['maior_desvio_absoluto']:.4f}"
    )
    print("\n" + "*" * 100)
    print(f"  RESULTADO FINAL DA CALIBRACAO: {resultado['resultado_final']}")
    print("*" * 100)

    return resultado


def main():
    if not os.path.exists(CAMINHO_BANCO):
        print(f"[ERRO] Banco nao encontrado: {CAMINHO_BANCO}")
        print("Execute primeiro o 05_main.py para importar a planilha.")
        sys.exit(1)

    try:
        with ConexaoBanco(CAMINHO_BANCO) as banco:
            # Usa o primeiro instrumento calibrado cadastrado no banco
            row = banco.consultar_um(
                "SELECT tagEquipamento FROM equipamentos "
                "WHERE tipo = 'INSTRUMENTO' ORDER BY idEquipamento LIMIT 1"
            )
            if row is None:
                print("[ERRO] Nenhum instrumento cadastrado no banco.")
                sys.exit(1)

            exibir_resultado_final(banco, row["tagEquipamento"])

    except (RuntimeError, ValueError) as erro:
        print(f"\n[ERRO] Falha na execucao: {erro}")
        sys.exit(1)


if __name__ == "__main__":
    main()