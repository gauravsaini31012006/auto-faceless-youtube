"""Safe entry point for the faceless Shorts automation pipeline.

The first milestone deliberately performs preflight checks only. It does not
call paid APIs, generate media, or upload to YouTube.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "settings.yaml"


def load_config() -> dict:
    with CONFIG_PATH.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


def build_report(config: dict, mode: str) -> dict:
    publishing = config.get("publishing", {})
    pipeline = config.get("pipeline", {})
    return {
        "project": config.get("project", {}).get("name", "auto-faceless-youtube"),
        "status": "preflight_passed",
        "mode": mode,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "publishing_enabled": bool(publishing.get("enabled", False)),
        "upload_video_enabled": bool(pipeline.get("upload_video", False)),
        "max_public_uploads_per_rolling_24h": int(
            publishing.get("max_public_uploads_per_rolling_24h", 2)
        ),
        "checks": {
            "config_found": CONFIG_PATH.exists(),
            "youtube_credentials_present": bool(os.getenv("YOUTUBE_CLIENT_SECRET_JSON")),
            "llm_api_key_present": bool(os.getenv("GEMINI_API_KEY") or os.getenv("GROQ_API_KEY")),
            "telegram_configured": bool(os.getenv("TELEGRAM_BOT_TOKEN") and os.getenv("TELEGRAM_CHAT_ID")),
        },
        "next_stage": "content_research_and_script_generation",
        "note": "No content was generated and no video was uploaded.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the Shorts automation pipeline preflight.")
    parser.add_argument("--mode", choices=("dry-run", "preflight"), default="dry-run")
    args = parser.parse_args()

    try:
        config = load_config()
        report = build_report(config, args.mode)
        output_dir = ROOT / "artifacts"
        output_dir.mkdir(exist_ok=True)
        output_path = output_dir / "preflight-report.json"
        output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(json.dumps(report, indent=2))
        print(f"Report saved to {output_path.relative_to(ROOT)}")
        return 0
    except Exception as exc:  # surfaced in Actions logs; never print secret values
        print(f"Pipeline preflight failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
