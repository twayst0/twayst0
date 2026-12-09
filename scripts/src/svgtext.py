"""Turn text into SVG path data so the SVGs need no web fonts (GitHub blocks them)."""
from functools import lru_cache
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

FONTS = {
    "fredoka700": "/home/claude/fonts/fontsource-fredoka-*/package/files/fredoka-latin-700-normal.woff",
    "fredoka600": "/home/claude/fonts/fontsource-fredoka-*/package/files/fredoka-latin-600-normal.woff",
    "mono400": "/home/claude/fonts/fontsource-jetbrains-mono-*/package/files/jetbrains-mono-latin-400-normal.woff",
    "mono600": "/home/claude/fonts/fontsource-jetbrains-mono-*/package/files/jetbrains-mono-latin-600-normal.woff",
    "grotesk500": "/home/claude/fonts/fontsource-space-grotesk-*/package/files/space-grotesk-latin-500-normal.woff",
    "grotesk700": "/home/claude/fonts/fontsource-space-grotesk-*/package/files/space-grotesk-latin-700-normal.woff",
}


@lru_cache(None)
def _font(name):
    import glob
    path = glob.glob(FONTS[name])[0]
    f = TTFont(path)
    return f, f.getGlyphSet(), f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm


def _kern_pairs(font):
    """Collect simple pair kerning from GPOS PairPos format 1/2 (good enough for headings)."""
    pairs = {}
    if "GPOS" not in font:
        return pairs
    gpos = font["GPOS"].table
    for lookup in gpos.LookupList.Lookup:
        for st in lookup.SubTable:
            if lookup.LookupType == 9:
                st = st.ExtSubTable
            if getattr(st, "LookupType", lookup.LookupType) != 2:
                continue
            if st.Format == 1:
                cov = st.Coverage.glyphs
                for i, ps in enumerate(st.PairSet):
                    for rec in ps.PairValueRecord:
                        v = getattr(rec.Value1, "XAdvance", 0) if rec.Value1 else 0
                        if v:
                            pairs.setdefault((cov[i], rec.SecondGlyph), v)
            elif st.Format == 2:
                cov = st.Coverage.glyphs
                c1 = st.ClassDef1.classDefs if st.ClassDef1 else {}
                c2 = st.ClassDef2.classDefs
                for g1 in cov:
                    r1 = st.Class1Record[c1.get(g1, 0)]
                    for g2, k2 in c2.items():
                        rec = r1.Class2Record[k2]
                        v = getattr(rec.Value1, "XAdvance", 0) if rec.Value1 else 0
                        if v:
                            pairs.setdefault((g1, g2), v)
    return pairs


_KERN = {}


def measure(name, text, size, tracking=0.0):
    return text_path(name, text, size, 0, 0, tracking)[1]


def text_path(name, text, size, x, y, tracking=0.0, anchor="start", kern=True):
    """Return (path_d, width). y is the baseline. tracking in em units."""
    font, gs, cmap, hmtx, upm = _font(name)
    if kern and name not in _KERN:
        _KERN[name] = _kern_pairs(font)
    kp = _KERN.get(name, {}) if kern else {}
    s = size / upm
    glyphs = [cmap.get(ord(ch), ".notdef") for ch in text]
    advs = []
    for i, g in enumerate(glyphs):
        a = hmtx[g][0]
        if i + 1 < len(glyphs):
            a += kp.get((g, glyphs[i + 1]), 0)
        advs.append(a * s + tracking * size)
    width = sum(advs) - (tracking * size if advs else 0)
    if anchor == "middle":
        x -= width / 2
    elif anchor == "end":
        x -= width
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    cx = x
    for g, a in zip(glyphs, advs):
        tp = TransformPen(pen, (s, 0, 0, -s, cx, y))
        gs[g].draw(tp)
        cx += a
    return pen.getCommands(), width


def glyph_boxes(name, text, size, x, y, tracking=0.0, anchor="start"):
    """Per-character x offsets (for typing reveals)."""
    font, gs, cmap, hmtx, upm = _font(name)
    s = size / upm
    width = measure(name, text, size, tracking)
    if anchor == "middle":
        x -= width / 2
    out = []
    cx = x
    for ch in text:
        g = cmap.get(ord(ch), ".notdef")
        a = hmtx[g][0] * s + tracking * size
        out.append((ch, cx, a))
        cx += a
    return out
