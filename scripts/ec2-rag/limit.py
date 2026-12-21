import json
import os
import sqlite3
from datetime import datetime, timezone
from types import SimpleNamespace

def reserve():
    now = datetime.now(timezone.utc)
    day, minute = now.date().isoformat(), int(now.timestamp() // 60)
    with sqlite3.connect(os.environ["QUOTA_DB"]) as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("CREATE TABLE IF NOT EXISTS calls(day TEXT, minute INTEGER)")
        db.execute("DELETE FROM calls WHERE day <> ?", (day,))
        total, recent = db.execute("SELECT count(*),count(*) FILTER (WHERE minute=?) FROM calls", (minute,)).fetchone()
        if total >= int(os.environ["DAILY_LIMIT"]) or recent >= 3:
            return False
        db.execute("INSERT INTO calls VALUES (?,?)", (day, minute))
        return True

def generate(client, **args):
    if len(json.dumps(args, ensure_ascii=False).encode()) > 24000 or not reserve():
        raise RuntimeError("Request too large or demo quota reached")
    args.update(model=os.environ["DEMO_MODEL"], max_output_tokens=450, store=False)
    return client.with_options(max_retries=0, timeout=30).responses.create(**args)

def demo_answer(client, **args):
    try:
        return generate(client, **args)
    except Exception:
        return SimpleNamespace(output_text="AI unavailable or demo limit reached. See the retrieved sources below.")
