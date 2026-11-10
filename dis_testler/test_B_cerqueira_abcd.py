"""
Test B — Cerqueira ve ark. (2026) çerçevesi: etiketsiz rakip ABCD ile karşılaştırma
===================================================================================
Soru: Literatürdeki güncel, ETİKETSİZ ve çok değişkenli bir dedektöre (ABCD, Heyden ve ark.;
CapyMOA uygulaması) göre yöntemimiz nerede duruyor?

- ABCD, Cerqueira reposunun kendi ayarladığı hiperparametrelerle çalıştırılır
  (repolar/experiments-drift_evaluation/src/config.py,
   DETECTOR_SYNTH_PARAMS['ABRUPT']['ALL']['ABCDx']) ve repodaki gibi öznitelikler üzerinde
  izlenir (3_real.py: monitor_instance = detector_name == 'ABCDx').
- ABCD [0,1] aralığında veri bekler: gömmeler referans parçada öğrenilen PCA ile
  `--boyut` boyuta indirilir ve referansın min/max'ı ile ölçeklenir.
- Adil karşılaştırma için bizim permütasyon testimiz AYNI PCA özniteliklerinde de koşulur.

Akışlar: prior, concept (bizim) + owdsg_ani (bağımsız üreteç)
Değerlendirme: Cerqueira EvaluateDriftDetector (aynı repo)

Gereksinim: pip install capymoa==0.9.0  (Java gerekir; bilgisayarda Java 23 kurulu)
Çıktılar: B_abcd_kosular.csv, B_abcd_ozet.csv
Çalıştırma (kod/ içinde):  python dis_testler/test_B_cerqueira_abcd.py --tohum 3
"""

import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import pandas as pd

import ortak

# Cerqueira reposu, src/config.py -> DETECTOR_SYNTH_PARAMS['ABRUPT']['ALL']['ABCDx']
ABCD_PARAMETRE = dict(delta_drift=0.02, delta_warn=0.01, encoding_factor=0.7,
                      model_id="kpca", num_splits=100)


def abcd_alarmlar(pencereler, tohum: int, sure_siniri_dk: float):
    """ABCD'yi örnek örnek çalıştırır. Döndürür: (alarm indeksleri, tamamlandı mı)."""
    import torch
    from capymoa.drift.detectors import ABCD

    np.random.seed(tohum)
    torch.manual_seed(tohum)
    det = ABCD(**ABCD_PARAMETRE)
    X = np.concatenate(pencereler)
    bas = time.time()
    for i, x in enumerate(X):
        det.add_element(x)
        if i % 5000 == 0 and (time.time() - bas) > sure_siniri_dk * 60:
            ortak.log(f"   ABCD süre sınırı ({sure_siniri_dk} dk) aşıldı, örnek {i}/{len(X)} -> kesildi")
            return [j - 1 for j in det.detection_index], False
    # detection_index: eklenen eleman sayacı (1 tabanlı) -> 0 tabanlı örnek indeksi
    return [j - 1 for j in det.detection_index], True


def calistir(args):
    try:
        import capymoa  # noqa: F401
    except ImportError:
        sys.exit("capymoa kurulu değil:  .venv\\Scripts\\python -m pip install capymoa==0.9.0")

    out = ortak.sonuc_klasoru()
    oz, et = ortak.oznitelik_ve_etiket()
    satirlar = []

    for tohum in range(args.tohum):
        for ad in args.akislar:
            akis = (ortak.owdsg_akis(ad, tohum, oz, et) if ad.startswith("owdsg")
                    else ortak.bizim_akis(ad, tohum, oz, et))
            pca = ortak.pca_donustur(akis.pencereler, args.boyut, tohum)
            adaylar = {
                ("MMD-permutasyon", "ResNet-512"): lambda: (ortak.bizim_alarmlar(akis.pencereler, "MMD-permutasyon", tohum), True),
                ("MMD-ADWIN-bolge", "ResNet-512"): lambda: (ortak.bizim_alarmlar(akis.pencereler, "MMD-ADWIN-bolge", tohum, args.n_clusters), True),
                ("MMD-permutasyon", f"PCA-{args.boyut}"): lambda: (ortak.bizim_alarmlar(pca, "MMD-permutasyon", tohum), True),
                ("ABCD (Cerqueira ayarı)", f"PCA-{args.boyut}"): lambda: abcd_alarmlar(ortak.minmax_01(pca), tohum, args.abcd_sure_dk),
            }
            for (ded, uzay), f in adaylar.items():
                t0 = time.time()
                alarm, tamam = f()
                m = ortak.degerlendir(alarm, akis, args.max_delay)
                m.update(akis=ad, dedektor=ded, oznitelik=uzay, tohum=tohum, tamamlandi=tamam,
                         sure_sn=round(time.time() - t0, 1),
                         alarm_parcalari=" ".join(str(a // akis.parca) for a in alarm))
                satirlar.append(m)
                ortak.log(f"{ad:<10} t={tohum} {ded:<24} {uzay:<10} tespit {round(m['episode_recall']*m['n_episodes'])}/{m['n_episodes']}"
                          f"  F1={m['f1']:.2f}  MDT={m['mdt_parca']:.2f} parça  toplam alarm={m['toplam_alarm']}  ({m['sure_sn']} sn)")
            pd.DataFrame(satirlar).to_csv(os.path.join(out, "B_abcd_kosular.csv"), index=False)  # ara kayıt

    df = pd.DataFrame(satirlar)
    oz_df = ortak.ozet_tablo(df, ["akis", "dedektor", "oznitelik"],
                             ["episode_recall", "f1", "precision", "mdt_parca", "far", "toplam_alarm", "sure_sn"])
    oz_df.to_csv(os.path.join(out, "B_abcd_ozet.csv"))
    print("\n" + oz_df.to_string())


if __name__ == "__main__":
    p = ortak.ortak_argumanlar(argparse.ArgumentParser(description=__doc__,
                                                       formatter_class=argparse.RawDescriptionHelpFormatter))
    p.add_argument("--akislar", nargs="+", default=["prior", "concept", "owdsg_ani"],
                   choices=["prior", "concept", *ortak.OWDSG_TURLERI])
    p.add_argument("--boyut", type=int, default=32, help="ABCD için PCA boyutu")
    p.add_argument("--abcd_sure_dk", type=float, default=20.0,
                   help="Tek ABCD koşusu için üst süre sınırı (dakika); aşılırsa kesilir ve raporlanır")
    calistir(p.parse_args())
