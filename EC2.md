# EC2 deployment guide

Use Linux with Docker Engine and the Compose plugin. Run these commands from a fresh checkout. Keep the generated salt across restarts and back up the data directory privately.

```sh
umask 077
test -e .env || printf 'PATIENT_HASH_SALT=%s\n' "$(openssl rand -hex 32)" > .env
docker build -t hl7-pipeline:local .
docker compose -f compose.ec2.yaml up -d
curl -fsS http://127.0.0.1:8000/health
docker compose -f compose.ec2.yaml exec -T api python -m app.seed_demo
curl -fsS http://127.0.0.1:8000/api/anomalies
```

The API uses SQLite under ./data. The dashboard runs inside the main page. The optional seed command loads 30 days of synthetic messages once. When migrating from the older layout, remove the obsolete dashboard container and close its public port. For private access from your computer, run `sh scripts/connect_ec2.sh HOST KEY_FILE`. The script also forwards the two companion apps when they share the host.

## Optional shared demo gateway

[Gateway configuration](deploy/gateway.conf) is an Nginx HTTP configuration for the three companion deployments on one Linux host. It maps 8080 to the HL7 API, 8081 to surveillance, and 8083 to early warning. It permits GET/HEAD requests and rate-limits POST requests to the single-message and surveillance question endpoints. Single messages are limited to 16 KiB and 10 requests per minute per IP with a small burst allowance. PUBLIC_DEMO omits raw message storage for web submissions and excludes raw failures and patient fields from public API responses. Operational fields and derived analytics are shared. Never submit real patient data. Streamlit sessions remain interactive. Review ingress rules, add TLS and authentication, and keep internal ports private before sharing. Use only public or synthetic data.

## Optional generation for the two companion apps

The HL7 pipeline does not require an OpenAI key. The shared helper targets fresh v1.1.0 companion checkouts at `~/surveillance` and `~/early`, each with its EC2 Compose file copied to `compose.yaml`. Do not use it on unrelated deployments. It generates code overrides for those source versions, mounts them read-only and recreates the companion services. It expects sudo access to Docker.

```sh
install -d -m 700 "$HOME/rag-controls"
install -m 600 scripts/ec2-rag/{setup.sh,limit.py} "$HOME/rag-controls/"
bash ~/rag-controls/setup.sh check
```

Use Bash. After reviewing the overrides, run `bash ~/rag-controls/setup.sh enable` in a private terminal. The prompt reads a project key without echo and stores it outside the repositories in a mode 0600 environment file. Docker administrators can inspect container environments. Never publish expanded configurations. Use `status` to check attempts or `disable` to remove the overrides and key file. Revoke the key separately when retiring access.

Each app reserves up to 20 attempts per UTC day and three per minute, across all visitors. Failed calls count. Local embeddings, a fixed model, a request size check and a 450-token output limit constrain generation. These controls do not enforce a dollar budget. See the [deployment overview](DEPLOYMENT_SUMMARY.md).
