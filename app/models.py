from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class ProcessedMessage(Base):
    __tablename__ = "processed_messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    message_control_id: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    message_type: Mapped[str] = mapped_column(String(64), index=True)
    sending_application: Mapped[str | None] = mapped_column(String(128), nullable=True)
    sending_facility: Mapped[str] = mapped_column(String(128), index=True)
    receiving_application: Mapped[str | None] = mapped_column(String(128), nullable=True)
    receiving_facility: Mapped[str | None] = mapped_column(String(128), nullable=True)
    message_datetime: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), index=True, nullable=True)
    hl7_version: Mapped[str | None] = mapped_column(String(32), nullable=True)
    patient_id_hash: Mapped[str] = mapped_column(String(64), index=True)
    patient_gender: Mapped[str] = mapped_column(String(32))
    patient_birth_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    encounter_class: Mapped[str] = mapped_column(String(64), index=True)
    assigned_location: Mapped[str | None] = mapped_column(String(128), nullable=True)
    processing_status: Mapped[str] = mapped_column(String(32), default="SUCCESS")
    processing_time_ms: Mapped[float] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)
    raw_message: Mapped[str] = mapped_column(Text)

    observations: Mapped[list["Observation"]] = relationship(
        back_populates="message",
        cascade="all, delete-orphan",
        lazy="selectin",
    )


class Observation(Base):
    __tablename__ = "observations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    message_id: Mapped[int] = mapped_column(ForeignKey("processed_messages.id"), index=True)
    observation_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    observation_type: Mapped[str | None] = mapped_column(String(128), nullable=True)
    observation_value: Mapped[str | None] = mapped_column(String(512), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    message: Mapped[ProcessedMessage] = relationship(back_populates="observations")


class FailedMessage(Base):
    __tablename__ = "failed_messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    error_reason: Mapped[str] = mapped_column(String(512), index=True)
    raw_message: Mapped[str] = mapped_column(Text)
    processing_time_ms: Mapped[float] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, index=True)
