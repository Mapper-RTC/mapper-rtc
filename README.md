<div align="center">

  <img src="./icon.png" alt="Ícone do projeto" width="140" />
  
  # Mapper RTC 🧭

  <p>
    <img src="https://img.shields.io/badge/python-3.12%2B-3776AB?style=flat" alt="Python" />
    <img src="https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white" alt="FastAPI" />
    <img src="https://img.shields.io/github/stars/Mapper-RTC/mapper-rtc?style=social" alt="GitHub Stars" />
    <br>
    <img src="https://img.shields.io/github/v/release/Mapper-RTC/mapper-rtc?style=flat&label=release&labelColor=555555&color=000000" alt="Release" />
    <img src="https://img.shields.io/github/license/Mapper-RTC/mapper-rtc?style=flat&label=license&labelColor=555555&color=000000" alt="License" />
    <img src="https://img.shields.io/github/last-commit/Mapper-RTC/mapper-rtc?style=flat&label=last%20commit&labelColor=555555&color=000000" alt="Last Commit" />
  </p>

</div>

**Mapper RTC** é uma API desenvolvida em `Python` com `FastAPI` para simplificar a consulta das correlações fiscais trazidas pela Reforma Tributária do Consumo.

O projeto usa como base o Anexo VIII e relaciona os subitens da [Lei Complementar nº 116/2003](https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp116.htm) aos novos códigos NBS, indicadores de operação (cIndOp) e classificações tributárias (cClassTrib). A consulta funciona nos dois sentidos, porque um subitem pode ter várias NBS e uma mesma NBS pode aparecer em vários subitens.

A API adota uma **arquitetura de dados em memória**, as informações são lidas e indexadas uma única vez, quando a aplicação inicia.

### Endpoints

Todos os endpoints usam o método `GET` e respondem em json. A rota raiz abre uma página que explica o projeto e permite testar os endpoints direto no navegador.

| Endpoint | O que retorna | Formatos aceitos |
| :--- | :--- | :--- |
| `/versions` | Versões do Anexo VIII carregadas e quantos subitens cada uma tem. |  |
| `/{version}/lc116` | Lista dos subitens. O parâmetro `search` filtra pela descrição, sem diferenciar acentos. | `search` com 3 letras ou mais |
| `/{version}/lc116/{code}` | NBS, operações (cIndOp e local de incidência) e cClassTrib de um subitem. | `01.01`, `1.01`, `0101`, `99.01.01` |
| `/{version}/nbs/{code}` | Em quais subitens uma NBS aparece. | `1.0105.70.00` ou `101057000` |
| `/{version}/cclasstrib/{code}` | Onde uma classificação tributária é usada (subitem, NBS e cIndOp). | `000001` ou `1` |

*Campos que não existem em uma versão do Anexo VIII vêm como `null`. Nas versões v1-00-00 e v1-01-00 vêm preenchidos `ps_onerosa` e `adq_exterior`; na v1-02-00, vêm os campos `codigo_atividade_sn` e `descricao_atividade_sn`. Quando o Anexo VIII descreve um serviço sem código NBS, `codigo` vem `null`.*

### Versões do Anexo VIII

O parâmetro `{version}` indica qual versão da tabela de correlação será consultada.

| Versão | Descrição |
| :--- | :--- |
| `v1-00-00` | Primeira versão publicada do Anexo VIII. |
| `v1-01-00` | Primeira atualização oficial do Anexo VIII. |
| `v1-02-00` | Atualização de 26/10/2026, com as atividades do Simples Nacional. |

### Erros

| Status | Código | Quando acontece |
| :---: | :--- | :--- |
| `400` | `INVALID_LC116_CODE`, `INVALID_NBS_CODE`, `INVALID_CCLASSTRIB_CODE` | O código não está no formato esperado. A resposta traz um exemplo válido. |
| `400` | `SEARCH_TOO_SHORT` | A busca tem menos de 3 letras. |
| `404` | `VERSION_NOT_FOUND` | A versão não existe. A resposta lista as versões disponíveis. |
| `404` | `LC116_NOT_FOUND`, `NBS_NOT_FOUND`, `CCLASSTRIB_NOT_FOUND` | O código está no formato certo, mas não aparece no Anexo VIII daquela versão. |
| `404` | `ROUTE_NOT_FOUND` | O endereço não existe. |
| `405` | `METHOD_NOT_ALLOWED` | Foi usado um método diferente de `GET`. |
| `500` | `INTERNAL_SERVER_ERROR` | Erro inesperado no servidor. |

### Como os dados são processados

Os dados têm origem nas planilhas oficiais de correlação publicadas pelo Portal da Nota Fiscal de Serviço eletrônica, na [Documentação Técnica com Atualizações da Reforma Tributária do Consumo](https://www.gov.br/nfse/pt-br/biblioteca/documentacao-tecnica/rtc), no formato `.xlsx`.

O processamento acontece em duas etapas:

1. A planilha é colocada em `data/raw/<versão>/` e os scripts em `scripts/` fazem a extração, a normalização e a transformação dos dados, gerando um json em `data/processed/<versão>/`

2. Ao iniciar, a API carrega todos os json de `data/processed/`, indexa os dados em memória e os mantém disponíveis enquanto estiver no ar

```text
[ Preparação dos dados ]
.xlsx ──> data/raw ──> scripts/ ──> data/processed (.json)
                                          │
                                   (carga inicial)
                                          ▼
[ Execução da API ]
Endpoints <── Indexação em memória <── Inicialização
```

Para processar as versões novas de `data/raw`:

```bash
python scripts/runner.py
```

Para reprocessar todas as versões:

```bash
python scripts/runner.py --force
```

### 📁 Estrutura do projeto

```text
mapper-rtc/
│
├── app/                         # código-fonte da API
│   ├── models/                  # modelos das respostas
│   ├── routes/                  # endpoints (versions, lc116, nbs, cclasstrib)
│   ├── services/                # carga dos dados e normalização de códigos
│   ├── errors.py                # formato padrão dos erros
│   └── main.py                  # ponto de entrada da aplicação
│
├── data/
│   ├── raw/                     # planilhas oficiais (.xlsx), uma pasta por versão
│   └── processed/               # arquivos JSON gerados pelos scripts
│
├── scripts/                     # processamento das planilhas
│   ├── extractor.py             # leitura da planilha, inclusive células mescladas
│   ├── transform.py             # montagem da hierarquia item → NBS → operação → cClassTrib
│   ├── exporter.py              # exportação para JSON
│   └── runner.py                # executa todo o processamento
│
├── site/                        # página inicial (HTML, CSS e JS) com VLibras
│
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```

### 🚀 Executando localmente

**Pré-requisitos:** Python 3.12+ e Git.

**1. Clone o repositório**

```bash
git clone https://github.com/Mapper-RTC/mapper-rtc.git
```

```bash
cd mapper-rtc
```

**2. Crie e ative um ambiente virtual**

_Linux/macOS_

```bash
python -m venv .venv
```

```bash
source .venv/bin/activate
```

_Windows_

```powershell
python -m venv .venv
```

```powershell
.venv\Scripts\activate
```

**3. Instale as dependências**

```bash
pip install -r requirements.txt
```

**4. Inicie a aplicação**

```bash
uvicorn app.main:app --reload
```

A API fica disponível em `http://localhost:8000`, e a rota raiz abre a página do projeto com os endpoints para testar.

### 📋 Aviso

> Projeto independente, informativo e sem vínculo com órgãos públicos. Os dados podem conter inconsistências ou desatualizações legais, sem responsabilidade pelos resultados do uso. Sugestões ou correções: arthursipereira.contato@gmail.com.
>
> Destinado apenas a consultas pontuais, não faça crawling, varreduras ou loops; para a base completa, use os JSONs em `data/processed` ou rode a API localmente.Não há SLA ou compromisso de uptime contínuo, podendo sair do ar ou mudar sem aviso prévio.

