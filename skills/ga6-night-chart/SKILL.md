---
name: ga6-night-chart
description: Check, explain and operate the GA6 "chart without a CSV" watcher (GitHub Actions + Pages dashboard) in repo 24f2008896/ga6-night-chart. Use for watcher status, logs, runs, credentials (GA6_QUERY or OPENROUTER_API_KEY), dashboard issues, and operating guidance.
---

# GA6 night chart — watcher operations

An unattended agent that polls the GA6 chart status **every 30 seconds** on GitHub Actions,
extracts the revenue values with headless Chromium when the chart opens, publishes
`report.json` in a public repo, and submits the commit permalink to the grader.

| Fact | Value |
|---|---|
| Repo | `24f2008896/ga6-night-chart` |
| Dashboard | https://atul1226.in/ga6-night-chart/ |
| Grader base | `https://exam.sanand.workers.dev` |
| Question | `q-night-chart-server` (GA6, closes 2026-12-20 23:59:59 IST) |
| Poll interval | 30 s (`CHECK_SECONDS=30`) — do not change |
| Job length | 5 h 55 m (`POLL_SECONDS=21300`) |
| Cron | `0 */4 * * *` + concurrency `ga6-watch` |
| Watchdog | every 30 min, re-dispatches if status older than 35 min |

## First step for any request: run the health check

```bash
bash check.sh
```

If the repo is not cloned, fetch and run it directly:

```bash
curl -fsSL https://raw.githubusercontent.com/24f2008896/ga6-night-chart/main/check.sh | bash
```

It prints: question-window countdown, published `status.json` (updated/age/active/score/note),
log tail + error scan + measured 30 s cadence, dashboard HTTP codes, watcher runs, watchdog runs,
Pages build, secret names, and a **HEALTHY / NEEDS ATTENTION** verdict.

## Interpret the verdict

- **HEALTHY** → nothing to do; the 30 s checks are live.
- **No active/queued run** → `gh workflow run watch.yml --repo 24f2008896/ga6-night-chart`
- **Stale status (>35 min)** → the watchdog will dispatch within 30 min; dispatch manually if urgent.
- **`status error` in the log repeatedly** → `GA6_QUERY` is probably stale; see rotation below.
- **`submit HTTP 401/403`** → refresh `GA6_QUERY`, then dispatch a run.
- **score ≥ 1** → solved; stop. Disable workflows after the close date.

## Command reference

```bash
gh run list  --repo 24f2008896/ga6-night-chart --limit 5
gh run view  <id> --repo 24f2008896/ga6-night-chart --log
gh run cancel <id> --repo 24f2008896/ga6-night-chart
gh workflow run watch.yml --repo 24f2008896/ga6-night-chart
gh workflow run watch.yml --repo 24f2008896/ga6-night-chart -f poll_seconds=60   # short test
gh workflow run watchdog.yml --repo 24f2008896/ga6-night-chart -f stale_seconds=0 # force dispatch
gh workflow disable|enable watch.yml --repo 24f2008896/ga6-night-chart
gh secret list --repo 24f2008896/ga6-night-chart
curl -s https://raw.githubusercontent.com/24f2008896/ga6-night-chart/main/status.json
curl -s https://raw.githubusercontent.com/24f2008896/ga6-night-chart/main/logs.txt | tail
```

## How it decides an answer

1. Poll `/night-chart-status?email=…&quizSign=…` (30 s).
2. When `active`, open `/questionData` in headless Chromium and dump Chart.js / Plotly /
   ECharts / Highcharts data, SVG/DOM nodes, hover tooltips, and JSON responses.
3. Parse `D<digits>` → whole-dollar values. If extraction is incomplete, try the
   configured Claude Code CLI first and then OpenRouter vision using the page text +
   screenshot. OpenRouter defaults to `google/gemini-3.8-flash` and reads
   `OPENROUTER_API_KEY`.
4. Commit `report.json` (+ `extract.txt`) and POST the **commit permalink** to
   `/night-chart-submit`. By default, `MAX_ATTEMPTS=0` means retry without an attempt
   cap while the chart remains open; stop at score 1 or the polling-window end.

## Credentials

- `GA6_QUERY` — URL-encoded `email=…&quizSign=…&questionId=q-night-chart-server`
- `OPENROUTER_API_KEY` — optional key for the usage-billed vision fallback.
- `OPENROUTER_MODEL` — optional non-secret model ID; default is
  `google/gemini-3.8-flash`.

Rotate the GitHub Actions secrets with:
```bash
gh secret set GA6_QUERY --repo 24f2008896/ga6-night-chart
gh secret set OPENROUTER_API_KEY --repo 24f2008896/ga6-night-chart
```

The primary AWS watcher must receive the same `OPENROUTER_API_KEY` in its private
environment file. Restart `ga6-watch` after changing that file. Remove the old
`GEMINI_API_KEY` Actions secret only after verifying both watcher environments use
OpenRouter.

## Guardrails

- **Never print, echo, commit or paste secret values.** Check only with `gh secret list` (names).
- **Do not change `CHECK_SECONDS` from 30** — the question explicitly checks every 30 seconds.
- **Do not disable the watcher between 2026-12-08 and 2026-12-20** except for a deliberate fix;
  if you must restart, dispatch immediately (coverage gap is seconds).
- **Do not force-push `main`** while a run is active — the agent commits logs every ~7.5 min.
- Public repo: keep `logs.txt` free of tokens/emails (the code redacts; verify after edits).
- New human-readable `logs.txt` timestamps are IST (UTC+05:30); keep `status.json` and
  `events.json` machine timestamps in UTC.
- OpenRouter usage is not assumed free; check the selected model's current pricing.
- The dashboard only refreshes when the agent commits; a 7-minute-old timestamp is normal.

## Full manual

`OPERATIONS.md` in the repo: architecture, timeline, formats, failure modes, rotation, costs,
cleanup, and the verified-behaviour log.
