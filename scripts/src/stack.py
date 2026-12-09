from svgtext import text_path, measure
from sky import sky_defs, frame_open, frame_close, cloud, drift, NAVY, BLUE

W, H = 1200, 360
OUT = "/home/claude/twayst0/assets/stack.svg"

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
y = 50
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
        keys.append(f'''
<g>
  <rect x="{x-6:.1f}" y="{y+KH+DEPTH-10}" width="{w+12:.1f}" height="16" rx="8" fill="#4f9fff" opacity="0" filter="url(#glow)">{glow}</rect>
  <rect x="{x+3:.1f}" y="{y+12}" width="{w:.1f}" height="{KH+DEPTH}" rx="13" fill="#2b5f99" opacity=".28" filter="url(#kshadow)"/>
  <rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{KH+DEPTH}" rx="13" fill="url(#keyBody)">{body_y}</rect>
  <rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{KH+DEPTH}" rx="13" fill="none" stroke="#fff" stroke-opacity=".6">{body_y}</rect>
  <g>{press}
    <rect x="{x+4:.1f}" y="{y+2}" width="{w-8:.1f}" height="{KH-4}" rx="10" fill="url(#keyTop)"/>
    <rect x="{x+4.5:.1f}" y="{y+2.5}" width="{w-9:.1f}" height="{KH-5}" rx="9.5" fill="none" stroke="url(#keyEdge)"/>
    <rect x="{x+12:.1f}" y="{y+6}" width="{w-24:.1f}" height="{KH*0.36:.1f}" rx="8" fill="url(#keyGloss)"/>
    <path d="{lab_d}" fill="url(#keyLabel)"/>
  </g>
</g>''')
        x += w + GAPX
        order += 1
    y += KH + DEPTH + GAPY

bg_clouds = "".join([
    cloud(90, 392, 360, 96, 81, density=.8), cloud(600, 400, 380, 70, 82, opacity=.9, density=.8),
    cloud(1110, 392, 360, 96, 83, density=.8),
])
top_clouds = "".join([cloud(260, 40, 150, 36, 84, opacity=.5), cloud(960, 30, 170, 40, 85, opacity=.5)])

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Toolkit: Python, C++, ONNX, HLSL, DirectX 11, NumPy, LLM Agents, MCP, FastAPI, Docker, JavaScript, Git">
<title>toolkit</title>
<defs>{sky_defs(W, H, top="#c6e2ff", mid="#e2f1ff", bottom="#cfe6ff")}
  <linearGradient id="keyBody" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#d9ebfd"/><stop offset=".75" stop-color="#a9cdf3"/><stop offset="1" stop-color="#8bb9ea"/>
  </linearGradient>
  <linearGradient id="keyTop" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#ffffff"/><stop offset=".6" stop-color="#f6faff"/><stop offset="1" stop-color="#e4f0fc"/>
  </linearGradient>
  <linearGradient id="keyEdge" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff"/><stop offset=".4" stop-color="#fff" stop-opacity=".4"/><stop offset="1" stop-color="#9cc4ee" stop-opacity=".5"/>
  </linearGradient>
  <linearGradient id="keyGloss" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="keyLabel" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#1f4f8a"/><stop offset="1" stop-color="{NAVY}"/>
  </linearGradient>
  <filter id="kshadow" x="-20%" y="-30%" width="140%" height="190%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="7"/></filter>
  <filter id="glow" x="-30%" y="-200%" width="160%" height="500%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="9"/></filter>
</defs>
{frame_open(W, H)}
  {drift(top_clouds, W, 150)}
  {drift(bg_clouds, W, 120)}
  {''.join(keys)}
{frame_close(W, H)}
</svg>'''
open(OUT, "w").write(svg)
print("wrote", OUT, len(svg) // 1024, "KB, last row y", y)
