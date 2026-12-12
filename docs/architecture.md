# Platform Architecture

## Current implementation status

Stages 1 and 2 establish the development environment,
source acquisition modules, statistical profiling and
proposed analytical architecture.

Databricks connectivity has been validated.

Production Delta tables, dbt models, orchestration,
AI capabilities and application deployment have not
yet been implemented.

## Target architecture

Public sources
    -> Python acquisition framework
    -> Immutable source files and acquisition manifests
    -> Databricks Bronze
    -> PySpark Silver
    -> dbt Gold
    -> AI analytical agent and Streamlit application

## Source acquisition

Python modules discover publisher releases dynamically
and acquire original source files.

The discovery implementation includes source-specific
integrity checks, retry behaviour and idempotency checks.

Stage 3 will consolidate common functionality into a
shared production ingestion framework.

## Bronze layer

Retain source-aligned records, publication identifiers,
acquisition metadata and original source values.

Preserve source statistical markers and supplementary
metadata, including formatting-encoded attributes.

Maintain reproducibility through immutable source
artifacts and release-aware lineage.

## Silver layer

Use PySpark and Delta Lake to implement typed,
normalised and validated datasets.

Responsibilities include:

- Date and numeric type conversion.
- Missingness and statistical suppression handling.
- Geographical identity normalisation.
- Statistical category normalisation.
- Reference integrity and candidate key validation.
- Source-specific methodological lineage.
- Duplicate detection and quality reporting.

## Gold layer

Use dbt Core and SQL to implement documented
dimensional models and analytical transformations.

### Proposed dimensions

- dim_date
- dim_geography
- dim_geography_type
- dim_rental_category
- dim_statistical_basis

### Proposed facts

- fact_house_prices
- fact_earnings
- fact_rental_prices
- fact_bank_rate
- fact_housing_affordability

### Proposed geographical bridges

- bridge_geography_changes
- bridge_geography_equivalents
- bridge_geography_hierarchy

Physical model names and grains remain subject to
implementation testing.

## Geographical modelling

Use authoritative ONS geographical identifiers wherever
available and controlled internal identifiers otherwise.

Distinguish economic observation dates, administrative
validity dates and statistical geographical vintage.

Preserve as-published statistical geographies.

Do not assume historical boundary comparability solely
from matching names or administrative relationships.

## AI analytical layer

The planned AI agent will access documented, curated
economic data using controlled analytical tools.

The agent should provide source attribution, reporting
periods, methodological qualifications and reproducible
query evidence where appropriate.

Use retrieval-augmented generation for methodology
and metric definitions rather than treating an LLM as
the authoritative numerical data source.

Restrict database access to read-only analytical
operations with validated query execution.

## Application layer

Streamlit will provide interactive geographical and
temporal comparisons, charts and natural-language
analytical queries.

## Cross-cutting concerns

- Secure credential management.
- Release-aware ingestion.
- Data quality testing.
- Pipeline observability.
- Reproducible dependencies.
- Automated CI/CD.
- Source attribution and licensing.
