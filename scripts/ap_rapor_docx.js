// Gereksinim: npm install docx@9.5.1 (proje ortamlarının dışında bir klasörde).
// İçerik: python ap_rapor_icerik.py icerik.json  →  node ap_rapor_docx.js icerik.json 11 cikti.docx
// AP öneri formu güncel sürümleri -> DOCX (A4, Arial; ap_öneri biçimi). Kullanım: node ap_docx.js icerik.json hafta cikti.docx
const fs = require("fs");
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, AlignmentType, BorderStyle,
        ShadingType, LevelFormat, Footer, PageNumber, HeadingLevel } = require("docx");

const [, , jsonYol, hafta, cikti] = process.argv;
const icerik = JSON.parse(fs.readFileSync(jsonYol, "utf8"))[hafta];
const SAYFA_GEN = 11906, KENAR = 1418;               // A4, 2.5 cm kenar
const GEN = SAYFA_GEN - 2 * KENAR;                    // içerik genişliği (DXA)
const FONT = "Arial";
const cizgi = { style: BorderStyle.SINGLE, size: 4, color: "000000" };
const kenarlar = { top: cizgi, bottom: cizgi, left: cizgi, right: cizgi };

const run = (text, o = {}) => new TextRun({ text, font: FONT, size: o.size || 22, bold: o.bold, italics: o.italics });
const cocuklar = [];
for (const o of icerik) {
  if (o.tip === "ust") cocuklar.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 40 },
    children: [run(o.metin, { bold: true, size: 28 })] }));
  else if (o.tip === "altust") cocuklar.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 },
    children: [run(o.metin, { italics: true, size: 20 })] }));
  else if (o.tip === "bolum") cocuklar.push(new Paragraph({ heading: HeadingLevel.HEADING_1, spacing: { before: 240, after: 100 },
    border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: "000000", space: 1 } },
    children: [run(o.metin, { bold: true, size: 24 })] }));
  else if (o.tip === "alan") cocuklar.push(new Paragraph({ spacing: { after: 40 },
    children: [run(o.etiket + ": ", { bold: true }), run(o.deger)] }));
  else if (o.tip === "p") cocuklar.push(new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 100 },
    children: [run(o.metin)] }));
  else if (o.tip === "madde") cocuklar.push(new Paragraph({ numbering: { reference: "madde", level: 0 },
    alignment: AlignmentType.JUSTIFIED, spacing: { after: 60 }, children: [run(o.metin)] }));
  else if (o.tip === "tablo") {
    const oran = o.genislik || o.basliklar.map(() => 1);
    const top = oran.reduce((x, y) => x + y, 0);
    const sutun = oran.map(x => Math.round(GEN * x / top));
    sutun[sutun.length - 1] += GEN - sutun.reduce((x, y) => x + y, 0);
    const hucre = (metin, i, baslik) => new TableCell({ borders: kenarlar, width: { size: sutun[i], type: WidthType.DXA },
      shading: baslik ? { fill: "E6E6E6", type: ShadingType.CLEAR, color: "auto" } : undefined,
      margins: { top: 60, bottom: 60, left: 90, right: 90 },
      children: [new Paragraph({ children: [run(String(metin), { size: 18, bold: baslik })] })] });
    const satirlar = [new TableRow({ tableHeader: true, children: o.basliklar.map((h, i) => hucre(h, i, true)) })]
      .concat(o.satirlar.map(s => new TableRow({ children: s.map((c, i) => hucre(c, i, false)) })));
    cocuklar.push(new Table({ width: { size: GEN, type: WidthType.DXA }, columnWidths: sutun, rows: satirlar }));
    cocuklar.push(new Paragraph({ spacing: { after: 120 }, children: [] }));
  } else if (o.tip === "ref") {
    cocuklar.push(new Paragraph({ spacing: { after: 20 }, indent: { left: 360, hanging: 360 },
      children: [run(`${o.no}. ${o.metin}`, { size: 21 })] }));
    cocuklar.push(new Paragraph({ spacing: { after: 100 }, indent: { left: 600 },
      children: [run(`GitHub / kaynak: ${o.link} · `, { size: 19 }), run(o.durum, { size: 19, italics: true })] }));
  } else if (o.tip === "imza") cocuklar.push(new Paragraph({ spacing: { before: 360 }, children: [run(o.metin, { bold: true })] }));
}

const doc = new Document({
  creator: "Çağatay ALTINTOPAÇ", title: "Bitirme Projesi Öneri Formu (güncel)",
  styles: {
    default: { document: { run: { font: FONT, size: 22 } } },
    paragraphStyles: [{ id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
      run: { font: FONT, size: 24, bold: true }, paragraph: { spacing: { before: 240, after: 100 }, keepNext: true, outlineLevel: 0 } }],
  },
  numbering: { config: [{ reference: "madde", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•",
    alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] }] },
  sections: [{
    properties: { page: { size: { width: SAYFA_GEN, height: 16838 },
      margin: { top: 1247, bottom: 1134, left: KENAR, right: KENAR } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.RIGHT,
      children: [new TextRun({ children: ["Sayfa ", PageNumber.CURRENT], font: FONT, size: 16 })] })] }) },
    children: cocuklar,
  }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(cikti, b); console.log("DOCX:", cikti); });
