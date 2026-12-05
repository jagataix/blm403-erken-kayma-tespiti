# BILG-MS-7B17 Test Durum Raporu

**Makine:** BILG-MS-7B17 (16 vCPU, 62 GB RAM, 2x RTX 2080 Ti)  
**Çalışma Dizini:** `/home/binner2/blm403_test/BLM403_Hoca_Test_Paketi/proje/kod`  
**Rapor Tarihi:** 2026-12-03 12:11 (+03:00)

---

## 1. Veri Hazırlığı ve Önbellek Adımları

| Adım | Açıklama | Başlangıç | Bitiş | Süre | Durum | Log Dosyası |
|---|---|---|---|---|---|---|
| 2a | CIFAR-10 indirme (`data/raw`) | 00:00:23 | 00:18:56 | ~18 dk 33 sn | Başarılı (exit 0) | `logs/step2a_cifar10.log` |
| 2b | ResNet-18 gömmeleri (`run_week07_drift_experiment.py --seeds 1`) | 00:19:00 | 00:20:31 | ~1 dk 31 sn | Başarılı (exit 0) | `logs/step2b_resnet18.log` |
| 2c | S2 dedektör önbelleği (30 tohum, `results/hoca_30tohum`) | 00:20:37 | 00:34:02 | ~13 dk 25 sn | Başarılı (exit 0) | `logs/step2c_onbellek_30.log` |
| 2d | S6 dedektör önbelleği (10 tohum, `results/hoca_online`) | 00:34:05 | 00:38:36 | ~4 dk 31 sn | Başarılı (exit 0) | `logs/step2d_onbellek_10.log` |

---

## 2. Ana Testler (Paralel Koşu)

| Test | Komut | Başlangıç | Bitiş | Süre | Durum | Hata / Not |
|---|---|---|---|---|---|---|
| **S2-H** | `BLM403_SONUC="$PWD/results/hoca_30tohum" ../blm403_ek/bin/python dis_testler/test_H_d3.py --tohum 30` | 00:38:43 | 03:29:27 | ~2 sa 50 dk 44 sn | Başarılı (exit 0) | Hata yok |
| **S2-G** | `BLM403_SONUC="$PWD/results/hoca_30tohum" ../blm403_ek/bin/python dis_testler/test_G_menelaus.py --tohum 30 --boyut 32 --kdq_boyut 8` | 00:38:43 | 06:34:54 | ~5 sa 56 dk 11 sn | Başarılı (exit 0) | Hata yok |
| **S6** | `BLM403_SONUC="$PWD/results/hoca_online" ../blm403_ek/bin/python dis_testler/test_E_alibi_detect.py --tohum 10 --online --online_akislar prior concept owdsg_ani owdsg_yumusak owdsg_yeni_sinif --ert 5000 --pencere 100 --n_boot 6000 --sinir_dk 30` | 00:38:43 | 12:11:28 | ~11 sa 32 dk 45 sn | Başarılı (exit 0) | `prior tohum=0` online koşusunda 1 kez süre sınırı aşıldı (`online süre sınırı (30.0 dk) aşıldı, örnek 1025/50000`, toplam 9605 s). Diğer 49 online koşuda süre sınırı aşılmadı, hata/exception yok. |

---

## 3. Üretilen Çıktı Dosyaları ve Doğrulama

- **S2-G (`results/hoca_30tohum/`)**
  - `G_menelaus_kosular.csv`: 83 KB, 751 satır (1 başlık + 5 akış × 30 tohum × 5 dedektör = 750 kayıt)
  - `G_menelaus_ozet.csv`: 2.5 KB, 28 satır
  - Log: `logs/test_G_menelaus.log` (69 KB)

- **S2-H (`results/hoca_30tohum/`)**
  - `H_d3_kosular.csv`: 72 KB, 601 satır (1 başlık + 5 akış × 30 tohum × 4 dedektör = 600 kayıt)
  - `H_d3_ozet.csv`: 2.1 KB, 23 satır
  - Log: `logs/test_H_d3.log` (56 KB)

- **S6 (`results/hoca_online/`)**
  - `E_alibi_kosular.csv`: 37 KB, 301 satır (1 başlık + 5 akış × 10 tohum × 6 dedektör = 300 kayıt)
  - `E_alibi_ozet.csv`: 2.9 KB, 33 satır
  - Log: `logs/test_E_alibi_online.log` (29 KB)
