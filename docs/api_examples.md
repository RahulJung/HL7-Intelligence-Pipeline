# API Examples

## Health

```bash
curl http://localhost:8000/health
```

## Process One Message

```bash
curl -X POST http://localhost:8000/api/hl7/process \
  -H "Content-Type: application/json" \
  -d '{"message":"MSH|^~\\&|SYNTHETIC_HOSPITAL|FACILITY_A|PUBLIC_HEALTH_APP|RECEIVER|202605061200||ADT^A01|MSG00001|P|2.5\rPID|1||PAT12345||DOE^JOHN||19800101|M\rPV1|1|E|ER||||1234^PHYSICIAN\rOBX|1|ST|SYMPTOM||FEVER"}'
```

## Process Plain Text

```bash
curl -X POST http://localhost:8000/api/hl7/process \
  -H "Content-Type: text/plain" \
  --data-binary $'MSH|^~\\&|SYNTHETIC_HOSPITAL|FACILITY_A|PUBLIC_HEALTH_APP|RECEIVER|202605061200||ADT^A01|MSG00002|P|2.5\rPID|1||PAT12345||DOE^JOHN||19800101|M\rPV1|1|E|ER||||1234^PHYSICIAN\rOBX|1|ST|SYMPTOM||FEVER'
```

## Batch

```bash
curl -X POST http://localhost:8000/api/hl7/batch \
  -H "Content-Type: application/json" \
  -d '{"messages":["MSH|^~\\&|SYNTHETIC_HOSPITAL|FACILITY_A|PUBLIC_HEALTH_APP|RECEIVER|202605061200||ADT^A01|MSG00003|P|2.5\rPID|1||PAT12345||DOE^JOHN||19800101|M\rPV1|1|E|ER||||1234^PHYSICIAN\rOBX|1|ST|SYMPTOM||FEVER"]}'
```

## Read APIs

```bash
curl http://localhost:8000/api/messages
curl http://localhost:8000/api/messages/1
curl http://localhost:8000/api/messages/errors
curl http://localhost:8000/api/metrics/summary
curl http://localhost:8000/api/anomalies
curl http://localhost:8000/api/ml/signals
```
