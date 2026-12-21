import logging
import time

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import FailedMessage, Observation, ProcessedMessage
from app.schemas import ProcessingResponse
from app.services.hl7_parser import HL7Parser
from app.services.transformer import HL7Transformer
from app.services.validator import HL7ValidationError, HL7Validator

logger = logging.getLogger(__name__)


class HL7Processor:
    def __init__(
        self,
        parser: HL7Parser | None = None,
        validator: HL7Validator | None = None,
        transformer: HL7Transformer | None = None,
        retain_raw: bool = True,
    ) -> None:
        self.retain_raw = retain_raw
        self.parser = parser or HL7Parser()
        self.validator = validator or HL7Validator()
        self.transformer = transformer or HL7Transformer()

    def process(self, raw_message: str, db: Session) -> ProcessingResponse:
        started = time.perf_counter()
        parsed = None
        try:
            parsed = self.parser.parse(raw_message)
            self.validator.validate(parsed)
            transformed = self.transformer.transform(parsed)
            processing_time_ms = self._elapsed_ms(started)

            model = ProcessedMessage(
                message_control_id=transformed.message_control_id,
                message_type=transformed.message_type,
                sending_application=transformed.sending_application,
                sending_facility=transformed.sending_facility,
                receiving_application=transformed.receiving_application,
                receiving_facility=transformed.receiving_facility,
                message_datetime=transformed.message_datetime,
                hl7_version=transformed.hl7_version,
                patient_id_hash=transformed.patient_id_hash,
                patient_gender=transformed.patient_gender,
                patient_birth_year=transformed.patient_birth_year,
                encounter_class=transformed.encounter_class,
                assigned_location=transformed.assigned_location,
                processing_status="SUCCESS",
                processing_time_ms=processing_time_ms,
                raw_message=transformed.raw_message if self.retain_raw else "",
            )
            model.observations = [
                Observation(
                    observation_id=observation.observation_id,
                    observation_type=observation.observation_type,
                    observation_value=observation.observation_value,
                )
                for observation in transformed.observations
            ]
            db.add(model)
            db.commit()
            db.refresh(model)

            self._log(
                status="SUCCESS",
                processing_time_ms=processing_time_ms,
                message_control_id=model.message_control_id,
                message_type=model.message_type,
                sending_facility=model.sending_facility,
            )
            return ProcessingResponse(
                status="SUCCESS",
                message_id=model.id,
                message_control_id=model.message_control_id,
                processing_time_ms=processing_time_ms,
            )
        except IntegrityError:
            db.rollback()
            return self._persist_failure(
                db,
                raw_message,
                "Duplicate message control ID",
                self._elapsed_ms(started),
                parsed,
            )
        except (HL7ValidationError, Exception) as exc:
            db.rollback()
            error_reason = str(exc) if str(exc) else exc.__class__.__name__
            if not self.retain_raw and not isinstance(exc, HL7ValidationError):
                error_reason = "Unable to process this HL7 message"
            return self._persist_failure(db, raw_message, error_reason, self._elapsed_ms(started), parsed)

    def _persist_failure(
        self,
        db: Session,
        raw_message: str,
        error_reason: str,
        processing_time_ms: float,
        parsed: object | None,
    ) -> ProcessingResponse:
        failure = FailedMessage(
            error_reason=error_reason,
            raw_message=raw_message.replace("\\r", "\r").strip() if self.retain_raw else "",
            processing_time_ms=processing_time_ms,
        )
        db.add(failure)
        db.commit()

        self._log(
            status="FAILED",
            processing_time_ms=processing_time_ms,
            message_control_id=getattr(parsed, "message_control_id", None),
            message_type=getattr(parsed, "message_type", None),
            sending_facility=getattr(parsed, "sending_facility", None),
            error_reason=error_reason,
        )
        return ProcessingResponse(
            status="FAILED",
            errorReason=error_reason,
            processing_time_ms=processing_time_ms,
        )

    @staticmethod
    def _elapsed_ms(started: float) -> float:
        return round((time.perf_counter() - started) * 1000, 3)

    @staticmethod
    def _log(
        status: str,
        processing_time_ms: float,
        message_control_id: str | None = None,
        message_type: str | None = None,
        sending_facility: str | None = None,
        error_reason: str | None = None,
    ) -> None:
        logger.info(
            "processed_hl7_message",
            extra={
                "message_control_id": message_control_id,
                "message_type": message_type,
                "sending_facility": sending_facility,
                "status": status,
                "processing_time_ms": processing_time_ms,
                "error_reason": error_reason,
            },
        )
