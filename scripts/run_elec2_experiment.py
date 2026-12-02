"""
Hafta 10 — G3: ELEC2 gerçek dünya veri seti (Harries, 1999; Yeni Güney Galler elektrik piyasası)
================================================================================================
Soru (TÜBİTAK AS3): Etiketsiz MMD erken uyarısı, görsel olmayan gerçek bir tablo akışında da çalışıyor mu?

Veri: river.datasets.Elec2 (45.312 örnek, 30 dakikada bir; etiket UP/DOWN = fiyat, son 24 saatin ortalamasından
yüksek mi). Özellikler: day, period, nswprice, nswdemand, vicprice, vicdemand, transfer ('date' zamanın kendisi
olduğu için dışarıda). Ölçekleme yalnızca referans parçadan.

Yer gerçeği sorunu: ELEC2'de kayma zamanları bilinmiyor. Tek kesin olay veride görülüyor:
  - Örnek 17.424'e kadar vicprice, vicdemand ve transfer SABİT (Victoria verisi yok; doldurulmuş değer).
    17.424'ten sonra gerçek değerler başlıyor → kesin bir P(X) değişimi (veri toplama olayı).
Bu yüzden üç ölçüt raporlanır:
  1) OLAY: 17.424 olayını kaç parça sonra yakaladı (Cerqueira değerlendirmesi, tek olay, max_delay 2500)
  2) ALARM SAYISI ve konumları (yer gerçeği olmadığı için yalnızca betimsel)
  3) UYUM: etiketsiz alarmların ne kadarını etiketli DDM (L = 0) ±5 parça içinde doğruluyor; DDM'den kaç parça önce
  4) ETKİ BÜYÜKLÜĞÜ: ardışık parçalar arası MMD²; olay parçasının arka plan dalgalanması içindeki sırası
Karşılaştırma: aynı akışta çevrimiçi lojistik regresyon + DDM, etiket gecikmesi L ∈ {0, 500, 5000}
(demo/demo_erken_uyari.py'deki GecikmeliDDM; alarmda model son 500 etiketli örnekle yeniden kurulur).
Parça = 500 örnek (CIFAR deneyleriyle aynı) → 90 parça. 10 tohum (MMD permütasyonu ve K-Means rastgeleliği).

Çalıştırma (kod/ içinde, ana .venv):  .venv\\Scripts\\python.exe scripts\\run_elec2_experiment.py --tohum 10
Çıktı: results/week10/elec2_kosular.csv, elec2_ozet.csv, elec2_zaman.png
"""

import argparse
import os
import sys
import time

import numpy as np

KOD = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, KOD)
sys.path.insert(0, os.path.join(KOD, "dis_testler"))
sys.path.insert(0, os.path.join(KOD, "demo"))
CIKTI = os.path.join(KOD, "results", "week10")
PARCA = 500
OZELLIK = ["day", "period", "nswprice", "nswdemand", "vicprice", "vicdemand", "transfer"]


def veri():
    import pandas as pd
    from river import datasets
    d = datasets.Elec2()
    df = pd.read_csv(d.path)
    n = (len(df) // PARCA) * PARCA
    df = df.iloc[:n]
    X = df[OZELLIK].to_numpy(np.float64)
    y = (df["class"] == "UP").astype(int).to_numpy()
    olay = int((df["vicprice"] != df["vicprice"].iloc[0]).idxmax())
    return X, y, olay


def main(a):
    import pandas as pd
    import ortak
    from demo_erken_uyari import GecikmeliDDM
    from sklearn.preprocessing import StandardScaler
    from src.drift_engine import EarlyDriftDetector
    os.makedirs(CIKTI, exist_ok=True)
    X, y, olay = veri()
    olc = StandardScaler().fit(X[:PARCA])
    Z = olc.transform(X)
    pencereler = [Z[i:i + PARCA] for i in range(0, len(Z), PARCA)]
    etiket = [y[i:i + PARCA] for i in range(0, len(y), PARCA)]
    akis = ortak.Akis(ad="elec2", pencereler=pencereler, gercek=[(olay, olay)], gercek_parca=[olay // PARCA])
    print(f"ELEC2: {len(Z)} örnek, {len(pencereler)} parça; Victoria verisi başlangıcı = örnek {olay} "
          f"(parça {olay / PARCA:.2f})", flush=True)

    satir = []
    for t in range(a.tohum):
        bas = time.time()
        sonuc = {}
        for ded, ayar in [("BİZİM MMD-permutasyon", dict(decision="permutation")),
                          ("BİZİM MMD-ADWIN-bolge", dict(decision="adwin", adwin_signal="cluster"))]:
            det = EarlyDriftDetector(pencereler[0], random_state=t, **ayar)
            al = []
            for c in range(1, len(pencereler)):
                if det.update(pencereler[c])[1]:
                    al.append(c * PARCA + int(det.last_alarm_offset))
            sonuc[ded] = al
        for L in a.gecikmeler:
            dd = GecikmeliDDM(L, pencereler[0], etiket[0], t)
            for c in range(1, len(pencereler)):
                dd.parca(c * PARCA, pencereler[c], etiket[c])
            sonuc[f"DDM (etiketli, L={L})"] = [v for v in dd.alarmlar if v < len(Z)]
        ref = sonuc[f"DDM (etiketli, L={a.gecikmeler[0]})"]
        for ded, al in sonuc.items():
            m = ortak.degerlendir(al, akis, 2500)
            uyum, onde = _uyum(al, ref) if not ded.startswith("DDM") else (np.nan, np.nan)
            satir.append(dict(tohum=t, dedektor=ded, olay_yakalandi=m["episode_recall"], olay_gecikme_parca=m["mdt_parca"],
                              toplam_alarm=len(al), ddm_ile_dogrulanan_oran=uyum, ddm_den_once_parca=onde,
                              alarm_parcalari=" ".join(str(v // PARCA) for v in al)))
        print(f"[{time.strftime('%H:%M:%S')}] tohum {t}: " + ", ".join(f"{k.split(' (')[0][:14]} {len(v)}"
                                                                        for k, v in sonuc.items()) +
              f" ({time.time() - bas:.0f} s)", flush=True)
    d = pd.DataFrame(satir)
    d.to_csv(os.path.join(CIKTI, "elec2_kosular.csv"), index=False)
    oz = d.groupby("dedektor", sort=False)[["olay_yakalandi", "olay_gecikme_parca", "toplam_alarm",
                                            "ddm_ile_dogrulanan_oran", "ddm_den_once_parca"]].mean().round(3)
    oz.insert(0, "tohum", d.groupby("dedektor", sort=False).tohum.nunique())
    oz.to_csv(os.path.join(CIKTI, "elec2_ozet.csv"))
    print(oz.to_string())
    etki = etki_buyuklugu(pencereler, olay)
    grafik(d, X, y, olay, etki)


def etki_buyuklugu(pencereler, olay):
    """
    4) ETKİ BÜYÜKLÜĞÜ: ELEC2 her 10 günde değiştiği için anlamlılık testi neredeyse her parçada alarm verir.
    Gerçek olayın arka plan dalgalanmasından ayrışıp ayrışmadığını görmek için ardışık parçalar arasındaki
    MMD² (gamma önceki parçadan, medyan hilesi) hesaplanır ve olay parçasının sırası raporlanır.
    """
    import pandas as pd
    from src.drift_engine import compute_mmd, median_heuristic_gamma
    sk = []
    for c in range(1, len(pencereler)):
        g = median_heuristic_gamma(pencereler[c - 1], random_state=0)
        sk.append(dict(parca=c, mmd2_ardisik=float(compute_mmd(pencereler[c - 1], pencereler[c], gamma=g))))
    e = pd.DataFrame(sk)
    e["sira"] = e.mmd2_ardisik.rank(ascending=False).astype(int)
    e["z"] = (e.mmd2_ardisik - e.mmd2_ardisik.median()) / (1.4826 * (e.mmd2_ardisik - e.mmd2_ardisik.median()).abs().median())
    e.to_csv(os.path.join(CIKTI, "elec2_etki_buyuklugu.csv"), index=False)
    oc = olay // PARCA
    print(f"\nEtki büyüklüğü (ardışık MMD², {len(e)} parça geçişi): olay parçaları {oc} ve {oc + 1}")
    print(e[e.parca.isin([oc, oc + 1])].round(4).to_string(index=False))
    print("En büyük 5 geçiş:\n" + e.nlargest(5, "mmd2_ardisik").round(4).to_string(index=False))
    return e


def _uyum(al, ref, pencere=5):
    """Etiketsiz alarmların, etiketli DDM alarmlarıyla ±pencere parça içinde eşleşme oranı ve ortalama öne geçme."""
    if not al:
        return np.nan, np.nan
    rc = np.array([v // PARCA for v in ref])
    eslesen, onde = 0, []
    for v in al:
        c = v // PARCA
        if len(rc) and np.min(np.abs(rc - c)) <= pencere:
            eslesen += 1
            yakin = rc[np.argmin(np.abs(rc - c))]
            onde.append(yakin - c)
    return eslesen / len(al), (float(np.mean(onde)) if onde else np.nan)


def grafik(d, X, y, olay, etki=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, (ax1, ax3, ax2) = plt.subplots(3, 1, figsize=(14, 8.5), sharex=True,
                                        gridspec_kw={"height_ratios": [1, 0.8, 1.3]})
    if etki is not None:
        ax3.bar(etki.parca, etki.mmd2_ardisik, color="#2B6CB0", width=0.8)
        ax3.axvline(olay / PARCA, color="k", ls="--", lw=1)
        ax3.set_ylabel("ardışık MMD²")
        ax3.set_title("Etki büyüklüğü: parça c ile c−1 arasındaki MMD²", fontsize=9, loc="left")
    n = len(X) // PARCA
    c = np.arange(n)
    ax1.plot(c, [X[i * PARCA:(i + 1) * PARCA, 2].mean() for i in c], label="nswprice (parça ort.)", color="#2B6CB0")
    ax1.plot(c, [X[i * PARCA:(i + 1) * PARCA, 4].mean() for i in c], label="vicprice (parça ort.)", color="#B4530F")
    ax1.plot(c, [y[i * PARCA:(i + 1) * PARCA].mean() for i in c], label="UP oranı", color="#4A5568", lw=0.8)
    ax1.axvline(olay / PARCA, color="k", ls="--", lw=1)
    ax1.text(olay / PARCA + 0.5, ax1.get_ylim()[1] * 0.9, "Victoria verisi başlıyor", fontsize=8)
    ax1.legend(fontsize=8, loc="upper right")
    ax1.set_title("ELEC2 — özellikler ve alarmlar (tohum 0)")
    t0 = d[d.tohum == 0]
    for k, r in enumerate(t0.itertuples()):
        al = [int(v) for v in str(r.alarm_parcalari).split()] if isinstance(r.alarm_parcalari, str) else []
        ax2.scatter(al, [k] * len(al), s=28, marker="v" if r.dedektor.startswith("BİZİM") else "s",
                    color="#2B6CB0" if r.dedektor.startswith("BİZİM") else "#B4530F")
    ax2.set_yticks(range(len(t0)), t0.dedektor.tolist(), fontsize=8)
    ax2.axvline(olay / PARCA, color="k", ls="--", lw=1)
    ax2.set_xlabel("parça (500 örnek ≈ 10.4 gün)")
    ax2.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(CIKTI, "elec2_zaman.png"), dpi=120)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--tohum", type=int, default=10)
    p.add_argument("--gecikmeler", type=int, nargs="+", default=[0, 500, 5000])
    main(p.parse_args())
