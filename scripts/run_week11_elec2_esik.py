"""
Hafta 11 / T3 — ELEC2: anlamlılık testi yerine kalibre edilmiş ETKİ BÜYÜKLÜĞÜ eşiği
====================================================================================
Hafta 10 bulgusu: ELEC2 sürekli değiştiği için permütasyon testi 89 parçanın 88–89'unda alarm veriyor; bilinen tek
olay (örnek 17.424, Victoria verisi başlıyor) ardışık MMD² sıralamasında 89 geçişte 12. sırada.
Soru: Referanstan kalibre edilen bir MMD² eşiği alarm sayısını düşürüp olayı arka plandan ayırabilir mi?

Yöntem (önceden sabitlendi; olayı gördükten sonra seçilmedi):
  - İstatistik: her 500 örnekte, son W örnek ile ondan önceki W örnek arasındaki MMD² (γ önceki pencereden,
    medyan hilesi). W ∈ {500, 2000}. W = 500 → Hafta 10'daki ardışık parça MMD²'si ile aynı.
  - Kalibrasyon: iki penceresi de ilk 10.000 örnekte (≈ 7 hafta; olaydan önce) kalan değerler. Eşik =
    medyan + k · 1.4826 · MAD, k ∈ {3, 5, 7}. Tespit yalnızca 10.000. örnekten sonra.
  - Pencereler örtüştüğü için bir alarmdan sonra 2W örnek boyunca yeni alarm verilmez (tek değişimin tekrar sayılmaması).
Ölçütler: alarm sayısı (permütasyon testi: 88–89); olay [17.424, 17.424 + 2500] içinde yakalandı mı (standart tolerans) ve olaydan sonraki ilk alarmın gecikmesi
(tolerans uygulanmadan; W = 2000'de istatistiğin büyümesi için olaydan sonra ~W örnek gerekir);
olay penceresinin en büyük istatistiğinin tüm değerler içindeki sırası; etiketli DDM (L = 0, Hafta 10, 10 tohum)
alarmlarıyla ±5 parça uyumu.
Ölçekleme (StandardScaler) Hafta 10'daki gibi yalnızca ilk parçadan.

Çalıştırma (kod/ içinde, ana .venv): .venv\\Scripts\\python.exe scripts\\run_week11_elec2_esik.py
Çıktı: results/week11/elec2_esik_{ozet,istatistik}.csv, elec2_esik.png
"""
import os
import sys

import numpy as np
import pandas as pd

KOD = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, KOD)
sys.path.insert(0, os.path.dirname(__file__))
from run_elec2_experiment import PARCA, veri  # noqa: E402
from src.drift_engine import compute_mmd, median_heuristic_gamma  # noqa: E402

CIKTI = os.path.join(KOD, "results", "week11")
KALIBRASYON = 10_000
KLER = (3, 5, 7)
PENCERELER = (500, 2000)
MAX_DELAY = 2500


def istatistik(Z, W):
    s = []
    for e in range(2 * W, len(Z) + 1, PARCA):
        onceki, simdi = Z[e - 2 * W:e - W], Z[e - W:e]
        g = median_heuristic_gamma(onceki, random_state=0)
        s.append(dict(W=W, son_ornek=e - 1, mmd2=float(compute_mmd(onceki, simdi, gamma=g))))
    return pd.DataFrame(s)


def ddm_alarmlari():
    yol = os.path.join(KOD, "results", "week10", "elec2_kosular.csv")
    d = pd.read_csv(yol)
    d = d[d.dedektor == "DDM (etiketli, L=0)"]
    return [np.array([int(v) for v in str(r).split()]) if isinstance(r, str) else np.array([], int)
            for r in d.alarm_parcalari]


def main():
    os.makedirs(CIKTI, exist_ok=True)
    X, y, olay = veri()
    from sklearn.preprocessing import StandardScaler
    Z = StandardScaler().fit(X[:PARCA]).transform(X)
    ddm = ddm_alarmlari()
    tum, ozet = [], []
    for W in PENCERELER:
        s = istatistik(Z, W)
        kal = s[s.son_ornek < KALIBRASYON].mmd2
        med, mad = kal.median(), 1.4826 * (kal - kal.median()).abs().median()
        test = s[s.son_ornek >= KALIBRASYON].copy()
        olay_p = test[(test.son_ornek >= olay) & (test.son_ornek <= olay + 2 * W)]
        test["sira"] = test.mmd2.rank(ascending=False, method="min").astype(int)
        olay_sira = int(test.loc[olay_p.mmd2.idxmax(), "sira"])
        for k in KLER:
            esik = med + k * mad
            al, son = [], -10 ** 9
            for r in test.itertuples():
                if r.mmd2 > esik and r.son_ornek - son > 2 * W:
                    al.append(r.son_ornek)
                    son = r.son_ornek
            yak = [a for a in al if olay <= a <= olay + MAX_DELAY]
            ac = np.array([a // PARCA for a in al])
            uyum = np.mean([np.mean([np.min(np.abs(dd - c)) <= 5 for c in ac]) if len(ac) and len(dd) else np.nan
                            for dd in ddm])
            ozet.append(dict(W=W, k=k, kalibrasyon_n=len(kal), esik=round(esik, 5), alarm=len(al),
                             test_suresi_parca=len(test) if W == PARCA else round((len(Z) - KALIBRASYON) / PARCA),
                             olay_yakalandi=bool(yak), olay_gecikme_parca=round((yak[0] - olay) / PARCA, 2) if yak else None,
                             olaydan_sonraki_ilk_alarm_parca=round((min([x for x in al if x >= olay]) - olay) / PARCA, 2)
                             if any(x >= olay for x in al) else None,
                             olay_istatistik_sirasi=f"{olay_sira}/{len(test)}",
                             ddm_ile_uyum=round(float(uyum), 3), alarm_parcalari=" ".join(str(a // PARCA) for a in al)))
        s["esik_k3"], s["esik_k5"], s["esik_k7"] = [med + k * mad for k in KLER]
        tum.append(s)
    oz = pd.DataFrame(ozet)
    oz.to_csv(os.path.join(CIKTI, "elec2_esik_ozet.csv"), index=False)
    st = pd.concat(tum)
    st.to_csv(os.path.join(CIKTI, "elec2_esik_istatistik.csv"), index=False)
    print(f"Olay: örnek {olay} (parça {olay / PARCA:.2f}); kalibrasyon: ilk {KALIBRASYON} örnek")
    print(oz.drop(columns="alarm_parcalari").to_string(index=False))
    print(oz[["W", "k", "alarm_parcalari"]].to_string(index=False))
    grafik(st, olay)


def grafik(st, olay):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(len(PENCERELER), 1, figsize=(9, 5), sharex=True)
    for ax, W in zip(axs, PENCERELER):
        s = st[st.W == W]
        ax.plot(s.son_ornek / PARCA, s.mmd2, color="#257de0", lw=1.2, label=f"ardışık MMD² (W={W})")
        for k, ls in zip(KLER, ["-", "--", ":"]):
            ax.axhline(s[f"esik_k{k}"].iloc[0], color="#555555", lw=0.8, ls=ls, label=f"eşik k={k}")
        ax.axvline(olay / PARCA, color="#ec4647", lw=1, label="Victoria verisi başlıyor")
        ax.axvspan(0, KALIBRASYON / PARCA, color="#eeeeee", zorder=0, label="kalibrasyon")
        ax.set_ylabel("MMD²")
        ax.set_yscale("log")
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.legend(fontsize=7, frameon=False, ncol=3, loc="upper right")
    axs[-1].set_xlabel("parça (500 örnek ≈ 10.4 gün)")
    fig.tight_layout()
    fig.savefig(os.path.join(CIKTI, "elec2_esik.png"), dpi=130)


if __name__ == "__main__":
    main()
