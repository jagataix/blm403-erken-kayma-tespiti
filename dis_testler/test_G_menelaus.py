"""
Test G — mitre/menelaus: yoğunluk ve histogram tabanlı etiketsiz dedektörler
============================================================================
Soru: MMD dışındaki klasik etiketsiz veri kayması aileleri (kdq-ağacı, PCA tabanlı değişim, histogram
Hellinger mesafesi) derin gömmelerde nasıl çalışıyor?

menelaus 0.2.0 (MITRE) dedektörleri, kütüphanenin varsayılan parametreleriyle:
  KdqTreeStreaming (Dasu ve ark., 2006)  : örnek örnek, pencere 500, PCA-`--kdq_boyut` girdi
                                           (kdq-ağacı yüksek boyutta bölüt bulamıyor; menelaus örnekleri de az boyutlu)
  PCACD (Qahtan ve ark., KDD 2015)       : örnek örnek, pencere 500, PCA-`--kdq_boyut` girdi (kendi PCA'sını da yapar;
                                           PCA-32 girdiyle akış başına ~7 dk sürdüğü için 8 boyut)
  HDDDM (Ditzler ve Polikar, 2011)       : parça bazlı, PCA-`--boyut` girdi; referans yönetimi menelaus'un kendisinde
PCA yalnızca referans parçadan (parça 0) öğrenilir.

Ortam: C:\\Users\\cagat\\.venvs\\blm403_ek (pip install menelaus==0.2.0)
Çıktılar: G_menelaus_kosular.csv, G_menelaus_ozet.csv
"""

import argparse
import os
import sys
import time
import warnings

sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import pandas as pd

import ortak
import ortak_ek

warnings.filterwarnings("ignore")


def akim_alarmlari(pencereler, det):
    al = []
    X = np.concatenate(pencereler)
    sutun = [f"f{j}" for j in range(X.shape[1])]
    for i, x in enumerate(X):
        det.update(pd.DataFrame(x[None], columns=sutun))
        if det.drift_state == "drift":
            al.append(i)
    return al


def hdddm_alarmlari(pencereler):
    from menelaus.data_drift import HDDDM
    sutun = [f"f{j}" for j in range(pencereler[0].shape[1])]
    det = HDDDM()
    det.set_reference(pd.DataFrame(pencereler[0], columns=sutun))
    parca, al = len(pencereler[0]), []
    for c in range(1, len(pencereler)):
        det.update(pd.DataFrame(pencereler[c], columns=sutun))
        if det.drift_state == "drift":
            al.append(c * parca + parca - 1)
    return al


def calistir(args):
    from menelaus.data_drift import PCACD, KdqTreeStreaming
    akislar = ortak_ek.akislari_hazirla(args.akislar, args.tohum)
    satirlar = []
    for (ad, t), akis in akislar.items():
        ortak.log(f"[G] {ad} tohum={t}")
        satirlar += ortak_ek.bizim_sonuclar(akis, ad, t, args.max_delay, args.n_clusters)
        np.random.seed(t)
        p_kdq = ortak.pca_donustur(akis.pencereler, args.kdq_boyut, tohum=t)
        p_genis = ortak.pca_donustur(akis.pencereler, args.boyut, tohum=t)
        isler = {
            "menelaus KdqTreeStreaming": lambda: akim_alarmlari(p_kdq, KdqTreeStreaming(window_size=ortak.PARCA)),
            "menelaus PCACD": lambda: akim_alarmlari(p_kdq, PCACD(window_size=ortak.PARCA)),
            "menelaus HDDDM": lambda: hdddm_alarmlari(p_genis),
        }
        for ded, is_ in isler.items():
            bas = time.time()
            al = is_()
            m = ortak.degerlendir(al, akis, args.max_delay)
            satirlar.append(dict(akis=ad, tohum=t, dedektor=ded, aile="menelaus",
                                 sure_s=round(time.time() - bas, 2), **m))
            ortak.log(f"   {ded:26s} recall={m['episode_recall']:.2f} F1={m['f1']:.2f} "
                      f"MDT={m['mdt_parca']:.2f} parça, alarm={m['toplam_alarm']} ({time.time() - bas:.0f} s)")
    df = pd.DataFrame(satirlar)
    ozet = ortak_ek.kaydet(df, "G_menelaus")
    ortak.log("Özet:\n" + ozet.to_string())


if __name__ == "__main__":
    p = ortak_ek.ortak_argumanlar(argparse.ArgumentParser(description=__doc__,
                                                          formatter_class=argparse.RawDescriptionHelpFormatter))
    p.add_argument("--boyut", type=int, default=32)
    p.add_argument("--kdq_boyut", type=int, default=8)
    calistir(p.parse_args())
