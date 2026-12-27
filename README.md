# triage-agent-demo

A small Flask app with a complete CI/CD pipeline on GitHub Actions, plus two read-only AI agents:

- **Failure triage agent.** When tests fail on a pull request, it reads the test log, asks Gemini what went wrong, and posts a plain-English diagnosis as a PR comment.
- **Stage report agent.** At the end of every run, it builds a table of each stage's result and duration, adds a short AI-written summary, and publishes it to the run summary (and to the PR when there is one).

The agents never commit, merge or deploy. They only read and report.

![CI](https://github.com/Ajay8549/triage-agent-demo/actions/workflows/ci.yml/badge.svg)

## Pipeline

```mermaid
flowchart LR
    PR[Pull request] --> T[test]
    T -- fails --> TR[triage agent<br/>comments on PR]
    PUSH[Merge to main] --> T2[test]
    T2 --> DS[deploy-staging<br/>Render deploy hook]
    DS --> SM[smoke-test<br/>/version == commit SHA]
    SM --> AP{{Manual approval<br/>production environment}}
    AP --> DP[deploy-prod<br/>Render deploy hook]
    T --> R[report agent]
    DP --> R
```

| Stage | Runs on | What it does |
| --- | --- | --- |
| test | pull request, push to main | Installs dependencies, runs pytest, uploads the log as an artifact |
| triage | pull request, only when tests fail | Sends the log to Gemini and comments the diagnosis on the PR |
| deploy-staging | push to main | Calls the staging deploy hook on Render |
| smoke-test | push to main | Polls `/version` until staging reports the commit that triggered the run |
| deploy-prod | push to main | Waits for manual approval, then calls the production deploy hook |
| report | always | Builds the stage table and AI summary |

## Tech

- Python 3.12, Flask, gunicorn, pytest
- Docker
- GitHub Actions
- Render (free web services) for staging and production
- Google Gemini API (free tier) for the agents

## Endpoints

| Route | Returns |
| --- | --- |
| `/health` | `{"status": "ok"}` |
| `/version` | `{"commit": "<git sha>"}` from Render's `RENDER_GIT_COMMIT` |
| `/add/<a>/<b>` | `{"result": a + b}` |

## Run locally

```
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest
```

Try the triage script against a saved failing log:

```
pip install google-genai
export GEMINI_API_KEY="your-key"
python scripts/triage.py test-output.txt
```

## Setup for your own copy

1. Fork or clone the repo.
2. Create two Render web services (staging and production) from the Dockerfile and turn Auto-Deploy off on both.
3. Add repository secrets: `GEMINI_API_KEY`, `RENDER_STAGING_HOOK`, `RENDER_PROD_HOOK`.
4. Add repository variables: `STAGING_URL`, `PROD_URL`.
5. Create a GitHub environment named `production` with a required reviewer.

## Design decisions

- **Agents are read-only.** The triage and report jobs have the minimum permissions they need and no deploy access.
- **Numbers are computed in code.** The report agent calculates durations in Python and gives the model only the finished table, so the model cannot get the arithmetic wrong. If the model call fails, the table is still published.
- **A deploy is verified by commit, not by health.** `/health` can be answered by the old version during a rollout, so the smoke test waits for `/version` to match `github.sha`.
- **Secrets and variables are separate.** Deploy hooks and API keys are secrets. Public URLs are variables.
- **Failures are visible.** The pipeline fails loudly on a bad API response instead of posting a made-up answer.

## Limitations

- Render free services sleep after inactivity, so the first request after a pause is slow and the smoke test retries for several minutes.
- The free tier is for learning and demos, not real traffic.
- Pull requests from forks skip the agents, because repository secrets are not available to them.

## Ideas for next steps

- Build the image in the pipeline and push it to GitHub Container Registry instead of letting Render build it.
- Add an AI code review job for pull request diffs.
- Send the pipeline report to Slack or email.
- Track how often the triage agent's diagnosis was correct.

## Screenshots

Add these before sharing the repo:

- A failing pull request with the triage agent's comment
- The pipeline report on a run's Summary page
- The production approval gate waiting for a reviewer