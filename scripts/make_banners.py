#!/usr/bin/env python3
"""
Renders the animated banners used in README.md into assets/:

    python scripts/make_banners.py          # all banners
    python scripts/make_banners.py stats    # only the stats (run daily by CI)

Only the standard library is needed. Edit the lists just below to change text.
GitHub plays SMIL animation inside <img> SVGs but never runs scripts.
"""
import base64
import datetime as dt
import html
import json
import math
import os
import random
import sys

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(R, "assets")

NAME = "SUBHAJIT MAHAPATRA"
ROLE = "DEVELOPER"
TAGLINE = "Full-stack systems, real-time apps and fine-tuned LLMs"
CHIPS_1 = ["Full-Stack", "Java", "Spring Boot", "React", "Angular", "Node.js", "REST APIs"]
CHIPS_2 = ["Python", "FastAPI", "Kafka", "Redis", "Docker", "Machine Learning", "LLM Fine-Tuning"]

# (layer, title, bullets)
LEFT = [
    ("CLIENT LAYER", "FRONTEND", ["React and Angular", "TypeScript", "WebRTC, WebSocket"]),
    ("SERVICE LAYER", "BACKEND", ["Java, Spring Boot", "Node.js, Express", "Python, FastAPI"]),
    ("DATA LAYER", "DATABASES", ["PostgreSQL, MySQL", "MongoDB", "Redis caching"]),
]
RIGHT = [
    ("ARCHITECTURE", "SYSTEM DESIGN", ["Microservices", "Kafka and CDC", "Rate limiting"]),
    ("INTELLIGENCE", "AI / ML", ["PyTorch", "LoRA and QLoRA", "RAG, Hugging Face"]),
    ("DELIVERY", "DEVOPS", ["Docker, Nginx", "AWS EC2 and S3", "CI/CD pipelines"]),
]

G, G2, DIM, INK, MUTED = "#ff3b4a", "#c01f30", "#4a1219", "#fff1f1", "#d0a0a4"
SANS = "Inter,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
esc = html.escape


def text(x, y, s, size, fill=INK, font=SANS, extra=""):
    return f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{fill}" font-family="{font}" {extra}>{esc(s)}</text>'


def shell(w, h, label, body, defs="", seed=1):
    rnd = random.Random(seed)
    dust = "".join(
        f'<circle cx="{rnd.uniform(20, w-20):.0f}" cy="{rnd.uniform(20, h-20):.0f}" r="{rnd.uniform(.7, 1.9):.1f}" fill="{G}" opacity=".35">'
        f'<animate attributeName="opacity" values=".1;.7;.1" dur="{rnd.uniform(3, 7):.1f}s" begin="-{rnd.uniform(0, 6):.1f}s" repeatCount="indefinite"/></circle>'
        for _ in range(26))
    c = 34
    m = 4
    corners = (f'M{m} {m+c}V{m+14}Q{m} {m} {m+14} {m}H{m+c} M{w-m-c} {m}H{w-m-14}Q{w-m} {m} {w-m} {m+14}V{m+c} '
               f'M{w-m} {h-m-c}V{h-m-14}Q{w-m} {h-m} {w-m-14} {h-m}H{w-m-c} M{m+c} {h-m}H{m+14}Q{m} {h-m} {m} {h-m-14}V{h-m-c}')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(label, True)}">'
            f'<defs><radialGradient id="bg" cx=".62" cy=".4" r=".8"><stop offset="0" stop-color="#3d0a11"/><stop offset=".55" stop-color="#16060a"/><stop offset="1" stop-color="#050203"/></radialGradient>'
            f'<pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="{G}" stroke-opacity=".05"/></pattern>'
            f'<filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
            f'<clipPath id="card"><rect width="{w}" height="{h}" rx="18"/></clipPath>{defs}</defs>'
            f'<g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="url(#bg)"/><rect width="{w}" height="{h}" fill="url(#grid)"/>{dust}{body}</g>'
            f'<rect x="{m}" y="{m}" width="{w-2*m}" height="{h-2*m}" rx="14" fill="none" stroke="{G2}" stroke-opacity=".5"/>'
            f'<path d="{corners}" fill="none" stroke="{G}" stroke-width="3" filter="url(#glow)"/></svg>')


def save(name, svg):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"assets/{name}: {len(svg)//1024} KB")


# ---------------------------------------------------------------- hero
def chips(items, y, dur, reverse=False):
    one, x = "", 0
    for s in items:
        w = len(s) * 9.1 + 38
        one += (f'<g transform="translate({x:.1f} 0)"><rect width="{w:.1f}" height="32" rx="16" fill="#1f080c" stroke="{G2}"/>'
                f'<circle cx="16" cy="16" r="3" fill="{G}"/>'
                + text(26, 21, s, 15, INK, MONO, f'textLength="{len(s)*9.1:.1f}"') + '</g>')
        x += w + 10
    a, b = (-x, 0) if reverse else (0, -x)
    return (f'<g mask="url(#fade)"><g transform="translate(56 {y})"><g>{one}<g transform="translate({x:.1f} 0)">{one}</g>'
            f'<animateTransform attributeName="transform" type="translate" from="{a:.1f} 0" to="{b:.1f} 0" dur="{dur}s" repeatCount="indefinite"/></g></g></g>')


def hero():
    w, h = 1280, 440
    with open(os.path.join(R, "source-cutout.webp"), "rb") as f:
        img = base64.b64encode(f.read()).decode()
    defs = (f'<linearGradient id="fg" x1="0" x2="1"><stop offset="0" stop-color="#000"/><stop offset=".05" stop-color="#fff"/><stop offset=".9" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
            f'<mask id="fade" maskUnits="userSpaceOnUse" x="50" y="0" width="730" height="{h}"><rect x="50" width="730" height="{h}" fill="url(#fg)"/></mask>'
            f'<radialGradient id="halo"><stop offset="0" stop-color="{G}" stop-opacity=".42"/><stop offset="1" stop-color="{G}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="scan" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{G}" stop-opacity="0"/><stop offset="1" stop-color="{G}" stop-opacity=".35"/></linearGradient>')
    cx = 1015
    b = f'<circle cx="{cx}" cy="215" r="290" fill="url(#halo)"/>'
    for r, d, dash in ((196, 40, "3 12"), (214, 60, "70 26")):
        b += (f'<circle cx="{cx}" cy="212" r="{r}" fill="none" stroke="{G}" stroke-opacity=".45" stroke-width="1.6" stroke-dasharray="{dash}">'
              f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} 212" to="{360 if d == 40 else -360} {cx} 212" dur="{d}s" repeatCount="indefinite"/></circle>')
    b += f'<image href="data:image/webp;base64,{img}" x="{cx-205}" y="30" width="410" height="410"/>'
    b += (f'<g><rect x="{cx-92}" y="0" width="184" height="26" fill="url(#scan)"/><path d="M{cx-92} 26h184" stroke="{G}" stroke-width="1.5"/>'
          f'<animateTransform attributeName="transform" type="translate" values="0 38;0 226;0 38" dur="6s" repeatCount="indefinite"/></g>')
    b += f'<path d="M{cx-92} 82V60h22M{cx+70} 60h22v22M{cx+92} 244v22h-22M{cx-70} 266h-22v-22" fill="none" stroke="{G}" stroke-width="2"/>'
    b += text(56, 92, "> hello, world. I am", 18, MUTED, MONO)
    b += text(54, 156, NAME, 58, INK, SANS, 'font-weight="800" textLength="690" lengthAdjust="spacingAndGlyphs" filter="url(#glow)"')
    # role is shown first, then clears and types itself again, on a loop
    cw, fs = 28, 42
    n = len(ROLE)
    ws = [cw * i for i in range(n + 1)]
    T = 9.0
    vals = [ws[-1]] + ws + [ws[-1]]
    keys = [0] + [.8 + i * .16 / T for i in range(n + 1)] + [1]
    anim = f'values="{{}}" keyTimes="{";".join(f"{k:.4f}" for k in keys)}" calcMode="discrete" dur="{T}s" repeatCount="indefinite"'
    b += f'<clipPath id="type"><rect x="56" y="172" height="60" width="{ws[-1]}"><animate attributeName="width" {anim.format(";".join(map(str, vals)))}/></rect></clipPath>'
    b += '<g clip-path="url(#type)">' + text(56, 217, ROLE, fs, G, MONO, f'font-weight="700" textLength="{ws[-1]-3}"') + '</g>'
    b += (f'<g><rect x="60" y="184" width="14" height="38" fill="{G}"><animate attributeName="opacity" values="1;0" calcMode="discrete" dur="1s" repeatCount="indefinite"/></rect>'
          f'<animateTransform attributeName="transform" type="translate" {anim.format(";".join(f"{v} 0" for v in vals))}/></g>')
    b += text(56, 262, TAGLINE, 19, MUTED)
    b += chips(CHIPS_1, 294, 34) + chips(CHIPS_2, 340, 40, True)
    save("hero.svg", shell(w, h, f"{NAME.title()}, Developer: {TAGLINE}", b, defs, 3))


# ---------------------------------------------------------------- expertise
def icon(kind, x, y):
    s = f'fill="none" stroke="{G}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
    d = {
        "FRONTEND": f'<rect x="0" y="4" width="64" height="46" rx="5" {s}/><path d="M0 16h64M24 26l-8 8 8 8M40 26l8 8-8 8" {s}/>',
        "BACKEND": "".join(f'<rect x="4" y="{i*18}" width="56" height="13" rx="3" {s}/><circle cx="13" cy="{i*18+6.5}" r="2.4" fill="{G}"><animate attributeName="opacity" values="1;.2;1" dur="1.6s" begin="{i*.4}s" repeatCount="indefinite"/></circle><path d="M34 {i*18+6.5}h18" {s}/>' for i in range(3)),
        "DATABASES": f'<ellipse cx="32" cy="8" rx="24" ry="8" {s}/><path d="M8 8v36c0 4.400 10.700 8 24 8s24-3.600 24-8V8M8 20c0 4.400 10.700 8 24 8s24-3.600 24-8M8 32c0 4.400 10.700 8 24 8s24-3.600 24-8" {s}/>',
        "SYSTEM DESIGN": f'<rect x="22" y="0" width="20" height="14" rx="3" {s}/><rect x="0" y="38" width="18" height="14" rx="3" {s}/><rect x="23" y="38" width="18" height="14" rx="3" {s}/><rect x="46" y="38" width="18" height="14" rx="3" {s}/><path d="M32 14v24M9 38V26h46v12" {s}/>',
        "AI / ML": f'<rect x="14" y="8" width="36" height="36" rx="5" {s}/><rect x="25" y="19" width="14" height="14" rx="2" fill="{G}"><animate attributeName="opacity" values=".3;1;.3" dur="2s" repeatCount="indefinite"/></rect><path d="M22 8V0M32 8V0M42 8V0M22 52v-8M32 52v-8M42 52v-8M14 16H6M14 26H6M14 36H6M58 16h-8M58 26h-8M58 36h-8" {s}/>',
        "DEVOPS": f'<path d="M32 26C22 8 2 10 2 26s20 18 30 0 30-16 30 0-20 18-30 0" {s} stroke-dasharray="14 6"><animate attributeName="stroke-dashoffset" from="40" to="0" dur="2s" repeatCount="indefinite"/></path>',
    }[kind]
    return f'<g transform="translate({x} {y})">{d}</g>'


def expertise():
    w, h = 1280, 700
    b = text(w/2, 74, "SOFTWARE DEVELOPMENT", 54, INK, SANS, 'text-anchor="middle" font-weight="800" textLength="860" filter="url(#glow)"')
    b += text(w/2, 108, "FRONTEND / BACKEND / DATABASES / SYSTEM DESIGN / AI / DEVOPS", 16, MUTED, MONO, 'text-anchor="middle" textLength="860"')
    b += f'<path d="M400 128H880" stroke="{G2}"/><path d="M640 121l7 7-7 7-7-7z" fill="{G}"/>'
    cw, ch, top, gap = 306, 150, 160, 22
    wires = ""
    for side, cards in ((36, LEFT), (w-36-cw, RIGHT)):
        for i, (layer, title, bl) in enumerate(cards):
            y = top + i * (ch + gap)
            b += (f'<rect x="{side}" y="{y}" width="{cw}" height="{ch}" rx="10" fill="#17080b" fill-opacity=".85" stroke="{G2}"/>'
                  f'<path d="M{side+16} {y}H{side+cw-16}" stroke="{G}" stroke-width="3"/>')
            b += text(side+18, y+26, layer, 11, MUTED, MONO, 'letter-spacing="1.5"')
            b += text(side+18, y+50, title, 20, INK, SANS, 'font-weight="800"')
            b += f'<path d="M{side+18} {y+61}h170" stroke="{DIM}"/>'
            for j, t in enumerate(bl):
                b += f'<circle cx="{side+22}" cy="{y+80+j*24}" r="2.600" fill="{G}"/>' + text(side+34, y+85+j*24, t, 16)
            b += icon(title, side+cw-84, y+72)
            cy = y + ch/2
            # wire from card to the architecture diagram
            ty = [270, 410, 560][i]
            x0, x1 = (side+cw, 412) if side < 600 else (side, 868)
            mx = (x0+x1)/2
            path = f"M{x0} {cy}C{mx} {cy} {mx} {ty} {x1} {ty}"
            wires += (f'<path d="{path}" fill="none" stroke="{G2}" stroke-dasharray="5 5"/><circle r="3.500" fill="#fff"><animateMotion path="{path}" dur="{2.6+i*.4}s" repeatCount="indefinite"/></circle>')
    b += wires
    # centre: request flowing through a microservice system
    b += f'<rect x="412" y="160" width="456" height="494" rx="16" fill="#0b0406" fill-opacity=".7" stroke="{G2}" stroke-dasharray="2 7"/>'

    def box(x, y, bw, bh, s, hot=False, size=14):
        return (f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="8" fill="{"#7a1420" if hot else "#17080b"}" stroke="{G}" stroke-width="1.500"/>'
                + text(x+bw/2, y+bh/2+5, s, size, INK, MONO, 'text-anchor="middle"'))
    paths = ["M540 226V268", "M740 226V268"]
    sx = [488, 589, 691, 792]
    paths += [f"M640 312C640 338 {x} 330 {x} 358" for x in sx]
    paths += [f"M{x} 400V446" for x in sx]
    dx = [510, 640, 770]
    paths += [f"M{x} 488V544" for x in dx]
    for i, p in enumerate(paths):
        b += f'<path id="p{i}" d="{p}" fill="none" stroke="{G2}" stroke-width="1.500"/>'
        b += (f'<circle r="3.200" fill="{"#fff" if i % 2 else G}"><animateMotion path="{p}" dur="{1.3+(i%4)*.35:.2f}s" begin="-{i*.37:.2f}s" repeatCount="indefinite"/></circle>')
    b += box(470, 184, 140, 42, "WEB APP") + box(670, 184, 140, 42, "MOBILE")
    b += box(470, 268, 340, 44, "API GATEWAY", True, 16)
    for x, s in zip(sx, ["AUTH", "CORE", "REALTIME", "AI"]):
        b += box(x-45, 358, 90, 42, s)
    b += box(443, 446, 394, 42, "EVENT BUS", True, 16)
    for x, s in zip(dx, ["SQL", "NOSQL", "CACHE"]):
        b += (f'<path d="M{x-46} 554v48c0 6 20.600 11 46 11s46-5 46-11v-48" fill="#17080b" stroke="{G}" stroke-width="1.500"/>'
              f'<ellipse cx="{x}" cy="554" rx="46" ry="11" fill="#7a1420" stroke="{G}" stroke-width="1.500"/>' + text(x, 592, s, 14, INK, MONO, 'text-anchor="middle"'))
    b += text(640, 639, "REQUEST  >  SERVICE  >  EVENT  >  STORE", 12, MUTED, MONO, 'text-anchor="middle"')
    save("expertise.svg", shell(w, h, "Software development: frontend, backend, databases, system design, AI and DevOps", b, seed=8))


# ---------------------------------------------------------------- stats
def nice(d):
    d = dt.date.fromisoformat(d)
    return f"{d:%b} {d.day}"


def stats():
    with open(os.path.join(R, "data", "contributions.json"), encoding="utf-8") as f:
        D = json.load(f)
    w, h = 1280, 560
    b = text(44, 66, "GitHub Stats", 36, INK, SANS, 'font-weight="800"')
    b += text(44, 94, "Subhajit Mahapatra, Developer", 17, MUTED)
    b += text(w-44, 66, "UPDATED " + D["generated_at"][:10], 14, MUTED, MONO, 'text-anchor="end"')
    cur, lon, best = D["current_streak"], D["longest_streak"], D["best_day"]

    def span(s):
        return f'{nice(s["start"])} to {nice(s["end"])}' if s.get("length") else "Next one starts today"
    tiles = [("Contributions", D["total_contributions"], "Past year"),
             ("Current streak", f'{cur["length"]} days', span(cur)),
             ("Longest streak", f'{lon["length"]} days', span(lon)),
             ("Active days", D["active_days"], f'Best day: {best["count"]} on {nice(best["date"])}')]
    tw = (w - 88 - 3*20) / 4
    for i, (k, v, sub) in enumerate(tiles):
        x = 44 + i*(tw+20)
        b += f'<rect x="{x}" y="122" width="{tw}" height="138" rx="12" fill="#17080b" fill-opacity=".85" stroke="{G2}"/><path d="M{x+16} 122h{tw-32}" stroke="{G}" stroke-width="3"/>'
        b += text(x+20, 154, k, 16, MUTED) + text(x+20, 206, str(v), 42, G, SANS, 'font-weight="800"') + text(x+20, 238, sub, 15)

    def bars(x0, bw, title, data):
        s = f'<rect x="{x0}" y="284" width="{bw}" height="236" rx="12" fill="#17080b" fill-opacity=".85" stroke="{G2}"/>' + text(x0+20, 316, title, 18, INK, SANS, 'font-weight="700"')
        mx = max([v for _, v in data] + [1])
        step = (bw-40)/len(data)
        for i, (lab, v) in enumerate(data):
            bh = max(2, 122*v/mx)
            x = x0+20+i*step
            top = v == mx and v
            s += (f'<rect x="{x+step*.17:.1f}" y="{486-bh:.1f}" width="{step*.66:.1f}" height="{bh:.1f}" rx="3" fill="{G if top else G2}">'
                  f'<animate attributeName="height" from="0" to="{bh:.1f}" dur=".9s" calcMode="spline" keyTimes="0;1" keySplines=".2 .8 .2 1"/>'
                  f'<animate attributeName="y" from="486" to="{486-bh:.1f}" dur=".9s" calcMode="spline" keyTimes="0;1" keySplines=".2 .8 .2 1"/></rect>')
            s += text(x+step/2, 478-bh, str(v), 13, INK, SANS, 'text-anchor="middle"') + text(x+step/2, 506, lab, 13, MUTED, SANS, 'text-anchor="middle"')
        return s
    months = [(dt.date.fromisoformat(m["month"]+"-01").strftime("%b"), m["total"]) for m in D["monthly"][-12:]]
    wd = [0]*7
    for d in D["days"]:
        wd[dt.date.fromisoformat(d["date"]).weekday()] += d["count"]
    b += bars(44, 760, "Contributions by month", months)
    b += bars(824, w-44-824, "By weekday", list(zip(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], wd)))
    save("stats.svg", shell(w, h, f'GitHub stats: {D["total_contributions"]} contributions in the past year, longest streak {lon["length"]} days', b, seed=5))


# ---------------------------------------------------------------- footer
def footer():
    w, h = 1280, 120

    def wave(y, a, k):
        pts = " ".join(f"L{x} {y + a*math.sin(2*math.pi*x/640 + k):.1f}" for x in range(0, 2561, 32))
        return f"M0 {h} {pts} L2560 {h}Z"
    b = ""
    for y, a, k, o, d in ((46, 16, 0, .3, 16), (62, 14, 2, .5, 11), (80, 10, 4, 1, 8)):
        b += (f'<path d="{wave(y, a, k)}" fill="url(#f)" opacity="{o}"><animateTransform attributeName="transform" type="translate" from="0 0" to="-1280 0" dur="{d}s" repeatCount="indefinite"/></path>')
    save("footer.svg", f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Wave footer"><defs><linearGradient id="f" x1="0" x2="1"><stop offset="0" stop-color="#3d0a11"/><stop offset=".5" stop-color="{G2}"/><stop offset="1" stop-color="#3d0a11"/></linearGradient></defs>{b}</svg>')


ALL = {"hero": hero, "expertise": expertise, "stats": stats, "footer": footer}
if __name__ == "__main__":
    for n in sys.argv[1:] or ALL:
        ALL[n]()
