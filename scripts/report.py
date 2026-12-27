import json
import os
import sys
from datetime import datetime

from google import genai
from google.genai import types

ICONS = {"success": "✅", "failure": "❌", "skipped": "⏭️", "cancelled": "🚫"}

def parse(ts):
    return datetime.fromisoformat(ts.replace("Z", "+00:00")) if ts else None

with open(sys.argv[1]) as f:
    jobs = json.load(f)["jobs"]

rows = []
for job in jobs:
    if job["name"] == "report": # skip this job itself
        continue
    result = job.get("conclusion") or job["status"]
    start, end = parse(job.get("started_at")), parse(job.get("completed_at"))
    if result == "skipped" or not (start and end):
        duration = "-"
    else:
        secs = int((end - start).total_seconds())
        duration = f"{secs // 60}m {secs % 60}s"
    rows.append((job["name"], result, duration))
table = "| stage | Result | Duration |\n|-------|--------|----------|\n"
table += "\n".join(
                f"| {name} | {ICONS.get(result, '')} {result} | {duration} |" for name, result, duration in rows)

summary = ""
try: 
    client = genai.Client() # reads gemini credentials
    response = client.models.generate_content(
        model=os.environ.get("GEMINI_MODEL") or "gemini-3.5-flash",
        contents=f"Pipeline results:\n\n{table}",
        config=types.GenerateContentConfig(
            system_instruction=(
                "You summarize CI/CD pipeline runs for a DevOps engineer. "
                "In 2 to 3 sentences, state the overall outcome, name any failed "
                "stage, and name the slowest stage. Note that a deploy-prod "
                "duration includes the wait for manual approval. Use only the "
                "facts in the table and do not invent causes."
            ),
            max_output_tokens=300,
        ),
    )
    summary = response.text
except Exception as exc:
    print(f"AI summary unavailable: {exc}", file=sys.stderr)

print("## Pipeline report\n")
print(table)
if summary:
    print(f"\n**Summary:** {summary}")

