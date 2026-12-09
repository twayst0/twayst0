import math
from svgtext import text_path
from common import card_defs, card_open, card_close, orb

W, H = 1200, 440
OUT = "/home/claude/profile/assets/about.svg"

# ---------------- terminal ----------------
TX, TY, TW, TH = 36, 36, 668, 368
FS = 17
ADV = FS * 0.6
X0 = TX + 30
LH = 34
Y0 = TY + 92

C_PROMPT, C_DIM, C_CMD, C_OUT, C_HI = "#e9e9ee", "#6c6c75", "#ffffff", "#9b9ba5", "#f4f4f7"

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
        d, _ = text_path("mono400", payload, FS, xe, y, kern=False)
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
    f'<rect class="blink" x="{cursor[0][1]}" y="{cursor[0][2]-15}" width="{ADV:.1f}" height="19" rx="1.5" fill="#f4f4f7">'
    f'<animate attributeName="x" values="{xs}" keyTimes="{kt}" dur="{TOTAL:.2f}s" calcMode="discrete" fill="freeze"/>'
    f'<animate attributeName="y" values="{ys}" keyTimes="{kt}" dur="{TOTAL:.2f}s" calcMode="discrete" fill="freeze"/>'
    f"</rect>"
)

title_d, title_w = text_path("mono400", "twayst0 — zsh — 01 / whoami", 13, TX + TW / 2, TY + 27, anchor="middle", kern=False)

terminal = f'''
<g>
  <rect x="{TX+10}" y="{TY+16}" width="{TW}" height="{TH}" rx="18" fill="#000" opacity=".7" filter="url(#blur8)"/>
  <rect x="{TX}" y="{TY}" width="{TW}" height="{TH}" rx="18" fill="url(#panel)"/>
  <rect x="{TX+.5}" y="{TY+.5}" width="{TW-1}" height="{TH-1}" rx="17.5" fill="none" stroke="url(#panelEdge)"/>
  <line x1="{TX}" y1="{TY+44}" x2="{TX+TW}" y2="{TY+44}" stroke="#fff" stroke-opacity=".07"/>
  {orb(TX+24, TY+22, 6.5)}{orb(TX+44, TY+22, 6.5)}{orb(TX+64, TY+22, 6.5)}
  <path d="{title_d}" fill="#6c6c75"/>
  {''.join(els)}
  {cursor_el}
</g>'''

# ---------------- isometric layer stack ----------------
CX, BASE, S = 958, 338, 88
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
# ground shadow
g = [P(-1.15, -1.15, 0), P(1.15, -1.15, 0), P(1.15, 1.15, 0), P(-1.15, 1.15, 0)]
stack.append(f'<polygon points="{poly(g)}" fill="#000" opacity=".8" filter="url(#blur8)"/>')

for i, name in enumerate(LAYERS):
    h = i * GAP
    top = [P(-1, -1, h), P(1, -1, h), P(1, 1, h), P(-1, 1, h)]
    # slab sides (front-left: edge from (-1,1) to (1,1); front-right: (1,-1) to (1,1))
    left = [P(-1, 1, h), P(1, 1, h), P(1, 1, h - THICK), P(-1, 1, h - THICK)]
    right = [P(1, -1, h), P(1, 1, h), P(1, 1, h - THICK), P(1, -1, h - THICK)]
    parts = [
        f'<polygon points="{poly(left)}" fill="url(#slabL)"/>',
        f'<polygon points="{poly(right)}" fill="url(#slabR)"/>',
        f'<polygon points="{poly(top)}" fill="url(#slabTop)" stroke="#fff" stroke-opacity=".16" stroke-linejoin="round"/>',
        # highlight on the two back edges
        f'<polyline points="{poly([P(-1, 1, h), P(-1, -1, h), P(1, -1, h)])}" fill="none" stroke="url(#edgeHi)" stroke-width="1.2"/>',
        f'<polyline points="{poly([P(-1, 1, h), P(1, 1, h), P(1, -1, h)])}" fill="none" stroke="#fff" stroke-opacity=".28" stroke-width="1"/>',
    ]
    if name == "PRODUCT":
        ox, oy = P(0, 0, h)
        parts.append(f'<ellipse cx="{ox:.1f}" cy="{oy+2:.1f}" rx="34" ry="14" fill="#000" opacity=".8" filter="url(#soft)"/>')
        parts.append(orb(round(ox, 1), round(oy - 20, 1), 22, bob=5, dur=3.2))
    else:
        for (u, v) in nodes:
            nx, ny = P(u, v, h)
            parts.append(f'<ellipse cx="{nx:.1f}" cy="{ny:.1f}" rx="5.2" ry="3" fill="#cfd0d6" opacity=".85"/>')
            parts.append(f'<ellipse cx="{nx:.1f}" cy="{ny-.8:.1f}" rx="2.2" ry="1.2" fill="#fff"/>')
    # label + leader
    lx, ly = P(-1, 1, h)
    lab_d, lab_w = text_path("mono600", name, 11.5, lx - 26, ly + 4, tracking=0.12, anchor="end", kern=False)
    num_d, _ = text_path("mono400", f"0{i+1}", 10, lx - 26 - lab_w - 8, ly + 4, anchor="end", kern=False)
    parts.append(f'<line x1="{lx-20:.1f}" y1="{ly:.1f}" x2="{lx-6:.1f}" y2="{ly:.1f}" stroke="#fff" stroke-opacity=".35"/>')
    parts.append(f'<path d="{lab_d}" fill="#d6d6dc"/><path d="{num_d}" fill="#5f5f68"/>')

    stack.append(f'<g>{breathe_anim(i)}{"".join(parts)}</g>')

    # beams to next layer (drawn after this layer, before next)
    if i + 1 < len(LAYERS):
        beams = []
        for k, (u, v) in enumerate(beam_nodes):
            x1, y1 = P(u, v, h)
            _, y2 = P(u, v, h + GAP)
            y2 -= BREATHE + 2
            a1, a2 = -i * BREATHE, -(i + 1) * BREATHE
            sp = 1.1 + ((k * 7 + i * 3) % 5) * 0.22
            off = (k * 13 + i * 29) % 60
            beams.append(
                f'<line x1="{x1:.1f}" x2="{x1:.1f}" y1="{y1:.1f}" y2="{y2:.1f}" stroke="#fff" stroke-opacity=".16"/>'
                f'<line x1="{x1:.1f}" x2="{x1:.1f}" y1="{y1:.1f}" y2="{y2:.1f}" stroke="url(#beam)" stroke-width="2" '
                f'stroke-linecap="round" stroke-dasharray="9 70" stroke-dashoffset="{off}">'
                f'<animate attributeName="stroke-dashoffset" values="{off};{off+79}" dur="{sp:.2f}s" repeatCount="indefinite"/>'
                f"</line>"
            )
        stack.append(f'<g>{breathe_anim(i)}{"".join(beams)}</g>')

head_d, head_w = text_path("mono400", "// how i build", 13, W - 48, TY + 27, anchor="end", kern=False)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="whoami: AI Engineer — LLM agents and MCP tooling, real-time neural inference, AI-driven security automation">
<title>whoami — AI Engineer</title>
<defs>{card_defs(W, H)}
  <linearGradient id="panel" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#131317"/><stop offset="1" stop-color="#0a0a0c"/>
  </linearGradient>
  <linearGradient id="panelEdge" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity=".04"/>
  </linearGradient>
  <linearGradient id="slabTop" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="#26262d"/><stop offset=".55" stop-color="#121215"/><stop offset="1" stop-color="#0b0b0d"/>
  </linearGradient>
  <linearGradient id="slabL" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#1a1a1f"/><stop offset="1" stop-color="#050506"/>
  </linearGradient>
  <linearGradient id="slabR" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#0d0d10"/><stop offset="1" stop-color="#020203"/>
  </linearGradient>
  <linearGradient id="edgeHi" x1="0" y1="1" x2="1" y2="0">
    <stop offset="0" stop-color="#fff" stop-opacity=".1"/><stop offset=".5" stop-color="#fff" stop-opacity=".7"/><stop offset="1" stop-color="#fff" stop-opacity=".15"/>
  </linearGradient>
  <linearGradient id="beam" x1="0" y1="1" x2="0" y2="0" gradientUnits="objectBoundingBox">
    <stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity=".9"/>
  </linearGradient>
  {''.join(clips)}
  <style>
    .blink {{ animation: blink 1.05s steps(1) infinite; }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
  </style>
</defs>
{card_open(W, H)}
  {terminal}
  <path d="{head_d}" fill="#6c6c75"/>
  {''.join(stack)}
{card_close(W, H)}
</svg>'''

open(OUT, "w").write(svg)
print("wrote", OUT, len(svg) // 1024, "KB; typing ends at", round(TOTAL, 2), "s")
