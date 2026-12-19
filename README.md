# anujyadav.studio

Static portfolio. `content/content.json` is the single source of truth.

    python3 tools/build.py      # index.html, sitemap.xml, robots.txt, CNAME
    python3 tools/build_cv.py   # assets/Anuj_Yadav_Executive_CV.pdf (needs reportlab + TTF fonts)
    python3 tools/build_og.py   # assets/og-image.png (needs playwright + Chrome)

Do not add certificates, grant letters, master CVs or any confidential employer data to this repository.
