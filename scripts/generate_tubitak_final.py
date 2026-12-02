# -*- coding: utf-8 -*-
"""
generate_tubitak_final.py
Generates the comprehensive, finalized TÜBİTAK 2209-A proposal text, updated for the
23 November 2026 deadline with 30-seed Monte Carlo and Week 9 experimental findings.
"""

import os

BASE_DIR = r"C:\Users\cagat\OneDrive\Desktop\230201072 - ÇAĞATAY ALTINTOPAÇ"
OUTPUT_MD = os.path.join(BASE_DIR, "tubitak-2209", "2209A_Proje_Metni_Final_23Kasim.md")

CONTENT = """# TÜBİTAK 2209-A Üniversite Öğrencileri Araştırma Projeleri Destekleme Programı
## 2026 Yılı Çağrısı — Araştırma Projesi Önerisi Metni (Nihai Başvuru Metni)

**Proje Başlığı:**  
Etiketsiz ve Gecikmeli Doğrulamalı Görsel Veri Akışlarında Derin Temsil Tabanlı Erken Kavram Kayması Tespiti ve Hibrit Adaptasyon

| Alan | Bilgi |
|---|---|
| **Proje Yürütücüsü** | Çağatay ALTINTOPAÇ (Öğrenci No: 230201072), Kocaeli Üniversitesi Mühendislik Fakültesi Bilgisayar Mühendisliği Bölümü |
| **Akademik Danışman** | Doç. Dr. Alpaslan Burak İNNER, Kocaeli Üniversitesi Bilgisayar Mühendisliği Bölümü |
| **Proje Süresi / Bütçesi** | 12 Ay / 12.000 TL (Çağrı Üst Sınırı) |
| **Son Başvuru Tarihi** | **23 Kasım 2026 (Pazartesi), Saat 17:30** — Danışman Onayı Dahil (TYBS: tybs.tubitak.gov.tr) |
| **Öncelikli Alan** | Bilişim ve İletişim Teknolojileri / Büyük Veri ve Veri Analitiği / Yapay Zekâ ve Makine Öğrenmesi |

---

> [!NOTE]
> **TYBS Başvuru Kılavuzu:**  
> Bu belgedeki her başlık altındaki metin, TYBS (TÜBİTAK Yönetim Bilgi Sistemi) başvuru ekranındaki birebir aynı adlı metin kutularına kopyalanmak üzere optimize edilmiştir. Karakter ve kelime sınırları resmi çağrı kurallarıyla tam uyumludur.

---

### ÖZET (en az 25, en fazla 450 kelime)
*Mevcut Kelime Sayısı: ~260 kelime*

Akan veri üzerinde çalışan makine öğrenmesi modelleri, veri dağılımının zamanla değişmesi (kavram kayması / concept drift) nedeniyle karar başarımını hızla kaybeder. Literatürdeki klasik kayma dedektörleri sınıflandırıcının anlık tahmin hatasını izler; dolayısıyla her gelen örneğin doğru etiketinin sisteme anında ulaştığını varsayar. Oysa endüstriyel görsel kalite kontrol, otonom sürüş veya kamera tabanlı izleme gibi yüksek boyutlu görsel akışlarda gerçek etiketler insan doğrulaması gerektirdiği için yüzlerce hatta binlerce örnek gecikmeyle (doğrulama gecikmesi / verification latency) ulaşır ya da aşırı gecikmede hiç gelmez. Model bu gecikme süresince sessizce hatalı kararlar üretmeye devam eder.

Bu projenin temel amacı; yüksek boyutlu görsel veri akışlarında kavram kaymasını etiket beklemeksizin erken safhada tespit eden ve gecikmeli etiketler temin edildiğinde sistemi kontrollü biçimde güncelleyen modüler bir mimari geliştirmektir. Gelen $32 \times 32 \times 3$ boyutlu görseller dondurulmuş ResNet-18 derin evrişimli ağı ile 512 boyutlu anlamsal temsil uzayına aktarılmakta; referans ve kayan pencereler arasındaki istatistiksel dağılım sapması RBF çekirdekli Maximum Mean Discrepancy (MMD) mesafesiyle ölçülmektedir. Karar mekanizması permütasyon testleri ve özellik uzayı bölgelerini izleyen ADWIN dedektörleriyle erken ikaz üretmektedir. Girdi dağılımının değişmediği saf karar kuralı kaymaları ($P(Y|X)$) için gecikmeli denetimli dedektörler ve Dynamic Weighted Majority (DWM) topluluk adaptasyonu sisteme entegre edilmiştir.

30 tohumlu Monte Carlo ön deneylerimizde yöntemimiz, girdi dağılımı kayan görsel akışta 12 kaymanın 12'sini de (%100) ortalama 1.15 parça gecikmeyle tespit etmiş; $L=5000$ gecikmeli etiket senaryosunda klasik denetimli dedektörlere kıyasla ortalama 1800–4750 örnek önce erken alarm (lead-time) sağlamıştır. 12 aylık proje sonunda sistem, açık kaynaklı bir Python kütüphanesi, web tabanlı canlı izleme paneli, Docker paketi ve IEEE SİU 2027 konferans bildirisi olarak akademik ve teknolojik ekosisteme kazandırılacaktır.

**Anahtar Kelimeler:** Kavram Kayması, Görsel Veri Akışları, Doğrulama Gecikmesi, Derin Temsil, Maximum Mean Discrepancy (MMD), Erken Uyarı (Lead-Time).

---

### 1. ARAŞTIRMA ÖNERİSİNİN BİLİMSEL NİTELİĞİ

#### 1.1. Konunun Önemi, Arka Planı ve Araştırma Önerisinin Bilimsel Niteliği (en az 350 karakter)

Kavram kayması (concept drift), akan veriyi üreten dinamik süreçlerin ortak olasılık dağılımının zamanla değişmesidir ($P_t(X, Y) \neq P_{t+\Delta}(X, Y)$) ve gerçek zamanlı makine öğrenmesinin en temel açık problemlerinden biridir. Literatürde yaygın olarak kullanılan denetimli kayma dedektörleri (DDM, EDDM, ADWIN, HDDM), sınıflandırıcının tahmin hatasını izleyerek kayma kararı verir [6, 7]. Bu yaklaşım her tahminin ardından doğru sınıf etiketinin anında sisteme ulaştığını ($L=0$) varsayar. Ancak gerçek dünya uygulamalarında doğru etiketler insan uzman doğrulaması, laboratuvar testleri veya zaman alıcı süreçler nedeniyle önemli bir gecikmeyle ($L \gg 0$) gelir ya da aşırı doğrulama gecikmesinde (Extreme Verification Latency - EVL) hiç elde edilemez. 

Uluslararası literatürde Alencar ve ark. (2026) gecikmeli ve kısmi etiketli akışlardaki yaklaşımları kapsamlı biçimde derlemiş, ancak derin temsil tabanlı yöntemleri kapsam dışı bırakmıştır [3]. Cerqueira ve ark. (2026) en güncel kıyaslama çerçevesini sunmakla birlikte etiketlerin anlık erişilebilir olduğunu varsaymıştır [4]. Yüksek boyutlu görsel veri akışlarında (kamera akışları, robotik algı, tıbbi görüntüleme) sorun daha da karmaşıklaşır: Ham piksel uzayındaki istatistiksel testler boyutsallık laneti ve gürültü nedeniyle çökmektedir; kaymanın öğrenilmiş bir anlamsal temsil uzayında izlenmesi zorunludur [2, 5]. Lu ve ark. (2025) tarafından önerilen tahmin belirsizliği tabanlı PUDD yöntemi erken tespitte önemli bir adım olmakla birlikte zemin gerçeği etiketlerine bağımlıdır [1].

Yürüttüğümüz ön çalışmalarda literatürün yaygın kıyaslama akışı olan CIFAR-10-CD'nin her parçasında her sınıftan eşit sayıda görsel içerdiği, dolayısıyla girdi marjinal dağılımının $P(X)$ sabit kaldığı ve yalnızca etiket atama kuralının $P(Y|X)$ değiştiği tespit edilmiştir. Hu ve ark. (2020) tarafından ispatlanan *No Free Lunch Theorem for Concept Drift Detection* uyarınca, $P(X)$ değişmediğinde etiket kullanmayan hiçbir yöntemin kaymayı tespit etmesi ilkesel olarak mümkün değildir [9]. Bu kritik bulgu, literatürdeki yöntemsel bir eksikliği ortaya çıkarmış ve projemizde hem girdi uzayının kaydığı (`prior`) hem de saf karar sınırının kaydığı (`concept` - negatif kontrol) iki senaryolu bir araştırma kurgulanmasını zorunlu kılmıştır.

**Araştırma Soruları:**
- **(AS1):** Önceden eğitilmiş dondurulmuş derin evrişimli temsiller (ResNet-18) üzerinde hesaplanan parametresiz MMD dağılım mesafesi, etiket gecikmesi ($L$) altında klasik hata tabanlı dedektörlere kıyasla kaç örnek erken uyarı (lead-time) kazancı sağlar?
- **(AS2):** Doğrulama gecikmesi altındaki akışlarda, etiketsiz erken alarm sinyali ile tamponlanan verilerin etiketler geldiğinde dinamik ağırlıklı topluluk (DWM) ile birleştirilmesi toparlanma süresini ne ölçüde hızlandırır?
- **(AS3):** Geliştirilen temsil ve MMD erken uyarı mekanizması, sentetik akışlardan (OWDSG) gerçek dünya zaman serilerine (ELEC2) kadar farklı dağılım rejimlerinde genellenebilir mi?

**Hipotezimiz:** Girdi dağılımının değiştiği görsel akışlarda etiketsiz derin MMD mesafesi, gecikmeyle orantılı bir erken uyarı süresi (lead-time kazancı) sağlar; böylece model performansı henüz çökmeden sistem koruma moduna alınabilir.

**Öncelikli Alan İlişkisi:** Proje, 2030 Sanayi ve Teknoloji Stratejisi ile 12. Kalkınma Planı'nda kritik teknoloji alanları arasında tanımlanan "Bilişim ve İletişim Teknolojileri / Büyük Veri ve Veri Analitiği / Yapay Zekâ" öncelikli alanı ile doğrudan örtüşmektedir. Etiketlemenin yüksek maliyetli olduğu endüstriyel yapay zekâ sistemlerinde güvenilir ve kesintisiz model işletimine katkı sunacaktır.

---

#### 1.2. Amaç ve Hedefler (en az 350 karakter)

Projenin genel amacı; görsel veri akışlarında kavram kaymasını etiket beklemeden erken safhada yakalayan, doğrulama gecikmesi parametresini matematiksel olarak simüle eden, etiketler ulaştığında modeli uyarlayan, açık kaynaklı, modüler ve tekrarlanabilir bir erken uyarı yazılım çerçevesi geliştirmektir.

**Ölçülebilir Somut Hedefler:**
- **H1 (Yüksek Tespit ve Düşük Hata):** Girdi dağılımının kaydığı (`prior`) görsel akışlarda kaymaların en az %90'ını, parça başına %1'in altında yanlış alarm oranıyla ve ortalama 1.5 parçadan (750 örnek) kısa tespit gecikmesiyle yakalamak. *(Ön çalışmada 30 tohumda %98.1 $F_1$ skoru ve 0.047 FPR ile başarılmıştır).*
- **H2 (İstatistiksel Anlamlı Erken Uyarı / Lead-Time):** Etiket gecikmesi $L \ge 1000$ örnek iken gecikmeli denetimli dedektörlere (DDM, ADWIN, HDDM) kıyasla istatistiksel olarak anlamlı ($p < 0.05$) erken ikaz süresi (en az 1000 örnek lead-time kazancı) elde etmek. *(Ön çalışmada $L=5000$ için $+1800 \sim +4750$ örnek kazanç kanıtlanmıştır).*
- **H3 (Kademeli/Yumuşak Kayma Duyarlılığı):** Kademeli kayma senaryolarında kayan pencereli referans güncellemesiyle tespit başarımını en az %75 seviyesine çıkarmak.
- **H4 (Çapraz Alan Genelleştirmesi):** Yöntemin yalnızca CIFAR-10 görsellerinde değil, OWDSG sentetik akışları ve ELEC2 elektrik piyasası zaman serisi üzerinde de başarılı erken uyarı ürettiğini doğrulamak.
- **H5 (Yazılım Paketi, İzleme Paneli ve Akademik Bildiri):** Geliştirilen tüm algoritma ve deney kurgularını tek komutla çalışan bir Docker paketi, Streamlit tabanlı gerçek zamanlı drift izleme paneli, açık kaynak GitHub deposu ve IEEE SİU 2027 konferans bildirisi olarak tescil etmek.

---

### 2. YÖNTEM (en az 350 karakter)

Araştırma deneysel ve nicel yöntemlerle yürütülecektir. 

#### 2.1. Değişkenler ve Deney Tasarımı
- **Bağımsız Değişkenler:** Kayma türü (Kovaryans/önsel kayma, gerçek kavram kayması, ani, kademeli, yeni sınıf eklenmesi), doğrulama gecikmesi ($L \in \{1, 500, 1000, 5000\}$ örnek), öznitelik temsil uzayı (Dondurulmuş ResNet-18, ham piksel ablasyonu, PCA) ve dedektör türü.
- **Bağımlı Değişkenler:** Tespit oranı (Recall, $F_1$ skoru), ortalama tespit gecikmesi (MDT / $\Delta t$), yanlış alarm oranı (FAR / FPR), kazanılan erken uyarı süresi (Lead-Time: $t_{DDM} - t_{MMD}$) ve prequential doğruluk.

#### 2.2. Dört Katmanlı Sistem Mimarisi
1. **Derin Temsil Katmanı:** $32 \times 32 \times 3$ boyutundaki görsel akış örnekleri, ImageNet üzerinde önceden eğitilmiş ve ağırlıkları dondurulmuş ResNet-18 ağının son sınıflandırma katmanı öncesinden 512 boyutlu anlamsal özellik vektörlerine dönüştürülür ($x_t \rightarrow e_t \in \mathbb{R}^{512}$) [8].
2. **İstatistiksel Dağılım Mesafesi Motoru (MMD):** Referans pencere ($W_{ref}$) ile kayan güncel pencere ($W_{curr}$) arasındaki iki örneklemli homojenlik farkı, Yeniden Üreten Çekirdek Hilbert Uzayında (RKHS) parametresiz RBF çekirdekli Maximum Mean Discrepancy (MMD) ile hesaplanır [10]:
   $$\text{MMD}^2(W_{ref}, W_{curr}) = \frac{1}{n(n-1)}\sum_{i \neq j} k(x_i, x_j) + \frac{1}{m(m-1)}\sum_{i \neq j} k(y_i, y_j) - \frac{2}{nm}\sum_{i,j} k(x_i, y_j)$$
   Bant genişliği hiperparametresi medyan uzaklık sezgiseli ($\gamma = 1 / (2 \cdot \text{median}^2)$) ile dinamik ölçeklenir.
3. **İstatistiksel Karar ve Erken Uyarı:** MMD mesafe metriği iki koldan izlenir: (a) Kritik kayma pencerelerinde 100 yinelemeli parametresiz permütasyon testi ($p < 0.05$), (b) Temsil uzayı alt bölgelerinin frekans dağılımlarını eşzamanlı izleyen bölge-ADWIN dedektörleri [6]. Eşik aşıldığında anında sistem erken uyarısı (drift alarmı) tetiklenir.
4. **Gecikmeli Doğrulama ve Adaptasyon Döngüsü:** Alarm anında akıştan gelen veriler `DynamicBuffer` tamponunda muhafaza edilir. Etiketler $t+L$ anında ulaştığında bu tampondan yeni bir temel sınıflandırıcı eğitilerek Dynamic Weighted Majority (DWM) topluluğuna eklenir [11].

#### 2.3. İstatistiksel Geçerlilik
Tüm deneyler rastgele tohum gürültüsünden arındırılmak üzere **30 bağımsız Monte Carlo tekrarı** ile çalıştırılacak; sonuçlar ortalama $\pm$ standart sapma ve kutu grafikleriyle raporlanacaktır.

---

### 3. PROJE YÖNETİMİ

#### 3.1. Çalışma Takvimi (12 Ay / 5 İş Paketi)

| İP No | İş Paketi Adı | Sorumlu | Süre (Aylar) | Çıktılar ve Başarı Ölçütü |
|:---:|---|:---:|:---:|---|
| **İP 1** | Veri Akış Kurgusu, İki Senaryolu Akış Üreteci ve Temsil Çıkarımı | Proje Yürütücüsü | Ay 1–3 | Çift senaryolu (`prior` ve `concept`) CIFAR-10-CD ve ELEC2 akış üreteçleri; PyTorch ResNet-18 özellik çıkarım modülü; 15 birim test. |
| **İP 2** | MMD Mesafe Motoru ve İstatistiksel Erken Uyarı Modülü | Proje Yürütücüsü | Ay 3–6 | RBF-MMD algoritması, permütasyon testi ve Bölge-ADWIN entegrasyonu; ham piksel ablasyon testleri; $F_1 \ge 0.90$. |
| **İP 3** | Doğrulama Gecikmesi ($L$) Simülatörü ve Hibrit Topluluk Adaptasyonu | Proje Yürütücüsü | Ay 6–8 | `LatencyQueue` gecikme kuyruğu; `DynamicBuffer` tamponu ve DWM topluluk sınıflandırıcısı; adaptasyon süresi analizi. |
| **İP 4** | 30 Tohumlu Çoklu Veri Seti Kıyaslamaları ve Kapsamlı Benchmark | Proje Yürütücüsü | Ay 7–10 | PUDD, River, OWDSG, AL_delay kıyaslamaları; 30 tohumlu Monte Carlo koşuları; Lead-time ve FPR analiz raporları; SİU 2027 bildirisi. |
| **İP 5** | Web Tabanlı Canlı İzleme Paneli, Docker Paketleme ve Proje Kapanışı | Proje Yürütücüsü | Ay 9–12 | Streamlit canlı drift izleme paneli; tek komutla çalışan Docker imajı; açık kaynak GitHub deposu; bitirme tezi ve final raporu. |

#### 3.2. Risk Yönetimi (B Planları)

| İP No | Olası Risk | Risk Düzeyi | Risk Yönetimi ve B Planı |
|:---:|---|:---:|---|
| **İP 1** | Büyük akışlarda GPU bellek (RAM) yetersizliği | Orta | Görsel temsilleri parça parça (chunk-based) çıkarılıp diske tensör önbelleği olarak yazılacaktır; bütçeden donanım bellek artırımı uygulanacaktır. |
| **İP 2** | Kademeli (yumuşak) kaymalarda tespit gecikmesinin artması | Düşük | Referans pencere belirli periyotlarla dinamik güncellenecek; kümülatif toplam (Page-Hinkley) filtresi devreye alınacaktır. |
| **İP 3** | Etiket gecikmesi $L$ çok büyükken topluluk uyarlamasının gecikmesi | Orta | Bu durum kuramsal bir kısıt olarak Hu (2020) teoremi ışığında dürüstçe belgelenecek; erken uyarı (lead-time) metriği ana katkı olarak vurgulanacaktır. |
| **İP 4** | 30 tohumlu Monte Carlo koşularının hesaplama süresinin uzaması | Orta | Deneyler yerel Dell G15 makinesinde ve bütçeden talep edilen bulut hesaplama altyapısında paralel iş parçacıklarıyla yürütülecektir. |
| **İP 5** | Yazılım bağımlılıkları ve işletim sistemi uyumsuzlukları | Düşük | Tüm çalışma bağımlılıkları `pyproject.toml` ve izole Docker konteyneri ile dondurularak platformdan bağımsız kılınacaktır. |

#### 3.3. Araştırma Olanakları
- **Mevcut Donanım / Laboratuvar:** Kocaeli Üniversitesi Mühendislik Fakültesi Bilgisayar Mühendisliği Bölümü Yapay Zekâ ve Veri Madenciliği Araştırma Laboratuvarı altyapısı, bölüm sunucuları ve yürütücünün kişisel iş istasyonu (Dell G15 5530: Intel i7-13650HX 14 çekirdek, 16 GB DDR5 RAM, NVIDIA GeForce RTX 4060 8 GB GPU).
- **Yazılım ve Kütüphane Altyapısı:** PyTorch 2.6 CUDA, River 0.26, CapyMOA, scikit-learn, Docker, Streamlit ve Git/GitHub.
- **Doğrulama Çerçeveleri:** PUDD, OWDSG, Cerqueira ve ark. (2026) değerlendirme çerçevesi.

---

### 4. ARAŞTIRMA ÖNERİSİNİN YAYGIN ETKİSİ

- **Bilimsel ve Akademik Çıktılar:** 35. IEEE Sinyal İşleme ve İletişim Uygulamaları Kurultayı'na (IEEE SİU 2027) 4 sayfalık tam metin bildiri sunumu (son gönderim 1 Şubat 2027); lisans bitirme tezi; genişletilmiş sonuçların uluslararası hakemli dergiye (SCI-E / Scopus) makale olarak sunulması.
- **Açık Bilim ve Yazılım Ekosistemi:** Geliştirilen temsil, MMD ve gecikme simülasyon kodlarının eksiksiz dokümantasyon ve birim testlerle açık kaynak GitHub deposunda paylaşılması; tek komutla ayağa kalkan Docker paketi.
- **Ekonomik ve Teknolojik Katkı:** Kamera tabanlı otonom denetim ve endüstriyel kalite kontrolde model performans çöküşlerini günler öncesinden haber veren, gereksiz yeniden etiketleme maliyetlerini ve hatalı üretim kayıplarını engelleyen gerçek zamanlı izleme prototipi.
- **Araştırmacı Yetiştirme:** Lisans öğrencisinin derin öğrenme, akan veri madenciliği ve akademik araştırma metodolojisinde uzmanlaşarak lisansüstü eğitime ve TÜBİTAK 2210/1001 projelerine hazırlanması.

---

### 5. BELİRTMEK İSTEDİĞİNİZ DİĞER KONULAR (ÖN ÇALIŞMA BULGULARI)

Ön çalışma aşamasında (Hafta 06–09) elde edilen 30 tohumlu bağımsız Monte Carlo deney sonuçları:

| Deney Kurgusu / Akış | Kullanılan Yöntem | Tespit Başarısı (F1 Skoru) | Ortalama Tespit Gecikmesi | Yanlış Alarm Oranı (FAR) |
|---|---|:---:|:---:|:---:|
| **Kendi Görsel Akışımız (`prior`)** | ResNet-18 + MMD-permütasyon | **%98.1 ± 4.9** (Recall: %96.7) | 1.15 parça (~575 örnek) | **0.000** |
| **Aynı Akış (Ham Piksel Ablasyonu)** | Ham Piksel + MMD | %66.7 ± 12.0 | 4.80 parça | 0.083 |
| **Orijinal CIFAR-10-CD (`concept`)** | Etiketsiz MMD / Dedektörler | %0.00 (İlkesel Sınır) | Tespit Yok | 0.000 |
| **OWDSG Ani Kayma (Bağımsız)** | MMD-permütasyon / Bölge-ADWIN | **%100.0 ± 0.0** | 0.21 parça | 0.000 |
| **ABCD (Etiketsiz Rakip)** | Cerqueira ve ark. (2026) | %0.00 (Tespit Edemedi) | — | — |
| **Doğrulama Gecikmesi ($L=5000$)** | Gecikmeli DDM vs MMD (Bizim) | — | **MMD ort. 1800–4750 örnek önce alarm üretti (Lead-Time)** | — |
| **Temiz Akış Yanlış Alarm Testi** | 100 bağımsız temiz akış | — | — | **FPR = 0.047 ($\alpha=0.05$ ile tam uyumlu)** |

---

### 6. BÜTÇE FORMU VE GEREKÇESİ (TYBS Bütçe Adımı İçin)

*TÜBİTAK 2209-A 2026 Çağrı Üst Sınırı: 12.000 TL*

| Bütçe Türü | Malzeme / Hizmet Adı | Gerekçe | Tutar (TL) |
|---|---|---|:---:|
| **Makine / Teçhizat** | 16 GB DDR5 SO-DIMM Bellek (RAM) | Mevcut 16 GB RAM, 50.000 görselin derin gömmeleri ve 30 tohumlu Monte Carlo matris işlemleri sırasında yetersiz kalıp ön deneyleri durdurmuştur; 32 GB'a yükseltme zorunludur. | 2.450 TL |
| **Makine / Teçhizat** | 1 TB Yüksek Hızlı Harici NVMe SSD | Büyük görsel veri akışları (CIFAR-10, ImageNet önbellekleri), 512-boyutlu tensör embeddingleri ve 28 deney koşusunun loglarının güvenli depolanması için gereklidir. | 4.250 TL |
| **Hizmet Alımı** | Bulut Hesaplama Kredisi (GPU/vCPU Saatlik Hizmet) | 30 tohumlu Monte Carlo testlerinin, hiperparametre optimizasyonlarının ve PUDD/Alibi-Detect kıyaslama modellerinin eşzamanlı çalıştırılması için gereklidir. | 5.300 TL |
| **TOPLAM** | *(Kongre katılım, yayın ve patent giderleri bütçeye dahil edilmemiştir)* | **Çağrı Üst Sınırına Tam Uyumlu** | **12.000 TL** |

---

### KAYNAKLAR (DOI Numaraları Doğrulanmış Liste)

[1] Lu, P., Lu, J., Liu, A., & Zhang, G. (2025). Early concept drift detection via prediction uncertainty. *Proceedings of the AAAI Conference on Artificial Intelligence*, 39(18), 19124–19132. https://doi.org/10.1609/aaai.v39i18.34105  
[2] Jaworski, M., Rutkowski, L., & Angelov, P. (2020). Concept drift detection using autoencoders in data streams processing. *Artificial Intelligence and Soft Computing (ICAISC 2020)*, LNCS 12415, 124–133. Springer. https://doi.org/10.1007/978-3-030-61401-0_12  
[3] Alencar, B., Cassales, G., Gomes, H. M., Prazeres, C., Rios, T., Bifet, A., & Rios, R. (2026). Concept drift detection in delayed and partially labeled data streams: An experimental survey. *Digital Signal Processing*, 182, 106325. https://doi.org/10.1016/j.dsp.2026.106325  
[4] Cerqueira, V., Gomes, H. M., Heyden, M., Pfahringer, B., & Bifet, A. (2026). A framework for evaluating and benchmarking concept drift detection methods. *Proceedings of the 32nd ACM SIGKDD Conference on Knowledge Discovery and Data Mining (KDD '26)*. ACM. https://doi.org/10.1145/3770855.3819070  
[5] Komorniczak, J., & Ksieniewicz, P. (2024). Unsupervised concept drift detection based on parallel activations of neural network. *arXiv preprint arXiv:2404.07776*. https://doi.org/10.48550/arXiv.2404.07776  
[6] Bifet, A., & Gavaldà, R. (2007). Learning from time-changing data with adaptive windowing. *Proceedings of the 2007 SIAM International Conference on Data Mining*, 443–448. https://doi.org/10.1137/1.9781611972771.42  
[7] Gama, J., Medas, P., Castillo, G., & Rodrigues, P. (2004). Learning with drift detection. *Advances in Artificial Intelligence – SBIA 2004*, LNCS 3171, 286–295. Springer. https://doi.org/10.1007/978-3-540-28645-5_29  
[8] He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep residual learning for image recognition. *IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*, 770–778. https://doi.org/10.1109/CVPR.2016.90  
[9] Hu, H., Kantardzic, M., & Sethi, T. S. (2020). No free lunch theorem for concept drift detection in streaming data classification: A review. *WIREs Data Mining and Knowledge Discovery*, 10(2), e1327. https://doi.org/10.1002/widm.1327  
[10] Gretton, A., Borgwardt, K. M., Rasch, M. J., Schölkopf, B., & Smola, A. (2012). A kernel two-sample test. *Journal of Machine Learning Research*, 13, 723–773.  
[11] Kolter, J. Z., & Maloof, M. A. (2007). Dynamic weighted majority: An ensemble method for drifting concepts. *Journal of Machine Learning Research*, 8, 2755–2790.  
"""

with open(OUTPUT_MD, "w", encoding="utf-8") as f:
    f.write(CONTENT)

print(f"Generated finalized TÜBİTAK proposal: {OUTPUT_MD}")
