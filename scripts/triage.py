import os
import sys
import json
from openai import OpenAI

SYSTEM_PROMPT= ("You are a read-only DevOps Assistant that investigates CI test failures."
                "Given a test log, respond with: 1) a one-sentence summary of what failed,"
                "2) the most likely root cause, 3) the file and line to look at first,"
                "4) a suggested fix described in words. Be concise."
                "If the log does not contain enough information, say so instead of guessing."
                )

log_path = sys.argv[1] if len(sys.argv) > 1 else "test-output.txt"
with open(log_path) as f:
    lines = f.read().splitlines()

log = "\n".join(lines[-300:]) # only the last 300 lines

print(log[:1000], file=sys.stderr)
client = OpenAI(
    base_url="https://models.github.ai/inference",
    api_key=os.environ["GITHUB_TOKEN"],
)
response = client.chat.completions.create(
    model="openai/gpt-4.1-mini",
    max_tokens=800,
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": f"Test log:\n\n{log}"},
    ],
)

print(type(response), repr(response)[:300], file=sys.stderr)

if isinstance(response, str):
    try:
        data = json.loads(response)
        content = data["choices"][0]["message"]["content"]
    except (json.JSONDecodeError, KeyError, IndexError, TypeError):
        content = response
elif isinstance(response, dict):
    content = response["choices"][0]["message"]["content"]
else:
    content = response.choices[0].message.content

print(content)
