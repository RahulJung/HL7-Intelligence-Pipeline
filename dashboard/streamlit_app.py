import os

import pandas as pd
import plotly.express as px
import requests
import streamlit as st


API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

st.set_page_config(page_title="HL7 Intelligence Pipeline", layout="wide")
st.title("HL7 Intelligence Pipeline")


def get_json(path: str):
    response = requests.get(f"{API_BASE_URL}{path}", timeout=10)
    response.raise_for_status()
    return response.json()


try:
    summary = get_json("/api/metrics/summary")
    messages = get_json("/api/messages?limit=500")
    failed = get_json("/api/messages/errors?limit=50")
    anomalies = get_json("/api/anomalies")
    signals = get_json("/api/ml/signals?limit=50")
except requests.RequestException as exc:
    st.error(f"Unable to reach API at {API_BASE_URL}: {exc}")
    st.stop()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Messages", summary["total_messages"])
col2.metric("Valid Messages", summary["successful_messages"])
col3.metric("Failed Messages", summary["failed_messages"])
col4.metric("Success Rate", f"{summary['success_rate']}%")

st.metric("Average Processing Latency", f"{summary['average_processing_time_ms']} ms")

left, right = st.columns(2)
with left:
    type_frame = pd.DataFrame(
        [{"message_type": key, "count": value} for key, value in summary["messages_by_type"].items()]
    )
    st.plotly_chart(px.bar(type_frame, x="message_type", y="count", title="Message Types"), use_container_width=True)

with right:
    facility_frame = pd.DataFrame(
        [{"facility": key, "count": value} for key, value in summary["messages_by_facility"].items()]
    )
    st.plotly_chart(
        px.bar(facility_frame, x="facility", y="count", title="Facility Message Counts"),
        use_container_width=True,
    )

message_frame = pd.DataFrame(messages)
if not message_frame.empty and "message_datetime" in message_frame:
    message_frame["date"] = pd.to_datetime(message_frame["message_datetime"]).dt.date
    daily = message_frame.groupby("date").size().reset_index(name="count")
    st.plotly_chart(px.line(daily, x="date", y="count", title="Daily Message Volume"), use_container_width=True)

st.subheader("Recent Failed Messages")
st.dataframe(pd.DataFrame(failed), use_container_width=True, hide_index=True)

st.subheader("Anomaly Detection")
st.dataframe(pd.DataFrame(anomalies), use_container_width=True, hide_index=True)

st.subheader("AI/ML Signal Detection")
st.dataframe(pd.DataFrame(signals), use_container_width=True, hide_index=True)
