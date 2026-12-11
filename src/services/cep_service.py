import requests


class CEPService:
    """Consulta endereços na API pública do ViaCEP, com cache por CEP."""

    URL = "https://viacep.com.br/ws/{cep}/json/"

    def __init__(self, timeout: float = 5):
        self.timeout = timeout
        self._cache: dict[str, dict] = {}

    def buscar_por_cep(self, cep: str) -> dict:
        cep = ''.join(filter(str.isdigit, cep or ""))
        if len(cep) != 8:
            return {}
        if cep in self._cache:
            return self._cache[cep]

        dados = {}
        try:
            response = requests.get(self.URL.format(cep=cep), timeout=self.timeout)
            if response.status_code == 200:
                resposta = response.json()
                if "erro" not in resposta:
                    dados = resposta
        except (requests.RequestException, ValueError):
            pass

        self._cache[cep] = dados
        return dados
