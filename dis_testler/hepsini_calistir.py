"""
Tüm dış repo testlerini sırayla çalıştırır (her biri ayrı süreçte; biri hata verirse diğerleri devam eder).
Her testin çıktısı kod/results/dis_testler/<test>_log.txt dosyasına da yazılır.

Çalıştırma (kod/ içinde):
  python dis_testler/hepsini_calistir.py                 # D, A, B, C — 3 tohum
  python dis_testler/hepsini_calistir.py --testler A C --tohum 1   # hızlı deneme
"""

import argparse
import os
import subprocess
import sys
import time

BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)
import ortak

TESTLER = {
    "D": ("test_D_al_delay_kontrol.py", False),
    "A": ("test_A_owdsg.py", True),
    "B": ("test_B_cerqueira_abcd.py", True),
    "C": ("test_C_moa_gecikmeli.py", True),
}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--testler", nargs="+", default=["D", "A", "B", "C"], choices=list(TESTLER))
    p.add_argument("--tohum", type=int, default=3)
    a = p.parse_args()

    out = ortak.sonuc_klasoru()
    ozet = []
    for t in a.testler:
        dosya, tohumlu = TESTLER[t]
        komut = [sys.executable, "-u", os.path.join(BURASI, dosya)] + (["--tohum", str(a.tohum)] if tohumlu else [])
        log_yolu = os.path.join(out, f"{t}_log.txt")
        ortak.log(f"=== Test {t} başlıyor: {dosya}  (log: {log_yolu})")
        t0 = time.time()
        with open(log_yolu, "w", encoding="utf-8") as log:
            s = subprocess.Popen(komut, cwd=ortak.KOD, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                 text=True, encoding="utf-8", errors="replace",
                                 env={**os.environ, "PYTHONIOENCODING": "utf-8"})
            for satir in s.stdout:
                print(satir, end="")
                log.write(satir)
            s.wait()
        dk = (time.time() - t0) / 60
        ozet.append(f"Test {t}: {'BAŞARILI' if s.returncode == 0 else f'HATA (kod {s.returncode})'}  ({dk:.1f} dk)")
        ortak.log(ozet[-1])
    print("\n" + "\n".join(ozet))


if __name__ == "__main__":
    main()
