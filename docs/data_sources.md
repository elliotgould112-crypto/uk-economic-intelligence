# Data Source Catalogue

## Scope

The platform uses publicly available economic and
geographical datasets, with an initial analytical focus
on England and Wales local authorities from 2015 onwards.

Source acquisition preserves broader historical and
geographical coverage where available.

## Source inventory

| Source | Publisher | Frequency | Format |
|---|---|---|---|
| UK House Price Index | HM Land Registry | Monthly | CSV |
| Annual Survey of Hours and Earnings | ONS | Annual | ZIP / Excel |
| Price Index of Private Rents | ONS | Monthly | XLSX |
| Bank Rate | Bank of England | Monthly | CSV |
| Code History Database | ONS | Periodic | ZIP / CSV |
| Register of Geographic Codes | ONS | Periodic | ZIP / CSV |
| Housing affordability | ONS | Annual | XLSX |

## Source configuration

Machine-readable source configuration is maintained in
config/sources.json.

Geographical identifier mappings are maintained in:

- config/ashe_geography_aliases.json
- config/pipr_geography_aliases.json

## Validated source snapshot

Snapshot date: 12 December 2026.

| Source | Validated coverage |
|---|---|
| HPI | 152730 records, 405 geographical identifiers |
| ASHE | 12 annual editions, 2015–2026 |
| ASHE normalised estimates | 4928 geographical-year records |
| PIPR | 50694 records, 357 geographical identities |
| Bank Rate | 143 monthly observations |
| Geographical references | June 2026 CHD and RGC editions |
| Housing affordability | 16848 normalised fact rows, 2002–2025 |

These counts describe the validated discovery snapshot,
not permanent expectations for future source releases.

## Acquisition modules

| Module | Responsibility |
|---|---|
| src/ingestion/house_prices.py | HPI release discovery and acquisition |
| src/ingestion/earnings.py | ASHE edition selection and historical acquisition |
| src/ingestion/rental_prices.py | PIPR publication discovery and acquisition |
| src/ingestion/bank_of_england.py | Bank Rate time-series acquisition |
| src/ingestion/geography.py | Official geographical reference acquisition |
| src/ingestion/housing_affordability.py | Official affordability workbook acquisition |

## Source documentation

- [HM Land Registry UK HPI](https://www.gov.uk/government/collections/uk-house-price-index-reports)
- [ONS ASHE Table 8](https://www.ons.gov.uk/employmentandlabourmarket/peopleinwork/earningsandworkinghours/datasets/placeofresidencebylocalauthorityashetable8)
- [ONS PIPR](https://www.ons.gov.uk/economy/inflationandpriceindices/datasets/priceindexofprivaterentsukmonthlypricestatistics)
- [Bank of England database](https://www.bankofengland.co.uk/boeapps/database/)
- [ONS Code History Database](https://www.ons.gov.uk/methodology/geography/geographicalproducts/namescodesandlookups/codehistorydatabasechd)
- [ONS Open Geography Portal](https://geoportal.statistics.gov.uk/)
- [ONS housing affordability](https://www.ons.gov.uk/peoplepopulationandcommunity/housing/datasets/ratioofhousepricetoresidencebasedearningslowerquartileandmedian)

## Data retention

Downloaded source files and acquisition manifests are
stored locally under data/raw and excluded from Git.

Raw files must remain unmodified.

Publisher attribution and applicable data licensing
requirements must be retained in downstream products.

Detailed schemas, statistical definitions and quality
findings are maintained in data_dictionary.md.
