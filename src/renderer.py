"""First-pass Shorts renderer: original procedural stickman scenes + Edge TTS + FFmpeg."""
import json
import os
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
W, H = 720, 1280
BG = (10, 10, 22)
PURPLE = (154, 116, 255)
WHITE = (245, 242, 255)
MUTED = (174, 169, 194)


def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def wrapped(draw, text, fnt, max_width):
    words, lines, line = str(text).split(), [], ""
    for word in words:
        trial = (line + " " + word).strip()
        if draw.textbbox((0, 0), trial, font=fnt)[2] <= max_width:
            line = trial
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def draw_stickman(draw, cx, cy, scale=1.0):
    r = int( thirty := 30 * scale )
    lw = max(4, int(7 * scale))
    draw.ellipse((cx-r, cy-r, cx+r, cy+r), outline=WHITE, width=lw)
    draw.line((cx, cy+r, cx, cy+int(150*scale)), fill=WHITE, width=lw)
    draw.line((cx, cy+int(65*scale), cx-int(65*scale), cy+int(115*scale)), fill=WHITE, width=lw)
    draw.line((cx, cy+int(65*scale), cx+int(65*scale), cy+int(115*scale)), fill=WHITE, width=lw)
    draw.line((cx, cy+int(150*scale), cx-int(55*scale), cy+int(235*scale)), fill=WHITE, width=lw)
    draw.line((cx, cy+int(150*scale), cx+int(55*scale), cy+int(235*scale)), fill=WHITE, width=lw)


def draw_scene(scene, index, total, title):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    # Subtle vertical night-sky gradient and restrained stars.
    for y in range(H):
        t = y / H
        col = (int(12-3*t), int(10+2*t), int(28+13*t))
        d.line((0, y, W, y), fill=col)
    for x, y, rad in [(54,130,2),(630,190,2),(590,440,1),(110,540,2),(650,790,2),(80,930,1),(540,1080,2)]:
        d.ellipse((x-rad,y-rad,x+rad,y+rad), fill=(130,118,170))
    d.rounded_rectangle((38, 42, W-38, 104), radius=20, fill=(29, 24, 48), outline=(74, 60, 111), width=2)
    d.text((62, 60), "FIELD NOTES  /  SHORTS", font=font(23, True), fill=PURPLE)
    d.text((W-95, 61), f"{index:02d}/{total:02d}", font=font(20), fill=MUTED)

    # A simple scene-specific visual motif.
    direction = str(scene.get("visual_direction", "")).lower()
    if any(k in direction for k in ("aircraft", "plane", "jet", "runway", "cockpit")):
        d.line((70, 760, 650, 760), fill=(105, 95, 133), width=4)
        d.polygon([(260,390),(460,360),(520,380),(460,400),(260,410),(210,445),(190,440),(220,400)], fill=(108,92,151))
        d.line((330,400,300,330), fill=(180,160,230), width=7)
        d.line((365,395,405,330), fill=(180,160,230), width=7)
    elif any(k in direction for k in ("map", "california", "location")):
        d.rounded_rectangle((190,300,530,720), radius=34, outline=(126,105,181), width=7)
        d.line((270,350,400,470,330,650,460,680), fill=PURPLE, width=8)
        d.ellipse((365,475,405,515), fill=(255,190,120))
    elif any(k in direction for k in ("calendar", "march", "office", "desk")):
        d.rounded_rectangle((180,340,540,690), radius=22, outline=PURPLE, width=7)
        d.rectangle((180,340,540,430), fill=(53,42,83))
        d.text((235,365),"MARCH",font=font(34,True),fill=WHITE)
        for yy in (485,565,645):
            for xx in (235,330,425):
                d.rounded_rectangle((xx,yy,xx+48,yy+42),radius=8,fill=(75,63,108))
    elif any(k in direction for k in ("chalkboard", "equation", "engineering")):
        d.rounded_rectangle((110,320,610,700), radius=20, outline=(119,157,145), width=8)
        d.text((165,390),"F = ma",font=font(52,True),fill=(182,211,192))
        d.line((170,500,520,500),fill=(182,211,192),width=4)
        d.text((180,555),"RESEARCH",font=font(34,True),fill=WHITE)
    else:
        d.ellipse((190,340,530,680), outline=(92,78,135), width=6)
        d.arc((235,385,485,635), 20, 310, fill=PURPLE, width=8)

    draw_stickman(d, W//2, 790, 0.85)
    # Text hierarchy: concise on-screen phrase, then scene excerpt.
    label = str(scene.get("on_screen_text") or title)
    lines = wrapped(d, label, font(42, True), W-100)[:2]
    y = 175
    for line in lines:
        box = d.textbbox((0,0), line, font=font(42,True))
        d.text(((W-(box[2]-box[0]))//2, y), line, font=font(42,True), fill=WHITE)
        y += 56
    d.rounded_rectangle((42, 1080, W-42, 1205), radius=24, fill=(25,22,42), outline=(72,58,106), width=2)
    excerpt = str(scene.get("narration_excerpt", ""))
    yy = 1100
    for line in wrapped(d, excerpt, font(22), W-90)[:3]:
        d.text((62, yy), line, font=font(22), fill=MUTED)
        yy += 30
    return im


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


def render(package_path=None, output_path=None):
    package_path = Path(package_path or ROOT/"artifacts"/"script-draft.json")
    output_path = Path(output_path or ROOT/"artifacts"/"shorts-preview.mp4")
    storyboard_path = ROOT/"artifacts"/"storyboard.json"
    if not package_path.exists() or not storyboard_path.exists():
        raise RuntimeError("Missing script-draft.json or storyboard.json. Run produce first.")
    ffmpeg = shutil.which("ffmpeg")
    edge = shutil.which("edge-tts")
    if not ffmpeg:
        raise RuntimeError("FFmpeg is not installed on this runner.")
    if not edge:
        raise RuntimeError("edge-tts is not installed. Install requirements.txt before rendering.")
    data = json.loads(package_path.read_text(encoding="utf-8"))
    board = json.loads(storyboard_path.read_text(encoding="utf-8"))
    narration = data.get("narration", "").strip()
    scenes = board.get("scenes", [])
    if not narration or not scenes:
        raise RuntimeError("Script narration or storyboard scenes are empty.")

    outdir = output_path.parent
    outdir.mkdir(parents=True, exist_ok=True)
    work = outdir/"render_work"
    work.mkdir(exist_ok=True)
    audio, subs = work/"narration.mp3", work/"captions.vtt"
    voice = os.getenv("EDGE_TTS_VOICE", "en-US-GuyNeural")
    run([edge, "--voice", voice, "--text", narration, "--write-media", str(audio), "--write-subtitles", str(subs)])

    clips = []
    for i, scene in enumerate(scenes, 1):
        image_path = work/f"scene-{i:02d}.png"
        draw_scene(scene, i, len(scenes), data.get("title", "Field Notes")).save(image_path)
        duration = max(2, float(scene.get("duration_seconds", 5)))
        clip = work/f"clip-{i:02d}.mp4"
        vf = "zoompan=z='min(zoom+0.00035,1.035)':d=1:s=1080x1920:fps=30,format=yuv420p"
        run([ffmpeg, "-y", "-loop", "1", "-framerate", "30", "-i", str(image_path), "-t", str(duration),
             "-vf", vf, "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", str(clip)])
        clips.append(clip)
    concat = work/"clips.txt"
    concat.write_text("".join(f"file '{p.as_posix()}'\n" for p in clips), encoding="utf-8")
    silent = work/"silent.mp4"
    run([ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-c", "copy", str(silent)])
    # Burn word-level captions supplied by Edge TTS; output remains editable via the VTT artifact.
    subtitle_filter = f"subtitles={subs.as_posix()}:force_style='FontName=DejaVu Sans,FontSize=18,PrimaryColour=&H00FFFFFF,OutlineColour=&H80000000,BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=150'"
    run([ffmpeg, "-y", "-i", str(silent), "-i", str(audio), "-vf", subtitle_filter,
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
         "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(output_path)])
    return {"status":"rendered_preview","video":str(output_path),"voice":voice,"scene_count":len(scenes),
            "duration_seconds":round(sum(float(s.get("duration_seconds",5)) for s in scenes),1),
            "note":"Preview render only. Review facts, pacing, voice, captions and visuals before any upload."}
