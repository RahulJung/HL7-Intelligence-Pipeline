from app.models import FailedMessage, ProcessedMessage
from app.services.processor import HL7Processor
from tests.test_parser import VALID_MESSAGE


def test_successful_processing(db_session) -> None:
    response = HL7Processor().process(VALID_MESSAGE, db_session)

    assert response.status == "SUCCESS"
    assert response.message_id is not None
    stored = db_session.get(ProcessedMessage, response.message_id)
    assert stored is not None
    assert stored.patient_id_hash != "PAT12345"
    assert stored.processing_status == "SUCCESS"
    assert len(stored.observations) == 1


def test_failed_message_persistence(db_session) -> None:
    invalid = "\r".join(segment for segment in VALID_MESSAGE.split("\r") if not segment.startswith("PID"))
    response = HL7Processor().process(invalid, db_session)

    assert response.status == "FAILED"
    assert response.errorReason == "Missing required PID segment"
    failures = db_session.query(FailedMessage).all()
    assert len(failures) == 1
    assert failures[0].error_reason == "Missing required PID segment"


def test_public_processor_discards_raw_payloads(db_session):
    processor = HL7Processor(retain_raw=False)
    assert processor.process(VALID_MESSAGE, db_session).status == "SUCCESS"
    assert processor.process(VALID_MESSAGE, db_session).status == "FAILED"
    assert db_session.query(ProcessedMessage).one().raw_message == ""
    assert db_session.query(FailedMessage).one().raw_message == ""
