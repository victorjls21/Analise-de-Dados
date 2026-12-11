# src/models/pessoa.py

import re

from src.services.cpf_service import validar_cpf

EMAIL_REGEX = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$")


class Pessoa:
    PREPOSICOES = {'da', 'de', 'do', 'das', 'dos', 'e'}

    def __init__(self, nome_completo, email, celular, cpf, cep, interesse):
        self.nome_completo = (nome_completo or "").strip()
        self.email = (email or "").strip().lower()
        self.celular = (celular or "").strip()
        self.cpf = (cpf or "").strip()
        self.cep = (cep or "").strip()
        self.interesse = (interesse or "").strip()
        self.endereco = {}
        self.ddd_cep = ""

        self.primeiro_nome = ""
        self.segundo_nome = ""
        self.genero = ""
        self.observacoes = []

    def normalizar_nome(self):
        palavras = self.nome_completo.lower().split()
        nome_normalizado = []

        for p in palavras:
            if p in self.PREPOSICOES:
                nome_normalizado.append(p)
            else:
                nome_normalizado.append(p.capitalize())

        self.nome_completo = " ".join(nome_normalizado)
        self.primeiro_nome = nome_normalizado[0] if nome_normalizado else ""

        # Segundo nome: a palavra seguinte ao primeiro nome, levando junto a
        # preposição quando houver ("André de Bifur ..." -> "de Bifur").
        segundo = []
        for palavra in nome_normalizado[1:]:
            segundo.append(palavra)
            if palavra not in self.PREPOSICOES:
                break
        self.segundo_nome = " ".join(segundo)

        if not self.nome_completo:
            self.observacoes.append("Nome ausente")

    def validar_email(self):
        if not self.email:
            self.observacoes.append("E-mail ausente")
        elif not EMAIL_REGEX.match(self.email):
            self.observacoes.append("E-mail inválido")

    def validar_cpf(self):
        cpf_apenas_digitos = ''.join(filter(str.isdigit, self.cpf))
        if not cpf_apenas_digitos:
            self.observacoes.append("CPF ausente")
        elif not validar_cpf(cpf_apenas_digitos):
            self.observacoes.append("CPF inválido")
        self.cpf = cpf_apenas_digitos

    def aplicar_endereco(self, dados_cep: dict):
        """Recebe a resposta do ViaCEP (ou {} quando o CEP não foi encontrado)."""
        self.cep = ''.join(filter(str.isdigit, self.cep))
        if not dados_cep:
            self.observacoes.append("CEP inválido")
            self.endereco = {}
            return

        self.endereco = {
            "logradouro": dados_cep.get("logradouro", ""),
            "bairro": dados_cep.get("bairro", ""),
            "cidade": dados_cep.get("localidade", ""),
            "uf": dados_cep.get("uf", ""),
        }
        self.ddd_cep = dados_cep.get("ddd", "")

    def normalizar_celular(self):
        """
        Padroniza o celular no formato (DD) 9XXXX-XXXX.

        - 11 dígitos: DDD + 9 + número.
        - 10 dígitos: DDD + número antigo de 8 dígitos (acrescenta o 9).
        - 8 ou 9 dígitos: número sem DDD; o DDD é inferido pelo CEP.
        - outros tamanhos: celular inválido.
        """
        digitos = ''.join(filter(str.isdigit, self.celular))

        if not digitos:
            self.observacoes.append("Celular ausente")
            self.celular = ""
            return

        if len(digitos) in (8, 9):
            if not self.ddd_cep:
                self.observacoes.append("Celular sem DDD")
                self.celular = digitos
                return
            digitos = self.ddd_cep + digitos
            self.observacoes.append("DDD inferido pelo CEP")

        if len(digitos) == 10:
            digitos = digitos[:2] + '9' + digitos[2:]
        elif len(digitos) != 11:
            self.observacoes.append("Celular inválido")
            self.celular = digitos
            return

        ddd = digitos[:2]
        numero = digitos[2:]
        self.celular = f"({ddd}) {numero[:5]}-{numero[5:]}"

    def to_dict(self) -> dict:
        return {
            "nome_completo": self.nome_completo,
            "primeiro_nome": self.primeiro_nome,
            "segundo_nome": self.segundo_nome,
            "genero": self.genero,
            "email": self.email,
            "celular": self.celular,
            "interesse": self.interesse,
            "cpf": self.cpf,
            "cep": self.cep,
            "logradouro": self.endereco.get("logradouro", ""),
            "bairro": self.endereco.get("bairro", ""),
            "cidade": self.endereco.get("cidade", ""),
            "estado": self.endereco.get("uf", ""),
            "observacoes": "; ".join(self.observacoes),
        }
