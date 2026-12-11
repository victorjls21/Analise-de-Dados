# 📊 Sistema de Análise e Normalização de Dados de Clientes

Projeto em Python que lê uma base de clientes em CSV, **trata, valida e enriquece** os dados com APIs públicas e gera um **relatório de qualidade dos dados**, além de arquivos prontos para JSON, Excel e Power BI.

Feito com **Programação Orientada a Objetos**, arquitetura em camadas (modelos, serviços e repositórios), **pandas** para a análise e **pytest** para os testes.

---

## 🧠 O que o sistema faz

| Campo | Regras e ações |
|---|---|
| **Nome** | Padroniza maiúsculas e minúsculas (preposições como *da*, *de*, *dos* ficam em minúsculo) e extrai primeiro e segundo nome. |
| **E-mail** | Converte para minúsculo e valida o formato. |
| **CPF** | Mantém só os dígitos e valida pelos dígitos verificadores. |
| **CEP** | Consulta a API do **ViaCEP** para obter logradouro, bairro, cidade, estado e DDD da região. |
| **Celular** | Padroniza para `(DD) 9XXXX-XXXX`. Acrescenta o 9 em números antigos e, quando falta o DDD, **usa o DDD da cidade do CEP**. |
| **Gênero** | Inferido pelo primeiro nome com a **API de Nomes do IBGE** (Censo): compara quantas pessoas têm o nome no sexo feminino e no masculino. |
| **Observações** | Lista de problemas encontrados em cada registro: `CPF inválido`, `CEP inválido`, `Celular sem DDD`, `DDD inferido pelo CEP` etc. |

---

## ▶️ Como rodar

```bash
git clone https://github.com/victorjls21/Analise-de-Dados.git
cd Analise-de-Dados
python -m venv .venv
.venv\Scripts\activate          # Windows  (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt

python -m src.main              # processa lista_clientes.csv consultando as APIs
python -m src.main --offline    # sem internet: pula ViaCEP e IBGE
python -m src.main --entrada outra_base.csv --saida resultados
```

Testes (não usam internet, as APIs são simuladas):

```bash
python -m pytest
```

---

## 📤 Arquivos gerados (pasta `saida/`)

| Arquivo | Para quê |
|---|---|
| `clientes.json` | Dados tratados em JSON estruturado (`{"users": [...]}`). |
| `clientes_tratados.csv` | Mesmos dados separados por `;` com BOM UTF-8, abrem direto no **Excel** e no **Power BI**. Inclui as colunas `qtd_problemas` e `registro_valido` para montar indicadores. |
| `relatorio.txt` | Relatório de qualidade dos dados (o mesmo impresso no terminal). |

Exemplo de registro em `clientes.json`:

```json
{
  "nome_completo": "André de Bifur Gomes Ribeiro",
  "primeiro_nome": "André",
  "segundo_nome": "de Bifur",
  "genero": "masculino",
  "email": "andrebifur@testmail.org",
  "celular": "(51) 95212-7281",
  "interesse": "Desenvolvimento de Jogos Digitais",
  "cpf": "94097729828",
  "cep": "90460070",
  "logradouro": "Rua Amélia Teles",
  "bairro": "Petrópolis",
  "cidade": "Porto Alegre",
  "estado": "RS",
  "observacoes": "CPF inválido; DDD inferido pelo CEP"
}
```

O celular original era `52127281`, sem DDD e sem o 9. Como o CEP é de Porto Alegre, o sistema completou para `(51) 95212-7281` e registrou isso nas observações.

---

## 📈 Relatório de qualidade (base de exemplo com 50 clientes)

```
Total de registros: 50
Registros sem nenhum problema: 15 (30%)

Qualidade por campo (% de valores válidos):
  CPF       30/50 (60%)
  E-mail    50/50 (100%)
  Celular   34/50 (68%)
  CEP       32/50 (64%)

Celulares corrigidos com o DDD do CEP: 11

Ocorrências encontradas:
  CPF inválido              20
  CEP inválido              18
  DDD inferido pelo CEP     11
  Celular sem DDD           7
  Celular ausente           6
  Celular inválido          3
```

O relatório completo também traz a distribuição de clientes por estado, por gênero e por área de interesse.

---

## 📁 Estrutura

```
Analise-de-Dados/
├── lista_clientes.csv          # base de exemplo (dados fictícios, separada por TAB)
├── requirements.txt
├── pytest.ini
├── src/
│   ├── main.py                 # ponto de entrada (linha de comando)
│   ├── processamento.py        # orquestra a normalização de cada cliente
│   ├── relatorio.py            # DataFrame pandas e relatório de qualidade
│   ├── models/
│   │   └── pessoa.py           # classe Pessoa: regras de nome, e-mail, CPF, CEP e celular
│   ├── services/
│   │   ├── cpf_service.py      # dígitos verificadores do CPF
│   │   ├── cep_service.py      # integração com o ViaCEP (com cache)
│   │   └── genero_service.py   # integração com a API de Nomes do IBGE (com cache)
│   └── repo/
│       ├── csv_repo.py         # leitura do CSV
│       └── json_repo.py        # escrita do JSON
└── tests/
    └── test_validacoes.py      # 19 testes de CPF, nome, e-mail, celular, processamento e relatório
```

---

## 🛠️ Tecnologias

Python 3.10+ · pandas · requests · pytest · APIs ViaCEP e IBGE

> Todos os dados de `lista_clientes.csv` são fictícios.
