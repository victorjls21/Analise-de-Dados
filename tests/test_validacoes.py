import pytest

from src.models.pessoa import Pessoa
from src.processamento import processar_clientes
from src.relatorio import gerar_relatorio, montar_dataframe, montar_ocorrencias
from src.services.cpf_service import validar_cpf


def nova_pessoa(**campos):
    base = dict(nome_completo="Fulano", email="a@b.com", celular="", cpf="", cep="", interesse="")
    base.update(campos)
    return Pessoa(**base)


# ---------- CPF ----------
@pytest.mark.parametrize("cpf", ["52998224725", "529.982.247-25"])
def test_cpf_valido(cpf):
    assert validar_cpf(cpf)


@pytest.mark.parametrize("cpf", ["52998224724", "11111111111", "123", ""])
def test_cpf_invalido(cpf):
    assert not validar_cpf(cpf)


def test_pessoa_cpf_invalido_gera_observacao_e_fica_so_com_digitos():
    p = nova_pessoa(cpf="940.977.298-28")
    p.validar_cpf()
    assert p.cpf == "94097729828"
    assert "CPF inválido" in p.observacoes


# ---------- Nome ----------
def test_nome_padronizado_com_preposicoes_minusculas():
    p = nova_pessoa(nome_completo="RAFAELA TEIXEIRA DAS GRAÇAS BORIN")
    p.normalizar_nome()
    assert p.nome_completo == "Rafaela Teixeira das Graças Borin"
    assert p.primeiro_nome == "Rafaela"
    assert p.segundo_nome == "Teixeira"


def test_segundo_nome_leva_a_preposicao():
    p = nova_pessoa(nome_completo="André de Bifur Gomes Ribeiro")
    p.normalizar_nome()
    assert p.segundo_nome == "de Bifur"


# ---------- E-mail ----------
@pytest.mark.parametrize("email,obs", [
    ("camila.teixeira@example.com", None),
    ("sem-arroba.com", "E-mail inválido"),
    ("", "E-mail ausente"),
])
def test_email(email, obs):
    p = nova_pessoa(email=email)
    p.validar_email()
    assert p.observacoes == ([obs] if obs else [])


# ---------- Celular ----------
def test_celular_completo():
    p = nova_pessoa(celular="85 964795652")
    p.normalizar_celular()
    assert p.celular == "(85) 96479-5652"
    assert p.observacoes == []


def test_celular_antigo_de_8_digitos_ganha_o_9():
    p = nova_pessoa(celular="92 13309243")
    p.normalizar_celular()
    assert p.celular == "(92) 91330-9243"


def test_celular_sem_ddd_usa_o_ddd_do_cep():
    p = nova_pessoa(celular="52127281")
    p.aplicar_endereco({"localidade": "Porto Alegre", "uf": "RS", "ddd": "51"})
    p.normalizar_celular()
    assert p.celular == "(51) 95212-7281"
    assert "DDD inferido pelo CEP" in p.observacoes


def test_celular_sem_ddd_e_sem_cep():
    p = nova_pessoa(celular="935337567")
    p.normalizar_celular()
    assert "Celular sem DDD" in p.observacoes


@pytest.mark.parametrize("celular,obs", [("331326", "Celular inválido"), ("", "Celular ausente")])
def test_celular_invalido_ou_ausente(celular, obs):
    p = nova_pessoa(celular=celular)
    p.normalizar_celular()
    assert obs in p.observacoes


# ---------- Processamento e relatório (sem rede) ----------
class CEPFalso:
    def buscar_por_cep(self, cep):
        return {"localidade": "Recife", "uf": "PE", "ddd": "81"} if cep.startswith("5") else {}


class GeneroFalso:
    def buscar(self, nomes):
        return {n: "feminino" if n.endswith("a") else "masculino" for n in nomes}


def test_processamento_completo_e_relatorio():
    clientes = [
        {"NomeCompleto": "camila teixeira", "Email": "camila@example.com", "Celular": "914519250",
         "CPF": "52998224725", "CEP": "51230-330", "Interesse": "UX/UI"},
        {"NomeCompleto": "JOÃO THORIN OAK", "Email": "joao@", "Celular": "331326",
         "CPF": "083.527.418-50", "CEP": "00000-000", "Interesse": "UX/UI"},
    ]
    pessoas = processar_clientes(clientes, CEPFalso(), GeneroFalso())

    camila, joao = pessoas
    assert camila.celular == "(81) 91451-9250"
    assert camila.endereco["cidade"] == "Recife"
    assert camila.genero == "feminino"
    assert joao.nome_completo == "João Thorin Oak"
    assert {"E-mail inválido", "Celular inválido", "CEP inválido"} <= set(joao.observacoes)

    df = montar_dataframe([p.to_dict() for p in pessoas])
    assert df["registro_valido"].tolist() == [True, False]
    texto = gerar_relatorio(df)
    assert "Total de registros: 2" in texto
    assert "PE" in texto


def test_ocorrencias_uma_linha_por_problema_com_campo_e_tipo():
    import pandas as pd

    df = montar_dataframe([
        {"observacoes": "CPF inválido; DDD inferido pelo CEP"},
        {"observacoes": ""},
        {"observacoes": "E-mail inválido; Celular sem DDD; CEP inválido"},
    ])
    assert df["id_cliente"].tolist() == [1, 2, 3]
    assert df["registro_valido"].tolist() == [False, True, False]

    oc = montar_ocorrencias(df)
    assert len(oc) == 5
    assert set(oc.columns) == {"id_cliente", "ocorrencia", "campo", "tipo"}
    linha = oc[oc["ocorrencia"] == "DDD inferido pelo CEP"].iloc[0]
    assert (linha["id_cliente"], linha["campo"], linha["tipo"]) == (1, "Celular", "correção")
    assert oc.loc[oc["ocorrencia"] == "CEP inválido", "campo"].item() == "CEP"
    assert (oc["tipo"] == "problema").sum() == 4
    assert isinstance(oc, pd.DataFrame)
