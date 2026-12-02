# -*- coding: utf-8 -*-
"""
assemble_notebooklm.py
Collects, organizes, and zips all essential project documents, presentations,
articles, reports, and results for easy uploading to Google NotebookLM.
"""

import os
import shutil
import zipfile

BASE_DIR = r"C:\Users\cagat\OneDrive\Desktop\230201072 - ÇAĞATAY ALTINTOPAÇ"
TARGET_DIR = os.path.join(BASE_DIR, "notebooklm_kaynaklari")

# Subdirectories
subdirs = [
    "01_Referans_Makaleler",
    "02_Haftalik_Sunumlar",
    "03_Proje_Onerileri_ve_Akademik_Raporlar",
    "04_Deney_Sonuclari_ve_Veri_Envanteri"
]

for sd in subdirs:
    os.makedirs(os.path.join(TARGET_DIR, sd), exist_ok=True)

print("Target directories prepared.")

# 1. Referans Makaleler
src_ref = os.path.join(BASE_DIR, "arastirma-problemleri", "02_Referans_Makaleler")
for item in os.listdir(src_ref):
    sp = os.path.join(src_ref, item)
    if os.path.isfile(sp) and not item.endswith(".url"):
        shutil.copy2(sp, os.path.join(TARGET_DIR, "01_Referans_Makaleler", item))
print("Copied reference articles.")

# 2. Haftalık Sunumlar
for w in range(1, 10):
    w_name = f"Hafta-{w:02d}"
    sunum_dir = os.path.join(BASE_DIR, "haftalik-gorusmeler", w_name, "sunum")
    if os.path.exists(sunum_dir):
        for item in os.listdir(sunum_dir):
            sp = os.path.join(sunum_dir, item)
            if os.path.isfile(sp):
                # prefix with week if not prefixed
                dest_name = f"{w_name}_{item}" if not item.startswith(f"Hafta_{w:02d}") and not item.startswith(f"hafta{w:02d}") else item
                shutil.copy2(sp, os.path.join(TARGET_DIR, "02_Haftalik_Sunumlar", dest_name))
print("Copied weekly presentations.")

# 3. Proje Önerileri ve Akademik Raporlar
docs_to_copy = [
    (os.path.join(BASE_DIR, "arastirma-problemleri", "01_AP_Raporu", "GUNCEL_PROJE_ONERISI_HAFTA09.md"), "GUNCEL_PROJE_ONERISI_HAFTA09.md"),
    (os.path.join(BASE_DIR, "arastirma-problemleri", "01_AP_Raporu", "1_Ara_Teslim_Problem_Tanimi_ve_Literatur_Ozeti.pdf"), "1_Ara_Teslim_Problem_Tanimi_ve_Literatur_Ozeti.pdf"),
    (os.path.join(BASE_DIR, "arastirma-problemleri", "01_AP_Raporu", "ap_öneri.pdf"), "ap_öneri.pdf"),
    (os.path.join(BASE_DIR, "haftalik-gorusmeler", "Hafta-04", "dokumanlar", "ap_öneri_2.pdf"), "ap_öneri_2.pdf"),
    (os.path.join(BASE_DIR, "tubitak-2209", "2209A_Proje_Metni_Taslak.docx"), "TÜBİTAK_2209A_Proje_Metni_Taslak.docx"),
    (os.path.join(BASE_DIR, "haftalik-gorusmeler", "Hafta-06", "dokumanlar", "Hafta_06_Akademik_Yol_Haritasi_ve_Konferans_Bildiri_Rehberi.md"), "Hafta_06_Akademik_Yol_Haritasi.md"),
    (os.path.join(BASE_DIR, "haftalik-gorusmeler", "Hafta-07", "dokumanlar", "Hafta_07_Yol_Haritasi.md"), "Hafta_07_Yol_Haritasi.md"),
    (os.path.join(BASE_DIR, "haftalik-gorusmeler", "Hafta-07", "dokumanlar", "Hafta_07_Durum_Denetimi_ve_Is_Plani.md"), "Hafta_07_Durum_Denetimi.md"),
    (os.path.join(BASE_DIR, "haftalik-gorusmeler", "Hafta-09", "dokumanlar", "Hafta09_TUBITAK_SIU_Yol_Haritasi.pdf"), "Hafta09_TUBITAK_SIU_Yol_Haritasi.pdf"),
    (os.path.join(BASE_DIR, "raporlar", "siu2027", "IEEE_SIU_2027_Makale_Yazim_Rehberi.md"), "IEEE_SIU_2027_Makale_Yazim_Rehberi.md"),
    (os.path.join(BASE_DIR, "raporlar", "siu2027", "siu2027_bildiri.tex"), "siu2027_bildiri.tex")
]

for src, name in docs_to_copy:
    if os.path.exists(src):
        shutil.copy2(src, os.path.join(TARGET_DIR, "03_Proje_Onerileri_ve_Akademik_Raporlar", name))
print("Copied project proposals and reports.")

# 4. Deney Sonuçları ve Veri Envanteri
results_to_copy = [
    (os.path.join(BASE_DIR, "Gözetimsiz Drift Detection Algoritmaları.xls"), "Gozetimsiz_Drift_Detection_Algoritmalari.xls"),
    (os.path.join(BASE_DIR, "Gözetimsiz Drift Detection Veri Setleri Detayları.xls"), "Gozetimsiz_Drift_Detection_Veri_Setleri_Detaylari.xls"),
    (os.path.join(BASE_DIR, "haftalik-gorusmeler", "Hafta-08", "dokumanlar", "Hafta08_Repo_ve_Sonuclar.xlsx"), "Hafta08_Repo_ve_Sonuclar.xlsx"),
    (os.path.join(BASE_DIR, "haftalik-gorusmeler", "Hafta-08", "dokumanlar", "Hafta08_Veri_Seti_Algoritma_Sonuc_Raporu.md"), "Hafta08_Veri_Seti_Algoritma_Sonuc_Raporu.md"),
    (os.path.join(BASE_DIR, "haftalik-gorusmeler", "Hafta-08", "dokumanlar", "Hafta08_Ek_Testler_Sonuclar_v2.xlsx"), "Hafta08_Ek_Testler_Sonuclar_v2.xlsx"),
    (os.path.join(BASE_DIR, "haftalik-gorusmeler", "Hafta-09", "dokumanlar", "Hafta09_Alibi_Detect_Kume_Deney_Raporu.md"), "Hafta09_Alibi_Detect_Kume_Deney_Raporu.md"),
    (os.path.join(BASE_DIR, "haftalik-gorusmeler", "Hafta-09", "dokumanlar", "Hafta09_Deney_Durum_Tablosu.md"), "Hafta09_Deney_Durum_Tablosu.md"),
    (os.path.join(BASE_DIR, "haftalik-gorusmeler", "Hafta-09", "dokumanlar", "Hafta09_Deney_Envanteri.xlsx"), "Hafta09_Deney_Envanteri.xlsx"),
    (os.path.join(BASE_DIR, "haftalik-gorusmeler", "Hafta-06", "dokumanlar", "ciktilar", "pudd_baseline_log.txt"), "pudd_baseline_log.txt"),
    (os.path.join(BASE_DIR, "haftalik-gorusmeler", "Hafta-06", "dokumanlar", "ciktilar", "river_test_log.txt"), "river_test_log.txt")
]

# also copy Alibi Detect CSV summaries
alibi_csv_dir = os.path.join(BASE_DIR, "haftalik-gorusmeler", "Hafta-09", "dokumanlar", "alibi_detect_kume_sonuclari")
if os.path.exists(alibi_csv_dir):
    for f in os.listdir(alibi_csv_dir):
        if f.endswith(".csv"):
            results_to_copy.append((os.path.join(alibi_csv_dir, f), f"alibi_{f}"))

for src, name in results_to_copy:
    if os.path.exists(src):
        shutil.copy2(src, os.path.join(TARGET_DIR, "04_Deney_Sonuclari_ve_Veri_Envanteri", name))
print("Copied experimental results and envanter.")

# 5. Create ZIP Archive
zip_path = os.path.join(BASE_DIR, "notebooklm_kaynaklari_hazir_paket.zip")
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zipf:
    for root, dirs, files in os.walk(TARGET_DIR):
        for f in files:
            full_p = os.path.join(root, f)
            rel_p = os.path.relpath(full_p, BASE_DIR)
            zipf.write(full_p, rel_p)

print(f"Created ZIP bundle: {zip_path}")
print(f"Total files in notebooklm_kaynaklari: {sum([len(files) for r, d, files in os.walk(TARGET_DIR)])}")
