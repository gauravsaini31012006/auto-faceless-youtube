"""Command-line entry point for the Shorts Factory."""
import argparse, json, os, sys
from datetime import datetime, timezone
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[1]
CONFIG=ROOT/"config"/"settings.yaml"
def load_config():
    with CONFIG.open(encoding="utf-8") as f: return yaml.safe_load(f) or {}
def preflight(c,mode):
    p=c.get("publishing",{}); pipe=c.get("pipeline",{})
    return {"project":c.get("project",{}).get("name","auto-faceless-youtube"),"status":"preflight_passed","mode":mode,"timestamp_utc":datetime.now(timezone.utc).isoformat(),"publishing_enabled":bool(p.get("enabled",False)),"upload_video_enabled":bool(pipe.get("upload_video",False)),"max_public_uploads_per_rolling_24h":int(p.get("max_public_uploads_per_rolling_24h",2)),"checks":{"config_found":CONFIG.exists(),"youtube_credentials_present":bool(os.getenv("YOUTUBE_CLIENT_SECRET_JSON")),"llm_api_key_present":bool(os.getenv("GEMINI_API_KEY") or os.getenv("GROQ_API_KEY")),"telegram_configured":bool(os.getenv("TELEGRAM_BOT_TOKEN") and os.getenv("TELEGRAM_CHAT_ID"))},"note":"No content was generated and no video was uploaded."}
def main():
    ap=argparse.ArgumentParser(description="Run the Shorts Factory")
    ap.add_argument("--mode",choices=("dry-run","preflight","research"),default="dry-run")
    args=ap.parse_args()
    try:
        c=load_config()
        if args.mode=="research":
            from research import run,save
            cfg=c.get("research",{}); result=run(cfg.get("feeds",[]),int(cfg.get("max_candidates",30))); save(result)
            print(json.dumps({"status":"research_completed","items_found":result["items_found"],"feed_failures":result["feed_failures"],"reports":["artifacts/research-candidates.md","artifacts/research-candidates.json"]},indent=2))
            return 0 if result["items_found"] else 1
        report=preflight(c,args.mode); out=ROOT/"artifacts"; out.mkdir(exist_ok=True)
        (out/"preflight-report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
        print(json.dumps(report,indent=2)); return 0
    except Exception as e:
        print(f"Pipeline run failed: {type(e).__name__}: {e}",file=sys.stderr); return 1
if __name__=="__main__": raise SystemExit(main())
