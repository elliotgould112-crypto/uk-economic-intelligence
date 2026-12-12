# Data Dictionary

## Document metadata

| Attribute | Value |
|---|---|
| Project | UK Economic Intelligence |
| Last updated | 12 December 2026 |
| Development stage | Stage 2 — Data Discovery and Profiling |
| Status | Working technical specification |

## 0. Cross-source data conventions

### Temporal conventions

- Monthly analytical observations use period_month, represented by the first calendar day of the reporting month.
- Original source reporting dates must be preserved.
- Annual reporting periods retain their source-specific definitions.
- Economic reference periods, publication dates and geographical boundary vintages are separate concepts.
- Ingestion timestamps are recorded in UTC.
- Historical revisions must remain distinguishable from duplicate ingestion.

### Geographical conventions

- Official GSS geographical codes are the preferred natural identifiers.
- Geographical names must not be used as primary join keys.
- Source geographical identifiers and descriptions must be preserved.
- National, regional, county and local authority observations must be explicitly classified.
- Historical geographical codes must not be overwritten with current geographical codes.
- Missing identifiers may only be recovered through controlled reference mappings.
- Fuzzy geographical name matching must not automatically assign identifiers.
- Geographical boundary vintages must be distinguished from economic reporting periods.

### Numeric conventions

- Monetary values are expressed in GBP unless otherwise specified.
- Monetary values are stored using fixed-precision decimal types in Silver.
- Percentage values are stored as percentages, not decimal fractions.
- Missing, suppressed and inapplicable observations must not automatically be converted to zero.
- Published medians, indices and percentage changes are non-additive measures.

### Data lineage conventions

Where applicable, Silver records should retain:

| Column | Data type | Description |
|---|---|---|
| source_file | STRING | Original source filename |
| source_release | STRING | Source publication identifier |
| source_geography_code | STRING | Original geographical identifier |
| source_geography_name | STRING | Original geographical description |
| ingested_at | TIMESTAMP | UTC ingestion timestamp |

Original source files will remain unchanged in raw storage.

Bronze will preserve source observations and ingestion metadata.

Silver will standardise types, identifiers and statistical conventions.

Gold will provide business-facing dimensional models and derived analytical measures.

---

## 1. Bank of England — Monthly Bank Rate

### Dataset metadata

| Attribute | Value |
|---|---|
| Publisher | Bank of England |
| Series code | IUMABEDR |
| Source format | CSV |
| Publication frequency | Monthly |
| Geographical coverage | United Kingdom |
| Grain | One observation per calendar month |
| Candidate primary key | DATE |
| Observed historical coverage | January 2015 – November 2026 |
| Initial record count | 143 |
| Profiling date | 12 December 2026 |
| Acquisition method | Automated HTTP request |

### Source schema

| Source column | Observed type | Description |
|---|---|---|
| DATE | String | Reporting month, represented by the final calendar day |
| IUMABEDR | Float64 | Monthly average official Bank Rate, expressed as a percentage |

### Proposed Silver schema

| Column | Data type | Nullable | Description |
|---|---|---|---|
| period_month | DATE | No | First calendar day of reporting month |
| period_end_date | DATE | No | Original month-end reporting date |
| bank_rate_pct | DECIMAL(10,4) | No | Monthly average Bank Rate |
| geography_code | STRING | No | United Kingdom geographical identifier |
| source_series_code | STRING | No | Original Bank of England series identifier |
| source_release | STRING | No | Source extraction or publication identifier |
| source_file | STRING | No | Original source filename |
| ingested_at | TIMESTAMP | No | UTC ingestion timestamp |

### Proposed analytical key

- geography_code
- period_month
- source_series_code

Publication versions must additionally be distinguished where historical snapshots are retained.

### Observed profiling results

| Metric | Value |
|---|---|
| Total observations | 143 |
| Unique reporting dates | 143 |
| Duplicate records | 0 |
| Null dates | 0 |
| Null interest rates | 0 |
| Missing historical months | 0 |
| Minimum observed Bank Rate | 0.10% |
| Maximum observed Bank Rate | 5.25% |
| Latest observed monthly average | 3.9643% |
| Latest reporting month | November 2026 |

### Proposed quality rules

- Reporting dates must be unique within each source release.
- Reporting dates must be valid calendar dates.
- Source reporting dates must correspond to month-end dates.
- Standardised monthly dates must correspond to month-start dates.
- Interest rate values must be numeric.
- Neither source field may contain null values.
- Missing monthly observations must be identified.
- Incomplete reporting periods must not be interpreted as missing historical data.
- Historical source revisions must remain distinguishable from duplicate ingestion.

### Methodological limitations

Bank Rate is a monetary policy interest rate, not a consumer mortgage interest rate.

Monthly average observations may differ from the rate prevailing at the end of a month.

Interest rate values are stored as percentages, not decimal fractions.

The series represents national monetary policy and does not vary by local authority.

Mortgage affordability calculations must use separately defined mortgage interest rate assumptions.

---

## 2. HM Land Registry — UK House Price Index

### Dataset metadata

| Attribute | Value |
|---|---|
| Publisher | HM Land Registry |
| Source format | CSV |
| Refresh frequency | Monthly |
| Release inspected | September 2026 |
| Source records | 152,730 |
| Source columns | 54 |
| Unique geographical areas | 405 |
| File size | 33.61 MB |
| In-memory size | 67.37 MB |
| Earliest observation | April 1968 |
| Latest observation | September 2026 |
| Grain | Geographical area × reporting month |
| Composite candidate key | AreaCode, Date |
| Duplicate records | 0 |
| Duplicate composite keys | 0 |
| Acquisition method | Automated release discovery and streamed download |

### Core source schema

| Source column | Observed type | Description |
|---|---|---|
| Date | String | Reporting month in DD/MM/YYYY format |
| RegionName | String | Published geographical area name |
| AreaCode | String | Published geographical identifier |
| AveragePrice | Integer | Published average property price in GBP |
| Index | Float | House price index |
| IndexSA | Float | Seasonally adjusted house price index |
| 1m%Change | Float | Monthly percentage price change |
| 12m%Change | Float | Annual percentage price change |
| AveragePriceSA | Float | Seasonally adjusted average price |
| SalesVolume | Float | Number of property transactions |

### Additional source column families

- Detached properties
- Semi-detached properties
- Terraced properties
- Flats
- Cash purchases
- Mortgage purchases
- First-time buyers
- Former owner-occupiers
- New-build properties
- Existing properties

These families contain combinations of price, index, monthly change, annual change and transaction volume measures.

### Proposed core Silver schema

| Column | Data type | Nullable |
|---|---|---|
| period_month | DATE | No |
| geography_code | STRING | No |
| geography_name | STRING | No |
| source_geography_code | STRING | No |
| source_geography_name | STRING | No |
| geography_vintage | STRING | Yes |
| average_price_gbp | DECIMAL(14,2) | No |
| house_price_index | DECIMAL(10,2) | No |
| monthly_change_pct | DECIMAL(10,4) | Yes |
| annual_change_pct | DECIMAL(10,4) | Yes |
| sales_volume | BIGINT | Yes |
| source_release | STRING | No |
| source_file | STRING | No |
| ingested_at | TIMESTAMP | No |

Additional property-category fields will be preserved and modelled separately where required.

### Proposed analytical key

- geography_code
- period_month

The source release must additionally form part of the key when retaining multiple historical publication versions.

### Observed missingness

| Source column | Approximate missingness |
|---|---|
| Date | 0% |
| RegionName | 0% |
| AreaCode | 0% |
| AveragePrice | 0% |
| Index | 0% |
| IndexSA | 96.48% |
| AveragePriceSA | 96.48% |
| 1m%Change | 0.30% |
| 12m%Change | 3.18% |
| SalesVolume | 2.92% |

Several additional buyer-category and financing-category measures have substantially higher missingness.

Missingness must be interpreted according to source coverage and metric applicability.

### Data quality rules

- Geographical codes and reporting dates must not be null.
- Geographical code and reporting month must form a unique key within each release.
- Reporting dates must be valid.
- Standardised reporting months must use the first calendar day.
- Average prices and index values must be positive.
- Transaction volumes must be non-negative integers where available.
- Missing values in optional metrics must be preserved.
- Geographical aggregation levels must be explicitly classified.
- Historical revisions must be distinguished from duplicate ingestion.
- Geographical identifiers must be validated against authoritative reference data.

### Methodological limitations

The source includes overlapping geographical aggregation levels, including national, regional, county and local authority observations.

Published HPI average prices must not be interpreted as median transaction prices.

Historical coverage varies by geography and metric.

Missing values may represent unavailable or inapplicable observations rather than data quality failures.

House price indices are not additive across geographical areas or property categories.

Published average prices cannot be summed to produce regional or national average prices.

The Bronze layer will preserve all source columns and records.

Analytical scope restrictions will be applied downstream.

### Historical revision management

Monthly HPI releases may revise previously published observations.

The platform must distinguish:

- Original economic reporting month.
- Source publication version.
- Ingestion timestamp.

Historical observations must not automatically be treated as duplicates simply because their geographical identifiers and reporting dates match observations from an earlier release.

---

## 3. ONS — Annual Survey of Hours and Earnings

### Dataset metadata

| Attribute | Value |
|---|---|
| Publisher | Office for National Statistics |
| Dataset | ASHE Table 8 — Residence-based earnings |
| Estimates workbook | Table 8.7a |
| Statistical quality workbook | Table 8.7b |
| Selected worksheet | Full-Time |
| Source format | ZIP containing Excel workbooks |
| Refresh frequency | Annual |
| Reference period | Tax year ending 5 April |
| Historical coverage | 2015–2026 |
| Historical editions acquired | 12 |
| Historical editions initially validated | 12 |
| Publication status, 2015–2025 | Revised |
| Publication status, 2026 | Provisional |
| Legacy workbook format | XLS, 2015–2022 |
| Modern workbook format | XLSX, 2023–2026 |
| Excel parsing engine | Calamine, selected following equivalence testing |
| Acquisition method | Automated historical release discovery |
| Candidate grain | Geography × reporting year × population category × publication version |

### Edition selection policy

The acquisition process discovers available annual publications automatically.

For each reporting year:

- Prefer the revised edition where available.
- Fall back to the provisional edition where revised data is unavailable.
- Preserve previously downloaded editions.
- Validate archive integrity before processing.
- Skip existing valid archives where appropriate.
- Identify missing historical reporting years.

The preferred edition is the default analytical version.

Previously acquired provisional or revised releases may be retained for historical publication analysis.

### Physical workbook structure

| Component | Position |
|---|---|
| Worksheet title | Excel row 1 |
| Multi-row header | Excel rows 3–5 |
| Final column header | Excel row 5 |
| First analytical observation | Excel row 6 |
| Analytical source columns | A–Q |
| Empty separator column | R |
| Statistical quality legend | S–T |
| Methodological footnotes | Following analytical observations |

Observed worksheet dimensions include:

| Edition | Rows | Columns |
|---|---|---|
| 2015 revised | 442 | 20 |
| 2025 revised | 406 | 20 |
| 2026 provisional | 406 | 20 |

Worksheet dimensions must not be assumed constant across publications.

Historical archives may contain nested directories.

Workbook discovery must support both XLS and XLSX extensions.

### Core source fields

| Source field | Column position | Description |
|---|---|---|
| Description | A | Geographical area name |
| Code | B | Geographical identifier, potentially missing or prefixed with an apostrophe |
| Number of jobs | C | Indicative job count in thousands |
| Median | D | Median gross annual earnings |
| Annual percentage change | E | Published annual change in median earnings |
| Mean | F | Mean gross annual earnings |
| Annual percentage change | G | Published annual change in mean earnings |
| 10th percentile | H | 10th percentile annual earnings |
| 20th percentile | I | 20th percentile annual earnings |
| 25th percentile | J | 25th percentile annual earnings |
| 30th percentile | K | 30th percentile annual earnings |
| 40th percentile | L | 40th percentile annual earnings |
| 60th percentile | M | 60th percentile annual earnings |
| 70th percentile | N | 70th percentile annual earnings |
| 75th percentile | O | 75th percentile annual earnings |
| 80th percentile | P | 80th percentile annual earnings |
| 90th percentile | Q | 90th percentile annual earnings |

The corresponding CV workbook uses the same layout for statistical quality measures.

CVs are not provided for annual percentage change estimates.

### Proposed Silver schema

| Column | Data type | Nullable |
|---|---|---|
| reporting_year | INTEGER | No |
| period_end_date | DATE | No |
| geography_code | STRING | No |
| geography_name | STRING | No |
| source_geography_code | STRING | Yes |
| source_geography_name | STRING | No |
| geography_code_origin | STRING | No |
| geography_vintage | STRING | Yes |
| employment_category | STRING | No |
| median_annual_pay_gbp | DECIMAL(14,2) | Yes |
| mean_annual_pay_gbp | DECIMAL(14,2) | Yes |
| median_annual_change_pct | DECIMAL(10,4) | Yes |
| mean_annual_change_pct | DECIMAL(10,4) | Yes |
| median_pay_cv_pct | DECIMAL(10,4) | Yes |
| mean_pay_cv_pct | DECIMAL(10,4) | Yes |
| median_pay_quality | STRING | Yes |
| mean_pay_quality | STRING | Yes |
| median_pay_suppression_reason | STRING | Yes |
| mean_pay_suppression_reason | STRING | Yes |
| median_cv_suppression_reason | STRING | Yes |
| mean_cv_suppression_reason | STRING | Yes |
| publication_status | STRING | No |
| source_release | STRING | No |
| source_file | STRING | No |
| source_estimates_workbook | STRING | No |
| source_cv_workbook | STRING | No |
| ingested_at | TIMESTAMP | No |

Additional percentile and indicative job-count measures will remain available in Bronze and may be modelled separately.

### Proposed analytical key

- reporting_year
- geography_code
- employment_category
- source_release

The preferred analytical version for each geographical observation will be determined using the edition selection policy.

### Employment category

The initial analytical population is:

full_time

The selected worksheet includes full-time employee jobs across both sexes.

Other employment categories remain available in the original source archives.

### Publication status

| Value | Meaning |
|---|---|
| provisional | Initial published annual estimate |
| revised | Subsequently revised annual estimate |

Publication status must not be inferred from reporting year alone.

### Geographical identifier origin

| Value | Meaning |
|---|---|
| source | Valid geographical identifier supplied by the publisher |
| reference_lookup | Missing identifier recovered through an approved reference mapping |
| unresolved | No valid identifier has been established |

Unresolved geographical observations must not enter the keyed analytical fact table.

They should remain available in Bronze or an appropriate data quality exception output.

### Geographical identifier normalisation

Published ASHE geographical codes may contain leading apostrophes or surrounding whitespace.

Normalisation includes:

- Preserve the original source identifier.
- Convert identifiers to string representation.
- Remove surrounding whitespace.
- Remove leading apostrophes.
- Validate identifiers against the expected GSS code pattern.
- Recover missing identifiers using controlled reference mappings.
- Record the origin of the resulting identifier.
- Validate identifiers against authoritative geographical reference data when available.

Existing non-null source identifiers must not be overwritten by name-based mappings.

Malformed non-null identifiers must be identified as data quality exceptions rather than silently accepted.

### Historical missing geographical identifiers

The 2015 ASHE edition contains national and regional economic observations without published geographical codes.

The original validation process excluded these observations because it required a valid GSS identifier.

Subsequent investigation established that both earnings estimates and their corresponding statistical quality records were present.

Missing identifiers are recovered using:

config/ashe_geography_aliases.json

The shared normalisation utility is located at:

src/utils/geography.py

The following mappings are permitted for missing ASHE geographical identifiers:

| Normalised source description | GSS code |
|---|---|
| united kingdom | K02000001 |
| great britain | K03000001 |
| england and wales | K04000001 |
| england | E92000001 |
| north east | E12000001 |
| north west | E12000002 |
| yorkshire and the humber | E12000003 |
| east midlands | E12000004 |
| west midlands | E12000005 |
| east | E12000006 |
| east of england | E12000006 |
| london | E12000007 |
| south east | E12000008 |
| south west | E12000009 |
| wales | W92000004 |
| wales / cymru | W92000004 |
| scotland | S92000003 |
| northern ireland | N92000002 |

Alias matching is deterministic and configuration-driven.

Name normalisation includes case conversion, whitespace trimming and repeated-whitespace standardisation.

Fuzzy matching must not automatically assign geographical identifiers.

The Not Classified observation must remain excluded from geographical analysis but preserved in raw storage.

Spreadsheet footnotes and statistical legends are not economic observations.

### Statistical suppression conventions

| Source value | Meaning | Numeric treatment | Proposed reason |
|---|---|---|---|
| x | Unreliable estimate | NULL | unreliable_estimate |
| .. | Disclosure risk | NULL | disclosure_risk |
| : | Not applicable | NULL | not_applicable |
| . | Unavailable | NULL | unavailable |
| - | Nil or negligible | Metric-specific | nil_or_negligible |
| Blank | Missing or unspecified | NULL | missing |

Original suppression symbols must remain available in Bronze.

Suppressed values must not automatically be converted to zero.

The interpretation of nil or negligible observations must be determined according to the relevant metric.

### Statistical quality measures

The coefficient of variation is the ratio of the standard error of an estimate to the estimate itself, expressed as a percentage.

Lower CV values generally indicate greater relative statistical precision.

| CV threshold | Quality classification |
|---|---|
| 0%–5% | precise |
| Greater than 5%, up to 10% | reasonably_precise |
| Greater than 10%, up to 20% | acceptable |
| Greater than 20% | unreliable |
| Unavailable or suppressed | unknown or source-specific suppression classification |

Where the source explicitly identifies a value as unreliable, that classification must be preserved even when a numeric CV is unavailable.

Quality classification must be evaluated independently for each statistical measure.

Median earnings quality must not be assumed equivalent to mean earnings quality.

Statistical quality classifications do not establish that year-on-year changes are statistically significant.

### Historical validation results before identifier recovery

| Year | Geographical records | Numeric median estimates | Missing or suppressed estimates |
|---|---|---|---|
| 2015 | 415 | 392 | 23 |
| 2016 | 431 | 418 | 13 |
| 2017 | 431 | 414 | 17 |
| 2018 | 421 | 409 | 12 |
| 2019 | 417 | 401 | 16 |
| 2020 | 411 | 401 | 10 |
| 2021 | 411 | 404 | 7 |
| 2022 | 395 | 369 | 26 |
| 2023 | 395 | 369 | 26 |
| 2024 | 395 | 393 | 2 |
| 2025 | 395 | 393 | 2 |
| 2026 | 395 | 391 | 4 |
| Total | 4912 | 4754 | 158 |

All twelve annual editions passed:

- Workbook discovery.
- Header validation.
- Geographical key uniqueness validation.
- One-to-one estimate and CV join validation.

No unmatched geographical keys were identified.

### Historical validation following identifier recovery

Initial controlled identifier recovery successfully increased the 2015 geographical record count from 415 to 430.

All 430 earnings observations successfully matched their corresponding statistical quality records.

The remaining unresolved national observation was identified as Wales / Cymru.

The corresponding geographical alias has been specified.

| Metric | Confirmed before final recovery | Expected after final recovery |
|---|---|---|
| 2015 geographical observations | 430 | 431 |
| Historical geography-year observations | 4927 | 4928 |
| Distinct geographical codes | 449 before recovery | 449 |
| Codes present in every annual edition | 362 before recovery | 378 |

Expected values remain subject to final historical regression validation.

Final numeric median completeness must be recalculated programmatically after identifier recovery.

### Excel parsing compatibility

Historical editions from 2015–2022 use the legacy XLS format.

Editions from 2023–2026 use the modern XLSX format.

The original parser used:

- xlrd for XLS.
- openpyxl for XLSX.

Pandas generated deprecation warnings concerning the xlrd engine.

A compatibility audit compared the original parsing engines against python-calamine.

| Audit metric | Result |
|---|---|
| Annual editions compared | 12 |
| Estimate workbooks compared | 12 |
| CV workbooks compared | 12 |
| Total workbook comparisons | 24 |
| Failed comparisons | 0 |
| Compared analytical columns | 17 |
| Comparison method | Exact analytical value comparison |

Calamine has been selected as the replacement parsing engine.

Final dependency removal remains subject to regression validation.

Openpyxl will remain available for other Excel-related project functionality.

### Historical geographical coverage

The initial historical audit identified:

- 4912 coded geography-year observations.
- 449 distinct geographical identifiers.
- 362 identifiers appearing in all twelve editions before missing-code recovery.

Geographical coverage changes result from several distinct mechanisms:

- Missing geographical identifiers.
- Changes to published geographical coverage.
- Source naming and formatting differences.
- Administrative mergers and restructuring.
- Geographical boundary changes.
- Replacement geographical identifiers.

Examples identified in historical ASHE publications include:

| Change | Example |
|---|---|
| Missing identifier | Wales / Cymru in 2015 |
| Source formatting | Hartlepool versus Hartlepool UA |
| Name change | Shepway to Folkestone and Hythe |
| Administrative restructuring | Dorset and Buckinghamshire |
| Administrative restructuring | North and West Northamptonshire |
| Administrative restructuring | Cumberland and Westmorland and Furness |
| Boundary-related code replacement | Barnsley and Sheffield |

Changes in source names must not automatically create new geographical entities.

Changes in geographical codes must not automatically be treated as simple renamings.

Authoritative geographical reference data is required to establish official geographical relationships and validity dates.

### Geographical boundary vintage

ASHE revised publications may use geographical boundaries introduced after the economic reference period.

For example, the 2022 revised publication contains authorities associated with the 2023 local government reorganisation.

The platform must distinguish:

- Economic reference year.
- Statistical publication version.
- Geographical boundary vintage.
- Official geographical validity dates.

Geographical validity must not be inferred solely from the economic reference year.

Where the precise boundary vintage is unavailable, the field must remain unresolved rather than contain an invented date.

### Data quality rules

- Remove spreadsheet headers, legends and footnotes from analytical records.
- Preserve original source archives.
- Support XLS and XLSX workbook formats.
- Validate the expected worksheet name and column headers.
- Standardise geographical codes before joining datasets.
- Preserve source geographical identifiers and descriptions.
- Recover missing identifiers only through approved reference mappings.
- Do not overwrite existing valid geographical identifiers.
- Identify unresolved or malformed identifiers.
- Retain unclassified observations in raw storage.
- Validate the uniqueness of geographical identifiers within each selected worksheet.
- Validate one-to-one joins between estimates and CV records.
- Validate geographical name consistency after appropriate normalisation.
- Preserve suppression and disclosure indicators.
- Do not convert suppressed earnings estimates to zero.
- Apply official ONS statistical quality thresholds.
- Validate that published numeric earnings values are non-negative.
- Validate that numeric coefficients of variation are non-negative.
- Retain publication status and reference year.
- Retain historical geographical definitions.
- Do not assume a constant geographical record count across editions.
- Identify changes in geographical coverage.
- Validate historical publication completeness.
- Distinguish revised observations from duplicate ingestion.

### Methodological limitations

Annual earnings relate to the tax year ending on 5 April of the reference year.

Estimates cover qualifying employee jobs on adult pay rates where employees have been in the same job for more than a year.

ASHE excludes self-employment and may include individuals with multiple jobs more than once.

ASHE is a survey-based statistical source rather than a complete enumeration of earnings.

Indicative job counts must not be treated as precise population counts.

Median earnings cannot be summed across geographical areas or used to reconstruct regional medians.

The arithmetic mean of published geographical median earnings must not be interpreted as national average earnings.

Nominal earnings growth must not be interpreted as real earnings growth without adjustment for inflation.

Survey uncertainty must be considered when interpreting geographical comparisons and changes over time.

Geographical restructuring can introduce discontinuities in historical series.

Published estimates must not be automatically transferred between predecessor and successor authorities.

Residence-based earnings must not be confused with workplace-based earnings.

Full-time individual employee earnings must not be interpreted as household income or take-home pay.

---

## 4. Shared Geographical Reference Model

The final reference discovery findings and updated dimension specification in Section 9 supersede any conflicting preliminary proposals in this section.

### Status

Proposed during historical source discovery.

Authoritative geographical reference acquisition and physical model implementation remain outstanding.

### Proposed reference sources

- ONS Code History Database.
- ONS geographical names and codes products.
- ONS geographical lookup products.
- Official administrative boundary change records.

### Purpose

The shared geographical model will provide consistent identifiers and classifications across:

- House prices.
- Earnings.
- Rental prices.
- Housing affordability statistics.
- Additional geographical economic indicators.

### Initial geographical scope

The initial local authority analytical scope is England and Wales.

Candidate geographical code prefixes include:

| Prefix | Geography type |
|---|---|
| E06 | English unitary authority |
| E07 | English non-metropolitan district |
| E08 | English metropolitan district |
| E09 | London borough or City of London |
| W06 | Welsh principal area |

Prefix-based classification is provisional until validated against authoritative reference data.

National and regional observations may additionally be retained for benchmarking.

Overlapping geographical levels must not be aggregated indiscriminately.

### Proposed geography dimension

Table name:

dim_geography

Proposed grain:

One geographical entity version per internal geographical identifier and applicable validity interval.

| Column | Data type | Nullable | Description |
|---|---|---|---|
| geography_sk | BIGINT | No | Surrogate geographical dimension key |
| geography_id | STRING | No | Stable internal geographical identifier |
| geography_code | STRING | Yes | Official GSS geographical identifier where available |
| geography_name | STRING | No | Authoritative geographical name |
| geography_type | STRING | No | Official geographical classification |
| country_code | STRING | Yes | Associated country identifier |
| parent_geography_code | STRING | Yes | Parent identifier within a defined hierarchy |
| geography_vintage | STRING | Yes | Applicable geographical boundary version |
| valid_from | DATE | Yes | Official geographical validity start |
| valid_to | DATE | Yes | Official geographical validity end |
| is_current | BOOLEAN | No | Whether the geographical version is currently active |
| reference_source | STRING | No | Authoritative reference dataset |
| source_release | STRING | No | Reference publication identifier |
| ingested_at | TIMESTAMP | No | UTC ingestion timestamp |

### Slowly changing dimension strategy

A Type 2 slowly changing dimension is proposed for meaningful historical changes to geographical attributes.

Trivial source formatting differences must not automatically generate new dimension versions.

Official geographical validity intervals must be established using authoritative reference data.

Historical fact records must retain their published geographical definitions.

Fact-to-dimension joins must consider geographical vintage where necessary rather than relying exclusively on the economic observation date.

### Proposed geographical change bridge

Table name:

bridge_geography_change

Proposed grain:

One documented predecessor-successor geographical relationship per effective change.

| Column | Data type | Nullable | Description |
|---|---|---|---|
| geography_change_sk | BIGINT | No | Surrogate relationship key |
| predecessor_code | STRING | No | Previous geographical identifier |
| successor_code | STRING | No | Replacement geographical identifier |
| effective_date | DATE | No | Official effective change date |
| change_type | STRING | No | Administrative change classification |
| mapping_source | STRING | No | Authoritative mapping reference |
| comparability_flag | STRING | No | Whether direct historical comparisons are supported |
| mapping_weight | DECIMAL(14,10) | Yes | Authoritative allocation weight, where applicable |
| weight_basis | STRING | Yes | Basis of allocation weight |
| ingested_at | TIMESTAMP | No | UTC ingestion timestamp |

### Candidate change classifications

| Value | Meaning |
|---|---|
| rename | Official geographical name change |
| code_replacement | Identifier replaced |
| merger | Multiple predecessor areas consolidated |
| split | One predecessor divided into multiple areas |
| boundary_change | Geographical extent modified |
| restructuring | More complex administrative reorganisation |

Source formatting differences are not official administrative change classifications.

### Candidate comparability classifications

| Value | Meaning |
|---|---|
| directly_comparable | Authoritative evidence supports direct comparison |
| not_directly_comparable | Geographical definitions differ materially |
| harmonised_series_available | Comparable historical data is available from an approved source |
| unknown | Comparability has not been established |

### Geographical modelling rules

- Preserve historical geographical identifiers.
- Preserve source geographical descriptions.
- Use authoritative names in the shared dimension.
- Maintain explicit geographical hierarchy classifications.
- Preserve official validity dates.
- Distinguish observation dates from geographical validity dates.
- Do not assume equal geographical names imply equal boundaries.
- Do not assume replacement identifiers imply equivalent geography.
- Do not infer administrative mergers solely from disappearing source records.
- Do not fabricate geographical allocation weights.
- Do not apply population or area weights to non-additive statistics without an appropriate statistical methodology.
- Do not reconstruct merged-area median earnings by averaging predecessor medians.
- Flag historical discontinuities where comparable observations are unavailable.

### Analytical modes

#### As-published analysis

Preserve observations using the geographical definitions supplied by their respective publications.

This is the default analytical mode for the initial platform.

#### Comparable historical analysis

Use explicitly harmonised historical series where available.

Where no appropriate harmonised series exists, identify geographical discontinuities and restrict unsupported comparisons.

---

## 5. Proposed Cross-Source Analytical Measures

### Status

Proposed business measures.

Physical implementation will occur in the Silver and Gold modelling stages.

### House price-to-earnings proxy

Definition:

Published average property price divided by published median gross annual full-time earnings.

Unit:

Ratio.

Methodological restrictions:

- This is an illustrative affordability proxy.
- It is not the official ONS median house price-to-earnings ratio.
- HPI average prices and median transaction prices are different measures.
- Geographical definitions must be compatible.
- Reporting period alignment must be explicitly defined.

### Annualised rent-to-earnings ratio

Definition:

Monthly published rental price multiplied by twelve, divided by median gross annual full-time earnings, multiplied by one hundred.

Unit:

Percentage.

Methodological restrictions:

- Represents rent relative to gross individual employee earnings.
- Does not represent household disposable income.
- Does not account for taxation, benefits or other housing expenditure.
- Rental and earnings observations must use compatible geographical definitions.
- Rental observation periods and earnings reference periods must be explicitly aligned.

Rental dataset profiling is complete. Physical implementation remains outstanding.

### Nominal annual earnings growth

Definition:

Current-year median annual earnings divided by previous-year median annual earnings, minus one, multiplied by one hundred.

Unit:

Percentage.

Methodological restrictions:

- Not adjusted for inflation.
- Geographical definitions must be comparable.
- Publication revisions may influence calculated growth.
- Calculated growth may differ from the publisher's reported annual change.
- Sampling uncertainty must be considered.

### Published annual earnings growth

Definition:

Annual percentage change supplied directly by ONS ASHE.

Unit:

Percentage.

Published growth will remain distinguishable from independently calculated growth.

### Monthly house price growth

Definition:

Current-month average house price divided by previous-month average house price, minus one, multiplied by one hundred.

Unit:

Percentage.

Publisher-supplied monthly growth and independently calculated growth must remain distinguishable.

### Annual house price growth

Definition:

Current-month average house price divided by the average house price twelve months previously, minus one, multiplied by one hundred.

Unit:

Percentage.

Comparisons must use compatible geographical definitions and publication versions.

### Mortgage affordability scenario

Definition:

Illustrative monthly mortgage repayment calculated using:

- Property price.
- Assumed deposit.
- Assumed mortgage interest rate.
- Assumed repayment term.

Methodological restrictions:

- Bank Rate is not a mortgage product interest rate.
- Mortgage interest rates must be separately specified.
- Results represent scenarios rather than individual mortgage offers.
- Fees, taxation and other costs must not be assumed included unless explicitly modelled.

---

## 6. Dataset Discovery Status

All six source discovery workstreams are complete.

| Source | Status |
|---|---|
| Bank of England Bank Rate | Validated |
| HM Land Registry UK HPI | Validated |
| ONS ASHE | Validated |
| ONS PIPR | Validated |
| ONS geographical reference data | Validated |
| ONS housing affordability | Validated |

Separate HPSSA acquisition is not required for the initial
analytical scope because the affordability workbook contains
the relevant median and lower-quartile transaction prices.

Detailed profiling results are recorded in the corresponding
source-specific sections.

---

## 7. Outstanding Engineering Implementation

Source discovery and exploratory validation are complete.

The following remain subject to implementation and testing:

- Shared production ingestion framework.
- Consistent acquisition manifests and revision management.
- Detection of silent upstream file replacements.
- Recovery from interrupted acquisitions.
- Automated ingestion unit and integration tests.
- Clean-environment dependency reproducibility testing.
- Databricks Bronze and Silver Delta tables.
- Statistical geographical vintage selection.
- Dimensional modelling and dbt tests.
- Pipeline orchestration and monitoring.
- AI agent development and evaluation.
- Application deployment and CI/CD.

Exploratory validation does not constitute production
pipeline certification.

---

## 8. ONS — Price Index of Private Rents

### Dataset metadata

| Attribute | Value |
|---|---|
| Publisher | Office for National Statistics |
| Dataset | Price Index of Private Rents |
| Statistical status | Official statistics in development |
| Source format | XLSX |
| Analytical worksheet | Table 1 |
| Excel parsing engine | Calamine |
| Refresh frequency | Monthly |
| Release inspected | 18 November 2026 |
| Earliest observation | January 2015 |
| Latest observation | October 2026 |
| Distinct reporting months | 142 |
| Source records | 50,694 |
| Source columns | 40 |
| Workbook size | 18 MB |
| In-memory size | 61.32 MB |
| Geographical entities | 357 |
| Distinct GSS-format codes | 349 |
| Non-GSS geographical entities | 8 |
| Rental categories | 9 |
| Index base period | January 2023 |
| Seasonal adjustment | None |
| Acquisition method | Automated release discovery |
| Validation status | Passed |

### Core source schema

| Source column | Description |
|---|---|
| Time period | Reporting month |
| Area code | Published geographical identifier |
| Area name | Published geographical description |
| Region or country name | Published parent geographical description |
| Index | Rental price index |
| Monthly change | Monthly rental inflation percentage |
| Annual change | Annual rental inflation percentage |
| Rental price | Published monthly rental price in GBP |

The remaining 32 columns contain category-specific versions of
the four rental measures.

### Rental category mapping

| Category basis | Category value | Source suffix |
|---|---|---|
| overall | all_properties | None |
| bedroom_count | one_bed | one bed |
| bedroom_count | two_bed | two bed |
| bedroom_count | three_bed | three bed |
| bedroom_count | four_or_more_bed | four or more bed |
| property_type | detached | detached |
| property_type | semi_detached | semidetached |
| property_type | terraced | terraced |
| property_type | flat_maisonette | flat maisonette |

Each category contains four measures:

- Rental price index.
- Monthly percentage change.
- Annual percentage change.
- Monthly rental price.

Bedroom count and property type represent alternative
statistical breakdowns rather than jointly observed attributes.

Category values must not be aggregated to reconstruct
overall rental prices.

### Geographical coverage

| Geography type | Entities |
|---|---|
| English local authorities | 294 |
| Welsh local authorities | 22 |
| Scottish rental market areas | 18 |
| Northern Irish rental market areas | 8 |
| English regions | 9 |
| Countries | 4 |
| United Kingdom and Great Britain | 2 |
| Total | 357 |

Geographical classifications remain subject to authoritative
reference validation.

### Geographical identifier handling

Eight Northern Irish Broad Rental Market Areas are published
with the shared geographical code [z].

This produced 994 apparent duplicate geography-month keys.

Investigation established that these were distinct geographical
entities rather than duplicate economic observations.

Internal identifiers are assigned through:

config/pipr_geography_aliases.json

Normalisation is implemented in:

src/utils/geography.py

### Internal geographical identifier mapping

| Source geographical name | Internal identifier |
|---|---|
| Belfast BRMA | PIPR:NI_BRMA:01 |
| Lough Neagh Lower BRMA | PIPR:NI_BRMA:02 |
| Lough Neagh Upper BRMA | PIPR:NI_BRMA:03 |
| North Northern Ireland BRMA | PIPR:NI_BRMA:04 |
| North West Northern Ireland BRMA | PIPR:NI_BRMA:05 |
| South East Northern Ireland BRMA | PIPR:NI_BRMA:06 |
| South Northern Ireland BRMA | PIPR:NI_BRMA:07 |
| South West Northern Ireland BRMA | PIPR:NI_BRMA:08 |

These are project-defined identifiers and must not be
represented as official geographical codes.

GSS-format identifiers use the internal namespace GSS:.

For example:

GSS:E08000006

The original published identifier must remain unchanged in
source_geography_code.

Official geographical codes remain null for internally
identified non-GSS entities.

### Missingness conventions

| Source value | Meaning | Silver treatment |
|---|---|---|
| [x] | Unavailable | NULL with missingness reason |
| [z] | Not applicable | NULL with missingness reason |
| Blank | Missing or unspecified | NULL with missingness reason |

The original source markers must be preserved in Bronze.

The meaning of [x] in PIPR differs from its meaning in ASHE.

Missingness interpretation must therefore be source-specific.

### Observed statistical completeness

| Measure | Numeric | Unavailable | Total |
|---|---|---|---|
| Rental price | 50676 | 18 | 50694 |
| Rental price index | 50676 | 18 | 50694 |
| Monthly change | 50319 | 375 | 50694 |
| Annual change | 46392 | 4302 | 50694 |

Identical completeness counts were observed across all nine
rental categories.

The eighteen unavailable core rental observations relate to
Northern Ireland and its eight Broad Rental Market Areas for
September and October 2026.

This is consistent with the published Northern Irish
reporting lag.

Monthly growth is unavailable for the first reporting month.

Annual growth is unavailable throughout the initial reporting
year because prior-year comparison observations are absent.

### Proposed Silver schema

Table name:

silver_rental_prices

Proposed grain:

Geographical entity × reporting month × rental category
× publication release.

| Column | Data type | Nullable |
|---|---|---|
| geography_id | STRING | No |
| geography_code | STRING | Yes |
| geography_name | STRING | No |
| source_geography_code | STRING | No |
| source_geography_name | STRING | No |
| source_parent_geography_name | STRING | Yes |
| geography_code_origin | STRING | No |
| geography_vintage | STRING | Yes |
| period_month | DATE | No |
| category_basis | STRING | No |
| category_value | STRING | No |
| monthly_rent_gbp | DECIMAL(14,2) | Yes |
| rental_price_index | DECIMAL(14,6) | Yes |
| monthly_change_pct | DECIMAL(14,6) | Yes |
| annual_change_pct | DECIMAL(14,6) | Yes |
| index_base_month | DATE | No |
| rent_missing_reason | STRING | Yes |
| index_missing_reason | STRING | Yes |
| monthly_change_missing_reason | STRING | Yes |
| annual_change_missing_reason | STRING | Yes |
| source_release | DATE | No |
| source_file | STRING | No |
| ingested_at | TIMESTAMP | No |

### Proposed composite key

- geography_id
- period_month
- category_basis
- category_value
- source_release

### Proposed transformation

The source contains wide metric families.

Silver will normalise these into category-level observations.

Expected row count before analytical filtering:

50,694 source rows multiplied by 9 categories = 456,246 rows.

The expected normalised row count remains subject to
transformation implementation and reconciliation.

### Final source validation

| Validation | Result |
|---|---|
| Source records | 50694 |
| Distinct geographical entities | 357 |
| Distinct GSS-format codes | 349 |
| Records using source identifiers | 49558 |
| Records using internal mappings | 1136 |
| Unresolved geographical identifiers | 0 |
| Duplicate internal geographical-month keys | 0 |
| Invalid reporting dates | 0 |
| Non-month-start reporting dates | 0 |
| Internal missing months | 0 |
| Unknown core measure markers | 0 |
| Non-positive core rental prices | 0 |
| Non-positive core indices | 0 |
| Incorrect numeric index base values | 0 |
| Final source validation | Passed |

### Data quality rules

- Preserve all original source observations.
- Validate source schema and expected metric families.
- Distinguish official and internal geographical identifiers.
- Reject unresolved geographical identities.
- Validate uniqueness of internal geography-month keys.
- Use month-start reporting dates.
- Validate monthly series continuity.
- Preserve unavailable and inapplicable measure markers.
- Validate positive numeric rental prices and indices.
- Allow negative monthly and annual percentage changes.
- Validate January 2023 numeric index values against 100.
- Preserve six decimal places for index and growth measures.
- Reconcile wide-to-long transformation row counts.
- Validate category-level analytical key uniqueness.
- Distinguish publication revisions from duplicate ingestion.
- Do not aggregate overlapping rental categories.

Full category-level transformation validation will be
implemented during the Silver development stage.

### Methodological limitations

PIPR covers both new and existing private rental tenancies.

Published rental prices must not be interpreted exclusively
as advertised asking rents or new tenancy rents.

The published series is not seasonally adjusted.

Rental prices are rounded to the nearest pound.

Indices and percentage changes are published to six decimal
places.

Northern Irish reporting delays affect the availability of
recent observations.

The publisher uses estimated Northern Irish index values
when constructing the latest UK statistics.

Historical observations may use geographical definitions
introduced after the economic reporting period.

Scottish historical rental data have collection limitations
that must be considered when making cross-country comparisons.

Rental market areas must not automatically be treated as
equivalent to administrative local authorities.

The pre-2015 linked historical rental index series uses a
different methodology and is outside the initial project scope.

Rent-to-earnings ratios must use compatible geographical
definitions and explicitly aligned reporting periods.

---

## 9. ONS geographical reference data

### Reference products

| Attribute | Value |
|---|---|
| Publisher | Office for National Statistics |
| Primary products | Code History Database and Register of Geographic Codes |
| Release edition | June 2026 |
| Acquisition | ArcGIS REST API |
| Source format | ZIP containing CSV and supplementary files |
| Combined compressed size | 54.76 MiB |
| Acquisition metadata | JSON manifests |
| Integrity validation | Archive CRC, file size and SHA-256 |
| Idempotency validation | Passed |

### Reference table inventory

| Table | Source records | Relevant profiled records |
|---|---|---|
| Register of Geographic Codes | 206 | 18 |
| Equivalents | 251893 | 882 |
| ChangeHistory | 602619 | 546 |
| Changes | 640599 | 626 |
| Total | 1495317 | 2072 |

Relevant record counts refer to the preliminary geographical
classification filter, not the complete reference datasets.

### Character encoding

Equivalents and RGC CSV files support strict UTF-8 decoding.

ChangeHistory and Changes contain mixed encoding violations.

A controlled UTF-8 decoding handler repairs standalone 0xA0
bytes as Unicode non-breaking spaces.

Three repairs were recorded in each affected CSV.

Original source archives remain unchanged.

Unexpected encoding violations raise exceptions.

### Reference table responsibilities

| Source table | Responsibility |
|---|---|
| ChangeHistory | Geographical identity, validity and parent relationships |
| Equivalents | Alternative geographical identifiers |
| Changes | Historical administrative relationships |
| RGC | Official geographical entity classifications |

### Proposed geographical dimension

Table: dim_geography

Grain: One record per internal geographical identity and
applicable geographical version.

| Column | Data type | Nullable |
|---|---|---|
| geography_sk | BIGINT | No |
| geography_id | STRING | No |
| geography_code | STRING | Yes |
| geography_name | STRING | No |
| geography_name_welsh | STRING | Yes |
| entity_code | STRING | Yes |
| geography_type | STRING | No |
| geography_theme | STRING | Yes |
| geography_coverage | STRING | Yes |
| parent_geography_code | STRING | Yes |
| valid_from | DATE | Yes |
| valid_to | DATE | Yes |
| is_current | BOOLEAN | No |
| identifier_origin | STRING | No |
| statutory_instrument_id | STRING | Yes |
| reference_release_month | DATE | No |
| ingested_at | TIMESTAMP | No |

Internally identified statistical areas may lack official
administrative validity dates and entity classifications.

Do not manufacture administrative validity dates for these
entities.

### Proposed geographical relationship bridge

Table: bridge_geography_changes

| Column | Data type |
|---|---|
| predecessor_geography_code | STRING |
| successor_geography_code | STRING |
| effective_date | DATE |
| statutory_instrument_id | STRING |
| statutory_instrument_title | STRING |
| relationship_type | STRING |
| statistical_comparability_status | STRING |
| reference_release_month | DATE |

Historical relationships can be many-to-one or one-to-many.

A relationship does not independently establish equivalent
geographical coverage.

Incomplete source relationships must be retained for
investigation rather than assigned artificial endpoints.

### Cross-source referential integrity

| Source | Distinct GSS codes | Matched codes |
|---|---|---|
| HPI | 405 | 405 |
| ASHE | 449 | 449 |
| PIPR | 349 | 349 |
| Combined distinct identifiers | 478 | 478 |

All official identifiers were matched against ChangeHistory.

All associated entity code prefixes were recognised by RGC.

Eight Northern Irish BRMAs remain represented using
project-defined internal identifiers.

### Geographical naming

| Source | Unmatched published name variants |
|---|---|
| HPI | 16 |
| ASHE | 105 |
| PIPR | 2 |

Preserve published geographical names separately from
canonical reference names.

Join using authoritative identifiers rather than names.

Retain historical name changes as geographical versions.

### Temporal validation

| Validation | Result |
|---|---|
| Duplicate candidate reference version keys | 0 |
| Invalid reference validity intervals | 0 |
| Overlapping reference validity intervals | 0 |
| HPI keys matching multiple versions | 0 |
| PIPR keys matching multiple versions | 0 |
| HPI keys preceding administrative validity | 1059 |
| PIPR keys preceding administrative validity | 1059 |
| Affected geographical identifiers | 13 |

These checks apply to the 488 reference records matching
the 478 official geographical identifiers in the economic
sources.

### Temporal modelling policy

Distinguish:

- Economic observation date.
- Statistical publication release.
- Statistical geographical vintage.
- Administrative operational and termination dates.
- Reference dataset release.

Do not reject retrospectively published economic
observations solely because they precede the administrative
introduction of a geographical identifier.

Administrative dates must not be substituted for unknown
statistical geographical vintages.

Use as-published geographical analysis as the default.

Harmonised analysis requires independently established
statistical comparability.

### Annual cross-source geographical coverage

| Year | ASHE | HPI | PIPR | Shared |
|---|---|---|---|---|
| 2015 | 348 | 317 | 316 | 303 |
| 2016 | 348 | 317 | 316 | 303 |
| 2017 | 348 | 317 | 316 | 303 |
| 2018 | 339 | 317 | 316 | 307 |
| 2019 | 336 | 317 | 316 | 308 |
| 2020 | 331 | 317 | 316 | 310 |
| 2021 | 331 | 317 | 316 | 310 |
| 2022 | 318 | 317 | 316 | 314 |
| 2023 | 318 | 317 | 316 | 314 |
| 2024 | 318 | 317 | 316 | 316 |
| 2025 | 318 | 317 | 316 | 316 |
| 2026 | 318 | 317 | 316 | 316 |

Counts represent England and Wales local authority
identifiers present within each annual reporting period.

Identifier overlap does not establish complete numeric
measure coverage or identical statistical boundaries.

The 2026 monthly datasets contain partial-year observations.

### Validation scripts

- scripts/profile_geography.py
- scripts/validate_geography.py
- scripts/audit_geography_temporal.py

### Outstanding implementation

Physical reference tables, surrogate keys, geographical
version selection, hierarchy validation and statistical
comparability rules will be implemented during the Silver
and Gold development stages.

Geographical reference discovery and profiling are complete.

---

## 10. ONS Housing Affordability

### Dataset metadata

| Attribute | Value |
|---|---|
| Publisher | Office for National Statistics |
| Dataset | House price to residence-based earnings ratio |
| Publication release | 26 March 2026 |
| Frequency | Annual |
| Source format | XLSX |
| Historical coverage | 2002–2025 |
| Initial analytical scope | 2015 onwards |
| Geographical coverage | England and Wales |
| Workbook size | 438156 bytes |
| Statistical worksheets | 18 |
| Documentation worksheets | 3 |
| Licence | Open Government Licence |

### Worksheet mapping

| Geography | Basis | Price | Earnings | Ratio |
|---|---|---|---|---|
| Country/region | Median | 1a | 1b | 1c |
| Country/region | Lower quartile | 2a | 2b | 2c |
| County | Median | 3a | 3b | 3c |
| County | Lower quartile | 4a | 4b | 4c |
| Local authority | Median | 5a | 5b | 5c |
| Local authority | Lower quartile | 6a | 6b | 6c |

Group 6 worksheet titles incorrectly describe county-level
statistics. Column headers and geographical identifiers
establish that these are local authority observations.

### Statistical methodology

House prices originate from HPSSA transaction statistics.

The house price reporting period is the 12 months ending
September of the reporting year.

Earnings represent gross full-time individual earnings on
a residence basis, using ASHE annual earnings where available
and annualised weekly earnings otherwise.

The earnings reference month is April.

The affordability ratio is the corresponding house price
divided by annual earnings.

Published affordability earnings must remain separate
from standalone ASHE annual earnings.

### Proposed Silver fact

Table: silver_housing_affordability

Grain: geography, reporting year, statistical basis and
publication release.

| Column | Data type |
|---|---|
| geography_id | STRING |
| geography_code | STRING |
| source_geography_name | STRING |
| source_parent_geography_code | STRING |
| geography_level | STRING |
| reporting_year | INT |
| statistical_basis | STRING |
| house_price_gbp | DECIMAL(14,2) |
| annual_earnings_gbp | DECIMAL(14,2) |
| published_affordability_ratio | DECIMAL(12,2) |
| house_price_period_end | DATE |
| earnings_reference_month | DATE |
| earnings_basis | STRING |
| earnings_estimation_method | STRING |
| house_price_missing_reason | STRING |
| earnings_missing_reason | STRING |
| ratio_missing_reason | STRING |
| source_release | DATE |
| source_file | STRING |
| source_price_sheet | STRING |
| source_earnings_sheet | STRING |
| source_ratio_sheet | STRING |
| source_earnings_cell | STRING |
| source_ratio_cell | STRING |
| ingested_at | TIMESTAMP |

### Statistical basis

Allowed values:

- median
- lower_quartile

These measures are non-additive.

### Earnings estimation method

Allowed values:

- annual_earnings
- annualised_weekly_earnings
- unavailable
- unknown

The March 2026 workbook identifies annualised weekly
earnings using bold font with RGB colour FFD3D3D3.

Extract formatting metadata using Openpyxl.

Do not depend solely on workbook-specific style IDs.

Preserve original worksheet and cell coordinates.

Validate formatting conventions for subsequent editions.

### Missingness

The marker [x] means unavailable data.

Preserve unavailable numeric observations as null with
the associated source missingness reason.

### Observed completeness

| Measure | Total | Numeric | Unavailable |
|---|---|---|---|
| House price | 16848 | 16848 | 0 |
| Earnings | 16848 | 16724 | 124 |
| Published ratio | 16848 | 16724 | 124 |

### Estimation method distribution

| Method | All years | 2015 onwards |
|---|---|---|
| Annual earnings | 16137 | 7378 |
| Annualised weekly earnings | 587 | 307 |
| Unavailable | 124 | 37 |
| Unknown | 0 | 0 |
| Total | 16848 | 7722 |

### Final validation

| Check | Result |
|---|---|
| Statistical worksheets processed | 18 |
| Distinct geographical identifiers | 351 |
| Matched reference identifiers | 351 |
| Duplicate candidate fact keys | 0 |
| Unmatched worksheet join keys | 0 |
| Comparable affordability ratios | 16724 |
| Reconciliation differences above 0.01 | 0 |
| Maximum absolute reconciliation difference | Approximately 0.005 |
| Estimation method alignment discrepancies | 0 |
| Unknown estimation methods | 0 |

### Five-year averages

Ratio worksheets contain supplementary five-year averages.

Preserve these in the raw workbook, but exclude them from
the annual Silver fact grain.

Publisher-specific averaging rules require confirmation
before attempting exact reconciliation.

### Methodological limitations

The official affordability ratio is not interchangeable
with an HPI-based house price-to-earnings proxy.

Annualised weekly earnings are not calculated on an
identical statistical basis to annual earnings.

These measures do not represent household disposable
income, mortgage eligibility or individual borrowing capacity.

Historical geographical comparability remains subject
to statistical boundary compatibility.

### Revision management

The source uses a mutable current-edition download URL.

Preserve the acquisition release date and SHA-256 checksum.

Silent upstream replacements are not currently detected
when the release date and URL remain unchanged.

### Validation scripts

- scripts/validate_affordability.py
- scripts/audit_affordability_styles.py
- scripts/validate_affordability_methods.py

Housing affordability discovery and exploratory
validation are complete.
