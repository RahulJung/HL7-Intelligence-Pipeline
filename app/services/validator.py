from app.services.hl7_parser import ParsedHL7Message


class HL7ValidationError(ValueError):
    pass


class HL7Validator:
    REQUIRED_SEGMENTS = ("MSH", "PID", "PV1")

    def validate(self, message: ParsedHL7Message) -> None:
        for segment in self.REQUIRED_SEGMENTS:
            if segment not in message.segment_names:
                raise HL7ValidationError(f"Missing required {segment} segment")

        required_fields = {
            "message control ID": message.message_control_id,
            "message type": message.message_type,
            "sending facility": message.sending_facility,
            "message timestamp": message.message_datetime,
        }
        for label, value in required_fields.items():
            if not value:
                raise HL7ValidationError(f"Missing required {label}")
