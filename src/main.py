"""CLI for safe research, AI drafting, storyboard creation and self-tests."""
import argparse,json,os,sys
from datetime import datetime,timezone
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[1]
CONFIG=ROOT/"config"/"settings.yaml"
def config():
    with CONFIG.open(encoding="utf-8") as f: return yaml.safe_load(f) or {}
def preflight(c,mode):
    p=c.get("publishing",{}); pipe=c.get("pipeline",{})
    return {"project":c.get("project",{}).get("name","auto-faceless-youtube"),"status":"preflight_passed","mode":mode,"timestamp_utc":datetime.now(timezone.utc).isoformat(),"publishing_enabled":bool(p.get("enabled",False)),"upload_video_enabled":bool(pipe.get("upload_video",False)),"max_public_uploads_per_rolling_24h":int(p.get("max_public_uploads_per_rolling_24h",2)),"checks":{"config_found":CONFIG.exists(),"gemini_key_present":bool(os.getenv("GEMINI_API_KEY")),"telegram_configured":bool(os.getenv("TELEGRAM_BOT_TOKEN") and os.getenv("TELEGRAM_CHAT_ID"))},"note":"No video upload is enabled."}
def research(c):
    from research import run,save
    r=c.get("research",{}); result=run(r.get("feeds",[]),int(r.get("max_candidates",30))); save(result)
    if not result["items"]: raise RuntimeError("No research candidates returned. Inspect feed_failures in the artifact.")
    return result
def self_test(c):
    from research import parse_date
    from scriptwriter import write_package
    sample={"title":"Why does the Moon appear larger near the horizon?","pillar":"science","source_name":"Self-test source","url":"https://example.org/source","summary":"A test candidate, not a real research claim."}
    result={"title":"TEST — The Moon illusion","alternate_titles":["Test title A","Test title B","Test title C"],"hook":"Why does the Moon look enormous near the horizon?","narration":"This is a test narration used only to verify that the production package can be assembled. It is not intended for publication and contains no factual claims.","estimated_duration_seconds":40,"claims":[{"claim":"Test claim only","source_urls":[],"needs_verification":True}],"scenes":[{"duration_seconds":6,"narration_excerpt":"This is a test narration","visual_direction":"Stickman looks at a small moon near horizon","on_screen_text":"A strange illusion"},{"duration_seconds":6,"narration_excerpt":"used only to verify","visual_direction":"Simple horizon diagram","on_screen_text":"What changes?"},{"duration_seconds":6,"narration_excerpt":"that the production package","visual_direction":"Stickman points to diagram","on_screen_text":"Perspective"},{"duration_seconds":6,"narration_excerpt":"can be assembled.","visual_direction":"Camera shifts perspective","on_screen_text":"Test scene"},{"duration_seconds":8,"narration_excerpt":"It is not intended","visual_direction":"Test watermark over neutral background","on_screen_text":"NOT FOR UPLOAD"},{"duration_seconds":8,"narration_excerpt":"for publication and contains no factual claims.","visual_direction":"Stickman gives thumbs up beside TEST label","on_screen_text":"Pipeline test"}],"description":"Internal pipeline test only.","hashtags":["test","internal","shorts"],"source_candidate":sample,"model":"self-test","editorial_status":"test_only"}
    qc=write_package(result)
    return {"status":"self_test_passed","qc":qc,"note":"Synthetic test package only; never upload this test video."}
def main():
    ap=argparse.ArgumentParser(description="Shorts Factory pipeline")
    ap.add_argument("--mode",choices=("dry-run","preflight","research","draft","produce","render","self-test"),default="dry-run")
    ap.add_argument("--candidate",type=int,default=1,help="1-based ranked research candidate to draft")
    args=ap.parse_args()
    try:
        c=config(); out=ROOT/"artifacts"; out.mkdir(exist_ok=True)
        if args.mode=="self-test":
            result=self_test(c); (out/"self-test-report.json").write_text(json.dumps(result,indent=2),encoding="utf-8"); print(json.dumps(result,indent=2)); return 0
        if args.mode in {"research","produce","render"}:
            result=research(c); print(f"Research discovered {result['items_found']} candidate(s).")
            if args.mode=="research": return 0
        if args.mode in {"draft","produce","render"}:
            path=out/"research-candidates.json"
            if not path.exists(): raise RuntimeError("No research artifact found. Run produce, or run research first in the same job.")
            candidates=json.loads(path.read_text(encoding="utf-8"))["items"]
            if not 1<=args.candidate<=len(candidates): raise RuntimeError(f"Candidate {args.candidate} does not exist; found {len(candidates)}.")
            from scriptwriter import generate,write_package
            draft=generate(candidates[args.candidate-1]); qc=write_package(draft)
            package={"status":"draft_package_created","title":draft["title"],"qc":qc,"artifacts":["script-draft.json","storyboard.json","quality-report.json"]}
            if args.mode=="render":
                from renderer import render
                package["render"]=render()
                package["artifacts"].extend(["shorts-preview.mp4","render_work/captions.vtt"])
            print(json.dumps(package,indent=2))
            return 0
        report=preflight(c,args.mode); (out/"preflight-report.json").write_text(json.dumps(report,indent=2),encoding="utf-8"); print(json.dumps(report,indent=2)); return 0
    except Exception as e:
        print(f"Pipeline run failed: {type(e).__name__}: {e}",file=sys.stderr); return 1
if __name__=="__main__": raise SystemExit(main())
