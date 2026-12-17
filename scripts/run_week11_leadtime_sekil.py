"""
Hafta 11 / T2 — Şekil 2: etiketsiz MMD-permütasyonun etiketli MOA dedektörlerine göre öne geçme süresi
=======================================================================================================
Girdi : results/hoca_sunucu/hoca_30tohum/C_lead_time_ham.csv (S1, 30 tohum, prior)
Çıktı : results/week11/sekil_leadtime_h11.{png,pdf} (arşiv) + results/week11/leadtime_ozet.csv
Öne geçme = (t_MOA − t_bizim) / 500 parça; her iki dedektörün de yakaladığı kaymalar; %95 GA kayma olayı başına (t).
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

KOD = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
GIRDI = os.path.join(KOD, "results", "hoca_sunucu", "hoca_30tohum", "C_lead_time_ham.csv")
# Hafta 14: bildiri figürü artık scripts/sekiller_bildiri.py ile (IEEE ölçüsü) üretiliyor; bu betiğin figürü yalnız arşiv.
SEKIL = os.path.join(KOD, "results", "week11", "sekil_leadtime_h11")
OZET = os.path.join(KOD, "results", "week11", "leadtime_ozet.csv")

RENK = {"ADWIN": "#257de0", "DDM": "#f47230", "EDDM": "#00b894", "HDDM_A": "#f2a600",
        "HDDM_W": "#ee7fac", "RDDM": "#008a17", "STEPD": "#6a4ce2"}
ISARET = {"ADWIN": "o", "DDM": "s", "EDDM": "^", "HDDM_A": "D", "HDDM_W": "v", "RDDM": "P", "STEPD": "X"}

d = pd.read_csv(GIRDI)
d = d[(d.senaryo == "prior") & (d.bizim == "MMD-permutasyon")].copy()
d["lead"] = d.lead_ornek / 500
rows = []
for (moa, L), g in d.groupby(["moa", "gecikme"]):
    x = g.lead.dropna().to_numpy()
    h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    rows.append(dict(moa=moa, L=L, ort=x.mean(), alt=x.mean() - h, ust=x.mean() + h, n=len(x)))
oz = pd.DataFrame(rows)
os.makedirs(os.path.dirname(OZET), exist_ok=True)
oz.round(3).to_csv(OZET, index=False)

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.edgecolor": "#888888",
                     "axes.linewidth": 0.6, "xtick.color": "#444444", "ytick.color": "#444444"})
fig, ax = plt.subplots(figsize=(3.5, 2.5), dpi=300)
Ls = sorted(oz.L.unique())
xpos = {L: i for i, L in enumerate(Ls)}          # eşit aralıklı kategorik eksen (1, 500, 1000, 5000)
ax.axhline(0, color="#555555", lw=0.8, zorder=1)
ax.grid(axis="y", color="#e6e6e6", lw=0.5, zorder=0)
for moa in RENK:
    g = oz[oz.moa == moa].sort_values("L")
    x = [xpos[L] + (list(RENK).index(moa) - 3) * 0.06 for L in g.L]   # GA çubukları çakışmasın
    ax.errorbar(x, g.ort, yerr=[g.ort - g.alt, g.ust - g.ort], color=RENK[moa], marker=ISARET[moa], ms=4,
                lw=1.4, elinewidth=0.8, capsize=1.5, mec="white", mew=0.5, zorder=3, label=moa)
ax.set_xticks(range(len(Ls)), [f"{L}" for L in Ls])
ax.set_xlim(-0.35, len(Ls) - 1 + 0.35)
ax.set_xlabel("Etiket gecikmesi L (örnek)")
ax.set_ylabel("Öne geçme (parça)")
ax.text(len(Ls) - 1 + 0.3, -0.35, "0 altı: etiketli dedektör önde", fontsize=5.5, color="#666666", va="top", ha="right")
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.legend(ncol=4, fontsize=5.5, frameon=False, loc="upper left", bbox_to_anchor=(0, 1.02), handlelength=1.6,
          columnspacing=0.8)
fig.tight_layout(pad=0.3)
for uz in ("png", "pdf"):
    fig.savefig(f"{SEKIL}.{uz}", bbox_inches="tight")
print(oz[oz.L.isin([1, 5000])].round(2).to_string(index=False))
print("yazıldı:", SEKIL + ".png/.pdf", OZET)
