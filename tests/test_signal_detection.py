from datetime import datetime, timezone

from app.models import Observation, ProcessedMessage
from app.services.signal_detection import SignalDetectionService
from app.utils.hashing import hash_patient_id


def _message(control_id: str, facility: str, day: int, symptom: str) -> ProcessedMessage:
    return ProcessedMessage(
        message_control_id=control_id,
        message_type="ADT^A01",
        sending_application="SYNTHETIC_HOSPITAL",
        sending_facility=facility,
        receiving_application="PUBLIC_HEALTH_APP",
        receiving_facility="RECEIVER",
        message_datetime=datetime(2026, 5, day, 12, tzinfo=timezone.utc),
        hl7_version="2.5",
        patient_id_hash=hash_patient_id(control_id),
        patient_gender="Unknown",
        patient_birth_year=1980,
        encounter_class="Emergency",
        assigned_location="ER",
        processing_status="SUCCESS",
        processing_time_ms=1.0,
        raw_message="synthetic",
        observations=[Observation(observation_id="1", observation_type="SYMPTOM", observation_value=symptom)],
    )


def test_signal_detection_scores_symptom_facility_patterns(db_session) -> None:
    db_session.add_all(
        [
            _message("S1", "FACILITY_A", 1, "FEVER"),
            _message("S2", "FACILITY_A", 2, "FEVER"),
            _message("S3", "FACILITY_A", 3, "FEVER"),
            _message("S4", "FACILITY_A", 3, "FEVER"),
            _message("S5", "FACILITY_A", 3, "FEVER"),
            _message("S6", "FACILITY_B", 1, "COUGH"),
        ]
    )
    db_session.commit()

    signals = SignalDetectionService().detect(db_session)

    assert signals
    top_signal = signals[0]
    assert top_signal["facility"] == "FACILITY_A"
    assert top_signal["symptom"] == "FEVER"
    assert top_signal["risk_score"] > 0
    assert "z-score" in top_signal["explanation"]
