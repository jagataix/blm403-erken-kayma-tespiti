# -*- coding: utf-8 -*-
"""
Basit Markdown → PDF (reportlab, Arial; Türkçe karakter desteği).
Desteklenen: # başlık, ## / ### alt başlık, paragraf, - madde, 1. numaralı madde, | tablo |, ---, **kalın**, *italik*, `kod`,
``` kod bloğu ```, ![açıklama](göreli/yol.png) resim (sayfa genişliğine ölçeklenir).
Kullanım:  python md_to_pdf.py girdi.md cikti.pdf ["alt bilgi metni"]
"""
import os
import re
import sys

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Image, PageBreak, Paragraph, Preformatted, SimpleDocTemplate, Spacer, Table, TableStyle

F = r"C:\Windows\Fonts"
for ad, dosya in [("A", "arial.ttf"), ("AB", "arialbd.ttf"), ("AI", "ariali.ttf"), ("ABI", "arialbi.ttf")]:
    pdfmetrics.registerFont(TTFont(ad, rf"{F}\{dosya}"))
pdfmetrics.registerFontFamily("A", normal="A", bold="AB", italic="AI", boldItalic="ABI")

LAC, TUR, GRI, CIZ, ACIK = (colors.HexColor(c) for c in ("#14213D", "#B4530F", "#4A5568", "#BFD3E6", "#E3ECF6"))
S = {
    "h0": ParagraphStyle("h0", fontName="AB", fontSize=19, leading=24, textColor=LAC, spaceAfter=6),
    "h1": ParagraphStyle("h1", fontName="AB", fontSize=14, leading=18, textColor=LAC, spaceBefore=12, spaceAfter=5),
    "h2": ParagraphStyle("h2", fontName="AB", fontSize=11.5, leading=15, textColor=TUR, spaceBefore=8, spaceAfter=4),
    "p": ParagraphStyle("p", fontName="A", fontSize=9.6, leading=13.4, spaceAfter=5),
    "li": ParagraphStyle("li", fontName="A", fontSize=9.6, leading=13.2, leftIndent=12, bulletIndent=2, spaceAfter=2.5),
    "td": ParagraphStyle("td", fontName="A", fontSize=8.4, leading=11),
    "th": ParagraphStyle("th", fontName="AB", fontSize=8.4, leading=11, textColor=colors.white),
    "kucuk": ParagraphStyle("kucuk", fontName="AI", fontSize=8, leading=10.5, textColor=GRI),
    "kod": ParagraphStyle("kod", fontName="Courier", fontSize=7.8, leading=10, backColor=colors.HexColor("#F2F4F7"),
                          borderPadding=4, leftIndent=4, spaceBefore=2, spaceAfter=4),
}


def satir_ici(t):
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    t = re.sub(r"`([^`]+)`", r'<font face="Courier" size="8.5">\1</font>', t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![*\w])\*([^*]+)\*(?!\*)", r"<i>\1</i>", t)
    return t


def tablo(satirlar, genislik):
    hucre = [[c.strip() for c in s.strip().strip("|").split("|")] for s in satirlar]
    hucre = [h for h in hucre if not all(re.fullmatch(r":?-{2,}:?", c) for c in h)]
    n = len(hucre[0])
    uz = [max(len(r[j]) if j < len(r) else 0 for r in hucre) for j in range(n)]
    uz = [min(max(u, 6), 60) for u in uz]
    gen = [genislik * u / sum(uz) for u in uz]
    veri = [[Paragraph(satir_ici(c), S["th"]) for c in hucre[0]]]
    veri += [[Paragraph(satir_ici(r[j] if j < len(r) else ""), S["td"]) for j in range(n)] for r in hucre[1:]]
    t = Table(veri, colWidths=gen, repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), LAC), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("GRID", (0, 0), (-1, -1), 0.4, CIZ), ("TOPPADDING", (0, 0), (-1, -1), 3),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 3), ("LEFTPADDING", (0, 0), (-1, -1), 4),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                           ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, ACIK])]))
    return t


def donustur(md, pdf, altbilgi):
    akis, tablo_tampon = [], []
    genislik = A4[0] - 36 * mm
    satirlar = open(md, encoding="utf-8").read().splitlines()

    def tabloyu_bosalt():
        if tablo_tampon:
            akis.append(tablo(tablo_tampon, genislik))
            akis.append(Spacer(1, 5))
            tablo_tampon.clear()

    kod_tampon, kod_ici = [], False
    for s in satirlar:
        if s.strip().startswith("```"):
            if kod_ici:
                akis.append(Preformatted("\n".join(kod_tampon), S["kod"]))
                akis.append(Spacer(1, 4))
                kod_tampon.clear()
            kod_ici = not kod_ici
            continue
        if kod_ici:
            kod_tampon.append(s)
            continue
        m_resim = re.match(r"^!\[(.*?)\]\((.+?)\)\s*$", s.strip())
        if m_resim:
            tabloyu_bosalt()
            yol = os.path.join(os.path.dirname(os.path.abspath(md)), m_resim.group(2))
            if os.path.exists(yol):
                g, y = ImageReader(yol).getSize()
                en = genislik
                boy = en * y / g
                azami = A4[1] - 60 * mm
                if boy > azami:
                    en, boy = en * azami / boy, azami
                akis.append(Image(yol, width=en, height=boy))
                if m_resim.group(1):
                    akis.append(Paragraph(satir_ici(m_resim.group(1)), S["kucuk"]))
                akis.append(Spacer(1, 6))
            continue
        if s.strip().startswith("|"):
            tablo_tampon.append(s)
            continue
        tabloyu_bosalt()
        if not s.strip() or s.strip() == "---":
            continue
        if s.startswith("# "):
            # MD_PDF_BOLUM_SAYFA=1: ilk başlık dışındaki ana bölümler (# ...) yeni sayfadan başlar
            if os.environ.get("MD_PDF_BOLUM_SAYFA") == "1" and any(isinstance(x, Paragraph) for x in akis):
                akis.append(PageBreak())
            akis.append(Paragraph(satir_ici(s[2:]), S["h0"]))
        elif s.startswith("## "):
            akis.append(Paragraph(satir_ici(s[3:]), S["h1"]))
        elif s.startswith("### "):
            akis.append(Paragraph(satir_ici(s[4:]), S["h2"]))
        elif re.match(r"^\s*- ", s):
            girinti = len(s) - len(s.lstrip())
            st = ParagraphStyle("lix", parent=S["li"], leftIndent=12 + girinti * 4, bulletIndent=2 + girinti * 4)
            akis.append(Paragraph(satir_ici(s.strip()[2:]), st, bulletText="•"))
        elif re.match(r"^\s*\d+\. ", s):
            m = re.match(r"^\s*(\d+)\. (.*)", s)
            akis.append(Paragraph(satir_ici(m.group(2)), S["li"], bulletText=m.group(1) + "."))
        elif s.startswith("*") and s.endswith("*") and not s.startswith("**"):
            akis.append(Paragraph(satir_ici(s.strip("*")), S["kucuk"]))
        else:
            akis.append(Paragraph(satir_ici(s), S["p"]))
    tabloyu_bosalt()

    def sayfa(c, d):
        c.saveState()
        c.setFont("A", 7.5)
        c.setFillColor(GRI)
        c.drawString(18 * mm, 10 * mm, altbilgi)
        c.drawRightString(A4[0] - 18 * mm, 10 * mm, str(d.page))
        c.restoreState()

    SimpleDocTemplate(pdf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=16 * mm,
                      bottomMargin=18 * mm, title=altbilgi, author="BLM403").build(akis, onFirstPage=sayfa,
                                                                                   onLaterPages=sayfa)
    print("yazıldı:", pdf)


if __name__ == "__main__":
    donustur(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "BLM403")
