# EC2 deployment guide

Use Linux with Docker Engine and the Compose plugin. Run these commands from a fresh checkout. Keep the generated salt across restarts and back up the data directory privately.

```sh
umask 077
test -e .env || printf 'PATIENT_HASH_SALT=%s\n' "$(openssl rand -hex 32)" > .env
docker build -t hl7-pipeline:local .
docker compose -f compose.ec2.yaml up -d
curl -fsS http://127.0.0.1:8000/health
curl -fsS http://127.0.0.1:8501/_stcore/health
```

The API uses SQLite under ./data. The dashboard connects to the API by Compose service name. For private access from your computer, run `sh scripts/connect_ec2.sh HOST KEY_FILE`. The script also forwards the two companion apps when they share the host.

## Optional shared demo gateway

[Gateway configuration](deploy/gateway.conf) is an Nginx HTTP configuration for the three companion deployments on one Linux host. It maps 8080 to the HL7 API, 8081 to surveillance, 8082 to the HL7 dashboard and 8083 to early warning. It permits public GET/HEAD calls to the API services and rate-limits the one allowed question POST. Streamlit sessions remain interactive. Review ingress rules, add TLS and authentication, and keep internal ports private before sharing. Use only public or synthetic data.

## Optional generation for the two companion apps

The HL7 pipeline does not require an OpenAI key. The shared helper targets fresh v1.1.0 companion checkouts at `~/surveillance` and `~/early`, each with its EC2 Compose file copied to `compose.yaml`. Do not use it on unrelated deployments. It generates code overrides for those source versions, mounts them read-only and recreates the companion services. It expects sudo access to Docker.

```sh
install -d -m 700 "$HOME/rag-controls"
install -m 600 scripts/ec2-rag/{setup.sh,limit.py} "$HOME/rag-controls/"
bash ~/rag-controls/setup.sh check
```

Use Bash. After reviewing the overrides, run `bash ~/rag-controls/setup.sh enable` in a private terminal. The prompt reads a project key without echo and stores it outside the repositories in a mode 0600 environment file. Docker administrators can inspect container environments. Never publish expanded configurations. Use `status` to check attempts or `disable` to remove the overrides and key file. Revoke the key separately when retiring access.

Each app reserves up to 20 attempts per UTC day and three per minute, across all visitors. Failed calls count. Local embeddings, a fixed model, a request size check and a 450-token output limit constrain generation. These controls do not enforce a dollar budget. See the [deployment overview](DEPLOYMENT_SUMMARY.md).
