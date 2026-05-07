from dataclasses import dataclass, field

import hl7


@dataclass
class ParsedObservation:
    observation_id: str | None
    observation_type: str | None
    observation_value: str | None


@dataclass
class ParsedHL7Message:
    message_control_id: str | None = None
    message_type: str | None = None
    sending_application: str | None = None
    sending_facility: str | None = None
    receiving_application: str | None = None
    receiving_facility: str | None = None
    message_datetime: str | None = None
    hl7_version: str | None = None
    patient_id: str | None = None
    patient_gender: str | None = None
    patient_birth_date: str | None = None
    encounter_class: str | None = None
    assigned_location: str | None = None
    observations: list[ParsedObservation] = field(default_factory=list)
    raw_message: str = ""
    segment_names: set[str] = field(default_factory=set)


class HL7Parser:
    def parse(self, raw_message: str) -> ParsedHL7Message:
        normalized_message = self._normalize_message(raw_message)
        parsed = hl7.parse(normalized_message)
        segments = {str(segment[0]): segment for segment in parsed if len(segment) > 0}

        message = ParsedHL7Message(
            raw_message=normalized_message,
            segment_names=set(segments.keys()),
        )

        msh = segments.get("MSH")
        if msh:
            message.sending_application = self._field(msh, 3)
            message.sending_facility = self._field(msh, 4)
            message.receiving_application = self._field(msh, 5)
            message.receiving_facility = self._field(msh, 6)
            message.message_datetime = self._field(msh, 7)
            message.message_type = self._field(msh, 9)
            message.message_control_id = self._field(msh, 10)
            message.hl7_version = self._field(msh, 12)

        pid = segments.get("PID")
        if pid:
            message.patient_id = self._first_component(self._field(pid, 3))
            message.patient_birth_date = self._field(pid, 7)
            message.patient_gender = self._field(pid, 8)

        pv1 = segments.get("PV1")
        if pv1:
            message.encounter_class = self._field(pv1, 2)
            message.assigned_location = self._field(pv1, 3)

        message.observations = [
            ParsedObservation(
                observation_id=self._field(segment, 1),
                observation_type=self._field(segment, 3),
                observation_value=self._field(segment, 5),
            )
            for segment in parsed
            if len(segment) > 0 and str(segment[0]) == "OBX"
        ]
        return message

    @staticmethod
    def _normalize_message(raw_message: str) -> str:
        normalized = raw_message.replace("\\r", "\r").replace("\r\n", "\r").replace("\n", "\r")
        segments = [segment.strip() for segment in normalized.split("\r") if segment.strip()]
        return "\r".join(segments)

    @staticmethod
    def _field(segment: hl7.Segment, index: int) -> str | None:
        if len(segment) <= index:
            return None
        value = str(segment[index]).strip()
        return value or None

    @staticmethod
    def _first_component(value: str | None) -> str | None:
        if not value:
            return None
        return value.split("^")[0] or None
