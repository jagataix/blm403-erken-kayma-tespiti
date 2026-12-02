"""
GitHub depoları durum analizi (Hafta 1–10) → Excel
=================================================
Projede klonlanan / kurulan her açık kaynak deponun: adresi, kullanılan commit, projedeki rolü, hangi testte kullanıldığı,
ortamı, kurulum ve çalıştırma durumu, TAKILDIĞI NOKTA, uygulanan çözüm, repo kodunda değişiklik olup olmadığı ve sonuç.
Commit ve yerel değişiklik bilgisi `git` ile depoların kendisinden okunur (repolar/ ve PUDD/).

Çalıştırma (kod/ içinde):  .venv\\Scripts\\python.exe scripts\\repo_durum_excel.py
Çıktı: haftalik-gorusmeler/Hafta-11/dokumanlar/Hafta11_GitHub_Repo_Durum_Analizi.xlsx
"""

import os
import subprocess

import pandas as pd

KOD = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PROJE = os.path.dirname(KOD)
CIKTI = os.path.join(PROJE, "haftalik-gorusmeler", "Hafta-11", "dokumanlar", "Hafta11_GitHub_Repo_Durum_Analizi.xlsx")


def git(klasor, *arg):
    try:
        return subprocess.run(["git", "-C", klasor, *arg], capture_output=True, text=True, encoding="utf-8",
                              timeout=20).stdout.strip()
    except Exception:
        return ""


def repo_bilgi(klasor):
    yol = os.path.join(PROJE, klasor)
    if not os.path.isdir(os.path.join(yol, ".git")):
        return "—", "—", "—"
    c = git(yol, "log", "-1", "--format=%h (%ad)", "--date=short")
    degisen = [s.split(maxsplit=1)[1] for s in git(yol, "status", "--short").splitlines()
               if s.strip() and not s.strip().endswith("__pycache__/")]
    return git(yol, "remote", "get-url", "origin"), c, ("Hayır" if not degisen else "Evet: " + ", ".join(degisen))


D, K, X = "✅ Çalıştı", "⚠️ Kısmen / uyarlamayla", "❌ Çalışmadı"
# (klasör veya None, ad, kaynak makale, tür, rol, test, ortam, kurulum, durum, takıldığı nokta, çözüm, sonuç, hafta)
DEPOLAR = [
    ("PUDD", "RocStone/PUDD", "Lu ve ark. (2025), PUDD — tahmin belirsizliği tabanlı kayma tespiti",
     "Makale kodu", "Etiketli taban çizgisi; CIFAR-10-CD akışının kaynağı", "H6 baseline (sine), H10 G4 (CIFAR-10)",
     "Ana .venv (Py 3.12, torch cu124)", "⚠️ skmultiflow ve lightgbm kurulamadı", K,
     "(1) scikit-multiflow Python 3.12'de kurulamıyor → Hoeffding seçeneği çalışmıyor. (2) H6 logu 80. parçada kesik, "
     "başlıktaki %84.25 loga uymuyor. (3) CIFAR ön işlemesi 50.000 görseli tek float32 x.pth'de tutuyor (~600 MB+) → "
     "yerel RAM yetmedi. (4) Üreteç parça içini sınıfa göre sıralı bırakıyor (shuffle yorum satırı)",
     "(1) classifiers.py'de iki import yorum satırı (H6). (2) Logdan hesaplanan ≈%83.6 kullanıldı. (3) run_pudd_light.py: "
     "uint8 + parça istendiğinde normalize, main.py bellekte 3 satır değiştirilerek (repo değişmedi). (4) Sıra "
     "karıştırılmış varyant ayrıca raporlandı",
     "CIFAR-10 (anında etiket): recall 0.74, F1 0.68, FAR 0.14, doğruluk 0.78; sine/GNB ≈ 0.836", "H4–H10"),
    ("repolar/OWDSG", "JKomorniczak/OWDSG", "Komorniczak ve ark. — açık dünya akış üreteci", "Akış üreteci",
     "Başka bir grubun kayma üreteci (ani, yumuşak, yeni sınıf)", "Test A", "Ana .venv", "✅ Sorunsuz", D,
     "Ani kaymada bir sınıfın görselleri tükenince yerine koyarak örnekleme (üretecin kendi davranışı)",
     "Belgelendi; değiştirilmedi", "ani F1 1.00, yumuşak 1.00 (perm), yeni sınıf 0.40 (3 tohum) / 0.54 (30 tohum)", "H4, H7"),
    ("repolar/experiments-drift_evaluation", "vcerqueira/experiments-drift_evaluation",
     "Cerqueira ve ark. (2026) — kayma dedektörü değerlendirme protokolü", "Makale kodu",
     "Ölçüm protokolü (EvaluateDriftDetector) + ABCD rakibi", "Tüm testler (ölçüm), Test B (ABCD)",
     "Ana .venv + capymoa (Java)", "✅ Sorunsuz", D,
     "ABCD 512 boyutta çok yavaş", "ABCD ve bizim test PCA-32 girdiyle (aynı girdi)",
     "ABCD prior F1 0, ani 0.82; ~30× yavaş", "H7"),
    ("repolar/comparation-partially-delay-drift", "BrennoMello/comparation-partially-delay-drift",
     "Mello ve ark. — kısmi/gecikmeli etiketli kayma karşılaştırması (MOA)", "Makale kodu (Java MOA)",
     "7 etiketli dedektör, etiket gecikmesi L", "Test C (lead time)", "Java + MOA (repo içi)", "✅ Sorunsuz", D,
     "512 boyutlu ARFF çok büyük; alarm zamanı 500 örnekte bir okunuyor", "PCA-32 ARFF; çözünürlük 1 parça olarak belgelendi",
     "L=5000: MMD-perm. etiketlilerden 3.3–11.7 parça önce (ADWIN/DDM/HDDM_A/RDDM: 9.2–9.9)", "H7"),
    ("repolar/AL_delay", "Castel44/AL_delay", "Castellani ve ark. (2022) — gecikmeli aktif öğrenme (PRopagate)",
     "Makale kodu", "Gecikmeli etiketli aktif öğrenme rakibi", "Test D", "Ana .venv", "❌", X,
     "Repodaki 34 modülün 33'ü yayımlanmamış (README: 'TODO: add polished code'); scikit-multiflow Python 3.12'de yok",
     "Kapsam dışı bırakıldı; yöntem makaleden yeniden yazılmadan karşılaştırılamaz", "—", "H4, H7"),
    ("repolar/alibi-detect", "SeldonIO/alibi-detect", "Van Looveren ve ark. — alibi-detect kütüphanesi",
     "Kütüphane", "Referans MMD / LSDD / KS + çevrimiçi MMD", "Test E, Test I", "Ayrı venv blm403_ek (numpy 1.26.4) + sunucu",
     "⚠️ numpy<2 gerekiyor", K,
     "(1) numpy<2 isteği ana ortamla çakıştı. (2) river sürüm farkı ADWIN alarmlarını değiştirdi. (3) MMDDriftOnline: "
     "ERT=10000'de kuantil hatası, her alarmda ~1 dk kurulum. (4) LSDDDriftOnline torch 2.15'te lu_solve hatası. (5) 8 Kasım "
     "tam koşu bellek yetersizliğinden durduruldu",
     "(1) ayrı venv. (2) bizim dedektörler ana venv'de, önbellekten. (3) ERT=5000, 6000 önyükleme; çevrimiçi koşu sunucuda. "
     "(4) hariç tutuldu. (5) çevrimiçisiz yerel + çevrimiçili sunucu koşusu",
     "Toplu MMD 5 akış ort. F1 ≈0.70 (bizimle eşdeğer); MMDDriftOnline prior F1 0.69, FAR 0.06, 402 s", "H8–H9"),
    ("repolar/frouros", "IFCA/frouros", "Céspedes Sisniega ve ark. — frouros kütüphanesi", "Kütüphane",
     "Boyut başına istatistiksel testler (KS, CVM, Kuiper, MWU, Welch)", "Test F", "blm403_ek", "✅ Sorunsuz", K,
     "frouros MMD varsayılan σ=1 ile 512 boyutta anlamsız ve ~21 s/test; AndersonDarling p'yi 0.001'de kırpıyor (α/32 sağlanamaz)",
     "İkisi hariç tutuldu; diğerleri PCA-32 + Bonferroni", "KS ort. F1 0.65; yumuşakta MDT 12.8 parça (bizim 6.9)", "H8"),
    ("repolar/menelaus", "mitre/menelaus", "MITRE — menelaus kütüphanesi", "Kütüphane",
     "Yoğunluk/histogram tabanlı (kdq-ağacı, PCA-CD, HDDDM)", "Test G", "blm403_ek", "✅ Sorunsuz", K,
     "PCA-CD PCA-32 girdiyle akış başına ~7 dk; kdq-ağacı yüksek boyutta bölüt bulamıyor",
     "kdq ve PCA-CD için PCA-8", "HDDDM ort. F1 0.41, FAR 0.07–0.13; kdq/PCA-CD ≈ 0 alarm", "H8"),
    ("repolar/d3-discriminative-drift-detector-concept-drift", "ogozuacik/d3-discriminative-drift-detector-concept-drift",
     "Gözüaçık ve ark. (CIKM 2019) — D3", "Makale kodu", "Ayırt edici sınıflandırıcı tabanlı etiketsiz dedektör",
     "Test H", "blm403_ek", "⚠️ skmultiflow gerekiyor", K,
     "D3.py içe aktarılınca deneyi başlatıyor ve scikit-multiflow istiyor; eşik global `auc` değişkeninden okunuyor",
     "Yalnızca D3 sınıfı ve drift_detector AST ile okundu (kod değiştirilmedi); global auc tanımlandı",
     "w=100: recall 1 ama ~185 alarm; w=500: yalnız ani kayma", "H8"),
    ("repolar/failing-loudly", "steverab/failing-loudly", "Rabanser ve ark. (NeurIPS 2019) — Failing Loudly",
     "Makale kodu", "Görüntü kayması protokolü (gürültü, dönüşüm, sınıf çıkarma)", "Test I",
     "Ana .venv (gömme) + blm403_ek (test)", "⚠️ TF1/Keras kurulamıyor", K,
     "(1) Keras ImageDataGenerator (TF1) kurulamıyor. (2) İlk tasarımda sabit bölme kayma yokken %9–20 alarm üretti. "
     "(3) Yerel tam koşu kullanıcı isteğiyle 20/23'te durdu, CSV yalnız sonda yazılıyordu",
     "(1) Aynı parametrelerle scipy afin dönüşüm. (2) her koşuda yeni bölme. (3) logdan birleştirme + sunucuda temiz koşu",
     "n=1000: gürültü 0.81, dönüşüm 0.83, sınıf çıkarma 0.42; ham piksele göre 1.9–6.7 kat güçlü", "H8–H9"),
    ("repolar/CIFAR-10.1", "modestyachts/CIFAR-10.1", "Recht ve ark. (2019) — CIFAR-10.1", "Veri seti",
     "Doğal kayma (yeni toplanmış görseller)", "Test I", "—", "✅ Sorunsuz", D, "—", "—",
     "Bizim MMD n=500'de %100 tespit; KS 0.80, LSDD 0.85", "H8"),
    (None, "online-ml/river (pip 0.26.1)", "River kütüphanesi", "Kütüphane (pip)",
     "ADWIN, DDM vb.; bölge-ADWIN'in çekirdeği; ELEC2 indirme", "H6 test takımı, bizim dedektör, demo, H9–H10",
     "Ana .venv (0.26.1); blm403_ek (0.21.2)", "✅", K,
     "river 0.26.1 kurulumu numpy'yi 2.2.6'ya çekip alibi'yi bozdu; 0.21 ile 0.26 ADWIN alarmları farklı; H6 logunda DDM'in "
     "kayma öncesi yanlış alarmı başarı sayılmıştı",
     "Ana venv 0.26.1 sabit (bizim sonuçlar buradan); ek venv'de 0.21.2; log H7'de düzeltildi",
     "DDM 4 FP, KSWIN 2 FP, ADWIN 0 FP (sentetik)", "H6–H10"),
    (None, "adaptive-machine-learning/CapyMOA (pip)", "CapyMOA", "Kütüphane (pip, Java)", "ABCD'yi çalıştırmak için",
     "Test B", "Ana .venv + Java", "✅", D, "—", "—", "Test B için yeterli", "H7"),
    (None, "ELEC2 (river.datasets.Elec2)", "Harries (1999)", "Veri seti", "Görsel olmayan gerçek veri", "H10 G3",
     "Ana .venv", "✅ İndirildi", K,
     "Yer gerçeği yok; anlamlılık testi her parçada alarm veriyor; bilinen olay (örnek 17.424) ardışık MMD²'de 12/89",
     "Etki büyüklüğü analizi eklendi; bildiride sınır olarak", "Etki büyüklüğü eşiği gerekli (H11)", "H10"),
    ("kod", "jagataix/blm403-erken-kayma-tespiti", "Bu proje", "Bizim depo", "Yöntem, demo, tüm testler",
     "Tümü", "Ana .venv", "✅", D, "Depo adında kullanıcı adı var → SİU çift körde verilemez",
     "Gönderimde anonim kopya (anonymous.4open.science)", "15/15 birim test; 4 commit (H8–H10)", "H8–H10"),
]


def main():
    satir = []
    for i, (kl, ad, kaynak, tur, rol, test, ortam, kurulum, durum, takildi, cozum, sonuc, hafta) in enumerate(DEPOLAR, 1):
        url, commit, degisti = repo_bilgi(kl) if kl else ("pip / indirme", "—", "—")
        if kl == "kod":
            degisti = "— (bizim depo)"
        satir.append({"No": i, "Depo": ad, "Adres": url, "Kullanılan commit": commit, "Kaynak / makale": kaynak,
                      "Tür": tur, "Projedeki rolü": rol, "Kullanıldığı test": test, "Ortam": ortam,
                      "Kurulum": kurulum, "Çalıştırma durumu": durum, "Takıldığı nokta": takildi,
                      "Uygulanan çözüm": cozum, "Repo kodu değişti mi": degisti, "Sonuç": sonuc, "Hafta": hafta})
    df = pd.DataFrame(satir)
    ozet = df["Çalıştırma durumu"].value_counts().rename_axis("Durum").reset_index(name="Depo sayısı")
    takilma = pd.DataFrame([
        ["Python 3.12 uyumsuzluğu (scikit-multiflow, TF1/Keras)", "PUDD (Hoeffding), AL_delay, D3, failing-loudly",
         "AST ile seçici okuma; scipy eşdeğeri; ilgili seçenek dışarıda"],
        ["Bağımlılık çakışması (numpy<2, river sürümü)", "alibi-detect, river", "Ayrı sanal ortam + önbellek"],
        ["Bellek (yerel 16 GB, boş 0.5–3 GB)", "alibi çevrimiçi, PUDD CIFAR, Test I tam koşu", "Sunucu; uint8; artımlı kayıt"],
        ["Yüksek boyutta yavaşlık / anlamsız varsayılanlar", "ABCD, PCA-CD, frouros MMD, kdq-ağacı", "PCA-32/8; hariç tutma"],
        ["Repo eksik / yayımlanmamış kod", "AL_delay", "Kapsam dışı"],
        ["Deney tasarımı hatası (bizim)", "Test I sabit bölme", "Her koşuda yeni bölme"],
        ["Üreteç artefaktı", "PUDD (parça içi sıralı)", "Karıştırılmış varyant"],
        ["Yer gerçeği olmayan gerçek veri", "ELEC2", "Etki büyüklüğü analizi"],
    ], columns=["Takılma türü", "Etkilenen depolar", "Genel çözüm"])
    os.makedirs(os.path.dirname(CIKTI), exist_ok=True)
    with pd.ExcelWriter(CIKTI, engine="openpyxl") as w:
        pd.DataFrame({"Bilgi": [
            "BLM403 — Projede kullanılan GitHub depolarının durum analizi (Hafta 1–10). Hazırlanma: 2 Aralık 2026.",
            "Repo_Durumu: her depo bir satır — adres, commit (git'ten okunur), rol, test, ortam, durum, takıldığı nokta, çözüm, sonuç.",
            "Takilma_Turleri: takılmaların sınıflandırılması ve genel çözümler.",
            "Ozet: duruma göre depo sayısı (grafikli).",
            "Durum: ✅ sorunsuz çalıştı · ⚠️ uyarlamayla / kısmen çalıştı · ❌ çalıştırılamadı",
            "Ayrıntılı deney geçmişi: Hafta-10/dokumanlar/Hafta10_Deney_Envanteri.xlsx",
            "Üreten betik: kod/scripts/repo_durum_excel.py"]}).to_excel(w, sheet_name="Oku_Beni", index=False)
        df.to_excel(w, sheet_name="Repo_Durumu", index=False)
        takilma.to_excel(w, sheet_name="Takilma_Turleri", index=False)
        ozet.to_excel(w, sheet_name="Ozet", index=False)
    bicimle(len(ozet))
    print("yazıldı:", CIKTI)
    print(ozet.to_string(index=False))


def bicimle(n_ozet):
    from openpyxl import load_workbook
    from openpyxl.chart import BarChart, Reference
    from openpyxl.styles import Alignment, Font, PatternFill
    wb = load_workbook(CIKTI)
    renk = {"✅": "E6F4EA", "⚠️": "FFF4E0", "❌": "FDE8E8"}
    gen = {"Repo_Durumu": [5, 30, 38, 18, 34, 14, 30, 22, 24, 18, 20, 55, 50, 18, 40, 9]}
    for ws in wb.worksheets:
        for c in ws[1]:
            c.font = Font(name="Arial", bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="14213D")
            c.alignment = Alignment(wrap_text=True, vertical="center")
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.font = Font(name="Arial", size=9)
                c.alignment = Alignment(wrap_text=True, vertical="top")
        for j, col in enumerate(ws.columns):
            g = gen.get(ws.title, [])
            ws.column_dimensions[col[0].column_letter].width = g[j] if j < len(g) else min(
                max(12, max(len(str(c.value or "")) for c in col) * 0.9), 70)
        ws.freeze_panes = "C2" if ws.title == "Repo_Durumu" else "A2"
        if ws.title == "Repo_Durumu":
            for row in ws.iter_rows(min_row=2):
                d = str(row[10].value or "")
                for k, v in renk.items():
                    if d.startswith(k):
                        row[10].fill = PatternFill("solid", fgColor=v)
            ws.auto_filter.ref = ws.dimensions
    oz = wb["Ozet"]
    ch = BarChart()
    ch.title, ch.y_axis.title = "Çalıştırma durumuna göre depo sayısı", "Depo"
    ch.add_data(Reference(oz, min_col=2, min_row=1, max_row=1 + n_ozet), titles_from_data=True)
    ch.set_categories(Reference(oz, min_col=1, min_row=2, max_row=1 + n_ozet))
    ch.legend = None
    oz.add_chart(ch, "D2")
    wb.save(CIKTI)


if __name__ == "__main__":
    main()
