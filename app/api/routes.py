import os

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.database import get_db
from app.models import FailedMessage, ProcessedMessage
from app.schemas import (
    AnomalyOut,
    FailedMessageOut,
    HL7BatchRequest,
    HL7MessageRequest,
    ProcessedMessageOut,
    ProcessingResponse,
    SignalOut,
    SummaryMetrics,
)
from app.services.anomaly_detection import AnomalyDetectionService
from app.services.metrics import MetricsService
from app.services.processor import HL7Processor
from app.services.signal_detection import SignalDetectionService

router = APIRouter()
PUBLIC_DEMO = os.getenv("PUBLIC_DEMO", "").lower() == "true"
processor = HL7Processor(retain_raw=not PUBLIC_DEMO)
# The public workbench shows operational fields only.
PRIVATE_FIELDS = {
    "patient_id_hash", "patient_gender", "patient_birth_year", "assigned_location",
    "observations", "sending_application", "receiving_application", "receiving_facility",
}
metrics_service = MetricsService()
anomaly_service = AnomalyDetectionService()
signal_service = SignalDetectionService()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "UP"}


@router.post("/api/hl7/process", response_model=ProcessingResponse)
async def process_hl7(request: Request, db: Session = Depends(get_db)) -> ProcessingResponse:
    content_type = request.headers.get("content-type", "")
    try:
        if "application/json" in content_type:
            message = HL7MessageRequest.model_validate(await request.json()).message
        else:
            message = (await request.body()).decode("utf-8")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Expected a single HL7 message") from exc
    return processor.process(message, db)


@router.post("/api/hl7/batch", response_model=list[ProcessingResponse])
def process_batch(payload: HL7BatchRequest, db: Session = Depends(get_db)) -> list[ProcessingResponse]:
    return [processor.process(message, db) for message in payload.messages]


@router.get(
    "/api/messages", response_model=list[ProcessedMessageOut],
    response_model_exclude={"__all__": PRIVATE_FIELDS} if PUBLIC_DEMO else None,
)
def list_messages(
    db: Session = Depends(get_db),
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
) -> list[ProcessedMessage]:
    return list(
        db.scalars(
            select(ProcessedMessage)
            .options(selectinload(ProcessedMessage.observations))
            .order_by(ProcessedMessage.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
    )


@router.get(
    "/api/messages/errors", response_model=list[FailedMessageOut],
    response_model_exclude={"__all__": {"raw_message"}} if PUBLIC_DEMO else None,
)
def list_failed_messages(
    db: Session = Depends(get_db),
    limit: int = Query(default=50, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
) -> list[FailedMessage]:
    return list(
        db.scalars(
            select(FailedMessage)
            .order_by(FailedMessage.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
    )


@router.get(
    "/api/messages/{message_id}", response_model=ProcessedMessageOut,
    response_model_exclude=PRIVATE_FIELDS if PUBLIC_DEMO else None,
)
def get_message(message_id: int, db: Session = Depends(get_db)) -> ProcessedMessage:
    message = db.scalar(
        select(ProcessedMessage)
        .options(selectinload(ProcessedMessage.observations))
        .where(ProcessedMessage.id == message_id)
    )
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")
    return message


@router.get("/api/metrics/summary", response_model=SummaryMetrics)
def metrics_summary(db: Session = Depends(get_db)) -> dict:
    return metrics_service.summary(db)


@router.get("/api/anomalies", response_model=list[AnomalyOut])
def anomalies(db: Session = Depends(get_db)) -> list[dict]:
    return anomaly_service.detect(db)


@router.get("/api/ml/signals", response_model=list[SignalOut])
def ml_signals(db: Session = Depends(get_db), limit: int = Query(default=25, ge=1, le=200)) -> list[dict]:
    return signal_service.detect(db)[:limit]
