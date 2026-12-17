"""
Hafta 13 / E2 — Sınıflandırıcı iki örneklem testi (C2ST) ile karşılaştırma
=========================================================================
Soru: Literatürde (Lopez-Paz ve Oquab 2017; Koch ve ark. 2024) sınıflandırıcı tabanlı testler sabit çekirdekli
MMD'den güçlü olabiliyor. Aynı akışta, aynı gömmelerde ve aynı karar düzeninde C2ST, MMD-permütasyondan iyi mi?

C2ST (Lopez-Paz ve Oquab, ICLR 2017): referans parça (etiket 0) ile güncel parça (etiket 1) birleştirilir,
tabakalı rastgele yarıya bölünür; sınıflandırıcı (lojistik regresyon ya da 128 nöronlu MLP, standartlaştırılmış
512-B gömme) bir yarıda eğitilir,
diğer yarıda doğruluk ölçülür. H0 altında doğruluk ~ Binom(n_test, 0.5)/n_test; tek yönlü p < α ise alarm.
MMD-permütasyonla aynı kurallar: α = 0.01, alarmdan sonra referans güncel parçayla yenilenir.

Akış: week07 ile aynı (CIFAR-10-CD, 100 parça × 500, kaymalar 20/40/60/80, prior ve concept, 30 tohum).
Değerlendirme: run_week07_drift_experiment.evaluate_alarms (aynı ölçüt).
Çıktı: results/week13/c2st_kosular.csv, c2st_ozet.csv, c2st_konsol.txt

Kullanım (kod/):  .venv\\Scripts\\python.exe scripts\\run_week13_c2st.py --seeds 30
"""
import argparse
import os
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import numpy as np
import pandas as pd
from scipy.stats import binomtest
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from run_week07_drift_experiment import evaluate_alarms
from src.drift_engine import EarlyDriftDetector
from src.stream_generator import CIFAR10StreamGenerator

OZNITELIK = os.path.join(ROOT, "data", "cifar10_cd", "resnet18_train_features.npy")
CIKTI = os.path.join(ROOT, "results", "week13")
KAYMALAR, PARCA_SAYISI, PARCA = [20, 40, 60, 80], 100, 500


class C2STDetector:
    def __init__(self, ref, alpha=0.01, seed=0, model="lojistik"):
        self.ref, self.alpha, self.rng, self.model = ref, alpha, np.random.RandomState(seed), model

    def update(self, W):
        X = np.vstack([self.ref, W])
        y = np.r_[np.zeros(len(self.ref)), np.ones(len(W))]
        Xa, Xb, ya, yb = train_test_split(X, y, test_size=0.5, stratify=y, random_state=self.rng.randint(1 << 30))
        if self.model == "lojistik":
            m = LogisticRegression(C=0.1, max_iter=2000)
        else:  # tek gizli katmanlı ağ (128), erken durdurma
            m = MLPClassifier(hidden_layer_sizes=(128,), alpha=1e-3, early_stopping=True, max_iter=300,
                              random_state=self.rng.randint(1 << 30))
        clf = make_pipeline(StandardScaler(), m)
        clf.fit(Xa, ya)
        dogru = int((clf.predict(Xb) == yb).sum())
        p = binomtest(dogru, len(yb), 0.5, alternative="greater").pvalue
        alarm = p < self.alpha
        if alarm:
            self.ref = W
        return dogru / len(yb), p, alarm


def main(a):
    os.makedirs(CIKTI, exist_ok=True)
    X = np.load(OZNITELIK).astype(np.float32)
    import torch
    from torchvision import datasets
    y = np.asarray(datasets.CIFAR10(root=os.path.join(ROOT, "data", "raw"), train=True, download=False).targets)
    satirlar = []
    for senaryo in ("prior", "concept"):
        for tohum in range(a.seeds):
            gen = CIFAR10StreamGenerator(num_chunks=PARCA_SAYISI, chunk_size=PARCA, drift_points=KAYMALAR,
                                         scenario=senaryo, random_seed=tohum,
                                         data=(torch.zeros((len(y), 1, 1, 1)), y))
            W = [X[c["indices"]] for c in gen.stream()]
            for ad in ("MMD-permütasyon", "C2ST (lojistik)", "C2ST (MLP)"):
                t0 = time.time()
                if ad.startswith("MMD"):
                    d = EarlyDriftDetector(W[0], decision="permutation", random_state=tohum)
                    alarmlar = [False] + [d.update(w)[1] for w in W[1:]]
                else:
                    d = C2STDetector(W[0], seed=tohum, model="lojistik" if "lojistik" in ad else "mlp")
                    alarmlar = [False] + [d.update(w)[2] for w in W[1:]]
                m = evaluate_alarms(alarmlar, KAYMALAR, PARCA_SAYISI)
                m.update(senaryo=senaryo, dedektor=ad, tohum=tohum, sure_s=round(time.time() - t0, 2),
                         alarm_parcalari=" ".join(str(i) for i, v in enumerate(alarmlar) if v))
                satirlar.append(m)
                print(f"{senaryo:8s} {ad:16s} tohum={tohum:2d} | tespit {m['detected']}/4 "
                      f"gecikme={m['mean_delay_chunks']:.2f} FP={m['false_alarms']} ({m['sure_s']} sn)", flush=True)
    d = pd.DataFrame(satirlar)
    d.to_csv(os.path.join(CIKTI, "c2st_kosular.csv"), index=False)
    d["tespit_orani"] = d.detected / len(KAYMALAR)
    oz = d.groupby(["senaryo", "dedektor"])[["tespit_orani", "mean_delay_chunks", "false_alarms", "far",
                                             "total_alarms", "sure_s"]].agg(["mean", "std"]).round(3)
    oz.to_csv(os.path.join(CIKTI, "c2st_ozet.csv"))
    print("\n", oz.to_string())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=30)
    main(ap.parse_args())
