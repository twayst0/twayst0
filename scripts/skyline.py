#!/usr/bin/env python3
"""Render the last 12 months of GitHub contributions as an animated 2.5D skyline (assets/skyline.svg).

Runs in GitHub Actions with only the standard library:
    GITHUB_TOKEN=... python scripts/skyline.py twayst0
For a local preview without a token:
    python scripts/skyline.py twayst0 --demo
"""
import datetime as dt
import json
import math
import os
import random
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "assets", "skyline.svg")
GLYPHS = json.load(open(os.path.join(HERE, "glyphs.json")))

QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{contributionCount date weekday}}}}}}"""


# ---------------------------------------------------------------- data
def fetch(login):
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        raise SystemExit("GITHUB_TOKEN is not set (use --demo for a local preview)")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "skyline"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    if "errors" in payload:
        raise SystemExit(f"GraphQL error: {payload['errors']}")
    cal = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    return cal["totalContributions"], cal["weeks"], days


def demo():
    rnd = random.Random(7)
    end = dt.date.today()
    start = end - dt.timedelta(days=364 + (end.weekday() + 1) % 7)
    weeks, cur, days = [], [], []
    d = start
    while d <= end:
        wd = (d.weekday() + 1) % 7
        burst = 1 + 2.2 * math.sin(d.toordinal() / 23) ** 2
        c = 0 if rnd.random() < 0.35 else int(rnd.expovariate(0.25) * burst)
        day = {"contributionCount": c, "date": d.isoformat(), "weekday": wd}
        cur.append(day)
        days.append(day)
        if wd == 6:
            weeks.append({"contributionDays": cur})
            cur = []
        d += dt.timedelta(days=1)
    if cur:
        weeks.append({"contributionDays": cur})
    return sum(x["contributionCount"] for x in days), weeks, days


def streaks(days):
    longest = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        longest = max(longest, run)
    current = 0
    for i, d in enumerate(reversed(days)):
        if d["contributionCount"]:
            current += 1
        elif i == 0:
            continue  # today may simply not have activity yet
        else:
            break
    return longest, current


# ---------------------------------------------------------------- text as paths
def text(s, font, size, x, y, fill, anchor="start", tracking=0.0, extra=""):
    f = GLYPHS[font]
    k = size / f["upm"]
    adv = [f["glyphs"].get(c, f["glyphs"][" "])[0] + tracking * f["upm"] for c in s]
    width = (sum(adv) - (tracking * f["upm"] if s else 0)) * k
    if anchor == "middle":
        x -= width / 2
    elif anchor == "end":
        x -= width
    parts, cx = [], 0.0
    for c, a in zip(s, adv):
        g = f["glyphs"].get(c)
        if g and g[1]:
            parts.append(f'<path transform="translate({cx:.0f} 0)" d="{g[1]}"/>')
        cx += a
    return f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.5f} {-k:.5f})" fill="{fill}"{extra}>{"".join(parts)}</g>', width


# ---------------------------------------------------------------- colour + clouds
def mix(a, b, t):
    a = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def cloud(cx, cy, w, h, seed=0, opacity=1.0, density=1.0):
    rnd = random.Random(seed)
    n = max(6, int(w / 18 * density))
    puffs = []
    for i in range(n):
        t = (i + rnd.random() * 0.8) / n * 2 - 1
        dome = max(0.0, 1 - t * t) ** 0.8
        r = (h * 0.22 + h * 0.5 * dome) * (0.55 + rnd.random() * 0.7)
        puffs.append((cx + t * w / 2, cy - r * 0.55 - h * 0.18 * dome * rnd.random(), r))
    for i in range(max(2, n // 3)):
        t = rnd.uniform(-0.55, 0.55)
        dome = 1 - t * t
        r = h * rnd.uniform(0.32, 0.5) * (0.6 + 0.4 * dome)
        puffs.append((cx + t * w / 2, cy - h * (0.45 + 0.4 * dome) * rnd.uniform(0.8, 1.05) + r * 0.4, r))
    puffs.sort(key=lambda p: p[1] + p[2])
    out = [f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" fill="url(#puffBall)"/>' for x, y, r in puffs]
    for i in range(3):
        t = (i - 1) * 0.42
        out.append(f'<ellipse cx="{cx + t*w/2:.0f}" cy="{cy - h*0.42:.0f}" rx="{w*0.26:.0f}" ry="{h*0.42:.0f}" fill="url(#puff)" opacity=".75"/>')
    op = f' opacity="{opacity}"' if opacity < 1 else ""
    return f'<g{op}>{"".join(out)}</g>'


def drift(content, W, dur):
    return (f'<g><animateTransform attributeName="transform" type="translate" values="0 0;{-W} 0" dur="{dur}s" '
            f'repeatCount="indefinite"/>{content}<g transform="translate({W} 0)">{content}</g></g>')


NAVY, BLUE, SLATE, MIST = "#12345e", "#2f7fe6", "#5d7896", "#8aa6c4"


# ---------------------------------------------------------------- render
def render(login, total, weeks, days):
    W, H = 1200, 470
    # axonometric axes: weeks run right and slightly down, weekdays run toward the viewer (down-left)
    ang_u, ang_v = math.radians(9), math.radians(146)
    LU, LV = 17.2, 15.5
    ux, uy = LU * math.cos(ang_u), LU * math.sin(ang_u)
    vx, vy = LV * math.cos(ang_v), LV * math.sin(ang_v)
    OX, OY = 250, 236
    FOOT = 0.74
    HMAX = 86

    counts = [d["contributionCount"] for d in days]
    nz = sorted(c for c in counts if c)
    peak = max(nz) if nz else 1
    cap = nz[int(len(nz) * 0.96)] if nz else 1  # avoid one huge day flattening everything
    cap = max(cap, 1)

    def P(u, v, h=0.0):
        return OX + u * ux + v * vx, OY + u * uy + v * vy - h

    def poly(pts):
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)

    cells = []
    for wi, w in enumerate(weeks):
        for d in w["contributionDays"]:
            cells.append((wi, d["weekday"], d["contributionCount"], d["date"]))
    cells.sort(key=lambda c: (c[1], c[0]))

    pad = (1 - FOOT) / 2
    bars = []
    for wi, wd, c, date in cells:
        u0, v0 = wi + pad, wd + pad
        u1, v1 = u0 + FOOT, v0 + FOOT
        if c == 0:
            top = [P(u0, v0, 1.5), P(u1, v0, 1.5), P(u1, v1, 1.5), P(u0, v1, 1.5)]
            bars.append(f'<polygon points="{poly(top)}" fill="#ffffff" fill-opacity=".7" stroke="#9cc4ee" stroke-opacity=".35"/>')
            continue
        t = min(c / cap, 1.0)
        h = 6 + (HMAX - 6) * math.sqrt(t)
        lvl = 0.4 + 0.6 * t
        top = [P(u0, v0, h), P(u1, v0, h), P(u1, v1, h), P(u0, v1, h)]
        front = [P(u0, v1, h), P(u1, v1, h), P(u1, v1, 0), P(u0, v1, 0)]
        side = [P(u1, v0, h), P(u1, v1, h), P(u1, v1, 0), P(u1, v0, 0)]
        delay = 0.35 + wi * 0.028 + wd * 0.012
        pulse = 1.2 + wi * 0.09
        tc = mix("#cfe6ff", "#2f7fe6", lvl)
        fc = mix("#f4f9ff", "#8fc0f5", lvl)
        sc = mix("#d6e8fb", "#5b97d8", lvl)
        bars.append(
            f'<g class="b" style="animation-delay:{delay:.2f}s">'
            f'<polygon points="{poly(front)}" fill="{fc}"/>'
            f'<polygon points="{poly(front)}" fill="url(#sheen)"/>'
            f'<polygon points="{poly(side)}" fill="{sc}"/>'
            f'<polygon points="{poly(top)}" fill="{tc}"/>'
            f'<polygon class="p" style="animation-delay:{pulse:.2f}s" points="{poly(top)}" fill="#fff"/>'
            f"<title>{date}: {c}</title></g>"
        )

    # ground plate under the city
    n = len(weeks)
    plate = [P(-0.6, -0.6), P(n + 0.6, -0.6), P(n + 0.6, 7.6), P(-0.6, 7.6)]
    plate_front = [P(-0.6, 7.6), P(n + 0.6, 7.6), P(n + 0.6, 7.6, -7), P(-0.6, 7.6, -7)]
    plate_side = [P(n + 0.6, -0.6), P(n + 0.6, 7.6), P(n + 0.6, 7.6, -7), P(n + 0.6, -0.6, -7)]

    # month ticks along the back edge
    ticks = []
    last = None
    for wi, w in enumerate(weeks):
        m = w["contributionDays"][0]["date"][:7]
        if m != last and wi > 0:
            name = dt.date.fromisoformat(m + "-01").strftime("%b").lower()
            x, y = P(wi, 8.3)
            ticks.append(text(name, "mono", 10.5, x - 4, y + 14, SLATE, anchor="middle")[0])
        last = m

    longest, current = streaks(days)
    best = max(counts) if counts else 0
    
    big, big_w = text(f"{total:,}" if total is not None else "...", "display", 58, 48, 112, "url(#ink)", tracking=-0.02)
    lab, _ = text("contributions in the last year" if total is not None else "waiting for the first daily sync", "mono", 13, 48, 140, SLATE)
    stats = []
    sx = W - 48
    for i, (k, v) in enumerate([("longest streak", f"{longest}d"), ("current streak", f"{current}d"), ("best day", f"{best}")]):
        y = 72 + i * 30
        stats.append(text(v, "monob", 16, sx, y, NAVY, anchor="end")[0])
        stats.append(text(k, "mono", 12.5, sx - 64, y - 1, SLATE, anchor="end")[0])
    clouds_back = "".join([cloud(140, 250, 200, 50, 91, .7), cloud(620, 150, 170, 40, 92, .55), cloud(1000, 210, 210, 48, 93, .6)])
    clouds_front = "".join([cloud(90, 540, 420, 120, 94), cloud(560, 548, 380, 96, 95, .9), cloud(1020, 540, 440, 120, 96)])

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{login}: {total or 0} contributions in the last year, longest streak {longest} days">
<title>{login} — activity skyline</title>
<defs>
  <clipPath id="card"><rect width="{W}" height="{H}" rx="28"/></clipPath>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#cfe6ff"/><stop offset=".55" stop-color="#e3f1ff"/><stop offset="1" stop-color="#c2e0ff"/>
  </linearGradient>
  <radialGradient id="sun" cx="82%" cy="6%" r="60%">
    <stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset=".25" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="puff" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="#fff" stop-opacity=".92"/><stop offset=".8" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="puffBall" cx="50%" cy="50%" r="50%" fx="40%" fy="30%">
    <stop offset="0" stop-color="#fff"/><stop offset=".42" stop-color="#fff"/><stop offset=".7" stop-color="#f3f8fd" stop-opacity=".97"/>
    <stop offset=".86" stop-color="#dfeaf6" stop-opacity=".75"/><stop offset="1" stop-color="#d4e3f3" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="ink" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#3d8ff0"/><stop offset="1" stop-color="#12345e"/>
  </linearGradient>
  <linearGradient id="plateTop" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#ffffff" stop-opacity=".9"/><stop offset="1" stop-color="#e6f2ff" stop-opacity=".85"/>
  </linearGradient>
  <linearGradient id="sheen" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".4" stop-color="#fff" stop-opacity=".08"/><stop offset="1" stop-color="#2b5f99" stop-opacity=".12"/>
  </linearGradient>
  <filter id="blur" x="-20%" y="-50%" width="140%" height="200%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="14"/></filter>
  <style>
    .b {{ transform-box: fill-box; transform-origin: 50% 100%; animation: grow 1.1s cubic-bezier(.2,.8,.2,1) both; }}
    @keyframes grow {{ from {{ transform: scaleY(.04); opacity: 0; }} 30% {{ opacity: 1; }} }}
    .p {{ opacity: 0; animation: pulse 7s ease-in-out infinite; }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 0; }} 6% {{ opacity: .55; }} 16% {{ opacity: 0; }} }}
  </style>
</defs>
<g clip-path="url(#card)">
  <rect width="{W}" height="{H}" fill="url(#sky)"/>
  <rect width="{W}" height="{H}" fill="url(#sun)"/>
  {drift(clouds_back, W, 140)}
  <polygon points="{poly([P(-1, 8.5, -16), P(n + 1, 8.5, -16), P(n + 1, 2, -16), P(-1, 2, -16)])}" fill="#2b5f99" opacity=".25" filter="url(#blur)"/>
  <polygon points="{poly(plate_front)}" fill="#b9d8f8"/>
  <polygon points="{poly(plate_side)}" fill="#8fbdee"/>
  <polygon points="{poly(plate)}" fill="url(#plateTop)" stroke="#fff" stroke-width="1.5"/>
  {''.join(ticks)}
  {''.join(bars)}
  {drift(clouds_front, W, 110)}
  {big}{lab}{''.join(stats)}
  <rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="27.25" fill="none" stroke="#fff" stroke-opacity=".9" stroke-width="1.5"/>
  <rect x="2" y="2" width="{W-4}" height="{H-4}" rx="26" fill="none" stroke="#7fb4ea" stroke-opacity=".18"/>
</g>
</svg>'''


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    login = args[0] if args else os.environ.get("GITHUB_REPOSITORY_OWNER", "twayst0")
    if "--empty" in sys.argv:  # placeholder until the first workflow run
        total, weeks, days = demo()
        for d in days:
            d["contributionCount"] = 0
        total = None
    else:
        total, weeks, days = demo() if "--demo" in sys.argv else fetch(login)
    svg = render(login, total, weeks, days)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write(svg)
    print(f"wrote {OUT}: {total or 0} contributions, {len(svg)//1024} KB")


if __name__ == "__main__":
    main()
