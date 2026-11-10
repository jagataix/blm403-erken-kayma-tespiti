"""
test_river_suite.py
===================
River Kütüphanesi ve Kavram Kayması Dedektörleri Doğrulama Testi
"""

import datetime
import os
import sys
sys.stdout.reconfigure(encoding='utf-8')

import numpy as np
import river
from river.drift import ADWIN, KSWIN, PageHinkley
from river.drift.binary import DDM, EDDM, FHDDM

output_lines = []

def log(msg=""):
    print(msg)
    output_lines.append(msg)

log("=" * 75)
log("RIVER KÜTÜPHANESİ VE KAVRAM KAYMASI (CONCEPT DRIFT) DOĞRULAMA RAPORU")
log("=" * 75)
log(f"River Sürümü        : {river.__version__}")
log(f"Test Tarihi         : {datetime.date.today():%d.%m.%Y}")
log(f"Öğrenci             : Çağatay ALTINTOPAÇ (230201072)")
log(f"Danışman            : Doç. Dr. Alpaslan Burak İNNER")
log("-" * 75)

log("\n1. KULLANILABİLİR KAVRAM KAYMASI DEDEKTÖRLERİ:")
detectors = {
    "ADWIN (Adaptive Windowing)": ADWIN(delta=0.002),
    "KSWIN (Kolmogorov-Smirnov)": KSWIN(alpha=0.005),
    "Page-Hinkley": PageHinkley(threshold=50),
    "DDM (Drift Detection Method)": DDM(),
    "EDDM (Early Drift Detection Method)": EDDM(),
    "FHDDM (Fast Hoeffding Drift Detection)": FHDDM(),
}

for name, det in detectors.items():
    log(f"  [+] {name:<40} -> Modül: {det.__class__.__module__}")

log("\n" + "-" * 75)
log("2. BENCHMARK DENEYİ: Sentetik Akışta ADWIN ve KSWIN Erken Uyarı Performansı")
log("-" * 75)
log("Senaryo:")
log("  - 0 - 1000. Adımlar   : Kararlı Dağılım ~ Normal(mu=0.0, sigma=1.0)")
log("  - 1000 - 2000. Adımlar: Ani Kavram Kayması (Abrupt Drift) ~ Normal(mu=2.0, sigma=1.0)")

np.random.seed(42)
part1 = np.random.normal(0.0, 1.0, 1000)
part2 = np.random.normal(2.0, 1.0, 1000)
stream = np.concatenate([part1, part2])

adwin = ADWIN(delta=0.002)
kswin = KSWIN(alpha=0.005)

adwin_drifts = []
kswin_drifts = []

for step, val in enumerate(stream):
    adwin.update(val)
    if adwin.drift_detected:
        adwin_drifts.append(step)

    kswin.update(val)
    if kswin.drift_detected:
        kswin_drifts.append(step)

def summarize(name, alarms, true_drift):
    """Kayma öncesi alarmlar YANLIŞ ALARM'dır; Δt kayma SONRASI ilk alarmdan ölçülür."""
    false_alarms = [a for a in alarms if a < true_drift]
    hits = [a for a in alarms if a >= true_drift]
    log(f"  * {name:<5} Yanlış Alarm (kayma öncesi): {len(false_alarms)} {false_alarms[:10]}")
    if hits:
        log(f"  * {name:<5} İlk Doğru Tespit Anı       : {hits[0]}. adım")
        log(f"  * {name:<5} Tespit Gecikmesi (Δt)      : {hits[0] - true_drift} adım")
    else:
        log(f"  * {name:<5} Kayma sonrası tespit       : YOK (kaçırılan kayma)")


log(f"\nSonuçlar (Zemin Gerçeği Kayma Anı: 1000. adım):")
summarize("ADWIN", adwin_drifts, 1000)
summarize("KSWIN", kswin_drifts, 1000)

log("\n" + "-" * 75)
log("3. DENETİMLİ DDM TESTİ (Hata Akışı Simülasyonu)")
log("-" * 75)
# DDM hata akışı: 0 = doğru tahmin, 1 = hata
# İlk 500 adım %5 hata, sonraki 500 adım %40 hata (ani kayma)
error_stream = np.concatenate([
    np.random.binomial(1, 0.05, 500),
    np.random.binomial(1, 0.40, 500)
])

ddm = DDM()
ddm_drifts = []
for step, err in enumerate(error_stream):
    ddm.update(err)
    if ddm.drift_detected:
        ddm_drifts.append(step)

log("  * Zemin Gerçeği Kayma Anı: 500. adım")
summarize("DDM", ddm_drifts, 500)

log("\n" + "=" * 75)
log("GENEL DEĞERLENDİRME: River dedektörleri çalışmaktadır. Kayma öncesi alarmlar")
log("yanlış alarm (FAR) sayılır; Δt yalnızca kayma sonrası ilk alarmdan ölçülür.")
log("=" * 75)

# Dosyaya kaydet (Hafta 6 kanıt logunun üzerine yazmamak için kod/results altına)
output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../results/river_test_log.txt"))
os.makedirs(os.path.dirname(output_path), exist_ok=True)
with open(output_path, "w", encoding="utf-8") as f:
    f.write("\n".join(output_lines))
log(f"\n[OK] Rapor başarıyla kaydedildi: {output_path}")
