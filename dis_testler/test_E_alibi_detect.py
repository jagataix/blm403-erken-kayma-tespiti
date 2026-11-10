"""
Test E — SeldonIO/alibi-detect: endüstri standardı kütüphanedeki etiketsiz dedektörler
=====================================================================================
Soru: Yaygın kullanılan, bakımı süren bir kütüphanenin (Van Looveren ve ark., alibi-detect 0.13)
kendi MMD / LSDD / KS uygulamaları aynı gömmelerde ne yapıyor? Bizim MMD uygulamamız onlarla
tutarlı mı, bölge-ADWIN ve permütasyon testi nerede duruyor?

Dedektörler (hepsi 512 boyutlu ResNet-18 gömmeleri, α = 0.01, parça bazlı, bizim protokolümüz):
  alibi MMDDrift   : RBF çekirdek, sigma referanstan (kütüphanenin varsayılanı), 200 permütasyon
  alibi LSDDDrift  : en küçük kareler yoğunluk farkı (Bu ve ark.), 200 permütasyon
  alibi KSDrift    : her boyutta KS + Bonferroni (Rabanser ve ark. 2019'un önerdiği tek değişkenli yol)
İsteğe bağlı (--online): alibi MMDDriftOnline — örnek örnek, pencere 100, beklenen yanlış alarm
  süresi ERT = 5000 örnek (10 parça). Her alarmda yeni referansla yeniden kurulur (~1 dk); bu yüzden
  varsayılan olarak yalnızca `prior` akışında koşar.

Ortam: C:\\Users\\cagat\\.venvs\\blm403_ek (pip install alibi-detect[torch]==0.13.0)
Çıktılar: E_alibi_kosular.csv, E_alibi_ozet.csv
Çalıştırma (kod/ içinde):  <ek_python> dis_testler/test_E_alibi_detect.py --tohum 3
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


def _cd():
    import torch
    torch.set_num_threads(max(1, (os.cpu_count() or 4) - 2))
    from alibi_detect.cd import KSDrift, LSDDDrift, MMDDrift, MMDDriftOnline
    return dict(MMDDrift=MMDDrift, LSDDDrift=LSDDDrift, KSDrift=KSDrift, MMDDriftOnline=MMDDriftOnline)


def batch_kurucu(ad: str, cd):
    def kur(ref):
        if ad == "alibi MMDDrift":
            d = cd["MMDDrift"](ref, backend="pytorch", p_val=ortak_ek.ALFA, n_permutations=ortak_ek.B_PERM, device="cpu")
        elif ad == "alibi LSDDDrift":
            d = cd["LSDDDrift"](ref, backend="pytorch", p_val=ortak_ek.ALFA, n_permutations=ortak_ek.B_PERM, device="cpu")
        elif ad == "alibi KSDrift":
            d = cd["KSDrift"](ref, p_val=ortak_ek.ALFA, correction="bonferroni")
        else:
            raise ValueError(ad)
        return lambda w: bool(d.predict(w)["data"]["is_drift"])
    return kur


def online_alarmlar(pencereler, cd, tohum: int, ert: int, pencere: int, n_boot: int, sinir_dk: float):
    import torch
    torch.manual_seed(tohum)
    np.random.seed(tohum)
    X = np.concatenate(pencereler)
    parca = len(pencereler[0])
    yap = lambda ref: cd["MMDDriftOnline"](ref, ert=ert, window_size=pencere, backend="pytorch",
                                           n_bootstraps=n_boot, device="cpu", verbose=False)
    det = yap(X[:parca])
    alarmlar, bas = [], time.time()
    i = parca
    while i < len(X):
        if det.predict(X[i])["data"]["is_drift"]:
            alarmlar.append(i)
            if i + parca >= len(X):
                break
            # Yeni referans: alarmdan sonraki parça (bizim yöntemde alarm parçası referans olur)
            det = yap(X[i + 1:i + 1 + parca])
            i += parca
        i += 1
        if (time.time() - bas) > sinir_dk * 60:
            ortak.log(f"   online süre sınırı ({sinir_dk} dk) aşıldı, örnek {i}/{len(X)}")
            return alarmlar, False
    return alarmlar, True


def calistir(args):
    cd = _cd()
    akislar = ortak_ek.akislari_hazirla(args.akislar, args.tohum)
    satirlar = []
    for (ad, t), akis in akislar.items():
        ortak.log(f"[E] {ad} tohum={t}")
        satirlar += ortak_ek.bizim_sonuclar(akis, ad, t, args.max_delay, args.n_clusters)
        for ded in ("alibi MMDDrift", "alibi LSDDDrift", "alibi KSDrift"):
            bas = time.time()
            al = ortak_ek.parca_bazli_alarmlar(akis.pencereler, batch_kurucu(ded, cd))
            m = ortak.degerlendir(al, akis, args.max_delay)
            satirlar.append(dict(akis=ad, tohum=t, dedektor=ded, aile="alibi-detect",
                                 sure_s=round(time.time() - bas, 2), **m))
            ortak.log(f"   {ded:16s} recall={m['episode_recall']:.2f} F1={m['f1']:.2f} "
                      f"MDT={m['mdt_parca']:.2f} parça, alarm={m['toplam_alarm']}")
        if args.online and ad in args.online_akislar:
            bas = time.time()
            al, tamam = online_alarmlar(akis.pencereler, cd, t, args.ert, args.pencere, args.n_boot, args.sinir_dk)
            m = ortak.degerlendir(al, akis, args.max_delay)
            satirlar.append(dict(akis=ad, tohum=t, dedektor="alibi MMDDriftOnline", aile="alibi-detect",
                                 sure_s=round(time.time() - bas, 2), tamamlandi=tamam, **m))
            ortak.log(f"   MMDDriftOnline   recall={m['episode_recall']:.2f} F1={m['f1']:.2f} "
                      f"MDT={m['mdt_parca']:.2f} parça, alarm={m['toplam_alarm']} ({time.time() - bas:.0f} s)")
    df = pd.DataFrame(satirlar)
    ozet = ortak_ek.kaydet(df, "E_alibi")
    ortak.log("Özet:\n" + ozet.to_string())


if __name__ == "__main__":
    p = ortak_ek.ortak_argumanlar(argparse.ArgumentParser(description=__doc__,
                                                          formatter_class=argparse.RawDescriptionHelpFormatter))
    p.add_argument("--online", action=argparse.BooleanOptionalAction, default=True,
                   help="MMDDriftOnline'ı da koş (yavaş: her alarmda ~1 dk yeniden kurulum)")
    p.add_argument("--online_akislar", nargs="+", default=["prior"])
    p.add_argument("--ert", type=int, default=5000, help="beklenen yanlış alarm süresi (örnek)")
    p.add_argument("--pencere", type=int, default=100)
    p.add_argument("--n_boot", type=int, default=6000, help="ERT eşiği için önyükleme sayısı (≥ ERT)")
    p.add_argument("--sinir_dk", type=float, default=30.0, help="online koşu başına süre sınırı")
    calistir(p.parse_args())
