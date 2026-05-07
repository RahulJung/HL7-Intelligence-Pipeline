from app.services.hl7_parser import HL7Parser


VALID_MESSAGE = (
    "MSH|^~\\&|SYNTHETIC_HOSPITAL|FACILITY_A|PUBLIC_HEALTH_APP|RECEIVER|202605061200||ADT^A01|MSG00001|P|2.5\r"
    "PID|1||PAT12345||DOE^JOHN||19800101|M\r"
    "PV1|1|E|ER||||1234^PHYSICIAN\r"
    "OBX|1|ST|SYMPTOM||FEVER"
)


def test_valid_hl7_parsing() -> None:
    parsed = HL7Parser().parse(VALID_MESSAGE)

    assert parsed.message_control_id == "MSG00001"
    assert parsed.message_type == "ADT^A01"
    assert parsed.sending_facility == "FACILITY_A"
    assert parsed.patient_id == "PAT12345"
    assert parsed.patient_gender == "M"
    assert parsed.encounter_class == "E"
    assert parsed.observations[0].observation_value == "FEVER"


def test_parser_normalizes_pasted_multiline_message() -> None:
    pasted_message = """
      MSH|^~\\&|SYNTHETIC_HOSPITAL|FACILITY_A|PUBLIC_HEALTH_APP|RECEIVER|202605061200||ADT^A01|MSG00099|P|2.5
      PID|1||PAT12345||SYNTHETIC^PATIENT||19800101|M
      PV1|1|E|ER||||1234^SYNTHETIC_PHYSICIAN
      OBX|1|ST|SYMPTOM||FEVER
    """

    parsed = HL7Parser().parse(pasted_message)

    assert parsed.segment_names == {"MSH", "PID", "PV1", "OBX"}
    assert parsed.message_control_id == "MSG00099"
    assert parsed.patient_id == "PAT12345"
