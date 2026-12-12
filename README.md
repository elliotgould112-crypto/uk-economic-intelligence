# UK Economic Intelligence Platform

An end-to-end data engineering and AI analytics project
for exploring UK economic conditions, initially focusing
on housing affordability, earnings, rental prices and
interest rates.

## Project status

**Stage 2 complete: source discovery and statistical validation.**

Next stage: production Python ingestion framework.

The project is under active development.

## Objectives

- Automate acquisition of public economic datasets.
- Implement a medallion architecture using Databricks
  and Delta Lake.
- Build documented and tested dimensional models using dbt.
- Develop an AI agent capable of querying trusted economic data.
- Deliver an interactive Streamlit analytics application.

## Technology stack

| Component | Technology |
|---|---|
| Source acquisition | Python, Requests, BeautifulSoup |
| Data profiling | Pandas, Calamine, Openpyxl |
| Cloud data platform | Databricks |
| Data storage | Delta Lake |
| Data transformation | PySpark |
| Analytical modelling | dbt Core, SQL |
| Artificial intelligence | LLM APIs, tool calling, RAG |
| Application | Streamlit |
| Testing | pytest, dbt tests |
| CI/CD | GitHub Actions |
| Version control | Git, GitHub |

The stack includes technologies planned for subsequent stages.

## Source discovery

Six acquisition modules cover economic statistics and
geographical reference products from HM Land Registry,
the Office for National Statistics and the Bank of England.

### Validated discovery snapshot

| Dataset | Coverage |
|---|---|
| UK House Price Index | 152730 records |
| ASHE | 12 annual editions |
| Private rental prices | 50694 records |
| Bank Rate | 143 monthly observations |
| Geographical references | Approximately 1.5 million records profiled |
| Housing affordability | 16848 normalised fact rows |

Snapshot date: 12 December 2026.

### Validation highlights

- All 478 distinct official geographical identifiers
  from HPI, ASHE and PIPR matched ONS reference data.
- Historical geographical relationships and validity
  intervals were investigated.
- All 16724 comparable official affordability ratios
  reconciled within 0.01 ratio points.
- Excel formatting metadata identified 587 observations
  using annualised weekly earnings.
- Source-specific statistical missingness and
  geographical identifier conventions were documented.

## Target architecture

Public data sources
    -> Python acquisition
    -> Bronze Delta
    -> Silver PySpark
    -> dbt Gold
    -> AI agent and Streamlit

Source acquisition and exploratory validation are
implemented. Production data layers and application
components remain in development.

## Repository structure

    config/       Source configuration and identifier mappings
    src/          Reusable acquisition and processing utilities
    scripts/      Discovery and validation scripts
    notebooks/    Databricks development notebooks
    dbt/          Planned analytical models
    app/          Planned Streamlit application
    tests/        Automated tests
    evaluations/  Planned AI evaluation framework
    docs/         Architecture and statistical documentation

## Documentation

- [Architecture](docs/architecture.md)
- [Requirements](docs/requirements.md)
- [Data sources](docs/data_sources.md)
- [Data dictionary](docs/data_dictionary.md)
- [Engineering decisions](docs/decisions.md)

Detailed development history is maintained in the
repository's GitHub Wiki.

## Local setup

Clone the repository and create a Python 3.12 environment.

    python3.12 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.lock.txt

Copy .env.example to .env and configure the required
local Databricks settings.

Authenticate using the Databricks CLI.

## Source acquisition

Run acquisition modules individually from the repository root.

    python -m src.ingestion.bank_of_england
    python -m src.ingestion.house_prices
    python -m src.ingestion.earnings
    python -m src.ingestion.rental_prices
    python -m src.ingestion.geography
    python -m src.ingestion.housing_affordability

Original downloaded datasets are stored under data/raw.

Credentials and raw datasets are excluded from Git.

## Development roadmap

1. Development environment and connectivity — complete.
2. Source discovery and validation — complete.
3. Production ingestion framework.
4. Databricks Bronze layer.
5. PySpark Silver layer.
6. dbt setup.
7. Gold dimensional models.
8. dbt testing and documentation.
9. Pipeline orchestration.
10. AI agent fundamentals.
11. Analytical agent development.
12. Retrieval and evaluation.
13. Streamlit application.
14. Automated CI/CD.
15. Portfolio documentation and deployment.

## Licence

Project code is licensed under MIT.

Source data remains subject to the applicable publisher
licensing and attribution requirements.
