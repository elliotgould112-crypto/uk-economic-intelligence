# UK Economic Intelligence Platform

An end-to-end data engineering and AI-powered analytics platform for exploring UK economic conditions, with an initial focus on housing affordability, earnings, rental prices and interest rates.

## Project objectives

- Automate ingestion of publicly available UK economic datasets.
- Implement a medallion architecture using Databricks and Delta Lake.
- Build tested and documented dimensional models using dbt.
- Develop an AI analytical agent capable of querying trusted economic data.
- Deliver an interactive analytics application using Streamlit.

## Technology stack

| Component | Technology |
|---|---|
| Data ingestion | Python |
| Cloud data platform | Databricks |
| Data storage | Delta Lake |
| Data cleansing | PySpark |
| Analytical modelling | dbt Core, SQL |
| Artificial intelligence | LLM APIs, tool calling, RAG |
| Front-end | Streamlit |
| Testing | pytest, dbt tests |
| CI/CD | GitHub Actions |
| Version control | Git, GitHub |

## Planned data sources

- HM Land Registry
- Office for National Statistics
- Bank of England

## Planned architecture

Public Data Sources → Python Ingestion → Bronze → Silver → dbt Gold → AI Agent and Analytics Application

## Project status

Stage 1 — Development environment and infrastructure setup.

### Implemented

- GitHub repository and project structure.
- Python 3.12 virtual environment.
- Dependency management.
- Secure local configuration.
- Databricks workspace and OAuth authentication.
- Successful programmatic SQL execution.

### Upcoming

- Data discovery and requirements.
- Automated Python ingestion pipelines.
- Bronze and Silver Delta tables.
- dbt dimensional modelling and testing.
- Pipeline orchestration.
- AI agent development and evaluation.
- Interactive analytics application.
- Automated CI/CD.

## Local setup

1. Clone the repository.
2. Create a Python 3.12 virtual environment.
3. Install dependencies from `requirements.lock.txt`.
4. Copy `.env.example` to `.env`.
5. Configure Databricks workspace details.
6. Authenticate using the Databricks CLI.

Credentials and locally downloaded datasets are excluded from version control.

## Licence

MIT