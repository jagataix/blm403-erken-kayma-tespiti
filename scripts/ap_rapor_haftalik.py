# -*- coding: utf-8 -*-
"""
Haftalık AP (Bitirme Projesi Öneri Formu) sürümleri — Hafta 1–12.
Her hafta için formun o haftadaki hâli: başlık, problem, yöntem, veri setleri, taahhüt/teslim durumu, kaynakça
+ "Bu haftanın çalışmaları", "Bu haftaki öneri değişiklikleri ve gerekçeleri", birikimli değişim geçmişi.
Kaynaklar: haftalık sunumlar (Hafta-XX/sunum), ap_öneri.pdf (v1, H2), ap_öneri_2.pdf (v2, H4), Hafta 6–11 dokümanları,
kod/results/ sonuç dosyaları.
Kullanım: python ap_rapor_haftalik.py icerik.json   (JSON: {"1": [...], ..., "11": [...]})
Ardından: ap_rapor_pdf.py / ap_rapor_docx.js / --md ile Markdown.
"""
import json
import sys

TARIH = {1: "23–30 Eylül 2026", 2: "30 Eylül–7 Ekim 2026", 3: "7–14 Ekim 2026", 4: "14–21 Ekim 2026",
         5: "21–28 Ekim 2026", 6: "28 Ekim–4 Kasım 2026", 7: "4–11 Kasım 2026", 8: "11–18 Kasım 2026",
         9: "18–25 Kasım 2026", 10: "25 Kasım–2 Aralık 2026", 11: "2–9 Aralık 2026 (2 Aralık durumu)",
         12: "9–16 Aralık 2026 (5 Aralık durumu)",
         13: "16–23 Aralık 2026 (17 Aralık durumu)"}
SURUM = {1: "v0 (taslak)", 2: "v1", 3: "v1.1", 4: "v2", 5: "v2.1", 6: "v2.2", 7: "v2.3", 8: "v2.4", 9: "v3",
         10: "v3.1", 11: "v3.2", 12: "v3.3", 13: "v3.4"}

BASLIK = {
    0: ("Gecikmeli Veri Akışlarında Gözetimsiz Kavram Kayması Tespiti (çalışma başlığı)",
        "Unsupervised Concept Drift Detection in Delayed Data Streams (working title)"),
    1: ("Etiketsiz ve Gecikmeli Doğrulamalı Veri Akışlarında Öznitelik Uzayı Kayması ile Erken Kavram Kayması "
        "Tespiti ve Adaptasyonu",
        "Early Concept Drift Detection and Adaptation via Feature-Space Drift in Unlabeled and Delayed-Feedback Data Streams"),
    2: ("Etiketsiz ve Gecikmeli Doğrulamalı Görsel Veri Akışlarında Derin Temsil ve Öznitelik Uzayı Kayması ile Erken "
        "Kavram Kayması Tespiti ve Adaptasyonu",
        "Early Concept Drift Detection and Adaptation via Deep Representation and Feature-Space Drift in Unlabeled and "
        "Delayed-Feedback Visual Data Streams"),
    3: ("Gecikmeli Doğrulamalı Görsel Veri Akışlarında Derin Temsil Tabanlı Etiketsiz Erken Kavram Kayması Uyarısı",
        "Label-Free Early Concept Drift Warning in Visual Data Streams with Verification Latency Using Deep Representations"),
}


def baslik_no(h):
    return 0 if h == 1 else 1 if h <= 3 else 2 if h <= 8 else 3


# --------------------------------------------------------------------------------------------- #
# Bu haftanın çalışmaları (haftalık sunum ve dokümanlardan)
# --------------------------------------------------------------------------------------------- #
CALISMA = {
    1: ["Konu seçimi; danışmanla ilk toplantıda konunun 'gecikmeli veri akışlarında gözetimsiz kavram kayması tespiti' "
        "olmasına karar verildi.",
        "Problem çerçevesi: klasik modellerin I.I.D. varsayımı akışta çöker; etiketler gecikmeli gelir (doğrulama gecikmesi).",
        "İlk hipotez: girdi dağılımı üzerinde istatistiksel mesafe izlenerek performans düşmeden erken uyarı üretilebilir.",
        "15 haftalık dönem planı ve TÜBİTAK 2209-A hedefi belirlendi."],
    2: ["Resmi proje öneri formu (ap_öneri.pdf, v1) hazırlandı ve teslim edildi.",
        "Üç katmanlı mimari taslağı: temsil, mesafe ölçümü (MMD/Wasserstein/KS), karar (ADWIN, Page-Hinkley).",
        "Risk analizi: yanlış alarm sıklığı ve MMD'nin O(N²) maliyeti.",
        "İlk literatür havuzu oluşturuldu."],
    3: ["Gecikmeli/kısmi etiketli akışlar üzerine literatür taraması (12+ kaynak); literatür sunumu.",
        "Etiketsiz yöntemler taksonomisi: dağılım tabanlı, yoğunluk/kümeleme, model çıktısı/belirsizlik (PUDD).",
        "Hu ve ark. (2020) No Free Lunch sonucu: yalnız P(Y|X) değişirse etiketsiz tespit imkânsız → değerlendirmede iki ayrı "
        "senaryo gerektiği not edildi."],
    4: ["Güncellenmiş öneri formu (ap_öneri_2.pdf, v2) teslim edildi: görsel akışa geçiş.",
        "Kavram kaymasının matematiksel tanımları ve MMD formülasyonu (Kavram_Kaymasi_Temel_Kavramlar.pdf).",
        "Açık kaynak depo taraması: River, PUDD, OWDSG, CapyMOA/MOA, AL_delay (testgithubları.pdf)."],
    5: ["1. Ara Teslim (Problem Tanımı ve Literatür Özeti) 88.3 (Pekiyi) ile kabul edildi.",
        "Danışman direktifi: yeni model öncesi literatürdeki depolar çalıştırılıp taban çizgisi kurulacak.",
        "Veri seti envanteri ve önceliklendirme (CIFAR-10-CD birincil, ELEC2 ikincil, SEA/Hyperplane doğrulama).",
        "Çalışma ve deney planı; NotebookLM çalışma alanı; GPU (RTX 4060) ortamı hazırlığı."],
    6: ["Python 3.12 + PyTorch CUDA ortamı; River 0.26.1 ve PUDD yerel makinede çalıştırıldı.",
        "River dedektör testi (sentetik): ADWIN 0, KSWIN 2, DDM 4 yanlış alarm (H7'de düzeltilmiş değerlendirme).",
        "PUDD taban çizgisi (sine akışı, GNB): logdan ≈ %83.6 ortalama doğruluk (10 tam koşu).",
        "CIFAR-10-CD akış üreteci (100 parça × 500 görsel, Markov kayması) ve EDA; ResNet-18 + MMD motoru iskeleti.",
        "IEEE SİU 2027 bildiri yol haritası hazırlandı."],
    7: ["EDA ile kritik bulgu: orijinal CIFAR-10-CD'de her parça sınıf dengeli → P(X) sabit; iki senaryolu tasarım (prior/concept).",
        "ResNet-18 + MMD ana deney (3 tohum): prior 12/12 tespit, 0 yanlış alarm; concept'te alarm yok (negatif kontrol).",
        "ADWIN-benzerlik sinyali 12'de 1 yakaladı → K-Means bölge oranlarıyla bölge-ADWIN (12/12).",
        "Ablasyon: ham pikselde tespit 12 → 8, gecikme 0.5 → 4.8 parça.",
        "Kod düzeltmeleri, 15/15 birim test; dış testler A (OWDSG), B (ABCD), C (MOA, etiket gecikmesi), D (AL_delay, çalışmadı)."],
    8: ["Beş yeni depo ile dış testler E–I: alibi-detect, frouros, menelaus, D3, Failing Loudly + CIFAR-10.1.",
        "Lead time: etiket gecikmesi 5000'de etiketli dedektörlerden 9.2–9.9 parça önce (Test C, 3 tohum).",
        "Çalışan prototip ve canlı demo; kod GitHub'da; 2. Ara Teslim (vize).",
        "TÜBİTAK 2209-A proje metni taslağı; vize sunumu; iki sonuç Excel'i."],
    9: ["30 tohumlu Monte Carlo tekrarı (5 akış), bölge sayısı K ve bant genişliği duyarlılığı.",
        "Kayma yokken yanlış alarm kalibrasyonu: 100 tekrarda 0.047 (α = 0.05).",
        "Hibrit uyarlama deneyi (7 strateji, L = 500/1000/5000): uyarlama etiket gecikmesini kısaltamıyor.",
        "Sunucuda Test E (çevrimiçi MMD) ve Test I temiz koşusu; 31 deneylik envanter; TÜBİTAK/SİU yol haritası."],
    10: ["PUDD kendi CIFAR-10 akışında (hafif koşu, ~150 MB): etiketli PUDD F1 0.68, bizim yöntem 0 alarm (P(X) sabit).",
         "ELEC2 gerçek veri: test her parçada alarm veriyor; bilinen olay ardışık MMD² sırasında 12/89.",
         "SİU 2027 bildirisi resmi şablona, çift kör olarak taşındı; Tablo 1 (30 tohum), Tablo 2, hibrit şekli.",
         "33 deneylik envanter; Hafta 10 sunumu."],
    11: ["Hafta 1–10 genel rapor ve genel sunum; 15 deponun durum analizi.",
         "Belge denetimi: 101 belge tarandı; Hafta 7–9 sunumlarında veriye uymayan 9 ifade düzeltildi.",
         "T4 (30 tohum): yeni sınıf için K = 5 ve γ×4 önceden yazılmış karar kuralına göre reddedildi.",
         "Tüm raporlar bilgi tablosu (Excel); Hafta 11 test planı (T1–T8)."],
    12: ["Danışmanın sunucusunda S1–S6 (30 tohum / 100 tekrar) koşuldu; sonuçlar bağımsız betikle doğrulandı ve envantere işlendi (44 deney).",
         "Lead time 30 tohum + Şekil 2; T3 (ELEC2 eşiği), T7 (gecikmeli PUDD), T9 (platform farkı) koşuldu; SİU bildirisi güncellendi.",
         "Streamlit izleme paneli (canlı izleme + kıyaslama + açıklama), Docker paketi ve adım adım kullanım kılavuzu.",
         "Hafta 11 belgeleri 30 tohumluk sayılarla güncellendi."],
    13: ["E2: sınıflandırıcı iki örneklem testi (C2ST, lojistik ve MLP) ile 30 tohumluk karşılaştırma (45. deney).",
         "Gerçek sonuç dosyalarından 11 akademik figür (yöntem akışı, ResNet-18 iç yapısı, gecikme zaman çizelgesi, 3B/2B grafikler).",
         "AP dönem raporu v1.0 taslağı (8 bölüm + 7 ek) ve SİU bildirisinin son tutarlılık okuması (hata bulunmadı).",
         "Teslim paketi (bitirme/ klasörleri) betikle üretildi; final jüri sunumu iskeleti ve savunma soruları hazırlandı."],
}

# --------------------------------------------------------------------------------------------- #
# Öneri değişiklikleri (hafta → [ne değişti, hangi koşulda / kanıt])
# --------------------------------------------------------------------------------------------- #
DEGISIM = {
    1: [["Konu belirlendi: gecikmeli akışlarda gözetimsiz kayma tespiti", "Danışmanla ilk toplantı"]],
    2: [["İlk resmi öneri (v1): genel akış, sentetik tablo verisi (SEA, Hyperplane, RBF) ve ELEC2; Wasserstein/KS/MMD + "
         "ADWIN + Page-Hinkley; tampon + AddExp/DWM; DDM taban çizgisi", "Hafta 1 problem çerçevesi"]],
    3: [["Problem tanımına etiketsiz tespitin kuramsal sınırı eklendi; değerlendirmede iki senaryo ihtiyacı (v2'ye yansıtılacak)",
         "Literatür: Hu ve ark. (2020) No Free Lunch; Alencar ve ark. (2026) derlemesi"]],
    4: [["Görsel akışa geçiş (v2): ResNet-18 + ConvAutoencoder temsil, PUDD belirsizlik indeksi, CIFAR-10-CD; etiket "
         "gecikmesi 100–5000; başlığa 'görsel' ve 'derin temsil' eklendi",
         "Danışman geri bildirimi; görsel akışta ham piksel uzayındaki boyut laneti"],
        ["Kaynakça ve GitHub bağlantıları bölümü eklendi (7 kaynak)", "Öneri formunun akademik dayanağı"]],
    5: [["Yöntem değişmedi; öncelik literatür depolarının çalıştırılmasına (taban çizgisi) verildi",
         "1. Ara Teslim sonrası danışman direktifi"],
        ["Veri setleri önceliklendirildi: CIFAR-10-CD birincil, ELEC2 ikincil, SEA/Hyperplane doğrulama, Covertype büyük veri",
         "Veri seti envanteri"]],
    6: [["Akademik hedefler eklendi: IEEE SİU 2027 bildirisi ve TÜBİTAK 2209-A", "Hafta 6 yol haritası"],
        ["Taban çizgileri somutlaştı: River dedektörleri ve PUDD (sine/GNB)", "İki depo yerelde çalıştırıldı"]],
    7: [["İki senaryolu değerlendirme (prior / concept); concept negatif kontrol",
         "EDA: CIFAR-10-CD'de P(X) sabit; Hu ve ark. (2020)"],
        ["Karar: ADWIN-benzerlik yerine K-Means bölge oranları + ADWIN (bölge-ADWIN); MMD permütasyon testi",
         "Benzerlik sinyali 1/12, konformal 5/12; bölge-ADWIN 12/12, 0 yanlış alarm"],
        ["ConvAutoencoder, PU-indeksi bileşeni, Page-Hinkley ve Wasserstein ana yöntemden çıkarıldı; PUDD taban çizgisi olarak kaldı",
         "ResNet-18 + MMD tek başına prior'da 12/12 sağladı"],
        ["Sentetik tablo üreteçleri yerine OWDSG (başka grubun görsel kayma üreteci)", "Görsel akışa odak"]],
    8: [["Dış geçerlilik görüntü kaymalarıyla genişletildi (Failing Loudly, CIFAR-10.1)", "Yöntem yalnız prior akışında sınanmıştı"],
        ["İddia: 'en iyi dedektör' → 'referans MMD ile eşdeğer, derin temsil belirleyici'",
         "Test E: alibi-detect MMD 5 akış ort. F1 0.72; bizim 0.67 (3 tohum)"]],
    9: [["Katkı ve başlık: 'tespit ve adaptasyon' → 'etiketsiz erken uyarı' (başlık güncelleme önerisi)",
         "Hibrit deney: doğruluk düşüşü ≈ L/500 parça; MMD tetiği toparlanmayı en fazla 0.4 parça kısalttı"],
        ["Sonuçlar 3'ten 30 tohuma; yeni sınıf zayıflığı 0.40 → 0.54", "3 tohumun örnekleme gürültüsü; FPR 0.047"]],
    10: [["Gerçek tablo verisi için sınır kabul edildi: anlamlılık yerine etki büyüklüğü eşiği gerekli",
          "ELEC2: her parçada alarm; olay 12/89"],
         ["PUDD karşılaştırması kendi akışında; çift kör SİU bildirisi resmi şablonda",
          "PUDD akışında P(X) sabit: PUDD F1 0.68, bizim 0 alarm (beklenen)"]],
    11: [["Küçük oranlı yeni sınıf yöntemin sınırı olarak kabul edildi; varsayılan ayar korundu",
          "T4: K = 5 ve γ×4 reddedildi (artışın güven aralığı 0'ı içeriyor, diğer akışlar bozuluyor)"],
         ["Belgelerdeki sayılar sonuç dosyalarına bağlandı", "Belge denetimi: 101 belge; 9 sunum ifadesi düzeltildi"]],
    12: [["Öneride değişiklik yok; kanıt güçlendi (lead time, rakipler, ablasyon, görüntü kaymaları 30 tohum / 100 tekrar)",
          "S1: L = 5000'de 7 etiketli dedektörden 4.2–10.0 parça önce; S2: alibi MMD 0.717 / bizim 0.704"],
         ["Tablo verisi sınırı kesinleşti", "T3: kalibre eşik alarmları 88 → 2'ye indiriyor ama bilinen olay tolerans dışında"],
         ["Tekrarlanabilirlik için sürümler sabitlendi (requirements-lock.txt)",
          "T9: permütasyon testi platformdan bağımsız; bölge-ADWIN girdi farkına duyarlı (±1 parça)"]],
    13: [["Öneride değişiklik yok; MMD-permütasyon seçimi C2ST karşısında da korundu",
          "E2: prior'da MMD-permütasyon %97.5 tespit / 0.19 parça; C2ST (MLP) %97.5 / 3.98 parça, C2ST (lojistik) %84.2 / 5.88 parça; concept'te C2ST boş alarm veriyor, MMD vermiyor"],
         ["Sonuçlar dönem raporuna ve teslim paketine dönüştürüldü", "Yeni deney yok (C2ST hariç)"]],
}

# --------------------------------------------------------------------------------------------- #
# Problem ve yöntem (aşamaya göre)
# --------------------------------------------------------------------------------------------- #
PROBLEM = {
    "v0": ["Klasik makine öğrenmesi modelleri I.I.D. veri varsayımına dayanır; akan veride dağılım zamanla değişir (kavram "
           "kayması). Yaygın dedektörler sınıflandırıcı hatasını izler ve her tahminden hemen sonra doğru etiketin geldiğini "
           "varsayar; oysa tıbbi teşhis, kredi ya da siber güvenlik gibi alanlarda etiketler haftalar sonra gelir ya da hiç "
           "gelmez (doğrulama gecikmesi).",
           "Araştırma sorusu: etiketler L adım gecikse dahi, girdi dağılımı üzerindeki istatistiksel mesafeler izlenerek "
           "performans düşüşü yaşanmadan erken uyarı üretilebilir mi?"],
    "v1": ["Geleneksel kavram kayması tespit ve adaptasyon yöntemleri, modelin anlık tahmin hatalarını ölçebilmek için denetimli "
           "sınıf etiketlerinin kesintisiz biçimde sisteme aktığını varsayar. Gerçek dünya akışlarında, sensör ağlarında ve "
           "robotik algı sistemlerinde etiketler gecikmeli ulaşır ya da etiketleme maliyeti nedeniyle hiç temin edilemez; DDM, "
           "DWM ve Page-Hinkley gibi hata tabanlı yöntemler bu ortamlarda körleşir.",
           "Temel problem: etiket akışının bulunmadığı veya yüksek gecikmeyle sağlandığı veri hatlarında, dağılım bozulmalarını "
           "öznitelik uzayından istatistiksel mesafelerle izleyerek kaymayı model performansı çökmeden önce yakalamak ve "
           "gecikmeli etiketler geldiğinde dinamik bir uzman havuzuyla sistemi uyarlamak."],
    "v2": ["v1'deki problem görsel akışlara taşınmıştır: kamera ve otonom algı gibi yüksek boyutlu görsel akışlarda ham piksel "
           "uzayındaki boyut laneti, etiket yokluğunda model başarımının sessizce düşmesine yol açar.",
           "Temel problem: etiketlerin yüksek doğrulama gecikmesiyle geldiği görsel akışlarda, dağılım bozulmalarını derin temsil "
           "uzayından ve istatistiksel mesafelerle etiket bağımsız izleyerek kaymayı erken yakalamak ve gecikmeli etiketlerle "
           "uyarlamak."],
    "v3": ["Görsel akışlarda etiketler insan doğrulamasıyla yüzlerce/binlerce örnek gecikmeyle gelir; hata tabanlı dedektörler "
           "bu süre boyunca kördür. Problem, kaymayı etiket beklemeden derin temsil uzayındaki dağılım farkından erken fark etmek "
           "ve bu uyarının etiketli dedektörlere göre öne geçme süresini (lead time) ölçmektir.",
           "Kayma P(X, Y) = P(X) · P(Y|X) olarak ayrışır. Yalnızca P(Y|X) değiştiğinde hiçbir etiketsiz yöntem kaymayı göremez "
           "(Hu ve ark., 2020). Bu nedenle problem ikiye ayrılmıştır: girdi dağılımının değiştiği kaymalar için etiketsiz erken "
           "uyarı; yalnızca etiket kuralının değiştiği kaymalar için gecikmeli etiketle doğrulama."],
}
YONTEM = {
    "v0": ["Aday yaklaşım: girdi dağılımında istatistiksel mesafe (MMD ya da otomatik kodlayıcı tabanlı) izlemek ve bir karar "
           "mekanizmasıyla (ADWIN / eşik) erken uyarı üretmek.",
           "Aday veri setleri ön araştırması: ELEC2 ve CIFAR-10 (Hafta 2'de netleşecek)."],
    "v1": ["Girdi akışından elde edilen öznitelik vektörlerinin dağılımı kayan referans pencereler üzerinden Wasserstein, "
           "Kolmogorov-Smirnov ve MMD ile taranır; sapma skoru ADWIN'e beslenir, Page-Hinkley ikincil doğrulayıcıdır.",
           "Erken uyarıdan sonra veriler tampona alınır; gecikmeli etiketler gelince AddExp/DWM mantığıyla yeni uzman eklenir.",
           "Taban çizgisi: denetimli DDM.",
           "Veri setleri: SEA Concepts, Rotating Hyperplane, Random RBF (sentetik) ve ELEC2 (gerçek)."],
    "v2": ["Temsil: önceden eğitilmiş ResNet-18 ve evrişimli otomatik kodlayıcı (ConvAutoencoder) ile gizil öznitelikler.",
           "Denetimsiz erken uyarı: gizil uzayda Wasserstein/KS/MMD; otomatik kodlayıcı yeniden yapılandırma hatası ve PUDD "
           "belirsizlik indeksi; ADWIN + Page-Hinkley.",
           "Tampon + AddExp/DWM ile gecikmeli uyarlama; taban çizgisi DDM.",
           "Veri setleri: CIFAR-10-CD (birincil), ELEC2, SEA/Hyperplane/RBF; etiket gecikmesi 100–5000."],
    "v3a": ["Temsil: dondurulmuş ResNet-18 → 512 boyutlu gömme.",
            "Mesafe: referans ve güncel parça (500 görsel) arasında RBF çekirdekli MMD²; bant genişliği medyan hilesi.",
            "Karar: (i) B = 200 permütasyonlu iki örneklem testi (α = 0.01); (ii) bölge-ADWIN: K-Means K = 10 bölge, her bölge "
            "ADWIN(δ/K). Alarm sonrası referans yenilenir.",
            "Gecikme ve uyarlama: etiket gecikme kuyruğu, gecikmeli DDM karşılaştırması, DWM topluluğu.",
            "Değerlendirme: Cerqueira ve ark. (2026) protokolü (recall, F1, MDT, FAR)."],
    "v3b": ["Uyarlama katmanı yeniden konumlandırıldı: deney, gecikmeli etiketle uyarlamanın etiket gecikmesini kısaltamadığını "
            "gösterdi; uyarlama artık katkı değil, gecikmeli etiketle doğrulama aracıdır."],
}


def problem_metni(h):
    return PROBLEM["v0" if h == 1 else "v1" if h <= 3 else "v2" if h <= 6 else "v3"]


def yontem_metni(h):
    if h == 1:
        return YONTEM["v0"]
    if h <= 3:
        return YONTEM["v1"]
    if h <= 6:
        return YONTEM["v2"]
    return YONTEM["v3a"] + (YONTEM["v3b"] if h >= 9 else [])


def veri_setleri(h):
    s = []
    if h == 1:
        return [["ELEC2, CIFAR-10", "Aday (ön araştırma)"]]
    if h >= 2:
        s += [["SEA Concepts, Rotating Hyperplane, Random RBF (sentetik)",
               "Planlandı" if h <= 6 else "Kullanılmadı: görsel akışa odaklanınca yerini OWDSG/Failing Loudly aldı (H7–8)"]]
        s += [["ELEC2 (gerçek, tablo)", "Planlandı" if h <= 9 else "Kullanıldı (H10): her parçada alarm; etki büyüklüğü gerekli"]]
    if h >= 4:
        s += [["CIFAR-10-CD (görsel, 100 parça)", "Planlandı (birincil)" if h <= 5 else "Üreteç yazıldı (H6)" if h == 6 else
               "Kullanılıyor: prior + concept senaryoları"]]
    if h >= 5:
        s += [["Covertype (büyük veri)", "Planlandı" if h <= 6 else "Kullanılmadı"]]
    if h >= 6:
        s += [["PUDD sine akışı", "Taban çizgisi (H6)"]]
    if h >= 7:
        s += [["OWDSG (ani, yumuşak, yeni sınıf)", "Kullanılıyor (Test A)"]]
    if h >= 8:
        s += [["Failing Loudly görüntü kaymaları + CIFAR-10.1", "Kullanılıyor (Test I)"]]
    if h >= 10:
        s += [["PUDD'nin kendi CIFAR-10 akışı", "Kullanıldı (H10)"]]
    return s


def taahhut(h):
    def d(plan, *asama):
        for hafta, durum in reversed(asama):
            if h >= hafta:
                return durum
        return plan
    return [
        ["Veri simülasyon servisi (etiket gecikmesi 100–5000)", d("Planlandı", (6, "⚠️ Akış üreteci yazıldı"),
                                                                  (7, "✅ Üreteç + gecikme kuyruğu"))],
        ["Denetimsiz drift motoru", d("Planlandı", (6, "⚠️ MMD motoru iskeleti"), (7, "✅ MMD + permütasyon / bölge-ADWIN"))],
        ["Adaptif topluluk (tampon, AddExp/DWM)", d("Planlandı", (6, "⚠️ İskelet"), (7, "⚠️ DWM düzeltildi; AddExp yok"),
                                                    (9, "⚠️ Çalışıyor; faydası sınırlı (deney)"))],
        ["Web izleme paneli ve kıyaslama ekranı", d("Planlandı", (8, "⚠️ Canlı demo (matplotlib); panel H12"),
                                                    (12, "✅ Streamlit paneli: canlı izleme + kıyaslama sekmesi"))],
        ["Docker Compose paketi", d("Planlandı", (8, "⏳ H12"), (12, "⚠️ Dockerfile + compose.yaml yazıldı; imaj derlemesi öğrencide"))],
    ]


def teslim(h):
    return [
        ["GitHub kaynak kod deposu", "✅" if h >= 8 else "Planlandı"],
        ["8. hafta dönem ara raporu", "✅" if h >= 8 else "Planlandı"],
        ["1. Ara Teslim (problem tanımı, literatür)", "✅ 88.3" if h >= 5 else "Planlandı"],
        ["15. hafta bitirme tezi", "Planlandı" if h < 9 else "⏳ Sonuçların çoğu hazır" if h < 13 else
         "⚠️ AP dönem raporu v1.0 taslağı (MD + PDF + DOCX); danışman onayı bekleniyor"],
        ["Kullanım kılavuzu ve demo videosu", "⚠️ Panel kullanım kılavuzu (MD + PDF); video öğrencide" if h >= 12 else
         "⚠️ README + demo betiği; video öğrencide" if h >= 8 else "Planlandı"],
        ["(Ek) IEEE SİU 2027 bildirisi", "—" if h < 6 else "Planlandı" if h < 10 else "⚠️ Çift kör taslak, resmi şablon"
         if h < 12 else "⚠️ 30 tohumlu sonuçlar işlendi; Overleaf derlemesi ve 4 sayfa kontrolü kaldı"],
        ["(Ek) TÜBİTAK 2209-A", "Hedef" if h < 8 else "⚠️ Taslak" if h == 8 else "⏳ Başvuru öğrencide" if h < 12 else "— Başvuru yapılmadı; kapsam dışı"],
    ]


BULGU = {
    6: [["River dedektörleri (sentetik)", "ADWIN 0, KSWIN 2, DDM 4 yanlış alarm"],
        ["PUDD (sine, GNB)", "≈ %83.6 ortalama doğruluk (10 tam koşu)"]],
    7: [["ResNet-18 + MMD, prior (3 tohum)", "12/12 tespit, 0 yanlış alarm; gecikme 0.5 (perm.) / 1.0 (bölge) parça"],
        ["Ablasyon (ham piksel)", "Tespit 12 → 8, gecikme 0.5 → 4.8 parça"],
        ["concept (negatif kontrol)", "Alarm yok (beklenen)"],
        ["Test A–D", "OWDSG ani/yumuşak 1.00; ABCD prior 0; lead time (Test C); AL_delay çalışmadı"]],
    8: [["Lead time, L = 5000 (Test C)", "ADWIN/DDM/HDDM_A/RDDM'den 9.2–9.9 parça önce"],
        ["Dış kütüphaneler (Test E–H)", "MMD ailesi en iyi; alibi MMD ile eşdeğer"],
        ["Görüntü kaymaları (Test I, n = 1000)", "Gürültü 0.81, dönüşüm 0.83, CIFAR-10.1 1.00; ham pikselden 1.9–6.7 kat güçlü"]],
    9: [["prior, 30 tohum", "F1 0.98 (her iki mekanizma), yanlış alarm ≈ 0"],
        ["Yeni sınıf, 30 tohum", "F1 0.54 (3 tohumda 0.40)"],
        ["Yanlış alarm kalibrasyonu", "0.047 (α = 0.05, 100 tekrar)"],
        ["Hibrit uyarlama", "Toparlanmada en fazla 0.4 parça kazanç (olumsuz sonuç)"]],
    10: [["PUDD kendi akışında", "PUDD F1 0.68; bizim 0 alarm (P(X) sabit)"],
         ["ELEC2", "Her parçada alarm; bilinen olay 12/89"]],
    11: [["T4 yeni sınıf (30 tohum)", "K = 5: +0.07 [−0.05, +0.20], prior −0.06 → ret; γ×4: +0.05 [−0.04, +0.13] → ret"]],
    12: [["Lead time, L = 5000 (S1, 30 tohum)", "7 etiketli dedektörden 4.2–10.0 parça önce (ADWIN/DDM/HDDM_A/RDDM: 8.0–9.9)"],
         ["13 etiketsiz rakip (S2, 30 tohum)", "5 akış ort. F1: alibi MMD 0.717, bizim 0.704 (2.)"],
         ["Ham piksel ablasyonu (S3, 30 tohum)", "prior tespiti %97.5 → %59"],
         ["Görüntü kaymaları (S4, 100 tekrar, n = 1000)", "Gürültü 0.81, dönüşüm 0.81, sınıf çıkarma 0.39, CIFAR-10.1 1.00; ham pikselden 2.1–6.3 kat"],
         ["PUDD (S5 100 bölüm; T7 gecikmeli)", "F1 0.63; etiket D parça gecikince tepki tam D parça kayıyor"],
         ["Çevrimiçi MMD (S6) ve ELEC2 eşiği (T3)", "Çevrimiçi F1 0.55; ELEC2 alarmları 88 → 2, olay yine kaçıyor"]],
    13: [["C2ST karşılaştırması (E2, prior, 30 tohum)",
          "Tespit / gecikme / yanlış alarm: MMD-perm. %97.5 / 0.19 / 0; C2ST-MLP %97.5 / 3.98 / 0.27; C2ST-lojistik %84.2 / 5.88 / 0.57"],
         ["C2ST karşılaştırması (E2, concept)", "P(X) sabitken alarm / koşu: MMD-perm. 0; C2ST-MLP 0.70; C2ST-lojistik 0.77 (hepsi boş alarm)"]],
}

DURUM = {
    1: "Konu belirlendi; problem çerçevesi ve ilk hipotez yazıldı. Henüz kod veya deney yok.",
    2: "İlk resmi öneri (v1) teslim edildi. Yöntem adayları ve veri setleri belirli; uygulama başlamadı.",
    3: "Literatür taraması tamamlandı. No Free Lunch sonucu, değerlendirmenin iki senaryolu olması gerektiğini gösterdi; "
       "bu değişiklik v2'ye yansıtılacak.",
    4: "Öneri görsel akışa taşındı (v2). Açık kaynak depolar tarandı; matematiksel temel yazıldı.",
    5: "1. Ara Teslim 88.3 ile kabul edildi. Danışman direktifiyle önce taban çizgisi kurulacak; veri setleri önceliklendirildi.",
    6: "Ortam kuruldu; River ve PUDD taban çizgisi çalıştı; CIFAR-10-CD üreteci ve EDA tamam. Ana yöntem henüz deneylenmedi.",
    7: "Yöntem ilk kez deneylendi: prior'da 12/12, 0 yanlış alarm. P(X) bulgusu deney tasarımını iki senaryoya çevirdi; "
       "öneri bileşenleri sadeleşti.",
    8: "Vize: çalışan prototip GitHub'da; 9 dış testle dış geçerlilik; lead time ölçüldü. İddia 'referans MMD ile eşdeğer' "
       "olarak düzeltildi.",
    9: "Sonuçlar 30 tohumla sağlamlaştı. Hibrit deney uyarlamanın sınırını gösterdi; projenin katkısı 'etiketsiz erken uyarı' "
       "olarak netleşti ve başlık güncellemesi önerildi.",
    10: "Etiketli rakip (PUDD) kendi akışında ve gerçek tablo verisi (ELEC2) sınandı; sınırlar belgelendi. SİU bildirisi taslağı "
        "resmi şablonda.",
    11: "On haftanın bilançosu çıkarıldı; belgeler sonuç dosyalarına bağlandı. Yeni sınıf zayıflığı ayarla çözülemedi ve sınır "
        "olarak kabul edildi. Kalan testler: lead time 30 tohum, ELEC2 eşik, PUDD gecikmeli.",
    12: "Danışmanın sunucusunda 30 tohum / 100 tekrarla koşulan testler bütün ana sonuçları doğruladı; öneride değişiklik "
        "gerekmedi. Çalışan prototip Streamlit izleme paneline ve Docker paketine dönüştü. Kalan işler: SİU bildirisinin "
        "derlenmesi, demo videosu ve dönem raporu.",
    13: "Deneyler tamamlandı; literatürdeki son karşılaştırma eksiği (C2ST) kapatıldı ve MMD-permütasyon daha hızlı ve daha "
        "az yanlış alarmlı çıktı. Sonuçlar dönem raporu taslağına, akademik figürlere ve teslim paketine dönüştürüldü. Kalan "
        "işler: raporun ve bildirinin danışman onayı, intihal taraması, jüri sunumu provası.",
}

SONRAKI = {
    1: ["AP öneri formunun hazırlanması", "Veri seti taraması (ELEC2, CIFAR-10)", "İlk 10 çekirdek makale"],
    2: ["Literatür taraması ve taksonomi", "Gözetimsiz yöntemlerin sınıflandırılması"],
    3: ["Matematiksel tanımlar", "Açık kaynak depo taraması", "Önerinin ikinci sürümü (görsel akış)"],
    4: ["1. Ara Teslim raporu", "NotebookLM", "Taban çizgisi deney planı"],
    5: ["PUDD ve River taban çizgisi koşuları", "SİU 2027 yol haritası"],
    6: ["Derin temsil + MMD deneyleri", "Birim testler", "Dış depolarla ilk karşılaştırmalar"],
    7: ["Vize: prototip demo, ek dış testler, TÜBİTAK taslağı"],
    8: ["Doğrulama gecikmesi altında hibrit uyarlama", "30 tohumlu tekrar"],
    9: ["PUDD kendi akışında", "ELEC2", "SİU şablonu"],
    10: ["Test C 30 tohum (lead time)", "Yeni sınıf için ayar denemesi", "ELEC2 etki büyüklüğü eşiği"],
    11: ["Test C 30 tohum ve Şekil 2", "ELEC2 eşik", "PUDD gecikmeli", "Hafta 12: Streamlit paneli ve Docker",
         "Hafta 13: SİU v1.0, AP dönem raporu"],
    12: ["SİU bildirisi: Overleaf derlemesi, 4 sayfa kontrolü, anonim depo bağlantısı", "Docker imajının derlenmesi ve demo videosu",
         "Hafta 13: SİU v1.0, AP dönem raporu taslağı", "Danışmana: sunucu ortamının pip freeze çıktısı (T9)"],
    13: ["Dönem raporu ve SİU bildirisi v1.0'ın danışmana gönderilmesi", "Hafta 14: intihal taraması (Turnitin)",
         "Hafta 14: jüri sunumu ve prova videosu", "Hafta 15: final savunması (30 Aralık–6 Ocak)"],
}

REF_V2 = [
    (1, "Lu, J., Lu, Y., Liu, A., & Zhang, G. (2025). Early Concept Drift Detection via Prediction Uncertainty (PUDD). AAAI.",
     "https://github.com/RocStone/PUDD", {4: "Planlandı", 6: "Taban çizgisi (sine)", 10: "Kendi akışında karşılaştırma"}),
    (2, "Jaworski, M., Duda, P., & Rutkowski, L. (2020). Concept Drift Detection Using Autoencoders in Data Streams Processing. LNCS.",
     "—", {4: "Planlandı", 7: "Kullanılmadı: otomatik kodlayıcı çıkarıldı"}),
    (3, "Alencar, B., Cassales, G., Gomes, H. M., et al. (2026). Concept drift detection in delayed and partially labeled data "
        "streams: An experimental survey. Digital Signal Processing, 182.",
     "https://github.com/BrennoMello/comparation-partially-delay-drift", {4: "Planlandı", 7: "Kullanıldı: Test C (MOA)"}),
    (4, "Cerqueira, V., Gomes, H. M., Heyden, M., Pfahringer, B., & Bifet, A. (2026). A Framework for Evaluating and "
        "Benchmarking Concept Drift Detection Methods. ACM SIGKDD.",
     "https://github.com/vcerqueira/experiments-drift_evaluation", {4: "Planlandı", 7: "Kullanıldı: protokol + ABCD"}),
    (5, "Komorniczak, J., & Ksieniewicz, P. (2024). Unsupervised Concept Drift Detection based on Parallel Activations of "
        "Neural Network (PADD). arXiv:2404.07776.", "https://github.com/w4k2/padd", {4: "Planlandı", 7: "Kullanılmadı"}),
    (6, "Castellani, A., Schmitt, S., & Hammer, B. (2022). Stream-Based Active Learning with Verification Latency in "
        "Non-stationary Environments. ICANN.", "https://github.com/Castel44/AL_delay",
     {4: "Planlandı", 7: "Denendi, çalıştırılamadı (33/34 modül yok)"}),
    (7, "Komorniczak, J. (2025). Synthetic Non-stationary Data Streams for Recognition of the Unknown (OWDSG).",
     "https://github.com/JKomorniczak/OWDSG", {4: "Planlandı", 7: "Kullanıldı: Test A"}),
]
REF_EK = [
    (8, "Hu, H., Kantardzic, M., & Sethi, T. S. (2020). No Free Lunch Theorem for Concept Drift Detection in Streaming Data "
        "Classification: A Review. WIREs Data Mining and Knowledge Discovery, 10.", "—", 7, "İki senaryolu tasarımın gerekçesi"),
    (9, "Gretton, A., Borgwardt, K. M., Rasch, M. J., Schölkopf, B., & Smola, A. (2012). A Kernel Two-Sample Test. JMLR, 13.",
     "—", 7, "MMD"),
    (10, "Rabanser, S., Günnemann, S., & Lipton, Z. C. (2019). Failing Loudly: An Empirical Study of Methods for Detecting "
         "Dataset Shift. NeurIPS.", "https://github.com/steverab/failing-loudly", 8, "Test I"),
    (11, "Recht, B., Roelofs, R., Schmidt, L., & Shankar, V. (2019). Do ImageNet Classifiers Generalize to ImageNet? ICML.",
     "https://github.com/modestyachts/CIFAR-10.1", 8, "CIFAR-10.1 doğal kayma"),
    (12, "Gözüaçık, Ö., Büyükçakır, A., Bonab, H., & Can, F. (2019). Unsupervised Concept Drift Detection with a "
         "Discriminative Classifier. CIKM.", "https://github.com/ogozuacik/d3-discriminative-drift-detector-concept-drift",
     8, "Test H"),
    (13, "Açık kaynak kütüphaneler: alibi-detect (SeldonIO), frouros (IFCA), menelaus (MITRE).",
     "github.com/SeldonIO/alibi-detect · github.com/IFCA/frouros · github.com/mitre/menelaus", 8, "Test E, F, G"),
    (14, "Harries, M. (1999). Splice-2 Comparative Evaluation: Electricity Pricing. UNSW-CSE-TR-9905.",
     "river.datasets.Elec2", 10, "ELEC2"),
]
LITERATUR_H3 = ["Alencar ve ark. (2026) — gecikmeli/kısmi etiketli akışlar derlemesi",
                "Castellani ve ark. (2022) — doğrulama gecikmeli aktif öğrenme",
                "Cerqueira ve ark. (2026) — kayma dedektörü değerlendirme çerçevesi",
                "Elwell & Polikar (2011) — Learn++.NSE",
                "Gemaque ve ark. (2020) — gözetimsiz kayma tespiti derlemesi",
                "Gulcan & Can (2023) — çok etiketli akışlarda gözetimsiz tespit",
                "Hu ve ark. (2020) — No Free Lunch",
                "Jaworski ve ark. (2020) — otomatik kodlayıcı ile tespit",
                "Komorniczak (2025) — OWDSG; Komorniczak & Ksieniewicz (2024) — PADD",
                "Lu ve ark. (2025) — PUDD", "Umer ve ark. (2017) — LEVELIW, aşırı doğrulama gecikmesi"]


def ref_durum(tablo, h):
    d = None
    for hafta, durum in sorted(tablo.items()):
        if h >= hafta:
            d = durum
    return d


def form(h):
    bt, be = BASLIK[baslik_no(h)]
    o = [{"tip": "ust", "metin": "BİLGİSAYAR MÜHENDİSLİĞİ BÖLÜMÜ"},
         {"tip": "ust", "metin": "BİTİRME PROJESİ ÖNERİ FORMU"},
         {"tip": "altust", "metin": f"Hafta {h} sürümü ({SURUM[h]}) · {TARIH[h]}"},
         {"tip": "bolum", "metin": "PROJE BİLGİLERİ"},
         {"tip": "alan", "etiket": "Proje Başlığı (Türkçe)" + (" — güncel öneri, danışman onayına" if h >= 9 else ""), "deger": bt},
         {"tip": "alan", "etiket": "Proje Başlığı (İngilizce)", "deger": be}]
    if h >= 9:
        o.append({"tip": "alan", "etiket": "Önceki başlık (v2, Hafta 4)", "deger": BASLIK[2][0]})
    o += [{"tip": "alan", "etiket": "Öğrenci Adı / No", "deger": "Çağatay ALTINTOPAÇ / 230201072"},
          {"tip": "alan", "etiket": "Danışman", "deger": "Doç. Dr. Alpaslan Burak İNNER"},
          {"tip": "alan", "etiket": "Dönem", "deger": "2026–2027 Güz Yarıyılı"},
          {"tip": "alan", "etiket": "Form sürümü", "deger": f"{SURUM[h]} (Hafta {h})"},
          {"tip": "bolum", "metin": f"MEVCUT DURUM (HAFTA {h})"},
          {"tip": "p", "metin": DURUM[h]},
          {"tip": "bolum", "metin": "BU HAFTANIN ÇALIŞMALARI"}]
    o += [{"tip": "madde", "metin": x} for x in CALISMA[h]]
    o += [{"tip": "bolum", "metin": "BU HAFTAKİ ÖNERİ DEĞİŞİKLİKLERİ VE GEREKÇELERİ"},
          {"tip": "tablo", "basliklar": ["Ne değişti", "Hangi koşulda / kanıt"], "satirlar": DEGISIM[h], "genislik": [55, 45]},
          {"tip": "bolum", "metin": "PROBLEM TANIMI"}]
    o += [{"tip": "p", "metin": x} for x in problem_metni(h)]
    o += [{"tip": "bolum", "metin": "ÖNERİLEN ÇÖZÜM YÖNTEMİ, KULLANILACAK ALGORİTMALAR VE VERİ SETLERİ"}]
    o += [{"tip": "madde", "metin": x} for x in yontem_metni(h)]
    o += [{"tip": "p", "metin": "Veri setleri ve durumları:"},
          {"tip": "tablo", "basliklar": ["Veri seti / akış", "Durum"], "satirlar": veri_setleri(h), "genislik": [45, 55]}]
    if h in BULGU or h > 6:
        satir = [r for w in sorted(BULGU) if w <= h for r in BULGU[w]]
        o += [{"tip": "bolum", "metin": "ELDE EDİLEN BULGULAR (BİRİKİMLİ)"},
              {"tip": "tablo", "basliklar": ["Konu", "Sonuç"], "satirlar": satir, "genislik": [38, 62]}]
    o += [{"tip": "bolum", "metin": "DÖNEM SONU SOMUT TAAHHÜTLER (15. HAFTA TESLİMATI)"},
          {"tip": "tablo", "basliklar": ["Taahhüt", "Durum"], "satirlar": taahhut(h), "genislik": [50, 50]},
          {"tip": "bolum", "metin": "BEKLENEN DOSYA VE RAPOR TESLİMLERİ"},
          {"tip": "tablo", "basliklar": ["Teslim", "Durum"], "satirlar": teslim(h), "genislik": [50, 50]}]
    if h >= 2:
        gecmis = [[f"Hafta {w}", *r] for w in range(1, h + 1) for r in DEGISIM[w]]
        o += [{"tip": "bolum", "metin": "ÖNERİNİN DEĞİŞİM GEÇMİŞİ (HAFTA 1'DEN BU YANA)"},
              {"tip": "tablo", "basliklar": ["Hafta", "Ne değişti", "Hangi koşulda / kanıt"], "satirlar": gecmis,
               "genislik": [11, 47, 42]}]
    o += [{"tip": "bolum", "metin": "SONRAKİ ADIMLAR"}]
    o += [{"tip": "madde", "metin": x} for x in SONRAKI[h]]
    o += [{"tip": "bolum", "metin": "REFERANS MAKALELER VE İLGİLİ GİTHUB BAĞLANTILARI"}]
    if h <= 2:
        o.append({"tip": "p", "metin": "Bu sürümde kaynakça bölümü yoktur (v1 formunda da bulunmamaktadır); literatür taraması "
                                       "Hafta 3'te yapılmıştır."})
    elif h == 3:
        o.append({"tip": "p", "metin": "Hafta 3'te incelenen literatür (kaynakça v2'de forma eklenmiştir):"})
        o += [{"tip": "madde", "metin": x} for x in LITERATUR_H3]
    else:
        for no, metin, link, tablo in REF_V2:
            o.append({"tip": "ref", "no": no, "metin": metin, "link": link, "durum": ref_durum(tablo, h)})
        for no, metin, link, hafta, rol in REF_EK:
            if h >= hafta:
                o.append({"tip": "ref", "no": no, "metin": metin, "link": link, "durum": f"Eklendi (H{hafta}): {rol}"})
    o += [{"tip": "bolum", "metin": "İMZA"}, {"tip": "imza", "metin": "ÇAĞATAY ALTINTOPAÇ"}]
    return o


def md(icerik):
    s = []
    for o in icerik:
        t = o["tip"]
        if t == "ust":
            s.append(f"# {o['metin']}" if not s else f"## {o['metin']}")
        elif t == "altust":
            s.append(f"*{o['metin']}*\n")
        elif t == "bolum":
            s.append(f"\n## {o['metin']}\n")
        elif t == "alan":
            s.append(f"**{o['etiket']}:** {o['deger']}  ")
        elif t == "p":
            s.append(o["metin"] + "\n")
        elif t == "madde":
            s.append(f"- {o['metin']}")
        elif t == "tablo":
            s.append("\n| " + " | ".join(o["basliklar"]) + " |")
            s.append("|" + "---|" * len(o["basliklar"]))
            s += ["| " + " | ".join(str(c).replace("|", "/") for c in r) + " |" for r in o["satirlar"]]
            s.append("")
        elif t == "ref":
            s.append(f"{o['no']}. {o['metin']}  \n   GitHub / kaynak: {o['link']} · *{o['durum']}*")
        elif t == "imza":
            s.append(f"**{o['metin']}**")
    return "\n".join(s) + "\n"


if __name__ == "__main__":
    veri = {str(h): form(h) for h in range(1, 14)}
    json.dump(veri, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if len(sys.argv) > 2:   # md klasörü
        import os
        for h in range(1, 14):
            open(os.path.join(sys.argv[2], f"AP_Oneri_Formu_Hafta{h:02d}.md"), "w", encoding="utf-8").write(md(veri[str(h)]))
    print("haftalık içerik yazıldı")
