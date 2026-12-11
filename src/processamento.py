# src/processamento.py

from src.models.pessoa import Pessoa


def processar_clientes(clientes: list[dict], cep_service=None, genero_service=None) -> list[Pessoa]:
    """
    Normaliza e valida cada cliente lido do CSV.

    cep_service e genero_service são opcionais: sem eles (modo offline) o
    endereço e o gênero ficam em branco e o restante da validação continua.
    """
    pessoas = []
    for linha in clientes:
        p = Pessoa(
            nome_completo=linha.get("NomeCompleto"),
            email=linha.get("Email"),
            celular=linha.get("Celular"),
            cpf=linha.get("CPF"),
            cep=linha.get("CEP"),
            interesse=linha.get("Interesse"),
        )
        p.normalizar_nome()
        p.validar_email()
        p.validar_cpf()
        if cep_service is not None:
            p.aplicar_endereco(cep_service.buscar_por_cep(p.cep))
        p.normalizar_celular()
        pessoas.append(p)

    if genero_service is not None:
        generos = genero_service.buscar([p.primeiro_nome for p in pessoas])
        for p in pessoas:
            p.genero = generos.get(p.primeiro_nome, "")

    return pessoas
