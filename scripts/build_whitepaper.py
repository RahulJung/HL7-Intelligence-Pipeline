from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT = PROJECT_ROOT / "docs" / "HL7_Intelligence_Pipeline_Whitepaper.docx"

BLUE = RGBColor(46, 116, 181)
DARK_BLUE = RGBColor(31, 77, 120)
INK = RGBColor(20, 39, 46)
MUTED = RGBColor(93, 110, 116)
FILL = "F2F4F7"
CALLOUT = "EAF5F2"


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin, value in {"top": top, "start": start, "bottom": bottom, "end": end}.items():
        node = tc_mar.find(qn(f"w:{margin}"))
        if node is None:
            node = OxmlElement(f"w:{margin}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_width(table, widths: list[float]) -> None:
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    for row in table.rows:
        for idx, width in enumerate(widths):
            row.cells[idx].width = Inches(width)
            set_cell_margins(row.cells[idx])
            row.cells[idx].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def add_paragraph(doc: Document, text: str, style: str | None = None, bold: bool = False) -> None:
    paragraph = doc.add_paragraph(style=style)
    run = paragraph.add_run(text)
    run.bold = bold


def add_bullets(doc: Document, items: list[str]) -> None:
    for item in items:
        paragraph = doc.add_paragraph(style="List Bullet")
        paragraph.add_run(item)


def add_callout(doc: Document, label: str, body: str) -> None:
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    set_table_width(table, [6.5])
    cell = table.cell(0, 0)
    set_cell_shading(cell, CALLOUT)
    paragraph = cell.paragraphs[0]
    run = paragraph.add_run(label)
    run.bold = True
    run.font.color.rgb = DARK_BLUE
    paragraph.add_run(f" {body}")
    doc.add_paragraph()


def add_key_value_table(doc: Document, rows: list[tuple[str, str]]) -> None:
    table = doc.add_table(rows=1, cols=2)
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    hdr[0].text = "Area"
    hdr[1].text = "Implementation"
    for cell in hdr:
        set_cell_shading(cell, FILL)
        for paragraph in cell.paragraphs:
            for run in paragraph.runs:
                run.bold = True
    for label, value in rows:
        cells = table.add_row().cells
        cells[0].text = label
        cells[1].text = value
    set_table_width(table, [1.7, 4.8])
    doc.add_paragraph()


def configure_document(doc: Document) -> None:
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.font.color.rgb = INK
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.1

    for name, size, color, before, after in [
        ("Title", 24, INK, 0, 8),
        ("Subtitle", 13, MUTED, 0, 18),
        ("Heading 1", 16, BLUE, 16, 8),
        ("Heading 2", 13, BLUE, 12, 6),
        ("Heading 3", 12, DARK_BLUE, 8, 4),
    ]:
        style = styles[name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.color.rgb = color
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)

    footer = section.footer.paragraphs[0]
    footer.text = "HL7 Intelligence Pipeline Whitepaper"
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for run in footer.runs:
        run.font.size = Pt(9)
        run.font.color.rgb = MUTED


def build_whitepaper() -> None:
    doc = Document()
    configure_document(doc)

    title = doc.add_paragraph(style="Title")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.add_run("HL7 Intelligence Pipeline")
    subtitle = doc.add_paragraph(style="Subtitle")
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.add_run("A Synthetic Healthcare Interoperability, Analytics, and AI/ML Signal Detection Platform")

    meta = doc.add_table(rows=4, cols=2)
    meta.style = "Table Grid"
    metadata = [
        ("Project type", "Public portfolio technical demonstration"),
        ("Data posture", "Synthetic HL7 messages only; no real patient data"),
        ("Core stack", "Python 3.12, FastAPI, SQLAlchemy, SQLite, Pandas, Streamlit, Docker"),
        ("Document status", "Technical whitepaper"),
    ]
    for row, (label, value) in zip(meta.rows, metadata, strict=True):
        row.cells[0].text = label
        row.cells[1].text = value
        set_cell_shading(row.cells[0], FILL)
    set_table_width(meta, [1.8, 4.7])

    add_callout(
        doc,
        "Executive summary:",
        "HL7 Intelligence Pipeline demonstrates how synthetic HL7 v2 messages can be received, parsed, validated, transformed, persisted, monitored, analyzed, and converted into AI-ready public health signal features without using private data or proprietary architecture.",
    )

    doc.add_heading("1. Purpose and Scope", level=1)
    add_paragraph(
        doc,
        "The project is designed to showcase end-to-end backend engineering in a healthcare interoperability context. It uses synthetic HL7 v2 messages to demonstrate ingestion, validation, transformation, persistence, observability, analytics, and explainable AI/ML signal detection.",
    )
    add_bullets(
        doc,
        [
            "Receives synthetic HL7 v2 messages through FastAPI endpoints.",
            "Parses MSH, PID, PV1, and OBX fields using a dedicated parser service.",
            "Validates required segments and fields before persistence.",
            "Hashes patient identifiers before storage to demonstrate privacy-aware engineering.",
            "Routes invalid messages into a dead-letter store with error reason and latency.",
            "Creates analytics-ready records for metrics, anomaly detection, and signal scoring.",
        ],
    )

    doc.add_page_break()
    doc.add_heading("2. System Architecture", level=1)
    add_paragraph(
        doc,
        "The application follows a service-oriented modular design. The API layer delegates parsing, validation, transformation, persistence, metrics, anomaly detection, and signal detection to separate services. This keeps behavior testable and easy to extend.",
    )
    add_key_value_table(
        doc,
        [
            ("Ingestion API", "FastAPI endpoints accept JSON or plain-text HL7 messages for single-message and batch processing."),
            ("Parser service", "Normalizes pasted HL7 text, parses segments, and extracts control ID, message type, facility, patient, encounter, and observation fields."),
            ("Validation service", "Requires MSH, PID, PV1, control ID, message type, sending facility, and timestamp."),
            ("Transformation service", "Normalizes gender, encounter class, timestamps, birth year, and patient ID hash."),
            ("Persistence layer", "SQLAlchemy models store processed messages, observations, and failed messages."),
            ("Analytics services", "Metrics, anomaly detection, and AI/ML signal scoring expose explainable outputs through APIs and UI."),
        ],
    )

    doc.add_heading("3. Data Flow", level=1)
    add_bullets(
        doc,
        [
            "Synthetic HL7 message enters the API.",
            "Parser converts raw segment text into structured fields.",
            "Validator checks required segments and required message metadata.",
            "Invalid messages are stored in the failed_messages table with an error reason.",
            "Valid messages are transformed and stored in processed_messages and observations.",
            "Metrics summarize operational health and distribution patterns.",
            "Signal detection scores symptom activity by facility and date.",
        ],
    )

    doc.add_page_break()
    doc.add_heading("4. AI/ML Signal Detection", level=1)
    add_paragraph(
        doc,
        "The AI/ML use case is explainable public health signal detection from synthetic HL7 event streams. The current implementation intentionally avoids opaque modeling and instead builds a transparent feature pipeline that can be inspected, tested, and extended.",
    )
    add_key_value_table(
        doc,
        [
            ("Feature source", "OBX symptom observations, message timestamp, sending facility, and normalized encounter class."),
            ("Aggregation level", "Facility, date, and symptom."),
            ("Baseline", "Average daily symptom count for the same facility and symptom."),
            ("Anomaly metric", "Z-score based on observed daily count compared with baseline distribution."),
            ("Acuity signal", "Emergency encounter share for the grouped symptom events."),
            ("Risk score", "Transparent score combining volume, positive z-score contribution, and emergency encounter share."),
            ("Output", "Risk score, signal level, and plain-language explanation."),
        ],
    )
    add_callout(
        doc,
        "Why explainability matters:",
        "A surveillance workflow should make it clear why a signal was raised. This implementation returns the count, baseline, z-score, acuity contribution, and explanation rather than only a black-box classification.",
    )

    doc.add_heading("5. API and UI Surfaces", level=1)
    add_key_value_table(
        doc,
        [
            ("Landing UI", "Built-in browser interface at / with live message submission, metrics, recent messages, failed messages, and AI/ML signal detection."),
            ("Streamlit dashboard", "Dashboard for metrics, charts, failed messages, anomaly output, and signal detection."),
            ("Processing API", "POST /api/hl7/process and POST /api/hl7/batch."),
            ("Metrics API", "GET /api/metrics/summary."),
            ("Anomaly API", "GET /api/anomalies."),
            ("Signal API", "GET /api/ml/signals."),
        ],
    )

    doc.add_heading("6. Privacy and Safety Posture", level=1)
    add_paragraph(
        doc,
        "The project is synthetic-data-only and does not include real patient data. Even with synthetic input, patient identifiers are hashed before storage to demonstrate privacy-aware engineering. Structured logs avoid patient names and raw patient identifiers.",
    )
    add_bullets(
        doc,
        [
            "No real patient data is required or included.",
            "No proprietary source code, private logs, employer-owned implementation details, internal architecture, or production information is included.",
            "Synthetic patient IDs are hashed with a configurable salt.",
            "Dead-letter records support debugging without crashing the ingestion service.",
        ],
    )

    doc.add_heading("7. Engineering Quality", level=1)
    add_bullets(
        doc,
        [
            "Modular service boundaries keep parsing, validation, transformation, processing, metrics, and signal detection independently testable.",
            "Pytest coverage validates parser behavior, missing-segment failures, normalization, hashing, processing, failed-message persistence, and signal scoring.",
            "Ruff linting enforces code quality.",
            "Docker and Docker Compose support reproducible local execution.",
            "SQLite is the default database, with PostgreSQL-ready configuration documented.",
        ],
    )

    doc.add_heading("8. Roadmap", level=1)
    add_bullets(
        doc,
        [
            "Kafka-based streaming ingestion for event-driven processing.",
            "PostgreSQL deployment with migrations and richer indexing.",
            "FHIR transformation support for downstream interoperability.",
            "NLP symptom classification for free-text observations.",
            "Real-time anomaly detection and alerting.",
            "Prometheus and Grafana monitoring.",
            "Role-based access control for protected environments.",
            "Cloud deployment on AWS.",
        ],
    )

    doc.add_heading("Disclaimer", level=1)
    add_paragraph(
        doc,
        "This project is an independent technical demonstration using synthetic HL7 messages and publicly documented healthcare interoperability standards. It does not contain real patient data, proprietary source code, employer-owned implementation details, internal government architecture, or production system information. The project is intended solely to demonstrate software engineering concepts in healthcare interoperability, backend processing, validation, observability, analytics, and scalable data pipeline design.",
    )

    doc.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    build_whitepaper()
