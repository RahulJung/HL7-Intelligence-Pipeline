import pandas as pd
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ProcessedMessage


class AnomalyDetectionService:
    def detect(self, db: Session) -> list[dict]:
        rows = db.execute(
            select(ProcessedMessage.sending_facility, ProcessedMessage.message_datetime)
            .where(ProcessedMessage.message_datetime.is_not(None))
            .order_by(ProcessedMessage.message_datetime)
        ).all()
        if not rows:
            return []

        frame = pd.DataFrame(rows, columns=["facility", "message_datetime"])
        frame["date"] = frame["message_datetime"].map(lambda value: value.date().isoformat())
        counts = frame.groupby(["facility", "date"]).size().reset_index(name="message_count")

        outputs: list[dict] = []
        for facility, group in counts.groupby("facility"):
            mean = float(group["message_count"].mean())
            std = float(group["message_count"].std(ddof=0))
            for _, row in group.iterrows():
                z_score = 0.0 if std == 0 else float((row["message_count"] - mean) / std)
                outputs.append(
                    {
                        "facility": str(facility),
                        "date": str(row["date"]),
                        "message_count": int(row["message_count"]),
                        "baseline_average": round(mean, 2),
                        "z_score": round(z_score, 3),
                        "anomaly_flag": z_score > 2,
                    }
                )
        return outputs
