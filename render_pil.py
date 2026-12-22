"""Render a Cricket Life Daily Short without a browser (Pillow draws the same layout as render.py's HTML).
usage: python3 render_pil.py <repo_dir> spec.json out.mp4"""
import sys, os, re, types
REPO = os.path.abspath(sys.argv[1]); sys.path.insert(0, REPO)
from PIL import Image, ImageDraw, ImageFont
import render  # reuses render.py's team colours, ffmpeg steps and music

FD = REPO + "/node_modules/@fontsource/"
def font(name, size):
    p = {"anton": "anton/files/anton-latin-400-normal.woff", "i500": "inter/files/inter-latin-500-normal.woff",
         "i800": "inter/files/inter-latin-800-normal.woff"}[name]
    return ImageFont.truetype(FD + p, size)

S = 2  # supersample
W, H = 1080 * S, 1920 * S
def rgb(h): h = h.lstrip("#"); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def rgba(h, a): return rgb(h) + (int(a * 255),)
WHITE = "#FFFFFF"

def text_w(f, s, ls=0): return f.getlength(s) + ls * S * max(len(s) - 1, 0)
def draw_text(d, x, y, s, f, fill, ls=0):
    """draw at top-left (x,y) with letter spacing; y is the line box top"""
    if not ls:
        d.text((x, y), s, font=f, fill=fill); return
    for ch in s:
        d.text((x, y), ch, font=f, fill=fill); x += f.getlength(ch) + ls * S

def wrap(f, s, maxw):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if f.getlength(t) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def ball(size):
    b = Image.new("RGBA", (200 * 4, 200 * 4), (0, 0, 0, 0)); d = ImageDraw.Draw(b); k = 4
    d.ellipse((4 * k, 4 * k, 196 * k, 196 * k), fill="#C8102E")
    d.ellipse((46 * k, 40 * k, 98 * k, 92 * k), fill=(255, 255, 255, 36))
    def bez(p0, p1, p2, p3):
        return [tuple(k * ((1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t**2*c + t**3*e) for a, b, c, e in zip(p0, p1, p2, p3)) for t in [i/60 for i in range(61)]]
    for pts, wd in ((((58,14),(92,60),(92,140),(58,186)), 6), (((142,14),(108,60),(108,140),(142,186)), 6),
                    (((68,20),(100,62),(100,138),(68,180)), 3.5), (((132,20),(100,62),(100,138),(132,180)), 3.5)):
        d.line(bez(*pts), fill="#F4EFE3", width=int(wd * k), joint="curve")
    return b.resize((size, size), Image.LANCZOS)

def scene(s, th, tag):
    bg1, bg2, acc, pill, pilltx = (th[k] for k in ("bg1", "bg2", "acc", "pill", "pilltx"))
    im = Image.new("RGB", (W, H), rgb(bg1)); d = ImageDraw.Draw(im, "RGBA")
    for i, x in enumerate(range(0, W, 135 * S)):
        d.rectangle((x, 0, x + 135 * S, H), fill=rgb(bg1 if i % 2 == 0 else bg2))
    # top brand line
    fa = font("anton", 44 * S); a, b = "CRICKET LIFE ", "DAILY"
    tw = 64 * S + 20 * S + text_w(fa, a, 2) + 2 * S + text_w(fa, b, 2)
    x = (W - tw) / 2; ytop = 120 * S
    bl = ball(64 * S); im.paste(bl, (int(x), ytop), bl); x += 84 * S
    asc, desc = fa.getmetrics(); ty = ytop + (64 * S - (asc + desc)) / 2
    draw_text(d, x, ty, a, fa, WHITE, 2); x += text_w(fa, a, 2) + 2 * S
    draw_text(d, x, ty, b, fa, acc, 2)
    # tag
    ft = font("i800", 30 * S); draw_text(d, (W - text_w(ft, tag, 6)) / 2, 210 * S, tag, ft, (255, 255, 255, 191), 6)
    # main column blocks: (height, painter)
    blocks = []; MW = 920 * S
    fk = font("i800", 36 * S); kt = s["kicker"]; kw = text_w(fk, kt, 8) + 60 * S; ka, kd = fk.getmetrics(); kh = ka + kd + 28 * S
    def pk(y, kw=kw, kh=kh):
        x0 = (W - kw) / 2; d.rounded_rectangle((x0, y, x0 + kw, y + kh), radius=kh / 2, fill=pill)
        draw_text(d, x0 + 30 * S, y + 14 * S, kt, fk, pilltx, 8)
    blocks.append((kh, pk))
    if s.get("big"):
        lines = [l.upper() for l in s["big"]]; sz = render.bigsize(s["big"]) * S; fb = font("anton", sz); lh = sz * 1.02
        def pb(y, lines=lines, fb=fb, lh=lh):
            for i, l in enumerate(lines):
                parts = re.split(r"((?:^|(?<=\s))VS(?=\s|$))", l); tw = fb.getlength(l); x = (W - tw) / 2
                asc, desc = fb.getmetrics(); yy = y + i * lh + (lh - (asc + desc)) / 2
                for p in parts:
                    d.text((x, yy), p, font=fb, fill=acc if p == "VS" else WHITE); x += fb.getlength(p)
        blocks.append((lh * len(lines), pb))
    if s.get("rows"):
        fl = font("i800", 42 * S); fr = font("anton", 52 * S); ra, rd = fr.getmetrics(); rh = ra + rd + 44 * S
        def pr(y, rows=s["rows"]):
            for i, (l, r) in enumerate(rows):
                yy = y + i * (rh + 16 * S); x0, x1 = (W - MW) / 2, (W + MW) / 2
                d.rounded_rectangle((x0, yy, x1, yy + rh), radius=22 * S, fill=(255, 255, 255, 20), outline=(255, 255, 255, 56), width=2 * S)
                la, ld = fl.getmetrics(); d.text((x0 + 34 * S, yy + (rh - la - ld) / 2), l, font=fl, fill=WHITE)
                d.text((x1 - 34 * S - fr.getlength(r), yy + 22 * S), r, font=fr, fill=acc)
        blocks.append((len(s["rows"]) * rh + (len(s["rows"]) - 1) * 16 * S, pr))
    if s.get("small"):
        fs = font("i500", 44 * S); lines = wrap(fs, s["small"], 900 * S); lh = 44 * 1.3 * S
        def ps(y, lines=lines):
            asc, desc = fs.getmetrics()
            for i, l in enumerate(lines):
                d.text(((W - fs.getlength(l)) / 2, y + i * lh + (lh - asc - desc) / 2), l, font=fs, fill=(255, 255, 255, 217))
        blocks.append((lh * len(lines), ps))
    total = sum(h for h, _ in blocks) + 40 * S * (len(blocks) - 1); y = 300 * S + (1150 * S - total) / 2
    for h, p in blocks: p(y); y += h + 40 * S
    fh = font("i800", 36 * S); hd = "@CRICKETLIFEHQ"; draw_text(d, (W - text_w(fh, hd, 3)) / 2, 1500 * S, hd, fh, (255, 255, 255, 204), 3)
    return im.resize((1080, 1920), Image.LANCZOS)

async def frames(spec, dirn):
    th = {"home": render.team(spec.get("home", "")), "away": render.team(spec.get("away", "")), "brand": render.TEAMS["_brand"]}
    out = []
    for i, s in enumerate(spec["scenes"]):
        t = th[s.get("theme", "home")]; scene(s, t, spec.get("tag", "")).save(f"{dirn}/{i}.png"); out.append(t["bg1"])
    return out

render.frames = frames
if __name__ == "__main__": render.main(sys.argv[2], sys.argv[3])
