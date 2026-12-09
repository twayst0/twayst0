# scripts

- `skyline.py` — renders `assets/skyline.svg` from the contribution calendar. Runs daily in `.github/workflows/skyline.yml` (also on demand from the Actions tab).
- `src/` — generators for the static cards (`hero.py`, `about.py`, `stack.py`, `footer.py`). They turn all text into SVG paths because GitHub blocks web fonts inside SVGs. They need `fonttools` and the Fredoka / JetBrains Mono / Space Grotesk `.woff` files (from `@fontsource/*` on npm); edit the text in the script, run it, commit the new SVG.
