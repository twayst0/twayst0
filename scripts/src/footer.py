from svgtext import text_path
from sky import sky_defs, frame_open, frame_close, cloud, drift, orb, NAVY, SLATE

W, H = 1200, 200
OUT = "/home/claude/twayst0/assets/footer.svg"

N = 9
orbs = []
for i in range(N):
    x = W / 2 + (i - (N - 1) / 2) * 34
    r = 8 + 4 * (1 - abs(i - (N - 1) / 2) / ((N - 1) / 2))
    b = i * 0.12
    orbs.append(
        f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -14;0 0;0 0" keyTimes="0;.18;.36;1" '
        f'dur="2.8s" begin="{b:.2f}s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1;0 0 1 1"/>'
        f'{orb(round(x, 1), 62, round(r, 1))}</g>'
    )
msg_d, _ = text_path("grotesk500", "thanks for stopping by", 15, W / 2, 112, tracking=0.08, anchor="middle")
bank = "".join([cloud(80, 250, 440, 120, 101, density=.8), cloud(470, 262, 420, 100, 102, density=.8),
                cloud(840, 252, 440, 118, 103, density=.8), cloud(1160, 258, 400, 110, 104, density=.8)])
high = "".join([cloud(160, 70, 150, 40, 105, opacity=.6), cloud(1040, 60, 170, 42, 106, opacity=.6)])

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="thanks for stopping by">
<title>thanks for stopping by</title>
<defs>{sky_defs(W, H, top="#c2e0ff", mid="#d7ebff", bottom="#eaf5ff")}</defs>
{frame_open(W, H)}
  {drift(high, W, 150)}
  {drift(bank, W, 110)}
  {''.join(orbs)}
  <path d="{msg_d}" fill="{NAVY}" fill-opacity=".8"/>
{frame_close(W, H)}
</svg>'''
open(OUT, "w").write(svg)
print("wrote", OUT, len(svg) // 1024, "KB")
