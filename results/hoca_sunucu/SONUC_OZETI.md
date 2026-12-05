# BLM403 Hafta 11 — Sunucu Testleri (S1–S6) Teknik Özeti ve Bildiri / Görev Yönlendirmesi

**Öğrenci:** Çağatay ALTINTOPAÇ (230201072) · **Danışman:** Doç. Dr. Alpaslan Burak İNNER · **Tarih:** 5 Aralık 2026
**Konum:** `haftalik-gorusmeler/Hafta-11/dokumanlar/sonuclar/` (toplu arşiv: `BLM403_Hoca_Sonuclari_230201072.zip`)

---

## 1. Sunucu Koşuları Özeti (S1–S6)

Bütün testler `BLM403_Hoca_Test_Paketi_230201072.zip` (`kod` commit `4795b12`) üzerinden `aidcare` (32 vCPU, 62 GB RAM, RTX 5000 Ada 32 GB, Java 21) ve `BILG-MS-7B17` (16 vCPU, 62 GB RAM, 2× RTX 2080 Ti) sunucularında tamamlandı:

| Kod | Test | Kapsam | Makine | Çıktı Konumu (`sonuclar/`) | Ana Bulgu |
|---|---|---|---|---|---|
| **S1** | Test C (MOA gecikmeli) | 30 tohum × 2 senaryo × 4 gecikme × 7 MOA dedektörü | `aidcare` | `hoca_30tohum/C_*` | `prior` `L=5000` iken `MMD-permutasyon` öne geçme: **ADWIN +9.51** `[9.13, 9.89]`, **DDM +9.86** `[9.17, 10.55]`, **EDDM +10.00** `[8.26, 11.74]`, **HDDM_A +8.82** `[8.26, 9.38]`, **RDDM +7.97** `[7.36, 8.59]`, **HDDM_W +7.13** `[6.41, 7.85]`, **STEPD +4.23** `[3.58, 4.89]` parça. |
| **S2** | Test E, F, G, H (dış rakipler) | 30 tohum × 5 akış (13 rakip) | `aidcare` (E, F) + `BILG-MS-7B17` (G, H) | `hoca_30tohum/{E_alibi,F_frouros,G_menelaus,H_d3}_*` | 5 akış ort. F1: **alibi MMDDrift 0.717**, **BİZİM MMD-permutasyon 0.704**, **alibi LSDD 0.668**, **alibi KS 0.660**, **frouros Welch 0.641**, **frouros MWU 0.631**, **BİZİM bölge-ADWIN 0.533**, **D3 (w=100) 0.421** (FAR 1.51–2.65), **menelaus HDDDM 0.419**. |
| **S3** | Ham piksel ablasyonu | 30 tohum (`prior`, `concept`) | `aidcare` | `hoca_30tohum/week07/*` | `prior`: ResNet-18 **3.90/4** (perm, gecikme **0.192** parça, 0 FP) ve **4.00/4** (bölge, **0.908** parça, 0 FP) yakalarken ham piksel **2.367/4** (perm, gecikme **3.764**, 0.667 FP) ve **2.133/4** (bölge, **7.667**) düzeyinde kalıyor. |
| **S4** | Test I (Failing Loudly) | 100 tekrar × 23 kayma × 7 n (64.400 satır) | `aidcare` | `hoca_30tohum/I_fl_*` | `n=1000` tespit oranı (BİZİM ResNet-18 vs ham piksel / KS / LSDD): **gn 0.811** vs 0.237 / 0.756 / 0.671; **img 0.814** vs 0.330 / 0.739 / 0.750; **ko 0.387** vs 0.183 / 0.240 / 0.350; **CIFAR-10.1 1.000** vs 0.160 / 0.840 / 0.990. `rand` (FPR): **0.03–0.07** (`n=1000`'de **0.050**). |
| **S5** | PUDD tam protokol | 100 bölüm (CIFAR-10) | `aidcare` | `hoca_30tohum/pudd/*` | PUDD (anında etiket): recall **0.615**, F1 **0.625**, MDT **1.919**, FAR **0.136**, ort. doğruluk **0.775**. BİZİM `MMD-permutasyon` ve karıştırılmış `bölge-ADWIN`: **0.000** alarm (beklenen; `P(X)` sabit). *(PUDD sıralı akışında parça içi sıralılık nedeniyle bölge-ADWIN 99 alarm üretiyor — önceki bulgu doğrulandı.)* |
| **S6** | Çevrimiçi MMD (`MMDDriftOnline`) | 10 tohum × 5 akış | `BILG-MS-7B17` | `hoca_online/E_alibi_*` | `MMDDriftOnline` F1 / FAR: `prior` **0.605 / 0.072**, `concept` **0.121 / 0.066**, `owdsg_ani` **0.608 / 0.086**, `owdsg_yumusak` **0.910 / 0.030**, `owdsg_yeni_sinif` **0.508 / 0.096**. *(Not: 50 koşudan yalnızca `prior tohum=0` 30 dk sınırına takıldı; `tamamlandi=False`, F1=0.0.)* |

---

## 2. SİU 2027 Bildirisi (`siu2027_bildiri_anonim.tex`) İçin Güncellenecek Noktalar

1. **§V Bulgular — Etiket gecikmesi (kırmızı `\todo` notunu kapat):**
   - Eski 3 tohumluk metin: *"ADWIN, DDM, HDDM ve RDDM'den 9.2–9.9 parça önce"*.
   - **30 tohumluk gerçek veriler (`C_lead_time.csv` ve `C_lead_time_ham.csv`):**
     - `L=1`: etiketli `ADWIN` (`-0.14` parça, %95 GA `[-0.30, +0.03]`) ve `RDDM` (`-0.06`, `[-0.25, +0.12]`) permütasyon testiyle eşzamanlı/hafif öndeyken, `DDM` (`+1.00`), `STEPD` (`+0.57`) ve `EDDM` (`+3.86`) daha geçtir.
     - `L=500`: `MMD-permutasyon` tüm dedektörlerin önüne geçer (**0.86–4.77 parça**).
     - `L=5000`: `MMD-permutasyon` sırasıyla **ADWIN'den 9.51** (`[9.13, 9.89]`), **DDM'den 9.86** (`[9.17, 10.55]`), **EDDM'den 10.00** (`[8.26, 11.74]`), **HDDM_A'dan 8.82** (`[8.26, 9.38]`), **RDDM'den 7.97** (`[7.36, 8.59]`), **HDDM_W'den 7.13** (`[6.41, 7.85]`) ve **STEPD'den 4.23** (`[3.58, 4.89]`) parça önce alarm verir. *(Şekil 2 için `C_lead_time_ham.csv` üzerinden %95 GA bantlı grafik üret.)*
2. **§V Bulgular — Dış geçerlilik paragrafı:**
   - *"referans bir MMD uygulaması (3 tohum) ile yöntemimiz (30 tohum)"* ifadesi artık **her ikisi de 30 tohum** olarak güncellenebilir (`alibi MMDDrift` 5 akış ort. F1 **0.717**, `BİZİM MMD-permutasyon` **0.704**).
   - **Tablo 2 (`Görüntü Kaymalarında Tespit Oranı`):** Başlıktaki `(n=1000, 20 Tekrar)` yerine **`100 Tekrar`** ve `I_fl_aile_ozet.csv` değerleri yazılacak (`n=1000`):
     - Gauss gürültüsü: **0.81** | 0.24 | 0.76 | 0.67
     - Geometrik dönüşüm: **0.81** | 0.33 | 0.74 | 0.75
     - Sınıf çıkarma: **0.39** | 0.18 | 0.24 | 0.35
     - CIFAR-10.1: **1.00** | 0.16 | 0.84 | 0.99
     - Yanlış alarm (`rand`, `n=1000`): **0.050** ($\alpha=0.05$).
3. **§V Bulgular — PUDD paragrafı:**
   - Eski 5 bölümlük ön değerler (*%74 / F1 0.68 / FAR 0.14*) yerine **100 bölüm** tam protokol sonuçları (`pudd_ozet.csv`): recall **0.62** (0.615), F1 **0.63** (0.625), FAR **0.14** (0.136), ort. doğruluk **0.78** (0.775) olarak güncellenebilir.
4. **S3 Ablasyonu (30 tohum):** `week07_drift_summary.csv` ile ham piksel ablasyonu artık 30 tohumlu ve 0.192 → 3.764 parça gecikme artışı / 3.90 → 2.37 tespit düşüşü olarak netleştirilebilir.

---

## 3. Danışman Yanıtları (`Hafta_11_Gorevler.md` §D S4)

1. **SİU kulvarı:** **Kulvar 4 (Makine Öğrenmesi ve Yapay Zekâ)** seçilsin (*Denetimsiz ve Üretken Modeller* veya *İşaret/İmge İşleme Uygulamaları için ML/DL*).
2. **Yeni sınıf için ayar değişikliği:** `T4` karar kuralında hem `K=5` hem `γ×4` diğer akışları bozduğu / güven aralığı sıfırı içerdiği için **varsayılan ayarlar (`K=10`, `γ×1`) korunsun**; bu bulgu bildiride sınır/ablasyon notu olarak raporlansın.
3. **ELEC2 sonucunun bildirideki yeri:** Mevcut taslaktaki gibi *Tartışma ve Sonuç* bölümünde yöntemin üçüncü sınırı (anlamlılık testi yerine etki büyüklüğü eşiği gerektirmesi) olarak kalsın; `T3` tamamlandığında sonuçları ayrıca rapora ve envantere işlenir.

---

## 4. Kalan Öğrenci İşleri (9 Aralık Toplantısı Öncesi)

- [ ] `T3` (ELEC2 etki büyüklüğü eşiği) ve `T7` (PUDD gecikmeli etiket `L>0`) yerel koşularını tamamla.
- [ ] `C_lead_time_ham.csv` üzerinden Şekil 2'yi (`%95 GA` bantlı lead-time grafiği) üret ve `siu2027_bildiri_anonim.tex` içindeki 30 tohum / 100 tekrar / 100 bölüm güncellemelerini yapıp Overleaf'te 4 sayfa sınırını doğrula.
- [ ] `Hafta11_Deney_Envanteri.xlsx` (S1–S6 satırları eklendi; `T3` ve `T7` bitince onları da ekle), Hafta 11 raporu ve sunumunu tamamlayıp GitHub'a commit/push yap.
