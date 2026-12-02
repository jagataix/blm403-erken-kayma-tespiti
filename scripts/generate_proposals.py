# -*- coding: utf-8 -*-
"""
generate_proposals.py
Generates the comprehensive Master Project Proposal and weekly proposal evolution updates.
"""

import os

BASE_DIR = r"C:\Users\cagat\OneDrive\Desktop\230201072 - ÇAĞATAY ALTINTOPAÇ"

MASTER_PROPOSAL = """# BLM403 Araştırma Problemleri — Güncel Proje Önerisi ve Araştırma Raporu (Hafta 09 Sonu)

**Proje Başlığı:** Gecikmeli Doğrulamalı Görsel Veri Akışlarında Derin Temsil Tabanlı Erken Kavram Kayması Tespiti ve Adaptasyon Sınırları  
**Öğrenci / Yürütücü:** Çağatay ALTINTOPAÇ (Öğrenci No: 230201072)  
**Akademik Danışman:** Doç. Dr. Alpaslan Burak İNNER  
**Kurum:** Kocaeli Üniversitesi Mühendislik Fakültesi, Bilgisayar Mühendisliği Bölümü  
**Dönem:** 2026–2027 Güz Yarıyılı  
**Tarih:** 21 Kasım 2026 (Hafta 09 Sonu İlerleme Durumu)  
**Klasör Konumu:** `arastirma-problemleri/01_AP_Raporu/GUNCEL_PROJE_ONERISI_HAFTA09.md` ve `haftalik-gorusmeler/Hafta-09/dokumanlar/`

---

## 1. Yönetici Özeti ve Projenin Evrimi

Bu doküman, dönemin başında sunulan `ap_öneri.pdf` (Hafta 02) ve `ap_öneri_2.pdf` (Hafta 04) tekliflerinin; 1. Ara Teslim'de elde edilen **88.3 (Pekiyi)** kuramsal başarısının ve Hafta 06–09 arasında icra edilen kapsamlı kodlama, test ve deneylerin ardından **güncellenmiş nihai proje önerisi ve araştırma metnidir**.

Başlangıçta genel bir "etiketsiz kavram kayması tespiti" olarak çerçevelenen çalışma, 7. haftada keşfedilen **P(X) değişmezliği kuramsal kısıtı**, 8. haftada tamamlanan **8 açık kaynak repo benchmarkı** ve 9. haftada icra edilen **doğrulama gecikmesi ($L$) ve hibrit uyarlama deneyleri** neticesinde olgunlaşmış ve özgün katkısı kristalize edilmiştir.

---

## 2. Problem Tanımı ve Matematiksel Temeller

### 2.1 Doğrulama Gecikmesi (Verification Latency) Paradoksu
Akan veri madenciliğinde bir $t$ zaman adımında gelen veri örneği $x_t \in \mathcal{X}$ model tarafından tahmin edilir ($\hat{y}_t$). Literatürdeki denetimli dedektörlerin (DDM, EDDM, ADWIN-error) aksine, gerçek dünya uygulamalarında $y_t$ gerçek sınıf etiketi anında gelmez; bir gecikme penceresi $L$ ($t + L$) sonrasında temin edilir veya aşırı doğrulama gecikmesinde (Extreme Verification Latency - EVL) hiç gelmez:
$$y_t \text{ etiketinin gelişi: } t_{\text{varış}} = t + L \quad (L \gg 0 \text{ veya } L = \infty)$$

### 2.2 Kavram Kayması ve Ayrışım Mekanizması
Ortak olasılık dağılımı $P_t(X, Y)$ Bayes teoremine göre iki bileşene ayrılır:
$$P_t(X, Y) = P_t(X) \cdot P_t(Y|X)$$
- **Kovaryans Kayması (Covariate / Prior Shift):** $P_t(X) \neq P_{t+\Delta}(X)$, ancak $P(Y|X)$ sabittir. Girdi dağılımı kayar.
- **Gerçek Kavram Kayması (Real Concept Drift):** $P_t(Y|X) \neq P_{t+\Delta}(Y|X)$. Karar kuralı değişir.

### 2.3 Kritik Metodolojik Keşif: Hu ve ark. (2020) Teoremi ve Orijinal CIFAR-10-CD Çıkmazı
Hafta 7'de yapılan kod analizinde görülmüştür ki; Lu ve ark. (2025) tarafından sunulan orijinal PUDD CIFAR-10-CD veri akışında her parça (chunk) içerisine her sınıftan tam olarak 50 görsel konulmaktadır. Kayma anında sadece hangi sınıfların "pozitif" sayıldığı ($P(Y|X)$ kuralı) değişmektedir.
- $P(X)$ tamamen sabittir; dolayısıyla MMD, Wasserstein veya yoğunluk tabanlı hiçbir etiketsiz yöntem bu kaymayı **teorik olarak göremez** (Hu et al., 2020, *No Free Lunch Theorem*).
- **Projemizin Getirdiği Çözüm (Çift Senaryolu Kurgu):**
  1. `prior` Senaryosu: İlgi sınıflarının akıştaki oranı değişir ($P(X)$ kayar). Önerilen MMD erken uyarı mekanizmasının ana başarı alanıdır.
  2. `concept` Senaryosu: Yalnızca $P(Y|X)$ değişir. Negatif kontrol olarak kullanılmış ve etiketsiz yöntemlerin teorik sınırını kanıtlamıştır.

---

## 3. Önerilen Sistem Mimarisi

Sistemimiz 4 modüler katmandan teşkil edilmiştir:

```
[Görsel Akış x_t] 
       │
       ▼
[Katman 1: Derin Temsil Çıkarımı (ResNet-18 Feature Extractor)] ──> e_t ∈ ℝ^512
       │
       ▼
[Katman 2: İstatistiksel Dağılım Mesafesi (MMD Drift Engine)] ──> MMD(W_ref, W_curr)
       │
       ▼
[Katman 3: İstatistiksel Erken Uyarı (ADWIN / Eşik Dedektörü)] ──> ERKEN ALARM (Lead-Time)
       │ (Alarm Anında Veri Tamponlama: DynamicBuffer)
       ▼
[Katman 4: Gecikmeli Hibrit Uyarlama (LatencyQueue L + DWM Ensemble)] ──> Adaptasyon
```

1. **Özellik Çıkarımı:** ImageNet üzerinde önceden eğitilmiş dondurulmuş ResNet-18 modeliyle yüksek boyutlu görsel pikseller ($32 \times 32 \times 3$) 512 boyutlu anlamsal embedding uzayına aktarılır.
2. **Dağılım Mesafesi (MMD):** Referans pencere ($W_{ref}$) ile kayan güncel pencere ($W_{curr}$) arasında RBF çekirdekli Maksimum Ortalama Tutarsızlığı (MMD) hesaplanır:
   $$\text{MMD}^2(W_{ref}, W_{curr}) = \frac{1}{|W_{ref}|^2}\sum k(x_i, x_j) - \frac{2}{|W_{ref}||W_{curr}|}\sum k(x_i, y_j) + \frac{1}{|W_{curr}|^2}\sum k(y_i, y_j)$$
3. **Erken Uyarı Kararı:** MMD mesafe serisi ADWIN algoritması veya istatistiksel parametresiz permütasyon testleriyle taranarak kayma anı saptanır.
4. **Hibrit Uyarlama:** Erken alarm anında gelen veriler `DynamicBuffer` tamponunda tutulur; $t+L$ anında etiketler erişilebilir olduğunda yeni bir baz sınıflandırıcı eğitilerek DWM (Dynamic Weighted Majority) topluluğuna eklenir.

---

## 4. Deneysel Sonuçlar ve Elde Edilen Başarılar (Hafta 01 – 09)

### 4.1 Birim Testler ve Yazılım Kalitesi
`tests/test_drift_engine.py` altında 15 adet birim test yazılmış ve PyTorch CUDA ortamında 15/15 tam başarı sağlanmıştır.

### 4.2 17 Sayfalık Kapsamlı Excel Kıyaslama Raporu (Hafta 08)
8 açık kaynak depo ve algoritma kıyaslanmıştır:
- PUDD (Lu et al., 2025)
- River (ADWIN, DDM, EDDM)
- OWDSG (Sentetik 2D akış)
- Cerqueira ABCD
- BrennoMello CapyMOA
- AL_delay (Castellani 2022)

### 4.3 Erken Uyarı (Lead-Time) Başarısı
`prior` senaryosunda MMD + ADWIN mimarimiz, 12 kayma noktasının 12'sini de (%100) başarıyla yakalamıştır. Denetimli DDM'in $L=5000$ gecikmeli etiketlerle alarm verdiği noktadan ortalama **1800 ila 4750 örnek önce** erken alarm üretilmiştir.

### 4.4 Hibrit Uyarlama Analizi ve Bilimsel Sınırların Tespiti (Hafta 09)
7 strateji üzerinden yürütülen $L \in \{500, 2000, 5000\}$ gecikme deneylerinde görülmüştür ki; kavram kayması etiket atama kuralını değiştirdiğinde, etiketler $L$ adım gecikmeli geldikçe hiçbir tamponlama veya topluluk yöntemi bu gecikmeyi aşamaz.
**Bilimsel Katkının Netleştirilmesi:** Projemizin iddiası etiketsiz doğruluk toparlanması değil; modelin hatalı karar vermesini önleyen ve veri akışını koruma moduna alan **"Erken Uyarı (Lead Time)"** üstünlüğüdür.

---

## 5. Proje Yönetimi ve Akademik Çıktılar

| Akademik Çıktı | Kapsam / Hedef | Mevcut Durum |
|---|---|---|
| **TÜBİTAK 2209-A** | 12 Ay, 12.000 TL Araştırma Projesi | Metin hazırlandı (`2209A_Proje_Metni_Taslak.docx`), 18 Kasım uzatması takipte. |
| **IEEE SİU 2027** | 35. IEEE Sinyal İşleme ve İletişim Uygulamaları Kurultayı | 4 sayfa IEEEtran şablonu ve takvimi hazır (`raporlar/siu2027/`), 1 Şubat 2027 teslim. |
| **Lisans Bitirme Tezi** | BLM403 / BLM404 Araştırma Problemleri ve Bitirme | `bitirme/` klasör iskeleti kuruldu, haftalık dokümantasyon tam. |

---

## 6. Sonraki Haftaların Çalışma Takvimi (Hafta 10 – 15)

- **Hafta 10:** Çoklu veri setlerinde (ELEC2 ve sentetik akışlar) genelleştirme testleri.
- **Hafta 11:** IEEE SİU 2027 bildiri metninin deneysel tablolarının doldurulması.
- **Hafta 12:** Danışman Doç. Dr. Alpaslan Burak İNNER ile makale revizyonu.
- **Hafta 13:** Bitirme tezi taslağının yazımı (`01_Tez_Raporu`).
- **Hafta 14:** İntihal raporu alımı ve son deney loglarının arşivlenmesi.
- **Hafta 15:** Dönem sonu proje sunumu ve bitirme savunması.
"""

# Weekly update note templates for Hafta 6, 7, 8
W06_UPDATE = """# BLM403 Proje Önerisi İlerleme Güncellemesi — Hafta 06

**Öğrenci:** Çağatay ALTINTOPAÇ (230201072)  
**Danışman:** Doç. Dr. Alpaslan Burak İNNER  
**Tarih:** 28 Ekim 2026  

## 1. 1. Ara Teslim Sonrası Öneri Durumu
1. Ara Teslim'de sunulan Problem Tanımı ve Literatür Özeti 88.3 (Pekiyi) notu almıştır. 6. hafta itibarıyla önerilen mimaride şu revizyonlar yapılmıştır:
- Projenin kodlama omurgası rastgele scriptlerden modüler bir Python paketine (`kod/src/`) dönüştürülmüştür.
- Donanım altyapısı olarak Dell G15 üzerindeki NVIDIA RTX GPU PyTorch CUDA ile sisteme entegre edilmiştir.
- Literatür baseline'ı olarak River kütüphanesi ve PUDD (Lu et al., 2025) seçilmiştir.
- Akademik hedef olarak IEEE SİU 2027 konferans bildirisi yazımı takvime eklenmiştir.
"""

W07_UPDATE = """# BLM403 Proje Önerisi İlerleme Güncellemesi — Hafta 07

**Öğrenci:** Çağatay ALTINTOPAÇ (230201072)  
**Danışman:** Doç. Dr. Alpaslan Burak İNNER  
**Tarih:** 4 Kasım 2026  

## 1. Kritik Metodolojik Revizyon: İki Senaryolu Deney Tasarımı
Hafta 7'de yapılan derin analizde, orijinal CIFAR-10-CD akışında $P(X)$'in sabit kaldığı ve yalnızca $P(Y|X)$'in değiştiği keşfedilmiştir. Hu ve ark. (2020) teoremine göre etiketsiz yöntemlerin saf gerçek kaymayı göremeyeceği kanıtlandığından proje önerisine şu kuramsal ekleme yapılmıştır:
- **Çift Senaryo:** 
  1. `prior` Senaryosu: İlgi sınıflarının akıştaki oranı değişir ($P(X)$ kayar). Önerilen MMD + ADWIN modelimizin ana test zeminidir.
  2. `concept` Senaryosu: Negatif kontrol olarak Hu teoreminin sınırlarını deneysel olarak ispatlar.
- ResNet-18 derin özellik çıkarımı ve 15/15 birim test tamamlanmıştır.
"""

W08_UPDATE = """# BLM403 Proje Önerisi İlerleme Güncellemesi — Hafta 08 (Vize)

**Öğrenci:** Çağatay ALTINTOPAÇ (230201072)  
**Danışman:** Doç. Dr. Alpaslan Burak İNNER  
**Tarih:** 11 Kasım 2026  

## 1. Vize Aşaması ve TÜBİTAK 2209-A Entegrasyonu
Proje önerisi bu hafta resmi bir TÜBİTAK 2209-A başvurusuna dönüştürülmüştür:
- `tubitak-2209/2209A_Proje_Metni_Taslak.docx` (18.000 karakter, 12 ay, 12.000 TL bütçe) hazırlanmıştır.
- 8 açık kaynak deponun karşılaştırmalı envanteri (`Hafta08_Repo_ve_Sonuclar.xlsx`) tamamlanmıştır.
- Ana katkı olarak "Erken Uyarı Lead-Time Kazancı" tanımlanmış; modelin denetimli sistemlere göre 1800-4200 örnek önce alarm verdiği gösterilmiştir.
"""

# Save master proposal
p1 = os.path.join(BASE_DIR, "arastirma-problemleri", "01_AP_Raporu", "GUNCEL_PROJE_ONERISI_HAFTA09.md")
p2 = os.path.join(BASE_DIR, "haftalik-gorusmeler", "Hafta-09", "dokumanlar", "GUNCEL_PROJE_ONERISI_HAFTA09.md")
with open(p1, "w", encoding="utf-8") as f:
    f.write(MASTER_PROPOSAL)
with open(p2, "w", encoding="utf-8") as f:
    f.write(MASTER_PROPOSAL)
print(f"Saved master proposal: {p1} and {p2}")

# Save weekly updates
p_w06 = os.path.join(BASE_DIR, "haftalik-gorusmeler", "Hafta-06", "dokumanlar", "Proje_Onerisi_Guncelleme_Hafta06.md")
p_w07 = os.path.join(BASE_DIR, "haftalik-gorusmeler", "Hafta-07", "dokumanlar", "Proje_Onerisi_Guncelleme_Hafta07.md")
p_w08 = os.path.join(BASE_DIR, "haftalik-gorusmeler", "Hafta-08", "dokumanlar", "Proje_Onerisi_Guncelleme_Hafta08.md")

with open(p_w06, "w", encoding="utf-8") as f:
    f.write(W06_UPDATE)
with open(p_w07, "w", encoding="utf-8") as f:
    f.write(W07_UPDATE)
with open(p_w08, "w", encoding="utf-8") as f:
    f.write(W08_UPDATE)
print("Saved weekly proposal evolution notes.")
