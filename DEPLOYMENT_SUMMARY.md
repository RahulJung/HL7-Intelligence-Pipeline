# Public health deployment overview

## Public demonstrations

Three public demonstrations share one Amazon EC2 instance. After consolidation, five containers serve three public interfaces. The HL7 dashboard shares the main FastAPI service. The deployment demonstrates integration of healthcare message processing, public health analytics, and document retrieval under a constrained computing budget. The evidence covers technical implementation and point-in-time availability. It establishes neither sustained availability nor adoption by healthcare organizations, clinical validation, or public health outcomes.

| Application | Public interface at verification | Demonstrated function |
|---|---|---|
| HL7 Intelligence Pipeline | [Message processing interface](http://18.222.197.233:8080/) and [analytics dashboard](http://18.222.197.233:8080/#analytics) | FastAPI services for synthetic HL7 v2 parsing, validation, identifier hashing, failed-message storage, metrics, anomaly detection and symptom scoring. The main page includes volume charts and an anomaly table. Anyone can submit a single synthetic message. Batch submissions are blocked. |
| AI-Assisted Public Health Surveillance Platform | [Application](http://18.222.197.233:8081/) and [RAG assistant](http://18.222.197.233:8081/rag) | Synthetic encounters and surveillance metrics, interactive dashboards, and retrieval-augmented generation (RAG) over a local knowledge base. |
| Public Health Analytics and Early Warning Platform | [Public Syndromic Surveillance Platform](http://18.222.197.233:8083/) | Streamlit interface for CDC public aggregate data and synthetic records, risk scoring, forecasting, geospatial views and document-assisted analysis. |

These links use an EC2 public IPv4 address and unencrypted HTTP. The address may change on stop/start. Use only synthetic or public information. A reachable page does not establish that every interactive control works.


## Deployment design

The three demonstrations share a small Linux EC2 instance. Docker Compose runs the application services. A separate Nginx gateway routes requests to loopback ports and restricts writes to the API services. SQLite and bind mounts preserve demo data across container recreation.

- [HL7 deployment guide](EC2.md)
- [Surveillance deployment guide](https://github.com/RahulJung/AI-Assisted-Public-Health-Surveillance-Platform/blob/v1.1.0/EC2.md)
- [Early warning deployment guide](https://github.com/RahulJung/Public-Health-Analytics-and-Early-Warning-Platform/blob/v1.1.0/EC2.md)

## Verification and limitations

The deployment checks covered page availability, health endpoints, synthetic record counts, document retrieval and simulated API quota enforcement. The surveillance simulation generated 11,200 metric rows and 1,578 synthetic messages across 20 simulated facilities. These figures describe test data. No sustained load, model accuracy, clinical effectiveness or external adoption was measured.

The consolidated HL7 image was built on EC2. The initial seed processed 584 synthetic messages across 30 days, including 581 successful records and three deliberately invalid examples. Two facility-day counts crossed the anomaly threshold. These are starting counts and will change with public submissions. The public single-message endpoint and browser form were tested successfully. Production deployments should add TLS, access controls, independent backups and monitoring.
