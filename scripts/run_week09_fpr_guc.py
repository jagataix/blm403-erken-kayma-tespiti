"""
Hafta 9 — Test I kalibrasyon tekrarı: yanlış alarm (I. tip hata) ve güç, daha çok tekrarla
===========================================================================================
Hafta 8 Test I'da kayma yokken ("rand") yanlış alarm oranı 20 tekrarla 0.00–0.15 arasında dalgalandı
(α = 0.05; 20 tekrarda standart hata ≈ 0.049). Bu deney yalnızca BİZİM MMD-permütasyon testini
(ResNet-18 gömmeleri) daha çok tekrarla koşar ve iki bant genişliğini karşılaştırır:
  gamma_scale = 1 (bizim varsayılan) ve 2 (alibi-detect sigma_median'a denk)
Kaymalar: rand (yanlış alarm, 100 tekrar), cifar10.1 ve ko_1.0 (güç, 50 tekrar).
Protokol Test I ile aynı (her koşuda yeni A/B bölmesi, referans 1000 temiz, α = 0.05, B = 200, aynı tohum kuralı).
Önce: dis_testler/hazirla_I_gommeler.py (kod/data/failing_loudly/).

Çalıştırma (kod/ içinde, ana .venv):  .venv\\Scripts\\python.exe scripts\\run_week09_fpr_guc.py
Çıktı: results/week09/fpr_guc_kosular.csv (her koşu bir satır, kaldığı yerden devam eder), fpr_guc_ozet.csv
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
YOL = os.path.join(CIKTI, "fpr_guc_kosular.csv")
BOYUTLAR = (10, 20, 50, 100, 200, 500, 1000)


def main(a):
    from src.drift_engine import median_heuristic_gamma, mmd_permutation_test
    from test_I_failing_loudly import hedef_indisleri, yukle
    os.makedirs(CIKTI, exist_ok=True)
    tg, _, ty = yukle("temiz")
    cg, _, _ = yukle("cifar10.1")
    N = len(tg)
    bitti = set()
    if os.path.exists(YOL):
        with open(YOL, encoding="utf-8") as f:
            bitti = {(r["kayma"], int(r["n"]), int(r["tekrar"]), float(r["gamma_scale"])) for r in csv.DictReader(f)}
    yeni = not bitti
    f = open(YOL, "a", newline="", encoding="utf-8")
    w = csv.writer(f)
    if yeni:
        w.writerow(["kayma", "n", "tekrar", "gamma_scale", "p", "tespit"])
    plan = [("rand", a.tekrar_rand), ("cifar10.1", a.tekrar_guc), ("ko_1.0", a.tekrar_guc)]
    bas0 = time.time()
    for kayma, tekrar in plan:
        for n in BOYUTLAR:
            for r in range(tekrar):
                gerek = [g for g in a.gamma if (kayma, n, r, g) not in bitti]
                if not gerek:
                    continue
                rng = np.random.default_rng(10_000 * r + n)          # Test I ile aynı tohum kuralı
                sira = rng.permutation(N)
                A, B = sira[: N // 2], sira[N // 2:]
                ri = rng.choice(A, a.n_ref, replace=False)
                dizi, hi = hedef_indisleri(kayma, B, ty, rng, n)
                if hi is None:
                    hi = rng.choice(len(cg), n, replace=False)
                    T = cg[hi]
                else:
                    T = tg[hi]
                R = tg[ri]
                g0 = median_heuristic_gamma(R, random_state=r)
                for g in gerek:
                    _, pv = mmd_permutation_test(R, T, gamma=g * g0, n_permutations=a.B, random_state=r)
                    w.writerow([kayma, n, r, g, round(float(pv), 5), int(pv < a.alfa)])
            f.flush()
        print(f"[{time.strftime('%H:%M:%S')}] {kayma} bitti ({time.time() - bas0:.0f} s)", flush=True)
    f.close()
    ozet()


def ozet():
    import pandas as pd
    d = pd.read_csv(YOL)
    o = d.groupby(["kayma", "gamma_scale", "n"]).agg(oran=("tespit", "mean"), tekrar=("tespit", "size"))
    o["std_hata"] = np.sqrt(o.oran * (1 - o.oran) / o.tekrar).round(3)
    o["oran"] = o.oran.round(3)
    o.to_csv(os.path.join(CIKTI, "fpr_guc_ozet.csv"))
    print(o.unstack("n")["oran"].to_string())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--tekrar_rand", type=int, default=100)
    p.add_argument("--tekrar_guc", type=int, default=50)
    p.add_argument("--gamma", type=float, nargs="+", default=[1.0, 2.0])
    p.add_argument("--n_ref", type=int, default=1000)
    p.add_argument("--alfa", type=float, default=0.05)
    p.add_argument("--B", type=int, default=200)
    p.add_argument("--ozet", action="store_true")
    a = p.parse_args()
    ozet() if a.ozet else main(a)
