# -*- coding: utf-8 -*-
import sys
sys.path.append(r"C:\Users\cagat\OneDrive\Desktop\230201072 - ÇAĞATAY ALTINTOPAÇ\kod\scripts")
from build_all import make_html, make_md, BASE_DIR
import os

# ==========================================
# HAFTA 01
# ==========================================
week01_info = {
    "week_tag": "HAFTA 01",
    "deck_title": "Proje Başlangıcı ve Araştırma Alanı Tanımı",
    "slides": [
        {
            "kicker": "BLM403 ARAŞTIRMA PROBLEMLERİ • HAFTA 01",
            "title": "Akan Veri Akışlarında Kavram Kayması ve Doğrulama Gecikmesi",
            "lead": "Proje konusunun seçimi, problem uzayının sınırlandırılması ve Danışman Doç. Dr. Alpaslan Burak İNNER ile ilk koordinasyon.",
            "content": """
            <div class="grid-3">
                <div class="card accent">
                    <div class="card-title">Araştırma Alanı</div>
                    <div class="stat-value">Akan Veri</div>
                    <div class="stat-desc">Data Stream Mining & Gerçek Zamanlı Analitik</div>
                </div>
                <div class="card warning">
                    <div class="card-title">Temel Zorluk</div>
                    <div class="stat-value">Gecikme (L)</div>
                    <div class="stat-desc">Verification Latency (Etiketsiz Süreç)</div>
                </div>
                <div class="card success">
                    <div class="card-title">Hedef Çözüm</div>
                    <div class="stat-value">Erken Alarm</div>
                    <div class="stat-desc">Gözetimsiz Dağılım Mesafesi & İstatistiksel Uyarı</div>
                </div>
            </div>
            <div class="card">
                <div class="card-title">Haftalık Yönetici Özeti</div>
                <ul class="styled-list">
                    <li><strong>Statik Model Çıkmazı:</strong> Klasik makine öğrenmesi modelleri I.I.D. (bağımsız ve özdeş dağılmış) veri varsayımına dayanır; gerçek akışlarda bu varsayım çöker.</li>
                    <li><strong>Danışman Görüşmesi:</strong> Doç. Dr. Alpaslan Burak İNNER ile yapılan ilk toplantıda, tez ve araştırma konusunun "Gecikmeli veri akışlarında gözetimsiz kavram kayması tespiti" olmasına karar verilmiştir.</li>
                    <li><strong>Dönem Hedefi:</strong> 15 haftalık süreçte teorik altyapının kurulması, literatür baseline'larının çıkarılması, derin temsil tabanlı erken uyarı mimarisinin kodlanması ve TÜBİTAK 2209-A başvurusunun yapılması.</li>
                </ul>
            </div>
            """,
            "md_notes": """
- **Statik Model Çıkmazı:** Klasik makine öğrenmesi modelleri veri dağılımının zamanla değişmediğini varsayar. Gerçek zamanlı akışlarda (IoT, finans, ağ trafiği, kamera akışları) bu varsayım geçersizdir.
- **Danışman Toplantısı:** Doç. Dr. Alpaslan Burak İNNER ile görüşülerek çalışma alanının kavram kayması ve aşırı doğrulama gecikmesi olarak çerçevelenmesi kararlaştırıldı.
- **Dönem Hedefi:** BLM403 kapsamında sadece teorik rapor değil; çalışan prototip, literatür kıyaslaması ve TÜBİTAK 2209-A proje başvurusu hedeflendi.
"""
        },
        {
            "kicker": "TEMEL KAVRAMLAR",
            "title": "Akan Veri Madenciliği ve Kavram Kayması Türleri",
            "lead": "Zaman içinde veri üreten süreçlerin olasılık dağılımlarındaki değişim mekanizmaları.",
            "content": """
            <div class="grid-2">
                <div class="card">
                    <div class="card-title">Kavram Kayması (Concept Drift) Nedir?</div>
                    <p style="font-size:13.5px; color:var(--text-secondary); margin-bottom:12px;">
                        $t$ anındaki ortak olasılık dağılımının $P_t(X, Y)$, bir sonraki $t+\Delta$ anında değişmesi durumudur:
                    </p>
                    <pre>P_{t}(X, Y) ≠ P_{t+Δ}(X, Y)</pre>
                    <ul class="styled-list" style="margin-top:12px;">
                        <li><strong>Kovaryans Kayması (Covariate Shift):</strong> $P(X)$ değişir, ancak karar kuralı $P(Y|X)$ sabit kalır.</li>
                        <li><strong>Gerçek Kavram Kayması (Real Drift):</strong> $P(Y|X)$ değişir; aynı girdi farklı sınıfa ait olmaya başlar.</li>
                    </ul>
                </div>
                <div class="card">
                    <div class="card-title">Kayma Hızı ve Modelleri</div>
                    <ul class="styled-list">
                        <li><strong style="color:#ef4444;">Ani (Sudden) Kayma:</strong> Bir anda radikal değişim (sensör arızası, rejim değişikliği).</li>
                        <li><strong style="color:#f59e0b;">Kademeli (Gradual) Kayma:</strong> Eski ve yeni rejimlerin belirli bir pencere boyunca sırayla belirmesi.</li>
                        <li><strong style="color:#38bdf8;">Artımlı (Incremental) Kayma:</strong> Parametrelerin sürekli ve yavaşça evrilmesi (aşınma, enflasyon).</li>
                        <li><strong style="color:#10b981;">Yinelenen (Recurring) Kavramlar:</strong> Mevsimsellik gibi periyodik olarak geri gelen modeller.</li>
                    </ul>
                </div>
            </div>
            """,
            "md_notes": """
- **Matematiksel İfade:** $P_t(X, Y) \\neq P_{t+\\Delta}(X, Y)$
- **Kovaryans Kayması:** Girdi dağılımı $P(X)$ kayar, $P(Y|X)$ sabittir.
- **Gerçek Kavram Kayması:** Karar sınırı $P(Y|X)$ kayar.
- **Geçiş Dinamikleri:** Ani, kademeli, artımlı ve yinelenen kayma tipleri incelendi.
"""
        },
        {
            "kicker": "ARAŞTIRMA PROBLEMİ",
            "title": "Doğrulama Gecikmesi (Verification Latency) Çıkmazı",
            "lead": "Literatürdeki çoğu algoritmanın ihmal ettiği acımasız gerçek: Etiketler bedava ve anlık değildir.",
            "content": """
            <div class="grid-2">
                <div class="card danger">
                    <div class="card-title">Literatürün İdealize Ettiği Durum (L = 0)</div>
                    <p style="font-size:13px; color:var(--text-secondary);">
                        DDM, EDDM, ADWIN gibi klasik dedektörler her $x_t$ girdisinden hemen sonra $y_t$ gerçek etiketinin geldiğini varsayar. Model anında hata oranını ölçer ve kaymayı yakalar.
                    </p>
                    <div class="stat-value" style="font-size:20px; color:#ef4444; margin-top:10px;">Gerçek Hayatta İmkânsız!</div>
                </div>
                <div class="card success">
                    <div class="card-title">Gerçek Hayat: Doğrulama Gecikmesi (L >> 0)</div>
                    <p style="font-size:13px; color:var(--text-secondary);">
                        Tıbbi teşhisler, kredi temerrütleri, siber saldırı analizleri gibi alanlarda gerçek etiket haftalar veya aylar sonra ($t + L$ anında) gelir ya da hiç gelmez (Aşırı Gecikme - EVL).
                    </p>
                    <div class="stat-value" style="font-size:20px; color:#10b981; margin-top:10px;">Gözetimsiz Yaklaşım Şart</div>
                </div>
            </div>
            <div class="card accent" style="margin-top:16px;">
                <div class="card-title">Bizim Araştırma Hipotezimiz</div>
                <p style="font-size:14px; color:#f1f5f9;">
                    "Etiketler $L$ adım gecikse dahi, veri akışının girdi dağılımı $P(X)$ üzerinde istatistiksel dağılım mesafeleri izlenerek, performans düşüşü yaşanmadan önce <strong>erken uyarı (lead-time)</strong> üretilebilir."
                </p>
            </div>
            """,
            "md_notes": """
- **Gecikmesiz Dünya ($L=0$):** Denetimli algoritmalar modelin tahmin hatasını ($e_t$) izler. Etiket anında geldiği için kayma kolayca bulunur.
- **Gecikmeli Dünya ($L > 0$):** Model hata yaptığını ancak $L$ adım sonra öğrenebilir. Bu sürede sistem sessizce yanlış kararlar üretir.
- **Hipotez:** Etikete ihtiyaç duymadan, yalnızca $X$ uzayındaki dağılım mesafeleri izlenerek erken alarm verilebilir.
"""
        },
        {
            "kicker": "DÖNEM PLANI",
            "title": "15 Haftalık Akademik ve Mühendislik Takvimi",
            "lead": "Araştırma Problemlerinden TÜBİTAK 2209-A ve IEEE Konferans Bildirisine uzanan plan.",
            "content": """
            <table class="table-custom">
                <thead>
                    <tr><th>Dönem</th><th>Haftalar</th><th>Temel Odak ve Çıktılar</th><th>Akademik Milat</th></tr>
                </thead>
                <tbody>
                    <tr><td><strong>Faz 1: Keşif</strong></td><td>Hafta 01 – 04</td><td>Problem tanımı, AP Önerisi hazırlığı, literatür taraması (survey)</td><td>AP Önerisi Formu (v1/v2)</td></tr>
                    <tr><td><strong>Faz 2: Temel</strong></td><td>Hafta 05 – 06</td><td>Baseline benchmark kurulumu, açık kaynak repo analizi, donanım testi</td><td>1. Ara Teslim (88.3 Pekiyi)</td></tr>
                    <tr><td><strong>Faz 3: Çözüm</strong></td><td>Hafta 07 – 08</td><td>Derin temsil (ResNet-18) + MMD erken uyarı, çoklu repo kıyaslama, demo</td><td>2. Ara Teslim (Vize) & TÜBİTAK 2209-A</td></tr>
                    <tr><td><strong>Faz 4: Hibrit</strong></td><td>Hafta 09 – 11</td><td>Doğrulama gecikmesi ($L$), adaptif topluluk (DWM), Monte Carlo testleri</td><td>SİU 2027 Makale Taslağı</td></tr>
                    <tr><td><strong>Faz 5: Kapanış</strong></td><td>Hafta 12 – 15</td><td>Sonuçların analizi, final tez raporu, intihal kontrolü ve sunum</td><td>Final Teslimi & Savunma</td></tr>
                </tbody>
            </table>
            """,
            "md_notes": """
- **Faz 1 (H1-H4):** Problem tanımı, AP önerisi, literatür taraması.
- **Faz 2 (H5-H6):** Baseline benchmarklar, veri envanteri, 1. Ara Teslim.
- **Faz 3 (H7-H8):** Derin temsil, MMD + ADWIN mimarisi, Vize, TÜBİTAK 2209-A.
- **Faz 4 (H9-H11):** Doğrulama gecikmesi simülasyonu, adaptif topluluk, makale yazımı.
- **Faz 5 (H12-H15):** Tez yazımı ve final savunması.
"""
        },
        {
            "kicker": "SONRAKİ ADIMLAR",
            "title": "Hafta 02 İçin Eylem Planı ve Görevler",
            "lead": "Danışman toplantısı doğrultusunda resmi proje önerisi formunun hazırlanması.",
            "content": """
            <div class="grid-2">
                <div class="card">
                    <div class="card-title">Hafta 02 Teslim Hedefleri</div>
                    <ul class="styled-list">
                        <li><strong>Resmi AP Öneri Formu:</strong> Problem tanımı, amaç, literatür özeti ve metodolojiyi içeren taslak dokümanın hazırlanması (`ap_öneri.pdf`).</li>
                        <li><strong>Veri Seti Taraması:</strong> Gecikme simülasyonuna uygun açık veri setlerinin (ELEC2, CIFAR-10) ön araştırması.</li>
                        <li><strong>Literatür Listesi:</strong> İlk 10 çekirdek makalenin toplanması ve okunması.</li>
                    </ul>
                </div>
                <div class="card accent">
                    <div class="card-title">Danışman Tavsiyeleri</div>
                    <ul class="styled-list">
                        <li>"Problemi net tanımla; kavram kayması ile veri kaymasını karıştırma."</li>
                        <li>"Gecikme parametresini matematiksel olarak baştan formüle et."</li>
                        <li>"Her hafta düzenli olarak ilerlemeleri belgele ve kayıt altına al."</li>
                    </ul>
                </div>
            </div>
            """,
            "md_notes": """
- Resmi BLM403 Proje Öneri Formu hazırlanacak (`ap_öneri.pdf`).
- Kavram kayması ve doğrulama gecikmesi matematiksel olarak ifade edilecek.
- Veri seti ve literatür listesi genişletilecek.
"""
        }
    ]
}

# ==========================================
# HAFTA 02
# ==========================================
week02_info = {
    "week_tag": "HAFTA 02",
    "deck_title": "Araştırma Problemleri Proje Önerisi (v1)",
    "slides": [
        {
            "kicker": "BLM403 ARAŞTIRMA PROBLEMLERİ • HAFTA 02",
            "title": "Proje Önerisi: Gecikmeli Veri Akışlarında Gözetimsiz Kavram Kayması Tespiti",
            "lead": "Resmi proje önerisi dokümanının sunumu, metodolojik hipotez ve sistem çerçevesi.",
            "content": """
            <div class="grid-3">
                <div class="card accent">
                    <div class="card-title">Doküman</div>
                    <div class="stat-value">AP Önerisi</div>
                    <div class="stat-desc">ap_öneri.pdf resmi teslimi yapıldı</div>
                </div>
                <div class="card success">
                    <div class="card-title">Yöntem Adayı</div>
                    <div class="stat-value">MMD / Otomatik Kodlayıcı</div>
                    <div class="stat-desc">Çok Boyutlu Özellik Dağılım Takibi</div>
                </div>
                <div class="card warning">
                    <div class="card-title">Hedef Metrik</div>
                    <div class="stat-value">Erken Uyarı</div>
                    <div class="stat-desc">Lead-Time (Örnek Kazancı)</div>
                </div>
            </div>
            <div class="card" style="margin-top:16px;">
                <div class="card-title">Proje Özet Beyanı</div>
                <p style="font-size:14px; color:#f1f5f9; line-height:1.6;">
                    Bu çalışma, akan verilerde etiketlerin anında temin edilemediği (doğrulama gecikmesi) durumlarda, gelen verilerin dağılımındaki yapısal sapmaları denetimsiz (etiketsiz) biçimde tespit eden ve model performans çöküşünden önce erken ikaz üreten bir mimari önermektedir.
                </p>
            </div>
            """,
            "md_notes": """
- **Resmi Belge:** `ap_öneri.pdf` danışmana sunuldu.
- **Proje Amacı:** Gecikmeli etiket akışlarında model çökmeden önce erken uyarı üretecek gözetimsiz bir mekanizma kurgulamak.
"""
        },
        {
            "kicker": "METODOLOJİ",
            "title": "Önerilen Üç Katmanlı Sistem Mimarisi",
            "lead": "Yüksek boyutlu girdiden erken uyarıya uzanan soyutlama adımları.",
            "content": """
            <div class="grid-3">
                <div class="card">
                    <div class="card-title">1. Temsil Katmanı</div>
                    <p style="font-size:13px; color:var(--text-secondary); margin-bottom:10px;">
                        Giriş verisinin ($X \in \mathbb{R}^D$) boyutunu küçülten ve anlamsal özellik vektörlerini çıkaran katman.
                    </p>
                    <span class="badge badge-cyan">ResNet-18 / Autoencoder</span>
                </div>
                <div class="card accent">
                    <div class="card-title">2. Mesafe Ölçüm Motoru</div>
                    <p style="font-size:13px; color:var(--text-secondary); margin-bottom:10px;">
                        Referans pencere ile güncel pencere arasındaki dağılım mesafesini istatistiksel olarak hesaplar.
                    </p>
                    <span class="badge badge-green">MMD (Maximum Mean Discrepancy)</span>
                </div>
                <div class="card">
                    <div class="card-title">3. Karar ve Erken Uyarı</div>
                    <p style="font-size:13px; color:var(--text-secondary); margin-bottom:10px;">
                        Mesafe skoru zaman serisini izleyerek anlamlı artışları alarm olarak işaretler.
                    </p>
                    <span class="badge badge-amber">ADWIN / Eşik Değeri</span>
                </div>
            </div>
            """,
            "md_notes": """
- **1. Katman:** Temsil öğrenimi (derin ağ veya otomatik kodlayıcı).
- **2. Katman:** İki örneklemli homojenlik testi / MMD dağılım mesafesi.
- **3. Katman:** İstatistiksel pencereleme ve alarm eşiği (ADWIN).
"""
        },
        {
            "kicker": "RİSK ANALİZİ",
            "title": "Araştırma Riskleri ve Çözüm Stratejileri",
            "lead": "Projenin erken safhasında öngörülen darboğazlar ve B planları.",
            "content": """
            <div class="grid-2">
                <div class="card danger">
                    <div class="card-title">Risk: Yanlış Pozitif Alarm Sıklığı (False Alarm)</div>
                    <p style="font-size:13px; color:var(--text-secondary);">
                        Akıştaki geçici gürültüler veya küçük dalgalanmalar erken uyarı mekanizmasını gereksiz tetikleyebilir.
                    </p>
                    <p style="font-size:12px; color:#10b981; margin-top:8px;">
                        <strong>Çözüm:</strong> Çift eşikli (warning + drift) filtreleme ve dinamik pencereleme kullanımı.
                    </p>
                </div>
                <div class="card warning">
                    <div class="card-title">Risk: Hesaplama Maliyeti ve Gecikme</div>
                    <p style="font-size:13px; color:var(--text-secondary);">
                        MMD matris çarpımlarının ($O(N^2)$ karmaşıklık) akan veride gerçek zamanlı işlem hızını düşürmesi.
                    </p>
                    <p style="font-size:12px; color:#10b981; margin-top:8px;">
                        <strong>Çözüm:</strong> GPU hızlandırma (CUDA), alt-örnekleme ve doğrusal karmaşıklı linear MMD incelenmesi.
                    </p>
                </div>
            </div>
            """,
            "md_notes": """
- Yanlış pozitif alarmlara karşı adaptif pencereler ve çift kademeli eşikler kullanılacak.
- Hesaplama karmaşıklığı için PyTorch GPU hızlandırma ve tensör optimizasyonu uygulanacak.
"""
        },
        {
            "kicker": "HAFTALIK DEĞERLENDİRME",
            "title": "Hafta 02 Çıktıları ve Gelecek Hafta Görevleri",
            "lead": "Proje önerisinin resmiyet kazanması ve literatür taraması hazırlıkları.",
            "content": """
            <div class="card success">
                <div class="card-title">Tamamlanan Görevler</div>
                <ul class="styled-list">
                    <li>`ap_öneri.pdf` teslim edildi ve onay sürecine girdi.</li>
                    <li>Problem tanımı ve gecikme parametrizasyonu formüle edildi.</li>
                    <li>İlk literatür havuzu oluşturuldu.</li>
                </ul>
            </div>
            <div class="card accent" style="margin-top:16px;">
                <div class="card-title">Hafta 03 Hedefleri</div>
                <ul class="styled-list">
                    <li>Gecikmeli veri akışlarında kavram kayması literatürünün kapsamlı taranması (Survey sunumu).</li>
                    <li>Gözetimsiz yöntemlerin taksonomisinin çıkarılması.</li>
                </ul>
            </div>
            """,
            "md_notes": """
- `ap_öneri.pdf` tamamlandı.
- Hafta 3 için literatür taraması ve makale survey sunumu planlandı.
"""
        }
    ]
}

print("Week 1 and 2 defined.")

# Helper to write files
def build_and_save(week_folder, file_base, info):
    os.makedirs(os.path.join(BASE_DIR, "haftalik-gorusmeler", week_folder, "sunum"), exist_ok=True)
    html_path = os.path.join(BASE_DIR, "haftalik-gorusmeler", week_folder, "sunum", f"{file_base}.html")
    md_path = os.path.join(BASE_DIR, "haftalik-gorusmeler", week_folder, "sunum", f"{file_base}.md")
    
    html_content = make_html(info)
    md_content = make_md(info)
    
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(md_content)
    print(f"Saved: {html_path} and {md_path}")

build_and_save("Hafta-01", "hafta01_sunum", week01_info)
build_and_save("Hafta-02", "hafta02_sunum", week02_info)
