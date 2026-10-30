# Auto Faceless YouTube — Shorts Factory

Cloud-first production pipeline for original faceless YouTube Shorts.

## Implemented now

- GitHub Actions manual cloud runner and safe preflight.
- RSS discovery from configured NASA, ESA and NIH feeds.
- Ranked research candidates with original source links.
- Gemini API script generation in structured JSON mode.
- Storyboard package generation for a recurring original stickman explainer style.
- First-pass portrait video rendering with procedural scenes, Edge TTS narration, timed captions and FFmpeg (`render` mode).
- Automated first-pass checks for narration length, scene count and unsupported claims.
- Synthetic self-test mode.
- YouTube upload is not implemented or enabled; rendered videos are preview artifacts only.

## GitHub Actions modes

Open **Actions → Shorts Factory → Run workflow**:
- `self-test`: verifies package assembly without API keys; synthetic test only.
- `research`: fetches and ranks RSS research leads.
- `produce`: researches and drafts one script + storyboard using Gemini.
- `render`: researches, drafts, then creates a first-pass MP4 preview with generated narration and captions. Rendering uses Edge TTS (online voice service) and FFmpeg; voice availability and service limits can change.
- `dry-run` / `preflight`: configuration checks.

Download the `shorts-factory-output` artifact from the completed run. For `produce`, inspect `script-draft.json`, `storyboard.json` and `quality-report.json`. For `render`, also inspect `shorts-preview.mp4` and `render_work/captions.vtt`.

## Enable Gemini script generation

1. Create a Gemini API key in Google AI Studio: https://aistudio.google.com/app/apikey
2. In this GitHub repository, open **Settings → Secrets and variables → Actions → New repository secret**.
3. Name the secret exactly `GEMINI_API_KEY`, paste the key as its value, and save.
4. Run the workflow in `produce` mode.

Never put the key in a code file, workflow YAML, issue, chat message or commit. The workflow passes it to the scriptwriter as an environment secret. The default model is `gemini-3.8-flash`; an optional repository variable named `GEMINI_MODEL` can override it.

Gemini API availability, model access, free quotas and billing conditions depend on Google's current account and region settings. Check the terms shown in AI Studio; do not assume unlimited free usage.

## Editorial safety

The generated script is a draft, not a verified fact-check. Source links are supplied to the model, and claims are tagged for verification, but the model can still make mistakes. Read the original sources and verify each factual claim before using a script. Automated QC deliberately never authorizes publishing.

## Still to build

- Improve scene-specific animation, motion design, sound effects and visual variety.
- Add automated video technical QC and a stronger editorial quality gate.
- Telegram failure/quota/completion alerts.
- Secure YouTube OAuth, private test uploads, scheduling and persistent upload ledger.
- Server-side two-public-uploads-per-rolling-24h enforcement.
- Analytics feedback and adaptive topic selection.

## Local run

Python 3.11+:
```bash
python -m pip install -r requirements.txt
python src/main.py --mode self-test
```

Use only assets, music and voices licensed for the intended use. Avoid repetitive, mass-produced content with little original value. Free tiers have limits and may change.
