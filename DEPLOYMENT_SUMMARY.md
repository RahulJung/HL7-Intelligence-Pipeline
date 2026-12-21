# Public health deployment summary

December 21, 2026  •  AWS EC2  •  Public demonstration

Three applications share one Amazon Linux EC2 instance. Five containers serve three public interfaces. The HL7 workbench now includes analytics, so users can submit a synthetic message and see its effect without opening a second application.

Use only synthetic or public data. The demonstration links use unencrypted HTTP. The public IP address can change when the instance restarts.

## Applications and releases

### HL7 Intelligence Pipeline

[Workbench](http://18.222.197.233:8080/)  ·  [Analytics](http://18.222.197.233:8080/#analytics)  ·  [v1.2.0](https://github.com/RahulJung/HL7-Intelligence-Pipeline/releases/tag/v1.2.0)  ·  [Installation and testing guide](https://github.com/RahulJung/HL7-Intelligence-Pipeline/releases/download/v1.2.0/HL7-Intelligence-Pipeline-v1.2.0-Local-Guide.docx)

FastAPI processes synthetic HL7 v2 messages. Plotly charts show daily volume and counts by type and facility. Users can filter the anomaly table and inspect symptom scores. The separate Streamlit service and public port 8082 were retired.

### AI-Assisted Public Health Surveillance Platform

[Dashboard](http://18.222.197.233:8081/)  ·  [Knowledge assistant](http://18.222.197.233:8081/rag)  ·  [v1.1.0](https://github.com/RahulJung/AI-Assisted-Public-Health-Surveillance-Platform/releases/tag/v1.1.0)

A static Next.js frontend connects to an internal FastAPI service. SQLite holds simulated encounters and metrics. Chroma supports local document retrieval. The simulation produced 11,200 metric rows and 1,578 synthetic messages across 20 fictional facilities.

### Public Health Analytics and Early Warning Platform

[Early warning dashboard](http://18.222.197.233:8083/)  ·  [v1.1.0](https://github.com/RahulJung/Public-Health-Analytics-and-Early-Warning-Platform/releases/tag/v1.1.0)

Streamlit combines public CDC aggregate data and synthetic examples for trend analysis, risk scoring, forecasts and geographic views. Read-only reference documents support the question and answer features.

## Hosting and access

Docker Compose manages the four application containers. A separate Nginx gateway routes public requests to the local services. Mounted storage preserves records across container recreation. The two knowledge assistants use local retrieval and optional OpenAI generation with a limit of 20 attempted generations per app per UTC day.

## Verification and release history

### Deployment milestones

**December 18, 2026** — All three repositories published v1.0.0. The original releases remain available in GitHub history.

**December 20, 2026 (US Eastern)** — The applications went live on EC2. The v1.1.0 releases documented deployment templates and usage controls. The HL7 dashboard then moved into the main app. The port 8082 listener and firewall access were removed.

**December 21, 2026, 01:08 UTC** — The HL7 v1.2.0 release points to [commit 0a019bc](https://github.com/RahulJung/HL7-Intelligence-Pipeline/commit/0a019bc63a265aeb65c593eabc5957a3340831e9). This timestamp falls on December 20 in US Eastern time. The two companion releases remain at v1.1.0.

### What the checks established

**Clean installation.** The downloaded HL7 ZIP was installed in a fresh Python 3.12 environment on macOS. All 12 tests passed. The local server returned UP. Windows and Linux installation instructions were included but were not independently run.

**Repeatable test data.** The first seed run added 584 messages over 30 days. Of those, 581 succeeded and three intentionally failed validation. A second run added zero records. Two of the 90 facility-day observations exceeded the anomaly threshold. Public submissions change the live totals.

**Public workbench.** A single synthetic message succeeded through both the API and the browser form. The gateway rejected a batch with HTTP 403 and an oversized request with HTTP 413. It allows 16 KiB per message and limits each IP to 10 submissions per minute with a small burst allowance.

**Privacy and availability.** The public HL7 configuration discards raw web submissions and filters patient fields from message responses. Operational fields and derived analytics remain visible. All three public health endpoints returned HTTP 200 on December 21.

### Remaining work

Before broader use, add HTTPS, review access controls, verify backup recovery and test concurrent traffic. These checks establish point-in-time operation. They do not measure sustained availability, clinical accuracy, independent adoption or health outcomes.

[Download this summary in Word](docs/DEPLOYMENT_SUMMARY.docx) · [EC2 configuration](EC2.md)
