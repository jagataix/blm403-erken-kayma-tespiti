"""
Test A — Bağımsız akış üreteci (OWDSG, Komorniczak) ile genelleme testi
=======================================================================
Soru: Yöntemimiz yalnızca KENDİ kurduğumuz CIFAR-10-CD 'prior' senaryosunda mı çalışıyor,
yoksa başka bir araştırma grubunun kayma kurgusunda da çalışıyor mu?

Akışlar OWDSG ile CIFAR-10 ResNet-18 gömmelerinden üretilir (kayma mantığı OWDSG'nin):
  owdsg_ani, owdsg_yumusak, owdsg_yeni_sinif   (ayrıntı: ortak.owdsg_akis)
Dedektörler: MMD-permutasyon, MMD-ADWIN-bolge (referans = parça 0)
Değerlendirme: Cerqueira ve ark. (2026) EvaluateDriftDetector

Çıktılar (kod/results/dis_testler/):
  A_owdsg_kosular.csv, A_owdsg_ozet.csv, A_owdsg_grafik.png

Çalıştırma (kod/ içinde):  python dis_testler/test_A_owdsg.py --tohum 3
"""

import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import pandas as pd

import ortak


def calistir(args):
    out = ortak.sonuc_klasoru()
    oz, et = ortak.oznitelik_ve_etiket()
    satirlar, grafik_verisi = [], {}

    for tohum in range(args.tohum):
        for tur in args.turler:
            t0 = time.time()
            akis = ortak.owdsg_akis(tur, tohum, oz, et, drift_magnitude=args.drift_magnitude)
            ortak.log(f"{tur} tohum={tohum}: olay parçaları {akis.gercek_parca} ({time.time()-t0:.1f} sn)")
            for ded in ortak.BIZIM_DEDEKTORLER:
                t0 = time.time()
                alarm = ortak.bizim_alarmlar(akis.pencereler, ded, tohum, args.n_clusters)
                m = ortak.degerlendir(alarm, akis, args.max_delay)
                m.update(akis=tur, dedektor=ded, tohum=tohum, sure_sn=round(time.time() - t0, 2),
                         alarm_parcalari=" ".join(str(a // akis.parca) for a in alarm),
                         olay_parcalari=" ".join(map(str, akis.gercek_parca)))
                satirlar.append(m)
                ortak.log(f"   {ded:<16} tespit {round(m['episode_recall'] * m['n_episodes'])}/{m['n_episodes']}"
                          f"  F1={m['f1']:.2f}  MDT={m['mdt_parca']:.2f} parça  FP={m['fp']}  toplam alarm={m['toplam_alarm']}")
                if tohum == 0:
                    grafik_verisi[(tur, ded)] = (akis, alarm)

    df = pd.DataFrame(satirlar)
    df.to_csv(os.path.join(out, "A_owdsg_kosular.csv"), index=False)
    oz_df = ortak.ozet_tablo(df, ["akis", "dedektor"])
    oz_df.to_csv(os.path.join(out, "A_owdsg_ozet.csv"))
    print("\n" + oz_df.to_string())
    _grafik(grafik_verisi, args, os.path.join(out, "A_owdsg_grafik.png"))


def _grafik(veri, args, yol):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from src.drift_engine import compute_mmd, median_heuristic_gamma

    fig, eksen = plt.subplots(len(args.turler), 1, figsize=(12, 3.0 * len(args.turler)), sharex=True)
    eksen = np.atleast_1d(eksen)
    for ax, tur in zip(eksen, args.turler):
        akis, _ = veri[(tur, "MMD-permutasyon")]
        g = median_heuristic_gamma(akis.pencereler[0], random_state=0)
        skor = [0.0] + [compute_mmd(akis.pencereler[0], w, gamma=g) for w in akis.pencereler[1:]]
        ax.plot(skor, color="#2b6cb0", lw=1.4, label="MMD² (ref = parça 0)")
        for (bas, son) in akis.gercek:
            ax.axvspan(bas / akis.parca, max(son / akis.parca, bas / akis.parca + 0.3), color="#c53030", alpha=0.25)
        ust = max(skor) * 1.05 if max(skor) > 0 else 1
        for ded, isaret, renk in [("MMD-permutasyon", "v", "#dd6b20"), ("MMD-ADWIN-bolge", "^", "#2f855a")]:
            _, alarm = veri[(tur, ded)]
            ax.scatter([a / akis.parca for a in alarm], [ust] * len(alarm), marker=isaret, color=renk, label=ded)
        ax.set_title(f"{tur} (kırmızı = OWDSG yer gerçeği), tohum 0", fontsize=10)
        ax.grid(alpha=0.3)
    eksen[0].legend(fontsize=8, loc="upper left")
    eksen[-1].set_xlabel("Parça")
    fig.tight_layout()
    fig.savefig(yol, dpi=140)
    ortak.log(f"Grafik: {yol}")


if __name__ == "__main__":
    p = ortak.ortak_argumanlar(argparse.ArgumentParser(description=__doc__,
                                                       formatter_class=argparse.RawDescriptionHelpFormatter))
    p.add_argument("--turler", nargs="+", default=list(ortak.OWDSG_TURLERI), choices=ortak.OWDSG_TURLERI)
    p.add_argument("--drift_magnitude", type=float, default=0.5,
                   help="owdsg_yumusak: kaydırma boyu (ortalama sınıf merkezi uzaklığı cinsinden)")
    calistir(p.parse_args())
