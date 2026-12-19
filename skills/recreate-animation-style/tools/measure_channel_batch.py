"""Measure a reference channel's videos in one pass (length, shot pace, light, colour, words per minute, first 30 s).
Written for the 20-video Primal Space study (2026-12-19). Paths at the top are that study's; change D and ids for a new channel.
Output: study/measure20.json. Descriptions only (MEASURED); never a pass or fail gate (addendum A5)."""
import subprocess, re, json, glob, os, colorsys, statistics, sys
from PIL import Image
D=r"C:/Users/Administrator/Videos/spacerace_study/primal_space_study"
FF=r"C:/Users/Administrator/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe/ffmpeg-8.1.1-full_build/bin/"
meta={l.split("|")[0]:l.rstrip("\n").split("|",3) for l in open(f"{D}/all.txt",encoding="utf-8",errors="replace") if l.count("|")>=3}
ids=[x.strip() for x in open(f"{D}/ids20.txt") if x.strip()]
def subs(v):
    f=glob.glob(f"{D}/v20/{v}*.vtt") or glob.glob(f"{D}/study/sub_{v}*.vtt")
    if not f: return None
    out=[];last=""
    for block in open(f[0],encoding="utf-8").read().split("\n\n"):
        m=re.search(r"(\d+):(\d+):(\d+)\.(\d+) -->",block)
        if not m: continue
        t=int(m[1])*3600+int(m[2])*60+int(m[3])
        for l in [re.sub(r"<[^>]+>","",x).strip() for x in block.split("\n")[1:]]:
            if l and "-->" not in l and l!=last and not (out and out[-1][1].endswith(l)):
                out.append((t,l)); last=l
    return out
res=[]
for v in ids:
    p=f"{D}/v20/{v}.mp4"
    dur=float(subprocess.check_output([FF+"ffprobe.exe","-v","error","-show_entries","format=duration","-of","csv=p=0",p]).strip())
    o=subprocess.run([FF+"ffmpeg.exe","-i",p,"-vf","scale=320:-2,select='gt(scene,0.12)',showinfo","-an","-f","null","-"],capture_output=True,text=True,errors="replace").stderr
    cuts=[float(x) for x in re.findall(r"pts_time:([0-9.]+)",o)]
    fd=f"{D}/v20/frames_{v}"; os.makedirs(fd,exist_ok=True)
    subprocess.run([FF+"ffmpeg.exe","-v","error","-y","-i",p,"-vf","fps=1/5,scale=160:-2",f"{fd}/f_%03d.png"])
    lum=[];dark=0;n=0;sat=[]
    for f in sorted(glob.glob(f"{fd}/f_*.png")):
        for r,g,b in list(Image.open(f).convert("RGB").resize((64,36)).getdata())[::3]:
            h,l,s=colorsys.rgb_to_hls(r/255,g/255,b/255); lum.append(l); sat.append(s); n+=1; dark+= l<0.2
    s=subs(v); words=len(" ".join(l for t,l in s).split()) if s else None
    hook=" ".join(l for t,l in s if t<30) if s else ""
    m=meta.get(v,[v,"?","?","?"])
    res.append({"id":v,"title":m[3],"views":m[1],"dur_s":round(dur),"cuts":len(cuts),"mean_shot_s":round(dur/max(1,len(cuts)+1),1),
        "cuts_first45":sum(1 for c in cuts if c<45),"wpm":round(words/dur*60) if words else None,"mean_lum":round(sum(lum)/len(lum),2),
        "dark_pct":round(100*dark/n),"mean_sat":round(sum(sat)/len(sat),2),"hook30":hook[:400]})
    print(v, res[-1]["mean_shot_s"], res[-1]["wpm"], flush=True)
json.dump(res,open(f"{D}/study/measure20.json","w",encoding="utf-8"),indent=1,ensure_ascii=False)
