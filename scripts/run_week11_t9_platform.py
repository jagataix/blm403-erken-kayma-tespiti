"""
Hafta 11 / T9 — Bölge-ADWIN'in platformlar arası farkı (sunucu Linux ↔ yerel Windows: 19/150 koşu farklı)
=======================================================================================================
Hipotezler:
  H1 iş parçacığı / BLAS: K-Means (n_init=3) sonucu paralel indirgeme sırasına bağlı.
     → OMP_NUM_THREADS=MKL_NUM_THREADS=OPENBLAS_NUM_THREADS=1 ile yeniden koşu (mod 'tek_is').
  H2 gömme farkı: sunucu ResNet-18 gömmelerini kendi GPU'sunda yeniden üretti; kayan nokta düzeyindeki farklar
     küme sınırındaki örnekleri başka kümeye atıp ADWIN zamanlamasını değiştirebilir.
     → gömmelere N(0, (ε·σ)²), ε = 1e-5 gürültü (GPU fp32 farkı mertebesi) eklenerek yeniden koşu (mod 'gurultu').
  Kontrol: aynı ayarlarla varsayılan koşu (mod 'varsayilan') yerel sonucu birebir üretmeli.
Karşılaştırma: results/week09/tekrar_kosular.csv (yerel, K=10, γ×1) ve sunucu önbelleği
(results/hoca_sunucu/hoca_30tohum/_bizim_onbellek.json).

Çalıştırma (kod/ içinde):
  .venv\\Scripts\\python.exe scripts\\run_week11_t9_platform.py --mod varsayilan
  OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 .venv\\Scripts\\python.exe scripts\\run_week11_t9_platform.py --mod tek_is
  .venv\\Scripts\\python.exe scripts\\run_week11_t9_platform.py --mod gurultu [--eps 1e-4 | --eps 1e-3 --perm]
  .venv\\Scripts\\python.exe scripts\\run_week11_t9_platform.py --ozet
Çıktı: results/week11/t9_<mod>.csv, t9_ozet.csv
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import pandas as pd

KOD = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, KOD)
sys.path.insert(0, os.path.join(KOD, "dis_testler"))
CIKTI = os.path.join(KOD, "results", "week11")
AKISLAR = ["prior", "concept", "owdsg_ani", "owdsg_yumusak", "owdsg_yeni_sinif"]


def koş(mod, dedektorler, tohum_sayisi, eps=1e-5):
    import ortak
    import ortak_ek
    yol = os.path.join(CIKTI, f"t9_{mod}.csv")
    eski = pd.read_csv(yol) if os.path.exists(yol) else pd.DataFrame(columns=["akis", "tohum", "dedektor"])
    yapilan = set(zip(eski.akis, eski.tohum, eski.dedektor))
    X, y = ortak.oznitelik_ve_etiket()
    if mod.startswith("gurultu"):
        X = X + np.random.default_rng(12345).normal(0, eps * X.std(), X.shape).astype(X.dtype)
    satir = []
    for a in AKISLAR:
        for t in range(tohum_sayisi):
            eksik = [d for d in dedektorler if (a, t, d) not in yapilan]
            if not eksik:
                continue
            akis = ortak_ek.akis_uret(a, t, X, y)
            for d in eksik:
                bas = time.time()
                al = ortak.bizim_alarmlar(akis.pencereler, d, t, n_clusters=10)
                satir.append(dict(akis=a, tohum=t, dedektor=d, alarmlar=" ".join(map(str, al)),
                                  sure_s=round(time.time() - bas, 2)))
            pd.concat([eski, pd.DataFrame(satir)]).to_csv(yol, index=False)
        print(f"[{time.strftime('%H:%M:%S')}] {mod} {a} bitti", flush=True)


def _liste(v):
    return [int(x) for x in str(v).split()] if isinstance(v, str) and v.strip() else []


def ozet():
    yerel = pd.read_csv(os.path.join(KOD, "results", "week09", "tekrar_kosular.csv"))
    yerel = yerel[(yerel.K == 10) & (yerel.gamma_scale == 1.0)]
    yerel = {(r.akis, r.tohum, r.dedektor): _liste(r.alarmlar) for r in yerel.itertuples()}
    onb = json.load(open(os.path.join(KOD, "results", "hoca_sunucu", "hoca_30tohum", "_bizim_onbellek.json"),
                         encoding="utf-8"))
    sunucu = {}
    for k, v in onb.items():
        a, t, d, kk = k.split("|")
        if kk == "k10":
            sunucu[(a, int(t), d)] = v["alarmlar"]
    satir = []
    for mod in ["varsayilan", "tek_is", "gurultu", "gurultu_1e-04", "gurultu_1e-03"]:
        yol = os.path.join(CIKTI, f"t9_{mod}.csv")
        if not os.path.exists(yol):
            continue
        m = pd.read_csv(yol)
        for d, g in m.groupby("dedektor"):
            ay, asu, n, fark_ornek = 0, 0, 0, []
            for r in g.itertuples():
                k = (r.akis, r.tohum, d)
                if k not in yerel or k not in sunucu:
                    continue
                n += 1
                al = _liste(r.alarmlar)
                ay += al == yerel[k]
                asu += al == sunucu[k]
                if al != yerel[k] and len(al) == len(yerel[k]):
                    fark_ornek += [abs(p - q) for p, q in zip(al, yerel[k]) if p != q]
            satir.append(dict(mod=mod, dedektor=d, kosu=n, yerel_ile_ayni=ay, sunucu_ile_ayni=asu,
                              yerelden_farkli=n - ay,
                              medyan_kayma_ornek=float(np.median(fark_ornek)) if fark_ornek else None))
    # referans: yerel ↔ sunucu
    for d in ["MMD-permutasyon", "MMD-ADWIN-bolge"]:
        ks = [k for k in yerel if k[2] == d and k in sunucu]
        satir.append(dict(mod="(referans) yerel H9 ↔ sunucu", dedektor=d, kosu=len(ks),
                          yerel_ile_ayni=len(ks), sunucu_ile_ayni=sum(yerel[k] == sunucu[k] for k in ks),
                          yerelden_farkli=0, medyan_kayma_ornek=None))
    o = pd.DataFrame(satir)
    o.to_csv(os.path.join(CIKTI, "t9_ozet.csv"), index=False)
    print(o.to_string(index=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mod", choices=["varsayilan", "tek_is", "gurultu"])
    p.add_argument("--eps", type=float, default=1e-5, help="gurultu modunda göreli gürültü (σ katı)")
    p.add_argument("--perm", action="store_true", help="gurultu modunda permütasyon testini de koş")
    p.add_argument("--tohum", type=int, default=30)
    p.add_argument("--ozet", action="store_true")
    a = p.parse_args()
    if a.ozet:
        ozet()
    else:
        mod = a.mod if (a.mod != "gurultu" or a.eps == 1e-5) else f"gurultu_{a.eps:.0e}"
        ded = ["MMD-ADWIN-bolge"] + (["MMD-permutasyon"] if (a.perm or mod == "gurultu") else [])
        koş(mod, ded, a.tohum, a.eps)
