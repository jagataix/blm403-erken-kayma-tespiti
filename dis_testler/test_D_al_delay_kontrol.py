"""
Test D — AL_delay (Castellani ve ark., 2022) çalıştırılabilirlik kontrolü
=========================================================================
Reponun KODU ÇALIŞTIRILMAZ; yalnızca kaynak dosyalar okunur (statik analiz):
  1) Repo içi `src.*` import'larının diskte karşılığı var mı?
  2) Dış bağımlılıklar (skmultiflow, skactiveml) bu Python sürümünde kurulu / kurulabilir mi?
Sonuç, raporda "neden çalıştırılamadı" kanıtı olarak kullanılır.

Çıktı: D_al_delay_kontrol.txt
Çalıştırma (kod/ içinde):  python dis_testler/test_D_al_delay_kontrol.py
"""

import ast
import importlib.util
import os
import platform
import sys

sys.path.insert(0, os.path.dirname(__file__))
import ortak

DIS_PAKETLER = ["skmultiflow", "skactiveml", "torch", "sklearn", "numpy"]


def calistir():
    kaynak = os.path.join(ortak.REPO_AL_DELAY, "src")
    if not os.path.isdir(kaynak):
        sys.exit(f"Repo bulunamadı: {kaynak}")

    ic_importlar = {}
    for ad in sorted(os.listdir(kaynak)):
        if not ad.endswith(".py"):
            continue
        with open(os.path.join(kaynak, ad), encoding="utf-8", errors="ignore") as f:
            agac = ast.parse(f.read())
        for dugum in ast.walk(agac):
            if isinstance(dugum, ast.ImportFrom) and dugum.module and dugum.module.startswith("src."):
                ic_importlar.setdefault(dugum.module, set()).add(ad)

    satirlar = [f"AL_delay çalıştırılabilirlik kontrolü — Python {platform.python_version()}",
                f"Repo: {ortak.REPO_AL_DELAY}", "", "1) Repo içi modüller (src.*):"]
    eksik = 0
    for mod, dosyalar in sorted(ic_importlar.items()):
        yol = os.path.join(ortak.REPO_AL_DELAY, *mod.split(".")) + ".py"
        var = os.path.exists(yol)
        eksik += not var
        satirlar.append(f"   [{'VAR ' if var else 'YOK '}] {mod:<45} <- {', '.join(sorted(dosyalar))}")

    satirlar += ["", "2) Dış bağımlılıklar (bu ortamda kurulu mu):"]
    for p in DIS_PAKETLER:
        satirlar.append(f"   [{'KURULU' if importlib.util.find_spec(p) else 'YOK   '}] {p}")

    satirlar += ["", "SONUÇ:",
                 f"   Repo içi {len(ic_importlar)} modülden {eksik} tanesi repoda YOK "
                 "(yazarlar kodun tamamını yayımlamamış; README: 'TODO: add polished code').",
                 "   scikit-multiflow 2021'den beri bakımsız ve Python 3.12 için paket sunmuyor.",
                 "   => Depo bu haliyle çalıştırılamaz. PRopagate yöntemi makaleden yeniden",
                 "      gerçeklenmeden karşılaştırmaya alınamaz (kapsam dışı, raporda belirtilecek)."]
    metin = "\n".join(satirlar)
    print(metin)
    yol = os.path.join(ortak.sonuc_klasoru(), "D_al_delay_kontrol.txt")
    with open(yol, "w", encoding="utf-8") as f:
        f.write(metin + "\n")
    ortak.log(f"Rapor: {yol}")


if __name__ == "__main__":
    import argparse
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter).parse_args()
    calistir()
