from dataclasses import dataclass
from datetime import datetime

from app.services.hl7_parser import ParsedObservation, ParsedHL7Message
from app.utils.hashing import hash_patient_id
from app.utils.timestamp import birth_year, parse_hl7_timestamp


GENDER_MAP = {
    "M": "Male",
    "F": "Female",
    "U": "Unknown",
    "": "Unknown",
    None: "Unknown",
}

ENCOUNTER_CLASS_MAP = {
    "E": "Emergency",
    "I": "Inpatient",
    "O": "Outpatient",
    "U": "Unknown",
    "": "Unknown",
    None: "Unknown",
}


@dataclass
class TransformedMessage:
    message_control_id: str
    message_type: str
    sending_application: str | None
    sending_facility: str
    receiving_application: str | None
    receiving_facility: str | None
    message_datetime: datetime | None
    hl7_version: str | None
    patient_id_hash: str
    patient_gender: str
    patient_birth_year: int | None
    encounter_class: str
    assigned_location: str | None
    observations: list[ParsedObservation]
    raw_message: str


class HL7Transformer:
    def transform(self, message: ParsedHL7Message) -> TransformedMessage:
        return TransformedMessage(
            message_control_id=message.message_control_id or "",
            message_type=message.message_type or "",
            sending_application=message.sending_application,
            sending_facility=message.sending_facility or "",
            receiving_application=message.receiving_application,
            receiving_facility=message.receiving_facility,
            message_datetime=parse_hl7_timestamp(message.message_datetime),
            hl7_version=message.hl7_version,
            patient_id_hash=hash_patient_id(message.patient_id or "UNKNOWN_SYNTHETIC_PATIENT"),
            patient_gender=normalize_gender(message.patient_gender),
            patient_birth_year=birth_year(message.patient_birth_date),
            encounter_class=normalize_encounter_class(message.encounter_class),
            assigned_location=message.assigned_location,
            observations=message.observations,
            raw_message=message.raw_message,
        )


def normalize_gender(value: str | None) -> str:
    return GENDER_MAP.get((value or "").upper(), "Unknown")


def normalize_encounter_class(value: str | None) -> str:
    return ENCOUNTER_CLASS_MAP.get((value or "").upper(), "Unknown")
