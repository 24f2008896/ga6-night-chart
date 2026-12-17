# GA6 Night Chart — unattended watcher

Polls the GA6 "The chart without a CSV" question (`q-night-chart-server`) **every
30 seconds** from GitHub Actions, so it runs even when the laptop is off.

When a chart window opens it:

1. opens `/questionData` in headless Chromium (Playwright),
2. dumps chart-library data, SVG/DOM nodes, hover tooltips and JSON responses,
3. extracts the exact revenue per date code (Gemini vision as a last-resort fallback),
4. writes `report.json` (+ `extract.txt`), commits and pushes,
5. submits the commit permalink to the GA6 grader.

**Check everything with one command:**

```bash
bash check.sh
```

## Safety net at a glance

| Layer | Behaviour |
|---|---|
| Poll interval | 30 s, exactly as the question page does |
| Job length | ~5 h 50 m per run |
| Schedule | cron every 4 h → a run is always active or queued |
| Concurrency | one running + one pending; clean hand-off |
| Watchdog | every 30 min; re-dispatches if `status.json` is >35 min old |
| Page test | "View log" verified in headless Chromium |

## Live dashboard + log

**https://atul1226.in/ga6-night-chart/**
(alias: `https://22f2000145.github.io/ga6-night-chart/`, which redirects here)

Shows the current state (idle / chart open / done), last check in UTC and local time,
the score, and a **View log** button that loads every line of `logs.txt` — all
30-second checks. New `logs.txt` timestamps are written in IST (UTC+05:30);
machine-readable timestamps in `status.json` and `events.json` remain UTC.
If the watcher ever goes quiet, the pill turns red and says so.

## Vision fallback (OpenRouter)

Direct parsers (Chart.js / Plotly / ECharts / Highcharts / SVG / DOM / tooltips / JSON)
run first. When extraction is incomplete, the watcher tries the configured Claude
Code CLI fallback first, then sends the page text and screenshot to OpenRouter.

- GitHub Actions secret: `OPENROUTER_API_KEY`
- Optional model setting: `OPENROUTER_MODEL` (default: `google/gemini-3.8-flash`)
- API endpoint: `https://openrouter.ai/api/v1/chat/completions`

The OpenRouter request uses an image input and requests a JSON response. Returned
values still pass through the watcher's D-code, numeric-range and assignment validation;
directly extracted values take precedence over conflicting model output.

OpenRouter usage is billed according to the selected model/provider route. Check the
current [OpenRouter model catalogue](https://openrouter.ai/models) and displayed
pricing before enabling repeated vision requests. Do not assume every route is free.

Without `OPENROUTER_API_KEY`, direct parsing and any configured Claude fallback still
work; the OpenRouter fallback is skipped.

## Watchdog

`ga6-watchdog` runs every 30 min. If `status.json` is older than 35 min (or missing),
it dispatches `watch-ga6-chart` again, so a stalled schedule heals itself.
It goes idle once the score is 1 or the GA6 window has closed.

## Retries

The watcher checks every 30 seconds while the chart is open. By default,
`MAX_ATTEMPTS=0` means there is no attempt cap: extraction and submission repeat
until the grader records a full score or the current polling window ends. Set a
positive `MAX_ATTEMPTS` only when a deliberate cap is required.

## Secrets

- `GA6_QUERY` — the query string from the **Open your chart** link, i.e.
  `email=...&quizSign=...&questionId=q-night-chart-server` (URL-encoded).
- `OPENROUTER_API_KEY` — optional API key for the vision fallback.
- `OPENROUTER_MODEL` — optional non-secret model ID; the current default is
  `google/gemini-3.8-flash`.

Never commit secret values. Store credentials in GitHub Actions secrets and the
private AWS environment file. The watcher redacts API keys, quiz tokens and email
addresses before writing public logs.

## Manual run

Actions → **watch-ga6-chart** → **Run workflow** (or
`gh workflow run watch.yml --repo 24f2008896/ga6-night-chart`).
A 60-second smoke test: add `-f poll_seconds=60`.

## Documentation

- **[OPERATIONS.md](OPERATIONS.md)** — full manual: architecture, timeline, formats,
  troubleshooting, rotation, costs, cleanup, verified behaviour.
- **[check.sh](check.sh)** — one-command health report with a verdict.
- **[skills/ga6-night-chart](skills/ga6-night-chart/SKILL.md)** — portable agent skill
  (install: `cp -r skills/ga6-night-chart ~/.claude/skills/`).
- **[skills/README.md](skills/README.md)** — how to install the skill.
