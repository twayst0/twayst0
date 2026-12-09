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
            bars.append(f'<polygon points="{poly(top)}" fill="#141418" stroke="#fff" stroke-opacity=".04"/>')
            continue
        t = min(c / cap, 1.0)
        h = 6 + (HMAX - 6) * math.sqrt(t)
        lvl = 0.25 + 0.75 * t
        topc = int(52 + 196 * lvl)
        frontc = int(14 + 30 * lvl)
        sidec = int(7 + 16 * lvl)
        top = [P(u0, v0, h), P(u1, v0, h), P(u1, v1, h), P(u0, v1, h)]
        front = [P(u0, v1, h), P(u1, v1, h), P(u1, v1, 0), P(u0, v1, 0)]
        side = [P(u1, v0, h), P(u1, v1, h), P(u1, v1, 0), P(u1, v0, 0)]
        delay = 0.35 + wi * 0.028 + wd * 0.012
        pulse = 1.2 + wi * 0.09
        tc = f"#{topc:02x}{topc:02x}{min(255, topc + 6):02x}"
        bars.append(
            f'<g class="b" style="animation-delay:{delay:.2f}s">'
            f'<polygon points="{poly(front)}" fill="#{frontc:02x}{frontc:02x}{frontc+3:02x}"/>'
            f'<polygon points="{poly(front)}" fill="url(#sheen)"/>'
            f'<polygon points="{poly(side)}" fill="#{sidec:02x}{sidec:02x}{sidec+2:02x}"/>'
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
            ticks.append(text(name, "mono", 10.5, x - 4, y + 14, "#5c5c66", anchor="middle")[0])
        last = m

    longest, current = streaks(days)
    best = max(counts) if counts else 0
    updated = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")

    big, big_w = text(f"{total:,}" if total is not None else "...", "display", 58, 48, 132, "url(#silverV)", tracking=-0.02)
    lab, _ = text("contributions in the last year" if total is not None else "waiting for the first daily sync", "mono", 13, 48, 160, "#8b8b94")
    head, _ = text("// 03 / activity skyline", "mono", 13, 48, 50, "#6c6c75")
    stats = []
    sx = W - 48
    for i, (k, v) in enumerate([("longest streak", f"{longest}d"), ("current streak", f"{current}d"), ("best day", f"{best}")]):
        y = 92 + i * 30
        stats.append(text(v, "monob", 16, sx, y, "#f4f4f7", anchor="end")[0])
        stats.append(text(k, "mono", 12.5, sx - 64, y - 1, "#6c6c75", anchor="end")[0])
    foot, _ = text(f"auto-updated daily by github actions  ·  {updated}", "mono", 11, 48, H - 26, "#4d4d55")

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{login}: {total or 0} contributions in the last year, longest streak {longest} days">
<title>{login} — activity skyline</title>
<defs>
  <clipPath id="card"><rect width="{W}" height="{H}" rx="28"/></clipPath>
  <radialGradient id="bg" cx="50%" cy="30%" r="80%">
    <stop offset="0" stop-color="#121216"/><stop offset=".6" stop-color="#08080a"/><stop offset="1" stop-color="#030304"/>
  </radialGradient>
  <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="11" cy="11" r="1.05" fill="#fff"/></pattern>
  <radialGradient id="dotFade" cx="50%" cy="45%" r="65%">
    <stop offset="0" stop-color="#fff" stop-opacity=".1"/><stop offset=".75" stop-color="#fff" stop-opacity=".03"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </radialGradient>
  <mask id="dotMask"><rect width="{W}" height="{H}" fill="url(#dotFade)"/></mask>
  <linearGradient id="silverV" x1="0" y1="1" x2="0" y2="0">
    <stop offset="0" stop-color="#f6f6f9"/><stop offset="1" stop-color="#8f8f99"/>
  </linearGradient>
  <linearGradient id="plateTop" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#17171b"/><stop offset="1" stop-color="#0b0b0d"/>
  </linearGradient>
  <linearGradient id="sheen" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity=".22"/><stop offset=".35" stop-color="#fff" stop-opacity=".04"/><stop offset="1" stop-color="#000" stop-opacity=".3"/>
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
  <rect width="{W}" height="{H}" fill="url(#bg)"/>
  <rect width="{W}" height="{H}" fill="url(#dots)" mask="url(#dotMask)"/>
  <polygon points="{poly([P(-1, 8.5, -16), P(n + 1, 8.5, -16), P(n + 1, 2, -16), P(-1, 2, -16)])}" fill="#000" opacity=".9" filter="url(#blur)"/>
  <polygon points="{poly(plate_front)}" fill="#0e0e11"/>
  <polygon points="{poly(plate_side)}" fill="#08080a"/>
  <polygon points="{poly(plate)}" fill="url(#plateTop)" stroke="#fff" stroke-opacity=".12"/>
  <polyline points="{poly([P(-0.6, 7.6), P(-0.6, -0.6), P(n + 0.6, -0.6)])}" fill="none" stroke="#fff" stroke-opacity=".25"/>
  {''.join(ticks)}
  {''.join(bars)}
  {head}{big}{lab}{''.join(stats)}{foot}
  <rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="27.5" fill="none" stroke="#fff" stroke-opacity=".09"/>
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
