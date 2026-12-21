"""Load a repeatable synthetic demo into the configured database on explicit request."""
from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import SessionLocal, init_db
from app.models import FailedMessage, ProcessedMessage
from app.services.processor import HL7Processor


def demo_messages():
    for day in range(30):
        stamp = (date(2026, 11, 20) + timedelta(days=day)).strftime("%Y%m%d")
        for site, facility in enumerate(("DEMO_NORTH", "DEMO_CENTRAL", "DEMO_WEST")):
            spike = (day, site) in {(17, 0), (26, 2)}
            count = 25 if spike else 4 + (day * 3 + site) % 5
            for i in range(count):
                control = f"DEMO-{stamp}-{site}-{i:02d}"
                event = ("ADT^A01", "ADT^A03", "ADT^A04")[i % 3]
                encounter = "E" if spike else ("I", "O", "E")[i % 3]
                symptom = "FEVER" if spike else ("COUGH", "HEADACHE", "FEVER")[i % 3]
                raw = (
                    f"MSH|^~\\&|DEMO|{facility}|PUBLIC_HEALTH|RECEIVER|{stamp}12{i:02d}||{event}|{control}|P|2.5\r"
                    f"PID|1||{control}||SYNTHETIC^PATIENT||19800101|U\r"
                    f"PV1|1|{encounter}|DEMO\rOBX|1|ST|SYMPTOM||{symptom}"
                )
                yield control, raw
    for i, missing in enumerate(("PV1", "PID", "PV1")):
        raw = f"MSH|^~\\&|DEMO|DEMO_WEST|PUBLIC_HEALTH|RECEIVER|202612191300||ADT^A01|DEMO-INVALID-{i}|P|2.5"
        yield None, raw + ("\rPID|1||DEMO" if missing == "PV1" else "\rPV1|1|O")


def seed(db: Session) -> int:
    existing = set(db.scalars(select(ProcessedMessage.message_control_id).where(
        ProcessedMessage.message_control_id.like("DEMO-%")
    )))
    failures = set(db.scalars(select(FailedMessage.raw_message).where(
        FailedMessage.raw_message.contains("|DEMO-INVALID-")
    )))
    processor = HL7Processor()
    added = 0
    for control, raw in demo_messages():
        if control in existing or raw in failures:
            continue
        result = processor.process(raw, db)
        if result.status != ("SUCCESS" if control else "FAILED"):
            raise RuntimeError(f"Unexpected demo result for {control}")
        added += 1
    return added


if __name__ == "__main__":
    init_db()
    with SessionLocal() as session:
        print(f"Added {seed(session)} synthetic messages")
