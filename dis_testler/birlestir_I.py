"""
Test I — kesilen koşunun birleştirilmesi (v2, 10–11 Kasım 2026)
==============================================================
10 Kasım'daki tam koşu (3 tohum, 23 kayma) kullanıcı isteğiyle 20. kaymadan sonra durduruldu.
test_I_failing_loudly.py sonuçları yalnızca sonda yazdığı için CSV oluşmadı; ama her kaymanın tespit
oranı tablosu loga yazılmıştı. Bu betik:
  1) I_kismi_kosu_20261110.log içindeki 20 kaymanın tablolarını okur (2 ondalığa yuvarlanmış),
  2) kalan 3 kaymanın (ko_0.5, ko_1.0, cifar10.1) ayrı tam koşusunu (I_kalan/I_fl_ozet.csv) ekler,
  3) I_fl_ozet.csv, I_fl_aile_ozet.csv, I_fl_grafik.png ve kaynak notunu üretir.
Aynı protokol ve aynı tohumlar (rng = 10000·r + n) kullanıldığı için iki parça birebir karşılaştırılabilir.
Kısıt: logdan gelen 20 kaymanın koşu bazlı ham sonuçları (p-değerleri) yok.

Çalıştırma (ek venv):  C:\\Users\\cagat\\.venvs\\blm403_ek\\Scripts\\python.exe dis_testler\\birlestir_I.py
"""

import os
import re
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import ortak  # noqa: E402
from test_I_failing_loudly import KAYMALAR, grafik  # noqa: E402

SONUC = ortak.SONUC
LOG = os.path.join(SONUC, "I_kismi_kosu_20261110.log")
KALAN = os.path.join(SONUC, "I_kalan")
BOYUT = ["10", "20", "50", "100", "200", "500", "1000"]


def logu_oku(yol):
    satirlar, kayma = [], None
    for s in open(yol, encoding="utf-8", errors="replace"):
        m = re.search(r"\[I\]\s+(\S+)\s+\(\d+ s\)", s)
        if m:
            kayma = m.group(1)
            continue
        if kayma and (s.startswith("BİZİM") or s.startswith("alibi")):
            parca = s.split()
            degerler = [float(v) for v in parca[-7:]]
            ad = " ".join(parca[:-7])
            satirlar.append(dict(kayma=kayma, dedektor=ad, **dict(zip(BOYUT, degerler))))
    return pd.DataFrame(satirlar)


def main():
    log = logu_oku(LOG)
    kalan = pd.read_csv(os.path.join(KALAN, "I_fl_ozet.csv"))
    kalan.columns = ["kayma", "dedektor"] + BOYUT
    ortusen = set(log.kayma) & set(kalan.kayma)
    log = log[~log.kayma.isin(ortusen)]                      # ortak kayma varsa tam koşu tercih edilir
    oz = pd.concat([log, kalan], ignore_index=True)
    eksik = [k for k in KAYMALAR if k not in set(oz.kayma)]
    assert not eksik, f"eksik kaymalar: {eksik}"
    oz["kayma"] = pd.Categorical(oz.kayma, KAYMALAR, ordered=True)
    oz = oz.sort_values(["kayma", "dedektor"]).reset_index(drop=True)
    oz.to_csv(os.path.join(SONUC, "I_fl_ozet.csv"), index=False)

    oz["aile"] = oz.kayma.astype(str).str.extract(r"^(rand|gn|img|ko|cifar10\.1)")[0]
    aile = oz.groupby(["aile", "dedektor"])[BOYUT].mean().round(3).reset_index()
    aile.to_csv(os.path.join(SONUC, "I_fl_aile_ozet.csv"), index=False)

    # grafik(): koşu bazlı df bekler (aile, dedektor, n, tespit); tespit oranlarını uzun biçime çevirip veriyoruz
    uzun = oz.melt(id_vars=["kayma", "aile", "dedektor"], value_vars=BOYUT, var_name="n", value_name="tespit")
    uzun["n"] = uzun.n.astype(int)
    grafik(uzun, os.path.join(SONUC, "I_fl_grafik.png"))

    kalan_kos = os.path.join(KALAN, "I_fl_kosular.csv")
    if os.path.exists(kalan_kos):
        pd.read_csv(kalan_kos).to_csv(os.path.join(SONUC, "I_fl_kosular_kalan3.csv"), index=False)
    with open(os.path.join(SONUC, "I_fl_KAYNAK.txt"), "w", encoding="utf-8") as f:
        f.write("Test I sonuç kaynağı (v2)\n"
                f"- {log.kayma.nunique()} kayma: 10 Kasım tam koşusunun logundan (I_kismi_kosu_20261110.log), 2 ondalık\n"
                f"- {kalan.kayma.nunique()} kayma ({', '.join(sorted(kalan.kayma.unique()))}): 11 Kasım ayrı tam koşu "
                "(I_kalan/, ham koşular I_fl_kosular_kalan3.csv)\n"
                "- Protokol ve tohumlar iki parçada aynı: her (kayma, n) için 20 koşu, α = 0.05, B = 200\n")
    print(aile.to_string())
    print("yazıldı:", SONUC)


if __name__ == "__main__":
    main()
