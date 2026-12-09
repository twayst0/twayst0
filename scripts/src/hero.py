from svgtext import text_path, measure

W, H = 1200, 460
OUT = "/home/claude/profile/assets/hero.svg"

# ---------- wordmark ----------
WORD = "twayst0"
SIZE = 212
word_d, word_w = text_path("fredoka700", WORD, SIZE, W / 2, 262, tracking=-0.01, anchor="middle")

# ---------- small labels ----------
sub_size = 19
sub_d, sub_w = text_path("grotesk500", "AI ENGINEER", sub_size, W / 2, 352, tracking=0.42, anchor="middle")
tl_d, _ = text_path("mono400", "~/twayst0", 14, 44, 50)
tr_d, tr_w = text_path("mono400", "models  ·  agents  ·  systems", 14, W - 44, 50, anchor="end")

# ---------- perspective floor ----------
HZ, BOT, VPY = 382, H, 300
floor_lines = []
for k in range(-14, 15):
    xb = W / 2 + k * 110
    t = (HZ - VPY) / (BOT - VPY)
    xh = W / 2 + k * 110 * t
    floor_lines.append(f'<line x1="{xh:.1f}" y1="{HZ}" x2="{xb:.1f}" y2="{BOT}"/>')

N, DUR = 7, 7.0
zf, zn = 14.0, 1.0
c = (BOT + 6 - HZ) * zn
ys = []
for i in range(13):
    u = i / 12
    z = zf - (zf - zn) * u
    ys.append(HZ + c / z)
yvals = ";".join(f"{y:.1f}" for y in ys)
ovals = ";".join(f"{min(1, (y - HZ) / 40):.2f}" for y in ys)
moving = []
for i in range(N):
    b = -i * DUR / N
    moving.append(
        f'<line x1="0" x2="{W}" y1="{HZ}" y2="{HZ}">'
        f'<animate attributeName="y1" values="{yvals}" dur="{DUR}s" begin="{b:.2f}s" repeatCount="indefinite"/>'
        f'<animate attributeName="y2" values="{yvals}" dur="{DUR}s" begin="{b:.2f}s" repeatCount="indefinite"/>'
        f'<animate attributeName="stroke-opacity" values="{ovals}" dur="{DUR}s" begin="{b:.2f}s" repeatCount="indefinite"/>'
        f"</line>"
    )

# ---------- orbs ----------
orbs = [  # x, y, r, float px, dur, blur
    (150, 150, 34, 10, 7.5, 0),
    (1062, 128, 22, 8, 6.2, 0),
    (1010, 318, 46, 12, 9.0, 2.2),
    (238, 330, 16, 7, 5.4, 0),
    (840, 82, 11, 6, 4.8, 0),
    (380, 96, 8, 5, 5.9, 1.2),
]
orb_svg = []
for i, (x, y, r, f, d, bl) in enumerate(orbs):
    filt = f' filter="url(#dof{i})"' if bl else ""
    orb_svg.append(
        f'<g{filt}><g>'
        f'<animateTransform attributeName="transform" type="translate" values="0 0;0 {-f};0 0" dur="{d}s" '
        f'repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>'
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#orbBody)"/>'
        f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#orbRim)"/>'
        f'<ellipse cx="{x - r*0.32:.1f}" cy="{y - r*0.42:.1f}" rx="{r*0.34:.1f}" ry="{r*0.2:.1f}" '
        f'transform="rotate(-28 {x - r*0.32:.1f} {y - r*0.42:.1f})" fill="#fff" opacity=".75" filter="url(#soft)"/>'
        f"</g></g>"
    )
dof_defs = "".join(
    f'<filter id="dof{i}" x="-50%" y="-50%" width="200%" height="200%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="{bl}"/></filter>'
    for i, (*_, bl) in enumerate(orbs) if bl
)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="twayst0 — AI Engineer">
<title>twayst0 — AI Engineer</title>
<defs>
  <clipPath id="card"><rect width="{W}" height="{H}" rx="28"/></clipPath>
  <radialGradient id="bg" cx="50%" cy="38%" r="75%">
    <stop offset="0" stop-color="#16161b"/><stop offset=".55" stop-color="#08080a"/><stop offset="1" stop-color="#030304"/>
  </radialGradient>
  <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="11" cy="11" r="1.05" fill="#fff"/></pattern>
  <radialGradient id="dotFade" cx="50%" cy="40%" r="62%">
    <stop offset="0" stop-color="#fff" stop-opacity=".16"/><stop offset=".7" stop-color="#fff" stop-opacity=".05"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </radialGradient>
  <mask id="dotMask"><rect width="{W}" height="{HZ}" fill="url(#dotFade)"/></mask>
  <linearGradient id="floorFade" x1="0" y1="{HZ}" x2="0" y2="{H}" gradientUnits="userSpaceOnUse">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".35" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity=".75"/>
  </linearGradient>
  <radialGradient id="floorSide" cx="50%" cy="0%" r="70%" gradientTransform="translate(0 0) scale(1 1.6)">
    <stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/>
  </radialGradient>
  <mask id="floorMask"><rect y="{HZ}" width="{W}" height="{H-HZ}" fill="url(#floorFade)"/></mask>
  <linearGradient id="silver" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#8d8d96"/><stop offset=".5" stop-color="#f4f4f7"/><stop offset="1" stop-color="#8d8d96"/>
  </linearGradient>
  <linearGradient id="hair" x1="0" x2="1">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity=".55"/>
  </linearGradient>
  <linearGradient id="hairR" x1="1" x2="0">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity=".55"/>
  </linearGradient>
  <radialGradient id="orbBody" cx="34%" cy="30%" r="78%">
    <stop offset="0" stop-color="#5a5a64"/><stop offset=".1" stop-color="#34343b"/><stop offset=".25" stop-color="#1c1c21"/><stop offset=".45" stop-color="#0e0e11"/><stop offset=".7" stop-color="#060607"/><stop offset="1" stop-color="#000"/>
  </radialGradient>
  <radialGradient id="orbRim" cx="55%" cy="108%" r="62%">
    <stop offset="0" stop-color="#fff" stop-opacity=".32"/><stop offset=".55" stop-color="#fff" stop-opacity=".05"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="spot" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="#fff" stop-opacity=".16"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </radialGradient>
  <filter id="soft" x="-50%" y="-50%" width="200%" height="200%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="1.6"/></filter>
  <filter id="shadow" x="-20%" y="-200%" width="140%" height="500%"><feGaussianBlur stdDeviation="14"/></filter>
  {dof_defs}

  <!-- inflated black-chrome material: blurred alpha = height map, lit by a moving point light -->
  <filter id="chrome" x="-4%" y="-12%" width="108%" height="124%" color-interpolation-filters="sRGB">
    <feGaussianBlur in="SourceAlpha" stdDeviation="7" result="h0"/>
    <feGaussianBlur in="h0" stdDeviation="2" result="h"/>
    <feSpecularLighting in="h" surfaceScale="9" specularConstant="2.4" specularExponent="38" lighting-color="#ffffff" result="sweep">
      <fePointLight x="-200" y="40" z="150">
        <animate attributeName="x" values="-300;1500" dur="5.5s" repeatCount="indefinite" calcMode="spline" keyTimes="0;1" keySplines=".55 0 .45 1"/>
      </fePointLight>
    </feSpecularLighting>
    <feSpecularLighting in="h" surfaceScale="9" specularConstant="2.2" specularExponent="70" lighting-color="#ffffff" result="key">
      <feDistantLight azimuth="230" elevation="44"/>
    </feSpecularLighting>
    <feSpecularLighting in="h" surfaceScale="9" specularConstant="1.4" specularExponent="80" lighting-color="#f2f3f7" result="top">
      <feDistantLight azimuth="275" elevation="48"/>
    </feSpecularLighting>
    <feSpecularLighting in="h" surfaceScale="9" specularConstant=".45" specularExponent="20" lighting-color="#7d8290" result="rim">
      <feDistantLight azimuth="70" elevation="40"/>
    </feSpecularLighting>
    <feDiffuseLighting in="h" surfaceScale="9" diffuseConstant="1" lighting-color="#0e0e12" result="diff">
      <feDistantLight azimuth="250" elevation="45"/>
    </feDiffuseLighting>
    <feComposite in="sweep" in2="key" operator="arithmetic" k2="1" k3="1" result="s1"/>
    <feComposite in="s1" in2="top" operator="arithmetic" k2="1" k3="1" result="s1b"/>
    <feComposite in="s1b" in2="rim" operator="arithmetic" k2="1" k3="1" result="s2"/>
    <feGaussianBlur in="s2" stdDeviation="1.2" result="s3"/>
    <feGaussianBlur in="diff" stdDeviation="1.2" result="d3"/>
    <feComposite in="d3" in2="SourceGraphic" operator="arithmetic" k2="1" k3="1" result="body"/>
    <feComposite in="s3" in2="body" operator="arithmetic" k2="1" k3="1" result="lit"/>
    <feComposite in="lit" in2="SourceAlpha" operator="in"/>
  </filter>
  <filter id="extrude" x="-5%" y="-10%" width="110%" height="130%">
    <feMorphology in="SourceAlpha" operator="dilate" radius="1.2" result="d"/>
    <feOffset in="d" dy="9" result="o"/>
    <feGaussianBlur in="o" stdDeviation="4" result="ob"/>
    <feFlood flood-color="#000" flood-opacity=".85"/>
    <feComposite in2="ob" operator="in"/>
  </filter>

  <style>
    .blink {{ animation: blink 1.6s steps(1) infinite; }}
    @keyframes blink {{ 50% {{ opacity: .15; }} }}
    .rise {{ animation: rise 1.4s cubic-bezier(.2,.8,.2,1) both; }}
    .rise2 {{ animation: rise 1.4s .35s cubic-bezier(.2,.8,.2,1) both; }}
    @keyframes rise {{ from {{ opacity: 0; transform: translateY(18px); }} to {{ opacity: 1; transform: none; }} }}
    .hairL {{ animation: grow 1.2s .6s cubic-bezier(.2,.8,.2,1) both; transform-box: fill-box; transform-origin: right; }}
    .hairR {{ animation: grow 1.2s .6s cubic-bezier(.2,.8,.2,1) both; transform-box: fill-box; transform-origin: left; }}
    @keyframes grow {{ from {{ transform: scaleX(0); }} }}
  </style>
</defs>

<g clip-path="url(#card)">
  <rect width="{W}" height="{H}" fill="url(#bg)"/>
  <rect width="{W}" height="{HZ}" fill="url(#dots)" mask="url(#dotMask)"/>

  <!-- floor -->
  <g mask="url(#floorMask)" stroke="#fff" stroke-width="1" fill="none">
    <g stroke-opacity=".16">{''.join(floor_lines)}</g>
    <g stroke-opacity=".13">{''.join(moving)}</g>
  </g>
  <line x1="0" y1="{HZ}" x2="{W}" y2="{HZ}" stroke="url(#silver)" stroke-opacity=".35"/>
  <ellipse cx="{W/2}" cy="{HZ+6}" rx="420" ry="26" fill="url(#spot)"/>

  <!-- orbs -->
  {''.join(orb_svg)}

  <!-- wordmark -->
  <ellipse cx="{W/2}" cy="{HZ+4}" rx="{word_w*0.42:.0f}" ry="10" fill="#000" opacity=".9" filter="url(#shadow)">
    <animate attributeName="rx" values="{word_w*0.42:.0f};{word_w*0.38:.0f};{word_w*0.42:.0f}" dur="6s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>
  </ellipse>
  <g class="rise">
    <g>
      <animateTransform attributeName="transform" type="translate" values="0 0;0 -7;0 0" dur="6s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>
      <path d="{word_d}" filter="url(#extrude)"/>
      <path d="{word_d}" fill="#0c0c0f" filter="url(#chrome)"/>
    </g>
  </g>

  <!-- subtitle -->
  <g class="rise2">
    <rect class="hairL" x="{W/2 - sub_w/2 - 150}" y="{352-7}" width="120" height="1" fill="url(#hair)"/>
    <rect class="hairR" x="{W/2 + sub_w/2 + 30}" y="{352-7}" width="120" height="1" fill="url(#hairR)"/>
    <path d="{sub_d}" fill="url(#silver)"/>
  </g>

  <!-- corner labels -->
  <path d="{tl_d}" fill="#8b8b94"/>
  <circle class="blink" cx="{W - 44 - tr_w - 14}" cy="45" r="3.5" fill="#e9e9ee"/>
  <path d="{tr_d}" fill="#8b8b94"/>

  <rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="27.5" fill="none" stroke="#fff" stroke-opacity=".09"/>
</g>
</svg>'''

import os
os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, "w").write(svg)
print("wrote", OUT, len(svg) // 1024, "KB, word width", round(word_w))
