"""
Testlerden önce donanım ve ortam kontrolü (hiçbir şey kurmaz, hiçbir şey değiştirmez).
Çalıştırma (kod/ içinde):  python dis_testler/ortam_kontrolu.py
"""

import ctypes
import importlib.util
import os
import platform
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
import ortak


def ram_gb():
    class MEMORYSTATUSEX(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
    s = MEMORYSTATUSEX()
    s.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(s))
    return s.ullTotalPhys / 2**30, s.ullAvailPhys / 2**30


def main():
    sorun = []
    print(f"Python      : {platform.python_version()}  ({sys.executable})")
    print(f"İşlemci     : {platform.processor()}  | mantıksal çekirdek: {os.cpu_count()}")
    toplam, bos = ram_gb()
    print(f"RAM         : toplam {toplam:.1f} GB, boş {bos:.1f} GB")
    if bos < 4:
        sorun.append(f"Boş RAM {bos:.1f} GB (< 4 GB). Tarayıcı vb. kapatın; MOA (Java) ve Python birlikte ~4 GB kullanır.")
    disk = shutil.disk_usage(ortak.KOD)
    print(f"Disk (C:)   : boş {disk.free / 2**30:.1f} GB")
    if disk.free < 3 * 2**30:
        sorun.append("Diskte 3 GB'tan az yer var (ARFF dosyaları ~100 MB, capymoa ~150 MB).")

    try:
        import torch
        gpu = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "yok"
        print(f"GPU         : {gpu} (testler GPU gerektirmez; gömmeler önbellekte)")
    except ImportError:
        print("GPU         : torch yok")

    try:
        j = subprocess.run(["java", "-version"], capture_output=True, text=True)
        print(f"Java        : {(j.stderr or j.stdout).splitlines()[0]}")
    except FileNotFoundError:
        sorun.append("Java bulunamadı (Test C için gerekli).")

    for paket, test in [("capymoa", "B"), ("sklearn", "A,B,C"), ("pandas", "A,B,C"), ("matplotlib", "A,C")]:
        var = importlib.util.find_spec(paket) is not None
        print(f"{paket:<12}: {'kurulu' if var else 'YOK'}  (Test {test})")
        if not var:
            sorun.append(f"{paket} kurulu değil (Test {test}). capymoa için: python -m pip install capymoa==0.9.0")

    kontrol = {
        "ResNet-18 önbelleği": ortak.OZNITELIK,
        "OWDSG.py (Test A)": os.path.join(ortak.REPO_OWDSG, "OWDSG.py"),
        "Cerqueira eval_detector.py (A,B,C)": os.path.join(ortak.REPO_CERQUEIRA, "src", "eval_detector.py"),
        "MOA moa.jar (Test C)": os.path.join(ortak.REPO_MELLO, "moa", "lib", "moa.jar"),
        "MOA sizeofag (Test C)": os.path.join(ortak.REPO_MELLO, "moa", "lib", "sizeofag-1.0.4.jar"),
        "AL_delay (Test D)": os.path.join(ortak.REPO_AL_DELAY, "src"),
    }
    for ad, yol in kontrol.items():
        var = os.path.exists(yol)
        print(f"{ad:<36}: {'VAR' if var else 'YOK'}")
        if not var:
            sorun.append(f"Eksik: {yol}")

    print("\n" + ("HAZIR: tüm testler çalıştırılabilir." if not sorun else "UYARILAR:\n - " + "\n - ".join(sorun)))


if __name__ == "__main__":
    main()
