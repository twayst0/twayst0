from svgtext import text_path
from common import card_defs, card_open, card_close, orb

W, H = 1200, 170
OUT = "/home/claude/profile/assets/footer.svg"

N = 13
orbs = []
for i in range(N):
    x = W / 2 + (i - (N - 1) / 2) * 34
    r = 9 + 4 * (1 - abs(i - (N - 1) / 2) / ((N - 1) / 2))
    b = i * 0.11
    orbs.append(
        f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -14;0 0;0 0" keyTimes="0;.18;.36;1" '
        f'dur="2.6s" begin="{b:.2f}s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1;0 0 1 1"/>'
        f'{orb(round(x, 1), 70, round(r, 1))}</g>'
    )
shadows = "".join(
    f'<ellipse cx="{W/2 + (i - (N - 1) / 2) * 34:.1f}" cy="92" rx="10" ry="2.6" fill="#000" opacity=".9" filter="url(#soft)"/>'
    for i in range(N)
)
msg_d, _ = text_path("mono400", "// end of transmission  ·  thanks for stopping by", 13, W / 2, 132, anchor="middle", kern=False)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="thanks for stopping by">
<title>thanks for stopping by</title>
<defs>{card_defs(W, H)}</defs>
{card_open(W, H)}
  {shadows}
  {''.join(orbs)}
  <path d="{msg_d}" fill="#6c6c75"/>
{card_close(W, H)}
</svg>'''
open(OUT, "w").write(svg)
print("wrote", OUT, len(svg) // 1024, "KB")
