# Dış Repo Testleri (Hafta 7)

Amaç: Yöntemimizi (ResNet-18 + MMD + permütasyon testi / bölge tabanlı ADWIN) yalnızca kendi
kurduğumuz deneyde değil, **literatürdeki açık kaynak repoların kendi düzeneklerinde** sınamak.
Repo listesi: `haftalik-gorusmeler/Hafta-04/dokumanlar/testgithubları.pdf`.
Repolar `repolar/` klasörüne klonlandı (5 Kasım 2026, `--depth 1`); repo dosyalarında **hiçbir değişiklik yapılmadı**.

| Test | Repo | Ne sınanıyor | Hangi iddiayı güçlendiriyor |
|---|---|---|---|
| **A** | [JKomorniczak/OWDSG](https://github.com/JKomorniczak/OWDSG) | Başka bir grubun akış üreteciyle (ani kayma, yumuşak kayma, yeni sınıf) CIFAR-10 gömmelerinden üretilen akışlarda yöntemimiz | Yöntem kendi senaryomuza özel değil, **genelleniyor** |
| **B** | [vcerqueira/experiments-drift_evaluation](https://github.com/vcerqueira/experiments-drift_evaluation) | Etiketsiz ve çok değişkenli güncel rakip **ABCD** (repodaki ayarlarıyla) ile birebir karşılaştırma; tüm testlerde metrikler bu reponun `EvaluateDriftDetector` sınıfıyla hesaplanıyor | Etiketsiz yöntemler arasında **nerede durduğumuz**, literatür protokolüyle (F1, MDT, NDT, FAR) |
| **C** | [BrennoMello/comparation-partially-delay-drift](https://github.com/BrennoMello/comparation-partially-delay-drift) | Repodaki MOA `EvaluatePrequentialDelayedConceptDrift` düzeneğinde 7 denetimli dedektör, etiket gecikmesi L ∈ {1, 500, 1000, 5000}; bizim akışlarımız ARFF olarak veriliyor | **Lead time**: etiket bekleyenlerden ne kadar erken; `concept` senaryosunda etiketin neden gerekli olduğu |
| **D** | [Castel44/AL_delay](https://github.com/Castel44/AL_delay) | Çalıştırılabilirlik (statik kontrol, kod çalıştırılmaz) | Raporda "neden karşılaştırılamadı" kanıtı |

PUDD (RocStone/PUDD) zaten `PUDD/` klasöründe; CIFAR-10 koşusu Hafta 8 planında.

## Donanım (5 Kasım 2026 kontrolü)
Dell G15 5530 · Intel i7-13650HX (14 çekirdek / 20 iş parçacığı) · 16 GB RAM · RTX 4060 Laptop 8 GB · Java 23 · C: ~19 GB boş.
- Testler **GPU gerektirmez** (ResNet-18 gömmeleri önbellekte); CPU ve RAM yeterli.
- ⚠️ Kontrol anında boş RAM **1.4 GB** idi. Testten önce tarayıcı vb. kapatın (Java 2 GB + Python ~1.5 GB kullanır).
- Disk: ARFF dosyaları ~100 MB (sistem geçici klasöründe), capymoa ~150 MB.

## Çalıştırma (`kod/` klasöründe, sanal ortam aktifken)
```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install capymoa==0.9.0      # yalnızca Test B için, bir kez
python dis_testler\ortam_kontrolu.py      # her şey hazır mı?
python dis_testler\hepsini_calistir.py --testler D A B C --tohum 3
```
Hızlı deneme: `--tohum 1`. Tek test: `python dis_testler\test_A_owdsg.py --tohum 3`.
Her betiğin `--help` çıktısı parametreleri açıklar.

## Çıktılar (`kod/results/dis_testler/`)
- `A_owdsg_kosular.csv`, `A_owdsg_ozet.csv`, `A_owdsg_grafik.png`
- `B_abcd_kosular.csv`, `B_abcd_ozet.csv`
- `C_moa_kosular.csv`, `C_moa_ozet.csv`, `C_lead_time.csv`, `C_lead_time_ham.csv`, `C_moa_grafik.png`
- `D_al_delay_kontrol.txt`
- `<test>_log.txt` (hepsini_calistir.py ile)

## Ortak kurallar (adil karşılaştırma)
- Zaman birimi **örnek indeksi**; 1 parça = 500 örnek. Kayma parçası d ise gerçek kayma = d·500.
- Permütasyon testi parça tamamlanınca karar verdiği için alarm zamanı parçanın **son örneği**;
  ADWIN ve ABCD'de alarmın verildiği örnek.
- PCA ve ölçekleme yalnızca **referans parçadan** (parça 0) öğrenilir: geleceğe bakış yok.
- Cerqueira `max_delay` (kabul penceresi): A ve B'de 2500 örnek (5 parça); C'de 9500 örnek
  (bir sonraki kaymaya kadar), çünkü L=5000'de etiketler 10 parça sonra gelir.
- Cerqueira değerlendiricisi son kaymanın `max_delay` sonrasındaki alarmları saymaz; bu yüzden
  ayrıca `toplam_alarm` sütunu raporlanır. `concept` senaryosunda P(X) değişmediği için oradaki
  tüm etiketsiz alarmlar yanlış alarmdır.

## Bilinen kısıtlar
- MOA alarm zamanı 500 örnekte bir okunur (çözünürlük 1 parça).
- MOA'ya 512 boyut yerine PCA-32 verilir (ARFF boyutu ve süre için); bizim yöntemimiz 512 boyutta
  çalışır. Test B'de bizim permütasyon testi PCA-32'de de koşulur (aynı girdiyle karşılaştırma).
- OWDSG ani kaymada bir sınıfın görselleri tükenince yerine koyarak örnekler (OWDSG'nin kendi davranışı).

---

# Hafta 8 ek testleri (E–I)

Amaç: iddiamızı **endüstri kütüphanelerinin** etiketsiz dedektörlerine, farklı dedektör ailelerine ve
**görüntünün kendisinin değiştiği** yeni kayma türlerine karşı sınamak. Repolar `repolar/` altına
`--depth 1` ile klonlandı (8 Kasım 2026); repo dosyalarında değişiklik yapılmadı.

| Test | Repo | Ne sınanıyor |
|---|---|---|
| **E** | [SeldonIO/alibi-detect](https://github.com/SeldonIO/alibi-detect) 0.13.0 | Kütüphanenin kendi MMDDrift, LSDDDrift, KSDrift (Bonferroni) ve MMDDriftOnline (ERT kalibrasyonlu) dedektörleri, aynı gömmeler ve aynı protokolle |
| **F** | [IFCA/frouros](https://github.com/IFCA/frouros) 0.9.0 | "Her boyutta tek değişkenli test + Bonferroni" bataryası: KS, CVM, Kuiper, Mann–Whitney U, Welch t (PCA-32) |
| **G** | [mitre/menelaus](https://github.com/mitre/menelaus) 0.2.0 | Farklı aileler: kdq-ağacı (KdqTreeStreaming), PCA-CD, HDDDM (Hellinger histogram) |
| **H** | [ogozuacik/d3-…](https://github.com/ogozuacik/d3-discriminative-drift-detector-concept-drift) | Ayırt edici sınıflandırıcı tabanlı D3 (Gözüaçık ve ark., CIKM 2019, Bilkent); repo örnek ayarı ve parça ölçekli ayar |
| **I** | [steverab/failing-loudly](https://github.com/steverab/failing-loudly) + [modestyachts/CIFAR-10.1](https://github.com/modestyachts/CIFAR-10.1) | Rabanser ve ark. (NeurIPS 2019) protokolü: Gauss gürültüsü, görüntü dönüşümü, sınıf çıkarma × 3 şiddet × 3 oran; doğal kayma CIFAR-10.1; örneklem boyutu 10–1000; ham piksel ablasyonu |

E–H akışları: `prior`, `concept`, `owdsg_ani`, `owdsg_yumusak`, `owdsg_yeni_sinif` (A–C ile aynı üreteçler),
değerlendirme Cerqueira `EvaluateDriftDetector` (kabul penceresi 5 parça). Rakip parça bazlı dedektörler
bizim protokolümüzle koşar: referans parça 0, alarm sonrası referans yenilenir, α = 0.01.

## İki sanal ortam
- `kod/.venv` (ana): GPU torch, river 0.26.1, capymoa. **Bizim dedektörlerimiz her zaman burada koşar.**
- `C:\Users\cagat\.venvs\blm403_ek` (ek; OneDrive dışında): alibi-detect, frouros, menelaus.
  alibi-detect numpy<2 istediği için ayrı. Ek ortamdaki river (0.21.2) ADWIN'i farklı uyguladığından
  bizim sonuçlar ana ortamda hesaplanıp `results/dis_testler/_bizim_onbellek.json`'a yazılır
  (`bizim_onbellek.py`; testler gerektiğinde kendisi çağırır).

```powershell
# ek ortamın kurulumu (bir kez)
py -3.12 -m venv $HOME\.venvs\blm403_ek
& $HOME\.venvs\blm403_ek\Scripts\python.exe -m pip install "alibi-detect[torch]==0.13.0" frouros==0.9.0 menelaus==0.2.0 river==0.21.2 numpy==1.26.4 pandas matplotlib torchvision --extra-index-url https://download.pytorch.org/whl/cpu

# çalıştırma (kod/ içinde)
.\.venv\Scripts\python.exe dis_testler\hepsini_calistir_ek.py --testler I_hazirla H F G E I --tohum 3
```
Süre (i7-13650HX): I_hazirla ~3 dk (GPU), H ~15 dk, F ~5 dk, G ~30 dk, E ~40 dk (çevrimiçi dahil), I ~25 dk.

## Bilinen kısıtlar ve sapmalar
- alibi **LSDDDriftOnline** torch 2.15 ile çöküyor (`lu_solve` hatası); yalnızca MMDDriftOnline koşuldu.
- alibi MMDDriftOnline her alarmda yeni referansla yeniden kuruluyor (~1 dk); varsayılan olarak yalnızca `prior`.
- frouros **AndersonDarlingTest** dışarıda: scipy p-değerini 0.001'de kırpıyor, α/32 hiç sağlanamıyor.
- menelaus kdq-ağacı ve PCA-CD 8 boyutlu PCA girdisiyle (yüksek boyutta kdq bölüt bulamıyor; PCA-CD 32 boyutta akış başına ~7 dk).
- D3: repo `D3.py` içe aktarılınca deneyi başlatıyor; yalnızca `drift_detector` ve `D3` AST ile okunuyor.
  Repodaki eşiğin global `auc` değişkeninden okunması korunuyor. Ölçekleme yalnızca referanstan.
- Test I: Keras `ImageDataGenerator` (TF1) kurulamadığından aynı parametrelerle scipy afin dönüşüm ('nearest' dolgu).
  Ham piksel ablasyonu 16×16×3'e ortalama havuzlanmış 768 boyutla. Her koşuda test kümesi yeniden ikiye bölünür:
  sabit bölme kayma yokken %9–20 alarm üretiyordu (sonlu havuz farkı); yeniden bölmeyle 200 koşuda 0.06 (α = 0.05).
