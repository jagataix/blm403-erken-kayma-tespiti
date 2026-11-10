"""
run_week07_drift_experiment.py
==============================
Hafta 7 Deneyi: ResNet-18 Gömmeleri + MMD ile Etiketsiz Kayma Tespiti

Akış:  CIFAR-10-CD parçası -> ResNet-18 (dondurulmuş, 512-B) -> MMD(W_ref, W_cur)
       -> karar (permütasyon testi | ADWIN) -> alarm

Karşılaştırılan koşullar:
  * Senaryo     : "prior"  (P(X) kayar, tespit mümkün olmalı)
                  "concept"(yalnızca P(Y|X) kayar, NEGATİF KONTROL: tespit beklenmez)
  * Öznitelik   : "resnet" (512-B gömme)  vs  "pixel" (3072-B ham piksel, ablasyon)
  * Karar       : "permutation" (alpha=0.01), "adwin_cluster" (K-Means bölge
                  frekansları + ADWIN), "adwin_similarity" (eski, kıyas için)

Çıktılar (kod/results/):
  * week07_drift_runs.csv     : her (senaryo, öznitelik, karar, tohum) için metrikler
  * week07_drift_summary.csv  : tohumlar üzerinden ortalama ± std
  * week07_chunk_scores.csv   : parça bazında MMD skorları (tohum 0)
  * plots/week07_mmd_scores.png

Kullanım (kod/ dizininde):
  python scripts/run_week07_drift_experiment.py --seeds 3
  python scripts/run_week07_drift_experiment.py --seeds 30      # Monte Carlo (Hafta 11)
"""

import argparse
import os
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

import numpy as np
import pandas as pd

from src.drift_engine import EarlyDriftDetector, compute_mmd, median_heuristic_gamma
from src.stream_generator import CIFAR10StreamGenerator

DATA_DIR = os.path.join(ROOT, "data", "raw")
CACHE_DIR = os.path.join(ROOT, "data", "cifar10_cd")
RESULTS_DIR = os.path.join(ROOT, "results")
FEATURE_CACHE = os.path.join(CACHE_DIR, "resnet18_train_features.npy")

# Karşılaştırılan karar mekanizmaları
DETECTORS = {
    "permutation": dict(decision="permutation"),
    "adwin_cluster": dict(decision="adwin", adwin_signal="cluster"),        # önerilen ADWIN
    "adwin_similarity": dict(decision="adwin", adwin_signal="similarity"),  # eski sürüm (kıyas)
}


def load_or_extract_features(images) -> np.ndarray:
    """50.000 CIFAR-10 eğitim görselinin ResNet-18 gömmelerini bir kez çıkarır ve önbelleğe alır."""
    if os.path.exists(FEATURE_CACHE):
        feats = np.load(FEATURE_CACHE)
        if feats.shape == (len(images), 512):
            print(f"[önbellek] ResNet-18 gömmeleri yüklendi: {feats.shape}")
            return feats
    from src.feature_extractor import ResNet18FeatureExtractor

    extractor = ResNet18FeatureExtractor()
    print(f"ResNet-18 gömmeleri çıkarılıyor ({extractor.device}) ...")
    t0 = time.time()
    feats = extractor.extract_features(images, batch_size=256).astype(np.float32)
    print(f"  tamamlandı: {feats.shape}, {time.time() - t0:.1f} sn")
    os.makedirs(CACHE_DIR, exist_ok=True)
    np.save(FEATURE_CACHE, feats)
    return feats


def evaluate_alarms(alarms, drift_points, num_chunks):
    """
    Her gerçek kayma segmenti [d_k, d_{k+1}) içindeki İLK alarm doğru tespit (TP),
    segmentteki diğer alarmlar ve ilk kaymadan önceki alarmlar yanlış alarm (FP).
    """
    alarm_chunks = [i for i, a in enumerate(alarms) if a]
    bounds = list(drift_points) + [num_chunks]
    delays, false_alarms = [], sum(1 for a in alarm_chunks if a < drift_points[0])
    for k, d in enumerate(drift_points):
        seg = [a for a in alarm_chunks if d <= a < bounds[k + 1]]
        if seg:
            delays.append(seg[0] - d)
            false_alarms += len(seg) - 1
    stable_chunks = num_chunks - len(drift_points)
    return {
        # "concept" senaryosunda P(X) hiç değişmez: oradaki TÜM alarmlar etiketsiz
        # dedektör açısından yanlış alarmdır -> total_alarms sütununa bakılmalı.
        "total_alarms": len(alarm_chunks),
        "detected": len(delays),
        "missed": len(drift_points) - len(delays),
        "mean_delay_chunks": float(np.mean(delays)) if delays else np.nan,
        "false_alarms": false_alarms,
        "far": false_alarms / stable_chunks,
    }


def run(args):
    os.makedirs(os.path.join(RESULTS_DIR, "plots"), exist_ok=True)
    drift_points = args.drift_points

    # Görselleri bir kez yükle; tüm akışlar aynı tensörü paylaşır
    base = CIFAR10StreamGenerator(data_dir=DATA_DIR, num_chunks=1, download=False)
    images, labels = base.images, base.multiclass_labels
    resnet_feats = load_or_extract_features(images)
    pixel_feats = images.reshape(len(images), -1).numpy()

    spaces = {"resnet": resnet_feats, "pixel": pixel_feats}
    rows, chunk_rows = [], []

    for scenario in ("prior", "concept"):
        for seed in range(args.seeds):
            gen = CIFAR10StreamGenerator(
                num_chunks=args.num_chunks, chunk_size=args.chunk_size,
                drift_points=drift_points, scenario=scenario,
                positive_share=args.positive_share, random_seed=seed,
                data=(images, labels),
            )
            chunk_indices = [c["indices"] for c in gen.stream()]
            assert gen.get_drift_ground_truth() == drift_points

            for space, feats in spaces.items():
                windows = [feats[idx] for idx in chunk_indices]

                if seed == 0:  # görselleştirme için sabit referansa (parça 0) göre MMD
                    gamma0 = median_heuristic_gamma(windows[0], random_state=0)
                    for cid, w in enumerate(windows):
                        chunk_rows.append({
                            "scenario": scenario, "space": space, "chunk": cid,
                            "mmd_vs_chunk0": compute_mmd(windows[0], w, gamma=gamma0) if cid else 0.0,
                        })

                for decision, det_kwargs in DETECTORS.items():
                    t0 = time.time()
                    det = EarlyDriftDetector(
                        windows[0], alpha=args.alpha, n_permutations=args.n_permutations,
                        n_clusters=args.n_clusters, random_state=seed, **det_kwargs,
                    )
                    alarms = [False] + [det.update(w)[1] for w in windows[1:]]
                    m = evaluate_alarms(alarms, drift_points, args.num_chunks)
                    m.update(scenario=scenario, space=space, decision=decision, seed=seed,
                             runtime_s=time.time() - t0,
                             alarm_chunks=" ".join(str(i) for i, a in enumerate(alarms) if a))
                    rows.append(m)
                    print(f"{scenario:<7} {space:<6} {decision:<16} seed={seed:<2} | "
                          f"tespit {m['detected']}/{len(drift_points)}  "
                          f"gecikme={m['mean_delay_chunks']:.2f}  FP={m['false_alarms']}  "
                          f"({m['runtime_s']:.1f} sn)")

    runs = pd.DataFrame(rows)
    runs.to_csv(os.path.join(RESULTS_DIR, "week07_drift_runs.csv"), index=False)
    summary = (runs.groupby(["scenario", "space", "decision"])
               [["total_alarms", "detected", "missed", "mean_delay_chunks", "false_alarms", "far"]]
               .agg(["mean", "std"]).round(3))
    summary.to_csv(os.path.join(RESULTS_DIR, "week07_drift_summary.csv"))
    scores = pd.DataFrame(chunk_rows)
    scores.to_csv(os.path.join(RESULTS_DIR, "week07_chunk_scores.csv"), index=False)

    print("\n" + "=" * 80 + "\nÖZET (tohumlar üzerinden ortalama)\n" + "=" * 80)
    print(runs.groupby(["scenario", "space", "decision"])
          [["total_alarms", "detected", "mean_delay_chunks", "false_alarms", "far"]].mean().round(3).to_string())

    plot(scores, drift_points, runs)


def plot(scores, drift_points, runs):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 2, figsize=(13, 7), sharex=True)
    for r, scenario in enumerate(("prior", "concept")):
        for c, space in enumerate(("resnet", "pixel")):
            ax = axes[r, c]
            s = scores[(scores.scenario == scenario) & (scores.space == space)]
            ax.plot(s.chunk, s.mmd_vs_chunk0, color="#2b6cb0", lw=1.6, label="MMD² (ref = parça 0)")
            for d in drift_points:
                ax.axvline(d, color="#c53030", ls="--", lw=1, alpha=0.8)
            run0 = runs[(runs.scenario == scenario) & (runs.space == space)
                        & (runs.decision == "permutation") & (runs.seed == 0)]
            alarm_chunks = [int(a) for a in run0.alarm_chunks.iloc[0].split()] if len(run0) and run0.alarm_chunks.iloc[0] else []
            ys = s.set_index("chunk").mmd_vs_chunk0
            ax.scatter(alarm_chunks, [ys[a] for a in alarm_chunks], marker="v", color="#dd6b20",
                       zorder=3, label="Alarm (permütasyon, p<0.01)")
            title = "P(X) kayar" if scenario == "prior" else "yalnızca P(Y|X) kayar"
            ax.set_title(f"{scenario} ({title}) — {space}", fontsize=10)
            ax.grid(alpha=0.3)
            if c == 0:
                ax.set_ylabel("MMD²")
            if r == 1:
                ax.set_xlabel("Parça (chunk)")
    axes[0, 0].legend(fontsize=8, loc="upper left")
    fig.suptitle("Hafta 7: CIFAR-10-CD üzerinde etiketsiz MMD kayma sinyali (kesikli çizgi = gerçek kayma)")
    fig.tight_layout()
    out = os.path.join(RESULTS_DIR, "plots", "week07_mmd_scores.png")
    fig.savefig(out, dpi=150)
    print(f"\n[OK] Grafik: {out}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--seeds", type=int, default=3)
    p.add_argument("--num_chunks", type=int, default=100)
    p.add_argument("--chunk_size", type=int, default=500)
    p.add_argument("--drift_points", type=int, nargs="+", default=[20, 40, 60, 80])
    p.add_argument("--positive_share", type=float, default=0.6)
    p.add_argument("--alpha", type=float, default=0.01)
    p.add_argument("--n_permutations", type=int, default=200)
    p.add_argument("--n_clusters", type=int, default=10)
    run(p.parse_args())
