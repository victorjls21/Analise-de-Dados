# src/main.py
"""
Uso:
    python -m src.main                      # lê lista_clientes.csv e consulta as APIs
    python -m src.main --offline            # sem ViaCEP e sem IBGE (nomes)
    python -m src.main --entrada outro.csv --saida resultados
"""

import argparse
import sys
from pathlib import Path

from src.processamento import processar_clientes
from src.relatorio import gerar_relatorio, montar_dataframe, montar_ocorrencias
from src.repo.csv_repo import ler_clientes
from src.repo.json_repo import salvar_json
from src.services.cep_service import CEPService
from src.services.genero_service import GeneroService


def main() -> None:
    parser = argparse.ArgumentParser(description="Normalização e validação de dados de clientes")
    parser.add_argument("--entrada", default="lista_clientes.csv", help="CSV de entrada (separado por TAB)")
    parser.add_argument("--saida", default="saida", help="pasta dos arquivos gerados")
    parser.add_argument("--offline", action="store_true", help="não consulta ViaCEP nem IBGE (nomes)")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")  # acentos corretos no terminal do Windows

    clientes = ler_clientes(args.entrada)
    print(f"Clientes carregados: {len(clientes)}")

    pessoas = processar_clientes(
        clientes,
        cep_service=None if args.offline else CEPService(),
        genero_service=None if args.offline else GeneroService(),
    )
    registros = [p.to_dict() for p in pessoas]

    pasta = Path(args.saida)
    salvar_json(registros, pasta / "clientes.json")

    df = montar_dataframe(registros)
    # CSV com ; e BOM para abrir direto no Excel e no Power BI
    df.to_csv(pasta / "clientes_tratados.csv", sep=";", index=False, encoding="utf-8-sig")
    # uma linha por ocorrência, usada no dashboard do Power BI (powerbi/)
    montar_ocorrencias(df).to_csv(pasta / "ocorrencias.csv", sep=";", index=False, encoding="utf-8-sig")

    relatorio = gerar_relatorio(df, com_endereco=not args.offline)
    (pasta / "relatorio.txt").write_text(relatorio + "\n", encoding="utf-8")
    print(relatorio)
    print(f"\nArquivos gerados em: {pasta.resolve()}")


if __name__ == "__main__":
    main()
