from svgtext import text_path, measure
from common import card_defs, card_open, card_close

W, H = 1200, 420
OUT = "/home/claude/profile/assets/stack.svg"

KH, DEPTH, GAPX, GAPY = 64, 13, 18, 22
LABEL = 17.5
rows = [
    [("Python", "F1"), ("C++", "F2"), ("ONNX", "F3"), ("HLSL", "F4"), ("DirectX 11", "F5"), ("NumPy", "F6")],
    [("LLM Agents", "F7"), ("MCP", "F8"), ("FastAPI", "F9"), ("Docker", "F10"), ("JavaScript", "F11"), ("Git", "F12")],
    [("+ whatever ships next", "SPACE")],
]
CYCLE, STEP, PRESS = 5.6, 0.13, 5

keys = []
glows = []
y = 92
order = 0
for r, row in enumerate(rows):
    widths = []
    for label, _ in row:
        lw = measure("grotesk500", label, LABEL)
        widths.append(max(122, lw + 64) if r < 2 else 560)
    total = sum(widths) + GAPX * (len(row) - 1)
    x = (W - total) / 2
    for (label, legend), w in zip(row, widths):
        b = order * STEP
        kt = "0;.035;.11;1"
        spl = ".3 0 .2 1;.3 0 .2 1;0 0 1 1"
        press = (f'<animateTransform attributeName="transform" type="translate" values="0 0;0 {PRESS};0 0;0 0" keyTimes="{kt}" '
                 f'dur="{CYCLE}s" begin="{b:.2f}s" repeatCount="indefinite" calcMode="spline" keySplines="{spl}"/>')
        body_y = (f'<animate attributeName="y" values="{y};{y+PRESS};{y};{y}" keyTimes="{kt}" dur="{CYCLE}s" begin="{b:.2f}s" '
                  f'repeatCount="indefinite" calcMode="spline" keySplines="{spl}"/>'
                  f'<animate attributeName="height" values="{KH+DEPTH};{KH+DEPTH-PRESS};{KH+DEPTH};{KH+DEPTH}" keyTimes="{kt}" '
                  f'dur="{CYCLE}s" begin="{b:.2f}s" repeatCount="indefinite" calcMode="spline" keySplines="{spl}"/>')
        glow = (f'<animate attributeName="opacity" values="0;.55;0;0" keyTimes="0;.04;.2;1" dur="{CYCLE}s" begin="{b:.2f}s" '
                f'repeatCount="indefinite"/>')
        lab_d, _ = text_path("grotesk500", label, LABEL, x + w / 2, y + KH / 2 + 10, anchor="middle")
        leg_d, _ = text_path("mono400", legend, 9.5, x + 14, y + 19, kern=False)
        keys.append(f'''
<g>
  <rect x="{x-6:.1f}" y="{y+KH+DEPTH-10}" width="{w+12:.1f}" height="16" rx="8" fill="#fff" opacity="0" filter="url(#glow)">{glow}</rect>
  <rect x="{x+3:.1f}" y="{y+12}" width="{w:.1f}" height="{KH+DEPTH}" rx="13" fill="#000" opacity=".85" filter="url(#kshadow)"/>
  <rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{KH+DEPTH}" rx="13" fill="url(#keyBody)">{body_y}</rect>
  <rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{KH+DEPTH}" rx="13" fill="none" stroke="#fff" stroke-opacity=".07">{body_y}</rect>
  <g>{press}
    <rect x="{x+4:.1f}" y="{y+2}" width="{w-8:.1f}" height="{KH-4}" rx="10" fill="url(#keyTop)"/>
    <rect x="{x+4.5:.1f}" y="{y+2.5}" width="{w-9:.1f}" height="{KH-5}" rx="9.5" fill="none" stroke="url(#keyEdge)"/>
    <rect x="{x+12:.1f}" y="{y+6}" width="{w-24:.1f}" height="{KH*0.36:.1f}" rx="8" fill="url(#keyGloss)"/>
    <path d="{leg_d}" fill="#5c5c66"/>
    <path d="{lab_d}" fill="url(#keyLabel)"/>
  </g>
</g>''')
        x += w + GAPX
        order += 1
    y += KH + DEPTH + GAPY

head_d, _ = text_path("mono400", "// 02 / toolkit", 13, 48, 50, kern=False)
hint_d, hint_w = text_path("mono400", "press any key", 13, W - 48, 50, anchor="end", kern=False)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Toolkit: Python, C++, ONNX, HLSL, DirectX 11, NumPy, LLM Agents, MCP, FastAPI, Docker, JavaScript, Git">
<title>toolkit</title>
<defs>{card_defs(W, H)}
  <linearGradient id="keyBody" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#1b1b20"/><stop offset=".78" stop-color="#0d0d10"/><stop offset="1" stop-color="#050506"/>
  </linearGradient>
  <linearGradient id="keyTop" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#2b2b32"/><stop offset=".5" stop-color="#18181c"/><stop offset="1" stop-color="#101013"/>
  </linearGradient>
  <linearGradient id="keyEdge" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity=".38"/><stop offset=".3" stop-color="#fff" stop-opacity=".06"/><stop offset="1" stop-color="#fff" stop-opacity=".02"/>
  </linearGradient>
  <linearGradient id="keyGloss" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity=".09"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="keyLabel" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fbfbfd"/><stop offset="1" stop-color="#a9a9b3"/>
  </linearGradient>
  <filter id="kshadow" x="-20%" y="-30%" width="140%" height="190%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="7"/></filter>
  <filter id="glow" x="-30%" y="-200%" width="160%" height="500%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="9"/></filter>
</defs>
{card_open(W, H)}
  <path d="{head_d}" fill="#6c6c75"/>
  <path d="{hint_d}" fill="#6c6c75"/>
  <circle class="b" cx="{W-48-hint_w-13:.1f}" cy="45.5" r="3.5" fill="#e9e9ee"><animate attributeName="opacity" values="1;.15;1" dur="1.6s" repeatCount="indefinite"/></circle>
  {''.join(keys)}
{card_close(W, H)}
</svg>'''
open(OUT, "w").write(svg)
print("wrote", OUT, len(svg) // 1024, "KB, last row y", y)
