from app.services.transformer import normalize_encounter_class, normalize_gender
from app.utils.hashing import hash_patient_id


def test_gender_normalization() -> None:
    assert normalize_gender("M") == "Male"
    assert normalize_gender("F") == "Female"
    assert normalize_gender("") == "Unknown"


def test_encounter_class_normalization() -> None:
    assert normalize_encounter_class("E") == "Emergency"
    assert normalize_encounter_class("I") == "Inpatient"
    assert normalize_encounter_class("O") == "Outpatient"
    assert normalize_encounter_class("") == "Unknown"


def test_patient_id_hashing() -> None:
    hashed = hash_patient_id("PAT12345")
    assert hashed != "PAT12345"
    assert len(hashed) == 64
    assert hash_patient_id("PAT12345") == hashed
