# -*- coding: utf-8 -*-
"""
Markdown → DOCX (python-docx). md_to_pdf.py ile aynı alt küme: başlıklar, paragraflar (**kalın**, *eğik*, `kod`),
madde/numaralı listeler, tablolar, görseller (![alt](yol), md dosyasına göreli), kod blokları, alıntılar, yatay çizgi.
Kullanım: python md_to_docx.py girdi.md cikti.docx ["alt bilgi"]
Gerekli: pip install python-docx
"""
import os
import re
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

LACIVERT = RGBColor(0x14, 0x21, 0x3D)


def satir_ici(p, metin, boyut=None):
    """**kalın**, *eğik*, `kod` ve [metin](bağlantı) işle."""
    metin = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", metin)
    for parca in re.split(r"(\*\*[^*]+\*\*|`[^`]+`|(?<!\*)\*[^*\s][^*]*\*(?!\*))", metin):
        if not parca:
            continue
        if parca.startswith("**"):
            r = p.add_run(parca[2:-2]); r.bold = True
        elif parca.startswith("`"):
            r = p.add_run(parca[1:-1]); r.font.name = "Consolas"; r.font.size = Pt(9)
        elif parca.startswith("*"):
            r = p.add_run(parca[1:-1]); r.italic = True
        else:
            r = p.add_run(parca)
        if boyut and not parca.startswith("`"):
            r.font.size = Pt(boyut)


def golge(hucre, renk):
    tc = hucre._tc.get_or_add_tcPr()
    s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), renk)
    tc.append(s)


def tablo(doc, satirlar):
    hucreler = [[c.strip() for c in s.strip().strip("|").split("|")] for s in satirlar]
    hucreler = [h for h in hucreler if not all(re.fullmatch(r":?-{2,}:?", c) for c in h)]
    n = max(len(h) for h in hucreler)
    t = doc.add_table(rows=len(hucreler), cols=n)
    t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(hucreler):
        for j in range(n):
            c = t.cell(i, j); c.text = ""
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
            satir_ici(p, h[j] if j < len(h) else "", 8.5)
            if i == 0:
                golge(c, "14213D")
                for r in p.runs:
                    r.bold = True; r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            elif i % 2 == 0:
                golge(c, "F2F4F8")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def main(girdi, cikti, altbilgi=""):
    kok = os.path.dirname(os.path.abspath(girdi))
    satirlar = open(girdi, encoding="utf-8").read().splitlines()
    doc = Document()
    st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(10.5)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    for ad, boy in (("Heading 1", 16), ("Heading 2", 13), ("Heading 3", 11.5), ("Title", 20)):
        h = doc.styles[ad]; h.font.name = "Calibri"; h.font.size = Pt(boy); h.font.bold = True; h.font.color.rgb = LACIVERT
        h.paragraph_format.space_before = Pt(12 if ad != "Heading 3" else 8); h.paragraph_format.space_after = Pt(4)
        h.paragraph_format.keep_with_next = True
    for b in doc.sections:
        b.page_width, b.page_height = Cm(21), Cm(29.7)
        b.left_margin = b.right_margin = Cm(2.2); b.top_margin = b.bottom_margin = Cm(2)
        if altbilgi:
            fp = b.footer.paragraphs[0]; fp.text = altbilgi; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in fp.runs:
                r.font.size = Pt(8); r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    i, ilk_baslik = 0, True
    while i < len(satirlar):
        s = satirlar[i]
        if s.startswith("```"):
            j = i + 1
            while j < len(satirlar) and not satirlar[j].startswith("```"):
                j += 1
            p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(0.5)
            r = p.add_run("\n".join(satirlar[i + 1:j])); r.font.name = "Consolas"; r.font.size = Pt(8.5)
            i = j + 1; continue
        if s.startswith("|"):
            j = i
            while j < len(satirlar) and satirlar[j].startswith("|"):
                j += 1
            tablo(doc, satirlar[i:j]); i = j; continue
        m = re.match(r"^(#{1,4})\s+(.*)", s)
        if m:
            seviye = len(m[1])
            if ilk_baslik and seviye == 1:
                doc.add_heading(m[2], level=0); ilk_baslik = False
            else:
                if seviye == 1 or (seviye == 2 and m[2] in ("İçindekiler", "Kaynaklar")):
                    doc.add_page_break()   # ana bölümler yeni sayfada
                doc.add_heading(m[2].replace("**", ""), level=min(seviye, 3))
            i += 1; continue
        m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)", s.strip())
        if m:
            yol = os.path.normpath(os.path.join(kok, m[2]))
            if os.path.exists(yol):
                doc.add_picture(yol, width=Cm(15.5))
                doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                doc.add_paragraph(f"[Görsel bulunamadı: {m[2]}]")
            i += 1; continue
        if re.match(r"^\s*(-{3,}|\*{3,})\s*$", s):
            i += 1; continue
        m = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)", s)
        if m:
            stil = "List Number" if m[2][0].isdigit() else "List Bullet"
            p = doc.add_paragraph(style=stil if len(m[1]) < 2 else stil + " 2")
            p.paragraph_format.space_after = Pt(1)
            satir_ici(p, m[3]); i += 1; continue
        if s.startswith(">"):
            p = doc.add_paragraph(); p.paragraph_format.left_indent = Cm(0.8)
            satir_ici(p, s.lstrip("> ")); [setattr(r, "italic", True) for r in p.runs]
            i += 1; continue
        if not s.strip():
            i += 1; continue
        # paragraf: ardışık düz satırları birleştir
        j, parca = i, []
        while j < len(satirlar) and satirlar[j].strip() and not re.match(r"^(#|\||```|!\[|>|\s*([-*]|\d+\.)\s)", satirlar[j]):
            parca.append(satirlar[j].strip()); j += 1
        p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(5)
        satir_ici(p, " ".join(parca))
        if parca and re.match(r"^\*?Şekil|^\*?Tablo", parca[0]):
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.font.size = Pt(9)
        i = j
    doc.save(cikti)
    print("DOCX:", cikti)


if __name__ == "__main__":
    main(*sys.argv[1:4])
