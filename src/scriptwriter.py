"""Grounded Shorts script generation using Gemini's JSON response mode."""
import json, os, urllib.error, urllib.request
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
API="https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

def generate(candidate):
    key=os.getenv("GEMINI_API_KEY")
    if not key: raise RuntimeError("GEMINI_API_KEY is missing. Add it in GitHub Settings > Secrets and variables > Actions.")
    model=os.getenv("GEMINI_MODEL") or "gemini-3.8-flash"
    prompt=f"""
Create one original 35-50 second YouTube Short for a faceless animated stickman explainer channel.
Topic lead (not verified fact): {candidate.get('title')}
Pillar: {candidate.get('pillar')}
Source name: {candidate.get('source_name')}
Source URL: {candidate.get('url')}
Source summary (may be incomplete): {candidate.get('summary','')}

Rules:
- Treat the source as the only supplied evidence. Never invent statistics, quotes, causal claims, dates, or scientific certainty.
- If the source summary does not support a factual claim, phrase it as a question or omit it.
- Provide 3-5 factual claims. Each claim must include exact supporting source URLs; if unsupported, mark needs_verification true.
- Original writing, not copied headline phrasing. No fake urgency or misleading hook.
- Spoken narration target 85-115 words, natural spoken English, simple vocabulary, strong first 2 seconds, clear payoff.
- Visuals are original stickman animation directions; no copyrighted character imitation.
- Return JSON only with keys: title, alternate_titles (array of 3), hook, narration, estimated_duration_seconds (integer), claims (array of objects with claim, source_urls (array), needs_verification (boolean)), scenes (array of 6-9 objects with duration_seconds (number), narration_excerpt, visual_direction, on_screen_text), description, hashtags (array of 3-5).
- Sum of scene durations should approximately match estimated duration. Include a closing payoff, not a generic subscribe request.
"""
    body={"contents":[{"parts":[{"text":prompt}]}],"generationConfig":{"temperature":0.65,"responseMimeType":"application/json"}}
    req=urllib.request.Request(API.format(model=model),data=json.dumps(body).encode(),headers={"Content-Type":"application/json","x-goog-api-key":key},method="POST")
    try:
        with urllib.request.urlopen(req,timeout=240) as response: payload=json.loads(response.read())
    except urllib.error.HTTPError as e:
        detail=e.read(1200).decode("utf-8","replace")
        raise RuntimeError(f"Gemini API returned HTTP {e.code}: {detail}") from None
    except TimeoutError:
        raise RuntimeError("Gemini did not finish responding within 240 seconds. This is a response-timeout, not an API-key error. Try the produce stage again later; the request may have been processed even though the response was not received.") from None
    except urllib.error.URLError as e: raise RuntimeError(f"Could not reach Gemini API: {e.reason}") from None
    try: raw=payload["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError,IndexError,TypeError): raise RuntimeError("Gemini returned no usable text. Check API key, model availability and safety response.")
    try: data=json.loads(raw)
    except json.JSONDecodeError: raise RuntimeError("Gemini response was not valid JSON; retry the draft.")
    required={"title","alternate_titles","hook","narration","claims","scenes","description","hashtags"}
    missing=required-set(data)
    if missing: raise RuntimeError("Generated draft is missing fields: "+", ".join(sorted(missing)))
    data["source_candidate"]={"title":candidate.get("title"),"source_name":candidate.get("source_name"),"source_url":candidate.get("url")}
    data["model"]=model
    data["editorial_status"]="needs_human_review"
    return data

def write_package(data):
    out=ROOT/"artifacts"; out.mkdir(exist_ok=True)
    (out/"script-draft.json").write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding="utf-8")
    scenes={"project":"auto-faceless-youtube","format":"9:16","resolution":"1080x1920","visual_style":"original minimalist cinematic stickman explainer","character":"recurring neutral stickman; consistent proportions and outfit","scenes":data["scenes"]}
    (out/"storyboard.json").write_text(json.dumps(scenes,indent=2,ensure_ascii=False),encoding="utf-8")
    words=len(data["narration"].split())
    scene_count=len(data["scenes"])
    issues=[]
    if not 70<=words<=130: issues.append(f"Narration has {words} words; target is 70-130 for this first 40-second experiment.")
    if not 6<=scene_count<=9: issues.append(f"Expected 6-9 scenes; got {scene_count}.")
    if any(not s.get("visual_direction") or not s.get("narration_excerpt") for s in data["scenes"]): issues.append("At least one scene is missing visual direction or narration excerpt.")
    if not data.get("claims"): issues.append("No claim-level evidence checklist was generated.")
    unverified=[c for c in data.get("claims",[]) if c.get("needs_verification") or not c.get("source_urls")]
    if unverified: issues.append(f"{len(unverified)} claim(s) need source verification.")
    qc={"status":"needs_human_review" if issues or unverified else "editorial_review_required","automated_checks":{"word_count":words,"scene_count":scene_count,"claims_count":len(data.get("claims",[])),"unverified_claims":len(unverified)},"issues":issues,"publish_allowed":False,"reason":"Automated checks cannot establish factual accuracy, originality, rights clearance or audience quality."}
    (out/"quality-report.json").write_text(json.dumps(qc,indent=2),encoding="utf-8")
    return qc
