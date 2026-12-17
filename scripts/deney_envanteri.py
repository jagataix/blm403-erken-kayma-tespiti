"""
Deney envanteri — Hafta 6'dan Hafta 9'a kadar her deneyin durumu, tıkanma noktası ve sonucu
========================================================================================
Çıktılar (Hafta 9 klasörüne):
  Hafta09_Deney_Envanteri.xlsx  : Envanter (ana tablo), Deneme_Gecmisi (adım adım), sonuç sayfaları
  Hafta09_Deney_Durum_Tablosu.md: aynı içeriğin okunabilir sürümü
Sayılar sonuç dosyalarından okunur; dosya yoksa ilgili satır "çıktı yok" olarak yazılır.
Çalıştırma (kod/ içinde):  .venv\\Scripts\\python.exe scripts\\deney_envanteri.py
"""

import os

import numpy as np
import pandas as pd

KOD = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PROJE = os.path.dirname(KOD)
R = os.path.join(KOD, "results")
W9 = os.path.join(R, "week09")
SUNUCU = os.path.join(PROJE, "haftalik-gorusmeler", "Hafta-09", "dokumanlar", "alibi_detect_kume_sonuclari")
HAFTA = os.environ.get("ENVANTER_HAFTA", "11")   # çıktı haftası; ör. ENVANTER_HAFTA=12
HEDEF = os.path.join(PROJE, "haftalik-gorusmeler", f"Hafta-{HAFTA}", "dokumanlar")


def oku(yol, **kw):
    return pd.read_csv(yol, **kw) if os.path.exists(yol) else None


def f(x, n=2):
    return "—" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.{n}f}"


# --------------------------------------------------------------------------------------------- #
# Dinamik sonuç özetleri
# --------------------------------------------------------------------------------------------- #
def mc_ozet():
    d = oku(os.path.join(W9, "tekrar_kosular.csv"))
    if d is None:
        return None, "çıktı yok"
    mc = d[(d.K == 10) & (d.gamma_scale == 1.0)]
    t = mc.groupby(["akis", "dedektor"]).agg(tohum=("tohum", "nunique"), recall=("episode_recall", "mean"),
                                             f1=("f1", "mean"), f1_std=("f1", "std"), mdt=("mdt_parca", "mean"),
                                             far=("far", "mean"), alarm=("toplam_alarm", "mean")).round(3)
    p = t.xs("MMD-permutasyon", level=1)
    kisa = (f"perm F1 ({int(p.tohum.min())} tohum): prior {f(p.loc['prior','f1'])}, concept {f(p.loc['concept','f1'])}, "
            f"ani {f(p.loc['owdsg_ani','f1'])}, yumuşak {f(p.loc['owdsg_yumusak','f1'])}, "
            f"yeni sınıf {f(p.loc['owdsg_yeni_sinif','f1'])}" if len(p) == 5 else "kısmi")
    return t.reset_index(), kisa


def k_ozet():
    d = oku(os.path.join(W9, "tekrar_kosular.csv"))
    if d is None:
        return None, "çıktı yok"
    k = d[(d.dedektor == "MMD-ADWIN-bolge") & (d.gamma_scale == 1.0) & (d.tohum < 10)]
    t = k.groupby(["akis", "K"]).agg(tohum=("tohum", "nunique"), f1=("f1", "mean"), mdt=("mdt_parca", "mean"),
                                    far=("far", "mean"), alarm=("toplam_alarm", "mean")).round(3).reset_index()
    pr = t[t.akis == "prior"].set_index("K").f1
    kisa = "prior F1: " + ", ".join(f"K={K} {f(v)}" for K, v in pr.items())
    return t, kisa


def bant_ozet():
    d = oku(os.path.join(W9, "tekrar_kosular.csv"))
    if d is None:
        return None, "çıktı yok"
    b = d[(d.dedektor == "MMD-permutasyon") & (d.K == 10) & (d.tohum < 10)]
    t = b.groupby(["akis", "gamma_scale"]).agg(tohum=("tohum", "nunique"), f1=("f1", "mean"),
                                               mdt=("mdt_parca", "mean"), far=("far", "mean"),
                                               alarm=("toplam_alarm", "mean")).round(3).reset_index()
    ys = t[t.akis == "owdsg_yeni_sinif"].set_index("gamma_scale").f1
    kisa = "yeni sınıf F1: " + ", ".join(f"γ×{g:g} {f(v)}" for g, v in ys.items())
    return t, kisa


def hibrit_ozet():
    d = oku(os.path.join(W9, "hibrit_kosular.csv"))
    if d is None:
        return None, "çıktı yok"
    t = d.groupby(["senaryo", "L", "strateji"]).agg(
        tohum=("tohum", "nunique"), ort_dogruluk=("ort_dogruluk", "mean"),
        kayma_sonrasi=("kayma_sonrasi_dog", "mean"), toparlanma=("toparlanma_parca", "mean"),
        uyarlama=("uyarlama_sayisi", "mean")).round(3).reset_index()
    a = t[(t.senaryo == "prior") & (t.L == 5000)].set_index("strateji")
    kisa = ("prior L=5000 kayma sonrası doğruluk: " +
            ", ".join(f"{s.split()[0]} {f(v, 3)}" for s, v in a.kayma_sonrasi.items())) if len(a) else "kısmi"
    return t, kisa


def fpr_ozet():
    d = oku(os.path.join(W9, "fpr_guc_kosular.csv"))
    if d is None:
        return None, "çıktı yok"
    t = d.groupby(["kayma", "gamma_scale", "n"]).agg(tekrar=("tespit", "size"), oran=("tespit", "mean")).round(3)
    t = t.reset_index()
    r = t[(t.kayma == "rand")]
    kisa = "rand yanlış alarm ort. (tüm n): " + ", ".join(
        f"γ×{g:g} {f(r[r.gamma_scale == g].oran.mean(), 3)}" for g in sorted(r.gamma_scale.unique()))
    return t, kisa


# --------------------------------------------------------------------------------------------- #
# Envanter (elle derlenmiş geçmiş + dinamik sonuçlar)
# --------------------------------------------------------------------------------------------- #
def envanter(dyn):
    D = "✅ Çalıştı"
    K = "⚠️ Kısmen"
    X = "❌ Çalışmadı"
    P = "⏳ Planlandı / ertelendi"
    s = [
        # no, hafta, deney, amaç, kod, ortam, tekrar, durum, tıkanma, çözüm, sonuç, çıktı
        ["1", "H6", "Akış üreteci testi (CIFAR-10-CD)", "100 parça × 500 görselin ve kaymaların doğru üretildiği",
         "src/stream_generator.py", "Yerel .venv", "1", D, "—", "—",
         "Kaymalar 20/40/60/80. parçalarda; sınıf tükenince yerine koyarak örnekleme",
         "Hafta-06/dokumanlar/ciktilar/stream_generator_test.txt"],
        ["2", "H6", "River dedektör takımı (ADWIN, DDM, KSWIN)", "Klasik dedektörlerin sentetik akışta davranışı",
         "scripts/test_river_suite.py", "Yerel .venv (river 0.26.1)", "1", D,
         "İlk logda DDM'in kayma öncesi yanlış alarmı 'Δt = −402' diye başarı sayılmıştı",
         "H7'de düzeltildi: kayma öncesi alarm = yanlış alarm",
         "DDM 4 FP, Δt +22; KSWIN 2 FP, Δt +15; ADWIN 0 FP, Δt +23", "results/river_test_log.txt"],
        ["3", "H6", "PUDD taban çizgisi (sine, GNB)", "Repo çalışıyor mu, referans doğruluk", "PUDD/main.py",
         "Yerel .venv", "11 koşu", K,
         "Son koşu 80. parçada kesik; başlıktaki %84.25 loga uymuyor; result.csv boş; Hoeffding seçeneği "
         "skmultiflow kurulamadığı için çalışmıyor",
         "Logdan hesaplanan değer kullanıldı (≈ %83.6, 10 tam koşu)", "Ort. doğruluk ≈ 0.836",
         "results/baseline_log.txt"],
        ["4", "H6", "Keşifsel veri analizi (EDA)", "Sınıf dağılımı, P(X) davranışı", "notebooks/01_cifar10_cd_eda.ipynb",
         "Yerel", "—", D, "—", "—", "prior'da P(X) kayıyor, concept'te kaymıyor (iki senaryolu tasarımın temeli)",
         "Hafta-06/dokumanlar/ciktilar/cifar10_cd_eda_output"],
        ["5", "H7", "Ana deney: ResNet-18 + MMD (permütasyon, ADWIN)", "Etiketsiz erken tespit",
         "scripts/run_week07_drift_experiment.py --seeds 3", "Yerel .venv + GPU", "3 tohum", D,
         "ADWIN-benzerlik sinyali 512-d'de çok küçük fark üretti (1/12); konformal p-değeri denemesi 5/12",
         "K-Means bölge oranı + bölge başına ADWIN(δ/K) (bölge-ADWIN)",
         "prior 12/12, gecikme 0.5 (perm) / 1.0 (bölge) parça, 0 yanlış alarm; concept 0 alarm (negatif kontrol)",
         "results/week07_*.csv"],
        ["6", "H7", "Ablasyon: ham piksel (3072-d)", "Derin temsilin katkısı", "aynı betik", "Yerel", "3 tohum", D,
         "—", "—", "Tespit 12 → 8 (perm) / 5 (bölge); gecikme 0.5 → 4.8 parça", "results/week07_drift_summary.csv"],
        ["7", "H7", "K duyarlılık ön deneyi", "K-Means bölge sayısının etkisi", "aynı betik --n_clusters",
         "Yerel", "3 tohum, yalnız prior", K, "Sonuç dosyaya kaydedilmedi, yalnızca rapora yazıldı",
         "H9'da 10 tohum × 5 akışla yeniden koşuldu (satır 25)", "K = 5, 10, 20, 32 hepsinde 12/12, 0 FP",
         "Hafta_07_Yol_Haritasi.md §3"],
        ["8", "H7", "Test A — OWDSG akışları", "Başka bir üreteçte genelleme", "dis_testler/test_A_owdsg.py",
         "Yerel .venv", "3 tohum", D, "—", "—", "ani F1 1.00, yumuşak 1.00 (perm), yeni sınıf 0.40",
         "results/dis_testler/A_*"],
        ["9", "H7", "Test B — ABCD (Cerqueira ve ark.)", "Etiketsiz rakip", "test_B_cerqueira_abcd.py",
         "Yerel .venv + Java (capymoa)", "3 tohum", D, "512-d ABCD için çok yavaş", "PCA-32 girdi; bizim test de PCA-32'de",
         "ABCD prior F1 0, ani 0.82; ~30× yavaş", "results/dis_testler/B_*"],
        ["10", "H7", "Test C — MOA gecikmeli etiketli dedektörler", "Etiket gecikmesi altında öne geçme",
         "test_C_moa_gecikmeli.py", "Yerel + Java (MOA)", "3 tohum × L ∈ {1, 500, 1000, 5000}", D,
         "MOA'ya 512-d ARFF çok büyük", "PCA-32 ARFF; alarm çözünürlüğü 1 parça",
         "L = 5000'de etiketlilerden 8.6–11.7 parça önce; concept'te yalnız etiketliler yakalıyor",
         "results/dis_testler/C_*"],
        ["11", "H7", "Test D — AL_delay (PRopagate)", "Gecikmeli aktif öğrenme yöntemi", "test_D_al_delay_kontrol.py",
         "Yerel", "—", X, "Repodaki 34 modülün 33'ü yok (yayımlanmamış); scikit-multiflow Python 3.12'de kurulamıyor",
         "Kapsam dışı bırakıldı (yöntemi makaleden yeniden yazmak gerekir)", "—", "results/dis_testler/D_al_delay_kontrol.txt"],
        ["12", "H8", "Test E — alibi-detect toplu (MMD, LSDD, KS)", "Referans kütüphane ile tutarlılık",
         "test_E_alibi_detect.py --no-online", "Ayrı venv blm403_ek (numpy 1.26)", "3 tohum", D,
         "(1) alibi numpy<2 istiyor; (2) river sürümü farkı alarmları değiştiriyor; (3) 8 Kas tam koşu bellek "
         "yetersizliğinden sistem tarafından durduruldu",
         "(1) ayrı venv; (2) bizim dedektörler ana venv'de hesaplanıp önbellekten okunuyor; (3) 10 Kas çevrimiçi "
         "olmadan yeniden koşuldu (8.3 dk)",
         "5 akış ort. F1: alibi MMD 0.72, BİZİM 0.67, LSDD 0.61, KS 0.59", "results/dis_testler/E_*"],
        ["13", "H8", "Test E — alibi MMDDriftOnline (yerel)", "Çevrimiçi rakip", "test_E_alibi_detect.py --online",
         "blm403_ek", "—", X, "ERT=10000 + 1000 önyüklemede kuantil hatası; ERT=5000/6000 önyüklemede her alarmda "
         "~1 dk kurulum; LSDDDriftOnline torch 2.15'te lu_solve hatası; bellek", "Sunucuda koşuldu (satır 14)",
         "—", "—"],
        ["14", "H8→H9", "Test E — çevrimiçi dahil, sunucu (11 Kas)", "Eksik çevrimiçi karşılaştırma",
         "test_E_alibi_detect.py --tohum 3", "Sunucu (i9 + RTX 5000 Ada)", "3 tohum (prior)", D, "—", "—",
         "MMDDriftOnline prior: F1 0.69, FAR 0.06, ~8 alarm, 402 s; BİZİM bölge F1 1.00, FAR 0, 4.9 s",
         "Hafta-09/.../alibi_detect_kume_sonuclari/E_*"],
        ["15", "H8", "Test F — frouros (KS, CVM, Kuiper, MWU, Welch)", "Boyut başına testler",
         "test_F_frouros.py", "blm403_ek", "3 tohum", D,
         "frouros MMD varsayılan σ=1 ile 512-d'de anlamsız ve ~21 s/test; AndersonDarling p'yi 0.001'de kırpıyor",
         "İkisi hariç tutuldu", "KS ort. F1 0.65; yumuşakta MDT KS 12.8, bizim 6.9 parça", "results/dis_testler/F_*"],
        ["16", "H8", "Test G — menelaus (kdq-ağacı, PCA-CD, HDDDM)", "Yoğunluk/histogram tabanlı",
         "test_G_menelaus.py", "blm403_ek", "3 tohum", D, "PCA-CD PCA-32 girdiyle akış başına ~7 dk",
         "kdq ve PCA-CD için PCA-8", "HDDDM ort. F1 0.41, FAR 0.07–0.13; kdq/PCA-CD ≈ 0 alarm",
         "results/dis_testler/G_*"],
        ["17", "H8", "Test H — D3 (Bilkent)", "Ayırt edici dedektör", "test_H_d3.py", "blm403_ek", "3 tohum", D,
         "D3.py içe aktarılınca deneyi başlatıyor ve skmultiflow istiyor", "Yalnızca D3 sınıfı AST ile okundu (kod değiştirilmedi)",
         "w=100: recall 1 ama ~185 alarm; w=500: yalnız ani kayma", "results/dis_testler/H_*"],
        ["18", "H8", "Test I hazırlık — gömmeler", "Failing Loudly kaymaları + CIFAR-10.1", "hazirla_I_gommeler.py",
         "Yerel .venv + GPU", "—", D, "Keras ImageDataGenerator (TF1) kurulamıyor",
         "Aynı parametrelerle scipy afin dönüşüm", "20 varyant, ~2.5 dk", "data/failing_loudly/"],
        ["19", "H8", "Test I — ilk tasarım (sabit 5000/5000 bölme)", "—", "test_I_failing_loudly.py", "blm403_ek",
         "deneme", X, "Kayma yokken %9–20 yanlış alarm (sonlu havuz farkı) — tasarım hatası",
         "Her koşuda yeni rastgele bölme; 200 koşuda FPR 0.06", "—", "—"],
        ["20", "H8", "Test I — yerel tam koşu (10–11 Kas)", "Görüntü kaymalarında güç", "test_I_failing_loudly.py",
         "blm403_ek", "20 tekrar", K, "Kullanıcı isteğiyle 20/23 kaymada durduruldu; sonuçlar yalnızca sonda yazıldığı için CSV yok",
         "20 kayma logdan + kalan 3 kayma ayrı koşu (birlestir_I.py)", "n=1000: gn 0.81, img 0.83, ko 0.42, CIFAR-10.1 1.00",
         "results/dis_testler/I_*"],
        ["21", "H8→H9", "Test I — temiz tam koşu, sunucu (11 Kas)", "Log birleştirmesiz temiz veri",
         "test_I_failing_loudly.py", "Sunucu", "20 tekrar, 23 kayma", D, "—", "—",
         "12.880 koşu, 1202 s; yerel birleşik sonuçla aynı aile ortalamaları", "Hafta-09/.../I_fl_*"],
        ["22", "H8", "Canlı demo (prototip)", "Etiketsiz MMD ile gecikmeli DDM yan yana", "demo/demo_erken_uyari.py",
         "Yerel .venv", "tohum 0", D, "Zaman çizelgesi etiketleri kesik", "Kenar boşluğu düzeltildi",
         "prior: bizim +1–2 parça, DDM (L=5000) +4–13 parça; concept: bizim 0 alarm", "results/demo/"],
        ["23", "H8", "Birim testler", "Çekirdek modüllerin doğruluğu", "pytest tests", "Yerel", "—", D, "—", "—",
         "15/15 geçti (H9'da gamma_scale eklendikten sonra da)", "tests/"],
        ["24", "H9", "MC — Monte Carlo tekrarı (30 tohum)", "3 tohumdaki sonuçların sağlamlığı",
         "scripts/run_week09_deneyler.py", "Yerel .venv", "30 tohum × 5 akış", dyn["mc"][2], dyn["mc"][3], "Her koşu anında diske; kaldığı yerden devam",
         dyn["mc"][1], "results/week09/tekrar_*"],
        ["25", "H9", "K — bölge-ADWIN K duyarlılığı", "K = 5/10/20/32", "aynı betik", "Yerel .venv",
         "10 tohum × 5 akış", dyn["k"][2], dyn["k"][3], "—", dyn["k"][1], "results/week09/tekrar_ozet_K.csv"],
        ["26", "H9", "BANT — MMD bant genişliği (G2)", "Yeni sınıf zayıflığı bant genişliğinden mi?",
         "aynı betik (gamma_scale)", "Yerel .venv", "10 tohum × 5 akış × 5 γ", dyn["bant"][2], dyn["bant"][3],
         "γ×2 = alibi sigma_median ayarı (kodda doğrulandı)", dyn["bant"][1], "results/week09/tekrar_ozet_BANT.csv"],
        ["27", "H9", "Hibrit uyarlama (G1): tampon + DWM", "Gecikmeli etiketle uyarlamada etiketsiz alarmın kazancı",
         "scripts/run_week09_hibrit.py", "Yerel .venv", "10 tohum × 2 senaryo × 3 L × 7 strateji", dyn["hibrit"][2],
         "1. tur (S0–S4): MMD-tampon ve tampon+DWM, basit sürekli öğrenmeden (S1) KÖTÜ çıktı; nedeni DWM uzmanlarının "
         "gelen etiketlerle hiç güncellenmemesi (Kolter–Maloof DWM'sine aykırı)",
         "2. tur (S5, S6): uzmanlar her etiketle güncelleniyor. Sonuç: S5 ≈ S1, S6 = S2; MMD tetiğinin kazancı yalnızca "
         "toparlanmada ~0.3–0.4 parça. Kayma etiket kuralını değiştirdiği için uyarlama etiket gecikmesini aşamıyor; "
         "etiketsiz alarmın katkısı erken UYARI, doğruluk toparlanması değil",
         dyn["hibrit"][1], "results/week09/hibrit_*"],
        ["28", "H9", "Yanlış alarm / güç kalibrasyonu (Test I protokolü)", "rand FPR dalgalanması; γ×2 etkisi",
         "scripts/run_week09_fpr_guc.py", "Yerel .venv", "rand 100, güç 50 tekrar", dyn["fpr"][2], dyn["fpr"][3], "—",
         dyn["fpr"][1], "results/week09/fpr_guc_*"],
        ["29", "H9→H10", "PUDD — CIFAR-10 akışında (hafif koşu)", "Etiketli yöntem, kendi akışında",
         "scripts/run_pudd_light.py --bolum 5", "Yerel .venv + GPU", "5 bölüm (tohum 0–4)", D,
         "H9: ön işleme 50.000 görseli tek float32 x.pth'de tutuyor (~600 MB+), yerel RAM yetmedi. H10 ilk denemede "
         "bölge-ADWIN her parçada alarm verdi: PUDD üreteci parça içini sınıfa göre SIRALI bırakıyor",
         "Görseller uint8 tutulup parça istendiğinde normalize ediliyor; PUDD/main.py bellekte 3 satır değiştirilerek "
         "çalıştırıldı (repo değişmedi); bölge-ADWIN ayrıca parça içi karıştırılmış sırada koşuldu",
         "PUDD (anında etiket): recall 0.74, F1 0.68, FAR 0.14, doğruluk 0.78; BİZİM: 0 alarm (akışta P(X) sabit — "
         "beklenen; No Free Lunch)", "results/week10/pudd_*"],
        ["30", "H9", "Ham piksel ablasyonu, 30 tohum", "Ablasyonun sağlamlığı", "run_week07_drift_experiment.py --seeds 30",
         "Hocanın sunucusu (aidcare)", "30 tohum", D, "50.000 × 3072 piksel matrisi (~1.2 GB) yerel bellekte sığmıyor",
         "Hafta 11'de hocanın sunucusunda S3 olarak koşuldu (satır 37)", "Bkz. satır 37", "results/hoca_sunucu/hoca_30tohum/week07/"],
        ["31", "H9", "Test C (MOA) 30 tohum — Tablo 1 / Şekil 2", "Lead time'ın sağlamlığı", "test_C_moa_gecikmeli.py --tohum 30",
         "Hocanın sunucusu (aidcare)", "30 tohum", D, "Yerelde ~70 dk Java koşusu",
         "Hafta 11'de hocanın sunucusunda S1 olarak koşuldu (satır 35)", "Bkz. satır 35", "results/hoca_sunucu/hoca_30tohum/C_*"],
        ["32", "H10", "ELEC2 gerçek veri (G3)", "Görsel olmayan gerçek akışta genelleme (TÜBİTAK AS3)",
         "scripts/run_elec2_experiment.py --tohum 10", "Yerel .venv", "10 tohum", K,
         "Yer gerçeği yok; anlamlılık testi 89 parçanın 88–89'unda alarm veriyor (ELEC2 her 10 günde değişiyor). "
         "Tek bilinen olay (örnek 17.424'te Victoria verisi başlıyor) ardışık MMD² sıralamasında 89 geçişte 12. sırada",
         "Etki büyüklüğü analizi eklendi; sonuç bildiride 'sınır' olarak yazıldı. Çözüm önerisi: etki büyüklüğü eşiği "
         "veya daha uzun pencere", "Olay 0.15 parçada 'yakalandı' ama ayırt edici değil; DDM 65–159 alarm",
         "results/week10/elec2_*"],
        ["33", "H10", "SİU bildirisi resmi şablona taşındı (G2)", "Çift kör gönderim sürümü",
         "raporlar/siu2027/anonim/siu2027_bildiri_anonim.tex", "—", "—", K,
         "Bilgisayarda LaTeX derleyicisi yok; lead time 3 tohumlu", "Overleaf'te derlenecek; Test C 30 tohum Hafta 11",
         "Tablo 1 (30 tohum), Tablo 2 (Failing Loudly), Şekil (hibrit), PUDD ve ELEC2 bulguları işlendi; kimlik izi yok",
         "raporlar/siu2027/anonim/"],
        ["34", "H11", "T4 — yeni sınıf için K=5 ve γ×4, 30 tohum", "10 tohumdaki küçük iyileşme gerçek mi?",
         "run_week09_deneyler.py --ek_tohum 30 --K_liste 10 5 --bant_liste 1 4; ozet_week11_t4.py", "Yerel .venv",
         "30 tohum × 5 akış (eşleştirilmiş)", D, "—",
         "Karar kuralı önceden yazıldı (yeni sınıf ≥ +0.05, diğer akışlar ≥ −0.02, FAR artmamalı)",
         "İkisi de RET: K=5 yeni sınıf +0.07 [−0.05, +0.20] ama prior −0.06, yumuşak −0.10; γ×4 yeni sınıf +0.05 "
         "[−0.04, +0.13], yumuşak −0.02. Varsayılan değişmedi", "results/week11/t4_ozet.*"],
    ]
    s += hoca_satirlari(D, K)
    s += week11_satirlari(D, K)
    s += week13_satirlari(D)
    return pd.DataFrame(s, columns=["No", "Hafta", "Deney", "Amaç / soru", "Kod / komut", "Ortam", "Tohum / tekrar",
                                    "Durum", "Tıkanma noktası", "Çözüm / yapılan", "Ana sonuç", "Çıktı"])


# --------------------------------------------------------------------------------------------- #
# Hafta 11 — hocanın sunucularında koşulan S1–S6 (results/hoca_sunucu)
# --------------------------------------------------------------------------------------------- #
HOCA = os.path.join(R, "hoca_sunucu")
H30, HONL = os.path.join(HOCA, "hoca_30tohum"), os.path.join(HOCA, "hoca_online")


def _ga(x):
    import numpy as np
    from scipy import stats
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    if len(x) < 2:
        return float("nan"), float("nan"), float("nan"), len(x)
    h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return x.mean(), x.mean() - h, x.mean() + h, len(x)


def hoca_sayfalari():
    """S1–S6 sonuçlarının ayrıntı tabloları (ham koşulardan yeniden hesap). Dosya yoksa {}."""
    if not os.path.isdir(H30):
        return {}
    import json
    out = {}
    # S1 — lead time (parça), prior, MMD-permütasyon; kayma olayı başına %95 GA
    ham = oku(os.path.join(H30, "C_lead_time_ham.csv"))
    rows = []
    for (bz, moa, L), g in ham[ham.senaryo == "prior"].groupby(["bizim", "moa", "gecikme"]):
        m, lo, hi, n = _ga(g.lead_ornek / 500)
        rows.append([bz, moa, L, round(m, 2), round(lo, 2), round(hi, 2), n])
    out["S1_LeadTime"] = pd.DataFrame(rows, columns=["Bizim dedektör", "Etiketli (MOA)", "Etiket gecikmesi L",
                                                    "Öne geçme (parça)", "%95 GA alt", "%95 GA üst",
                                                    "Eşleşen kayma sayısı"])
    # S2 — 5 akış ortalaması F1
    rows = []
    for f, t in [("E_alibi_kosular.csv", "E alibi"), ("F_frouros_kosular.csv", "F frouros"),
                 ("G_menelaus_kosular.csv", "G menelaus"), ("H_d3_kosular.csv", "H D3")]:
        d = oku(os.path.join(H30, f))
        for ded, g in d.groupby("dedektor"):
            if ded.startswith("BİZİM") and not t.startswith("E"):
                continue
            ak = g.groupby("akis").f1.mean()
            rows.append([ded, t, round(ak.mean(), 3), round(g.far.mean(), 3)] + [round(ak.get(a, float("nan")), 2) for a in
                        ["prior", "concept", "owdsg_ani", "owdsg_yumusak", "owdsg_yeni_sinif"]])
    out["S2_Rakipler_30tohum"] = pd.DataFrame(rows, columns=["Dedektör", "Test", "5 akış ort. F1", "Ort. FAR", "prior",
                                                            "concept", "ani", "yumuşak", "yeni sınıf"]
                                              ).sort_values("5 akış ort. F1", ascending=False)
    # S3 — ham piksel ablasyonu
    w = oku(os.path.join(H30, "week07", "week07_drift_runs.csv"))
    out["S3_Ablasyon_30tohum"] = (w.groupby(["scenario", "space", "decision"])
                                  [["detected", "mean_delay_chunks", "false_alarms"]].mean().round(3).reset_index()
                                  .rename(columns={"scenario": "Senaryo", "space": "Temsil", "decision": "Karar",
                                                   "detected": "Tespit (/4)", "mean_delay_chunks": "Gecikme (parça, week07 tanımı)",
                                                   "false_alarms": "Yanlış alarm"}))
    # S4 — Failing Loudly
    i = oku(os.path.join(H30, "I_fl_kosular.csv"))
    i["aile"] = i.kayma.str.extract(r"^(rand|gn|img|ko|cifar10\.1)")[0]
    out["S4_FailingLoudly_100"] = (i[i.n == 1000].groupby(["aile", "dedektor"]).tespit.mean().unstack().round(3)
                                   .reset_index().rename(columns={"aile": "Kayma ailesi (n=1000)"}))
    # S5 — PUDD
    pk = oku(os.path.join(H30, "pudd", "pudd_kosular.csv"))
    out["S5_PUDD_100bolum"] = (pk.groupby("dedektor")[["episode_recall", "f1", "mdt_parca", "far", "toplam_alarm",
                                                       "ort_dogruluk"]].mean().round(3).reset_index())
    # S6 — çevrimiçi MMD
    o = oku(os.path.join(HONL, "E_alibi_kosular.csv"))
    t6 = o.groupby(["dedektor", "akis"]).f1.mean().unstack().round(3)
    t6["5 akış ort."] = t6.mean(axis=1).round(3)
    t6["Ort. FAR"] = o.groupby("dedektor").far.mean().round(3)
    out["S6_Cevrimici_10tohum"] = t6.reset_index()
    # Tekrarlanabilirlik: sunucu önbelleği vs yerel week09
    onb = json.load(open(os.path.join(H30, "_bizim_onbellek.json"), encoding="utf-8"))
    y = oku(os.path.join(R, "week09", "tekrar_kosular.csv"))
    rows = []
    if y is not None:
        y = y[(y.K == 10) & (y.gamma_scale == 1.0)]
        sayac = {}
        for r in y.itertuples():
            a = onb.get(f"{r.akis}|{r.tohum}|{r.dedektor}|k10")
            if a is None:
                continue
            yy = [int(v) for v in str(r.alarmlar).split()] if isinstance(r.alarmlar, str) else []
            c = sayac.setdefault(r.dedektor, [0, 0])
            c[0 if a["alarmlar"] == yy else 1] += 1
        rows = [[k, v[0] + v[1], v[0], v[1]] for k, v in sayac.items()]
    out["Tekrarlanabilirlik"] = pd.DataFrame(rows, columns=["Dedektör", "Karşılaştırılan koşu",
                                                           "Alarmlar birebir aynı", "Farklı"])
    return out


def hoca_satirlari(D, K):
    """Envantere S1–S6 ve tekrarlanabilirlik satırları (sayılar hoca_sayfalari() ile doğrulandı)."""
    if not os.path.isdir(H30):
        return []
    y = "results/hoca_sunucu/"
    return [
        ["35", "H11", "S1 — Test C (MOA) 30 tohum, lead time", "3 tohumdaki öne geçme 30 tohumda geçerli mi?",
         "test_C_moa_gecikmeli.py --tohum 30 --gecikmeler 1 500 1000 5000", "Hocanın sunucusu aidcare (Java 21)",
         "30 tohum × 2 senaryo × 4 L × 7 MOA", D, "Yerelde ~70 dk Java; bilgisayar kapalı kalamadı",
         "Hocaya paket + talimat (S1)",
         "prior, L=5000: ADWIN +9.51 [9.13, 9.89], DDM +9.86, EDDM +10.00, HDDM_A +8.82, RDDM +7.97, HDDM_W +7.13, "
         "STEPD +4.23 parça (7 dedektörün hepsinden 4.2–10.0). L=500: hepsinden önde (0.86–4.77). L=1: ADWIN −0.14, "
         "RDDM −0.06 (eşzamanlı). 3 tohumdaki '9.2–9.9' → 30 tohumda 4 dedektör için 8.0–9.9",
         y + "hoca_30tohum/C_*"],
        ["36", "H11", "S2 — Dış rakipler E–H, 30 tohum", "Rakipleri bizimle aynı tohum sayısına çıkarmak",
         "test_E/F/G/H … --tohum 30", "aidcare (E, F) + BILG-MS-7B17 (G, H); blm403_ek", "30 tohum × 5 akış, 13 rakip", D,
         "—", "Bizim dedektörler önbellekten (bizim_onbellek.py)",
         "5 akış ort. F1: alibi MMD 0.717, BİZİM perm 0.704, LSDD 0.668, KS 0.660, frouros Welch 0.641, BİZİM bölge 0.533, "
         "D3 w=100 0.421 (FAR 2.31), HDDDM 0.419, kdq 0.072, PCA-CD 0. Referans MMD ile eşdeğerlik artık iki taraf da 30 tohum",
         y + "hoca_30tohum/{E,F,G,H}_*"],
        ["37", "H11", "S3 — Ham piksel ablasyonu, 30 tohum", "Derin temsilin katkısı sağlam mı?",
         "run_week07_drift_experiment.py --seeds 30", "aidcare (GPU, 62 GB RAM)", "30 tohum", D,
         "Yerelde RAM yetmedi (satır 30)", "Sunucuda",
         "prior: ResNet perm 3.90/4, gecikme 0.19 parça, 0 FP; bölge 4.00/4, 0.91. Ham piksel perm 2.37/4, 3.76 parça, "
         "0.67 FP; bölge 2.13/4, 7.67. Tespit %97.5 → %59 (perm). concept: hepsi ≈ 0 (negatif kontrol)",
         y + "hoca_30tohum/week07/"],
        ["38", "H11", "S4 — Failing Loudly, 100 tekrar", "Görüntü kaymalarında güç, daha dar aralıkla",
         "hazirla_I_gommeler.py + test_I_failing_loudly.py --tekrar 100", "aidcare", "100 tekrar × 23 kayma × 7 n (64.400)",
         D, "—", "—",
         "n=1000: gürültü 0.81, dönüşüm 0.81, sınıf çıkarma 0.39, CIFAR-10.1 1.00 (ham piksel 0.24/0.33/0.18/0.16; "
         "KS 0.76/0.74/0.24/0.84; LSDD 0.67/0.75/0.35/0.99). Kayma yokken yanlış alarm 0.03–0.07 (n=1000: 0.050)",
         y + "hoca_30tohum/I_fl_*"],
        ["39", "H11", "S5 — PUDD orijinal protokol, 100 bölüm", "5 bölümlük ön sonucun sağlamlığı",
         "run_pudd_light.py --bolum 100", "aidcare (GPU)", "100 bölüm", D, "—", "—",
         "PUDD (anında etiket): recall 0.62, F1 0.63, MDT 1.92, FAR 0.14, doğruluk 0.78 (5 bölümde F1 0.68 idi). BİZİM perm "
         "ve karıştırılmış bölge: 0 alarm (P(X) sabit, beklenen); PUDD sırasında bölge-ADWIN 99 alarm (parça içi sıralı)",
         y + "hoca_30tohum/pudd/"],
        ["40", "H11", "S6 — alibi MMDDriftOnline, 5 akış", "Çevrimiçi rakip, yalnız prior değil",
         "test_E_alibi_detect.py --tohum 10 --online --ert 5000 --pencere 100 --n_boot 6000 --sinir_dk 30",
         "BILG-MS-7B17 (2× RTX 2080 Ti)", "10 tohum × 5 akış", K,
         "prior tohum 0 30 dk süre sınırına takıldı (örnek 1025/50000) → F1 0 sayıldı; toplam 11 sa 33 dk",
         "Raporda 49/50 koşu; hariç tutulunca prior F1 0.61 → 0.67",
         "MMDDriftOnline F1: prior 0.61, concept 0.12, ani 0.61, yumuşak 0.91, yeni sınıf 0.51 (ort. 0.55; FAR 0.03–0.10). "
         "Aynı 10 tohumda BİZİM perm 0.68 (FAR ≈ 0); concept'i kısmen yakalayan tek yöntem (0.12)",
         y + "hoca_online/"],
        ["41", "H11", "Tekrarlanabilirlik — sunucu (Linux) vs yerel (Windows)", "Aynı tohumda aynı alarm mı?",
         "scripts/dogrula_hoca_sonuclari.py", "—", "30 tohum × 5 akış × 2 dedektör", D,
         "Bölge-ADWIN 19/150 koşuda birkaç alarm birkaç yüz örnek kaymış",
         "Olası neden K-Means'in BLAS/iş parçacığı farkı; Hafta 12'de T9 ile doğrulanacak",
         "Permütasyon testi 150/150 birebir aynı; bölge-ADWIN 131/150 (F1 0.537 → 0.533, önemsiz)",
         "results/week09/tekrar_kosular.csv ↔ " + y + "hoca_30tohum/_bizim_onbellek.json"],
    ]


def week13_satirlari(D):
    """E2 — C2ST karşılaştırması (Hafta 13): sayılar results/week13/c2st_kosular.csv'den."""
    c = oku(os.path.join(R, "week13", "c2st_kosular.csv"))
    if c is None:
        return []
    c["oran"] = c.detected / 4
    g = c.groupby(["senaryo", "dedektor"]).agg(oran=("oran", "mean"), gec=("mean_delay_chunks", "mean"),
                                             top=("total_alarms", "mean"), n=("tohum", "nunique"))
    def t(d):
        p, k = g.loc[("prior", d)], g.loc[("concept", d)]
        return f"{d}: prior %{p.oran * 100:.1f} tespit, gecikme {p.gec:.2f} parça; concept {k.top:.2f} alarm/koşu"
    return [["45", "H13", "E2 — Sınıflandırıcı iki örneklem testi (C2ST) ile karşılaştırma",
             "Literatürdeki güçlü etiketsiz test MMD-permütasyondan iyi mi?",
             "scripts/run_week13_c2st.py --seeds 30", "Yerel .venv (CPU)", f"{int(g.n.min())} tohum × 2 akış × 3 dedektör", D,
             "—", "Aynı gömmeler, α = 0.01, alarmdan sonra referans yenileme; C2ST: %50 eğitim / %50 test, binom testi",
             " · ".join(t(d) for d in ["MMD-permütasyon", "C2ST (lojistik)", "C2ST (MLP)"]),
             "results/week13/c2st_*"]]


def week11_satirlari(D, K):
    """T3 (ELEC2 eşik) ve T7 (PUDD gecikmeli): sayılar sonuç dosyalarından."""
    out = []
    e = oku(os.path.join(R, "week11", "elec2_esik_ozet.csv"))
    if e is not None:
        r3 = e[(e.W == 2000) & (e.k == 3)].iloc[0]
        r5 = e[(e.W == 500) & (e.k == 3)].iloc[0]
        out.append(["42", "H11", "T3 — ELEC2 etki büyüklüğü eşiği", "Kalibre edilmiş MMD² eşiği alarmları azaltıp olayı ayırır mı?",
                    "scripts/run_week11_elec2_esik.py", "Yerel .venv (CPU)", "deterministik (W ∈ {500, 2000}, k ∈ {3, 5, 7})", K,
                    "Anlamlılık testi 89 parçanın 88–89'unda alarm (H10)",
                    "Eşik = ilk 10.000 örnekten medyan + k·MAD (önceden sabitlendi); pencereler örtüştüğü için alarmdan sonra 2W bekleme",
                    f"Alarm 88 → {int(r3.alarm)} (k=3; k=5 ve 7'de 0). W=500: olay ayrışmıyor (sıra {r5.olay_istatistik_sirasi}). "
                    f"W=2000: olay penceresi en büyük değişim (sıra {r3.olay_istatistik_sirasi}) ama ikinciden kıl payı "
                    f"(0.064 / 0.062); ilk alarm olaydan {r3.olaydan_sonraki_ilk_alarm_parca} parça sonra → 2500 örnek "
                    "toleransın 75 örnek dışında. Sonuç: eşik alarm yağmurunu çözüyor, olayı net ayırmıyor (sınır korunur)",
                    "results/week11/elec2_esik_*"])
    t = oku(os.path.join(R, "week11", "pudd_gecikmeli_ozet.csv"))
    if t is not None:
        t = t.set_index("L")
        f = lambda L, c: f"{t.loc[L, c]:.2f}" if L in t.index else "—"
        out.append(["43", "H11", "T7 — PUDD'ye etiket gecikmesi (L = 0 / 500 / 5000)", "Etiketli yöntem gecikmeye ne kadar duyarlı?",
                    "scripts/run_week11_pudd_gecikmeli.py --bolum 30", "Yerel .venv + GPU", f"{int(t.bolum.min())} bölüm × 3 L", D,
                    "PUDD torch tohumunu sabitlemiyor: aynı akışta koşudan koşuya farklı alarm (sunucu ↔ yerel de farklı)",
                    "main.py bellekte: RealEnv.step yerine gecikmeli step (p-değeri ve eğitim t−D parçasıyla; canlı doğruluk X[t]); "
                    "karşılaştırma istatistiksel (30 bölüm)",
                    "Tepki tam D parça gecikiyor: alarmların kaymaya göre tepe noktası L=0'da 0, L=500'de 1, L=5000'de 10 parça. "
                    f"Canlı doğruluk {f(0, 'ort_dogruluk')} / {f(500, 'ort_dogruluk')} / {f(5000, 'ort_dogruluk')} "
                    "(L=5000'de −5.7 puan [−6.5, −4.8], eşleştirilmiş). Standart recall (0.59 / 0.70 / 0.48) YANILTICI: kaymalar sık "
                    "(medyan 6 parça) ve L=0 alarmlarını yapay olarak +1 / +10 parça kaydırmak da 0.67 / 0.44 veriyor → değişim "
                    "değerlendirme yapaylığı. Sonuç: etiketli yöntem L=5000'de kaymayı ~10 parça geç görüyor, çoğu zaman bir sonraki "
                    "kayma gelmiş oluyor; bizim yöntem bu akışta kör (P(X) sabit) — iki yöntem tamamlayıcı",
                    "results/week11/pudd_gecikmeli_*"])
    if os.path.exists(os.path.join(R, "week11", "t9_ozet.csv")):
        out.append(["44", "H11", "T9 — Bölge-ADWIN'in platformlar arası farkı", "Sunucu ↔ yerel 19/150 fark nereden?",
                    "scripts/run_week11_t9_platform.py (varsayilan / tek_is / gurultu ε = 1e-5, 1e-4, 1e-3)", "Yerel .venv (CPU)",
                    "30 tohum × 5 akış, 6 koşu türü", D, "Sunucunun kütüphane sürümleri kayıtlı değil; requirements.txt sürüm sabitlemiyor",
                    "requirements-lock.txt eklendi (tam sürüm listesi); hocadan sunucu pip freeze istenecek",
                    "Yerel sonuç tamamen tekrarlanabilir (150/150, tek iş parçacığında da). Gömmelere göreli gürültü: ε=1e-5 → 0, "
                    "1e-4 → 6/150, 1e-3 → 39/150 bölge-ADWIN koşusu değişiyor (alarm kayması medyan 160–280 örnek, < 1 parça); "
                    "permütasyon testi 1e-3'te bile 150/150 aynı. Sunucu farkı (19/150) 1e-4 ile 1e-3 arası girdi farkına denk → "
                    "farklı GPU'da üretilen gömmeler ya da farklı sklearn/numpy sürümü. Sonuç: ana iddialar permütasyon testine "
                    "dayandığı için etkilenmez; bölge-ADWIN alarm zamanları platformlar arası ±1 parça içinde",
                    "results/week11/t9_*"])
    return out


def neredeyiz():
    """Hoca testlerinden sonra: her iddia / soru için önce–sonra ve durum."""
    s = [
        ["Ana iddia: etiketsiz uyarı etiketli dedektörlerden önce gelir", "Test C, 3 tohum: L=5000'de 4 dedektöre 9.2–9.9 parça",
         "S1, 30 tohum: 4 dedektöre 8.0–9.9, 7 dedektörün hepsine 4.2–10.0 parça; %95 GA'lar sıfırdan uzak",
         "✅ Kanıtlandı", "Bildiri lead time paragrafı + Şekil 2 güncellenecek (B1–B2)"],
        ["Erken tespit, etiket gecikmesi küçükken de var mı?", "L=1'de etiketliler önde (3 tohum)",
         "L=1: ADWIN ve RDDM ile eşzamanlı (GA sıfırı içeriyor), DDM/STEPD/EDDM'den önce", "✅ Netleşti",
         "Bildiride 'avantaj gecikmeyle doğrusal büyüyor' cümlesi"],
        ["Referans MMD uygulamasıyla eşdeğerlik", "alibi 3 tohum (0.72) vs bizim 30 tohum (0.70)",
         "İki taraf da 30 tohum: alibi 0.717, bizim 0.704 (fark yeni sınıf akışından)", "✅ Kanıtlandı",
         "Dış geçerlilik paragrafı (B3)"],
        ["Rakiplere göre konum", "13 rakip 3 tohum", "30 tohumda 13 rakip içinde 2. (alibi MMD'den sonra); boyut başına testler, "
         "yoğunluk ve ayırt edici yöntemlerden iyi", "✅ Kanıtlandı", "—"],
        ["Derin temsilin katkısı (ablasyon)", "3 tohum: 12 → 8 tespit", "30 tohum: %97.5 → %59, gecikme 0.19 → 3.76 parça",
         "✅ Kanıtlandı", "Ablasyon cümlesi (B6)"],
        ["Görüntü kaymalarında güç (Failing Loudly)", "20 tekrar", "100 tekrar: 0.81 / 0.81 / 0.39 / 1.00; FPR 0.05 (α ile uyumlu)",
         "✅ Kanıtlandı", "Tablo 2 (B4)"],
        ["Kayma yokken yanlış alarm kontrolü", "100 tekrar, yalnız bizim dedektör", "S4: dört dedektör × 7 n, hepsi 0.02–0.10",
         "✅ Kanıtlandı", "—"],
        ["Etiketli rakip PUDD", "5 bölüm F1 0.68", "100 bölüm F1 0.63, FAR 0.14", "✅ Güncellendi", "PUDD paragrafı (B5)"],
        ["Çevrimiçi MMD rakibi", "Yalnız prior, 3 tohum", "5 akış, 10 tohum: F1 0.55 (bizim 0.68)", "✅ Yeni",
         "Bildiride yer kalırsa bir cümle (B7)"],
        ["Tekrarlanabilirlik", "Yerel (Windows) önbellek kontrolü", "Sunucuda (Linux) perm. testi 150/150 aynı; bölge 131/150",
         "✅ Açıklandı (T9)", "Bölge-ADWIN küme sınırına duyarlı (girdi farkı 1e-4–1e-3'te %4–26 koşu değişiyor), permütasyon "
         "testi sağlam; requirements-lock.txt eklendi, sunucu pip freeze istenecek"],
        ["Sınır 1: P(X) sabit kaymalar (concept)", "0 alarm", "30 tohumda da 0 (çevrimiçi MMD 0.12, HDDDM 0.27, D3 0.38 ama yüksek FAR)",
         "✅ Sınır olarak kesin", "Tartışma bölümü"],
        ["Sınır 2: küçük oranlı yeni sınıf", "F1 0.40 (3 tohum)", "0.54 (30 tohum); K=5 ve γ×4 reddedildi (T4); danışman: varsayılan kalsın",
         "✅ Karar verildi", "Sınır / ablasyon notu"],
        ["Sınır 3: ELEC2 (gerçek tablo verisi)", "Her parçada alarm (88/89)", "T3: kalibre eşik (k=3) alarmı 88 → 2'ye "
         "indiriyor; W=2000'de olay en büyük değişim ama ikinciden kıl payı, ilk alarm 5.15 parça sonra (toleransın 75 örnek dışında)",
         "⚠️ Sınır olarak kalır", "Bildiride sınır cümlesine 'kalibre eşik alarmı azaltıyor, olayı net ayırmıyor' eklenebilir"],
        ["PUDD etiket gecikmeli (adil karşılaştırma)", "Yalnız anında etiket (S5)", "T7: tepki tam L/500 parça gecikiyor "
         "(L=5000'de ~10 parça); canlı doğruluk 0.78 → 0.72", "✅ Kanıtlandı",
         "Bildiride PUDD paragrafına bir cümle: etiketli yöntemin avantajı gecikmeyle kayboluyor"],
        ["SİU bildirisi", "3 tohumlu sayılar, kırmızı notlar", "Sunucu sonuçları hazır; metin güncellenmedi", "⏳ Yazım",
         "B1–B9; Overleaf derlemesi (öğrenci)"],
        ["Hafta 12 mühendislik hedefi (öneri taahhüdü)", "Canlı demo betiği (H8)", "—", "⏳ Başlanmadı",
         "Streamlit paneli + Docker (D1–D4)"],
    ]
    return pd.DataFrame(s, columns=["Soru / iddia", "Hoca testlerinden önce", "Hoca testlerinden sonra", "Durum",
                                    "Sıradaki adım"])


def gecmis():
    g = [
        ["29 Eki", "PUDD sine/GNB koşusu", "Kısmen", "11. koşu 80. parçada kesildi; doğruluk başlığı loga uymuyor"],
        ["29 Eki", "River dedektör takımı", "Çalıştı (yanlış raporlama)", "DDM yanlış alarmı başarı sayılmış"],
        ["3–4 Kas", "River logu", "Düzeltildi", "Kayma öncesi alarm FP; orijinal log geri yüklendi"],
        ["4–5 Kas", "H7 ana deney, ADWIN-benzerlik", "Başarısız", "12 kaymanın 1'i"],
        ["5 Kas", "H7 konformal p-değeri denemesi", "Yetersiz", "12 kaymanın 5'i"],
        ["5 Kas", "H7 bölge-ADWIN (K-Means K=10)", "Çalıştı", "12/12, 0 FP"],
        ["5–6 Kas", "Test A, B, C", "Çalıştı", "Java/MOA ve capymoa ile; PCA-32 girdi"],
        ["6 Kas", "Test D AL_delay", "Çalışmadı", "33/34 modül yok"],
        ["8 Kas", "Ek venv kurulumu", "Sorun → çözüldü", "river 0.26 numpy'yi 2.2.6'ya çekip alibi'yi bozdu; numpy 1.26.4 + river 0.21.2"],
        ["8 Kas", "river sürüm farkı", "Sorun → çözüldü", "ADWIN alarmları sürüme göre değişti; bizim dedektörler ana venv'de, önbellekten"],
        ["8 Kas", "frouros MMD", "Hariç", "σ=1 ile anlamsız, ~21 s/test"],
        ["8 Kas", "alibi MMDDriftOnline ERT=10000", "Hata", "kuantil hatası → ERT=5000, 6000 önyükleme"],
        ["8 Kas", "alibi LSDDDriftOnline", "Hata", "torch 2.15 lu_solve"],
        ["8 Kas", "menelaus PCA-CD (PCA-32)", "Çok yavaş", "424 s/akış → PCA-8"],
        ["8 Kas", "Test I sabit bölme", "Tasarım hatası", "Kayma yokken FPR 0.09–0.20 → her koşuda yeni bölme"],
        ["8 Kas", "Test F, G, H tam koşu", "Çalıştı", "3 tohum"],
        ["8 Kas", "Test E tam koşu (çevrimiçi dahil)", "Durduruldu", "Bellek yetersizliği, sistem tarafından"],
        ["10 Kas", "Test E (çevrimiçi yok)", "Çalıştı", "8.3 dk"],
        ["10 Kas", "Test I tam koşu", "Durduruldu (kullanıcı)", "20/23 kayma; CSV yalnız sonda yazılıyordu"],
        ["11 Kas", "Test I kalan 3 kayma + birleştirme", "Çalıştı", "birlestir_I.py; kaynak notu"],
        ["11 Kas", "Test E çevrimiçi + Test I temiz (sunucu)", "Çalıştı", "78 + 12.880 satır"],
        ["21 Kas", "H9 gamma_scale parametresi eklendi", "Çalıştı", "Varsayılan 1.0; birim testler 15/15; eski alarmlar birebir aynı"],
        ["21 Kas", "H9 MC (30 tohum) + K + BANT (650 koşu)", "Çalıştı", "~20 dk; her koşu anında diske"],
        ["21 Kas", "H9 hibrit 1. tur (S0–S4)", "Çalıştı, olumsuz sonuç", "Tampon+DWM sürekli öğrenmeden kötü; DWM uzmanları güncellenmiyordu"],
        ["21 Kas", "H9 hibrit 2. tur (S5, S6)", "Çalıştı", "S5 ≈ S1 (+0.3–0.4 parça toparlanma), S6 = S2"],
        ["21 Kas", "H9 FPR/güç kalibrasyonu (rand 100, güç 50 tekrar)", "Çalıştı", "rand FPR ≈ 0.05 (α ile uyumlu); γ×2 farksız"],
        ["21 Kas", "PUDD-CIFAR, ham piksel 30 tohum", "Ertelendi", "Yerel bellek yetersiz → sunucu"],
        ["2 Ara", "PUDD hafif koşu, 1 bölüm", "Çalıştı, sorun bulundu", "35 s; bölge-ADWIN her parçada alarm: PUDD parça içi sıralı"],
        ["2 Ara", "PUDD hafif koşu, 5 bölüm (+ karıştırılmış sıra)", "Çalıştı", "159 s; PUDD F1 0.68; bizim 0 alarm"],
        ["2 Ara", "ELEC2 indirme (river)", "Çalıştı", "45.312 örnek; Victoria verisi örnek 17.424'te başlıyor"],
        ["2 Ara", "ELEC2 10 tohum", "Çalıştı, sınır bulundu", "Her parçada alarm; olay ayırt edilemiyor (12/89)"],
        ["2 Ara", "SİU şablonu indirildi, bildiri taşındı", "Kısmen", "Derleyici yok → Overleaf"],
        ["2 Ara", "Hafta 7–9 sunumlarının gözden geçirilmesi", "Düzeltildi", "Veriye uymayan 9 ifade; üreteçte düzeltilip yeniden üretildi"],
        ["2 Ara", "T4 (K=5, γ×4; 30 tohum, 200 koşu)", "Çalıştı, ret", "~8 dk; iki ayar da karar kuralını sağlamadı"],
        ["2 Ara", "Hoca test paketi (S1–S6) hazırlandı", "Çalıştı", "64 MB zip, 266 dosya; talimat test_talimatları.md"],
        ["3 Ara", "S2-G, S2-H, S6 (BILG-MS-7B17, 2× RTX 2080 Ti)", "Çalıştı", "G 5 sa 56 dk, H 2 sa 51 dk, S6 11 sa 33 dk; S6'da prior tohum 0 süre sınırına takıldı"],
        ["3–5 Ara", "S1, S2-E/F, S3, S4, S5 (aidcare, RTX 5000 Ada)", "Çalıştı", "Hepsi hatasız; sonuçlar Hafta-11/dokumanlar/sonuclar/"],
        ["5 Ara", "Sonuçların bağımsız doğrulaması", "Çalıştı", "Hocanın özet sayıları ham koşulardan birebir yeniden üretildi; perm. testi 150/150 platformlar arası aynı, bölge-ADWIN 131/150"],
    ]
    return pd.DataFrame(g, columns=["Tarih", "Adım", "Sonuç", "Ayrıntı"])


def main():
    dyn = {}
    for ad, fn in [("mc", mc_ozet), ("k", k_ozet), ("bant", bant_ozet), ("hibrit", hibrit_ozet), ("fpr", fpr_ozet)]:
        t, kisa = fn()
        durum = "✅ Çalıştı" if t is not None else "⏳ Planlandı / ertelendi"
        dyn[ad] = (t, kisa, durum, "—" if t is not None else "Henüz koşulmadı")
    env = envanter(dyn)
    gec = gecmis()
    xl = os.path.join(HEDEF, f"Hafta{HAFTA}_Deney_Envanteri.xlsx")
    with pd.ExcelWriter(xl, engine="openpyxl") as w:
        pd.DataFrame({"Bilgi": [
            "Hafta 6–11 arasındaki bütün deneylerin durumu (BLM403, Çağatay ALTINTOPAÇ); S1–S6 = hocanın sunucusunda koşulan testler.",
            "Neredeyiz_Hoca_Sonrasi: her iddia için hoca testlerinden önce / sonra ve sıradaki adım.",
            "Envanter: her deney bir satır — durum, tıkanma noktası, çözüm, ana sonuç, çıktı dosyası.",
            "Deneme_Gecmisi: kronolojik adımlar (hangi adım nerede tıkandı).",
            "Diğer sayfalar: Hafta 9 deneyleri (H9_*) ve hoca testleri (S1–S6, Tekrarlanabilirlik) — ham sonuç dosyalarından otomatik.",
            "Durum: ✅ çalıştı · ⚠️ kısmen · ❌ çalışmadı · ⏳ planlandı/ertelendi",
            "Üreten betik: kod/scripts/deney_envanteri.py"]}).to_excel(w, sheet_name="Oku_Beni", index=False)
        neredeyiz().to_excel(w, sheet_name="Neredeyiz_Hoca_Sonrasi", index=False)
        env.to_excel(w, sheet_name="Envanter", index=False)
        gec.to_excel(w, sheet_name="Deneme_Gecmisi", index=False)
        for ad, sayfa in [("mc", "H9_MC_30tohum"), ("k", "H9_K_duyarlilik"), ("bant", "H9_Bant_genisligi"),
                          ("hibrit", "H9_Hibrit"), ("fpr", "H9_FPR_guc")]:
            if dyn[ad][0] is not None:
                dyn[ad][0].to_excel(w, sheet_name=sayfa, index=False)
        for sayfa, df in hoca_sayfalari().items():
            df.to_excel(w, sheet_name=sayfa[:31], index=False)
    _bicimle(xl)
    md = ["## Hoca testlerinden sonra neredeyiz\n\n", md_tablo(neredeyiz()), "\n\n## Envanter\n\n", md_tablo(env),
          "\n\n## Adım adım deneme geçmişi\n\n", md_tablo(gec)]
    with open(os.path.join(HEDEF, "_envanter_tablolari.md"), "w", encoding="utf-8") as fh:
        fh.write("".join(md))
    print("yazıldı:", xl)
    for ad in dyn:
        print(ad, "→", dyn[ad][1])


def md_tablo(df):
    """Markdown tablo (tabulate gerektirmez)."""
    def temiz(v):
        return str(v).replace("|", "/").replace("\n", " ")
    sat = ["| " + " | ".join(map(temiz, df.columns)) + " |", "|" + "---|" * len(df.columns)]
    sat += ["| " + " | ".join(temiz(v) for v in r) + " |" for r in df.itertuples(index=False)]
    return "\n".join(sat)


def _bicimle(yol):
    from openpyxl import load_workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    wb = load_workbook(yol)
    renk = {"✅": "E6F4EA", "⚠️": "FFF4E0", "❌": "FDE8E8", "⏳": "EEF1F5"}
    for ws in wb.worksheets:
        for c in ws[1]:
            c.font = Font(name="Arial", bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="14213D")
            c.alignment = Alignment(wrap_text=True, vertical="center")
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.font = Font(name="Arial", size=9)
                c.alignment = Alignment(wrap_text=True, vertical="top")
        for col in ws.columns:
            uz = max(len(str(c.value or "")) for c in col)
            ws.column_dimensions[col[0].column_letter].width = min(max(10, uz * 0.9), 55)
        ws.freeze_panes = "A2"
        if ws.title in ("Envanter", "Neredeyiz_Hoca_Sonrasi"):
            for row in ws.iter_rows(min_row=2):
                d = str(row[7 if ws.title == "Envanter" else 3].value or "")
                for k, v in renk.items():
                    if d.startswith(k):
                        for c in row:
                            c.fill = PatternFill("solid", fgColor=v)
    wb.save(yol)


if __name__ == "__main__":
    main()
