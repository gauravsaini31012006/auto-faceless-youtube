# Auto Faceless YouTube — Shorts Factory

A cloud-first automation project for researching, scripting, producing, quality-checking, and scheduling original YouTube Shorts.

## Current status

**Milestone 0: repository and cloud preflight foundation**

- Private-repository-first design.
- GitHub Actions manual trigger.
- Safe preflight report.
- No public publishing, media generation, or paid API calls are enabled yet.

## Planned pipeline

1. Research topics and collect trustworthy source links.
2. Score ideas against channel fit, freshness, originality, and evidence quality.
3. Draft a short script with multiple hooks and an editorial critique.
4. Convert the approved script into a scene-by-scene storyboard.
5. Render a recurring animated stickman/explainer visual style.
6. Generate narration, captions, and sound design.
7. Run technical and editorial quality checks.
8. Upload privately for review, then schedule only after approval.
9. Read YouTube analytics at comparable video ages and use results to improve future episodes.

## Safety defaults

The settings in `config/settings.yaml` intentionally set:

- `publishing.enabled: false`
- `pipeline.mode: dry_run`
- `pipeline.generate_video: false`
- `pipeline.upload_video: false`
- `pipeline.require_editorial_approval: true`

Do not change these to enable public publishing until OAuth, quota handling, rights checks, upload scheduling, and the rolling 24-hour upload cap have been implemented and tested.

## Run locally

Python 3.11 or newer:

```bash
python -m pip install -r requirements.txt
python src/main.py --mode dry-run
```

## Run in GitHub Actions

Open **Actions → Shorts Factory → Run workflow** and select `dry-run` or `preflight`. The workflow creates a downloadable `preflight-report` artifact.

## GitHub Actions secrets (later stages)

Add secrets only when the corresponding integration is implemented:

- `GEMINI_API_KEY` — optional research/script provider.
- `GROQ_API_KEY` — optional fallback provider.
- `YOUTUBE_CLIENT_SECRET_JSON` — OAuth client configuration; user authorization/token lifecycle still needs to be implemented securely.
- `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` — optional alerts.

Never commit API keys, OAuth tokens, cookies, or private credentials to this repository.

## Design constraints

- Maximum two public uploads in any rolling 24-hour window, enforced in code against persistent upload history—not merely by cron timing.
- A failed QC check must block publishing.
- Avoid duplicate/recycled scripts and low-value templated videos.
- Use only assets, music, and voices whose licenses/terms permit the intended YouTube use.
- Free-tier services have quotas and may change their terms or availability. No workflow can guarantee uninterrupted free API access.

## Roadmap

- [x] Repository scaffold and safe cloud preflight
- [ ] Research and idea-ranking module
- [ ] Script generation and factual-source validation
- [ ] Storyboard schema and editorial review
- [ ] Procedural animation renderer integration
- [ ] Voice, captions, and sound design
- [ ] Render and QC pipeline
- [ ] Telegram notifications
- [ ] YouTube OAuth and private test upload
- [ ] Persistent upload ledger and rolling 24-hour cap
- [ ] Analytics feedback loop
- [ ] Enable scheduled production only after end-to-end tests
