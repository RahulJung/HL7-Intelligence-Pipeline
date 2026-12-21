from app.seed_demo import seed
from app.services.anomaly_detection import AnomalyDetectionService
from app.services.metrics import MetricsService
from app.services.signal_detection import SignalDetectionService


def test_demo_is_repeatable_and_populates_analytics(db_session):
    added = seed(db_session)
    assert seed(db_session) == 0
    summary = MetricsService().summary(db_session)
    assert summary["total_messages"] == added
    assert summary["failed_messages"] == 3
    assert len(summary["messages_by_type"]) == 3
    rows = AnomalyDetectionService().detect(db_session)
    assert len(rows) == 90
    assert sum(row["message_count"] for row in rows) == summary["successful_messages"]
    assert {row["facility"] for row in rows if row["anomaly_flag"]} == {"DEMO_NORTH", "DEMO_WEST"}
    assert SignalDetectionService().detect(db_session)[0]["symptom"] == "FEVER"
