# -*- coding: utf-8 -*-
"""AP öneri formu güncel sürümleri → PDF (ap_öneri.pdf ile aynı biçim: A4, Arial, kalın büyük harf bölüm başlıkları).
Kullanım: python ap_rapor_pdf.py icerik.json hafta cikti.pdf"""
import json
import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import HRFlowable, KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

F = r"C:\Windows\Fonts"
for ad, d in [("A", "arial.ttf"), ("AB", "arialbd.ttf"), ("AI", "ariali.ttf"), ("ABI", "arialbi.ttf")]:
    pdfmetrics.registerFont(TTFont(ad, rf"{F}\{d}"))
pdfmetrics.registerFontFamily("A", normal="A", bold="AB", italic="AI", boldItalic="ABI")

S = {
    "ust": ParagraphStyle("ust", fontName="AB", fontSize=14, leading=18, alignment=TA_CENTER, spaceAfter=2),
    "altust": ParagraphStyle("altust", fontName="AI", fontSize=10, leading=13, alignment=TA_CENTER, spaceAfter=8,
                             textColor=colors.HexColor("#444444")),
    "bolum": ParagraphStyle("bolum", fontName="AB", fontSize=12, leading=15, spaceBefore=12, spaceAfter=3),
    "p": ParagraphStyle("p", fontName="A", fontSize=11, leading=15, alignment=TA_JUSTIFY, spaceAfter=5),
    "alan": ParagraphStyle("alan", fontName="A", fontSize=11, leading=15, spaceAfter=2),
    "madde": ParagraphStyle("madde", fontName="A", fontSize=11, leading=15, leftIndent=14, bulletIndent=3,
                            alignment=TA_JUSTIFY, spaceAfter=3),
    "td": ParagraphStyle("td", fontName="A", fontSize=9, leading=11.5),
    "th": ParagraphStyle("th", fontName="AB", fontSize=9, leading=11.5),
    "ref": ParagraphStyle("ref", fontName="A", fontSize=10.5, leading=14, leftIndent=16, firstLineIndent=-16, spaceAfter=1),
    "refalt": ParagraphStyle("refalt", fontName="A", fontSize=9.5, leading=12.5, leftIndent=28, spaceAfter=5,
                             textColor=colors.HexColor("#333333")),
    "imza": ParagraphStyle("imza", fontName="AB", fontSize=11, leading=15, spaceBefore=18),
}


def k(x):
    return str(x).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def olustur(icerik, cikti):
    akis, gen = [], A4[0] - 50 * mm
    bekleyen = None
    for o in icerik:
        tip = o["tip"]
        if bekleyen is not None and tip != "bolum":
            n = len(akis)
        if tip in ("ust", "altust"):
            akis.append(Paragraph(k(o["metin"]), S[tip]))
        elif tip == "bolum":
            # Başlık + çizgi, ardından gelen ilk öğeyle aynı sayfada kalsın (yetim başlık olmasın)
            bekleyen = [Paragraph(k(o["metin"]), S["bolum"]),
                        HRFlowable(width="100%", thickness=0.8, color=colors.black, spaceBefore=0, spaceAfter=5)]
            continue
        elif tip == "alan":
            akis.append(Paragraph(f"<b>{k(o['etiket'])}:</b> {k(o['deger'])}", S["alan"]))
        elif tip == "p":
            akis.append(Paragraph(k(o["metin"]), S["p"]))
        elif tip == "madde":
            akis.append(Paragraph(k(o["metin"]), S["madde"], bulletText="•"))
        elif tip == "tablo":
            oran = o.get("genislik") or [100 / len(o["basliklar"])] * len(o["basliklar"])
            veri = [[Paragraph(k(h), S["th"]) for h in o["basliklar"]]]
            veri += [[Paragraph(k(c), S["td"]) for c in sat] for sat in o["satirlar"]]
            tb = Table(veri, colWidths=[gen * x / sum(oran) for x in oran], repeatRows=1)
            tb.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.black),
                                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E6E6E6")),
                                    ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 3),
                                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3), ("LEFTPADDING", (0, 0), (-1, -1), 4),
                                    ("RIGHTPADDING", (0, 0), (-1, -1), 4)]))
            akis += [tb, Spacer(1, 6)]
        elif tip == "ref":
            akis.append(Paragraph(f"{o['no']}. {k(o['metin'])}", S["ref"]))
            akis.append(Paragraph(f"GitHub / kaynak: {k(o['link'])} · <i>{k(o['durum'])}</i>", S["refalt"]))
        elif tip == "imza":
            akis.append(Paragraph(k(o["metin"]), S["imza"]))
        if bekleyen is not None and tip != "bolum":
            ilk = akis[n]
            akis[n:n + 1] = [KeepTogether(bekleyen + [ilk])]
            bekleyen = None

    def sayfa(c, d):
        c.saveState()
        c.setFont("A", 8)
        c.drawRightString(A4[0] - 25 * mm, 12 * mm, f"Sayfa {d.page}")
        c.restoreState()

    SimpleDocTemplate(cikti, pagesize=A4, leftMargin=25 * mm, rightMargin=25 * mm, topMargin=22 * mm,
                      bottomMargin=20 * mm, title="Bitirme Projesi Öneri Formu (güncel)",
                      author="Çağatay ALTINTOPAÇ").build(akis, onFirstPage=sayfa, onLaterPages=sayfa)
    print("PDF:", cikti)


if __name__ == "__main__":
    olustur(json.load(open(sys.argv[1], encoding="utf-8"))[sys.argv[2]], sys.argv[3])
