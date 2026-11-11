"""
Hafta 8 ek testleri (A–I) sonuç Excel'i
======================================
kod/results/dis_testler/*_ozet.csv dosyalarından birleşik bir Excel üretir.
Çalıştırma (ana .venv):  .venv\\Scripts\\python.exe dis_testler\\excel_ek_testler.py
Çıktı: haftalik-gorusmeler/Hafta-08/dokumanlar/Hafta08_Ek_Testler_Sonuclar.xlsx
E ve I sonuçları varsa (E_alibi_ozet.csv, I_fl_aile_ozet.csv) onlar da eklenir; yoksa "bekliyor" yazılır.
"""

import os

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

KOD = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SONUC = os.path.join(KOD, "results", "dis_testler")
CIKTI = os.path.join(KOD, "..", "haftalik-gorusmeler", "Hafta-08", "dokumanlar", "Hafta08_Ek_Testler_Sonuclar_v2.xlsx")
SURUM = "v2 (11 Kasım 2026: E ve I eklendi; I = 10 Kasım koşusunun 20 kayması + 11 Kasım kalan 3 kayma, bkz. I_fl_KAYNAK.txt)"

AKISLAR = ["prior", "concept", "owdsg_ani", "owdsg_yumusak", "owdsg_yeni_sinif"]
AKIS_BASLIK = ["prior", "concept", "OWDSG ani", "OWDSG yumuşak", "OWDSG yeni sınıf"]
METRIK = ["episode_recall", "f1", "mdt_parca", "far", "toplam_alarm", "sure_s"]

FONT = "Arial"
LACIVERT = "14213D"
BASLIK_FILL = PatternFill("solid", fgColor=LACIVERT)
BIZIM_FILL = PatternFill("solid", fgColor="E3ECF6")
INCE = Side(style="thin", color="BFD3E6")
KENAR = Border(left=INCE, right=INCE, top=INCE, bottom=INCE)


def ozet_oku(dosya, test, dedektor_sutun="dedektor"):
    """İki satır başlıklı (metrik, mean/std) özet CSV -> uzun tablo (mean değerleri)."""
    df = pd.read_csv(os.path.join(SONUC, dosya), header=[0, 1])
    ilk = [c for c in df.columns if c[0].startswith("Unnamed") or c[1].startswith("Unnamed")]
    anahtar_adlari = [str(df.iloc[0][c]) for c in ilk]
    df = df.iloc[1:].reset_index(drop=True)
    out = pd.DataFrame({ad: df[c] for ad, c in zip(anahtar_adlari, ilk)})
    for m in METRIK + ["sure_sn"]:
        if (m, "mean") in df.columns:
            out[m] = pd.to_numeric(df[(m, "mean")], errors="coerce")
            out[m + "_std"] = pd.to_numeric(df[(m, "std")], errors="coerce")
    if "sure_sn" in out and "sure_s" not in out:
        out["sure_s"] = out.pop("sure_sn")
    out["test"] = test
    return out


def tum_etiketsiz():
    parcalar = []
    f = ozet_oku("F_frouros_ozet.csv", "F · frouros")
    bizim = f[f.dedektor.str.startswith("BİZİM")].copy()
    bizim["test"] = "Bizim (Hafta 7 ana deney, önbellek)"
    parcalar += [bizim, f[~f.dedektor.str.startswith("BİZİM")]]
    for dosya, test in [("G_menelaus_ozet.csv", "G · menelaus"), ("H_d3_ozet.csv", "H · D3 (Bilkent)")]:
        d = ozet_oku(dosya, test)
        parcalar.append(d[~d.dedektor.str.startswith("BİZİM")])
    b = ozet_oku("B_abcd_ozet.csv", "B · ABCD")
    b = b[~((b.dedektor != "ABCD (Cerqueira ayarı)") & (b.oznitelik == "ResNet-512"))].copy()
    b["dedektor"] = b.dedektor.where(b.dedektor.str.startswith("ABCD"), "BİZİM " + b.dedektor + " (PCA-32)")
    parcalar.append(b.drop(columns=["oznitelik"]))
    for dosya, test in [("E_alibi_ozet.csv", "E · alibi-detect")]:
        if os.path.exists(os.path.join(SONUC, dosya)):
            d = ozet_oku(dosya, test)
            parcalar.append(d[~d.dedektor.str.startswith("BİZİM")])
    return pd.concat(parcalar, ignore_index=True)


def baslik_yaz(ws, satir, basliklar, genislik=None):
    for j, b in enumerate(basliklar, 1):
        c = ws.cell(satir, j, b)
        c.font = Font(name=FONT, bold=True, color="FFFFFF")
        c.fill = BASLIK_FILL
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = KENAR
    ws.row_dimensions[satir].height = 32


def hucre(ws, r, c, v, fmt=None, bold=False, fill=None, wrap=False):
    if isinstance(v, float) and pd.isna(v):
        v = None
    x = ws.cell(r, c, v)
    x.font = Font(name=FONT, bold=bold)
    x.border = KENAR
    x.alignment = Alignment(vertical="center", wrap_text=wrap)
    if fmt:
        x.number_format = fmt
    if fill:
        x.fill = fill
    return x


def ust_bilgi(ws, baslik, aciklama):
    ws["A1"] = baslik
    ws["A1"].font = Font(name=FONT, bold=True, size=14, color=LACIVERT)
    ws["A2"] = aciklama
    ws["A2"].font = Font(name=FONT, italic=True, size=9, color="4A5568")


def genislikler(ws, w):
    for j, g in enumerate(w, 1):
        ws.column_dimensions[get_column_letter(j)].width = g


def pivot_sayfa(wb, ad, df, metrik, baslik, aciklama, fmt, ortalama=True):
    ws = wb.create_sheet(ad)
    ust_bilgi(ws, baslik, aciklama)
    bas = ["Dedektör", "Test / kaynak"] + AKIS_BASLIK + (["5 akış ortalaması"] if ortalama else [])
    baslik_yaz(ws, 4, bas)
    sira = df.drop_duplicates("dedektor")[["dedektor", "test"]].values.tolist()
    for i, (ded, test) in enumerate(sira, 5):
        dolgu = BIZIM_FILL if ded.startswith("BİZİM") else None
        hucre(ws, i, 1, ded, bold=ded.startswith("BİZİM"), fill=dolgu)
        hucre(ws, i, 2, test, fill=dolgu)
        for j, a in enumerate(AKISLAR, 3):
            v = df[(df.dedektor == ded) & (df.akis == a)][metrik]
            hucre(ws, i, j, float(v.iloc[0]) if len(v) else None, fmt, fill=dolgu)
        if ortalama:
            tam = all(len(df[(df.dedektor == ded) & (df.akis == a)]) for a in AKISLAR)
            f = f"=AVERAGE(C{i}:G{i})" if tam else "eksik akış"
            hucre(ws, i, 8, f, fmt, bold=True, fill=dolgu)
    son = 4 + len(sira)
    ws.freeze_panes = "C5"
    genislikler(ws, [38, 30, 11, 11, 12, 14, 15, 14])
    return ws, son


I_AILE = "I_fl_aile_ozet.csv"
AILE_AD = {"rand": "Kayma yok (I. tip hata)", "gn": "Gauss gürültüsü", "img": "Görüntü dönüşümü",
           "ko": "Sınıf çıkarma", "cifar10.1": "CIFAR-10.1 (doğal kayma)"}


def i_aile():
    yol = os.path.join(SONUC, I_AILE)
    return pd.read_csv(yol) if os.path.exists(yol) else None


def i_kisa_ozet():
    a = i_aile()
    if a is None:
        return ""
    s = "1000"
    parcalar = []
    for aile in ["gn", "img", "ko", "cifar10.1"]:
        alt = a[a.aile == aile].set_index("dedektor")[s]
        parcalar.append(f"{AILE_AD[aile]} n=1000: " + ", ".join(
            f"{d.replace('BİZİM MMD-permütasyon', 'BİZİM').replace('alibi ', '')} {v:.2f}" for d, v in alt.items()))
    return " | ".join(parcalar)


def i_degerlendirme():
    a = i_aile()
    if a is None:
        return []
    sat = []
    for aile in ["rand", "gn", "img", "ko", "cifar10.1"]:
        alt = a[a.aile == aile].set_index("dedektor")
        metin = "; ".join(f"{d}: n=100 → {r['100']:.2f}, n=1000 → {r['1000']:.2f}" for d, r in alt.iterrows())
        sat.append(("v2 · Test I", f"{AILE_AD[aile]} — tespit oranı: {metin}", "I_Aile"))
    return sat


def i_sayfalari(wb):
    a = i_aile()
    if a is None:
        return
    from openpyxl.drawing.image import Image as XLImage
    for ad, dosya, anahtar in [("I_Aile", I_AILE, ["aile", "dedektor"]), ("I_Kayma", "I_fl_ozet.csv", ["kayma", "dedektor"])]:
        d = pd.read_csv(os.path.join(SONUC, dosya))
        ws = wb.create_sheet(ad)
        ust_bilgi(ws, "v2 · Test I — Failing Loudly protokolü (Rabanser ve ark., NeurIPS 2019), CIFAR-10 / CIFAR-10.1",
                  "Hücre = tespit oranı (α = 0.05, her hücre 20 rastgele koşu; aile sayfasında kaymalar üzerinden ortalama). "
                  "'Kayma yok' satırında ideal değer ≈ 0.05")
        baslik_yaz(ws, 4, anahtar + [f"n = {c}" for c in d.columns[2:]])
        for i, r in enumerate(d.itertuples(index=False), 5):
            dolgu = BIZIM_FILL if str(r[1]).startswith("BİZİM") else None
            for j, v in enumerate(r, 1):
                if j == 1 and anahtar[0] == "aile":
                    v = AILE_AD.get(v, v)
                hucre(ws, i, j, v, "0.00" if j > 2 else None, fill=dolgu)
        ws.freeze_panes = "C5"
        genislikler(ws, [24, 36] + [10] * (len(d.columns) - 2))
        if ad == "I_Aile" and os.path.exists(os.path.join(SONUC, "I_fl_grafik.png")):
            img = XLImage(os.path.join(SONUC, "I_fl_grafik.png"))
            img.width, img.height = img.width * 0.45, img.height * 0.45
            ws.add_image(img, f"A{len(d) + 7}")


def main():
    df = tum_etiketsiz()
    wb = Workbook()

    # ---------------- 0. Okuma rehberi
    ws = wb.active
    ws.title = "Oku_Beni"
    ust_bilgi(ws, "Hafta 8 — Dış testler A–I: birleşik sonuçlar",
              "Çağatay ALTINTOPAÇ (230201072) · BLM403 · 8 Kasım 2026 · kaynak: kod/results/dis_testler/*.csv")
    satirlar = [
        ("Sayfa", "İçerik"),
        ("F1_Akis", "Etiketsiz dedektörlerin akış başına F1'i ve 5 akış ortalaması (grafikli)"),
        ("Recall_Akis", "Akış başına kayma yakalama oranı (episode recall)"),
        ("MDT_Akis", "Ortalama tespit gecikmesi (parça; 1 parça = 500 örnek). Boş = hiç yakalanmadı"),
        ("FAR_Akis", "Yanlış alarm oranı (parça başına)"),
        ("Alarm_Akis", "Toplam alarm sayısı (gerçek kayma sayısı: prior 4, concept 4, ani 3, yumuşak 3, yeni sınıf 3)"),
        ("Tum_Metrikler", "Bütün etiketsiz dedektörlerin tüm metrikleri (ortalama ± std, 3 tohum)"),
        ("C_MOA_Etiketli", "Test C: etiketli MOA dedektörleri, etiket gecikmesi 1/500/1000/5000"),
        ("C_LeadTime", "Test C: bizim yöntemin etiketli dedektörlere göre öne geçmesi (parça)"),
        ("Testler", "A–I testlerinin repo, soru, durum ve kısa sonucu"),
        ("Degerlendirme", "Güçlü/zayıf yanlar ve sunum için iddia sınırları"),
        ("Ham_F / Ham_G / Ham_H", "Koşu bazında ham sonuçlar (her tohum ayrı satır)"),
        ("", ""),
        ("Protokol", "Akış 100 parça × 500 örnek, ResNet-18 512-d gömme; değerlendirme Cerqueira EvaluateDriftDetector, max_delay 2500"),
        ("", "Bizim dedektörler: MMD² permütasyon (B=200, α=0.01) ve bölge-ADWIN (K-Means K=10). 3 tohum (0,1,2)"),
        ("Not", "Mavi satırlar bizim yöntemimiz. 'eksik akış' = o test o akışta koşulmadı (B yalnızca 3 akış)"),
        ("Sürüm", SURUM + ". v1 (8 Kasım) A–H içeriyordu; E ve I o koşuda bellek yetersizliğinden kesilmişti"),
        ("I_Aile / I_Kayma", "Test I (Failing Loudly): kayma ailesi ve kayma türü başına tespit oranı, örneklem boyutu n'e göre (grafikli)"),
    ]
    for i, (a, b) in enumerate(satirlar, 4):
        if i == 4:
            baslik_yaz(ws, 4, [a, b])
        else:
            hucre(ws, i, 1, a, bold=True)
            hucre(ws, i, 2, b, wrap=True)
    genislikler(ws, [24, 120])

    # ---------------- 1. pivotlar
    ws, son = pivot_sayfa(wb, "F1_Akis", df, "f1", "Etiketsiz dedektörler — akış başına F1",
                          "3 tohum ortalaması. Ortalama sütunu Excel formülüdür.", "0.00")
    ch = BarChart()
    ch.type = "bar"
    ch.title = "5 akış ortalama F1"
    ch.y_axis.title = "F1"
    ch.add_data(Reference(ws, min_col=8, min_row=4, max_row=son), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=1, min_row=5, max_row=son))
    ch.height, ch.width = 11, 18
    ch.legend = None
    ws.add_chart(ch, "J4")
    pivot_sayfa(wb, "Recall_Akis", df, "episode_recall", "Akış başına kayma yakalama oranı (episode recall)",
                "1.00 = akıştaki her kayma en az bir alarmla yakalandı", "0.00")
    pivot_sayfa(wb, "MDT_Akis", df, "mdt_parca", "Ortalama tespit gecikmesi (parça)",
                "Küçük = daha erken. Boş hücre = hiç yakalanmadı (gecikme tanımsız)", "0.00", ortalama=False)
    pivot_sayfa(wb, "FAR_Akis", df, "far", "Yanlış alarm oranı", "Parça başına yanlış alarm; 0 = hiç yanlış alarm yok",
                "0.000")
    pivot_sayfa(wb, "Alarm_Akis", df, "toplam_alarm", "Toplam alarm sayısı",
                "Gerçek kayma sayısı: prior 4, concept 4, OWDSG ani 3, yumuşak 3, yeni sınıf 3", "0.0", ortalama=False)

    # ---------------- 2. tüm metrikler
    ws = wb.create_sheet("Tum_Metrikler")
    ust_bilgi(ws, "Tüm etiketsiz dedektörler — tüm metrikler", "ortalama ve standart sapma, 3 tohum")
    bas = ["Akış", "Dedektör", "Test"] + sum([[m, m + " std"] for m in METRIK], [])
    baslik_yaz(ws, 4, bas)
    for i, r in enumerate(df.sort_values(["akis", "test", "dedektor"]).itertuples(index=False), 5):
        r = r._asdict()
        dolgu = BIZIM_FILL if r["dedektor"].startswith("BİZİM") else None
        for j, v in enumerate([r["akis"], r["dedektor"], r["test"]], 1):
            hucre(ws, i, j, v, fill=dolgu)
        for k, m in enumerate(METRIK):
            hucre(ws, i, 4 + 2 * k, r.get(m), "0.000", fill=dolgu)
            hucre(ws, i, 5 + 2 * k, r.get(m + "_std"), "0.000", fill=dolgu)
    ws.freeze_panes = "D5"
    ws.auto_filter.ref = f"A4:{get_column_letter(len(bas))}{4 + len(df)}"
    genislikler(ws, [18, 36, 30] + [11] * 12)

    # ---------------- 3. MOA etiketli
    moa = ozet_oku("C_moa_ozet.csv", "C · MOA")
    ws = wb.create_sheet("C_MOA_Etiketli")
    ust_bilgi(ws, "Test C — Etiketli (gecikmeli doğrulamalı) MOA dedektörleri ve bizim etiketsiz yöntem",
              "gecikme = etiketin kaç örnek sonra geldiği; bizim satırlarda gecikme 0 (etiket kullanılmaz)")
    bas = ["Senaryo", "Etiket", "Dedektör", "Etiket gecikmesi", "Recall", "F1", "MDT (parça)", "FAR", "Alarm"]
    baslik_yaz(ws, 4, bas)
    for i, r in enumerate(moa.itertuples(index=False), 5):
        r = r._asdict()
        dolgu = BIZIM_FILL if r["etiket"] == "etiketsiz" else None
        vals = [r["senaryo"], r["etiket"], r["dedektor"], int(float(r["gecikme"])), r["episode_recall"], r["f1"],
                r["mdt_parca"], r["far"], r["toplam_alarm"]]
        for j, v in enumerate(vals, 1):
            hucre(ws, i, j, v, None if j <= 4 else ("0.000" if j == 8 else "0.00"), fill=dolgu)
    ws.freeze_panes = "D5"
    ws.auto_filter.ref = f"A4:I{4 + len(moa)}"
    genislikler(ws, [10, 11, 18, 15, 9, 9, 12, 9, 9])

    # ---------------- 4. lead time
    lt = pd.read_csv(os.path.join(SONUC, "C_lead_time.csv"))
    ws = wb.create_sheet("C_LeadTime")
    ust_bilgi(ws, "Test C — Öne geçme süresi (lead time)",
              "Pozitif = bizim alarm etiketli dedektörden o kadar parça ÖNCE. ikisi_de/yalniz_*: 12 kaymanın kaçını kim yakaladı")
    bas = ["Senaryo", "Bizim dedektör", "MOA dedektörü", "Etiket gecikmesi", "Ort. öne geçme (parça)",
           "Öne geçme (örnek)", "İkisi de", "Yalnız bizim", "Yalnız MOA", "Kayma sayısı"]
    baslik_yaz(ws, 4, bas)
    for i, r in enumerate(lt.itertuples(index=False), 5):
        vals = [r.senaryo, r.bizim, r.moa, int(r.gecikme), r.lead_parca_ort]
        for j, v in enumerate(vals, 1):
            hucre(ws, i, j, v, "0.00" if j == 5 else None)
        hucre(ws, i, 6, f'=IF(E{i}="","",E{i}*500)', "0")
        for j, v in enumerate([r.ikisi_de, r.yalniz_bizim, r.yalniz_moa, r.kayma_sayisi], 7):
            hucre(ws, i, j, int(v))
    ws.freeze_panes = "E5"
    ws.auto_filter.ref = f"A4:J{4 + len(lt)}"
    genislikler(ws, [10, 18, 14, 15, 18, 16, 9, 12, 11, 12])

    # ---------------- 5. testler
    ws = wb.create_sheet("Testler")
    ust_bilgi(ws, "Dış testler A–I — özet", "Durum: " + SURUM)
    bas = ["Test", "Repo / kaynak", "Soru", "Durum", "Kısa sonuç"]
    baslik_yaz(ws, 4, bas)
    e_var = os.path.exists(os.path.join(SONUC, "E_alibi_ozet.csv"))
    i_var = os.path.exists(os.path.join(SONUC, "I_fl_aile_ozet.csv"))
    testler = [
        ("A", "OWDSG akış üreteci", "Farklı kayma biçimlerinde (ani/yumuşak/yeni sınıf) çalışıyor mu?", "✅ Tamamlandı (H7)",
         "Ani F1 1.00, yumuşak 1.00 (perm), yeni sınıf 0.40"),
        ("B", "ABCD (Cerqueira ve ark.)", "Otokodlayıcı tabanlı ABCD'ye göre?", "✅ Tamamlandı (H7)",
         "ABCD prior'da F1 0, ani 0.82; ~30 kat yavaş. Bizim perm PCA-32 de 0.92"),
        ("C", "MOA (ADWIN, DDM, EDDM, HDDM, RDDM, STEPD)", "Etiketli dedektörlere göre ne kadar erken?", "✅ Tamamlandı (H7)",
         "Prior'da gecikme 5000'de ~9–11 parça önde; concept'te etiketliler kazanıyor"),
        ("D", "AL_delay (PRopagate)", "Gecikmeli aktif öğrenme yöntemiyle karşılaştırma", "❌ Çalıştırılamaz",
         "Repodaki 34 modülün 33'ü yok; scikit-multiflow Python 3.12'de kurulamıyor"),
        ("E", "SeldonIO/alibi-detect 0.13", "Endüstri standardı MMD/LSDD/KS ile tutarlı mıyız?",
         "✅ Tamamlandı" if e_var else "⏳ Yeniden koşulacak (bellek)",
         "Deneme koşusu: prior'da üçü de 4/4, F1 1.00" if not e_var else
         "v2: 5 akış ort. F1 — alibi MMD 0.72, BİZİM MMD-perm 0.67, LSDD 0.61, KS 0.59. Uygulamamız referans MMD ile tutarlı"),
        ("F", "IFCA/frouros 0.9", "Boyut başına istatistiksel testlere göre?", "✅ Tamamlandı",
         "KS ort. F1 0.65 (bizim 0.67); yumuşak kaymada bizim MDT 6.9, KS 12.8"),
        ("G", "mitre/menelaus 0.2", "Yoğunluk/histogram tabanlı dedektörlere göre?", "✅ Tamamlandı",
         "HDDDM ort. F1 0.41, FAR 0.07–0.13; kdq-ağacı ve PCACD neredeyse hiç alarm vermedi"),
        ("H", "ogozuacik/D3 (Bilkent, CIKM 2019)", "Ayırt edici (sınıflandırıcı tabanlı) dedektöre göre?", "✅ Tamamlandı",
         "w=100: recall 1 ama ~185 alarm (FAR 1.5–2.7); w=500: yalnız ani kayma"),
        ("I", "steverab/failing-loudly + CIFAR-10.1", "Görüntünün kendisi değişince (gürültü, dönüşüm, sınıf kaybı, doğal kayma)?",
         "✅ Tamamlandı" if i_var else "⏳ Yeniden koşulacak (gömmeler hazır)",
         "Deneme: ko_1.0, n=1000 bizim 0.93, LSDD 0.80, KS 0.53" if not i_var else "v2: " + i_kisa_ozet()),
    ]
    for i, t in enumerate(testler, 5):
        for j, v in enumerate(t, 1):
            hucre(ws, i, j, v, wrap=True, bold=(j == 1))
    genislikler(ws, [6, 34, 44, 26, 62])

    # ---------------- 6. değerlendirme
    ws = wb.create_sheet("Degerlendirme")
    ust_bilgi(ws, "Değerlendirme — sunumda söylenebilecekler ve sınırlar", "Sayılar F1_Akis / MDT_Akis / C_LeadTime sayfalarından")
    baslik_yaz(ws, 4, ["Tür", "Bulgu", "Kanıt"])
    deg = [
        ("v2 · Düzeltme", "5 akış ortalama F1'de birinci alibi MMDDrift (0.72); bizim MMD-perm 0.67 ile ikinci, frouros KS 0.65. "
                          "v1'deki 'en yüksek F1 bizim' ifadesi geçersiz. MMD ailesi en iyi aile; uygulamamız alibi'nin referans MMD'siyle "
                          "tutarlı (fark yeni sınıf akışından: 0.62 vs 0.40, olası neden çekirdek bant genişliği seçimi)", "F1_Akis"),
        ("Güçlü", "Yumuşak kaymada ~2 kat erken: MDT 6.9 parça, KS 12.8, Welch 10.9, HDDDM 8.2; F1 1.00", "MDT_Akis"),
        ("Güçlü", "Yanlış alarm oranı 0–0.02; HDDDM 0.07–0.13, D3 w=100 1.5–2.7", "FAR_Akis"),
        ("Güçlü", "Etiket gecikmesi 5000'de etiketli dedektörlerden 8.6–11.7 parça (~4.300–5.800 örnek) önce alarm",
         "C_LeadTime"),
        ("Güçlü", "Ani kaymada bölge-ADWIN en hızlısı: 0.13 parça", "MDT_Akis"),
        ("Zayıf / sınır", "Concept kayması (yalnız P(y|x) değişiyor) etiketsiz olarak yakalanamıyor: F1 0–0.13. "
                          "Teorik sınır; hiçbir etiketsiz dedektör güvenilir değil. Öneri: etiketsiz erken uyarı + gecikmeli etiketle doğrulama (hibrit)",
         "F1_Akis, C_MOA_Etiketli"),
        ("Zayıf", "Yeni sınıf akışında herkes zayıf; bizim 0.40 en iyi ama düşük", "F1_Akis"),
        ("Zayıf", "Bölge-ADWIN yumuşak kaymada 0.17; iki dedektör birbirini tamamlıyor", "F1_Akis"),
        ("Rakip notu", "kdq-ağacı ve PCACD 512-d gömmede çalışmıyor -> derin temsilde çekirdek tabanlı test gerekli", "F1_Akis"),
        ("Rakip notu", "D3 pencere boyutuna aşırı duyarlı (w=100 alarm seli, w=500 yalnız ani)", "Alarm_Akis"),
        ("v2 · Not", "alibi KSDrift yumuşak kaymada F1 1.00 ama ~41 alarm: Cerqueira protokolü kayma penceresindeki fazla alarmı cezalandırmıyor", "Alarm_Akis"),
    ] + i_degerlendirme()
    for i, t in enumerate(deg, 5):
        for j, v in enumerate(t, 1):
            hucre(ws, i, j, v, wrap=True, bold=(j == 1),
                  fill=BIZIM_FILL if t[0] == "Güçlü" else None)
    genislikler(ws, [14, 110, 26])

    # ---------------- 7. ham
    for dosya, ad in [("F_frouros_kosular.csv", "Ham_F"), ("G_menelaus_kosular.csv", "Ham_G"), ("H_d3_kosular.csv", "Ham_H")]:
        ham = pd.read_csv(os.path.join(SONUC, dosya))
        ws = wb.create_sheet(ad)
        ust_bilgi(ws, f"Ham koşu sonuçları — {dosya}", "her satır bir (akış, tohum, dedektör)")
        baslik_yaz(ws, 4, list(ham.columns))
        for i, r in enumerate(ham.itertuples(index=False), 5):
            for j, v in enumerate(r, 1):
                hucre(ws, i, j, v.item() if hasattr(v, "item") else v)
        ws.freeze_panes = "A5"
        ws.auto_filter.ref = f"A4:{get_column_letter(len(ham.columns))}{4 + len(ham)}"
        genislikler(ws, [18, 7, 34] + [12] * (len(ham.columns) - 3))

    i_sayfalari(wb)
    wb.calculation.fullCalcOnLoad = True
    os.makedirs(os.path.dirname(CIKTI), exist_ok=True)
    wb.save(CIKTI)
    print("yazıldı:", os.path.abspath(CIKTI), "| dedektör sayısı:", df.dedektor.nunique())


if __name__ == "__main__":
    main()
