"""
Test I hazırlığı — Failing Loudly kaymaları ve CIFAR-10.1 için ResNet-18 gömmeleri
=================================================================================
ANA .venv ile (GPU) bir kez çalıştırılır:  .venv\\Scripts\\python.exe dis_testler\\hazirla_I_gommeler.py

CIFAR-10 TEST kümesinin (10.000) tamamı için temiz ve kaymış gömmeler üretilir. Test I her koşuda görselleri
rastgele kaynak/hedef yarılarına böler: referans temiz kaynak yarısından, hedef DİĞER yarının kaymış hâlinden.
Sabit bir 5000/5000 bölme, iki sonlu havuz arasındaki örnekleme farkı yüzünden kayma yokken de %9–20 alarm
üretiyordu (güçlü testler havuz farkını görüyor); her koşuda yeniden bölme bunu giderir.
Kayma tanımları Rabanser, Günnemann ve Lipton (NeurIPS 2019) reposundan alınır
(repolar/failing-loudly/shift_applicator.py, data_utils.py):
  gn_{small,medium,large}_{0.1,0.5,1.0} : Gauss gürültüsü, std = {1, 10, 100}/255, görsellerin δ kesrine
  img_{small,medium,large}_{0.1,0.5,1.0}: rastgele afin dönüşüm (döndürme, kaydırma, kesme, yakınlaştırma,
                                          yatay/dikey çevirme), görsellerin δ kesrine
  ko_*  (sınıf 0'ın δ kesrini çıkarma)  : yeni görsel gerektirmez; test sırasında temiz hedef yarısından örneklenir
  cifar10.1                              : Recht ve ark. (2019) CIFAR-10.1 v6, 2000 yeni toplanmış görsel (doğal kayma)
Keras ImageDataGenerator yerine (TF1/Keras 2.2 kurulamıyor) aynı parametrelerle scipy.ndimage afin dönüşüm
kullanılır; dolgu kipi Keras'taki gibi 'nearest'. Rastgele değişkenler Keras'taki gibi örneklenir.

Çıktı: kod/data/failing_loudly/  (her kayma için gomme_<ad>.npy float16 (N,512), piksel_<ad>.npy uint8 (N,768) =
16x16x3'e ortalama havuzlanmış ham piksel (ablasyon için), etiket_<ad>.npy)
"""

import argparse
import os
import pickle
import sys
import time
from math import ceil

import numpy as np

KOD = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, KOD)
CIFAR = os.path.join(KOD, "data", "raw", "cifar-10-batches-py", "test_batch")
C101 = os.path.join(KOD, "..", "repolar", "CIFAR-10.1", "datasets")
CIKTI = os.path.join(KOD, "data", "failing_loudly")

# shift_applicator.py: image_generator(x, dims, rot, width, height, shear, zoom, hflip, vflip, delta)
IMG = {"small": (10, 0.05, 0.05, 0.1, 0.1, False, False),
       "medium": (40, 0.2, 0.2, 0.2, 0.2, True, False),
       "large": (90, 0.4, 0.4, 0.3, 0.4, True, True)}
GN = {"small": 1.0, "medium": 10.0, "large": 100.0}
DELTA = (0.1, 0.5, 1.0)


def cifar_test():
    with open(CIFAR, "rb") as f:
        d = pickle.load(f, encoding="latin1")
    x = d["data"].reshape(-1, 3, 32, 32).transpose(0, 2, 3, 1).astype(np.float32) / 255.0   # NHWC [0,1]
    return x, np.array(d["labels"])


def gaussian_noise_subset(x, noise_amt, rng, normalization=255.0, delta_total=1.0):
    """data_utils.gaussian_noise_subset ile aynı (düzleştirilmiş görsel, kırpma [0,1])."""
    x = x.copy()
    idx = rng.choice(x.shape[0], ceil(x.shape[0] * delta_total), replace=False)
    xm = x[idx]
    x[idx] = np.clip(xm + rng.normal(0, noise_amt / normalization, xm.shape), 0.0, 1.0)
    return x


def _afin(img, rng, rot, wr, hr, shear, zoom, hflip, vflip):
    """Keras apply_affine_transform eşdeğeri (kanal sonda, dolgu 'nearest')."""
    from scipy import ndimage
    h, w = img.shape[:2]
    theta = np.deg2rad(rng.uniform(-rot, rot))
    tx = rng.uniform(-hr, hr) * h
    ty = rng.uniform(-wr, wr) * w
    sh = np.deg2rad(rng.uniform(-shear, shear))
    zx, zy = rng.uniform(1 - zoom, 1 + zoom, 2)
    M = np.array([[np.cos(theta), -np.sin(theta), 0], [np.sin(theta), np.cos(theta), 0], [0, 0, 1]])
    M = M @ np.array([[1, 0, tx], [0, 1, ty], [0, 0, 1]])
    M = M @ np.array([[1, -np.sin(sh), 0], [0, np.cos(sh), 0], [0, 0, 1]])
    M = M @ np.array([[zx, 0, 0], [0, zy, 0], [0, 0, 1]])
    o_x, o_y = h / 2 - 0.5, w / 2 - 0.5
    M = np.array([[1, 0, o_x], [0, 1, o_y], [0, 0, 1]]) @ M @ np.array([[1, 0, -o_x], [0, 1, -o_y], [0, 0, 1]])
    out = np.stack([ndimage.affine_transform(img[..., c], M[:2, :2], M[:2, 2], order=1, mode="nearest")
                    for c in range(img.shape[2])], axis=-1)
    if hflip and rng.random() < 0.5:
        out = out[:, ::-1]
    if vflip and rng.random() < 0.5:
        out = out[::-1]
    return np.clip(out, 0.0, 1.0)


def image_generator(x, rng, params, delta):
    x = x.copy()
    idx = rng.choice(x.shape[0], ceil(x.shape[0] * delta), replace=False)
    for i in idx:
        x[i] = _afin(x[i], rng, *params)
    return x


def gomme(extractor, x_nhwc):
    import torch
    t = torch.from_numpy(np.ascontiguousarray(x_nhwc.transpose(0, 3, 1, 2))).float()
    return extractor.extract_features(t, batch_size=256).astype(np.float16)


def piksel(x_nhwc):
    """16x16x3 ortalama havuzlama -> 768 boyut, uint8."""
    n = x_nhwc.shape[0]
    p = x_nhwc.reshape(n, 16, 2, 16, 2, 3).mean(axis=(2, 4))
    return np.round(p.reshape(n, -1) * 255).astype(np.uint8)


def main(args):
    from src.feature_extractor import ResNet18FeatureExtractor
    os.makedirs(CIKTI, exist_ok=True)
    x, y = cifar_test()
    ext = ResNet18FeatureExtractor()
    print("aygıt:", ext.device, flush=True)

    varyantlar = {"temiz": (lambda: x, y)}
    for i, (b, amt) in enumerate(GN.items()):
        for j, d in enumerate(DELTA):
            varyantlar[f"gn_{b}_{d}"] = ((lambda amt=amt, d=d, s=10 * i + j:
                                          gaussian_noise_subset(x, amt, np.random.default_rng(100 + s), delta_total=d)),
                                         y)
    for i, (b, prm) in enumerate(IMG.items()):
        for j, d in enumerate(DELTA):
            varyantlar[f"img_{b}_{d}"] = ((lambda prm=prm, d=d, s=10 * i + j:
                                           image_generator(x, np.random.default_rng(200 + s), prm, d)),
                                          y)
    c_x = np.load(os.path.join(C101, "cifar10.1_v6_data.npy")).astype(np.float32) / 255.0
    c_y = np.load(os.path.join(C101, "cifar10.1_v6_labels.npy"))
    varyantlar["cifar10.1"] = (lambda: c_x, c_y)

    for ad, (uret, et) in varyantlar.items():
        yol = os.path.join(CIKTI, f"gomme_{ad}.npy")
        if os.path.exists(yol) and not args.yeniden:
            print("var:", ad, flush=True)
            continue
        bas = time.time()
        xv = uret()
        np.save(yol, gomme(ext, xv))
        np.save(os.path.join(CIKTI, f"piksel_{ad}.npy"), piksel(xv))
        np.save(os.path.join(CIKTI, f"etiket_{ad}.npy"), np.asarray(et))
        print(f"{ad:20s} {len(xv)} görsel  {time.time() - bas:.1f} s", flush=True)
    print("tamam ->", CIKTI)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--yeniden", action="store_true", help="var olan gömmeleri yeniden üret")
    main(p.parse_args())
