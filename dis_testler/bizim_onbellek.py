"""
Bizim iki dedektörümüzün (MMD-permütasyon, MMD-ADWIN-bölge) alarmlarını ANA .venv'de hesaplayıp
results/dis_testler/_bizim_onbellek.json dosyasına yazar.

Neden ayrı: ek ortamdaki river sürümü (0.21.2; numpy<2 gereği) ADWIN'i 0.26.1'den farklı uyguluyor ve
alarm zamanları değişiyor. Hafta 7 sonuçlarıyla tutarlılık için bizim dedektörler daima ana ortamda
(river 0.26.1) koşar. ortak_ek.bizim_sonuclar() gerektiğinde bu betiği kendisi çağırır.

Kullanım: .venv\Scripts\python.exe dis_testler\bizim_onbellek.py --akislar prior concept --tohum 3
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import ortak_ek  # noqa: E402

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--akislar", nargs="+", default=list(ortak_ek.AKISLAR))
    p.add_argument("--tohumlar", nargs="+", type=int, default=[0, 1, 2])
    p.add_argument("--n_clusters", type=int, default=10)
    a = p.parse_args()
    ortak_ek.onbellegi_doldur(a.akislar, a.tohumlar, a.n_clusters)
