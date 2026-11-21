"""
Hafta 9 — G1: Hibrit uyarlama (etiketsiz erken uyarı + gecikmeli etiket + DWM)
==============================================================================
Soru: Etiketler L örnek gecikmeyle geldiğinde, sınıflandırıcının kayma sonrası doğruluğunu en hızlı hangi
strateji toparlar? Etiketsiz MMD alarmı ile tampona almak, etiket bekleyen DDM'e göre kazanç sağlıyor mu?

Akış: Hafta 7 CIFAR-10-CD (prior / concept), 100 parça × 500 örnek, ResNet-18 512-d gömme, kaymalar 20/40/60/80.
Görev: ikili sınıflandırma (pozitif sınıf kümesi kaymada değişir). Örnek s'nin etiketi s + L anında gelir.
Tahmin: her parça, parçanın başındaki model durumuyla tahmin edilir; doğruluk gerçek etiketle ölçülür
(prequential değerlendirme; etiketler yalnızca modele geç gelir, ölçüme değil).

Stratejiler (hepsi aynı başlangıç modeli: parça 0'ın etiketleriyle eğitilmiş lojistik regresyon / SGD):
  S0 sabit            : model hiç güncellenmez (alt sınır)
  S1 surekli          : gelen her etiketli parti ile partial_fit (dedektör yok)
  S2 DDM              : S1 + gelen etiketlerin hata akışında DDM; alarmda model son 500 etiketli örnekle yeniden kurulur
  S3 MMD-tampon       : etiketsiz MMD-permütasyon alarmında o parçanın 500 örneği tampona alınır; etiketleri gelince
                        bu örneklerle yeni model kurulur ve eskisinin yerine geçer (DWM yok; ablasyon)
  S4 MMD-tampon-DWM   : S3 ile aynı tetik ve tampon; yeni model DWM topluluğuna uzman olarak eklenir, gelen etiketlerle
                        DWM ağırlıkları güncellenir (src/ensemble_manager.py)
  --- 2. tur (21 Kasım; S4'te uzmanlar hiç güncellenmiyordu, Kolter ve Maloof DWM'sinde her uzman her etiketle eğitilir) ---
  S5 MMD-DWM-surekli  : S4 + tüm uzmanlar gelen her etiketli partiyle partial_fit (asıl DWM) — ÖNERİLEN HİBRİT
  S6 DDM-DWM-surekli  : S5 ile aynı DWM, ama yeni uzman tetiği etiketli DDM (son 500 etiketli örnekle) — tetik
                        kaynağını ayıran adil karşılaştırma (MMD mi DDM mi?)
Ölçütler (koşu başına):
  ort_dogruluk        : parça 1–99 ortalama doğruluk
  kayma_sonrasi_dog   : her kaymadan sonraki 15 parçanın ortalama doğruluğu (4 kayma ortalaması)
  toparlanma_parca    : kayma sonrası doğruluğun, kaymadan önceki 5 parçanın ortalamasının 0.02 altına ilk
                        ulaştığı parça (ulaşmazsa bir sonraki kaymaya kadar olan süre; sansürlü)
  uyarlama_sayisi     : model değişimi / uzman ekleme sayısı

Çalıştırma (kod/ içinde, ana .venv):
    .venv\\Scripts\\python.exe scripts\\run_week09_hibrit.py --tohum 10
Çıktı: results/week09/hibrit_kosular.csv, hibrit_parca.csv, hibrit_ozet.csv, hibrit_dogruluk.png
"""

import argparse
import csv
import os
import sys
import time

import numpy as np

KOD = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, KOD)
sys.path.insert(0, os.path.join(KOD, "dis_testler"))

CIKTI = os.path.join(KOD, "results", "week09")
PARCA, KAYMALAR = 500, [20, 40, 60, 80]
STRATEJILER = ["S0 sabit", "S1 surekli", "S2 DDM", "S3 MMD-tampon", "S4 MMD-tampon-DWM", "S5 MMD-DWM-surekli",
               "S6 DDM-DWM-surekli"]
DWM_LI = ("S4 MMD-tampon-DWM", "S5 MMD-DWM-surekli", "S6 DDM-DWM-surekli")


def yeni_sgd(X, y, tohum):
    from sklearn.dummy import DummyClassifier
    from sklearn.linear_model import SGDClassifier
    if len(np.unique(y)) < 2:
        return DummyClassifier(strategy="most_frequent").fit(X, y)
    return SGDClassifier(loss="log_loss", alpha=1e-4, random_state=tohum).fit(X, y)


def calistir_strateji(ad, P, Y, L, mmd_alarm_parcalari, tohum):
    """P: ölçeklenmiş parça listesi, Y: ikili etiket listesi. Döndürür: parça doğrulukları, uyarlama sayısı."""
    from river.drift.binary import DDM
    from src.ensemble_manager import DWMEnsemble

    model = yeni_sgd(P[0], Y[0], tohum)
    dwm = None
    if ad in DWM_LI:
        dwm = DWMEnsemble(beta=0.5, theta=0.01, max_experts=5, random_state=tohum)
        dwm.experts.append(model)
        dwm.log_weights.append(0.0)
    ddm = DDM() if ad in ("S2 DDM", "S6 DDM-DWM-surekli") else None
    bekleyen = []                       # (gelis_zamani, parca, indis, tahmin)
    tampon = []                         # MMD alarmı ile tampona alınan parçalar (etiket bekleyen)
    gelen_x, gelen_y = [], []           # son gelen etiketli örnekler (DDM yeniden kurulumu için)
    dog, uyarlama = [], 0
    for c in range(1, len(P)):
        X, y = P[c], Y[c]
        tahmin = dwm.predict(X) if dwm is not None else model.predict(X)
        dog.append(float((tahmin == y).mean()))
        if ad in ("S3 MMD-tampon", "S4 MMD-tampon-DWM", "S5 MMD-DWM-surekli") and c in mmd_alarm_parcalari:
            tampon.append(c)            # bu parçanın 500 örneği; etiketleri (c+1)·500 − 1 + L anında tamamlanır
        for i in range(len(X)):
            bekleyen.append((c * PARCA + i, c, i, int(tahmin[i])))
        simdi = c * PARCA + PARCA - 1
        gelenler = []
        while bekleyen and bekleyen[0][0] + L <= simdi:
            gelenler.append(bekleyen.pop(0))
        if not gelenler:
            continue
        gx = np.stack([P[g[1]][g[2]] for g in gelenler])
        gy = np.array([Y[g[1]][g[2]] for g in gelenler])
        if ad == "S1 surekli" or ad == "S2 DDM":
            if hasattr(model, "partial_fit"):
                model.partial_fit(gx, gy)
            else:
                model = yeni_sgd(gx, gy, tohum)
        if ad in ("S5 MMD-DWM-surekli", "S6 DDM-DWM-surekli"):
            for uz in dwm.experts:
                if hasattr(uz, "partial_fit"):
                    uz.partial_fit(gx, gy)
        if ad == "S6 DDM-DWM-surekli":
            gelen_x.append(gx)
            gelen_y.append(gy)
            for g, yy in zip(gelenler, gy):
                ddm.update(int(g[3] != yy))
                if ddm.drift_detected:
                    sx, sy = np.concatenate(gelen_x)[-PARCA:], np.concatenate(gelen_y)[-PARCA:]
                    _dwm_ekle(dwm, yeni_sgd(sx, sy, tohum))
                    ddm, uyarlama = DDM(), uyarlama + 1
                    break
            gelen_x, gelen_y = [np.concatenate(gelen_x)[-PARCA:]], [np.concatenate(gelen_y)[-PARCA:]]
        if ad == "S2 DDM":
            gelen_x.append(gx)
            gelen_y.append(gy)
            for g, yy in zip(gelenler, gy):
                ddm.update(int(g[3] != yy))
                if ddm.drift_detected:
                    sx, sy = np.concatenate(gelen_x)[-PARCA:], np.concatenate(gelen_y)[-PARCA:]
                    model, ddm, uyarlama = yeni_sgd(sx, sy, tohum), DDM(), uyarlama + 1
                    gelen_x, gelen_y = [sx], [sy]
                    break
            gelen_x, gelen_y = [np.concatenate(gelen_x)[-PARCA:]], [np.concatenate(gelen_y)[-PARCA:]]
        if dwm is not None:
            dwm.update_weights(gx, gy)
        # tampondaki parçaların etiketleri tamamlandı mı?
        for tc in list(tampon):
            if tc * PARCA + PARCA - 1 + L <= simdi:
                yeni = yeni_sgd(P[tc], Y[tc], tohum)
                if dwm is not None:
                    _dwm_ekle(dwm, yeni)
                else:
                    model = yeni
                tampon.remove(tc)
                uyarlama += 1
    return dog, uyarlama


def _dwm_ekle(dwm, model):
    """DWMEnsemble.add_expert yeniden eğitir; burada hazır modeli aynı kurala göre ekliyoruz (en kötüyü at)."""
    if len(dwm.experts) >= dwm.max_experts:
        en_kotu = int(np.argmin(dwm.log_weights))
        dwm.experts.pop(en_kotu)
        dwm.log_weights.pop(en_kotu)
    dwm.experts.append(model)
    dwm.log_weights.append(0.0)


def olcutler(dog):
    """dog[k] = parça k+1'in doğruluğu."""
    d = np.array(dog)
    sonrasi, topar = [], []
    for j, k in enumerate(KAYMALAR):
        idx = k - 1                                       # parça k -> dog[k-1]
        once = d[idx - 5:idx].mean()
        bitis = (KAYMALAR[j + 1] - 1) if j + 1 < len(KAYMALAR) else len(d)
        sonrasi.append(d[idx:idx + 15].mean())
        hedef = once - 0.02
        ulasti = [p for p in range(idx, bitis) if d[p] >= hedef]
        topar.append((ulasti[0] - idx) if ulasti else (bitis - idx))
    return dict(ort_dogruluk=float(d.mean()), kayma_sonrasi_dog=float(np.mean(sonrasi)),
                toparlanma_parca=float(np.mean(topar)))


def main(a):
    import ortak
    from sklearn.preprocessing import StandardScaler
    from src.drift_engine import EarlyDriftDetector
    os.makedirs(CIKTI, exist_ok=True)
    X, ycok = ortak.oznitelik_ve_etiket()
    kos_yol, parca_yol = os.path.join(CIKTI, "hibrit_kosular.csv"), os.path.join(CIKTI, "hibrit_parca.csv")
    bitti = set()
    if os.path.exists(kos_yol):
        with open(kos_yol, encoding="utf-8") as f:
            bitti = {(r["senaryo"], int(r["tohum"]), r["strateji"]) for r in csv.DictReader(f)}
    fk = open(kos_yol, "a", newline="", encoding="utf-8")
    fp = open(parca_yol, "a", newline="", encoding="utf-8")
    wk = csv.DictWriter(fk, ["senaryo", "tohum", "L", "strateji", "ort_dogruluk", "kayma_sonrasi_dog",
                             "toparlanma_parca", "uyarlama_sayisi", "mmd_alarm_parcalari", "sure_s"])
    wp = csv.writer(fp)
    if not bitti:
        wk.writeheader()
        wp.writerow(["senaryo", "tohum", "L", "strateji", "parca", "dogruluk"])
    bas0 = time.time()
    for t in range(a.tohum):
        for sen in a.senaryolar:
            isler = [s for s in a.stratejiler if (sen, t, s) not in bitti]
            if not isler:
                continue
            akis = ortak.bizim_akis(sen, t, X, ycok)
            olc = StandardScaler().fit(akis.pencereler[0])
            P = [olc.transform(w) for w in akis.pencereler]
            Y = [np.asarray(b) for b in akis.ikili_etiket]
            det = EarlyDriftDetector(akis.pencereler[0], decision="permutation", random_state=t)
            mmd = [c for c in range(1, len(P)) if det.update(akis.pencereler[c])[1]]
            for L in a.gecikmeler:
                for s in isler:
                    bas = time.time()
                    dog, uy = calistir_strateji(s, P, Y, L, set(mmd), t)
                    m = olcutler(dog)
                    wk.writerow(dict(senaryo=sen, tohum=t, L=L, strateji=s, uyarlama_sayisi=uy,
                                     mmd_alarm_parcalari=" ".join(map(str, mmd)),
                                     sure_s=round(time.time() - bas, 2), **{k: round(v, 4) for k, v in m.items()}))
                    for c, v in enumerate(dog, 1):
                        wp.writerow([sen, t, L, s, c, round(v, 4)])
            fk.flush()
            fp.flush()
            print(f"[{time.strftime('%H:%M:%S')}] {sen:7s} tohum {t}  MMD alarmları {mmd}  "
                  f"({time.time() - bas0:.0f} s)", flush=True)
    fk.close()
    fp.close()
    ozet_ve_grafik()


def ozet_ve_grafik():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import pandas as pd
    k = pd.read_csv(os.path.join(CIKTI, "hibrit_kosular.csv"))
    oz = (k.groupby(["senaryo", "L", "strateji"])[["ort_dogruluk", "kayma_sonrasi_dog", "toparlanma_parca",
                                                    "uyarlama_sayisi"]].agg(["mean", "std"]).round(3))
    oz.columns = [f"{m}_{s}" for m, s in oz.columns]
    oz.insert(0, "tohum_sayisi", k.groupby(["senaryo", "L", "strateji"]).tohum.nunique())
    oz.to_csv(os.path.join(CIKTI, "hibrit_ozet.csv"))
    print(oz[["tohum_sayisi", "ort_dogruluk_mean", "kayma_sonrasi_dog_mean", "toparlanma_parca_mean",
              "uyarlama_sayisi_mean"]].to_string())
    p = pd.read_csv(os.path.join(CIKTI, "hibrit_parca.csv"))
    Ls = sorted(p.L.unique())
    fig, eks = plt.subplots(2, len(Ls), figsize=(6 * len(Ls), 7.5), sharey=True)
    renk = {"S0 sabit": "#A0AEC0", "S1 surekli": "#4A5568", "S2 DDM": "#B4530F", "S3 MMD-tampon": "#90CDF4",
            "S4 MMD-tampon-DWM": "#63B3ED", "S5 MMD-DWM-surekli": "#2B6CB0", "S6 DDM-DWM-surekli": "#F0A35E"}
    for i, sen in enumerate(["prior", "concept"]):
        for j, L in enumerate(Ls):
            ax = eks[i, j]
            alt = p[(p.senaryo == sen) & (p.L == L)]
            for s in STRATEJILER:
                g = alt[alt.strateji == s].groupby("parca").dogruluk.mean()
                ax.plot(g.index, g.values, lw=1.3, color=renk[s], label=s)
            for d in KAYMALAR:
                ax.axvline(d, color="grey", ls="--", lw=0.8)
            ax.set_title(f"{sen} · etiket gecikmesi L = {L}")
            ax.grid(alpha=0.3)
            if j == 0:
                ax.set_ylabel("doğruluk (parça başına, tohum ortalaması)")
            if i == 1:
                ax.set_xlabel("parça")
    eks[0, 0].legend(fontsize=8, loc="lower left")
    fig.suptitle("Hafta 9 — hibrit uyarlama: prequential doğruluk (kesikli çizgi = gerçek kayma)")
    fig.tight_layout()
    fig.savefig(os.path.join(CIKTI, "hibrit_dogruluk.png"), dpi=120)


if __name__ == "__main__":
    pr = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    pr.add_argument("--tohum", type=int, default=10)
    pr.add_argument("--senaryolar", nargs="+", default=["prior", "concept"])
    pr.add_argument("--gecikmeler", nargs="+", type=int, default=[500, 1000, 5000])
    pr.add_argument("--stratejiler", nargs="+", default=STRATEJILER)
    pr.add_argument("--ozet", action="store_true")
    a = pr.parse_args()
    if a.ozet:
        ozet_ve_grafik()
    else:
        main(a)
