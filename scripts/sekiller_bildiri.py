# -*- coding: utf-8 -*-
"""
Hafta 14 / A2–A3 — SİU 2027 bildirisinin figürleri (IEEE baskı ölçüsü)
=====================================================================
Çıktı: raporlar/siu2027/anonim/<ad>.{pdf,png}   (LaTeX'te PDF kullanılır; PNG önizleme ve Word içindir)

  sekil_yontem_bildiri    Yöntem şeması, tek sütun (A3)             — sayı içermez
  sekil_leadtime          Öne geçme süresi, 30 tohum (bildiri Şekil)  — results/hoca_sunucu/hoca_30tohum/C_lead_time_ham.csv
  sekil_hibrit            Uyarlama stratejileri, L = 5000, 10 tohum  — results/week09/hibrit_parca.csv
  sekil_ablasyon_bildiri  ResNet-18 ve ham piksel (yedek figür)      — results/hoca_sunucu/hoca_30tohum/week07/week07_drift_summary.csv

Kurallar (Hafta 14, A2): genişlik \\columnwidth = 3.5 inç, yazı tipi Times (IEEE metniyle aynı), en küçük yazı 7 pt,
yazı tipleri PDF'e gömülü (Type 42), renkler Okabe–Ito + her seri için ayrı işaretçi/çizgi biçimi (siyah-beyaz baskı).
Kullanım (kod/):  .venv\\Scripts\\python.exe scripts\\sekiller_bildiri.py [--sadece yontem,leadtime,hibrit,ablasyon] [--gri]
  --gri : ayrıca gri tonlamalı önizleme üretir (<ad>_gri.png), siyah-beyaz baskı kontrolü için.
"""
import argparse
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from scipy import stats

KOD = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
H30 = os.path.join(KOD, "results", "hoca_sunucu", "hoca_30tohum")
CIKTI = os.path.join(os.path.dirname(KOD), "raporlar", "siu2027", "anonim")

MAVI, TURUNCU, YESIL, MOR, SARI, ACMAVI, KIRMIZIMSI = "#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#882255"
GRI, KOYU = "#7A7A7A", "#222222"
plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"], "mathtext.fontset": "stix",
    "font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
    "legend.fontsize": 7, "axes.edgecolor": "#777777", "axes.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
    "grid.color": "#E3E3E3", "grid.linewidth": 0.5, "axes.axisbelow": True,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.02, "pdf.fonttype": 42, "ps.fonttype": 42,
})
TEK = 3.5          # IEEE konferans sütun genişliği (inç)
GRI_ONIZLEME = False


def kaydet(fig, ad):
    os.makedirs(CIKTI, exist_ok=True)
    for uz in ("pdf", "png"):
        fig.savefig(os.path.join(CIKTI, f"{ad}.{uz}"), dpi=600 if uz == "png" else None)
    if GRI_ONIZLEME:
        from PIL import Image
        Image.open(os.path.join(CIKTI, f"{ad}.png")).convert("L").save(os.path.join(CIKTI, f"{ad}_gri.png"))
    plt.close(fig)
    print("  ->", ad)


# --------------------------------------------------------------------------------------------- #
# A3 — Yöntem şeması (tek sütun)
# --------------------------------------------------------------------------------------------- #
def kutu(ax, x, y, w, h, metin, fc, ec, kalin=False, boyut=7.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.06", fc=fc, ec=ec, lw=0.8))
    ax.text(x + w / 2, y + h / 2, metin, ha="center", va="center", fontsize=boyut, color=KOYU,
            fontweight="bold" if kalin else "normal", linespacing=1.15)


def ok(ax, p1, p2, renk=GRI, ls="-", stil="-|>"):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle=stil, mutation_scale=7, color=renk, lw=0.8, linestyle=ls,
                                 shrinkA=0, shrinkB=0))


def yontem():
    fig, ax = plt.subplots(figsize=(TEK, 1.9))
    ax.set_xlim(0, 10); ax.set_ylim(0, 5.15); ax.axis("off")
    ust, alt, h, w = 3.05, 0.55, 1.45, 2.62
    xs = (1.5, 4.43, 7.36)
    kutu(ax, 0.0, alt, 1.12, ust + h - alt, "Görsel\nakış\n\n500 /\nparça", "#F2F2F2", "#888888")
    ust_m = ["ResNet-18\n(dondurulmuş)\n512-B gömme", "MMD$^2$ +\npermütasyon\n($\\alpha$ = 0.01)", "Erken uyarı\n(etiketsiz)"]
    alt_m = ["Sınıflandırıcı\n(tahmin)", "Gecikmeli etiket\n($L$ örnek)\n+ DDM", "Geç alarm\n(etiket gelince)"]
    for k, x in enumerate(xs):
        son = k == 2
        kutu(ax, x, ust, w, h, ust_m[k], "#CFE6F5" if son else "#DCEBF7", MAVI, kalin=son)
        kutu(ax, x, alt, w, h, alt_m[k], "#F8D3BF" if son else "#FBE3D6", TURUNCU, kalin=son)
    for y, r in ((ust + h / 2, MAVI), (alt + h / 2, TURUNCU)):
        ok(ax, (1.12, y), (xs[0], y), r)
        ok(ax, (xs[0] + w, y), (xs[1], y), r)
        ok(ax, (xs[1] + w, y), (xs[2], y), r)
    x = xs[2] + w / 2
    ok(ax, (x, alt + h + 0.04), (x, ust - 0.04), KOYU, stil="<|-|>")
    ax.text(x - 0.15, (alt + h + ust) / 2, "öne geçme", fontsize=7.5, va="center", ha="right", style="italic", color=KOYU)
    ax.text(xs[1] + w / 2, ust + h + 0.1, "Etiketsiz yol (önerilen)", fontsize=7.5, ha="center", va="bottom", color=MAVI)
    ax.text(xs[1] + w / 2, alt - 0.1, "Etiketli taban çizgisi", fontsize=7.5, ha="center", va="top", color=TURUNCU)
    kaydet(fig, "sekil_yontem_bildiri")


# --------------------------------------------------------------------------------------------- #
# A2 — Öne geçme süresi (bildirinin ana şekli)
# --------------------------------------------------------------------------------------------- #
DED = [("ADWIN", MAVI, "o", "-"), ("DDM", TURUNCU, "s", (0, (6, 1.6))), ("EDDM", YESIL, "^", "--"), ("HDDM_A", SARI, "D", "-."),
       ("HDDM_W", MOR, "v", ":"), ("RDDM", KOYU, "P", "--"), ("STEPD", ACMAVI, "X", "-.")]


def leadtime():
    d = pd.read_csv(os.path.join(H30, "C_lead_time_ham.csv"))
    d = d[(d.senaryo == "prior") & (d.bizim == "MMD-permutasyon")].copy()
    d["lead"] = d.lead_ornek / 500
    Ls = sorted(d.gecikme.unique())
    fig, ax = plt.subplots(figsize=(TEK, 2.3))
    ax.axhline(0, color="#555555", lw=0.7, zorder=1)
    ax.grid(axis="y")
    for k, (m, renk, isr, ls) in enumerate(DED):
        ort, h = [], []
        for L in Ls:
            x = d[(d.moa == m) & (d.gecikme == L)].lead.dropna().to_numpy()
            ort.append(x.mean()); h.append(stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x)))
        xs = np.arange(len(Ls)) + (k - 3) * 0.055
        ax.errorbar(xs, ort, yerr=h, color=renk, marker=isr, ms=3.6, lw=1.0, ls=ls, elinewidth=0.6, capsize=1.3,
                    mec="white", mew=0.4, zorder=3, label=m.replace("_", "$_\\mathrm{") + "}$" if "_" in m else m)
    ax.set_xticks(range(len(Ls)), [str(L) for L in Ls])
    ax.set_xlim(-0.35, len(Ls) - 0.65)
    ax.set_xlabel("Etiket gecikmesi $L$ (örnek)")
    ax.set_ylabel("Öne geçme (parça)")
    ax.text(len(Ls) - 0.68, -0.3, "0 altı: etiketli dedektör önde", fontsize=7, color="#555555", ha="right", va="top")
    ax.legend(ncol=4, loc="upper left", bbox_to_anchor=(0, 1.04), handlelength=2.2, columnspacing=0.9, borderaxespad=0)
    ax.set_ylim(-1.0, 12.8)
    kaydet(fig, "sekil_leadtime")


# --------------------------------------------------------------------------------------------- #
# A2 — Uyarlama stratejileri (L = 5000)
# --------------------------------------------------------------------------------------------- #
STR = [("S0 sabit", "Güncellemesiz", GRI, ":", 1.0), ("S1 surekli", "Sürekli öğrenme", KOYU, "-", 1.0),
       ("S2 DDM", "DDM tetikli", TURUNCU, "--", 1.0), ("S5 MMD-DWM-surekli", "MMD tetikli + DWM", MAVI, "-", 1.3)]


def hibrit():
    d = pd.read_csv(os.path.join(KOD, "results", "week09", "hibrit_parca.csv"))
    d = d[d.L == 5000]
    nt = d.tohum.nunique()
    fig, axs = plt.subplots(2, 1, figsize=(TEK, 2.75), sharex=True)
    for ax, (sen, baslik) in zip(axs, [("prior", "(a) Girdi dağılımı kayıyor (prior)"),
                                       ("concept", "(b) Yalnızca etiket kuralı kayıyor (concept)")]):
        for s, ad, renk, ls, lw in STR:
            g = d[(d.senaryo == sen) & (d.strateji == s)].groupby("parca").dogruluk.mean()
            ax.plot(g.index, g.values, color=renk, ls=ls, lw=lw, label=ad)
        for k in (20, 40, 60, 80):
            ax.axvline(k, color="#999999", lw=0.5, ls=(0, (2, 2)), zorder=0)
        ax.set_title(baslik, loc="left", pad=2)
        ax.set_ylabel("Doğruluk"); ax.set_ylim(0.5, 0.92); ax.grid(axis="y")
    axs[1].set_xlabel("Parça (500 görsel)")
    axs[1].set_xlim(0, 100)
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, ncol=4, loc="upper center", bbox_to_anchor=(0.53, 1.06), handlelength=2.0, columnspacing=0.8)
    fig.tight_layout(h_pad=0.6)
    print(f"     ({nt} tohum)")
    kaydet(fig, "sekil_hibrit")


# --------------------------------------------------------------------------------------------- #
# Yedek — ablasyon (yer açılırsa)
# --------------------------------------------------------------------------------------------- #
def ablasyon():
    s = pd.read_csv(os.path.join(H30, "week07", "week07_drift_summary.csv"), header=[0, 1], index_col=[0, 1, 2])
    fig, (a, b) = plt.subplots(1, 2, figsize=(TEK, 1.55))
    gen = 0.36
    for i, (karar, ad) in enumerate([("permutation", "Permütasyon"), ("adwin_cluster", "Bölge-ADWIN")]):
        for j, (uzay, renk, hat, et) in enumerate([("resnet", MAVI, None, "ResNet-18 gömmesi"),
                                                   ("pixel", "#BBBBBB", "////", "Ham piksel")]):
            r = s.loc[("prior", uzay, karar)]
            x = i + (j - 0.5) * gen
            oran = r[("detected", "mean")] / 4
            a.bar(x, oran, gen * 0.92, color=renk, hatch=hat, ec="white" if hat is None else "#666666", lw=0.4,
                  label=et if i == 0 else None)
            a.text(x, oran + 0.03, f"%{oran * 100:.1f}", ha="center", fontsize=7)
            gc = r[("mean_delay_chunks", "mean")]
            b.bar(x, gc, gen * 0.92, color=renk, hatch=hat, ec="white" if hat is None else "#666666", lw=0.4)
            b.text(x, gc + 0.2, f"{gc:.2f}", ha="center", fontsize=7)
        for ax_ in (a, b):
            ax_.set_xticks([0, 1], ["Permütasyon", "Bölge-ADWIN"])
    a.set_ylim(0, 1.18); a.set_yticks([0, 0.5, 1]); a.set_ylabel("Tespit oranı"); a.grid(axis="y")
    b.set_ylabel("Gecikme (parça)"); b.grid(axis="y"); b.set_ylim(0, b.get_ylim()[1] * 1.15)
    h, l = a.get_legend_handles_labels()
    fig.tight_layout(rect=(0, 0, 1, 0.86), w_pad=1.0)
    fig.legend(h, l, loc="upper center", ncol=2)
    kaydet(fig, "sekil_ablasyon_bildiri")


FIGURLER = {"yontem": yontem, "leadtime": leadtime, "hibrit": hibrit, "ablasyon": ablasyon}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sadece", default="")
    ap.add_argument("--gri", action="store_true")
    a = ap.parse_args()
    GRI_ONIZLEME = a.gri
    for ad in [s for s in a.sadece.split(",") if s] or list(FIGURLER):
        print(ad)
        FIGURLER[ad]()
