"""Shared light-sky theme: palette, card frame, procedural soft clouds."""
import math
import random

NAVY = "#12345e"
BLUE = "#2f7fe6"
SLATE = "#5d7896"
MIST = "#8aa6c4"


def sky_defs(W, H, top="#9ad0ff", mid="#cfe8ff", bottom="#f3f9ff"):
    return f'''
  <clipPath id="card"><rect width="{W}" height="{H}" rx="28"/></clipPath>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{top}"/><stop offset=".55" stop-color="{mid}"/><stop offset="1" stop-color="{bottom}"/>
  </linearGradient>
  <radialGradient id="sun" cx="82%" cy="6%" r="60%">
    <stop offset="0" stop-color="#fff" stop-opacity=".95"/><stop offset=".25" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="puff" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="#fff" stop-opacity=".92"/><stop offset=".8" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="puffShade" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="#b9d3ee"/><stop offset=".55" stop-color="#c4daf1" stop-opacity=".85"/><stop offset="1" stop-color="#cfe2f5" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="puffBall" cx="50%" cy="50%" r="50%" fx="40%" fy="30%">
    <stop offset="0" stop-color="#fff"/><stop offset=".42" stop-color="#fff"/><stop offset=".7" stop-color="#f3f8fd" stop-opacity=".97"/>
    <stop offset=".86" stop-color="#dfeaf6" stop-opacity=".75"/><stop offset="1" stop-color="#d4e3f3" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="cloudBase" cx="50%" cy="70%" r="55%">
    <stop offset="0" stop-color="#bcd3ec" stop-opacity=".55"/><stop offset=".6" stop-color="#cadcf0" stop-opacity=".3"/><stop offset="1" stop-color="#d6e6f6" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="puffHi" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="glass" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity=".82"/><stop offset="1" stop-color="#f4f9ff" stop-opacity=".66"/>
  </linearGradient>
  <linearGradient id="glassEdge" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity=".35"/>
  </linearGradient>
  <radialGradient id="orbBlue" cx="34%" cy="28%" r="80%">
    <stop offset="0" stop-color="#ffffff"/><stop offset=".12" stop-color="#cfe9ff"/><stop offset=".45" stop-color="#5fadff"/><stop offset=".8" stop-color="#2a74db"/><stop offset="1" stop-color="#1b5cbc"/>
  </radialGradient>
  <radialGradient id="orbRim" cx="55%" cy="105%" r="60%">
    <stop offset="0" stop-color="#fff" stop-opacity=".75"/><stop offset=".6" stop-color="#fff" stop-opacity=".08"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </radialGradient>
  <filter id="soft" x="-50%" y="-50%" width="200%" height="200%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="1.4"/></filter>
  <filter id="shadowBlue" x="-30%" y="-30%" width="160%" height="190%" color-interpolation-filters="sRGB">
    <feGaussianBlur in="SourceAlpha" stdDeviation="10"/><feOffset dy="10" result="b"/>
    <feFlood flood-color="#2b5f99" flood-opacity=".18"/><feComposite in2="b" operator="in"/>
  </filter>'''


def frame_open(W, H):
    return (f'<g clip-path="url(#card)"><rect width="{W}" height="{H}" fill="url(#sky)"/>'
            f'<rect width="{W}" height="{H}" fill="url(#sun)"/>')


def frame_close(W, H):
    return (f'<rect x=".75" y=".75" width="{W-1.5}" height="{H-1.5}" rx="27.25" fill="none" stroke="#fff" stroke-opacity=".9" stroke-width="1.5"/>'
            f'<rect x="2" y="2" width="{W-4}" height="{H-4}" rx="26" fill="none" stroke="#7fb4ea" stroke-opacity=".18"/></g>')


def cloud(cx, cy, w, h, seed=0, opacity=1.0, shade=True, density=1.0, soft=False):
    """A cumulus made of shaded radial-gradient puffs (no filters, cheap to animate).
    soft=True gives a hazy wisp instead of a defined cumulus."""
    rnd = random.Random(seed)
    n = max(6, int(w / 18 * density))
    puffs = []
    for i in range(n):
        t = (i + rnd.random() * 0.8) / n * 2 - 1
        x = cx + t * w / 2
        dome = max(0.0, 1 - t * t) ** 0.8
        r = (h * 0.22 + h * 0.5 * dome) * (0.55 + rnd.random() * 0.7)
        y = cy - r * 0.55 - h * 0.18 * dome * rnd.random()
        puffs.append((x, y, r))
    for i in range(max(2, n // 3)):  # crown
        t = rnd.uniform(-0.55, 0.55)
        dome = 1 - t * t
        r = h * rnd.uniform(0.32, 0.5) * (0.6 + 0.4 * dome)
        puffs.append((cx + t * w / 2, cy - h * (0.45 + 0.4 * dome) * rnd.uniform(0.8, 1.05) + r * 0.4, r))
    puffs.sort(key=lambda p: p[1] + p[2])  # top first, lower puffs overlap them
    grad = "puff" if soft else "puffBall"
    out = []
    out += [f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.0f}" fill="url(#{grad})"/>' for x, y, r in puffs]
    if shade and not soft:
        # smooth the inside so only the silhouette stays bumpy
        for i in range(3):
            t = (i - 1) * 0.42
            out.append(f'<ellipse cx="{cx + t*w/2:.0f}" cy="{cy - h*0.42:.0f}" rx="{w*0.26:.0f}" ry="{h*0.42:.0f}" fill="url(#puff)" opacity=".75"/>')
        out.append(f'<ellipse cx="{cx:.0f}" cy="{cy - h*0.16:.0f}" rx="{w*0.5:.0f}" ry="{h*0.3:.0f}" fill="url(#cloudBase)"/>')
    op = f' opacity="{opacity}"' if opacity < 1 else ""
    return f'<g{op}>{"".join(out)}</g>'


def drift(content, W, dur, direction=-1):
    """Seamless horizontal loop: content is drawn twice, one width apart."""
    return (f'<g><animateTransform attributeName="transform" type="translate" values="0 0;{direction * W} 0" '
            f'dur="{dur}s" repeatCount="indefinite"/>{content}<g transform="translate({-direction * W} 0)">{content}</g></g>')


def orb(x, y, r, bob=0, dur=6, begin=0.0):
    anim = ""
    if bob:
        anim = (f'<animateTransform attributeName="transform" type="translate" values="0 0;0 {-bob};0 0" dur="{dur}s" begin="{begin:.2f}s" '
                f'repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>')
    hx, hy = x - r * 0.3, y - r * 0.42
    return (f'<g>{anim}<circle cx="{x}" cy="{y}" r="{r}" fill="url(#orbBlue)"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#orbRim)"/>'
            f'<ellipse cx="{hx:.1f}" cy="{hy:.1f}" rx="{r*0.36:.1f}" ry="{r*0.2:.1f}" transform="rotate(-28 {hx:.1f} {hy:.1f})" '
            f'fill="#fff" opacity=".9" filter="url(#soft)"/></g>')
