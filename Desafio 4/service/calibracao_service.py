from database import ConexaoBanco, MedicaoDAO


class CalibracaoService:
    def __init__(self, conexao: ConexaoBanco):
        self.conexao = conexao
        self.dao = MedicaoDAO(conexao)

    def consultar_consolidado(self, tag_equipamento: str):
        return self.dao.consultar_consolidado_por_tag(tag_equipamento)

    def consultar_ensaios_por_status(self, tag_equipamento: str, status: str):
        status_limpo = str(status).strip().upper()
        if status_limpo not in ("APROVADO", "REPROVADO", "PENDENTE"):
            raise ValueError(f"Status inválido: '{status}'.")
        return self.dao.listar_ensaios_por_status(tag_equipamento, status_limpo)

    def gerar_resultado_final(self, tag_equipamento: str) -> dict:
        linhas = self.consultar_consolidado(tag_equipamento)
        if not linhas:
            raise ValueError(f"Nenhuma medição encontrada para o equipamento '{tag_equipamento}'.")

        total = len(linhas)
        aprovadas = sum(1 for r in linhas if r["status"] == "APROVADO")
        reprovadas = sum(1 for r in linhas if r["status"] == "REPROVADO")
        pendentes = total - aprovadas - reprovadas

        maior_desvio_absoluto = max(abs(r["desvio"]) for r in linhas)
        percentual_aprovacao = round((aprovadas / total) * 100.0, 2)

        if reprovadas > 0:
            resultado = "REPROVADO"
        elif pendentes > 0:
            resultado = "PENDENTE"
        else:
            resultado = "APROVADO"

        reprovados_detalhe = [
            {
                "codigo": r["codigo"],
                "parametro": r["parametro"],
                "desvio": r["desvio"],
                "toleranciaInferior": r["toleranciaInferior"],
                "toleranciaSuperior": r["toleranciaSuperior"],
            }
            for r in linhas if r["status"] == "REPROVADO"
        ]

        cab = linhas[0]
        return {
            "tag": cab["tag"],
            "equipamento": cab["equipamento"],
            "metrologista": cab["metrologista"],
            "solicitante": cab["solicitante"],
            "padrao_tag": cab["padrao_tag"],
            "data_hora": cab["data_hora"],
            "total_ensaios": total,
            "aprovadas": aprovadas,
            "reprovadas": reprovadas,
            "pendentes": pendentes,
            "percentual_aprovacao": percentual_aprovacao,
            "maior_desvio_absoluto": maior_desvio_absoluto,
            "ensaios_reprovados": reprovados_detalhe,
            "resultado_final": resultado,
        }