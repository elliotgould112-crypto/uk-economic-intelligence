# Platform Requirements

## Objective

Develop a reproducible end-to-end data engineering and
AI analytics platform for exploring UK economic conditions.

The initial use case concerns housing affordability,
earnings, rental prices and interest rates.

## Functional requirements

| ID | Requirement |
|---|---|
| FR-01 | Discover and acquire supported public data releases automatically. |
| FR-02 | Preserve original source artifacts and acquisition lineage. |
| FR-03 | Process historical and newly published observations. |
| FR-04 | Implement Bronze, Silver and Gold data layers. |
| FR-05 | Normalise geographical identifiers using authoritative reference data. |
| FR-06 | Preserve statistical missingness, suppression and estimation methods. |
| FR-07 | Compare house prices, earnings and rental prices by geography and period. |
| FR-08 | Calculate explicitly defined affordability measures. |
| FR-09 | Present official published affordability benchmarks separately from derived measures. |
| FR-10 | Support controlled mortgage repayment scenarios. |
| FR-11 | Provide a natural-language analytical interface. |
| FR-12 | Attribute analytical outputs to their underlying sources. |
| FR-13 | Expose interactive visualisations and geographical filters. |
| FR-14 | Automate pipeline execution and quality reporting. |

## Non-functional requirements

| ID | Requirement |
|---|---|
| NFR-01 | Keep credentials and raw datasets outside version control. |
| NFR-02 | Support safe repeat ingestion without unintended duplicates. |
| NFR-03 | Maintain reproducible dependency specifications. |
| NFR-04 | Detect schema changes and unexpected data quality failures. |
| NFR-05 | Preserve source publication and acquisition metadata. |
| NFR-06 | Avoid silent modification of original source artifacts. |
| NFR-07 | Restrict analytical agent database access to read-only operations. |
| NFR-08 | Provide automated tests for critical transformations. |
| NFR-09 | Document known methodological limitations. |
| NFR-10 | Operate within available development infrastructure and resource limits. |

## Initial analytical scope

England and Wales local authority-level analysis from
2015 onwards, with country and regional benchmarks
where available.

Preserve broader geographical source coverage without
assuming every geography is comparable across sources.

## Analytical measures

- Nominal house prices and growth.
- Median annual earnings and growth.
- Monthly rental prices and growth.
- Official house price-to-earnings ratios.
- HPI-based price-to-earnings proxy.
- Annualised rent-to-earnings ratio.
- Monthly average Bank Rate.
- Modelled mortgage repayment affordability.

## Statistical limitations

House price measures use different methodologies
across HPI and HPSSA.

Earnings represent gross individual employee earnings
rather than household disposable income.

Bank Rate is not a consumer mortgage interest rate.

Annual earnings must not be summed across months.

Historical geographical identifier overlap does not
independently establish statistical comparability.

## Out of scope for the initial release

- Real-time economic data streaming.
- Personal financial advice.
- Individual mortgage eligibility assessment.
- Automated reconstruction of incompatible historical geographies.
- Unvalidated predictive economic forecasting.
- Commercial production service-level guarantees.

## Acceptance criteria

The initial platform is complete when supported data
sources can be acquired reproducibly, transformed into
tested analytical models and queried through the
application and AI interface.

Numerical outputs must be traceable to trusted source
data and documented statistical definitions.
