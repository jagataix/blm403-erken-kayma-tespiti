"""
Hafta 11 — T4 özeti: yeni sınıf zayıflığı için K = 5 ve γ×4, 30 tohum
====================================================================
Ham veri: results/week09/tekrar_kosular.csv (run_week09_deneyler.py; aynı akışlar, aynı tohumlar).
Karşılaştırma aynı tohumlar üzerinde yapılır (eşleştirilmiş): bölge-ADWIN K=5 vs K=10, permütasyon γ×4 vs γ×1.
Karar kuralı (Hafta11_Test_Plani.md): yeni sınıf F1 30 tohumda ≥ 0.05 artmalı, diğer akışlarda F1 0.02'den fazla
düşmemeli, yanlış alarm (FAR) belirgin artmamalı. Eşleştirilmiş farkın %95 güven aralığı (t dağılımı) raporlanır.
Çıktı: results/week11/t4_ozet.csv
"""
import os

import numpy as np
import pandas as pd

KOD = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HAM = os.path.join(KOD, "results", "week09", "tekrar_kosular.csv")
CIKTI = os.path.join(KOD, "results", "week11", "t4_ozet.csv")


def eslestir(d, ded, ana, yeni, alan):
    a = d[(d.dedektor == ded) & ana].set_index(["akis", "tohum"])
    b = d[(d.dedektor == ded) & yeni].set_index(["akis", "tohum"])
    ortak = a.index.intersection(b.index)
    return a.loc[ortak], b.loc[ortak]


def main():
    from scipy import stats
    d = pd.read_csv(HAM)
    karsilastirmalar = [
        ("bölge-ADWIN K=5 vs K=10", "MMD-ADWIN-bolge", (d.K == 10) & (d.gamma_scale == 1.0), (d.K == 5) & (d.gamma_scale == 1.0)),
        ("permütasyon γ×4 vs γ×1", "MMD-permutasyon", (d.K == 10) & (d.gamma_scale == 1.0), (d.K == 10) & (d.gamma_scale == 4.0)),
    ]
    satir = []
    for ad, ded, ana, yeni, in karsilastirmalar:
        a, b = eslestir(d, ded, ana, yeni, "f1")
        for akis in sorted(a.index.get_level_values(0).unique()):
            x, z = a.loc[akis], b.loc[akis]
            fark = z.f1.values - x.f1.values
            n = len(fark)
            yari = stats.t.ppf(0.975, n - 1) * fark.std(ddof=1) / np.sqrt(n) if n > 1 else np.nan
            satir.append(dict(karsilastirma=ad, akis=akis, tohum=n, f1_eski=round(x.f1.mean(), 3),
                              f1_yeni=round(z.f1.mean(), 3), fark=round(fark.mean(), 3),
                              fark_ga95_alt=round(fark.mean() - yari, 3), fark_ga95_ust=round(fark.mean() + yari, 3),
                              far_eski=round(x.far.mean(), 4), far_yeni=round(z.far.mean(), 4),
                              mdt_eski=round(x.mdt_parca.mean(), 2), mdt_yeni=round(z.mdt_parca.mean(), 2)))
    o = pd.DataFrame(satir)
    os.makedirs(os.path.dirname(CIKTI), exist_ok=True)
    o.to_csv(CIKTI, index=False)
    print(o.to_string(index=False))
    for ad in o.karsilastirma.unique():
        k = o[o.karsilastirma == ad]
        ys = k[k.akis == "owdsg_yeni_sinif"].iloc[0]
        digerleri = k[k.akis != "owdsg_yeni_sinif"]
        kabul = ys.fark >= 0.05 and (digerleri.fark >= -0.02).all() and (k.far_yeni <= k.far_eski + 0.005).all()
        print(f"\n{ad}: yeni sınıf F1 {ys.f1_eski} → {ys.f1_yeni} (fark {ys.fark}, %95 GA [{ys.fark_ga95_alt}, "
              f"{ys.fark_ga95_ust}]); en kötü diğer akış farkı {digerleri.fark.min()}  →  "
              f"{'KARAR KURALINI SAĞLIYOR' if kabul else 'karar kuralını sağlamıyor'}")


if __name__ == "__main__":
    main()
