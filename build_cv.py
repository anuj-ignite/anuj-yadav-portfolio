#!/usr/bin/env python3
"""Build assets/Anuj_Yadav_Executive_CV.pdf (two pages) from content/content.json.

Needs: reportlab, and the TTF fonts in FONT_DIR (converted from the web fonts).
The public CV carries email and LinkedIn only: no phone number, no photo.
"""
import json
import pathlib
import sys
from html import escape as esc
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table,
                                TableStyle, KeepTogether, PageBreak)

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONT_DIR = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "pdf-fonts"
C = json.loads((ROOT / "content" / "content.json").read_text(encoding="utf-8"))
M = C["meta"]

for name, f in (("Serif5", "ibm-plex-serif-latin-500"), ("Serif6", "ibm-plex-serif-latin-600"),
                ("SerifX5", "ibm-plex-serif-latin-ext-500"), ("SerifX6", "ibm-plex-serif-latin-ext-600"),
                ("Sans4", "inter-latin-400"), ("Sans5", "inter-latin-500"), ("Sans6", "inter-latin-600"),
                ("SansX4", "inter-latin-ext-400"), ("SansX5", "inter-latin-ext-500"), ("SansX6", "inter-latin-ext-600")):
    pdfmetrics.registerFont(TTFont(name, str(FONT_DIR / f"{f}.ttf")))
pdfmetrics.registerFontFamily("Sans4", normal="Sans4", bold="Sans6", italic="Sans4", boldItalic="Sans6")

INK = colors.HexColor("#0d1e33")
SLATE = colors.HexColor("#44566a")
ACC = colors.HexColor("#1d7a6f")
LINE = colors.HexColor("#c6cfd2")


def rup(text, ext):
    """Wrap the rupee sign in the latin-ext font, which holds the glyph."""
    return esc(text).replace("\u20b9", f'<font name="{ext}">\u20b9</font>')


def st(name, font, size, lead, color=INK, **kw):
    return ParagraphStyle(name, fontName=font, fontSize=size, leading=lead, textColor=color, alignment=TA_LEFT, **kw)


S = {
    "name": st("name", "Serif6", 25, 27),
    "pos": st("pos", "Sans5", 8.6, 11, ACC),
    "contact": st("contact", "Sans4", 8.4, 11, SLATE),
    "h": st("h", "Serif6", 11.5, 14, spaceBefore=11, spaceAfter=4),
    "body": st("body", "Sans4", 8.7, 12.2),
    "small": st("small", "Sans4", 8.1, 11, SLATE),
    "org": st("org", "Serif6", 10.2, 12.5),
    "role": st("role", "Sans5", 8.5, 11, SLATE),
    "bul": st("bul", "Sans4", 8.6, 11.8, leftIndent=9, bulletIndent=0, spaceAfter=2.6),
    "num": st("num", "Serif5", 13.5, 15),
    "numlabel": st("numlabel", "Sans4", 7.1, 9, SLATE),
    "cap": st("cap", "Serif5", 8.7, 11.2),
    "capev": st("capev", "Sans4", 8.1, 10.8, SLATE),
    "proj": st("proj", "Sans4", 8.4, 11.4, spaceAfter=2.2),
}


def P(text, style, ext="SansX4"):
    return Paragraph(rup(text, ext), S[style])


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(LINE)
    canvas.setLineWidth(0.5)
    canvas.line(16 * mm, 12 * mm, A4[0] - 16 * mm, 12 * mm)
    canvas.setFont("Sans4", 7.3)
    canvas.setFillColor(SLATE)
    canvas.drawString(16 * mm, 8.2 * mm, f"Anuj Yadav  |  {M['site'].replace('https://', '').rstrip('/')}")
    canvas.drawRightString(A4[0] - 16 * mm, 8.2 * mm, f"Page {doc.page} of 2")
    canvas.restoreState()


doc = BaseDocTemplate(str(ROOT / "assets" / "Anuj_Yadav_Executive_CV.pdf"), pagesize=A4,
                      leftMargin=16 * mm, rightMargin=16 * mm, topMargin=14 * mm, bottomMargin=16 * mm,
                      title="Anuj Yadav - Executive CV", author="Anuj Yadav",
                      subject="Founder-Operator | Strategic Operations | Technology Commercialisation | Industrial Transformation")
frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
doc.addPageTemplates([PageTemplate(id="p", frames=[frame], onPage=footer)])

H = C["hero"]
story = []
story += [Paragraph(esc(H["name"]), S["name"]), Spacer(1, 3),
          Paragraph("  |  ".join(esc(x) for x in H["positioning"]), S["pos"]), Spacer(1, 3),
          Paragraph(f'{esc(M["email"])}   |   <link href="{M["linkedin"]}" color="#1d7a6f">linkedin.com/in/anuj-yadav-43b30b6b</link>   |   {esc(M["location"])}', S["contact"]),
          Spacer(1, 8), P(H["statement"], "body", "SansX4"), Spacer(1, 3), P(H["summary"], "body"),
          Spacer(1, 2), P(H["worksIn"], "small")]

# impact strip
items = C["impact"]["items"]
cells_top = [Paragraph(rup(i["number"], "SerifX5"), S["num"]) for i in items]
labels = []
for i in items:
    lab = i["label"] + (" (estimate)" if i.get("tag") == "Estimate" and "stimated" not in i["label"] else "")
    labels.append(Paragraph(rup(lab, "SansX4"), S["numlabel"]))
w = doc.width / 6
t = Table([cells_top, labels], colWidths=[w] * 6)
t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEABOVE", (0, 0), (-1, 0), 0.6, INK),
                       ("LINEBELOW", (0, -1), (-1, -1), 0.4, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                       ("RIGHTPADDING", (0, 0), (-1, -1), 6), ("TOPPADDING", (0, 0), (-1, 0), 6),
                       ("BOTTOMPADDING", (0, 0), (-1, 0), 2), ("TOPPADDING", (0, 1), (-1, 1), 0), ("BOTTOMPADDING", (0, 1), (-1, 1), 6)]))
story += [Spacer(1, 9), t]


def chapter(ch):
    out = [Spacer(1, 4), Paragraph(f'{esc(ch["org"])}', S["org"]),
           Paragraph(f'{esc(ch["role"])}  |  {esc(ch["dates"])}', S["role"]), Spacer(1, 2),
           P(ch["about"], "small"), Spacer(1, 3)]
    for b in ch["bullets"]:
        extra = f' {b["target"]}' if b.get("target") else ""
        if b["status"] == "in-progress":
            extra += " (in progress)"
        txt = f'<b>{rup(b["lead"], "SansX6")}</b> {rup(b["text"], "SansX4")}{esc(extra)}'
        out.append(Paragraph(txt, S["bul"], bulletText="\u2022"))
    return out


story += [Paragraph(esc(C["career"]["heading"]), S["h"])]
story += chapter(C["career"]["chapters"][0])
story += chapter(C["career"]["chapters"][1])

story += [Paragraph(esc(C["projects"]["heading"]), S["h"])]
for p in C["projects"]["items"]:
    story.append(KeepTogether([
        Paragraph(f'<b>{rup(p["title"], "SansX6")}</b>', S["proj"]),
        Paragraph(f'<font color="#44566a">Challenge.</font> {rup(p["challenge"], "SansX4")} '
                  f'<font color="#44566a">Intervention.</font> {rup(p["intervention"], "SansX4")} '
                  f'<font color="#44566a">Outcome.</font> {rup(p["outcome"], "SansX4")}', S["proj"]),
        Spacer(1, 2.4)]))

story += [Paragraph(esc(C["capabilities"]["heading"]), S["h"])]
rows = [[Paragraph(rup(i["name"], "SerifX5"), S["cap"]), Paragraph(rup(i["evidence"], "SansX4"), S["capev"])] for i in C["capabilities"]["items"]]
ct = Table(rows, colWidths=[doc.width * 0.38, doc.width * 0.62])
ct.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEABOVE", (0, 0), (-1, -1), 0.4, LINE),
                        ("LINEBELOW", (0, -1), (-1, -1), 0.4, LINE), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                        ("TOPPADDING", (0, 0), (-1, -1), 3.6), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.6)]))
story += [ct, Spacer(1, 4),
          Paragraph(f'<b>{esc(C["capabilities"]["toolsHeading"])}.</b> ' + "; ".join(esc(x) for x in C["capabilities"]["tools"]), S["small"])]

X = C["credentials"]
story += [Paragraph("Education, recognition and patents", S["h"])]
edu = [Paragraph(esc(x), S["bul"], bulletText="\u2022") for x in X["education"]]
rec = [Paragraph(esc(r["text"]), S["bul"], bulletText="\u2022") for r in X["recognition"]]
two = Table([[[Paragraph("<b>Education</b>", S["body"])] + edu, [Paragraph("<b>Recognition</b>", S["body"])] + rec]],
            colWidths=[doc.width * 0.46, doc.width * 0.54])
two.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 8)]))
pr = [[Paragraph("<b>No.</b>", S["small"]), Paragraph("<b>Title</b>", S["small"]), Paragraph("<b>Granted</b>", S["small"]), Paragraph("<b>Co-owner</b>", S["small"])]]
for p in X["patents"]:
    pr.append([Paragraph(p["no"], S["small"]), Paragraph(esc(p["title"]), S["small"]), Paragraph(p["year"], S["small"]), Paragraph(esc(p["coowner"]), S["small"])])
pt = Table(pr, colWidths=[18 * mm, doc.width - 18 * mm - 16 * mm - 38 * mm, 16 * mm, 38 * mm])
pt.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, -1), 0.4, LINE), ("LINEBELOW", (0, -1), (-1, -1), 0.4, LINE),
                        ("LEFTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 2.4), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.4),
                        ("VALIGN", (0, 0), (-1, -1), "TOP")]))
story += [two, Spacer(1, 4), pt, Spacer(1, 8), P(X["closing"], "body")]

doc.build(story)
print("built assets/Anuj_Yadav_Executive_CV.pdf")
