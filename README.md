# AWS Athena — Processador de Relatórios de Investimentos

Pipeline de dados que processa relatórios mensais consolidados de investimentos (Excel) e os converte para Parquet no datalake S3, consultáveis via AWS Athena.

## O que o projeto faz

1. Lê arquivos `.xlsx` com relatórios mensais de investimentos
2. Limpa e padroniza os dados (colunas em snake_case, remoção de linhas vazias e totalizadores)
3. Extrai ano e mês do nome do arquivo para criar as partições
4. Salva cada aba como `data.parquet` na camada `trusted` do datalake

### Abas processadas

| Aba | Descrição |
|-----|-----------|
| Posição - ETF | Posição atual em ETFs |
| Posição - Fundos | Posição atual em fundos de investimento |
| Posição - Renda Fixa | Posição em renda fixa |
| Posição - Tesouro Direto | Posição em Tesouro Direto |
| Proventos Recebidos | Dividendos e proventos recebidos |
| Negociações | Histórico de compras e vendas |

### Estrutura de pastas gerada no datalake

```
trusted/
├── posicao-etf/
│   └── year=2025/
│       └── month=11/
│           └── data.parquet
├── posicao-fundos/
│   └── ...
└── ...
```

## Estrutura do projeto

```
src/
├── local_process.py   # Processamento local (Excel → Parquet local)
├── lambda_process.py  # Processamento via AWS Lambda (S3 → S3)
├── helpers.py         # Utilitários (listagem de arquivos)
├── main.py            # Entrypoint para execução local
└── teste.ipynb        # Notebook de exploração
```

## Como executar localmente

**Pré-requisitos:** Python 3.12+, [uv](https://docs.astral.sh/uv/)

```bash
# Instala dependências
uv sync

# Coloca os relatórios em src/relatorios/ com o padrão de nome:
# relatorio-consolidado-mensal-AAAA-NOMEMES.xlsx
# Ex: relatorio-consolidado-mensal-2025-novembro.xlsx

# Executa o processamento
uv run python src/main.py
```

Os arquivos Parquet serão gerados em `src/trusted/`.

## Fluxo AWS Lambda

A Lambda é acionada automaticamente por eventos de upload no bucket S3 (camada `raw`).

```
S3 raw (upload .xlsx)
        │
        ▼
   lambda_handler
        │
        ▼
  wr.s3.read_excel   ← awswrangler lê direto do S3
        │
        ▼
  _processar_dataframe
        │
        ▼
  S3 trusted (data.parquet)
```

Para configurar, faça o deploy da função `lambda_handler` em `lambda_process.py` com um trigger S3 apontando para o bucket `raw`.

> **Atenção:** defina o nome do bucket `trusted` na variável `bucket` dentro de `_salvar_como_parquet_s3` antes do deploy.

## Padrão de nome dos arquivos

Os arquivos devem seguir o padrão:

```
relatorio-consolidado-mensal-{ANO}-{MES}.xlsx
```

Onde `{MES}` é o nome do mês em português sem acento: `janeiro`, `fevereiro`, `marco`, `abril`, `maio`, `junho`, `julho`, `agosto`, `setembro`, `outubro`, `novembro`, `dezembro`.
