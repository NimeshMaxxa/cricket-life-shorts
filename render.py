"""Render a Cricket Life Daily Short from a JSON spec.
spec = {"id","home","away","seed", "scenes":[{"kicker","big":[..],"rows":[[a,b],..],"small","theme":"home|away|brand"}]}
usage: python3 render.py spec.json out.mp4"""
import json,html,re,sys,os,asyncio,subprocess,tempfile
from playwright.async_api import async_playwright
H=os.path.dirname(os.path.abspath(__file__)); F="file://"+H+"/node_modules/@fontsource/"
TEAMS=json.load(open(H+"/teams.json"))
def team(name):
    for k,v in TEAMS.items():
        if k!="_brand" and (k.lower() in name.lower() or name.lower() in k.lower() or name.lower().replace("warriors","warriorz")==k.lower()): return v
    return TEAMS["_brand"]
BALL='<svg width="64" height="64" viewBox="0 0 200 200"><circle cx="100" cy="100" r="96" fill="#C8102E"/><circle cx="72" cy="66" r="26" fill="#fff" fill-opacity=".14"/><path d="M58 14 C 92 60, 92 140, 58 186" fill="none" stroke="#F4EFE3" stroke-width="6"/><path d="M142 14 C 108 60, 108 140, 142 186" fill="none" stroke="#F4EFE3" stroke-width="6"/><path d="M68 20 C 100 62, 100 138, 68 180" fill="none" stroke="#F4EFE3" stroke-width="3.5" stroke-dasharray="4 7"/><path d="M132 20 C 100 62, 100 138, 132 180" fill="none" stroke="#F4EFE3" stroke-width="3.5" stroke-dasharray="4 7"/></svg>'
CSS=f"""@font-face{{font-family:Anton;src:url({F}anton/files/anton-latin-400-normal.woff2)}}
@font-face{{font-family:Inter;font-weight:500;src:url({F}inter/files/inter-latin-500-normal.woff2)}}
@font-face{{font-family:Inter;font-weight:800;src:url({F}inter/files/inter-latin-800-normal.woff2)}}
body{{margin:0;width:1080px;height:1920px;overflow:hidden;font-family:Inter;background:repeating-linear-gradient(90deg,var(--bg1) 0 135px,var(--bg2) 135px 270px);color:#fff}}
.top{{position:absolute;top:120px;left:0;right:0;display:flex;justify-content:center;align-items:center;gap:20px;font-family:Anton;font-size:44px;letter-spacing:2px}}
.top b{{color:var(--acc);font-weight:400}} .tag{{position:absolute;top:210px;left:0;right:0;text-align:center;font-weight:800;font-size:30px;letter-spacing:6px;color:rgba(255,255,255,.75)}}
.main{{position:absolute;top:300px;left:80px;right:80px;height:1150px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;gap:40px}}
.kick{{font-weight:800;font-size:36px;letter-spacing:8px;background:var(--pill);color:var(--pilltx);padding:14px 30px;border-radius:999px}}
.big{{font-family:Anton;line-height:1.02;text-transform:uppercase}} .big span{{color:var(--acc)}}
.small{{font-size:44px;font-weight:500;line-height:1.3;color:rgba(255,255,255,.85);max-width:900px}}
.rows{{width:100%;display:flex;flex-direction:column;gap:16px}}
.row{{display:flex;justify-content:space-between;align-items:center;gap:20px;background:rgba(255,255,255,.08);border:2px solid rgba(255,255,255,.22);border-radius:22px;padding:22px 34px;font-size:42px;font-weight:800;text-align:left}}
.row span:last-child{{color:var(--acc);font-family:Anton;font-weight:400;font-size:52px;white-space:nowrap}}
.handle{{position:absolute;top:1500px;left:0;right:0;text-align:center;font-size:36px;font-weight:800;letter-spacing:3px;opacity:.8}}"""
def bigsize(lines):
    m=max(len(l) for l in lines)
    return 400 if m<=4 else 230 if m<=7 else 170 if m<=11 else 130 if m<=15 else 105 if m<=19 else 88
def page(s,th,tag):
    root=":root{"+";".join(f"--{k}:{th[k]}" for k in ("bg1","bg2","acc","pill","pilltx"))+"}"
    p=[f'<div class="kick">{html.escape(s["kicker"])}</div>']
    if s.get("big"):
        p.append(f'<div class="big" style="font-size:{bigsize(s["big"])}px">'+"<br>".join(re.sub(r"(^|\s)(vs)(\s|$)",r"\1<span>\2</span>\3",html.escape(l)) for l in s["big"])+'</div>')
    if s.get("rows"):
        p.append('<div class="rows">'+"".join(f'<div class="row"><span>{html.escape(a)}</span><span>{html.escape(b)}</span></div>' for a,b in s["rows"])+'</div>')
    if s.get("small"): p.append(f'<div class="small">{html.escape(s["small"])}</div>')
    return f'<!doctype html><html><head><meta charset=utf-8><style>{root}{CSS}</style></head><body><div class="top">{BALL}CRICKET LIFE <b>DAILY</b></div><div class="tag">{html.escape(tag)}</div><div class="main">{"".join(p)}</div><div class="handle">@CRICKETLIFEHQ</div></body></html>'
async def frames(spec,d):
    th={"home":team(spec.get("home","")),"away":team(spec.get("away","")),"brand":TEAMS["_brand"]}
    async with async_playwright() as p:
        b=await p.chromium.launch(**({"executable_path":"/usr/bin/google-chrome"} if os.path.exists("/usr/bin/google-chrome") else {}))
        pg=await b.new_page(viewport={"width":1080,"height":1920}); out=[]
        for i,s in enumerate(spec["scenes"]):
            t=th[s.get("theme","home")]; open(f"{d}/s.html","w").write(page(s,t,spec.get("tag","")))
            await pg.goto(f"file://{d}/s.html"); await pg.evaluate("document.fonts.ready")
            await pg.screenshot(path=f"{d}/{i}.png"); out.append(t["bg1"])
        await b.close(); return out
def main(specf,outf):
    spec=json.load(open(specf)); d=tempfile.mkdtemp(); bgs=asyncio.run(frames(spec,d))
    D=spec.get("scene_seconds",4.6); n=len(spec["scenes"]); tot=n*D; lst=[]
    for i,c in enumerate(bgs):
        vf=f"format=yuv420p,loop=-1:1,trim=duration={D},setpts=N/30/TB,zoompan=z='1+0.00025*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,fade=in:st=0:d=0.3:color={c.replace('#','0x')}[b];color=c=white@0.85:s=1080x16:r=30,format=yuva420p[bar];[b][bar]overlay=x='-w+W*({i*D}+t)/{tot}':y=1904:shortest=1,format=yuv420p"
        subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate","30","-i",f"{d}/{i}.png","-filter_complex",vf,"-c:v","libx264","-crf","22","-preset","veryfast","-pix_fmt","yuv420p","-r","30",f"{d}/v{i}.mp4"],check=True); lst.append(f"file {d}/v{i}.mp4")
    open(f"{d}/l.txt","w").write("\n".join(lst))
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",f"{d}/l.txt","-c","copy",f"{d}/v.mp4"],check=True)
    sys.path.insert(0,H); import music; music.DUR=tot; music.N=int(tot*music.SR)
    import random; r=random.Random(spec.get("seed",spec["id"]))
    leads=["rhodes","piano","bell","guitar"]; roots=[55,57,60,62,64]
    progs=[[(0,"maj7"),(9,"m7"),(5,"maj7"),(7,"add9")],[(0,"m9"),(8,"maj7"),(3,"maj7"),(10,"add9")],[(0,"add9"),(7,"add9"),(9,"m7"),(5,"maj7")],[(0,"maj7"),(5,"maj7"),(2,"m7"),(7,"add9")]]
    lead=r.choice(leads); music.make(r.choice([72,78,84,88]),r.choice(roots),r.choice(progs),lead,lead in("rhodes","bell") and r.random()<.7,r.randint(1,999),f"{d}/m.wav")
    tmp=outf+".tmp.mp4"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f"{d}/v.mp4","-i",f"{d}/m.wav","-map","0:v","-map","1:a","-c:v","copy","-af","loudnorm=I=-17:TP=-1.5","-ar","44100","-c:a","aac","-b:a","160k","-shortest",tmp],check=True)
    os.replace(tmp,outf); print(outf)
if __name__=="__main__": main(sys.argv[1],sys.argv[2])
