"""
Test H — ogozuacik/d3-discriminative-drift-detector-concept-drift (D3, Bilkent Üniversitesi)
=========================================================================================
Soru: Ayırt edici sınıflandırıcıya dayanan etiketsiz dedektör D3 (Gözüaçık, Büyükçakır, Bonab ve Can,
CIKM 2019) gömmelerimizde ne yapıyor? Lukats ve ark. (2024) karşılaştırmasında D3, gerçek veri
akışlarında önerilen üç etiketsiz dedektörden biridir.

Yöntem: kayan pencerede eski (w) ve yeni (w·rho) örnekleri ayırmaya çalışan lojistik regresyon;
2 katlı çapraz doğrulama AUC'si > tau ise kayma.
Kod: repodaki D3.py'den `drift_detector` ve `D3` sınıfı DEĞİŞTİRİLMEDEN yüklenir (ortak_ek.d3_modulu).
Akış döngüsü repodaki ana döngüyle aynı: pencere dolana kadar ekle; dolunca driftCheck; sonra ekle.

Ayarlar:
  D3 (repo örneği)   : w=100, rho=0.1, tau=0.70  (README: python D3.py elec.csv 100 0.1 0.7)
  D3 (parça ölçekli) : w=500, rho=0.2, tau=0.70  (eski pencere = 1 parça)
Girdi: 512 boyutlu gömmeler, referans parçanın min/max'ı ile [0,1]'e ölçeklenir (repo tüm veri
setini önceden ölçekliyor; biz geleceğe bakmamak için yalnızca referansı kullanıyoruz).

Ortam: ek ortam veya ana .venv (yalnızca pandas + scikit-learn gerekir)
Çıktılar: H_d3_kosular.csv, H_d3_ozet.csv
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
AYARLAR = {
    "D3 (repo örneği w=100)": dict(w=100, rho=0.1, tau=0.70),
    "D3 (parça ölçekli w=500)": dict(w=500, rho=0.2, tau=0.70),
}


def d3_alarmlar(pencereler, w: int, rho: float, tau: float, tohum: int):
    mod = ortak_ek.d3_modulu(tau)
    np.random.seed(tohum)   # StratifiedKFold(shuffle=True) global numpy tohumunu kullanır
    X = np.concatenate(pencereler)
    det = mod["D3"](w, rho, X.shape[1], tau)
    al = []
    for i, x in enumerate(X):
        if det.isEmpty():
            det.addInstance(x, 0)
        else:
            if det.driftCheck():
                al.append(i)
            det.addInstance(x, 0)
    return al


def calistir(args):
    akislar = ortak_ek.akislari_hazirla(args.akislar, args.tohum)
    satirlar = []
    for (ad, t), akis in akislar.items():
        ortak.log(f"[H] {ad} tohum={t}")
        satirlar += ortak_ek.bizim_sonuclar(akis, ad, t, args.max_delay, args.n_clusters)
        olcekli = ortak.minmax_01(akis.pencereler)
        for ded, ayar in AYARLAR.items():
            bas = time.time()
            al = d3_alarmlar(olcekli, tohum=t, **ayar)
            m = ortak.degerlendir(al, akis, args.max_delay)
            satirlar.append(dict(akis=ad, tohum=t, dedektor=ded, aile="D3",
                                 sure_s=round(time.time() - bas, 2), **m))
            ortak.log(f"   {ded:25s} recall={m['episode_recall']:.2f} F1={m['f1']:.2f} "
                      f"MDT={m['mdt_parca']:.2f} parça, alarm={m['toplam_alarm']} ({time.time() - bas:.0f} s)")
    df = pd.DataFrame(satirlar)
    ozet = ortak_ek.kaydet(df, "H_d3")
    ortak.log("Özet:\n" + ozet.to_string())


if __name__ == "__main__":
    p = ortak_ek.ortak_argumanlar(argparse.ArgumentParser(description=__doc__,
                                                          formatter_class=argparse.RawDescriptionHelpFormatter))
    calistir(p.parse_args())
