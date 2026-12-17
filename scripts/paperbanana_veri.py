# -*- coding: utf-8 -*-
"""
Hafta 14 — PaperBanana `plot` komutu için veri dosyaları (sayılar yalnız sonuç dosyalarından)
==========================================================================================
Çıktı: raporlar/sekiller/paperbanana/veri/
  pb05_leadtime.csv   dedektör, L, öne geçme ortalaması ve %95 GA   (results/week11/leadtime_ozet.csv; S1, 30 tohum)
  pb06_c2st.csv       dedektör, senaryo, tespit oranı, gecikme, alarm (results/week13/c2st_kosular.csv; 30 tohum)
  pb07_ablasyon.csv   karar, gösterim, tespit oranı, gecikme          (results/hoca_sunucu/hoca_30tohum/week07; S3, 30 tohum)
Kullanım (kod/):  .venv\\Scripts\\python.exe scripts\\paperbanana_veri.py
"""
import os

import pandas as pd

KOD = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
R = os.path.join(KOD, "results")
CIKTI = os.path.join(os.path.dirname(KOD), "raporlar", "sekiller", "paperbanana", "veri")
os.makedirs(CIKTI, exist_ok=True)

lt = pd.read_csv(os.path.join(R, "week11", "leadtime_ozet.csv"))
lt = lt.rename(columns={"moa": "labeled_detector", "L": "label_delay_samples", "ort": "lead_time_chunks_mean",
                        "alt": "ci95_low", "ust": "ci95_high", "n": "n_drift_events"})
lt.round(2).to_csv(os.path.join(CIKTI, "pb05_leadtime.csv"), index=False)

c = pd.read_csv(os.path.join(R, "week13", "c2st_kosular.csv"))
c["oran"] = c.detected / 4
g = c.groupby(["dedektor", "senaryo"]).agg(detection_rate=("oran", "mean"), delay_chunks=("mean_delay_chunks", "mean"),
                                         alarms_per_run=("total_alarms", "mean")).reset_index()
g["dedektor"] = g.dedektor.replace({"MMD-permütasyon": "MMD permutation (ours)", "C2ST (lojistik)": "C2ST logistic",
                                    "C2ST (MLP)": "C2ST MLP"})
g = g.rename(columns={"dedektor": "detector", "senaryo": "scenario"})
g.round(3).to_csv(os.path.join(CIKTI, "pb06_c2st.csv"), index=False)

s = pd.read_csv(os.path.join(R, "hoca_sunucu", "hoca_30tohum", "week07", "week07_drift_summary.csv"),
                header=[0, 1], index_col=[0, 1, 2])
rows = []
for karar, ad in (("permutation", "Permutation test"), ("adwin_cluster", "Region-ADWIN")):
    for uzay, uad in (("resnet", "ResNet-18 embedding"), ("pixel", "Raw pixels")):
        r = s.loc[("prior", uzay, karar)]
        rows.append(dict(decision=ad, representation=uad, detection_rate=round(r[("detected", "mean")] / 4, 3),
                         delay_chunks=round(r[("mean_delay_chunks", "mean")], 2)))
pd.DataFrame(rows).to_csv(os.path.join(CIKTI, "pb07_ablasyon.csv"), index=False)
print("yazıldı:", CIKTI)
for f in sorted(os.listdir(CIKTI)):
    print(" ", f)
