from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import FailedMessage, ProcessedMessage


class MetricsService:
    def summary(self, db: Session) -> dict:
        successful = db.scalar(select(func.count()).select_from(ProcessedMessage)) or 0
        failed = db.scalar(select(func.count()).select_from(FailedMessage)) or 0
        total = successful + failed
        avg_success = db.scalar(select(func.avg(ProcessedMessage.processing_time_ms))) or 0
        avg_failed = db.scalar(select(func.avg(FailedMessage.processing_time_ms))) or 0
        avg_processing = ((avg_success * successful) + (avg_failed * failed)) / total if total else 0

        return {
            "total_messages": total,
            "successful_messages": successful,
            "failed_messages": failed,
            "success_rate": round((successful / total) * 100, 2) if total else 0,
            "average_processing_time_ms": round(avg_processing, 3),
            "messages_by_type": self._group_counts(db, ProcessedMessage.message_type),
            "messages_by_facility": self._group_counts(db, ProcessedMessage.sending_facility),
            "messages_by_encounter_class": self._group_counts(db, ProcessedMessage.encounter_class),
        }

    @staticmethod
    def _group_counts(db: Session, column) -> dict[str, int]:
        rows = db.execute(select(column, func.count()).group_by(column)).all()
        return {str(key): count for key, count in rows if key is not None}
