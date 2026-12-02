"""
Hafta 9 — tekrar deneyleri (kaldığı yerden devam eder, her koşu anında diske yazılır)
====================================================================================
Üç deney TEK döngüde, aynı akışlar üzerinde koşar (her (akış, tohum) bir kez üretilir):

  MC   — Monte Carlo tekrarı: bizim iki dedektör varsayılan ayarla, 5 akış × 30 tohum (0–29)
         (Hafta 7–8'de 3 tohumdu; SİU Tablo 1 ve TÜBİTAK ön bulguları için)
  K    — Bölge-ADWIN K duyarlılığı: K ∈ {5, 10, 20, 32}, 5 akış × 10 tohum (0–9)
         (Hafta 7'de yalnızca 3 tohum, prior; sonuç dosyası yoktu)
  (Hafta 11 T4: --K_liste 10 5 --bant_liste 1 4 --ek_tohum 30 ile yalnız K=5 ve γ×4 30 tohuma çıkarılır)
  BANT — MMD-permütasyon bant genişliği (Hafta 9 G2): gamma_scale ∈ {0.25, 0.5, 1, 2, 4}, 5 akış × 10 tohum.
         gamma = gamma_scale / (2·medyan); gamma_scale = 2, alibi-detect'in sigma_median ayarına denktir.

Protokol Hafta 7–8 ile aynı: 100 parça × 500 örnek, referans parça 0, alarm sonrası referans yenilenir,
Cerqueira EvaluateDriftDetector (max_delay 2500).

Çalıştırma (kod/ içinde, ana .venv):
    .venv\\Scripts\\python.exe scripts\\run_week09_deneyler.py              # hepsi
    .venv\\Scripts\\python.exe scripts\\run_week09_deneyler.py --ozet       # yalnızca özet tabloları yeniden üret
Çıktı: results/week09/tekrar_kosular.csv (ham, her koşu bir satır), tekrar_ozet_{MC,K,BANT}.csv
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
HAM = os.path.join(CIKTI, "tekrar_kosular.csv")
AKISLAR = ["prior", "concept", "owdsg_ani", "owdsg_yumusak", "owdsg_yeni_sinif"]
K_LISTE = [5, 10, 20, 32]
BANT_LISTE = [0.25, 0.5, 1.0, 2.0, 4.0]
ALANLAR = ["akis", "tohum", "dedektor", "K", "gamma_scale", "episode_recall", "f1", "precision", "mdt_parca",
           "far", "toplam_alarm", "sure_s", "alarmlar"]


def konfigurasyonlar(tohum, mc_tohum, ek_tohum):
    """(dedektor, K, gamma_scale) listesi; aynı konfigürasyon birden çok deneye hizmet eder."""
    k = []
    if tohum < mc_tohum:
        k += [("MMD-permutasyon", 10, 1.0), ("MMD-ADWIN-bolge", 10, 1.0)]
    if tohum < ek_tohum:
        k += [("MMD-ADWIN-bolge", K, 1.0) for K in K_LISTE if K != 10]
        k += [("MMD-permutasyon", 10, g) for g in BANT_LISTE if g != 1.0]
    return k


def alarmlar(pencereler, dedektor, K, gamma_scale, tohum):
    from src.drift_engine import EarlyDriftDetector
    ayar = dict(decision="permutation") if dedektor == "MMD-permutasyon" else dict(decision="adwin",
                                                                                  adwin_signal="cluster")
    det = EarlyDriftDetector(pencereler[0], random_state=tohum, n_clusters=K, gamma_scale=gamma_scale, **ayar)
    parca, al = len(pencereler[0]), []
    for c in range(1, len(pencereler)):
        _, kayma = det.update(pencereler[c])
        if kayma:
            al.append(c * parca + int(det.last_alarm_offset))
    return al


def yapilanlar():
    if not os.path.exists(HAM):
        return set()
    with open(HAM, encoding="utf-8") as f:
        return {(r["akis"], int(r["tohum"]), r["dedektor"], int(r["K"]), float(r["gamma_scale"]))
                for r in csv.DictReader(f)}


def calistir(a):
    import ortak
    import ortak_ek
    os.makedirs(CIKTI, exist_ok=True)
    bitti = yapilanlar()
    yeni = not os.path.exists(HAM)
    f = open(HAM, "a", newline="", encoding="utf-8")
    w = csv.DictWriter(f, fieldnames=ALANLAR)
    if yeni:
        w.writeheader()
    X, y = ortak.oznitelik_ve_etiket()
    bas0, n = time.time(), 0
    for t in range(a.mc_tohum):
        for ak in a.akislar:
            isler = [c for c in konfigurasyonlar(t, a.mc_tohum, a.ek_tohum) if (ak, t, *c) not in bitti]
            if not isler:
                continue
            akis = ortak_ek.akis_uret(ak, t, X, y)
            for ded, K, g in isler:
                bas = time.time()
                al = alarmlar(akis.pencereler, ded, K, g, t)
                m = ortak.degerlendir(al, akis, a.max_delay)
                w.writerow(dict(akis=ak, tohum=t, dedektor=ded, K=K, gamma_scale=g,
                                episode_recall=m["episode_recall"], f1=m["f1"], precision=m.get("precision"),
                                mdt_parca=m["mdt_parca"], far=m["far"], toplam_alarm=m["toplam_alarm"],
                                sure_s=round(time.time() - bas, 2), alarmlar=" ".join(map(str, al))))
                f.flush()
                n += 1
            del akis
            print(f"[{time.strftime('%H:%M:%S')}] tohum {t:2d} {ak:17s} {len(isler)} koşu "
                  f"(toplam {n}, {time.time() - bas0:.0f} s)", flush=True)
    f.close()


def ozet():
    import pandas as pd
    d = pd.read_csv(HAM)
    M = ["episode_recall", "f1", "mdt_parca", "far", "toplam_alarm", "sure_s"]

    def tablo(alt, gruplar, ad):
        o = alt.groupby(gruplar)[M].agg(["mean", "std"]).round(3)
        o.columns = [f"{m}_{s}" for m, s in o.columns]
        o.insert(0, "tohum_sayisi", alt.groupby(gruplar).tohum.nunique())
        o.to_csv(os.path.join(CIKTI, f"tekrar_ozet_{ad}.csv"))
        return o

    mc = d[(d.K == 10) & (d.gamma_scale == 1.0)]
    print("== MC (varsayılan ayar)\n", tablo(mc, ["akis", "dedektor"], "MC")[["tohum_sayisi", "f1_mean", "f1_std",
                                                                                   "mdt_parca_mean", "far_mean"]])
    k = d[(d.dedektor == "MMD-ADWIN-bolge") & (d.gamma_scale == 1.0) & (d.tohum < 10)]
    print("== K\n", tablo(k, ["akis", "K"], "K")[["tohum_sayisi", "f1_mean", "mdt_parca_mean", "far_mean"]])
    b = d[(d.dedektor == "MMD-permutasyon") & (d.K == 10) & (d.tohum < 10)]
    print("== BANT\n", tablo(b, ["akis", "gamma_scale"], "BANT")[["tohum_sayisi", "f1_mean", "mdt_parca_mean",
                                                                     "far_mean"]])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--akislar", nargs="+", default=AKISLAR)
    p.add_argument("--mc_tohum", type=int, default=30)
    p.add_argument("--ek_tohum", type=int, default=10, help="K ve BANT deneyleri için tohum sayısı")
    p.add_argument("--max_delay", type=int, default=2500)
    p.add_argument("--K_liste", type=int, nargs="+", default=None,
                   help="K deneyinde koşulacak K değerleri (Hafta 11 T4: 10 5)")
    p.add_argument("--bant_liste", type=float, nargs="+", default=None,
                   help="BANT deneyinde koşulacak gamma_scale değerleri (Hafta 11 T4: 1 4)")
    p.add_argument("--ozet", action="store_true")
    a = p.parse_args()
    if a.K_liste:
        K_LISTE[:] = a.K_liste
    if a.bant_liste:
        BANT_LISTE[:] = a.bant_liste
    if not a.ozet:
        calistir(a)
    ozet()
