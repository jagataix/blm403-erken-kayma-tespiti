"""
Test F — IFCA/frouros: tek değişkenli istatistiksel test bataryası
=================================================================
Soru: Çok değişkenli bir çekirdek testine (MMD) gerçekten gerek var mı? Literatürde sık kullanılan
"her boyutta tek değişkenli test + Bonferroni" yolu (Rabanser ve ark., 2019) bizim akışlarda ne yapar?

frouros 0.9.0 (Céspedes Sisniega ve López García, SoftwareX 2024) batch testleri:
  KSTest, CVMTest (Cramér–von Mises), KuiperTest, MannWhitneyUTest, WelchTTest
Girdi: ResNet-18 gömmelerinin referans parçadan öğrenilen PCA-`--boyut` bileşenleri.
Karar: her bileşende p < α/boyut (Bonferroni), α = 0.01; parça bazlı, bizim protokolümüz.

AndersonDarlingTest dışarıda: scipy p-değerini [0.001, 0.25] aralığına kırpıyor; α/32 ≈ 0.0003
hiçbir zaman sağlanamaz. frouros MMD dışarıda: alibi MMDDrift (Test E) aynı işi görüyor ve frouros'un
permütasyon geri çağrısı 512 boyutta parça başına ~20 s sürüyor.

Ortam: C:\\Users\\cagat\\.venvs\\blm403_ek (pip install frouros==0.9.0)
Çıktılar: F_frouros_kosular.csv, F_frouros_ozet.csv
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
TESTLER = ("KSTest", "CVMTest", "KuiperTest", "MannWhitneyUTest", "WelchTTest")


def kurucu(test_adi: str):
    from frouros.detectors.data_drift import batch
    sinif = getattr(batch, test_adi)

    def kur(ref):
        dedektorler = []
        for j in range(ref.shape[1]):
            d = sinif()
            d.fit(X=ref[:, j])
            dedektorler.append(d)
        esik = ortak_ek.ALFA / ref.shape[1]

        def test(w):
            for j, d in enumerate(dedektorler):
                sonuc, _ = d.compare(X=w[:, j])
                if sonuc.p_value < esik:
                    return True
            return False
        return test
    return kur


def calistir(args):
    akislar = ortak_ek.akislari_hazirla(args.akislar, args.tohum)
    satirlar = []
    for (ad, t), akis in akislar.items():
        ortak.log(f"[F] {ad} tohum={t}")
        satirlar += ortak_ek.bizim_sonuclar(akis, ad, t, args.max_delay, args.n_clusters)
        pcalar = ortak.pca_donustur(akis.pencereler, args.boyut, tohum=t)
        for test_adi in TESTLER:
            bas = time.time()
            al = ortak_ek.parca_bazli_alarmlar(pcalar, kurucu(test_adi))
            m = ortak.degerlendir(al, akis, args.max_delay)
            satirlar.append(dict(akis=ad, tohum=t, dedektor=f"frouros {test_adi}", aile="frouros",
                                 sure_s=round(time.time() - bas, 2), **m))
            ortak.log(f"   {test_adi:17s} recall={m['episode_recall']:.2f} F1={m['f1']:.2f} "
                      f"MDT={m['mdt_parca']:.2f} parça, alarm={m['toplam_alarm']}")
    df = pd.DataFrame(satirlar)
    ozet = ortak_ek.kaydet(df, "F_frouros")
    ortak.log("Özet:\n" + ozet.to_string())


if __name__ == "__main__":
    p = ortak_ek.ortak_argumanlar(argparse.ArgumentParser(description=__doc__,
                                                          formatter_class=argparse.RawDescriptionHelpFormatter))
    p.add_argument("--boyut", type=int, default=32, help="PCA bileşen sayısı (Bonferroni bölüneni)")
    calistir(p.parse_args())
