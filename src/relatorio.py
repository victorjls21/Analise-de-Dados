# src/relatorio.py

import pandas as pd

CAMPOS_VALIDADOS = {
    "CPF": ("CPF inválido", "CPF ausente"),
    "E-mail": ("E-mail inválido", "E-mail ausente"),
    "Celular": ("Celular inválido", "Celular ausente", "Celular sem DDD"),
    "CEP": ("CEP inválido",),
}


def montar_dataframe(registros: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(registros)
    obs = df["observacoes"].fillna("").str.split("; ")
    df["qtd_problemas"] = obs.apply(
        lambda itens: sum(1 for i in itens if i and i != "DDD inferido pelo CEP")
    )
    df["registro_valido"] = df["qtd_problemas"] == 0
    return df


def gerar_relatorio(df: pd.DataFrame, com_endereco: bool = True) -> str:
    total = len(df)
    linhas = ["=" * 60, "RELATÓRIO DE QUALIDADE DOS DADOS DE CLIENTES", "=" * 60]
    linhas.append(f"Total de registros: {total}")
    validos = int(df["registro_valido"].sum())
    linhas.append(f"Registros sem nenhum problema: {validos} ({validos / total:.0%})")

    linhas.append("\nQualidade por campo (% de valores válidos):")
    for campo, problemas in CAMPOS_VALIDADOS.items():
        if campo == "CEP" and not com_endereco:
            continue
        com_problema = df["observacoes"].apply(lambda o: any(p in o for p in problemas))
        ok = total - int(com_problema.sum())
        linhas.append(f"  {campo:<8} {ok:>3}/{total} ({ok / total:.0%})")

    inferidos = int(df["observacoes"].str.contains("DDD inferido pelo CEP").sum())
    if inferidos:
        linhas.append(f"\nCelulares corrigidos com o DDD do CEP: {inferidos}")

    linhas.append("\nOcorrências encontradas:")
    ocorrencias = (
        df["observacoes"].str.split("; ").explode().loc[lambda s: s != ""].value_counts()
    )
    for nome, qtd in ocorrencias.items():
        linhas.append(f"  {nome:<25} {qtd}")

    if com_endereco and df["estado"].ne("").any():
        linhas.append("\nClientes por estado:")
        for uf, qtd in df.loc[df["estado"] != "", "estado"].value_counts().items():
            linhas.append(f"  {uf:<4} {qtd}")

    if df["genero"].ne("").any():
        linhas.append("\nClientes por gênero (inferido pelo primeiro nome):")
        for genero, qtd in df.loc[df["genero"] != "", "genero"].value_counts().items():
            linhas.append(f"  {genero:<12} {qtd}")

    linhas.append("\nClientes por área de interesse:")
    for interesse, qtd in df["interesse"].value_counts().items():
        linhas.append(f"  {interesse:<45} {qtd}")

    return "\n".join(linhas)
