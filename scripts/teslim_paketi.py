# -*- coding: utf-8 -*-
"""
Hafta 13 / D1–D5 — bitirme/ teslim klasörlerini doldurur (OneDrive'a yüklenecek paket)
=====================================================================================
  01_Tez_Raporu/            AP dönem raporu (MD, PDF, DOCX)
  03_Kaynak_Kod/            kaynak_kod.zip (git'teki son commit; .venv, .git, data, results hariç) + OKUBENI.md
  04_Kurulum/               Docker ve ortam dosyalarının kopyaları + panel kılavuzu + KURULUM.md
  05_Demo_Kanitlari/        panel ekran görüntüleri, demo videoları ve PNG'leri
  06_Test_Deney_Sonuclari/  sonuclar.zip (kod/results), deney envanteri, figürler, test çıktısı
  07_Sunum/                 haftalık sunumlar (HTML + görseller)
02_Intihal (Hafta 14) ve 08_TUBITAK (kapsam dışı) bu betikle doldurulmaz.
Tekrar çalıştırılabilir: hedef klasörlerdeki eski kopyaların üzerine yazar.
Kullanım (kod/):  .venv\\Scripts\\python.exe scripts\\teslim_paketi.py
"""
import glob
import os
import shutil
import subprocess
import sys
import zipfile

sys.stdout.reconfigure(encoding="utf-8")
KOD = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
KOK = os.path.dirname(KOD)
B = os.path.join(KOK, "bitirme")
AP = os.path.join(KOK, "arastirma-problemleri")


def kopyala(kaynak, hedef_klasor, ad=None):
    os.makedirs(hedef_klasor, exist_ok=True)
    hedef = os.path.join(hedef_klasor, ad or os.path.basename(kaynak))
    if os.path.isdir(kaynak):
        shutil.copytree(kaynak, hedef, dirs_exist_ok=True)
    elif os.path.exists(kaynak):
        shutil.copy2(kaynak, hedef)
    else:
        print("  ! bulunamadı:", os.path.relpath(kaynak, KOK))
        return
    print("  +", os.path.relpath(hedef, B))


def yaz(yol, metin):
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    open(yol, "w", encoding="utf-8").write(metin)
    print("  +", os.path.relpath(yol, B))


def zip_klasor(kaynak, hedef_zip, atla=()):
    with zipfile.ZipFile(hedef_zip, "w", zipfile.ZIP_DEFLATED) as z:
        for kok, klasorler, dosyalar in os.walk(kaynak):
            klasorler[:] = [k for k in klasorler if k not in atla]
            for d in dosyalar:
                tam = os.path.join(kok, d)
                z.write(tam, os.path.relpath(tam, os.path.dirname(kaynak)))
    print("  +", os.path.relpath(hedef_zip, B), f"({os.path.getsize(hedef_zip) / 1e6:.1f} MB)")


def main():
    # 01 — dönem raporu
    print("01_Tez_Raporu")
    for uz in ("md", "pdf", "docx"):
        kopyala(os.path.join(AP, "01_AP_Raporu", f"AP_Donem_Raporu.{uz}"), os.path.join(B, "01_Tez_Raporu"))

    # 03 — kaynak kod (git archive: yalnızca izlenen dosyalar, son commit)
    print("03_Kaynak_Kod")
    hedef = os.path.join(B, "03_Kaynak_Kod")
    os.makedirs(hedef, exist_ok=True)
    yollar = ["src", "scripts", "panel", "demo", "tests", "notebooks", "dis_testler", ".streamlit", "README.md",
              "requirements.txt", "requirements-lock.txt", "requirements-panel.txt", "Dockerfile", "compose.yaml",
              ".dockerignore", ".gitignore", "panel_baslat.bat"]
    zipyol = os.path.join(hedef, "kaynak_kod.zip")
    subprocess.run(["git", "archive", "--format=zip", "--prefix=kod/", "-o", zipyol, "HEAD", "--", *yollar],
                   cwd=KOD, check=True)
    commit = subprocess.run(["git", "log", "-1", "--format=%h %ad", "--date=short"], cwd=KOD, capture_output=True,
                            text=True).stdout.strip()
    print("  +", os.path.relpath(zipyol, B), f"({os.path.getsize(zipyol) / 1e6:.1f} MB, commit {commit})")
    yaz(os.path.join(hedef, "OKUBENI.md"), f"""# Kaynak kod

`kaynak_kod.zip`: projenin kodu (GitHub deposunun {commit} tarihli commit'i).
Depo: github.com/jagataix/blm403-erken-kayma-tespiti

İçerik: `src/` (akış üreteci, ResNet-18 gömme çıkarıcı, MMD ve dedektörler), `scripts/` (bütün deneyler),
`panel/` (Streamlit izleme paneli), `demo/` (matplotlib demosu), `tests/` (17 birim test), `notebooks/`, `dis_testler/`.

Zip'te OLMAYANLAR (boyut nedeniyle):
- `data/`: CIFAR-10 (~340 MB) ve ResNet-18 gömmeleri (~98 MB). Kurulumda otomatik indirilir/üretilir:
  `python scripts/run_week07_drift_experiment.py --seeds 1`
- `results/`: deney sonuçları ayrı paket olarak `06_Test_Deney_Sonuclari/sonuclar.zip` içinde.
- `.venv/`: sanal ortam; `pip install -r requirements.txt` ile kurulur.

Kurulum ve çalıştırma: `04_Kurulum/KURULUM.md`.
""")

    # 04 — kurulum
    print("04_Kurulum")
    hedef = os.path.join(B, "04_Kurulum")
    for f in ("Dockerfile", "compose.yaml", ".dockerignore", "requirements.txt", "requirements-lock.txt",
              "requirements-panel.txt", "panel_baslat.bat"):
        kopyala(os.path.join(KOD, f), hedef)
    kopyala(os.path.join(KOD, ".streamlit", "config.toml"), os.path.join(hedef, ".streamlit"))
    for uz in ("pdf", "md"):
        kopyala(os.path.join(AP, "03_Fizibilite_ve_Prototip", "izleme_paneli", f"Panel_Kullanim_Kilavuzu.{uz}"), hedef)
    yaz(os.path.join(hedef, "KURULUM.md"), """# Kurulum Kılavuzu

Bu klasördeki dosyalar **okuma kopyalarıdır**. Asıl dosyalar kodun kök klasöründe (`kod/`) bulunur ve komutlar
orada çalıştırılır. Kod: `03_Kaynak_Kod/kaynak_kod.zip` (açınca `kod/` klasörü çıkar).

## Gereksinimler
- Windows 10/11 ya da Linux, Python 3.12, ~2 GB boş disk
- İsteğe bağlı: CUDA'lı GPU (yalnızca gömmelerin ilk çıkarımını hızlandırır)
- Docker ile kurulum için: Docker Desktop

## A. Yerel kurulum (Python)
```
cd kod
python -m venv .venv
.venv\\Scripts\\activate                  (Linux: source .venv/bin/activate)
pip install -r requirements.txt           (birebir aynı sürümler: requirements-lock.txt)
python scripts/run_week07_drift_experiment.py --seeds 1
```
Son komut CIFAR-10'u indirir ve ResNet-18 gömmelerini bir kez çıkarır (`data/cifar10_cd/resnet18_train_features.npy`).

**Testler:** `python -m pytest tests`  (17 test)

## B. İzleme paneli
- Windows: `panel_baslat.bat` dosyasına çift tıklayın, ya da
- `pip install -r requirements-panel.txt` ve `streamlit run panel/app.py`
- Tarayıcıda: http://localhost:8501

Adım adım ve ekran görüntülü anlatım: `Panel_Kullanim_Kilavuzu.pdf`

## C. Docker ile (Python kurmadan)
Önce A'daki son komutla `data/` klasörü oluşturulmuş olmalı (veri imaja konmaz, salt okunur bağlanır).
```
cd kod
docker compose up --build
```
Tarayıcıda http://localhost:8501 açılır. Kapatmak için: `docker compose down`.
Panel yalnızca bu bilgisayardan erişilebilir (127.0.0.1).

## D. Deneyleri yeniden üretmek
Komut listesi: dönem raporu, Ek C (`01_Tez_Raporu/AP_Donem_Raporu.pdf`).
""")

    # 05 — demo kanıtları
    print("05_Demo_Kanitlari")
    hedef = os.path.join(B, "05_Demo_Kanitlari")
    kopyala(os.path.join(AP, "03_Fizibilite_ve_Prototip", "izleme_paneli", "ekran_goruntuleri"),
            hedef, "panel_ekran_goruntuleri")
    for f in glob.glob(os.path.join(KOD, "results", "demo", "*")):
        kopyala(f, os.path.join(hedef, "demo_videolari"))
    for k in sorted(glob.glob(os.path.join(KOK, "haftalik-gorusmeler", "Hafta-*", "kayitlar"))):
        if os.listdir(k):   # her hafta kendi klasörüne (dosya adları haftalar arasında aynı)
            kopyala(k, os.path.join(hedef, "haftalik_kayitlar"), os.path.basename(os.path.dirname(k)))

    # 06 — test ve deney sonuçları
    print("06_Test_Deney_Sonuclari")
    hedef = os.path.join(B, "06_Test_Deney_Sonuclari")
    os.makedirs(hedef, exist_ok=True)
    zip_klasor(os.path.join(KOD, "results"), os.path.join(hedef, "sonuclar.zip"), atla=("demo",))
    kopyala(os.path.join(KOK, "haftalik-gorusmeler", "Hafta-13", "dokumanlar", "Hafta13_Deney_Envanteri.xlsx"), hedef)
    sek = os.path.join(KOK, "raporlar", "sekiller")
    for f in glob.glob(os.path.join(sek, "sekil*.p*")) + [os.path.join(sek, "SEKILLER_REHBERI.md")]:
        kopyala(f, os.path.join(hedef, "sekiller"))
    test = subprocess.run([sys.executable, "-m", "pytest", "-q", "tests"], cwd=KOD, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")
    yaz(os.path.join(hedef, "birim_testler.txt"), f"$ python -m pytest -q tests   (commit {commit})\n\n" + test.stdout[-3000:])

    # 07 — sunumlar
    print("07_Sunum")
    hedef = os.path.join(B, "07_Sunum")
    for s in sorted(glob.glob(os.path.join(KOK, "haftalik-gorusmeler", "Hafta-*", "sunum"))):
        hafta = os.path.basename(os.path.dirname(s))
        if os.listdir(s):
            kopyala(s, hedef, hafta)
    kopyala(os.path.join(AP, "04_AP_Sunumu"), os.path.join(hedef, "Juri_Sunumu"))
    print("\nBitti:", B)


if __name__ == "__main__":
    main()
