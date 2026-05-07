from datetime import datetime, timezone


HL7_FORMATS = ("%Y%m%d%H%M%S", "%Y%m%d%H%M", "%Y%m%d")


def parse_hl7_timestamp(value: str | None) -> datetime | None:
    if not value:
        return None
    clean_value = value.split(".")[0]
    for fmt in HL7_FORMATS:
        try:
            parsed = datetime.strptime(clean_value[: len(datetime.now().strftime(fmt))], fmt)
            return parsed.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
    return None


def birth_year(value: str | None) -> int | None:
    if not value or len(value) < 4 or not value[:4].isdigit():
        return None
    return int(value[:4])
