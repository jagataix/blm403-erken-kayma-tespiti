# BLM403 Araştırma Problemleri — Görsel Veri Akışlarında Erken Kavram Kayması Tespiti ve Adaptasyonu

**Öğrenci:** Çağatay ALTINTOPAÇ (230201072) — I. Öğretim  
**Danışman:** Doç. Dr. Alpaslan Burak İNNER  
**Dönem:** 2026–2027 Güz Yarıyılı  
**Hedef Yayın:** 35. IEEE SİU 2027 Konferansı  

---

## 1. Proje Özeti
Bu proje, yüksek boyutlu görsel veri akışlarında (visual data streams) etiketlerin olmadığı (unlabeled) veya gecikmeli olarak elde edildiği (delayed feedback / verification latency) gerçek dünya senaryolarında, kavram kaymalarını (concept drift) erken aşamada yakalamak ve modele adaptasyon sağlamak amacıyla geliştirilmiş derin bir tespit mimarisidir.

---

## 2. Dizin Yapısı
```text
kod/
├── requirements.txt            # Python bağımlılıkları (PyTorch CUDA, River, SciPy vb.)
├── README.md                   # Kurulum ve çalıştırma talimatları
├── data/
│   ├── raw/                    # İndirilen ham CIFAR-10 verileri
│   └── cifar10_cd/             # Üretilen 100 parçalık görsel akış dizilimi
├── notebooks/
│   ├── 01_cifar10_cd_eda.ipynb # Keşifsel veri analizi ve görselleştirme
│   └── 02_drift_experiments.ipynb # Drift mesafe analizleri ve erken uyarı testleri
├── src/
│   ├── __init__.py
│   ├── stream_generator.py     # CIFAR-10-CD Markov kayma akış simülatörü
│   ├── feature_extractor.py    # ResNet-18 dondurulmuş derin özellik çıkarıcı (512-D)
│   ├── drift_engine.py         # MMD & Wasserstein mesafesi + ADWIN erken uyarı motoru
│   ├── latency_simulator.py    # Doğrulama gecikmesi (L adımlık tampon) simülatörü
│   └── ensemble_manager.py     # FIFO tamponlama ve DWM adaptif topluluk modeli
├── tests/
│   └── test_drift_engine.py    # Birim testler
└── results/
    ├── benchmark_table.csv     # Monte Carlo deney sonuçları
    └── plots/                  # Vektörel grafikler (.png / .pdf)
```

---

## 3. Kurulum ve Çalıştırma

### Sanal Ortamı Aktifleştirme (Windows PowerShell):
```powershell
.\.venv\Scripts\Activate.ps1
```

### Akış Simülatörünü Test Etme:
```powershell
python src/stream_generator.py
```

### Derin Özellik Çıkarıcıyı Test Etme:
```powershell
python src/feature_extractor.py
```

### Dağılım Mesafesi & Erken Uyarı Motorunu Test Etme:
```powershell
python src/drift_engine.py
```

### Birim Testleri Çalıştırma:
```powershell
python -m pytest tests/
```

### Hafta 7 Kayma Tespiti Deneyi (ResNet-18 + MMD):
```powershell
python scripts/run_week07_drift_experiment.py --seeds 3     # hızlı deneme
python scripts/run_week07_drift_experiment.py --seeds 30    # Monte Carlo
```
İlk çalıştırmada 50.000 görselin ResNet-18 gömmeleri `data/cifar10_cd/resnet18_train_features.npy`
dosyasına önbelleğe alınır. Sonuçlar `results/week07_*.csv` ve `results/plots/week07_mmd_scores.png`.

---

## 4. Akış Senaryoları (Önemli)

| Senaryo | Ne kayar? | Etiketsiz tespit mümkün mü? | Rolü |
|---|---|---|---|
| `scenario="concept"` (orijinal PUDD CIFAR-10-CD) | Yalnızca P(Y\|X): her parçada sınıflar dengeli, sadece "pozitif" sınıf kümesi değişir | **Hayır** (Hu et al., 2020) | Negatif kontrol, gecikmeli etiket modülünün gerekçesi |
| `scenario="prior"` | P(X) ve P(Y\|X): ilgi duyulan sınıflar akışta daha sık görülür (`positive_share`) | Evet | Önerilen MMD erken uyarı motorunun ana değerlendirmesi |

---

## 5. Canlı Demo — Prototip (Hafta 8)
Etiketsiz erken uyarı (ResNet-18 + MMD) ile gecikmeli etiketli DDM'i aynı akışta yan yana gösterir.
Ekranda o parçadan örnek görseller, MMD² skoru ve alarm zaman çizelgesi canlı güncellenir; sonunda
her gerçek kayma için "kim kaç parça sonra alarm verdi" tablosu yazılır.

```powershell
python demo/demo_erken_uyari.py                          # prior senaryosu, etiket gecikmesi L=5000
python demo/demo_erken_uyari.py --senaryo concept        # sınır durum: yalnızca P(y|x) değişiyor
python demo/demo_erken_uyari.py --gecikme 1000           # farklı etiket gecikmesi
python demo/demo_erken_uyari.py --kaydet demo.mp4        # video kaydı (results/demo/)
```

Örnek çıktı (prior, L=5000, tohum 0):

| Dedektör | kayma@20 | kayma@40 | kayma@60 | kayma@80 |
|---|---|---|---|---|
| BİZİM MMD-permütasyon (etiketsiz) | +1.0 parça | +1.0 | +2.0 | +1.0 |
| BİZİM bölge-ADWIN (etiketsiz) | +1.5 | +1.8 | +3.5 | +0.8 |
| DDM (etiketli, L=5000) | +11.6 | +11.1 | +13.4 | +4.4 |

`concept` senaryosunda P(X) değişmediği için etiketsiz dedektörler alarm vermez; bu yöntemin bilinen
sınırıdır ve demoda açıkça gösterilir.

## 5b. İzleme Paneli — Streamlit (Hafta 12)
Canlı demonun tarayıcıda çalışan, ayarlanabilir sürümü. Üç sekme: **Canlı izleme** (akan görseller, MMD² skoru,
alarm zaman çizelgesi, K-Means bölge oranları, gecikmeli DDM doğruluğu, kayma başına özet), **Kıyaslama sonuçları**
(S1 lead time grafiği, S2–S6 ve T7 tabloları; `results/` dosyalarından), **Nasıl çalışır**.

```powershell
.venv\Scripts\python.exe -m pip install streamlit==1.68.0   # bir kez
.venv\Scripts\streamlit.exe run panel\app.py               # ya da: panel_baslat.bat  ->  http://localhost:8501
```

Docker (CPU; veri imaja konmaz, `data/` ve `results/` salt okunur bağlanır):

```powershell
docker compose up --build        # http://localhost:8501
```

Dosyalar: `panel/app.py` (arayüz), `panel/cekirdek.py` (akış + dedektör mantığı, `tests/test_panel.py`),
`Dockerfile`, `compose.yaml`, `requirements-panel.txt`, `.streamlit/config.toml` (yalnızca localhost).
Adım adım kullanım kılavuzu: `arastirma-problemleri/03_Fizibilite_ve_Prototip/izleme_paneli/`.

## 6. Dış Testler (Hafta 7–8)
`dis_testler/` klasörü: 9 dış repo/kütüphane ile karşılaştırma (A–I). Ayrıntı: `dis_testler/README.md`.
