#!/usr/bin/env python3
"""Render assets/og-image.png (1200x630) from the hero styling. Needs playwright + Chrome."""
import asyncio, pathlib, json
from playwright.async_api import async_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
C = json.loads((ROOT/"content"/"content.json").read_text(encoding="utf-8"))
H = C["hero"]
html = f"""<html><head><style>
@font-face{{font-family:S;font-weight:600;src:url(file://{ROOT}/assets/fonts/ibm-plex-serif-latin-600.woff2)}}
@font-face{{font-family:I;font-weight:500;src:url(file://{ROOT}/assets/fonts/inter-latin-500.woff2)}}
body{{margin:0;width:1200px;height:630px;background:#0d1e33;color:#f2f4f3;display:flex;flex-direction:column;justify-content:center;padding:0 90px;box-sizing:border-box}}
h1{{font:600 120px/1 S;margin:0 0 28px}}p{{font:500 30px/1.4 I;color:#6cc9ba;margin:0;max-width:900px}}
.b{{position:absolute;right:90px;bottom:90px;display:flex;gap:10px;align-items:flex-end}}.b i{{display:block;width:34px;background:#6cc9ba}}
</style></head><body><h1>{H['name']}</h1><p>{' | '.join(H['positioning'])}</p>
<div class=b><i style="height:34px"></i><i style="height:68px"></i><i style="height:102px"></i><i style="height:170px"></i></div></body></html>"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox","--allow-file-access-from-files"])
        pg = await b.new_page(viewport={"width":1200,"height":630})
        tmp = ROOT/"assets"/"_og.html"; tmp.write_text(html, encoding="utf-8")
        await pg.goto(f"file://{tmp}"); await pg.wait_for_timeout(500)
        await pg.screenshot(path=str(ROOT/"assets"/"og-image.png")); tmp.unlink(); await b.close()
asyncio.run(main())
