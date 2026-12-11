import unicodedata

import requests


def _sem_acento(texto: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn"
    )


class GeneroService:
    """
    Infere o gênero provável a partir do primeiro nome usando a API de Nomes
    do IBGE (Censo), pública e sem token.

    Para cada nome, compara quantas pessoas foram registradas com aquele nome
    no sexo feminino e no masculino. Se um dos lados tiver pelo menos
    `proporcao_minima` do total, ele é o gênero inferido; caso contrário, ou se
    o nome não existir no Censo, o resultado é "indefinido".
    """

    URL = "https://servicodados.ibge.gov.br/api/v2/censos/nomes/{nome}"

    def __init__(self, timeout: float = 10, proporcao_minima: float = 0.8):
        self.timeout = timeout
        self.proporcao_minima = proporcao_minima
        self._cache: dict[str, str] = {}

    def _frequencia(self, nome: str, sexo: str) -> int:
        response = requests.get(self.URL.format(nome=nome), params={"sexo": sexo}, timeout=self.timeout)
        response.raise_for_status()
        dados = response.json()
        return sum(p["frequencia"] for item in dados for p in item.get("res", []))

    def inferir(self, primeiro_nome: str) -> str:
        chave = _sem_acento(primeiro_nome or "").lower()
        if not chave:
            return ""
        if chave in self._cache:
            return self._cache[chave]

        try:
            fem = self._frequencia(chave, "F")
            masc = self._frequencia(chave, "M")
        except (requests.RequestException, ValueError, KeyError):
            return ""  # sem rede: não guarda no cache, segue sem gênero

        total = fem + masc
        if total == 0:
            genero = "indefinido"
        elif fem / total >= self.proporcao_minima:
            genero = "feminino"
        elif masc / total >= self.proporcao_minima:
            genero = "masculino"
        else:
            genero = "indefinido"

        self._cache[chave] = genero
        return genero

    def buscar(self, nomes: list[str]) -> dict[str, str]:
        return {nome: self.inferir(nome) for nome in nomes}
