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
         "—", "—", P, "50.000 × 3072 piksel matrisi (~1.2 GB) yerel bellekte sığmıyor",
         "Sunucuda; ham piksel karşılaştırması Test I'da 23 kaymada zaten var", "—", "—"],
        ["31", "H9", "Test C (MOA) 30 tohum — Tablo 1 / Şekil 2", "Lead time'ın sağlamlığı", "test_C_moa_gecikmeli.py --tohum 30",
         "—", "—", P, "Hafta 11 planında", "—", "—", "—"],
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
    return pd.DataFrame(s, columns=["No", "Hafta", "Deney", "Amaç / soru", "Kod / komut", "Ortam", "Tohum / tekrar",
                                    "Durum", "Tıkanma noktası", "Çözüm / yapılan", "Ana sonuç", "Çıktı"])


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
            "Hafta 6–9 arasındaki bütün deneylerin durumu (BLM403, Çağatay ALTINTOPAÇ).",
            "Envanter: her deney bir satır — durum, tıkanma noktası, çözüm, ana sonuç, çıktı dosyası.",
            "Deneme_Gecmisi: kronolojik adımlar (hangi adım nerede tıkandı).",
            "Diğer sayfalar: Hafta 9 deneylerinin sayısal sonuçları (sonuç dosyalarından otomatik).",
            "Durum: ✅ çalıştı · ⚠️ kısmen · ❌ çalışmadı · ⏳ planlandı/ertelendi",
            "Üreten betik: kod/scripts/deney_envanteri.py"]}).to_excel(w, sheet_name="Oku_Beni", index=False)
        env.to_excel(w, sheet_name="Envanter", index=False)
        gec.to_excel(w, sheet_name="Deneme_Gecmisi", index=False)
        for ad, sayfa in [("mc", "H9_MC_30tohum"), ("k", "H9_K_duyarlilik"), ("bant", "H9_Bant_genisligi"),
                          ("hibrit", "H9_Hibrit"), ("fpr", "H9_FPR_guc")]:
            if dyn[ad][0] is not None:
                dyn[ad][0].to_excel(w, sheet_name=sayfa, index=False)
    _bicimle(xl)
    md = [md_tablo(env), "\n\n## Adım adım deneme geçmişi\n\n", md_tablo(gec)]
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
        if ws.title == "Envanter":
            for row in ws.iter_rows(min_row=2):
                d = str(row[7].value or "")
                for k, v in renk.items():
                    if d.startswith(k):
                        for c in row:
                            c.fill = PatternFill("solid", fgColor=v)
    wb.save(yol)


if __name__ == "__main__":
    main()
