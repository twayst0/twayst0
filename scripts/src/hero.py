import sys
from svgtext import text_path
from sky import sky_defs, frame_open, frame_close, cloud, drift, orb, NAVY

W, H = 1200, 460
OUT = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/twayst0/assets/hero.svg"

BASE = 262
word_d, word_w = text_path("fredoka700", "twayst0", 212, W / 2, BASE, tracking=-0.01, anchor="middle")
sub_d, sub_w = text_path("grotesk700", "AI ENGINEER", 20, W / 2, 418, tracking=0.42, anchor="middle")

# ---- cloud layers (each spans one card width, drawn twice for a seamless loop) ----
far = "".join([
    cloud(80, 300, 220, 60, 1), cloud(330, 288, 180, 50, 2), cloud(560, 305, 260, 62, 3),
    cloud(820, 292, 200, 55, 4), cloud(1060, 300, 240, 58, 5),
])
mid = "".join([
    cloud(150, 362, 330, 96, 11, density=.8), cloud(530, 372, 290, 84, 12, density=.8),
    cloud(880, 360, 350, 100, 13, density=.8), cloud(1170, 368, 250, 80, 14, density=.8),
])
wisps = "".join([
    cloud(230, 306, 240, 44, 21, opacity=.8, soft=True, density=1.4),
    cloud(690, 300, 200, 38, 22, opacity=.7, soft=True, density=1.4),
    cloud(1010, 308, 220, 42, 23, opacity=.8, soft=True, density=1.4),
])
front = "".join([
    cloud(70, 470, 440, 120, 31, density=.75), cloud(440, 478, 470, 112, 32, density=.75),
    cloud(820, 470, 430, 125, 33, density=.75), cloud(1150, 476, 420, 118, 34, density=.75),
])
high = "".join([
    cloud(190, 92, 150, 40, 41, opacity=.7, density=1.1),
    cloud(700, 70, 120, 30, 42, opacity=.55, density=1.1),
    cloud(1000, 108, 170, 44, 43, opacity=.7, density=1.1),
])

orbs = "".join([
    orb(150, 160, 20, bob=9, dur=6.5),
    orb(1062, 150, 14, bob=7, dur=5.4, begin=-1.3),
    orb(990, 238, 9, bob=6, dur=4.6, begin=-2.0),
    orb(272, 228, 7, bob=5, dur=5.1, begin=-.7),
])

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="twayst0 — AI Engineer">
<title>twayst0 — AI Engineer</title>
<defs>{sky_defs(W, H, top="#62adff", mid="#a9d6ff", bottom="#e4f2ff")}
  <linearGradient id="balloon" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#9fd4ff"/><stop offset=".45" stop-color="#4f9fff"/><stop offset="1" stop-color="#1a5cc8"/>
  </linearGradient>
  <linearGradient id="subInk" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#2a5d9a"/><stop offset=".5" stop-color="{NAVY}"/><stop offset="1" stop-color="#2a5d9a"/>
  </linearGradient>
  <linearGradient id="hair" x1="0" x2="1"><stop offset="0" stop-color="{NAVY}" stop-opacity="0"/><stop offset="1" stop-color="{NAVY}" stop-opacity=".45"/></linearGradient>
  <linearGradient id="hairR" x1="1" x2="0"><stop offset="0" stop-color="{NAVY}" stop-opacity="0"/><stop offset="1" stop-color="{NAVY}" stop-opacity=".45"/></linearGradient>

  <!-- inflated glossy balloon material -->
  <filter id="gloss" x="-4%" y="-12%" width="108%" height="124%" color-interpolation-filters="sRGB">
    <feGaussianBlur in="SourceAlpha" stdDeviation="7" result="h0"/>
    <feGaussianBlur in="h0" stdDeviation="2" result="h"/>
    <feDiffuseLighting in="h" surfaceScale="8" diffuseConstant="1.05" lighting-color="#ffffff" result="diff">
      <feDistantLight azimuth="240" elevation="58"/>
    </feDiffuseLighting>
    <feComposite in="diff" in2="SourceGraphic" operator="arithmetic" k1=".9" k3=".22" result="body"/>
    <feSpecularLighting in="h" surfaceScale="8" specularConstant="2.4" specularExponent="38" lighting-color="#ffffff" result="sweep">
      <fePointLight x="-200" y="40" z="150">
        <animate attributeName="x" values="-300;1500" dur="6s" repeatCount="indefinite" calcMode="spline" keyTimes="0;1" keySplines=".55 0 .45 1"/>
      </fePointLight>
    </feSpecularLighting>
    <feSpecularLighting in="h" surfaceScale="8" specularConstant="1.5" specularExponent="60" lighting-color="#ffffff" result="key">
      <feDistantLight azimuth="230" elevation="44"/>
    </feSpecularLighting>
    <feSpecularLighting in="h" surfaceScale="8" specularConstant=".9" specularExponent="22" lighting-color="#dff2ff" result="bounce">
      <feDistantLight azimuth="85" elevation="34"/>
    </feSpecularLighting>
    <feComposite in="sweep" in2="key" operator="arithmetic" k2="1" k3="1" result="s1"/>
    <feComposite in="s1" in2="bounce" operator="arithmetic" k2="1" k3=".8" result="s2"/>
    <feGaussianBlur in="s2" stdDeviation="1.1" result="s3"/>
    <feComposite in="s3" in2="body" operator="arithmetic" k2="1" k3="1" result="lit"/>
    <feComposite in="lit" in2="SourceAlpha" operator="in"/>
  </filter>
  <filter id="dropShadow" x="-10%" y="-20%" width="120%" height="160%" color-interpolation-filters="sRGB">
    <feGaussianBlur in="SourceAlpha" stdDeviation="13"/><feOffset dy="26" result="b"/>
    <feFlood flood-color="#21528c" flood-opacity=".32"/><feComposite in2="b" operator="in"/>
  </filter>
  <style>
    .rise {{ animation: rise 1.6s cubic-bezier(.2,.8,.2,1) both; }}
    .rise2 {{ animation: rise 1.4s .4s cubic-bezier(.2,.8,.2,1) both; }}
    @keyframes rise {{ from {{ opacity: 0; transform: translateY(26px); }} to {{ opacity: 1; transform: none; }} }}
    .hairL {{ animation: grow 1.2s .7s cubic-bezier(.2,.8,.2,1) both; transform-box: fill-box; transform-origin: right; }}
    .hairR {{ animation: grow 1.2s .7s cubic-bezier(.2,.8,.2,1) both; transform-box: fill-box; transform-origin: left; }}
    @keyframes grow {{ from {{ transform: scaleX(0); }} }}
  </style>
</defs>
{frame_open(W, H)}
  {drift(high, W, 160)}
  {drift(far, W, 130)}
  {orbs}
  {drift(mid, W, 95)}

  <g class="rise">
    <g>
      <animateTransform attributeName="transform" type="translate" values="0 0;0 -9;0 0" dur="7s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>
      <path d="{word_d}" filter="url(#dropShadow)"/>
      <path d="{word_d}" fill="url(#balloon)" filter="url(#gloss)"/>
    </g>
  </g>

  {drift(wisps, W, 70)}
  {drift(front, W, 110)}

  <g class="rise2">
    <rect class="hairL" x="{W/2 - sub_w/2 - 150:.1f}" y="411" width="120" height="1.5" fill="url(#hair)"/>
    <rect class="hairR" x="{W/2 + sub_w/2 + 30:.1f}" y="411" width="120" height="1.5" fill="url(#hairR)"/>
    <path d="{sub_d}" fill="url(#subInk)"/>
  </g>
{frame_close(W, H)}
</svg>'''
open(OUT, "w").write(svg)
print("wrote", OUT, len(svg) // 1024, "KB")
