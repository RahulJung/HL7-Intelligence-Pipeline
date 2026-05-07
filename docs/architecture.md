# Architecture

HL7 Intelligence Pipeline is organized as a small but production-shaped healthcare interoperability pipeline. It receives synthetic HL7 v2 messages, parses and validates required segments, transforms key fields into normalized records, stores successful messages, captures invalid messages in a dead-letter table, and exposes analytics through APIs and a Streamlit dashboard.

```mermaid
flowchart TD
    A[Synthetic HL7 Message Input] --> B[FastAPI Ingestion API]
    B --> C[HL7 Parser Service]
    C --> D[Validation Service]
    D -->|Valid| E[Transformation Service]
    D -->|Invalid| F[Dead Letter Store]
    E --> G[Database]
    G --> H[Metrics API]
    G --> I[Anomaly Detection Service]
    H --> J[Streamlit Dashboard]
    I --> J
```

## Components

- `app/api/routes.py`: HTTP API routes for ingestion, message lookup, metrics, and anomaly detection.
- `app/services/hl7_parser.py`: HL7 v2 parser using `python-hl7`.
- `app/services/validator.py`: Required segment and field validation.
- `app/services/transformer.py`: Normalization, timestamp conversion, and patient identifier hashing.
- `app/services/processor.py`: End-to-end orchestration with persistence and dead-letter handling.
- `app/services/metrics.py`: Summary analytics grouped by message type, facility, and encounter class.
- `app/services/anomaly_detection.py`: Explainable z-score anomaly detection over daily facility counts.
- `app/services/signal_detection.py`: AI/ML-ready symptom signal scoring from OBX observations.
- `dashboard/streamlit_app.py`: Analytics dashboard powered by FastAPI endpoints.

## Data Safety

The project uses synthetic messages only. Patient IDs are still hashed before storage to demonstrate privacy-aware data engineering. Structured logs avoid patient names and identifiers.
