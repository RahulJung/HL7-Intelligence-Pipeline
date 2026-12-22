# HL7 Intelligence Pipeline

When a hospital sends more messages than usual, which records pass validation and which symptoms account for the increase? Follow a synthetic HL7 v2 message from submission to the facility chart, then inspect the observations behind a flagged day.

#### Link to the platform: [Open the live workbench](http://18.222.197.233:8080/#try-it)
#### GitHub Repo : [GitHub repository](https://github.com/RahulJung/HL7-Intelligence-Pipeline)
#### Public Reviewer Guide: [v1.2.0 reviewer guide (Word)](docs/Public_Health_Platforms_Reviewer_Guide.docx)
#### Local Installation Guide: [v1.2.0 installation guide (Word)](docs/HL7-Intelligence-Pipeline-v1.2.0-Local-Guide.docx)
#### Technical Whitepaper: [Technical white paper (PDF)](docs/HL7_Intelligence_Pipeline_Whitepaper.pdf) 
#### Technical Whitepaper: [White paper (Word)](docs/HL7_Intelligence_Pipeline_Whitepaper.docx)

> [!IMPORTANT]
> Use synthetic data only. The shared demo runs over public HTTP and its address may change. Never submit patient information, personal identifiers, confidential records or credentials. Local configurations can retain raw messages even when the structured patient ID is hashed.

## [v1.2.0](https://github.com/RahulJung/HL7-Intelligence-Pipeline/releases/tag/v1.2.0)

**[Download the v1.2.0 source ZIP](https://github.com/RahulJung/HL7-Intelligence-Pipeline/archive/refs/tags/v1.2.0.zip)** · **[v1.2.0 installation guide (Word)](docs/HL7-Intelligence-Pipeline-v1.2.0-Local-Guide.docx)**

The HL7 workbench and analytics dashboard now run in one FastAPI application. Submit a synthetic message, trace its control ID, and compare daily volumes by facility without starting a separate Streamlit server.

[Full changelog since v1.1.0](https://github.com/RahulJung/HL7-Intelligence-Pipeline/compare/v1.1.0...v1.2.0)

## Live demonstration

Allow about five minutes for the three exercises on page 2 of the [independent reviewer guide](docs/Public_Health_Platforms_Reviewer_Guide.docx). The public gateway accepts individual messages and blocks batch submissions.

| Open a module | What to try | What to check |
|---|---|---|
| [Workbench](http://18.222.197.233:8080/#try-it) | Click **Reset sample**, then **Process message**. Remove the `PV1` line and submit again. | Find the first control ID in recent messages. The second submission should report a missing segment. |
| [Operational analytics](http://18.222.197.233:8080/#analytics) | Select `DEMO_NORTH`, then `DEMO_WEST`. Clear **Flagged days only**. | Compare the December 7 and December 16 peaks with surrounding days. |
| [Statistical signal detection](http://18.222.197.233:8080/#signals) | Find a high-scoring fever signal for one of those facilities. | Compare the observation count and emergency share with the explanation. |

## Contents

- [Research question and scope](#research-question-and-scope) · [Architecture](#architecture) · [Synthetic data](#synthetic-data)
- [Detection and evaluation](#detection-and-evaluation) · [Local setup](#local-setup) · [Testing](#testing)
- [API reference](#api-reference) · [AWS deployment](#aws-deployment) · [Future work and research directions](#future-work-and-research-directions) · [Related research](#related-research-and-development)

## Research question and scope

Can a reviewer trace a change in daily message volume back to accepted encounters and separate it from validation failures?

The parser reads admission, discharge and transfer (ADT) messages and optional observation (OBX) segments. Validation checks for `MSH`, `PID` and `PV1`, plus a control ID, message type, sending facility and timestamp. Failed submissions appear in operational metrics and a separate error table. Only accepted messages contribute to daily volume.

These checks cover a subset of HL7 v2. The synthetic examples illustrate reporting patterns and cannot establish disease incidence or clinical risk.

### Public health significance

A drop in accepted messages can reflect a broken feed even when encounter volume stays constant. Compare validation failures with accepted counts before interpreting a facility trend. The control ID gives reviewers a way to trace an individual submission through that check.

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
    G --> K[Statistical Signal Detection]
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

## Synthetic data

The [demo generator](app/seed_demo.py) covers November 20 through December 19, 2026. Each fictional facility normally sends four to eight messages per day. Two days contain 25 emergency encounters each, all with fever observations. Three deliberately invalid messages exercise the failure path.

### Sample HL7 message

```text
MSH|^~\&|SYNTHETIC_HOSPITAL|FACILITY_A|PUBLIC_HEALTH_APP|RECEIVER|202605061200||ADT^A01|MSG00001|P|2.5
PID|1||PAT12345||DOE^JOHN||19800101|M
PV1|1|E|ER||||1234^PHYSICIAN
OBX|1|ST|SYMPTOM||FEVER
```

## Detection and evaluation

[Volume detection](app/services/anomaly_detection.py) compares each daily count with the mean for that facility and flags z-scores above 2. The baseline includes the day being scored. A constant series receives a z-score of zero.

[Symptom scoring](app/services/signal_detection.py) groups observations by facility, date and symptom. Each observation adds eight points up to 35. Each positive standard deviation adds 25 points up to 45. Emergency encounters contribute up to 20 points in proportion to their share. The rounded score is low below 40, medium from 40 to 69 and high from 70 onward.

### How to read a signal score

A facility reporting five fever observations with a z-score of 1 and two emergency encounters earns 35 volume points, 25 deviation points and 8 emergency points. The total of **68** falls in the Medium band. The score ranks signals for review and has no probability interpretation.

The dashboard’s **Model explanation** panel displays a fixed sentence populated with the highest-ranked signal’s symptom, facility, count, z-score and emergency share. Despite the historical `/api/ml/signals` route name, the calculation uses fixed rules and descriptive statistics. No trained model or language model generates the score or text.

### Reproducible checks and limitations

On a freshly seeded database, check for 25 messages at `DEMO_NORTH` on December 7 and `DEMO_WEST` on December 16. Compare both with `DEMO_CENTRAL`, which has no injected spike. Shared demo counts can change with submissions. This exercise checks known inputs and provides no estimate of real-world detection accuracy.

The baseline uses observed dates, including the date under review. Missing days can therefore disappear from the comparison, and a spike can raise its own baseline.

For a validation benchmark, prepare labeled valid and malformed messages, vary one required field at a time and count false acceptances and false rejections. For a throughput benchmark, record the database, hardware, concurrency and input mix alongside messages per second and 95th-percentile latency. These are proposed measurements.

## Local setup

From the extracted release or repository root, use Python 3.12 and SQLite for a local run.

### Native installation

The native server uses port 18090. Docker and the curl examples below use port 8000. For native testing, replace localhost:8000 with 127.0.0.1:18090 in those examples.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m app.seed_demo
python -m uvicorn app.main:app --host 127.0.0.1 --port 18090
```

The API will be available at `http://127.0.0.1:18090`.

The built-in landing UI will be available at `http://127.0.0.1:18090/`. It includes an explanation of the pipeline, a synthetic HL7 submission form, live metrics, recent processed messages, failed-message visibility, and statistical signal scores.

### Integrated analytics

Open [Analytics](http://127.0.0.1:18090/#analytics) on the main page. Inspect the daily volume chart by facility, hover over chart points for counts, and clear **Flagged days only** to view all facility-day observations. A red point marks a day when at least one selected facility exceeded its volume threshold.

To seed Docker, run `docker compose exec -T api python -m app.seed_demo` inside a running Compose deployment. Repeating it skips existing demo records.

### Docker Compose

```bash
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

## Testing

Run `python -m pytest -q` from the project root. To generate additional sample files, run `python scripts/generate_synthetic_hl7.py`. For linting, run `ruff check .`.

## API reference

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

### Example requests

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

See [API examples](docs/api_examples.md) for additional requests.

## AWS deployment

The [EC2 guide](EC2.md) describes the gateway and deployment configuration. The [deployment summary](DEPLOYMENT_SUMMARY.md) is also available in [Word](docs/DEPLOYMENT_SUMMARY.docx).

## Future work and research directions

- Compare the current baseline with a rolling baseline that uses only prior days. Measure false alarms and detection delays against labeled synthetic spikes.
- Simulate duplicate messages and delayed batches to test whether reporting artifacts can be distinguished from changes in encounter volume.
- Map encounters and observations to FHIR resources and test which fields survive a round trip.

## Related research and development

These projects explore complementary stages of public health surveillance. Each runs independently. The links describe research topics and do not imply a shared data feed.

| Companion project | What to explore |
|---|---|
| [AI-Assisted Public Health Surveillance Platform](https://github.com/RahulJung/AI-Assisted-Public-Health-Surveillance-Platform) | Compare competing explanations for simulated alerts using model flags, reporting delays and source excerpts. |
| [Public Syndromic Surveillance Platform](https://github.com/RahulJung/Public-Health-Analytics-and-Early-Warning-Platform) | Compare state-level emergency department trends using public CDC aggregates and synthetic examples. |

## References and license

See the [architecture notes](docs/architecture.md) and [technical white paper](docs/HL7_Intelligence_Pipeline_Whitepaper.pdf) for design details. This independent synthetic-data demonstration is distributed under the [MIT License](LICENSE).
