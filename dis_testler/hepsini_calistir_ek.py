"""
Hafta 8 ek dış testlerini (E–I) sırayla çalıştırır. Her test ayrı süreçte; biri hata verirse diğerleri devam eder.
Çıktılar kod/results/dis_testler/<test>_log.txt dosyasına da yazılır.

İki sanal ortam kullanılır:
  ANA  = kod/.venv                                  (GPU torch; yalnızca Test I'nın gömme hazırlığı)
  EK   = C:\\Users\\cagat\\.venvs\\blm403_ek          (alibi-detect, frouros, menelaus; numpy 1.26)

Çalıştırma (kod/ içinde, hangi python ile olduğu önemsiz):
  python dis_testler/hepsini_calistir_ek.py                        # I_hazirla, H, G, F, E, I — 3 tohum
  python dis_testler/hepsini_calistir_ek.py --testler H F --tohum 1
"""

import argparse
import os
import subprocess
import sys
import time

BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)
import ortak  # noqa: E402

ANA = os.path.join(ortak.KOD, ".venv", "Scripts", "python.exe")
EK = os.path.join(os.path.expanduser("~"), ".venvs", "blm403_ek", "Scripts", "python.exe")

# ad: (dosya, python, tohumlu mu)
TESTLER = {
    "I_hazirla": ("hazirla_I_gommeler.py", ANA, False),
    "H": ("test_H_d3.py", EK, True),
    "G": ("test_G_menelaus.py", EK, True),
    "F": ("test_F_frouros.py", EK, True),
    "E": ("test_E_alibi_detect.py", EK, True),
    "I": ("test_I_failing_loudly.py", EK, False),
}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--testler", nargs="+", default=list(TESTLER), choices=list(TESTLER))
    p.add_argument("--tohum", type=int, default=3)
    p.add_argument("--ek", nargs=argparse.REMAINDER, default=[], help="her teste eklenecek argümanlar")
    a = p.parse_args()

    out = ortak.sonuc_klasoru()
    ozet = []
    for t in a.testler:
        dosya, py, tohumlu = TESTLER[t]
        if not os.path.exists(py):
            ozet.append(f"Test {t}: ATLANDI (python yok: {py})")
            ortak.log(ozet[-1])
            continue
        komut = [py, "-u", os.path.join(BURASI, dosya)] + (["--tohum", str(a.tohum)] if tohumlu else []) + a.ek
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
