import codecs
from collections import Counter
from io import TextIOWrapper

REPAIR_COUNTS = Counter()


def repair_reference_utf8(error):
    if not isinstance(error, UnicodeDecodeError):
        raise error

    invalid = error.object[error.start : error.end]

    if invalid == b"\xa0":
        REPAIR_COUNTS["standalone_nbsp"] += 1
        return "\u00a0", error.end

    raise error


codecs.register_error(
    "ons_reference_utf8",
    repair_reference_utf8,
)


def open_reference_text(binary_stream):
    return TextIOWrapper(
        binary_stream,
        encoding="utf-8-sig",
        errors="ons_reference_utf8",
        newline="",
    )
