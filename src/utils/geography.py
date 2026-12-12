import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOOKUP_PATH = ROOT / "config" / "ashe_geography_aliases.json"


def normalise_ashe_geography(df):
    result = df.copy()

    with LOOKUP_PATH.open() as file:
        aliases = json.load(file)

    result["source_geography_code"] = result["geography_code"]

    codes = result["geography_code"].astype("string").str.strip().str.lstrip("'")

    names = (
        result["geography_name"]
        .astype("string")
        .str.strip()
        .str.replace(r"\s+", " ", regex=True)
        .str.lower()
    )

    missing = codes.isna() | codes.eq("").fillna(False)

    mapped = names.map(aliases).astype("string")

    recovered = missing & mapped.notna()

    result["geography_code"] = codes.mask(recovered, mapped)

    result["geography_code_origin"] = "source"

    result.loc[missing, "geography_code_origin"] = "unresolved"

    result.loc[recovered, "geography_code_origin"] = "reference_lookup"

    return result


def normalise_pipr_geography(df):
    result = df.copy()

    lookup_path = ROOT / "config" / "pipr_geography_aliases.json"

    with lookup_path.open() as file:
        aliases = json.load(file)

    result["source_geography_code"] = result["Area code"]
    result["source_geography_name"] = result["Area name"]

    codes = result["Area code"].astype("string").str.strip()

    valid = codes.str.fullmatch(r"[A-Z]\d{8}", na=False)

    result["geography_code"] = codes.where(valid)

    result["geography_id"] = "GSS:" + result["geography_code"]

    result["geography_code_origin"] = "unresolved"

    result.loc[valid, "geography_code_origin"] = "source"

    for country, mappings in aliases.items():
        for name, identifier in mappings.items():
            mask = (
                codes.eq("[z]").fillna(False)
                & result["Area name"].eq(name)
                & result["Region or country name"].eq(country)
            )

            result.loc[mask, "geography_id"] = identifier

            result.loc[mask, "geography_code_origin"] = "internal_mapping"

    return result
