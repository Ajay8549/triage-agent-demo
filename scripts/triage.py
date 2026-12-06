import os
import sys
from google import genai
from google.genai import types

SYSTEM_PROMPT = (
    "You are a read-only DevOps assistant that investigates CI test failures. "
    "Given a test log, respond with: 1) a one-sentence summary of what failed, "
    "2) the most likely root cause, 3) the file and line to look at first, "
    "4) a suggested fix described in words. Be concise. "
    "If the log does not contain enough information, say so instead of guessing."
)

log_path = sys.argv[1] if len(sys.argv) > 1 else "test-output.txt"
with open(log_path) as f:
    lines = f.read().splitlines()

log = "\n".join(lines[-300:])

client = genai.Client()  # reads GEMINI_API_KEY from the environment
response = client.models.generate_content(
    model=os.environ.get("GEMINI_MODEL", "gemini-3.5-flash"),
    contents=f"Test log:\n\n{log}",
    config=types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        max_output_tokens=800,
    ),
)
print(response.text)