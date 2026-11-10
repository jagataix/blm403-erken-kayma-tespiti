"""
Test I — steverab/failing-loudly + modestyachts/CIFAR-10.1: görüntü kaymaları ve doğal kayma
==========================================================================================
Soru: Yöntemimiz yalnızca sınıf oranı (prior) kaymasında değil, GÖRÜNTÜNÜN KENDİSİNİN değiştiği
kaymalarda da (gürültü, geometrik bozulma, sınıf kaybı, yeni toplanmış veri) çalışıyor mu?
Derin temsil ham piksele göre ne kazandırıyor?

Protokol: Rabanser, Günnemann ve Lipton (NeurIPS 2019) "Failing Loudly" deney düzeneği.
  - Her koşuda CIFAR-10 test kümesi (10.000) rastgele ikiye bölünür: referans temiz yarıdan, hedef diğer
    yarının kaymış hâlinden (sabit bölme, kayma yokken de havuz farkından alarm üretiyordu)
  - Kayma türleri repodaki shift_applicator.py'den: Gauss gürültüsü (küçük/orta/büyük × δ = 0.1/0.5/1.0),
    görüntü dönüşümü (küçük/orta/büyük × δ), sınıf 0'ın kısmi/tam çıkarılması (ko), ve ek olarak
    CIFAR-10.1 v6 (Recht ve ark., ICML 2019; aynı sınıflar, yeni toplanmış görseller)
  - "rand": kayma yok (I. tip hata kontrolü)
  - Hedef örneklem boyutu n ∈ {10, 20, 50, 100, 200, 500, 1000}; referans 1000 temiz örnek
  - Her (kayma, n) için `--tekrar` rastgele koşu; ölçüt = tespit oranı (güç), α = 0.05 (makaledeki gibi)
Dedektörler:
  BİZİM MMD-permütasyon (ResNet-18)   : drift_engine.mmd_permutation_test, γ referanstan (medyan hilesi), B=200
  BİZİM MMD-permütasyon (ham piksel)  : aynı test, 16x16x3 ortalama havuzlanmış piksel (768 boyut) — ablasyon
  alibi KSDrift (ResNet-18)          : boyut başına KS + Bonferroni (makalede en iyi sonuç veren yol)
  alibi LSDDDrift (ResNet-18)        : en küçük kareler yoğunluk farkı

Önce: ana .venv ile  dis_testler/hazirla_I_gommeler.py  (GPU, ~5 dk)
Ortam: C:\\Users\\cagat\\.venvs\\blm403_ek
Çıktılar: I_fl_kosular.csv, I_fl_ozet.csv, I_fl_grafik.png
"""

import argparse
import os
import sys
import time
import warnings
from math import ceil

sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import pandas as pd

import ortak
from src.drift_engine import median_heuristic_gamma, mmd_permutation_test

warnings.filterwarnings("ignore")
VERI = os.path.join(ortak.KOD, "data", "failing_loudly")
BOYUTLAR = (10, 20, 50, 100, 200, 500, 1000)
KAYMALAR = (["rand"]
            + [f"gn_{b}_{d}" for b in ("small", "medium", "large") for d in (0.1, 0.5, 1.0)]
            + [f"img_{b}_{d}" for b in ("small", "medium", "large") for d in (0.1, 0.5, 1.0)]
            + [f"ko_{d}" for d in (0.1, 0.5, 1.0)]
            + ["cifar10.1"])


def yukle(ad):
    g = np.load(os.path.join(VERI, f"gomme_{ad}.npy")).astype(np.float32)
    p = np.load(os.path.join(VERI, f"piksel_{ad}.npy")).astype(np.float32) / 255.0
    e = np.load(os.path.join(VERI, f"etiket_{ad}.npy"))
    return g, p, e


def knockout(idx, y, cl, delta):
    """data_utils.knockout_shift ile aynı: sınıf cl'nin ilk ceil(δ·n) (çift) örneğini çıkar."""
    sil = np.where(y == cl)[0]
    son = ceil(delta * len(sil))
    son += son % 2
    return np.delete(idx, sil[:son])


def hedef_indisleri(kayma, B, y, rng, n):
    """Hedef örneklemi: hedef yarısı B'den (kayma türüne göre süzülerek) n görsel; dizi adı ve indisler."""
    if kayma == "cifar10.1":
        return "cifar10.1", None
    havuz = B
    if kayma.startswith("ko_"):
        havuz = knockout(B, y[B], 0, float(kayma.split("_")[1]))
    dizi = "temiz" if (kayma == "rand" or kayma.startswith("ko_")) else kayma
    return dizi, rng.choice(havuz, n, replace=False)


def calistir(args):
    from alibi_detect.cd import KSDrift, LSDDDrift
    import torch
    torch.set_num_threads(max(1, (os.cpu_count() or 4) - 2))

    gerekli = ["temiz"] + [k for k in KAYMALAR if k != "rand" and not k.startswith("ko_")]
    eksik = [a for a in gerekli if not os.path.exists(os.path.join(VERI, f"gomme_{a}.npy"))]
    if eksik:
        sys.exit(f"Gömmeler eksik: {eksik}. Önce ana .venv ile: python dis_testler/hazirla_I_gommeler.py")
    veriler = {a: yukle(a) for a in gerekli}
    tg, tp, ty = veriler["temiz"]
    N = len(tg)
    satirlar = []
    bas0 = time.time()
    for kayma in args.kaymalar:
        for n in args.boyutlar:
            for r in range(args.tekrar):
                rng = np.random.default_rng(10_000 * r + n)
                # Her koşuda yeni rastgele kaynak/hedef bölmesi (sonlu havuz yanlılığını önler)
                sira = rng.permutation(N)
                A, B = sira[: N // 2], sira[N // 2:]
                ri = rng.choice(A, args.n_ref, replace=False)
                dizi, hi = hedef_indisleri(kayma, B, ty, rng, n)
                hg, hp, _ = veriler[dizi]
                if hi is None:                       # CIFAR-10.1: ayrı veri seti
                    if n > len(hg):
                        continue
                    hi = rng.choice(len(hg), n, replace=False)
                ref_g, hed_g, ref_p, hed_p = tg[ri], hg[hi], tp[ri], hp[hi]
                sonuc = {}
                for ad, (R, T) in {"BİZİM MMD-permütasyon (ResNet-18)": (ref_g, hed_g),
                                   "BİZİM MMD-permütasyon (ham piksel)": (ref_p, hed_p)}.items():
                    gam = median_heuristic_gamma(R, random_state=r)
                    _, pv = mmd_permutation_test(R, T, gamma=gam, n_permutations=args.B, random_state=r)
                    sonuc[ad] = pv
                sonuc["alibi KSDrift (ResNet-18)"] = float(
                    KSDrift(ref_g, p_val=args.alfa, correction="bonferroni").predict(hed_g)["data"]["p_val"].min()
                    * ref_g.shape[1])
                torch.manual_seed(r)
                sonuc["alibi LSDDDrift (ResNet-18)"] = float(
                    LSDDDrift(ref_g, backend="pytorch", p_val=args.alfa, n_permutations=args.B,
                              device="cpu").predict(hed_g)["data"]["p_val"])
                for ad, pv in sonuc.items():
                    satirlar.append(dict(kayma=kayma, n=n, tekrar=r, dedektor=ad, p=min(pv, 1.0),
                                         tespit=int(pv < args.alfa)))
        guc = pd.DataFrame([s for s in satirlar if s["kayma"] == kayma]).groupby(["dedektor", "n"]).tespit.mean().unstack()
        ortak.log(f"[I] {kayma:18s} ({time.time() - bas0:.0f} s)\n{guc.round(2).to_string()}")

    df = pd.DataFrame(satirlar)
    klasor = ortak.sonuc_klasoru()
    df.to_csv(os.path.join(klasor, "I_fl_kosular.csv"), index=False)
    df["aile"] = df.kayma.str.extract(r"^(rand|gn|img|ko|cifar10\.1)")[0]
    ozet = df.groupby(["kayma", "dedektor", "n"]).tespit.mean().unstack("n").round(3)
    ozet.to_csv(os.path.join(klasor, "I_fl_ozet.csv"))
    aile = df.groupby(["aile", "dedektor", "n"]).tespit.mean().unstack("n").round(3)
    aile.to_csv(os.path.join(klasor, "I_fl_aile_ozet.csv"))
    ortak.log("Aile bazında tespit oranı (kaymalar üzerinden ortalama):\n" + aile.to_string())
    grafik(df, os.path.join(klasor, "I_fl_grafik.png"))


def grafik(df, yol):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    aileler = [("rand", "Kayma yok (I. tip hata)"), ("gn", "Gauss gürültüsü"), ("img", "Görüntü dönüşümü"),
               ("ko", "Sınıf çıkarma"), ("cifar10.1", "CIFAR-10.1 (doğal)")]
    renk = {"BİZİM MMD-permütasyon (ResNet-18)": "#2B6CB0", "BİZİM MMD-permütasyon (ham piksel)": "#90CDF4",
            "alibi KSDrift (ResNet-18)": "#B4530F", "alibi LSDDDrift (ResNet-18)": "#F0A35E"}
    fig, eks = plt.subplots(1, len(aileler), figsize=(22, 4.6), sharey=True)
    for ax, (a, baslik) in zip(eks, aileler):
        alt = df[df.aile == a]
        for ded, g in alt.groupby("dedektor"):
            s = g.groupby("n").tespit.mean()
            ax.plot(s.index, s.values, marker="o", label=ded, color=renk.get(ded))
        ax.set_xscale("log")
        ax.set_title(baslik)
        ax.set_xlabel("hedef örneklem boyutu n")
        ax.axhline(0.05, color="grey", ls=":", lw=1)
        ax.grid(alpha=0.3)
    eks[0].set_ylabel("tespit oranı")
    eks[-1].legend(fontsize=8, loc="lower right")
    fig.suptitle("Test I — Failing Loudly protokolü, CIFAR-10 (α = 0.05; kesikli çizgi = α)")
    fig.tight_layout()
    fig.savefig(yol, dpi=130)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--tekrar", type=int, default=20, help="her (kayma, n) için rastgele koşu sayısı")
    p.add_argument("--boyutlar", type=int, nargs="+", default=list(BOYUTLAR))
    p.add_argument("--kaymalar", nargs="+", default=list(KAYMALAR), choices=list(KAYMALAR))
    p.add_argument("--n_ref", type=int, default=1000)
    p.add_argument("--alfa", type=float, default=0.05)
    p.add_argument("--B", type=int, default=200)
    calistir(p.parse_args())
