"""
Tüm raporların bilgi tablosu (Hafta 1–11) → tek Excel
====================================================
Sayfalar:
  Oku_Beni, Haftalar, Belgeler (proje klasöründeki her rapor/doküman; otomatik taranır ve bilinen hatalı ifadeler işaretlenir),
  Sonuclar (ana sayısal sonuçlar, sonuç dosyalarından), Deneyler + Deneme_Gecmisi (deney envanterinden),
  Depolar (depo durum analizinden), Akademik_Takvim, Duzeltmeler, Acik_Isler, Referanslar.
Çalıştırma (kod/ içinde): .venv\\Scripts\\python.exe scripts\\tum_raporlar_excel.py
Önkoşul: Hafta11_Deney_Envanteri.xlsx (deney_envanteri.py) ve Hafta11_GitHub_Repo_Durum_Analizi.xlsx (repo_durum_excel.py)
Çıktı: haftalik-gorusmeler/Hafta-11/dokumanlar/Hafta11_Tum_Raporlar_Bilgi_Tablosu.xlsx
"""
import datetime as dt
import os
import re

import pandas as pd

KOD = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PROJE = os.path.dirname(KOD)
H11 = os.path.join(PROJE, "haftalik-gorusmeler", "Hafta-11", "dokumanlar")
CIKTI = os.path.join(H11, "Hafta11_Tum_Raporlar_Bilgi_Tablosu.xlsx")
R = os.path.join(KOD, "results")
SUNUCU = os.path.join(PROJE, "haftalik-gorusmeler", "Hafta-09", "dokumanlar", "alibi_detect_kume_sonuclari")
TARANACAK = ["haftalik-gorusmeler", "raporlar", "tubitak-2209", "arastirma-problemleri"]
UZANTI = (".md", ".pdf", ".xlsx", ".docx", ".html", ".tex", ".zip", ".xls")

# Bilinen hatalı / doğrulanamayan ifadeler (Hafta 10–11 gözden geçirmesi)
HATALI = [
    (r"1800\s*[–-]\s*4750|1800 ila 4200|1800-4200|\+1800 Örnek|\+4\.750", "Kaynaksız lead-time sayısı; doğrusu S1 (30 tohum): ADWIN/DDM/HDDM_A/RDDM 8.0–9.9 parça (≈4000–5000 örnek), 7 dedektöre göre 4.2–10.0 parça"),
    (r"12 kaymanın 12'sini de \(%100\)", "30 tohumda 120 kayma var; yakalanan %96.7 (perm.) / %98.3 (bölge)"),
    (r"500,\s*2000,\s*5000", "Etiket gecikmeleri 500, 1000, 5000"),
    (r"%84\.2", "PUDD baseline logla doğrulanamıyor; logdan ≈ %83.6"),
    (r"Kümeleme tabanlı ve kernel", "'Küme' = hesaplama sunucusu, kümeleme algoritması değil"),
    (r"\$32 \t", "Bozuk LaTeX kaçışı (\\t sekme olmuş)"),
]
DUZELTME = re.compile(r"doğrulanamı|uymuyor|üretilemiyor|[Dd]oğrusu|yerine|düzelt|Düzelt|kaynaksız|Kaynaksız|"
                      r"[Hh]atalı|geçersiz|→|Eski ifade|yanlış|hesaplanan", re.I)
# Düzeltme tablolarının başlıkları (geniş pencere, katı sözcükler)
DUZELTME_TABLO = re.compile(r"Hatalı ifade|Hatalı / eski ifade|\| Doğrusu \||sunumlarında düzeltilenler|"
                            r"gözden geçirilmesi|fark edilen sorunlar", re.I)
# Bilinen belgelerin kısa açıklaması (göreli yol → açıklama, kategori)
ACIKLAMA = {
    "Hafta-02/dokumanlar/ap_öneri.pdf": ("Araştırma problemi önerisi v1", "Teslim"),
    "Hafta-04/dokumanlar/ap_öneri_2.pdf": ("Araştırma problemi önerisi v2", "Teslim"),
    "Hafta-04/dokumanlar/Kavram_Kaymasi_Temel_Kavramlar.pdf": ("Kavram kayması matematiksel tanımlar", "Ders notu"),
    "Hafta-04/dokumanlar/testgithubları.pdf": ("Açık kaynak drift kütüphaneleri analizi", "Ön çalışma"),
    "Hafta-05/dokumanlar/1_Ara_Teslim_Problem_Tanimi_ve_Literatur_Ozeti.pdf": ("1. Ara Teslim (88.3)", "Teslim"),
    "Hafta-05/dokumanlar/Hafta_05_Calisma_ve_Deney_Plani.md": ("Baseline çalışma ve deney planı", "Plan"),
    "Hafta-05/dokumanlar/Gemini_Deep_Research_Rehberi_ve_Proje_Promptlari.md": ("Literatür tarama prompt rehberi", "Rehber"),
    "Hafta-06/dokumanlar/Hafta_06_Akademik_Yol_Haritasi_ve_Konferans_Bildiri_Rehberi.md": ("Hafta 6–15 yol haritası, SİU rehberi", "Plan"),
    "Hafta-06/dokumanlar/hocaya_soylenecek_ince_noktalar_ve_savunma_rehberi.md": ("Danışman görüşmesi notları", "Rehber"),
    "Hafta-06/dokumanlar/IEEE_SIU_2027_Makale_Yazim_Rehberi_ve_Icerik_Plani.md": ("Bildiri yazım rehberi", "Rehber"),
    "Hafta-07/dokumanlar/Hafta_07_Durum_Denetimi_ve_Is_Plani.md": ("Hafta 5–6 teslim denetimi, tutarlılık sorunları", "Denetim"),
    "Hafta-07/dokumanlar/Hafta_07_Yol_Haritasi.md": ("H7 kod düzeltmeleri ve ilk deney sonuçları", "Rapor"),
    "Hafta-08/dokumanlar/Hafta_08_Gorevler.md": ("Vize haftası görevleri, TÜBİTAK/SİU tarihleri", "Görev"),
    "Hafta-08/dokumanlar/Hafta08_Repo_ve_Sonuclar.xlsx": ("H7 + Test A–D sonuçları (17 sayfa)", "Sonuç tablosu"),
    "Hafta-08/dokumanlar/Hafta08_Ek_Testler_Sonuclar.xlsx": ("Test A–H birleşik sonuç v1", "Sonuç tablosu"),
    "Hafta-08/dokumanlar/Hafta08_Ek_Testler_Sonuclar_v2.xlsx": ("Test A–I birleşik sonuç v2 (17 dedektör)", "Sonuç tablosu"),
    "Hafta-08/dokumanlar/Hafta08_Veri_Seti_Algoritma_Sonuc_Raporu.md": ("Veri seti, algoritma, repo sonuç raporu (+v2 eki)", "Rapor"),
    "Hafta-08/dokumanlar/Hafta08_Prototip_Teslim_Rehberi.md": ("2. Ara Teslim prototip/demo rehberi", "Rehber"),
    "Hafta-09/dokumanlar/Hafta_09_Gorevler.md": ("H9 görevleri ve durumları", "Görev"),
    "Hafta-09/dokumanlar/Hafta09_Alibi_Detect_Kume_Deney_Raporu.md": ("Sunucuda Test E (çevrimiçi) ve Test I temiz koşu", "Rapor"),
    "Hafta-09/dokumanlar/Hafta09_Deney_Durum_Tablosu.md": ("31 deneyin durum tablosu ve H9 sonuçları", "Rapor"),
    "Hafta-09/dokumanlar/Hafta09_Deney_Envanteri.xlsx": ("Deney envanteri (H9)", "Sonuç tablosu"),
    "Hafta-09/dokumanlar/Hafta09_TUBITAK_SIU_Yol_Haritasi.pdf": ("TÜBİTAK 2209-A ve SİU 2027 yol haritası", "Plan"),
    "Hafta-10/dokumanlar/Hafta_10_Gorevler.md": ("H10 görevleri ve durumları", "Görev"),
    "Hafta-10/dokumanlar/Hafta10_Deney_ve_Yazim_Raporu.md": ("PUDD, ELEC2, SİU şablonu; 33 deneylik envanter", "Rapor"),
    "Hafta-10/dokumanlar/Hafta10_Deney_Envanteri.xlsx": ("Deney envanteri (H10)", "Sonuç tablosu"),
    "Hafta-10/dokumanlar/2209A_Proje_Metni_Final_23Kasim.md": ("TÜBİTAK 2209-A nihai metin", "TÜBİTAK"),
    "Hafta-11/dokumanlar/Hafta_11_Gorevler.md": ("H11 görevleri", "Görev"),
    "Hafta-11/dokumanlar/Hafta11_Test_Plani.md": ("H11 test planı (T1–T8)", "Plan"),
    "Hafta-11/dokumanlar/Hafta01_10_Genel_Rapor.md": ("Hafta 1–10 genel rapor", "Rapor"),
    "Hafta-11/dokumanlar/Hafta01_10_Genel_Rapor.pdf": ("Hafta 1–10 genel rapor (PDF)", "Rapor"),
    "Hafta-11/dokumanlar/Hafta11_GitHub_Repo_Durum_Analizi.xlsx": ("15 deponun durum analizi", "Sonuç tablosu"),
    "Hafta-11/dokumanlar/Hafta11_Deney_Envanteri.xlsx": ("Deney envanteri (41 deney; S1–S6 hoca sunucusu + Neredeyiz sayfası)", "Sonuç tablosu"),
    "Hafta-11/dokumanlar/sonuclar/SONUC_OZETI.md": ("Hocanın S1–S6 sonuç özeti ve danışman kararları", "Sonuç / danışman"),
    "Hafta-11/dokumanlar/sonuclar/BILG_DURUM.md": ("BILG-MS-7B17 sunucu koşu raporu (S2-G, S2-H, S6)", "Sonuç / danışman"),
    "Hafta-12/dokumanlar/Hafta_12_Gorevler.md": ("H12 durum analizi ve görevler", "Görev"),
    "Hafta-12/dokumanlar/Hafta12_Deney_Envanteri.xlsx": ("Deney envanteri (H12; 41 deney)", "Sonuç tablosu"),
}


def kategori(yol, ad):
    if "/sunum/" in yol or "Sunum" in ad:
        return "Sunum"
    if "02_Referans_Makaleler" in yol:
        return "Referans makale"
    if ad.endswith(".zip"):
        return "Teslim paketi"
    if "siu2027" in yol:
        return "SİU bildirisi"
    if "tubitak" in yol.lower() or "2209A" in ad:
        return "TÜBİTAK"
    if "Proje_Onerisi" in ad or "PROJE_ONERISI" in ad:
        return "Proje önerisi"
    return "Doküman"


def hafta_bul(yol):
    m = re.search(r"Hafta-(\d+)", yol)
    return f"H{int(m.group(1))}" if m else "—"


def belgeler():
    satir = []
    for kok in TARANACAK:
        for d, _, dosyalar in os.walk(os.path.join(PROJE, kok)):
            if any(p in d for p in ("img", "sablon", "230201072_Hafta0", "__pycache__", "ciktilar")):
                continue
            for f in sorted(dosyalar):
                if not f.lower().endswith(UZANTI):
                    continue
                tam = os.path.join(d, f)
                rel = os.path.relpath(tam, PROJE).replace("\\", "/")
                kisa = rel.replace("haftalik-gorusmeler/", "")
                acik, kat = ACIKLAMA.get(kisa, ("", kategori(rel, f)))
                if not acik and "02_Referans_Makaleler" in rel:
                    acik = "Makale metni (md dönüşümü)" if f.endswith(".md") else os.path.splitext(f)[0].replace("_", " ")
                not_, alinti = [], []
                if f.lower().endswith((".md", ".html", ".tex")):
                    metin = open(tam, encoding="utf-8", errors="ignore").read()
                    for desen, aciklama in HATALI:
                        eslesmeler = list(re.finditer(desen, metin))
                        if not eslesmeler:
                            continue
                        # Eşleşmenin çevresinde düzeltme sözcüğü varsa belge hatayı DÜZELTMEK için alıntılıyordur
                        gercek = [m for m in eslesmeler
                                  if not DUZELTME.search(metin[max(0, m.start() - 160):m.end() + 160])
                                  and not DUZELTME_TABLO.search(metin[max(0, m.start() - 1500):m.start()])]
                        (not_ if gercek else alinti).append(aciklama)
                st = os.stat(tam)
                satir.append({"Hafta": hafta_bul(rel), "Kategori": kat, "Belge": f, "Açıklama": acik,
                              "Tür": os.path.splitext(f)[1][1:].upper(), "Boyut (KB)": round(st.st_size / 1024, 1),
                              "Son değişiklik": dt.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d"),
                              "Doğrulama notu": ("⚠️ " + " | ".join(not_)) if not_ else
                              (("ℹ️ Düzeltme olarak alıntılıyor: " + " | ".join(alinti)) if alinti else ""),
                              "Yol": rel})
    for f in ["Gözetimsiz Drift Detection Algoritmaları.xls", "Gözetimsiz Drift Detection Veri Setleri Detayları.xls"]:
        if os.path.exists(os.path.join(PROJE, f)):
            satir.append({"Hafta": "H5", "Kategori": "Envanter", "Belge": f, "Açıklama": "Literatür envanteri (Hafta 5)",
                          "Tür": "XLS", "Boyut (KB)": round(os.path.getsize(os.path.join(PROJE, f)) / 1024, 1),
                          "Son değişiklik": "", "Doğrulama notu": "", "Yol": f})
    return pd.DataFrame(satir)


def sonuclar():
    s = []

    def ekle(konu, olcut, deger, tekrar, kaynak, hafta):
        s.append({"Konu": konu, "Ölçüt": olcut, "Değer": deger, "Tohum / tekrar": tekrar, "Kaynak dosya": kaynak,
                  "Hafta": hafta})

    mc = pd.read_csv(os.path.join(R, "week09", "tekrar_ozet_MC.csv"))
    for r in mc.itertuples():
        ekle("Etiketsiz tespit (MC)", f"{r.akis} · {r.dedektor}: recall / F1 / MDT / FAR",
             f"{r.episode_recall_mean:.2f} / {r.f1_mean:.2f} / {r.mdt_parca_mean:.2f} / {r.far_mean:.3f}", 30,
             "kod/results/week09/tekrar_ozet_MC.csv", "H9")
    lt = pd.read_csv(os.path.join(R, "dis_testler", "C_lead_time.csv"))
    lt = lt[(lt.senaryo == "prior") & (lt.bizim == "MMD-permutasyon")]
    for L, g in lt.groupby("gecikme"):
        ekle("Lead time (Test C)", f"L = {L}: permütasyonun öne geçmesi (parça), 7 dedektör",
             f"{g.lead_parca_ort.min():+.2f} … {g.lead_parca_ort.max():+.2f}", 3, "results/dis_testler/C_lead_time.csv", "H7")
    e = pd.read_csv(os.path.join(SUNUCU, "E_alibi_ozet.csv"), header=[0, 1], index_col=[0, 1])
    f1 = e[("f1", "mean")].unstack(0)
    for ded, v in f1.mean(axis=1).sort_values(ascending=False).items():
        ekle("Dış geçerlilik (Test E, sunucu)", f"{ded}: 5 akış ort. F1", round(v, 3), 3,
             "Hafta-09/.../E_alibi_ozet.csv", "H9")
    for dosya, test in [("F_frouros_ozet.csv", "F"), ("G_menelaus_ozet.csv", "G"), ("H_d3_ozet.csv", "H")]:
        o = pd.read_csv(os.path.join(R, "dis_testler", dosya), header=[0, 1], index_col=[0, 1])
        for ded, v in o[("f1", "mean")].unstack(0).mean(axis=1).items():
            if not str(ded).startswith("BİZİM"):
                ekle(f"Dış geçerlilik (Test {test})", f"{ded}: 5 akış ort. F1", round(v, 3), 3,
                     f"results/dis_testler/{dosya}", "H8")
    ia = pd.read_csv(os.path.join(SUNUCU, "I_fl_aile_ozet.csv"))
    for r in ia.itertuples(index=False):
        ekle("Görüntü kaymaları (Test I, sunucu)", f"{r[0]} · {r[1]}: tespit oranı n=1000", round(r[-1], 3), 20,
             "Hafta-09/.../I_fl_aile_ozet.csv", "H9")
    fp = pd.read_csv(os.path.join(R, "week09", "fpr_guc_ozet.csv"))
    for (k, g), x in fp.groupby(["kayma", "gamma_scale"]):
        ekle("Kalibrasyon (Test I protokolü)", f"{k}, γ×{g:g}: ort. tespit/yanlış alarm oranı (tüm n)",
             round(x.oran.mean(), 3), int(x.tekrar.max()), "results/week09/fpr_guc_ozet.csv", "H9")
    h = pd.read_csv(os.path.join(R, "week09", "hibrit_ozet.csv"))
    for r in h[h.L == 5000].itertuples():
        ekle("Hibrit uyarlama (L=5000)", f"{r.senaryo} · {r.strateji}: kayma sonrası doğruluk / toparlanma (parça)",
             f"{r.kayma_sonrasi_dog_mean:.3f} / {r.toparlanma_parca_mean:.2f}", 10, "results/week09/hibrit_ozet.csv", "H9")
    p = pd.read_csv(os.path.join(R, "week10", "pudd_ozet.csv"))
    for r in p.itertuples(index=False):
        ekle("PUDD kendi akışında", f"{r[0]}: recall / F1 / FAR / alarm",
             f"{r.episode_recall:.2f} / {r.f1:.2f} / {r.far:.2f} / {r.toplam_alarm:.1f}", 5, "results/week10/pudd_ozet.csv", "H10")
    el = pd.read_csv(os.path.join(R, "week10", "elec2_ozet.csv"))
    for r in el.itertuples(index=False):
        ekle("ELEC2", f"{r[0]}: olay yakalandı / gecikme (parça) / toplam alarm",
             f"{r.olay_yakalandi:.1f} / {r.olay_gecikme_parca:.2f} / {r.toplam_alarm:.1f}", 10,
             "results/week10/elec2_ozet.csv", "H10")
    ek = pd.read_csv(os.path.join(R, "week10", "elec2_etki_buyuklugu.csv"))
    sira = ek[ek.parca == 35].sira.iloc[0]
    ekle("ELEC2", "Victoria olayı (parça 35): ardışık MMD² sırası", f"{sira} / {len(ek)}", 1,
         "results/week10/elec2_etki_buyuklugu.csv", "H10")
    t4 = pd.read_csv(os.path.join(R, "week11", "t4_ozet.csv"))
    for r in t4[t4.akis == "owdsg_yeni_sinif"].itertuples():
        ekle("T4 yeni sınıf", f"{r.karsilastirma}: F1 eski → yeni (fark, %95 GA)",
             f"{r.f1_eski:.3f} → {r.f1_yeni:.3f} ({r.fark:+.3f}, [{r.fark_ga95_alt:+.3f}, {r.fark_ga95_ust:+.3f}]) — RET", 30,
             "results/week11/t4_ozet.csv", "H11")
    return pd.DataFrame(s)


HAFTALAR = pd.DataFrame([
    ["H1", "Eki 2026", "Konu seçimi, problem uzayı", "Danışmanla konu kararı", "—"],
    ["H2", "Eki 2026", "Proje önerisi", "ap_öneri.pdf", "Teslim"],
    ["H3", "Eki 2026", "Literatür (gecikmeli akış survey'i, No Free Lunch)", "Literatür sunumu", "—"],
    ["H4", "Eki 2026", "Matematiksel temel, açık kaynak depolar", "ap_öneri_2.pdf, repo taraması", "Teslim"],
    ["H5", "Eki 2026", "1. Ara Teslim, baseline planı", "88.3 (Pekiyi)", "Teslim"],
    ["H6", "28 Eki–4 Kas", "Ortam, River/PUDD baseline, akış üreteci, EDA", "Çalışan veri hattı", "Video eksik"],
    ["H7", "4–11 Kas", "P(X) bulgusu, iki senaryo, ResNet-18+MMD, bölge-ADWIN, Test A–D", "prior 12/12, 0 yanlış alarm", "Zip"],
    ["H8", "11–18 Kas", "Vize: Test E–I, demo, GitHub, TÜBİTAK taslağı", "Prototip, v2 Excel, vize sunumu", "Zip v2, 2. Ara Teslim"],
    ["H9", "18–25 Kas", "30 tohum, K, bant, hibrit, kalibrasyon; sunucu koşuları", "31 deneylik envanter; hibrit olumsuz", "—"],
    ["H10", "25 Kas–2 Ara", "PUDD kendi akışında, ELEC2, SİU şablonu", "Bildiri taslağı; 33 deney", "—"],
    ["H11", "2–9 Ara", "Genel rapor, depo analizi, sunum düzeltmeleri, T4; T1–T8 planı", "Genel rapor/sunum; T4 ret", "Devam ediyor"],
], columns=["Hafta", "Tarih", "Odak", "Ana çıktı", "Teslim / not"])

TAKVIM = pd.DataFrame([
    ["TÜBİTAK 2209-A", "Son başvuru + danışman onayı", "18 Kas 2026 17:30 (uzatılmış; nihai metinde 23 Kas yazıyor)", "Öğrencide; TYBS'den teyit"],
    ["TÜBİTAK 2209-A", "Kurum e-imzası", "23–30 Kas 2026", "Öğrencide takip"],
    ["TÜBİTAK 2209-A", "Sonuç ilanı", "Tahminen Mayıs 2027 (2025 çağrısı 13 May 2026)", "Bekleniyor"],
    ["Ders", "2. Ara Teslim (prototip + demo)", "15 Kas 2026 23:55", "GitHub hazır; video öğrencide"],
    ["SİU 2027", "Tam metin v1.0 → danışman", "16–23 Ara 2026 (H13)", "Taslak şablonda"],
    ["SİU 2027", "İç gönderim hedefi", "27–28 Oca 2027", "—"],
    ["SİU 2027", "Son gönderim (CMT)", "1 Şub 2027 23:59", "—"],
    ["SİU 2027", "Karar / kamera-hazır / kurultay", "30 Nis / 24 May / 4–7 Tem 2027", "—"],
], columns=["Hedef", "Olay", "Tarih", "Durum"])

DUZELTMELER = pd.DataFrame([
    ["Hafta 7 sunumu", "OWDSG 'sentetik 2D', AL_delay 'entegre'", "OWDSG ResNet gömmeleriyle; AL_delay çalışmadı", "Düzeltildi (H11)"],
    ["Hafta 8 sunumu", "+1800 / 1800–4200 / t=11.200 vs 6.450 (+4.750)", "Test C: 9.2–9.9 parça (≈4600–5000 örnek)", "Düzeltildi (H11)"],
    ["Hafta 8 sunumu", "'8 açık kaynak kütüphane', '18.000 karakter'", "9 dış test (A–I); karakter sayısı kaldırıldı", "Düzeltildi (H11)"],
    ["Hafta 8–9 sunumları", "L = 500, 2000, 5000", "500, 1000, 5000", "Düzeltildi (H11)"],
    ["Hafta 8–9 sunumları", "'Alibi kümeleme deneyleri'", "Küme = hesaplama sunucusu", "Düzeltildi (H11)"],
    ["Hafta 9 sunumu", "S1–S5, '~0.3–0.4 parça', 'α=0.01'de sınırlandı'", "S0–S6, 'en fazla 0.4', FPR 0.047 (α=0.05)", "Düzeltildi (H11)"],
    ["Hafta 6 sunumu", "%84.2 PUDD baseline", "Logdan ≈ %83.6", "Orijinal sunum; değiştirilmedi, not düşüldü"],
    ["TÜBİTAK nihai metin", "30 tohumda '12/12 (%100)'", "%96.7 (perm.) / %98.3 (bölge)", "Sonuç raporunda düzeltilecek"],
    ["TÜBİTAK nihai metin", "'1800–4750 örnek önce'", "S1 (30 tohum): 4.2–10.0 parça (7 dedektör); 8.0–9.9 (ADWIN/DDM/HDDM_A/RDDM)", "Sonuç raporunda düzeltilecek"],
    ["TÜBİTAK nihai metin", "Bozuk LaTeX kaçışları ($32 \\t imes)", "Düz metin (32×32×3, ≠)", "Sonuç raporunda düzeltilecek"],
    ["TÜBİTAK nihai metin", "AS2/hipotez: DWM toparlanmayı hızlandırır", "H9: hızlandırmıyor (≤0.4 parça)", "Olumsuz bulgu olarak yazılacak"],
    ["Hafta 8 v1 Excel / sunum", "'Ortalamada en yüksek F1 bizim'", "alibi MMD ile eşdeğer (≈0.70)", "v2'de düzeltildi (H8)"],
    ["Hafta 8 (3 tohum)", "Yeni sınıf F1 0.40", "30 tohumda 0.54", "H9'da güncellendi"],
    ["Hafta 9 deney envanteri dosyası", "Envanter betiği hep Hafta 9 klasörüne yazıyordu; dosya H10–H11 satırlarını da içeriyor (ilk 31 satır H9 ile aynı)", "Hafta seçimi eklendi (ENVANTER_HAFTA)", "Düzeltildi (H11)"],
    ["Hafta 6 görüşme notu (hocaya_soylenecek...)", "%84.25 ortalama doğruluk", "Logdan ≈ %83.6 (10 tam koşu)", "Düzeltilmedi — geçmiş belge"],
    ["Hafta 8 proje önerisi güncellemesi", "Kaynaksız lead-time sayısı", "Test C: 9.2–9.9 parça", "Düzeltilmedi — tarama ile bulundu (H11)"],
    ["Hafta 9 güncel proje önerisi (2 kopya)", "L = 500, 2000, 5000; bozuk LaTeX kaçışları", "500, 1000, 5000; düz metin", "Düzeltilmedi — tarama ile bulundu (H11)"],
], columns=["Belge", "Hatalı / eski ifade", "Doğrusu", "Durum"])

ACIK = pd.DataFrame([
    ["T1–T2 Test C 30 tohum + Şekil 2", "Claude (gece koşusu)", "4 Ara", "Bildiri kırmızı notu"],
    ["T3 ELEC2 etki büyüklüğü eşiği", "Claude", "3 Ara", "TÜBİTAK AS3"],
    ["T6 Ham piksel ablasyonu 30 tohum", "Öğrenci (sunucu erişimi)", "6 Ara", "~1.2 GB bellek"],
    ["T7 PUDD etiket gecikmeli", "Claude", "6 Ara", "—"],
    ["Bildiriyi Overleaf'te derle, 4 sayfa kontrolü", "Öğrenci", "5 Ara", "LaTeX yerelde yok"],
    ["Anonim depo bağlantısı (SİU)", "Öğrenci + Claude", "Ocak", "Çift kör"],
    ["TYBS'de TÜBİTAK durumu", "Öğrenci", "Hemen", "—"],
    ["Hafta 6, 7, 10 videoları", "Öğrenci", "En kısa sürede", "kayitlar/ boş"],
    ["SİU kulvarı (4 mü 2 mi)", "Danışman", "9 Ara toplantısı", "—"],
], columns=["İş", "Sorumlu", "Hedef tarih", "Not"])


def referanslar():
    k = os.path.join(PROJE, "arastirma-problemleri", "02_Referans_Makaleler")
    s = []
    for f in sorted(os.listdir(k)):
        if f.lower().endswith(".pdf"):
            m = re.match(r"(.+?)_(\d{4})_(.+)\.pdf", f)
            if m:
                s.append({"Yazar": m.group(1).replace("_", " "), "Yıl": int(m.group(2)),
                          "Konu (dosya adından)": m.group(3).replace("_", " "), "Dosya": f})
    return pd.DataFrame(s)


def main():
    env = os.path.join(H11, "Hafta11_Deney_Envanteri.xlsx")
    rep = os.path.join(H11, "Hafta11_GitHub_Repo_Durum_Analizi.xlsx")
    b = belgeler()
    sayfalar = {
        "Haftalar": HAFTALAR, "Belgeler": b, "Sonuclar": sonuclar(),
        "Deneyler": pd.read_excel(env, sheet_name="Envanter"),
        "Deneme_Gecmisi": pd.read_excel(env, sheet_name="Deneme_Gecmisi"),
        "Depolar": pd.read_excel(rep, sheet_name="Repo_Durumu"),
        "Akademik_Takvim": TAKVIM, "Duzeltmeler": DUZELTMELER, "Acik_Isler": ACIK, "Referanslar": referanslar(),
    }
    oku = pd.DataFrame({"Sayfa": ["Haftalar", "Belgeler", "Sonuclar", "Deneyler", "Deneme_Gecmisi", "Depolar",
                                  "Akademik_Takvim", "Duzeltmeler", "Acik_Isler", "Referanslar"],
                        "İçerik": ["Hafta hafta odak, çıktı ve teslim",
                                   f"Projedeki {len(b)} rapor/doküman; bilinen hatalı ifade içerenler '⚠️' ile işaretli",
                                   "Ana sayısal sonuçlar (sonuç dosyalarından; kaynak sütununda dosya)",
                                   "34 deneyin durumu, tıkanma noktası, çözüm, sonuç",
                                   "Adım adım deneme geçmişi (29 Eki – 2 Ara)",
                                   "15 açık kaynak deponun durum analizi",
                                   "TÜBİTAK, ders ve SİU tarihleri", "Belgelerde bulunan ve düzeltilen/düzeltilecek ifadeler",
                                   "Açık işler, sorumlu ve hedef tarih", "Referans makaleler"],
                        "Satır": [len(v) for v in sayfalar.values()]})
    with pd.ExcelWriter(CIKTI, engine="openpyxl") as w:
        pd.DataFrame({"BLM403 — Tüm raporların bilgi tablosu (Hafta 1–11) · Çağatay ALTINTOPAÇ (230201072) · "
                      f"{dt.date.today():%d.%m.%Y} · Üreten: kod/scripts/tum_raporlar_excel.py": []}).to_excel(
            w, sheet_name="Oku_Beni", index=False)
        oku.to_excel(w, sheet_name="Oku_Beni", index=False, startrow=2)
        for ad, df in sayfalar.items():
            df.to_excel(w, sheet_name=ad, index=False)
    bicimle()
    print("yazıldı:", CIKTI)
    print(oku.to_string(index=False))
    print("Doğrulama notu taşıyan belgeler:")
    print(b[b["Doğrulama notu"] != ""][["Yol", "Doğrulama notu"]].to_string(index=False))


def bicimle():
    from openpyxl import load_workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    wb = load_workbook(CIKTI)
    for ws in wb.worksheets:
        bas = 3 if ws.title == "Oku_Beni" else 1
        for c in ws[bas]:
            c.font = Font(name="Arial", bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="14213D")
            c.alignment = Alignment(wrap_text=True, vertical="center")
        for row in ws.iter_rows(min_row=bas + 1):
            for c in row:
                c.font = Font(name="Arial", size=9)
                c.alignment = Alignment(wrap_text=True, vertical="top")
                if isinstance(c.value, str) and c.value.startswith("⚠️"):
                    c.fill = PatternFill("solid", fgColor="FFF4E0")
        for col in ws.columns:
            uz = max(len(str(c.value or "")) for c in col)
            ws.column_dimensions[col[0].column_letter].width = min(max(10, uz * 0.9), 60)
        ws.freeze_panes = ws.cell(row=bas + 1, column=1)
        if ws.title != "Oku_Beni":
            ws.auto_filter.ref = ws.dimensions
    wb["Oku_Beni"]["A1"].font = Font(name="Arial", bold=True, size=12, color="14213D")
    wb.save(CIKTI)


if __name__ == "__main__":
    main()
