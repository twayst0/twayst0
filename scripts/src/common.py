"""Shared defs so every card looks like it belongs to the hero."""


def card_defs(W, H):
    return f'''
  <clipPath id="card"><rect width="{W}" height="{H}" rx="28"/></clipPath>
  <radialGradient id="bg" cx="50%" cy="30%" r="80%">
    <stop offset="0" stop-color="#121216"/><stop offset=".6" stop-color="#08080a"/><stop offset="1" stop-color="#030304"/>
  </radialGradient>
  <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="11" cy="11" r="1.05" fill="#fff"/></pattern>
  <radialGradient id="dotFade" cx="50%" cy="45%" r="65%">
    <stop offset="0" stop-color="#fff" stop-opacity=".1"/><stop offset=".75" stop-color="#fff" stop-opacity=".03"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </radialGradient>
  <mask id="dotMask"><rect width="{W}" height="{H}" fill="url(#dotFade)"/></mask>
  <linearGradient id="silver" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#8d8d96"/><stop offset=".5" stop-color="#f4f4f7"/><stop offset="1" stop-color="#8d8d96"/>
  </linearGradient>
  <linearGradient id="silverV" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#f6f6f9"/><stop offset="1" stop-color="#9c9ca6"/>
  </linearGradient>
  <radialGradient id="orbBody" cx="34%" cy="30%" r="78%">
    <stop offset="0" stop-color="#5a5a64"/><stop offset=".1" stop-color="#34343b"/><stop offset=".25" stop-color="#1c1c21"/><stop offset=".45" stop-color="#0e0e11"/><stop offset=".7" stop-color="#060607"/><stop offset="1" stop-color="#000"/>
  </radialGradient>
  <radialGradient id="orbRim" cx="55%" cy="108%" r="62%">
    <stop offset="0" stop-color="#fff" stop-opacity=".32"/><stop offset=".55" stop-color="#fff" stop-opacity=".05"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </radialGradient>
  <filter id="soft" x="-50%" y="-50%" width="200%" height="200%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="1.6"/></filter>
  <filter id="blur8" x="-50%" y="-50%" width="200%" height="200%" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="8"/></filter>'''


def card_open(W, H):
    return (f'<g clip-path="url(#card)"><rect width="{W}" height="{H}" fill="url(#bg)"/>'
            f'<rect width="{W}" height="{H}" fill="url(#dots)" mask="url(#dotMask)"/>')


def card_close(W, H):
    return f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="27.5" fill="none" stroke="#fff" stroke-opacity=".09"/></g>'


def orb(x, y, r, bob=0, dur=6, extra=""):
    anim = ""
    if bob:
        anim = (f'<animateTransform attributeName="transform" type="translate" values="0 0;0 {-bob};0 0" dur="{dur}s" '
                f'repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>')
    hx, hy = x - r * 0.32, y - r * 0.42
    return (f'<g{extra}>{anim}<circle cx="{x}" cy="{y}" r="{r}" fill="url(#orbBody)"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#orbRim)"/>'
            f'<ellipse cx="{hx:.1f}" cy="{hy:.1f}" rx="{r*0.34:.1f}" ry="{r*0.2:.1f}" transform="rotate(-28 {hx:.1f} {hy:.1f})" '
            f'fill="#fff" opacity=".75" filter="url(#soft)"/></g>')
