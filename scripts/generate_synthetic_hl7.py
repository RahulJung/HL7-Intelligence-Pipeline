from __future__ import annotations

import random
from datetime import datetime, timedelta
from pathlib import Path


FACILITIES = ["FACILITY_A", "FACILITY_B", "FACILITY_C", "FACILITY_D"]
MESSAGE_TYPES = ["ADT^A01", "ADT^A03", "ADT^A08"]
ENCOUNTERS = ["E", "I", "O", "U"]
SYMPTOMS = [
    "FEVER",
    "COUGH",
    "SHORTNESS_OF_BREATH",
    "NAUSEA",
    "HEADACHE",
    "CHEST_PAIN",
    "FATIGUE",
]
GENDERS = ["M", "F", "U"]


def make_message(index: int, valid: bool = True) -> str:
    facility = random.choice(FACILITIES)
    timestamp = datetime(2026, 5, 6, 12, 0) - timedelta(days=random.randint(0, 14), hours=random.randint(0, 23))
    patient_number = f"PAT{index:05d}"
    message_control_id = f"MSG{index:05d}"
    message_type = random.choice(MESSAGE_TYPES)
    encounter = random.choice(ENCOUNTERS)
    symptom = random.choice(SYMPTOMS)
    gender = random.choice(GENDERS)
    birth_date = random.choice(["19780312", "19800101", "19921123", "20010214", "19650707"])

    segments = [
        f"MSH|^~\\&|SYNTHETIC_HOSPITAL|{facility}|PUBLIC_HEALTH_APP|RECEIVER|{timestamp:%Y%m%d%H%M%S}||{message_type}|{message_control_id}|P|2.5",
        f"PID|1||{patient_number}||SYNTHETIC^PATIENT||{birth_date}|{gender}",
        f"PV1|1|{encounter}|ER^{random.randint(1, 30):02d}|||1234^SYNTHETIC_PHYSICIAN",
        f"OBX|1|ST|SYMPTOM||{symptom}",
    ]

    if not valid:
        remove_segment = random.choice(["PID", "PV1"])
        segments = [segment for segment in segments if not segment.startswith(remove_segment)]

    return "\r".join(segments)


def main() -> None:
    random.seed(42)
    project_root = Path(__file__).resolve().parents[1]
    samples_dir = project_root / "samples"
    samples_dir.mkdir(exist_ok=True)

    valid_messages = [make_message(index, valid=True) for index in range(1, 51)]
    invalid_messages = [make_message(index, valid=False) for index in range(1001, 1011)]

    (samples_dir / "sample_messages.hl7").write_text("\n\n".join(valid_messages), encoding="utf-8")
    (samples_dir / "invalid_messages.hl7").write_text("\n\n".join(invalid_messages), encoding="utf-8")
    print(f"Wrote {len(valid_messages)} valid and {len(invalid_messages)} invalid synthetic HL7 messages.")


if __name__ == "__main__":
    main()
