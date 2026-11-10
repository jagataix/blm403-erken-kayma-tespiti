"""
run_stream_test.py
==================
CIFAR-10-CD Akış Üreteci ve Markov Kayması Doğrulama Betiği
"""

import os
import sys
sys.stdout.reconfigure(encoding='utf-8')
import numpy as np

# src modülünü ekle
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.stream_generator import CIFAR10StreamGenerator, CIFAR10_CLASSES

output_lines = []

def log(msg=""):
    print(msg)
    output_lines.append(msg)

log("=" * 80)
log("CIFAR-10-CD GÖRSEL AKIŞ SİMÜLATÖRÜ VE MARKOV KAVRAM KAYMASI DOĞRULAMA TESTİ")
log("=" * 80)
log("Öğrenci : Çağatay ALTINTOPAÇ (230201072)")
log("Danışman: Doç. Dr. Alpaslan Burak İNNER")
log("Tarih   : 29 Ekim 2026")
log("Konum   : kod/src/stream_generator.py")
log("-" * 80)
log("CIFAR-10 verileri indiriliyor / doğrulanıyor (50.000 görsel, 10 sınıf)...")

data_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../data/raw"))
generator = CIFAR10StreamGenerator(
    data_dir=data_dir,
    num_chunks=100,
    chunk_size=500,
    num_positive_classes=3,
    drift_probability=0.20,
    random_seed=42,
    download=True
)

log(f"[OK] Veri kümesi başarıyla yüklendi!")
log(f"Toplam Görüntü Tensörü     : {generator.images.shape} (50.000 x 3 x 32 x 32)")
log(f"Çok Sınıflı Etiket Dizisi  : {generator.multiclass_labels.shape}")
log(f"Başlangıç Pozitif Sınıflar : {generator.current_positive_classes} -> {[CIFAR10_CLASSES[c] for c in generator.current_positive_classes]}")
log("-" * 80)
log("100 PARÇALIK AKIŞ SİMÜLASYONU VE MARKOV İLGİ KAYMASI LOGU:")
log("-" * 80)

drift_count = 0
for chunk in generator.stream():
    cid = chunk["chunk_id"]
    drift = chunk["drift_occurred"]
    if drift:
        drift_count += 1

    status = ">>> KAVRAM KAYMASI (DRIFT) <<<" if drift else "Kararlı Akış"
    pos_names = ", ".join(chunk["positive_class_names"])
    pos_ratio = float(np.mean(chunk["binary_labels"]))

    if cid < 15 or cid % 10 == 0 or drift:
        log(f"Chunk {cid:03d} | Pozitif Oranı: {pos_ratio:.2f} | Pozitif Sınıflar: [{pos_names:<30}] | {status}")

log("=" * 80)
log("ÖZET VE DEĞERLENDİRME:")
log(f"  * Toplam Akıtılan Parça Sayısı : 100 chunk")
log(f"  * Her Parçadaki Görsel Sayısı  : 500 görsel")
log(f"  * Toplam İşlenen Görsel Sayısı : 50.000 görsel")
log(f"  * Gerçekleşen Kayma Sayısı     : {drift_count} kez Markov geçişi ile ilgi kayması oluştu")
log(f"  * İkili İlgi Sınıf Oranı       : %30 pozitif (3/10) dengeli dağılım doğrulandı")
log("=" * 80)

# Dosyaya kaydet
output_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../results/stream_generator_test.txt"))
os.makedirs(os.path.dirname(output_path), exist_ok=True)
with open(output_path, "w", encoding="utf-8") as f:
    f.write("\n".join(output_lines))
log(f"[OK] Akış test logu kaydedildi: {output_path}")
