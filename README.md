# Auto Faceless YouTube — Shorts Factory

A cloud-first project to research, script, produce, quality-check and eventually publish original YouTube Shorts.

## Current status: Milestone 1 — research discovery

- GitHub Actions manual trigger and safe preflight.
- RSS discovery from configured NASA, ESA and NIH feeds.
- Heuristic ranking and downloadable JSON + Markdown reports.
- No LLM calls, video generation, or YouTube uploads yet.

## Run in GitHub Actions

Open **Actions → Shorts Factory → Run workflow** and select:
- `dry-run`: safe configuration check.
- `preflight`: explicit setup check.
- `research`: fetch RSS feeds and rank candidate research leads.

After completion, download the `shorts-factory-reports` artifact. Open `research-candidates.md` first.

## Research safety

Scores are discovery heuristics, not truth or virality scores. Headlines are leads, not verified facts. Open original sources, check dates and evidence, and fact-check every claim before scripting or publishing.

## Safety defaults

- Public publishing disabled.
- Video generation and upload disabled.
- Editorial approval required.
- The two-public-uploads-per-rolling-24h limit is a required future safeguard; it is not implemented yet.

## Planned pipeline

1. Research and rank ideas.
2. Original scripts with source-backed claims and fact checks.
3. Scene-by-scene storyboards.
4. Recurring stickman/explainer animation.
5. Narration, captions and sound design.
6. Technical and editorial QC.
7. Private test upload, then approval-based scheduling.
8. Analytics feedback loop.

## Credentials

No API keys are needed for the current research stage. Add secrets only when their integrations are implemented. Never commit keys, OAuth tokens, cookies or credentials.

## Local run

Python 3.11+:
```bash
python -m pip install -r requirements.txt
python src/main.py --mode research
```

Use only assets, music and voices whose licenses permit the intended YouTube use. Avoid repetitive, mass-produced videos with little original value. Free tiers have limits and can change; uninterrupted free access cannot be guaranteed.
