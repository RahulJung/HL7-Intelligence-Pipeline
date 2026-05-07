from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class HL7MessageRequest(BaseModel):
    message: str = Field(..., min_length=1)


class HL7BatchRequest(BaseModel):
    messages: list[str] = Field(..., min_length=1)


class ObservationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    observation_id: str | None
    observation_type: str | None
    observation_value: str | None
    created_at: datetime


class ProcessedMessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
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
    processing_status: str
    processing_time_ms: float
    created_at: datetime
    observations: list[ObservationOut] = []


class FailedMessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    error_reason: str
    raw_message: str
    processing_time_ms: float
    created_at: datetime


class ProcessingResponse(BaseModel):
    status: str
    message_id: int | None = None
    message_control_id: str | None = None
    errorReason: str | None = None
    processing_time_ms: float


class SummaryMetrics(BaseModel):
    total_messages: int
    successful_messages: int
    failed_messages: int
    success_rate: float
    average_processing_time_ms: float
    messages_by_type: dict[str, int]
    messages_by_facility: dict[str, int]
    messages_by_encounter_class: dict[str, int]


class AnomalyOut(BaseModel):
    facility: str
    date: str
    message_count: int
    baseline_average: float
    z_score: float
    anomaly_flag: bool


class SignalOut(BaseModel):
    facility: str
    date: str
    symptom: str
    message_count: int
    baseline_average: float
    z_score: float
    emergency_share: float
    risk_score: int
    signal_level: str
    explanation: str
