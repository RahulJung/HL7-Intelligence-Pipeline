#!/bin/bash
set -euo pipefail
set +x
umask 077
cd "$(dirname "$0")"
base=$PWD
[[ $base == "$HOME/rag-controls" ]] || { echo "Copy setup.sh and limit.py into ~/rag-controls first"; exit 1; }
chmod 700 "$base"
mode=${1:-enable}
case "$mode" in
  enable|check|disable|status) ;;
  *) exit 2;;
esac
if [[ $mode == status ]]; then
  for app in surveillance early; do
    echo "$app"
    (cd "$HOME/$app"; sudo docker compose exec -T "$([[ $app == early ]] && echo early || echo backend)" python -c 'import os,sqlite3,datetime
print("Key configured:",bool(os.getenv("OPENAI_API_KEY")))
if os.getenv("QUOTA_DB"):
 db=sqlite3.connect(os.environ["QUOTA_DB"])
 count=db.execute("SELECT count(*) FROM calls WHERE day=date(?)",("now",)).fetchone()[0] if db.execute("SELECT name FROM sqlite_master WHERE name=?",("calls",)).fetchone() else 0
 print("Attempts today UTC:",count,"of",os.environ["DAILY_LIMIT"])')
  done
  exit
fi
if [[ $mode == disable ]]; then
  for app in early surveillance; do
    cd "$HOME/$app"
    if grep -qs '^# demo-rag$' compose.override.yaml; then
      mv compose.override.yaml "$base/$app.disabled"
    fi
    sudo docker compose up -d
  done
  rm -f "$base/key.env"
  exit
fi
python3 - <<'PY'
from pathlib import Path
def patch(source,dest,replacements):
    text=(Path.home()/source).read_text()
    for old,new in replacements:
        assert text.count(old)==1,old
        text=text.replace(old,new)
    text+='\n'
    compile(text,dest,'exec')
    Path(dest).write_text(text)
patch('surveillance/backend/app/services/rag.py','rag.py',[
 ('import chromadb','import chromadb\nfrom demo_limit import demo_answer'),
 ('def uses_openai_embeddings(self) -> bool:', 'def uses_openai_embeddings(self) -> bool:\n        return False'),
 ('self.openai_client.responses.create(', 'demo_answer(self.openai_client,')])
patch('early/src/rag_assistant.py','rag_assistant.py',[
 ('import os\n','import os\nfrom demo_limit import generate\n'),
 ('client.responses.create(', 'generate(client,'),
 ('metadata["llm_error"] = str(exc)','metadata["llm_error"] = "AI unavailable or limit reached. Showing local results."')])
patch('early/app.py','app.py', [('llm_model = st.text_input("LLM Model", value=cfg["model"].get("rag_model", "gpt-4.1-mini"))','llm_model = "gpt-4.1-mini"')])
PY
for app in surveillance early; do
  file="$HOME/$app/compose.override.yaml"
  if [[ -e $file ]] && ! grep -qs '^# demo-rag$' "$file"; then echo "Existing override: $file"; exit 1; fi
  service=backend; model=gpt-4o-mini; data=/data; src=rag.py; dest=app/services/rag.py
  if [[ $app == early ]]; then
    service=early; model=gpt-4.1-mini; data=/app/data; src=rag_assistant.py; dest=src/rag_assistant.py
  fi
  cat > "$app.yaml" <<EOF
# demo-rag
services:
  $service:
    env_file: ["$base/key.env"]
    environment:
      RAG_PROVIDER: openai
      DEMO_MODEL: $model
      DAILY_LIMIT: "20"
      QUOTA_DB: $data/demo-quota.sqlite
    volumes:
      - $base/limit.py:/app/demo_limit.py:ro
      - $base/$src:/app/$dest:ro
EOF
  if [[ $app == early ]]; then echo "      - $base/app.py:/app/app.py:ro" >> "$app.yaml"; fi
  touch key.env
  chmod 600 key.env
  sudo docker compose -f "$HOME/$app/compose.yaml" -f "$app.yaml" config -q
done
[[ $mode == check ]] && exit 0
read -rsp 'Paste your OpenAI project key and press Enter: ' key
echo
[[ $key =~ ^sk-[a-zA-Z0-9_-]+$ ]] || { echo "Invalid key format"; exit 1; }
printf 'OPENAI_API_KEY=%s\n' "$key" > key.env
unset key
for app in surveillance early; do
  cp "$base/$app.yaml" "$HOME/$app/compose.override.yaml"
  (cd "$HOME/$app"; sudo docker compose up -d --force-recreate)
done
