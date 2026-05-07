import pytest

from app.services.hl7_parser import HL7Parser
from app.services.validator import HL7ValidationError, HL7Validator
from tests.test_parser import VALID_MESSAGE


def test_missing_pid_validation_failure() -> None:
    raw = "\r".join(segment for segment in VALID_MESSAGE.split("\r") if not segment.startswith("PID"))
    parsed = HL7Parser().parse(raw)

    with pytest.raises(HL7ValidationError, match="Missing required PID segment"):
        HL7Validator().validate(parsed)


def test_missing_pv1_validation_failure() -> None:
    raw = "\r".join(segment for segment in VALID_MESSAGE.split("\r") if not segment.startswith("PV1"))
    parsed = HL7Parser().parse(raw)

    with pytest.raises(HL7ValidationError, match="Missing required PV1 segment"):
        HL7Validator().validate(parsed)
