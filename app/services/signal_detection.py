import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Observation, ProcessedMessage

KNOWN_SYMPTOMS = {
    "FEVER",
    "COUGH",
    "SHORTNESS_OF_BREATH",
    "NAUSEA",
    "HEADACHE",
    "CHEST_PAIN",
    "FATIGUE",
}


class SignalDetectionService:
    def detect(self, db: Session) -> list[dict]:
        rows = db.execute(
            select(
                ProcessedMessage.sending_facility,
                ProcessedMessage.message_datetime,
                ProcessedMessage.encounter_class,
                Observation.observation_type,
                Observation.observation_value,
            )
            .join(Observation, Observation.message_id == ProcessedMessage.id)
            .where(ProcessedMessage.message_datetime.is_not(None))
            .where(Observation.observation_value.is_not(None))
            .order_by(ProcessedMessage.message_datetime)
        ).all()
        if not rows:
            return []

        frame = pd.DataFrame(
            rows,
            columns=["facility", "message_datetime", "encounter_class", "observation_type", "symptom"],
        )
        frame["date"] = frame["message_datetime"].map(lambda value: value.date().isoformat())
        frame["symptom"] = frame["symptom"].str.upper().str.strip()
        frame["observation_type"] = frame["observation_type"].fillna("").str.upper().str.strip()
        frame = frame[
            frame["observation_type"].str.contains("SYMPTOM", regex=False)
            | frame["symptom"].isin(KNOWN_SYMPTOMS)
        ]
        if frame.empty:
            return []

        frame["is_emergency"] = frame["encounter_class"].eq("Emergency").astype(int)

        grouped = (
            frame.groupby(["facility", "date", "symptom"])
            .agg(
                message_count=("symptom", "size"),
                emergency_count=("is_emergency", "sum"),
            )
            .reset_index()
        )

        outputs: list[dict] = []
        for (facility, symptom), group in grouped.groupby(["facility", "symptom"]):
            mean = float(group["message_count"].mean())
            std = float(group["message_count"].std(ddof=0))
            for _, row in group.iterrows():
                z_score = 0.0 if std == 0 else float((row["message_count"] - mean) / std)
                emergency_share = float(row["emergency_count"] / row["message_count"]) if row["message_count"] else 0.0
                risk_score = self._risk_score(
                    message_count=int(row["message_count"]),
                    z_score=z_score,
                    emergency_share=emergency_share,
                )
                outputs.append(
                    {
                        "facility": str(facility),
                        "date": str(row["date"]),
                        "symptom": str(symptom),
                        "message_count": int(row["message_count"]),
                        "baseline_average": round(mean, 2),
                        "z_score": round(z_score, 3),
                        "emergency_share": round(emergency_share, 3),
                        "risk_score": risk_score,
                        "signal_level": self._signal_level(risk_score),
                        "explanation": self._explanation(
                            symptom=str(symptom),
                            count=int(row["message_count"]),
                            facility=str(facility),
                            z_score=z_score,
                            emergency_share=emergency_share,
                        ),
                    }
                )

        return sorted(outputs, key=lambda item: (item["risk_score"], item["message_count"]), reverse=True)

    @staticmethod
    def _risk_score(message_count: int, z_score: float, emergency_share: float) -> int:
        volume_component = min(message_count * 8, 35)
        anomaly_component = min(max(z_score, 0) * 25, 45)
        acuity_component = emergency_share * 20
        return int(round(min(volume_component + anomaly_component + acuity_component, 100)))

    @staticmethod
    def _signal_level(risk_score: int) -> str:
        if risk_score >= 70:
            return "High"
        if risk_score >= 40:
            return "Medium"
        return "Low"

    @staticmethod
    def _explanation(symptom: str, count: int, facility: str, z_score: float, emergency_share: float) -> str:
        return (
            f"{symptom} appeared {count} time(s) at {facility}. "
            f"The z-score is {z_score:.2f}, with {emergency_share:.0%} emergency encounters."
        )
