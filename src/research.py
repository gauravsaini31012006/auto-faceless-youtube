"""RSS research discovery. Headlines are leads, never verified facts."""
import json,re,urllib.request,xml.etree.ElementTree as ET
from datetime import datetime,timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
TERMS={"science":{"science","discovery","research","experiment","physics","biology","brain","energy","quantum","space"},"psychology":{"psychology","behavior","memory","sleep","emotion","decision","attention","cognition","health"},"technology":{"technology","robot","artificial intelligence","computer","chip","engineering","spacecraft"},"unusual_history":{"history","archaeology","ancient","artifact","civilization","historical","museum"}}
def local(node,names):
    for x in node.iter():
        if x.tag.rsplit("}",1)[-1].lower() in names and x.text: return re.sub(r"\s+"," ",x.text).strip()
    return ""
def parse_date(s):
    try:
        d=parsedate_to_datetime(s)
        return d.replace(tzinfo=timezone.utc) if d.tzinfo is None else d.astimezone(timezone.utc)
    except Exception:
        try: return datetime.fromisoformat(s.replace("Z","+00:00")).astimezone(timezone.utc)
        except Exception: return None
def score_item(item):
    text=(item["title"]+" "+item.get("summary","")).lower(); pillar=item.get("pillar","science")
    matched=sorted(t for t in TERMS.get(pillar,TERMS["science"]) if t in text)
    age=max(0,(datetime.now(timezone.utc)-datetime.fromisoformat(item["published_utc"])).days) if item.get("published_utc") else 365
    score=min(40,len(matched)*10)+(8 if "?" in item["title"] else 0)+max(0,20-age//2)+(15 if item.get("source_type")=="primary" else 0)+(5 if len(item["title"])<100 else 0)
    return min(100,score),matched
def parse_feed(xml_bytes,source):
    root=ET.fromstring(xml_bytes); found=[]
    for e in root.iter():
        if e.tag.rsplit("}",1)[-1].lower() not in {"item","entry"}: continue
        title=local(e,{"title"}); summary=local(e,{"description","summary","content"}); link=""
        for x in e.iter():
            if x.tag.rsplit("}",1)[-1].lower()=="link":
                link=x.attrib.get("href","") or (x.text or "").strip()
                if link: break
        dt=parse_date(local(e,{"pubdate","published","updated","date"}))
        if title and link.startswith("https://"):
            item={"title":title[:300],"url":link,"summary":re.sub(r"<[^>]+>"," ",summary)[:900],"published_utc":dt.isoformat() if dt else None,"source_name":source["name"],"pillar":source.get("pillar","science"),"source_type":source.get("source_type","secondary"),"status":"needs_human_fact_check"}
            item["score"],item["matched_terms"]=score_item(item); found.append(item)
    return found
def fetch(source):
    req=urllib.request.Request(source["url"],headers={"User-Agent":"ShortsFactoryResearch/0.1","Accept":"application/xml, application/rss+xml, application/atom+xml"})
    with urllib.request.urlopen(req,timeout=15) as r: data=r.read(2_000_000)
    return parse_feed(data,source)
def run(sources,limit=30):
    items=[]; errors=[]
    for s in sources:
        try: items.extend(fetch(s))
        except Exception as e: errors.append({"source":s.get("name","unknown"),"error":type(e).__name__})
    unique={x["url"]:x for x in items}
    ranked=sorted(unique.values(),key=lambda x:(x["score"],x["published_utc"] or ""),reverse=True)[:limit]
    return {"generated_utc":datetime.now(timezone.utc).isoformat(),"items_found":len(ranked),"items":ranked,"feed_failures":errors,"notice":"Research leads only. Verify every factual claim against the original source before scripting or publishing."}
def save(result):
    out=ROOT/"artifacts"; out.mkdir(exist_ok=True)
    (out/"research-candidates.json").write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8")
    lines=["# Research candidates","","**Important:** "+result["notice"],"",f"Found: {result['items_found']}",""]
    for i,x in enumerate(result["items"],1):
        lines += [f"## {i}. {x['title']}","",f"- Pillar: {x['pillar']}","- Discovery score: "+str(x["score"])+"/100 (heuristic, not a quality or virality guarantee)",f"- Source: [{x['source_name']}]({x['url']})",f"- Published: {x['published_utc'] or 'unknown'}",f"- Matched terms: {', '.join(x['matched_terms']) or 'none'}","- Editorial status: needs human fact-check",""]
    if result["feed_failures"]: lines += ["## Feed errors",""]+[f"- {x['source']}: {x['error']}" for x in result["feed_failures"]]
    (out/"research-candidates.md").write_text("\n".join(lines),encoding="utf-8")
