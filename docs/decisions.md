# Engineering Decision Register

## ADR-001: Medallion architecture

Status: Accepted.

Separate source-aligned records, validated data and
analytical models into Bronze, Silver and Gold layers.

## ADR-002: Python source acquisition

Status: Accepted.

Use publisher endpoints and dynamic release discovery
rather than manual downloads or permanently fixed URLs.

## ADR-003: Immutable source artifacts

Status: Accepted.

Preserve original downloaded files and publication
metadata. Perform cleaning downstream.

## ADR-004: Release-aware ingestion

Status: Accepted.

Distinguish observation periods, publication releases
and acquisition timestamps.

Extend source-specific manifests into a shared
framework during Stage 3.

## ADR-005: Excel parsing

Status: Accepted.

Use Calamine for compatible XLS and XLSX value extraction.

Use Openpyxl when Excel formatting encodes statistical
metadata.

Historical compatibility testing established equivalent
results for the audited ASHE workbook selections.

## ADR-006: Statistical missingness

Status: Accepted.

Preserve unavailable and suppressed observations as
null with appropriate source-specific metadata.

Never replace unavailable statistics with zero.

## ADR-007: Geographical authority

Status: Accepted.

Use ONS ChangeHistory and RGC for geographical
identity and classification.

Maintain controlled mappings for missing official
identifiers and separate internal identities where needed.

## ADR-008: Geographical versioning

Status: Accepted design; physical implementation pending.

Represent historical reference versions and
administrative relationships separately.

Do not equate administrative validity with statistical
geographical vintage.

## ADR-009: Statistical comparability

Status: Accepted.

Default to as-published geographical analysis.

Only harmonise historical geographies where compatible
statistical coverage is established.

Do not reconstruct medians by averaging predecessor
authority medians.

## ADR-010: Affordability definitions

Status: Accepted.

Maintain official ONS affordability measures separately
from HPI-derived affordability proxies.

Retain the published earnings estimation method.

## ADR-011: Dependency management

Status: Accepted.

Maintain direct dependency specifications and a resolved
dependency lock file.

Validate clean-environment reproducibility during
subsequent engineering stages.

## ADR-012: Repository security

Status: Accepted.

Exclude credentials, local environments and raw source
artifacts from the public repository.

Introduce automated secret scanning and additional
security checks during CI/CD implementation.

## ADR-013: AI analytical access

Status: Accepted design; implementation pending.

Use controlled analytical tools and documented metric
definitions.

Restrict database access and require traceable numerical
evidence rather than unsupported LLM-generated figures.

## Detailed decision history

The GitHub Wiki contains the full chronological
development history, including exploratory findings,
validation evidence and intermediate engineering decisions.
