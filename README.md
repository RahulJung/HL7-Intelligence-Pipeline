# HL7 Intelligence Pipeline: A Synthetic Healthcare Interoperability and Analytics Platform

The HL7 Intelligence Pipeline checks synthetic HL7 v2 messages before counting them in analytics. Submit a sample, trace it by control ID, and see how missing fields or unusual message volumes appear in the dashboard.

## Independent review

- [Download the reviewer guide (Word)](https://raw.githubusercontent.com/RahulJung/HL7-Intelligence-Pipeline/main/docs/Public_Health_Platforms_Reviewer_Guide.docx) — Start on page 2 for this platform’s three exercises (about 5 minutes).

[HL7 interface](http://18.222.197.233:8080/) · [Analytics dashboard](http://18.222.197.233:8080/#analytics) · [EC2 deployment](EC2.md)

[Local installation and testing guide (Word)](docs/HL7-Intelligence-Pipeline-v1.2.0-Local-Guide.docx) · [Deployment summary](DEPLOYMENT_SUMMARY.md) · [Word version](docs/DEPLOYMENT_SUMMARY.docx)

Public HTTP demonstration. Use only public or synthetic data. Single-message submissions are public. Batch submissions are restricted and the address may change.

## Overview

HL7 Intelligence Pipeline is a complete Python application for synthetic HL7 v2 ingestion, validation, transformation, persistence, observability, analytics, explainable anomaly detection, and AI/ML-ready symptom signal scoring. It is designed as a public portfolio project that demonstrates backend engineering and healthcare interoperability skills without using private data or proprietary system details.

The application accepts synthetic HL7 messages through a FastAPI backend, parses key ADT and OBX fields, validates required segments, hashes patient identifiers before storage, persists valid messages, routes invalid messages to a dead-letter table, exposes operational APIs, powers an integrated analytics dashboard, and produces explainable surveillance-style signals from symptom observations.

## Why This Project Matters

Healthcare data pipelines need reliable ingestion, validation, privacy-aware transformation, operational visibility, and analytics-ready outputs. This project demonstrates those concepts with a clean synthetic-data-only implementation suitable for experimentation, interviews, and professional engineering review.

## Key Features

- FastAPI ingestion endpoint for JSON and plain-text HL7 messages
- HL7 v2 parsing with `python-hl7`
- Required segment and field validation for `MSH`, `PID`, and `PV1`
- Dead-letter persistence for failed messages
- Patient ID hashing before database storage
- SQLAlchemy persistence with SQLite by default and PostgreSQL-ready configuration
- Metrics APIs for throughput, success rate, latency, message type, facility, and encounter class
- Explainable z-score anomaly detection by facility and date
- AI/ML-ready symptom signal detection with risk scoring by facility, date, OBX symptom, z-score, and emergency encounter share
- Built-in landing UI with live HL7 submission, metrics, recent messages, failed messages, and AI/ML signal detection
- Integrated Plotly charts with facility filtering and a daily anomaly table
- Synthetic HL7 message generator with valid and intentionally invalid examples
- Pytest coverage for parser, validator, transformer, hashing, and processor behavior
- Docker and Docker Compose support

## Architecture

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
    G --> K[AI/ML Signal Detection Service]
    H --> J[Integrated Analytics]
    I --> J
    K --> J
```

## Tech Stack

- Python 3.12
- FastAPI and Uvicorn
- SQLAlchemy
- SQLite by default, PostgreSQL optional
- Pydantic
- python-hl7
- Pandas
- Plotly
- pytest
- Docker and Docker Compose
- Ruff

## API Endpoints

- `GET /`: built-in landing UI and live HL7 workbench
- `GET /health`: health check
- `POST /api/hl7/process`: process one HL7 message
- `POST /api/hl7/batch`: process multiple HL7 messages
- `GET /api/messages`: paginated processed messages
- `GET /api/messages/{id}`: one processed message and observations
- `GET /api/messages/errors`: failed messages
- `GET /api/metrics/summary`: operational and analytics summary
- `GET /api/anomalies`: z-score anomaly detection output
- `GET /api/ml/signals`: explainable symptom-level signal detection output

## Sample HL7 Message

```text
MSH|^~\&|SYNTHETIC_HOSPITAL|FACILITY_A|PUBLIC_HEALTH_APP|RECEIVER|202605061200||ADT^A01|MSG00001|P|2.5
PID|1||PAT12345||DOE^JOHN||19800101|M
PV1|1|E|ER||||1234^PHYSICIAN
OBX|1|ST|SYMPTOM||FEVER
```

## How To Run Locally

```bash
cd hl7-intelligence-pipeline
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/generate_synthetic_hl7.py
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`.

The built-in landing UI will be available at `http://localhost:8000/`. It includes an explanation of the pipeline, a synthetic HL7 submission form, live metrics, recent processed messages, failed-message visibility, and AI/ML signal detection output.

## Integrated analytics

Open [Analytics](http://localhost:8000/#analytics) on the main page. Inspect the daily volume chart by facility, hover over chart points for counts, and clear **Flagged days only** to view all facility-day observations. A red point marks a day when at least one selected facility exceeded its volume threshold.

To populate the configured demo database, run `python -m app.seed_demo` or `docker compose exec -T api python -m app.seed_demo` inside a running Compose deployment. The command processes 30 days of synthetic ADT messages across three fictional facilities, including two volume spikes and three intentional validation failures. Repeating it skips existing demo records. The public gateway accepts single synthetic messages and blocks batch submissions.

## How To Run With Docker

```bash
cd hl7-intelligence-pipeline
docker compose up --build
```

API: `http://localhost:8000`

Analytics: `http://localhost:8000/#analytics`

To run with PostgreSQL, enable the Compose profile and set `DATABASE_URL` for the API service:

```bash
docker compose --profile postgres up --build
```

Example PostgreSQL URL:

```text
postgresql+psycopg2://hl7_user:hl7_password@postgres:5432/hl7_pipeline
```

## Example Requests

```bash
curl http://localhost:8000/health
```

```bash
curl -X POST http://localhost:8000/api/hl7/process \
  -H "Content-Type: application/json" \
  -d '{"message":"MSH|^~\\&|SYNTHETIC_HOSPITAL|FACILITY_A|PUBLIC_HEALTH_APP|RECEIVER|202605061200||ADT^A01|MSG00001|P|2.5\rPID|1||PAT12345||DOE^JOHN||19800101|M\rPV1|1|E|ER||||1234^PHYSICIAN\rOBX|1|ST|SYMPTOM||FEVER"}'
```

```bash
curl http://localhost:8000/api/metrics/summary
curl http://localhost:8000/api/anomalies
curl http://localhost:8000/api/ml/signals
```

## AI/ML Use Case

The project demonstrates an AI-ready public health surveillance workflow using synthetic HL7 messages. The pipeline extracts structured features from HL7 events, including facility, timestamp, encounter class, and OBX symptom observations. The `/api/ml/signals` endpoint groups symptoms by facility and date, calculates baseline averages and z-scores, incorporates emergency encounter share, and returns an explainable risk score.

This is intentionally simple and transparent for portfolio review. It shows how interoperability data can become model-ready features for future time-series forecasting, NLP symptom classification, cluster detection, or real-time signal ranking.

Signal output fields include:

- `facility`: synthetic sending facility
- `date`: event date from the HL7 message timestamp
- `symptom`: normalized OBX symptom value
- `message_count`: number of matching symptom observations
- `baseline_average`: historical average for the same facility and symptom
- `z_score`: explainable anomaly score
- `emergency_share`: share of records mapped to emergency encounters
- `risk_score`: combined transparent score from volume, anomaly strength, and acuity
- `signal_level`: `Low`, `Medium`, or `High`
- `explanation`: human-readable model explanation

## Whitepaper

A technical whitepaper is included in the `docs/` folder:

- `docs/HL7_Intelligence_Pipeline_Whitepaper.pdf`
- `docs/HL7_Intelligence_Pipeline_Whitepaper.docx`

## Data Privacy And Safety

This project uses synthetic HL7 messages only. It does not require or include real patient records. Patient IDs are hashed before storage, and structured logs intentionally omit patient names and raw patient identifiers.

## Testing

```bash
cd hl7-intelligence-pipeline
pytest
```

Optional linting:

```bash
ruff check .
```

## Future Improvements

- Kafka-based streaming ingestion
- PostgreSQL production deployment
- FHIR transformation support
- NLP symptom classification
- Real-time anomaly detection
- Prometheus and Grafana monitoring
- Role-based access control
- Cloud deployment on AWS

## Disclaimer

This project is an independent technical demonstration using synthetic HL7 messages and publicly documented healthcare interoperability standards. It does not contain real patient data, proprietary source code, employer-owned implementation details, internal government architecture, or production system information. The project is intended solely to demonstrate software engineering concepts in healthcare interoperability, backend processing, validation, observability, analytics, and scalable data pipeline design.
