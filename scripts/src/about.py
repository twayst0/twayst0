import math
from svgtext import text_path
from sky import sky_defs, frame_open, frame_close, cloud, drift, orb, NAVY, BLUE, SLATE, MIST

W, H = 1200, 440
OUT = "/home/claude/twayst0/assets/about.svg"

# ---------------- terminal ----------------
TX, TY, TW, TH = 36, 36, 668, 368
FS = 17
ADV = FS * 0.6
X0 = TX + 30
LH = 34
Y0 = TY + 92

C_PROMPT, C_DIM, C_CMD, C_OUT, C_HI = BLUE, MIST, NAVY, SLATE, NAVY

script = [
    ("cmd", "whoami"),
    ("out", [("> ", C_DIM), ("AI Engineer", C_HI), (" — I build things that think.", C_OUT)]),
    ("cmd", "cat focus.txt"),
    ("out", [("> ", C_DIM), ("LLM agents", C_HI), (" & ", C_OUT), ("MCP", C_HI), (" tooling", C_OUT)]),
    ("out", [("> ", C_DIM), ("real-time neural inference", C_HI), (" · C++ / HLSL / ONNX", C_OUT)]),
    ("out", [("> ", C_DIM), ("AI-driven security", C_HI), (" automation", C_OUT)]),
    ("cmd", "./status --now"),
    ("out", [("> ", C_DIM), ("shipping. learning. repeat.", C_HI)]),
]
PROMPT = [("twayst0", C_PROMPT), ("@", C_DIM), ("lab", C_PROMPT), (" ~ ", C_DIM), ("$ ", C_DIM)]
PLEN = sum(len(t) for t, _ in PROMPT)

CHAR_T = 0.055
t = 0.9
els = []
clips = []
cursor = [(0.0, X0 + PLEN * ADV, Y0)]


def segs_paths(segs, x, y):
    out = []
    for text, col in segs:
        if text.strip():
            d, _ = text_path("mono400", text, FS, x, y, kern=False)
            out.append(f'<path d="{d}" fill="{col}"/>')
        x += len(text) * ADV
    return "".join(out), x


for i, (kind, payload) in enumerate(script):
    y = Y0 + i * LH
    if kind == "cmd":
        p, xe = segs_paths(PROMPT, X0, y)
        els.append(f'<g opacity="0">{p}<set attributeName="opacity" to="1" begin="{t:.2f}s" fill="freeze"/></g>')
        cursor.append((t, xe, y))
        t += 0.45
        d, _ = text_path("mono600", payload, FS, xe, y, kern=False)
        n = len(payload)
        widths = ";".join(f"{k*ADV:.1f}" for k in range(n + 1))
        cid = f"type{i}"
        clips.append(
            f'<clipPath id="{cid}"><rect x="{xe - 1}" y="{y - 20}" height="28" width="0">'
            f'<animate attributeName="width" begin="{t:.2f}s" dur="{(n+1)*CHAR_T:.3f}s" values="{widths}" calcMode="discrete" fill="freeze"/>'
            f"</rect></clipPath>"
        )
        els.append(f'<path d="{d}" fill="{C_CMD}" clip-path="url(#{cid})"/>')
        for k in range(1, n + 1):
            cursor.append((t + k * CHAR_T, xe + k * ADV, y))
        t += (n + 1) * CHAR_T + 0.35
    else:
        p, xe = segs_paths(payload, X0, y)
        els.append(
            f'<g opacity="0">{p}<animate attributeName="opacity" from="0" to="1" begin="{t:.2f}s" dur=".3s" fill="freeze"/></g>'
        )
        cursor.append((t, xe + ADV * 0.6, y))
        t += 0.22
    if i + 1 < len(script) and script[i + 1][0] == "cmd":
        t += 0.45

TOTAL = t + 0.2
kt = ";".join(f"{c[0]/TOTAL:.4f}" for c in cursor)
xs = ";".join(f"{c[1]:.1f}" for c in cursor)
ys = ";".join(f"{c[2]-15:.1f}" for c in cursor)
cursor_el = (
    f'<rect class="blink" x="{cursor[0][1]}" y="{cursor[0][2]-15}" width="{ADV:.1f}" height="19" rx="2" fill="{BLUE}">'
    f'<animate attributeName="x" values="{xs}" keyTimes="{kt}" dur="{TOTAL:.2f}s" calcMode="discrete" fill="freeze"/>'
    f'<animate attributeName="y" values="{ys}" keyTimes="{kt}" dur="{TOTAL:.2f}s" calcMode="discrete" fill="freeze"/>'
    f"</rect>"
)

terminal = f'''
<g>
  <rect x="{TX}" y="{TY}" width="{TW}" height="{TH}" rx="20" fill="#fff" filter="url(#shadowBlue)"/>
  <rect x="{TX}" y="{TY}" width="{TW}" height="{TH}" rx="20" fill="url(#glass)"/>
  <rect x="{TX+.75}" y="{TY+.75}" width="{TW-1.5}" height="{TH-1.5}" rx="19.25" fill="none" stroke="url(#glassEdge)" stroke-width="1.5"/>
  <line x1="{TX+18}" y1="{TY+46}" x2="{TX+TW-18}" y2="{TY+46}" stroke="#8fbbe6" stroke-opacity=".3"/>
  {orb(TX+26, TY+24, 6.5)}{orb(TX+47, TY+24, 6.5)}{orb(TX+68, TY+24, 6.5)}
  {''.join(els)}
  {cursor_el}
</g>'''

# ---------------- isometric layer stack ----------------
CX, BASE, S = 958, 316, 88
GAP = 58
C30, S30 = math.cos(math.pi / 6), 0.5
THICK = 9
LAYERS = ["DATA", "MODEL", "AGENT", "PRODUCT"]
BREATHE = 9
DUR = 6


def P(u, v, h):
    return CX + (u - v) * C30 * S, BASE + (u + v) * S30 * S - h


def poly(pts):
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)


def breathe_anim(i, attr="transform"):
    a = -i * BREATHE
    return (f'<animateTransform attributeName="transform" type="translate" values="0 0;0 {a};0 0" dur="{DUR}s" '
            f'repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>')


nodes = [(-.5, -.5), (0, -.5), (.5, -.5), (-.5, 0), (0, 0), (.5, 0), (-.5, .5), (0, .5), (.5, .5)]
beam_nodes = [(-.5, -.5), (.5, -.5), (0, 0), (-.5, .5), (.5, .5), (0, -.5), (.5, 0)]

stack = []
# the stack rests on a cloud
stack.insert(0, cloud(CX + 10, 470, 470, 120, 77, density=.8))

for i, name in enumerate(LAYERS):
    h = i * GAP
    top = [P(-1, -1, h), P(1, -1, h), P(1, 1, h), P(-1, 1, h)]
    left = [P(-1, 1, h), P(1, 1, h), P(1, 1, h - THICK), P(-1, 1, h - THICK)]
    right = [P(1, -1, h), P(1, 1, h), P(1, 1, h - THICK), P(1, -1, h - THICK)]
    parts = [
        f'<polygon points="{poly(left)}" fill="url(#slabL)"/>',
        f'<polygon points="{poly(right)}" fill="url(#slabR)"/>',
        f'<polygon points="{poly(top)}" fill="url(#slabTop)" stroke="#fff" stroke-linejoin="round" stroke-width="1.5"/>',
        f'<polyline points="{poly([P(-1, 1, h), P(1, 1, h), P(1, -1, h)])}" fill="none" stroke="#7fb3ea" stroke-opacity=".55" stroke-width="1"/>',
    ]
    if name == "PRODUCT":
        ox, oy = P(0, 0, h)
        parts.append(f'<ellipse cx="{ox:.1f}" cy="{oy+3:.1f}" rx="30" ry="11" fill="#2b5f99" opacity=".22" filter="url(#soft)"/>')
        parts.append(orb(round(ox, 1), round(oy - 20, 1), 22, bob=6, dur=3.2))
    else:
        for (u, v) in nodes:
            nx, ny = P(u, v, h)
            parts.append(f'<ellipse cx="{nx:.1f}" cy="{ny:.1f}" rx="6" ry="3.4" fill="{BLUE}" opacity=".9"/>')
            parts.append(f'<ellipse cx="{nx-1:.1f}" cy="{ny-1:.1f}" rx="2.4" ry="1.2" fill="#fff" opacity=".95"/>')
    lx, ly = P(-1, 1, h)
    lab_d, lab_w = text_path("grotesk700", name, 12, lx - 26, ly + 4, tracking=0.16, anchor="end")
    parts.append(f'<line x1="{lx-20:.1f}" y1="{ly:.1f}" x2="{lx-6:.1f}" y2="{ly:.1f}" stroke="{NAVY}" stroke-opacity=".3"/>')
    parts.append(f'<path d="{lab_d}" fill="{NAVY}"/>')
    stack.append(f'<g>{breathe_anim(i)}{"".join(parts)}</g>')

    if i + 1 < len(LAYERS):
        beams = []
        for k, (u, v) in enumerate(beam_nodes):
            x1, y1 = P(u, v, h)
            _, y2 = P(u, v, h + GAP)
            y2 -= BREATHE + 2
            sp = 1.1 + ((k * 7 + i * 3) % 5) * 0.22
            off = (k * 13 + i * 29) % 60
            beams.append(
                f'<line x1="{x1:.1f}" x2="{x1:.1f}" y1="{y1:.1f}" y2="{y2:.1f}" stroke="{BLUE}" stroke-opacity=".22"/>'
                f'<line x1="{x1:.1f}" x2="{x1:.1f}" y1="{y1:.1f}" y2="{y2:.1f}" stroke="{BLUE}" stroke-width="2.4" '
                f'stroke-linecap="round" stroke-dasharray="9 70" stroke-dashoffset="{off}">'
                f'<animate attributeName="stroke-dashoffset" values="{off};{off+79}" dur="{sp:.2f}s" repeatCount="indefinite"/>'
                f"</line>"
            )
        stack.append(f'<g>{breathe_anim(i)}{"".join(beams)}</g>')

bg_clouds = "".join([
    cloud(120, 470, 380, 90, 61, opacity=.95, density=.8),
    cloud(560, 478, 420, 80, 62, opacity=.9, density=.8),
    cloud(1100, 470, 360, 88, 63, opacity=.95, density=.8),
])
far_clouds = "".join([
    cloud(780, 120, 150, 40, 64, opacity=.55),
    cloud(1130, 70, 130, 34, 65, opacity=.5),
    cloud(420, 30, 120, 28, 66, opacity=.45),
])

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="whoami: AI Engineer — LLM agents and MCP tooling, real-time neural inference, AI-driven security automation">
<title>whoami — AI Engineer</title>
<defs>{sky_defs(W, H, top="#bfe0ff", mid="#dcefff", bottom="#c6e2ff")}
  <linearGradient id="slabTop" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#ffffff" stop-opacity=".95"/><stop offset=".6" stop-color="#eef6ff" stop-opacity=".85"/><stop offset="1" stop-color="#d9ebff" stop-opacity=".85"/>
  </linearGradient>
  <linearGradient id="slabL" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#a9d0fa"/><stop offset="1" stop-color="#7fb3ea"/>
  </linearGradient>
  <linearGradient id="slabR" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#7fb3ea"/><stop offset="1" stop-color="#5b97d8"/>
  </linearGradient>
  {''.join(clips)}
  <style>
    .blink {{ animation: blink 1.05s steps(1) infinite; }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
  </style>
</defs>
{frame_open(W, H)}
  {drift(far_clouds, W, 140)}
  {drift(bg_clouds, W, 120)}
  {terminal}
  {''.join(stack)}
{frame_close(W, H)}
</svg>'''

open(OUT, "w").write(svg)
print("wrote", OUT, len(svg) // 1024, "KB; typing ends at", round(TOTAL, 2), "s")
