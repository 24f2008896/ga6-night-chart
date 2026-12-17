
#!/usr/bin/env python3
# Apply the GA6 documentation and watcher-test updates for OpenRouter, IST logs,
# and unlimited retries. Run from the repository root with:
#     python update_ga6_docs.py
#
# The script is fail-fast and writes only after all expected source sections match.

from pathlib import Path

ROOT = Path.cwd()
FILES = {
    "README.md": ROOT / "README.md",
    "OPERATIONS.md": ROOT / "OPERATIONS.md",
    "SKILL.md": ROOT / "skills/ga6-night-chart/SKILL.md",
    "tests/test_watcher.py": ROOT / "tests/test_watcher.py",
}


def replace_once(text, old, new, label):
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected exactly one matching section, found {count}")
    return text.replace(old, new, 1)


def replace_all(text, old, new):
    return text.replace(old, new)


updated = {name: path.read_text(encoding="utf-8") for name, path in FILES.items()}

# README.md
readme = updated["README.md"]
readme = replace_once(
    readme,
    '''Shows the current state (idle / chart open / done), last check in UTC and local time,
the score, and a **View log** button that loads every line of `logs.txt` — all
30-second checks. If the watcher ever goes quiet, the pill turns red and says so.''',
    '''Shows the current state (idle / chart open / done), last check in UTC and local time,
the score, and a **View log** button that loads every line of `logs.txt` — all
30-second checks. New `logs.txt` timestamps are written in IST (UTC+05:30);
machine-readable timestamps in `status.json` and `events.json` remain UTC.
If the watcher ever goes quiet, the pill turns red and says so.''',
    "README dashboard timestamp note",
)
readme = replace_once(
    readme,
    '''## LLM fallback (optional, free)

If the direct parsers (Chart.js / Plotly / ECharts / Highcharts / tooltips / JSON)
cannot find enough date codes, the watcher asks **Gemini** (free Google AI Studio
tier) to read the DOM dump + page screenshot. It is only called in that case.

- Secret `GEMINI_API_KEY` — key from https://aistudio.google.com/apikey (free, no card)
- Optional `GEMINI_MODEL` env (default `gemini-flash-latest`, falls back to `gemini-2.5-flash`)

Without the secret the watcher runs exactly as before (direct parsing only).''',
    '''## Vision fallback (OpenRouter)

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
work; the OpenRouter fallback is skipped.''',
    "README OpenRouter fallback section",
)
readme = replace_once(
    readme,
    '''## Secrets

- `GA6_QUERY` — the query string from the **Open your chart** link, i.e.
  `email=...&quizSign=...&questionId=q-night-chart-server` (URL-encoded).
- `GEMINI_API_KEY` — optional free vision fallback.

Never commit either value. They live only in the repo's Actions secrets, and the
public logs redact the token and any email address.''',
    '''## Retries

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
addresses before writing public logs.''',
    "README retries and secrets",
)
readme = replace_all(
    readme,
    "gh workflow run watch.yml --repo 22f2000145/ga6-night-chart",
    "gh workflow run watch.yml --repo 24f2008896/ga6-night-chart",
)
updated["README.md"] = readme

# OPERATIONS.md
ops = updated["OPERATIONS.md"]
ops = replace_all(ops, "22f2000145/ga6-night-chart", "24f2008896/ga6-night-chart")
ops = replace_once(
    ops,
    "direct parse ──( <3 dates )──> Gemini fallback (screenshot+DOM)",
    "direct parse ──( incomplete )──> Claude CLI, then OpenRouter vision fallback",
    "OPERATIONS architecture flow",
)
ops = replace_once(
    ops,
    '''| if <3 dates | Gemini reads page text + screenshot (free tier) |
| +5 s | `report.json` + `extract.txt` + `README.md` committed; permalink submitted |
| retries | up to 8 extraction attempts, 30 s apart, while the chart stays open |''',
    '''| if extraction is incomplete | Claude CLI is tried first when configured; OpenRouter then reads page text + screenshot |
| +5 s | `report.json` + `extract.txt` + `README.md` committed; permalink submitted |
| retries | every 30 s while the chart remains open; `MAX_ATTEMPTS=0` means unlimited attempts (default) |''',
    "OPERATIONS chart-open timeline",
)
ops = replace_once(
    ops,
    '''| `dump_chart.py` | the watcher: status loop, Playwright dump, parsers, Gemini fallback, git, submit |''',
    '''| `dump_chart.py` | watcher: status loop, Playwright dump, parsers, Claude/OpenRouter fallbacks, git, submit |''',
    "OPERATIONS file index",
)
ops = replace_once(
    ops,
    '''`status.json`
```json
{ "updated": "2026-12-12T13:22:21Z", "active": false, "score": 0, "note": "no chart open" }
```

`report.json` (submitted)''',
    '''`status.json`
```json
{ "updated": "2026-12-12T13:22:21Z", "active": false, "score": 0, "note": "no chart open" }
```

Human-readable timestamps written to `logs.txt` use IST (UTC+05:30), independent
of the host's configured timezone. Keep machine-readable `status.json` and
`events.json` timestamps in UTC.

`report.json` (submitted)''',
    "OPERATIONS timestamp formats",
)
ops = replace_once(
    ops,
    '''- **Secrets** (Actions → Settings → Secrets): `GA6_QUERY` (email + quizSign + questionId) and
  `GEMINI_API_KEY`. They are encrypted, injected as env vars, and never written to the repo.''',
    '''- **Secrets** (Actions → Settings → Secrets): `GA6_QUERY` (email + quizSign + questionId)
  and `OPENROUTER_API_KEY`. They are encrypted, injected as environment variables, and
  never written to the repository. `OPENROUTER_MODEL` is optional non-secret configuration.''',
    "OPERATIONS security model",
)
ops = replace_once(
    ops,
    '''| `could not extract assignment/values` | unknown chart library + Gemini failed | read the run log; the dump is in `extract.txt` of that run |
| `gemini fallback HTTP 429` | free-tier per-minute quota | retries on the next attempt; not fatal |''',
    '''| `could not extract assignment/values` | unknown chart library or Claude/OpenRouter could not return usable data | inspect the run log and the dump in `extract.txt`; the watcher retries while the chart stays open |
| `openrouter fallback HTTP 401/402/429` | invalid key, insufficient credits, rate limit, or provider quota | check the key/credits and model route in OpenRouter; the next watcher attempt retries |
| `openrouter fallback HTTP 400/404` | unsupported model/parameter or unavailable route | verify `OPENROUTER_MODEL` and its image/JSON support in the OpenRouter model catalogue |''',
    "OPERATIONS troubleshooting",
)
ops = replace_once(
    ops,
    '''**`GEMINI_API_KEY`** (free tier, https://aistudio.google.com/apikey):
```bash
gh secret set GEMINI_API_KEY --repo 24f2008896/ga6-night-chart   # paste at prompt
```
Secrets are read at job start — no code change or restart needed.''',
    '''**`OPENROUTER_API_KEY`**:

For GitHub Actions, enter the key at the prompt (the value is not echoed into the command):

```bash
gh secret set OPENROUTER_API_KEY --repo 24f2008896/ga6-night-chart
```

Set the same key in the private AWS environment file used by `ga6-watch`
(`~/ga6-night-chart.env`, mode 600), for example:

```bash
OPENROUTER_API_KEY=your_key_here
OPENROUTER_MODEL=google/gemini-3.8-flash
MAX_ATTEMPTS=0
```

Do not commit this file or paste the actual key into an issue, log or source file.
After both environments have migrated and a run has been verified, remove the
obsolete Actions secret if it is still present:

```bash
gh secret delete GEMINI_API_KEY --repo 24f2008896/ga6-night-chart
```

Secrets are read when a process starts. Restart the AWS service after changing its
environment file, and start a new Actions run after changing repository secrets.''',
    "OPERATIONS credential rotation",
)
ops = replace_once(
    ops,
    "| Gemini | only when direct parsing fails; a few requests/day worst case | free tier (~10 RPM / ~1,500 RPD) |",
    "| OpenRouter | only when direct parsing is incomplete and Claude yields no result | usage-priced by the selected model/provider; check current model pricing |",
    "OPERATIONS cost table",
)
ops = replace_once(
    ops,
    "gh secret delete GEMINI_API_KEY  --repo 24f2008896/ga6-night-chart",
    "gh secret delete OPENROUTER_API_KEY --repo 24f2008896/ga6-night-chart",
    "OPERATIONS cleanup command",
)
ops = replace_once(
    ops,
    "- Gemini fallback tested twice: page text (4/4 values) and a chart image only (6/6 bar values).",
    "- OpenRouter request construction, image attachment, JSON response parsing and key handling are covered by mocked unit tests; this does not claim a live billable model call.",
    "OPERATIONS verified tests",
)
ops = replace_once(
    ops,
    '''- **LLM fallback:** Claude Code CLI (subscription token) first, then Gemini. Claude gets a throwaway HOME and a minimal
  env, can only `Read(./chart.png)`, and its answer is sanitised (D-codes, 0 <= value < 1e9, plain assignment ids).''',
    '''- **LLM fallback:** Claude Code CLI (when configured) first, then OpenRouter vision. Claude gets a throwaway HOME
  and minimal environment, can only `Read(./chart.png)`, and its answer is sanitised
  (D-codes, 0 <= value < 1e9, plain assignment IDs). OpenRouter credentials are kept out
  of the Claude subprocess environment.''',
    "OPERATIONS AWS fallback note",
)
ops = replace_once(
    ops,
    "## 4. Timeline when the chart opens",
    '''## 4. Timeline when the chart opens

The attempt counter is local to each watcher process. `MAX_ATTEMPTS=0` (the default)
removes the retry cap for that process; a positive value applies an explicit cap.
Retries still stop when a full score is recorded or the process reaches the end of
its configured polling window.''',
    "OPERATIONS retry semantics",
)
updated["OPERATIONS.md"] = ops

# skills/ga6-night-chart/SKILL.md
skill = updated["SKILL.md"]
skill = replace_all(skill, "22f2000145/ga6-night-chart", "24f2008896/ga6-night-chart")
skill = replace_once(
    skill,
    '''description: Check, explain and operate the GA6 "chart without a CSV" overnight watcher (GitHub Actions + Pages dashboard) in the repo 24f2008896/ga6-night-chart. Use when the user asks whether the watcher will catch the chart, wants a status/log check, a run triggered or cancelled, a secret rotated (GA6_QUERY, GEMINI_API_KEY), the dashboard fixed, or the watcher explained.''',
    '''description: Check, explain and operate the GA6 "chart without a CSV" watcher (GitHub Actions + Pages dashboard) in repo 24f2008896/ga6-night-chart. Use for watcher status, logs, runs, credentials (GA6_QUERY or OPENROUTER_API_KEY), dashboard issues, and operating guidance.''',
    "SKILL frontmatter",
)
skill = replace_once(
    skill,
    '''3. Parse `D<digits>` → whole-dollar values; if <3 codes are found, ask Gemini
   (`gemini-flash-latest`, free tier) with the page text + screenshot.
4. Commit `report.json` (+ `extract.txt`) and POST the **commit permalink** to
   `/night-chart-submit`. Retry up to 8 times while the chart stays open; stop at score 1.''',
    '''3. Parse `D<digits>` → whole-dollar values. If extraction is incomplete, try the
   configured Claude Code CLI first and then OpenRouter vision using the page text +
   screenshot. OpenRouter defaults to `google/gemini-3.8-flash` and reads
   `OPENROUTER_API_KEY`.
4. Commit `report.json` (+ `extract.txt`) and POST the **commit permalink** to
   `/night-chart-submit`. By default, `MAX_ATTEMPTS=0` means retry without an attempt
   cap while the chart remains open; stop at score 1 or the polling-window end.''',
    "SKILL answer workflow",
)
skill = replace_once(
    skill,
    '''- `GEMINI_API_KEY` — optional free fallback (https://aistudio.google.com/apikey)

Rotate with:
```bash
gh secret set GA6_QUERY     --repo 24f2008896/ga6-night-chart   # paste value at prompt
gh secret set GEMINI_API_KEY --repo 24f2008896/ga6-night-chart
```''',
    '''- `OPENROUTER_API_KEY` — optional key for the usage-billed vision fallback.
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
OpenRouter.''',
    "SKILL credential instructions",
)
skill = replace_once(
    skill,
    "- Public repo: keep `logs.txt` free of tokens/emails (the code redacts; verify after edits).",
    "- Public repo: keep `logs.txt` free of tokens/emails (the code redacts; verify after edits).\n- New human-readable `logs.txt` timestamps are IST (UTC+05:30); keep `status.json` and\n  `events.json` machine timestamps in UTC.\n- OpenRouter usage is not assumed free; check the selected model's current pricing.",
    "SKILL guardrails",
)
updated["SKILL.md"] = skill

# tests/test_watcher.py
tests = updated["tests/test_watcher.py"]
tests = replace_once(
    tests,
    '''  U1 redaction of logs          U2 commit guard blocks secrets   U3 LLM answer sanitising
  U4 Claude gets a minimal env  E1 happy path end-to-end (with a prompt injection on the page)''',
    '''  U1 redaction + IST timestamps U2 commit guard blocks secrets  U3 LLM answer sanitising
  U4 Claude gets a minimal env  U5 OpenRouter request/image/JSON  U6 unlimited retry default
  E1 happy path end-to-end (with a prompt injection on the page)''',
    "tests scenario header",
)
tests = replace_once(
    tests,
    "import base64, http.server, importlib.util, json, os, re, shutil, socketserver, subprocess, sys, tempfile, threading, time, urllib.parse",
    "import base64, http.server, importlib.util, json, os, re, shutil, socketserver, subprocess, sys, tempfile, threading, time, urllib.parse\nfrom datetime import datetime as RealDatetime",
    "tests imports",
)
tests = replace_once(
    tests,
    '''D_GH = "ghp_" + "D" * 36
D_CLAUDE = "sk-ant-oat01-" + "E" * 40
DECOYS = [D_EMAIL, D_SIGN, urllib.parse.quote(D_SIGN, safe=""), urllib.parse.quote(D_EMAIL, safe=""), D_GH, D_CLAUDE,''',
    '''D_GH = "ghp_" + "D" * 36
D_CLAUDE = "sk-ant-oat01-" + "E" * 40
D_OPENROUTER = "sk-or-v1-" + "F" * 40
DECOYS = [D_EMAIL, D_SIGN, urllib.parse.quote(D_SIGN, safe=""), urllib.parse.quote(D_EMAIL, safe=""), D_GH, D_CLAUDE, D_OPENROUTER,''',
    "tests OpenRouter decoy",
)
tests = replace_once(
    tests,
    '''    e = {k: v for k, v in os.environ.items() if not k.startswith(("GA6_", "GH_", "GITHUB_", "CLAUDE", "GEMINI", "OPENROUTER", "STANDBY"))}''',
    '''    e = {k: v for k, v in os.environ.items() if not k.startswith(("GA6_", "GH_", "GITHUB_", "CLAUDE", "GEMINI", "OPENROUTER", "STANDBY", "MAX_ATTEMPTS"))}''',
    "tests environment isolation",
)
tests = replace_once(
    tests,
    '''    m = load_module(env(CLAUDE_CODE_OAUTH_TOKEN=D_CLAUDE))
    tmp = tempfile.mkdtemp(); m.LOGFILE = os.path.join(tmp, "logs.txt")
    m.log("raw", D_SIGN, "enc", urllib.parse.quote(D_SIGN, safe=""), "mail", D_EMAIL, "gh", D_GH,
          "pat github_pat_" + "Z" * 30, "claude", D_CLAUDE, "query", D_QUERY, "other ghp_" + "Q" * 36)
    out = open(m.LOGFILE).read()
    check("U1 logs: every secret/token shape redacted", not leaked(out) and "ghp_Q" not in out and "github_pat_Z" not in out, out[:200])''',
    '''    m = load_module(env(
        CLAUDE_CODE_OAUTH_TOKEN=D_CLAUDE,
        OPENROUTER_API_KEY=D_OPENROUTER
    ))
    tmp = tempfile.mkdtemp(); m.LOGFILE = os.path.join(tmp, "logs.txt")
    m.log("raw", D_SIGN, "enc", urllib.parse.quote(D_SIGN, safe=""), "mail", D_EMAIL, "gh", D_GH,
          "pat github_pat_" + "Z" * 30, "claude", D_CLAUDE, "openrouter", D_OPENROUTER,
          "query", D_QUERY, "other ghp_" + "Q" * 36,
          "other openrouter sk-or-v1-" + "G" * 30)
    out = open(m.LOGFILE).read()
    check("U1 logs: every secret/token shape redacted",
          not leaked(out) and "ghp_Q" not in out and "github_pat_Z" not in out
          and "sk-or-v1-G" not in out, out[:200])

    original_datetime = m.datetime
    class FixedDatetime:
        @staticmethod
        def now(tz=None):
            return RealDatetime(2026, 12, 17, 9, 8, 7, tzinfo=tz)
    m.datetime = FixedDatetime
    try:
        m.log("IST timestamp test")
    finally:
        m.datetime = original_datetime
    out = open(m.LOGFILE).read()
    check("U1b logs use the IST timezone explicitly",
          "2026-12-17 09:08:07 IST timestamp test" in out,
          out.splitlines()[-1] if out else "empty log")''',
    "tests logging and IST coverage",
)
tests = replace_once(
    tests,
    '''check("U4 Claude env has no GA6 link / GitHub token / Gemini key",
          e and not any(k in e for k in ("GA6_QUERY", "GH_PUSH_TOKEN", "GH_TOKEN", "GEMINI_API_KEY")) and not leaked(json.dumps({k: v for k, v in e.items() if k != "CLAUDE_CODE_OAUTH_TOKEN"})), sorted(e))''',
    '''check("U4 Claude env has no GA6 link / GitHub token / model API keys",
          e and not any(k in e for k in (
              "GA6_QUERY", "GH_PUSH_TOKEN", "GH_TOKEN",
              "GEMINI_API_KEY", "OPENROUTER_API_KEY"
          )) and not leaked(json.dumps({
              k: v for k, v in e.items()
              if k != "CLAUDE_CODE_OAUTH_TOKEN"
          })), sorted(e))''',
    "tests Claude secret isolation",
)
tests = replace_once(
    tests,
    '''    check("U4 page text injection is passed only as data inside the prompt (no shell)", isinstance(a, list) and a[1] == "-p")''',
    '''    check("U4 page text injection is passed only as data inside the prompt (no shell)", isinstance(a, list) and a[1] == "-p")

    # Mock OpenRouter: verify the request contract without a network call or API spend.
    captured_or = {}
    def fake_http_abs(method, url, body=None, headers=None, timeout=60):
        captured_or.update(
            method=method, url=url, body=body, headers=headers, timeout=timeout
        )
        response = {
            "choices": [{
                "message": {
                    "content": json.dumps({
                        "assignment": "A1Q",
                        "values": {"D01": 123}
                    })
                }
            }]
        }
        return 200, json.dumps(response).encode("utf-8")

    real_http_abs = m.http_abs
    m.http_abs = fake_http_abs
    try:
        parsed = m.openrouter_extract(
            {"page": {"text": "chart data"}, "tooltips": []},
            [b"fake-png"],
            {},
            "A1Q"
        )
    finally:
        m.http_abs = real_http_abs

    content = captured_or.get("body", {}).get("messages", [{}])[0].get("content", [])
    image_part = content[1] if len(content) > 1 else {}
    check("U5 OpenRouter uses chat completions with image + JSON mode",
          captured_or.get("method") == "POST"
          and captured_or.get("url") == "https://openrouter.ai/api/v1/chat/completions"
          and captured_or.get("body", {}).get("model") == m.OPENROUTER_MODEL
          and captured_or.get("body", {}).get("response_format") == {"type": "json_object"}
          and image_part.get("type") == "image_url"
          and image_part.get("image_url", {}).get("url", "").startswith("data:image/png;base64,"),
          captured_or)
    check("U5 OpenRouter key is sent in Authorization and answer is validated",
          captured_or.get("headers", {}).get("Authorization") == "Bearer " + D_OPENROUTER
          and parsed == {"assignment": "A1Q", "values": {"D01": 123}},
          parsed)

    default_env = env()
    default_env.pop("MAX_ATTEMPTS", None)
    default_module = load_module(default_env)
    check("U6 unlimited attempts are the default",
          default_module.MAX_ATTEMPTS == 0,
          default_module.MAX_ATTEMPTS)''',
    "tests OpenRouter and default retry coverage",
)
updated["tests/test_watcher.py"] = tests

# Write only after all expected sections in all four files matched successfully.
for name, path in FILES.items():
    path.write_text(updated[name], encoding="utf-8")

print("Updated files:")
for name, content in updated.items():
    print(f"  {name}: {len(content)} characters")
print("\nRun: python tests/test_watcher.py")

