# -*- coding: utf-8 -*-
import sys
sys.path.append(r"C:\Users\cagat\OneDrive\Desktop\230201072 - ÇAĞATAY ALTINTOPAÇ\kod\scripts")
from build_all import make_html, make_md, BASE_DIR
import os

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

# ==========================================
# HAFTA 03
# ==========================================
week03_info = {
    "week_tag": "HAFTA 03",
    "deck_title": "Literatür Taraması: Gecikmeli Akışlarda Kavram Kayması Taksonomisi",
    "slides": [
        {
            "kicker": "BLM403 ARAŞTIRMA PROBLEMLERİ • HAFTA 03",
            "title": "Navigating Concept Drift in Delayed Data Streams: Literatür Özeti",
            "lead": "Gecikmeli ve kısmi etiketli veri akışlarında kavram kayması tespiti üzerine yapılmış temel çalışmaların analizi.",
            "content": """
            <div class="grid-3">
                <div class="card accent">
                    <div class="card-title">İncelenen Makale</div>
                    <div class="stat-value">12+</div>
                    <div class="stat-desc">IEEE, ACM, Elsevier, Springer Kaynakları</div>
                </div>
                <div class="card warning">
                    <div class="card-title">Kilit Survey</div>
                    <div class="stat-value">Alencar 2026</div>
                    <div class="stat-desc">Concept Drift in Delayed Streams Survey</div>
                </div>
                <div class="card success">
                    <div class="card-title">Temel Bulgusal Teorem</div>
                    <div class="stat-value">No Free Lunch</div>
                    <div class="stat-desc">Hu ve ark. (2020) Unsupervised Drift</div>
                </div>
            </div>
            <div class="card" style="margin-top:16px;">
                <div class="card-title">Haftalık Yönetici Özeti</div>
                <p style="font-size:13.5px; color:var(--text-secondary); line-height:1.6;">
                    Bu hafta, <code>Navigating_Concept_Drift_in_Delayed_Data_Streams.pdf</code> sunumu hazırlanarak danışmana sunulmuştur. Literatürdeki yöntemler denetimli, yarı denetimli ve gözetimsiz olarak sınıflandırılmış; gecikmenin doğrulama üzerindeki yıkıcı etkileri ve etiket bağımsız erken tespit olanakları kuramsal olarak irdelenmiştir.
                </p>
            </div>
            """,
            "md_notes": """
- **Kapsam:** 12'den fazla uluslararası hakemli makale incelendi.
- **Odak Survey:** Alencar ve ark. (2026) ile Hu ve ark. (2020) "No Free Lunch Theorem for Concept Drift Detection".
- **Çıktı:** `Navigating_Concept_Drift_in_Delayed_Data_Streams.pdf` sunumu yapıldı.
"""
        },
        {
            "kicker": "LİTERATÜR TAKSONOMİSİ",
            "title": "Gözetimsiz Drift Tespiti Yöntemlerinin Sınıflandırılması",
            "lead": "Etiket gerektirmeyen yaklaşımların güçlü ve zayıf yönleri.",
            "content": """
            <div class="grid-3">
                <div class="card">
                    <div class="card-title">1. Dağılım Tabanlı Yöntemler</div>
                    <p style="font-size:13px; color:var(--text-secondary); margin-bottom:8px;">
                        Girdi uzayında istatistiksel testler veya mesafe metrikleri uygular.
                    </p>
                    <ul class="styled-list">
                        <li><strong>Metrikler:</strong> MMD, Wasserstein, Kolmogorov-Smirnov.</li>
                        <li><strong>Avantaj:</strong> Modelden bağımsız, matematiksel kesinlik.</li>
                    </ul>
                </div>
                <div class="card">
                    <div class="card-title">2. Yoğunluk ve Kümeleme</div>
                    <p style="font-size:13px; color:var(--text-secondary); margin-bottom:8px;">
                        Veri yoğunluğunu veya küme merkezlerinin zamansal kaymasını izler.
                    </p>
                    <ul class="styled-list">
                        <li><strong>Yöntemler:</strong> k-Means kayması, GMM, Micro-clusters.</li>
                        <li><strong>Kısıt:</strong> Yüksek boyutta hesaplama patlaması.</li>
                    </ul>
                </div>
                <div class="card accent">
                    <div class="card-title">3. Model Çıktısı & Belirsizlik</div>
                    <p style="font-size:13px; color:var(--text-secondary); margin-bottom:8px;">
                        Modelin tahmin entropisi veya marjinal belirsizliğindeki değişimleri izler.
                    </p>
                    <ul class="styled-list">
                        <li><strong>Örnekler:</strong> PUDD (Lu et al., 2025).</li>
                        <li><strong>Kısıt:</strong> Kalibre edilmemiş modellerde yanıltıcıdır.</li>
                    </ul>
                </div>
            </div>
            """,
            "md_notes": """
- **Dağılım Tabanlı:** MMD, Wasserstein, KS-testi. Girdi dağılımını doğrudan izler.
- **Yoğunluk Tabanlı:** Kümeleme merkezleri ve yoğunluk kestirimi.
- **Belirsizlik Tabanlı:** Model tahmin entropisi (PUDD vb.).
"""
        },
        {
            "kicker": "KURAMSAL SINIRLAR",
            "title": "Hu ve ark. (2020) No Free Lunch Teoremi ve Çıkarsamaları",
            "lead": "Etiketsiz kavram kayması tespitinin sınırlarını belirleyen temel matematiksel gerçek.",
            "content": """
            <div class="card danger">
                <div class="card-title">No Free Lunch Teoremi (Hu et al., 2020)</div>
                <p style="font-size:14px; color:#f1f5f9; line-height:1.6;">
                    "Eğer giriş dağılımı $P(X)$ değişmezken yalnızca koşullu dağılım $P(Y|X)$ değişiyorsa (saf gerçek kavram kayması), hiçbir denetimsiz (etiketsiz) algoritma bu kaymayı tespit edemez."
                </p>
            </div>
            <div class="card success" style="margin-top:16px;">
                <div class="card-title">Bizim Projemiz İçin Stratejik Anlamı</div>
                <ul class="styled-list">
                    <li>Gözetimsiz erken uyarı, girdi özellik uzayındaki yansımaları ($P(X)$ kaymasını) izleyerek anlamlı olabilir.</li>
                    <li>Deney kurgumuzda hem girdi uzayının değiştiği (kovaryans/önsel kayma) hem de karar sınırının değiştiği iki ayrı senaryo tanımlamalıyız.</li>
                </ul>
            </div>
            """,
            "md_notes": """
- Hu ve ark. (2020) makalesi projenin ana teorik mihenk taşıdır.
- Saf $P(Y|X)$ kaymasında etiketsiz tespit imkansızdır; bu nedenle sistemin erken uyarısı $P(X)$ üzerindeki değişimlere odaklanmalıdır.
"""
        },
        {
            "kicker": "HAFTALIK DEĞERLENDİRME",
            "title": "Hafta 03 Sonuçları ve Hafta 04 Hedefleri",
            "lead": "Literatür taramasından matematiksel modelleme ve açık kaynak depoların tespitine geçiş.",
            "content": """
            <div class="grid-2">
                <div class="card success">
                    <div class="card-title">Hafta 03 Başarıları</div>
                    <ul class="styled-list">
                        <li>`Navigating_Concept_Drift_in_Delayed_Data_Streams.pdf` sunumu yapıldı.</li>
                        <li>12 çekirdek referans incelendi ve özetlendi.</li>
                        <li>Metodolojik sınırlar ve Hu (2020) teoremi tespit edildi.</li>
                    </ul>
                </div>
                <div class="card accent">
                    <div class="card-title">Hafta 04 Hedefleri</div>
                    <ul class="styled-list">
                        <li>Kavram kaymasının matematiksel tanımlarının netleştirilmesi.</li>
                        <li>GitHub üzerindeki açık kaynak repoların (PUDD, River, MOA vb.) taranması.</li>
                        <li>Proje Önerisi'nin 2. versiyonunun hazırlanması (`ap_öneri_2.pdf`).</li>
                    </ul>
                </div>
            </div>
            """,
            "md_notes": """
- Sunum başarıyla gerçekleştirildi.
- Hafta 4'te GitHub depoları ve matematiksel modellemeye odaklanılacak.
"""
        }
    ]
}

# ==========================================
# HAFTA 04
# ==========================================
week04_info = {
    "week_tag": "HAFTA 04",
    "deck_title": "Matematiksel Modeller, Açık Kaynak Repolar ve AP Önerisi v2",
    "slides": [
        {
            "kicker": "BLM403 ARAŞTIRMA PROBLEMLERİ • HAFTA 04",
            "title": "Kavram Kayması Matematiksel Modelleri ve Açık Kaynak Kütüphaneler",
            "lead": "Teorik modellerin formüle edilmesi, GitHub depolarının taranması ve AP Önerisi v2 teslimi.",
            "content": """
            <div class="grid-3">
                <div class="card accent">
                    <div class="card-title">Sunum Dosyası</div>
                    <div class="stat-value">Hafta 4 PDF</div>
                    <div class="stat-desc">4.hafta sunum.pdf teslim edildi</div>
                </div>
                <div class="card success">
                    <div class="card-title">Güncellenen Öneri</div>
                    <div class="stat-value">AP Önerisi v2</div>
                    <div class="stat-desc">ap_öneri_2.pdf dokümante edildi</div>
                </div>
                <div class="card warning">
                    <div class="card-title">İncelenen Repolar</div>
                    <div class="stat-value">6+ Kütüphane</div>
                    <div class="stat-desc">River, PUDD, MOA, OWDSG, AL_delay</div>
                </div>
            </div>
            <div class="card" style="margin-top:16px;">
                <div class="card-title">Haftalık Teslimler</div>
                <ul class="styled-list">
                    <li><code>ap_öneri_2.pdf</code>: Danışman geri bildirimleriyle revize edilmiş resmi proje önerisi metni.</li>
                    <li><code>Kavram_Kaymasi_Temel_Kavramlar.pdf</code>: Matematiksel tanımlar ve olasılık dağılımları notları.</li>
                    <li><code>testgithubları.pdf</code>: GitHub açık kaynak drift tespiti kütüphanelerinin analizi.</li>
                </ul>
            </div>
            """,
            "md_notes": """
- **Teslimler:** `4.hafta sunum.pdf`, `ap_öneri_2.pdf`, `Kavram_Kaymasi_Temel_Kavramlar.pdf`, `testgithubları.pdf`.
- GitHub depoları ve temel matematiksel çerçeve netleştirildi.
"""
        },
        {
            "kicker": "AÇIK KAYNAK DEPOLAR",
            "title": "İncelenen Açık Kaynak Çerçeveler ve Rolleri",
            "lead": "Projeye entegre edilebilecek veya kıyaslama (baseline) olarak kullanılacak repolar.",
            "content": """
            <table class="table-custom">
                <thead>
                    <tr><th>Kütüphane / Repo</th><th>Geliştirici / Yıl</th><th>Giriş Sinyali</th><th>Projedeki Rolü</th></tr>
                </thead>
                <tbody>
                    <tr><td><strong>River</strong></td><td>Python Stream Topluluğu</td><td>X ve/veya Y</td><td>Akış simülasyonu, standart drift dedektörleri (ADWIN, DDM)</td></tr>
                    <tr><td><strong>PUDD</strong></td><td>Lu ve ark. (2025)</td><td>Tahmin Belirsizliği</td><td>Öngörü belirsizliği tabanlı erken uyarı baseline'ı</td></tr>
                    <tr><td><strong>OWDSG</strong></td><td>Açık Kaynak (Sentetik)</td><td>X (2 Boyutlu Akış)</td><td>Sentetik akış üreteci ve görselleştirme desteği</td></tr>
                    <tr><td><strong>CapyMOA / MOA</strong></td><td>Waikato Üniversitesi</td><td>X ve Y</td><td>Java/Python akış algoritmaları kıyaslaması</td></tr>
                    <tr><td><strong>AL_delay</strong></td><td>Castellani (2022)</td><td>Aktif Öğrenme & Gecikme</td><td>Doğrulama gecikmesi simülasyon protokolü</td></tr>
                </tbody>
            </table>
            """,
            "md_notes": """
- **River:** Temel akış işleme ve ADWIN bileşeni.
- **PUDD:** Lu ve ark. (2025) - Doğrudan rakip/kıyaslama algoritması.
- **AL_delay:** Doğrulama gecikmesi modellemesi.
"""
        },
        {
            "kicker": "MATEMATİKSEL TEMELLER",
            "title": "Maksimum Ortalama Tutarsızlığı (MMD) Formülasyonu",
            "lead": "Çekirdek hilesiyle yüksek boyutlu dağılımlar arası mesafenin hesaplanması.",
            "content": """
            <div class="card">
                <div class="card-title">MMD (Maximum Mean Discrepancy) Tanımı</div>
                <p style="font-size:13.5px; color:var(--text-secondary); margin-bottom:12px;">
                    Yeniden Üreten Çekirdek Hilbert Uzayında (RKHS, $\mathcal{H}$) iki olasılık dağılımı $P$ ve $Q$ arasındaki mesafe:
                </p>
                <pre>MMD²(F, P, Q) = E_{x,x'}[k(x, x')] - 2 E_{x,y}[k(x, y)] + E_{y,y'}[k(y, y')]</pre>
                <ul class="styled-list" style="margin-top:12px;">
                    <li><strong>Parametresiz Test:</strong> Verinin Gaussian veya belirli bir parametrik dağılıma uyma zorunluluğu yoktur.</li>
                    <li><strong>Çekirdek Fonksiyonu:</strong> RBF (Radial Basis Function) çekirdeği $k(x, x') = \exp(-\gamma ||x - x'||^2)$ kullanılarak çok ölçekli temsil elde edilir.</li>
                </ul>
            </div>
            """,
            "md_notes": """
- MMD iki örneklemli parametresiz homojenlik testidir.
- RBF çekirdeği ile özellik uzayında ortalama vektörlerin mesafesi ölçülür.
"""
        },
        {
            "kicker": "HAFTALIK DEĞERLENDİRME",
            "title": "Hafta 04 Çıktıları ve 1. Ara Teslim (Hafta 05) Planı",
            "lead": "Teorik aşamanın tamamlanması ve resmi 1. Ara Teslim raporu hazırlığı.",
            "content": """
            <div class="grid-2">
                <div class="card success">
                    <div class="card-title">Hafta 04 Tamamlananlar</div>
                    <ul class="styled-list">
                        <li>`ap_öneri_2.pdf` güncellendi ve teslim edildi.</li>
                        <li>`4.hafta sunum.pdf` başarıyla sunuldu.</li>
                        <li>Açık kaynak depoların teknik yetenekleri tablosu çıkarıldı.</li>
                    </ul>
                </div>
                <div class="card accent">
                    <div class="card-title">Hafta 05 (1. Ara Teslim) Hedefleri</div>
                    <ul class="styled-list">
                        <li><strong>1. Ara Teslim Raporu:</strong> Problem Tanımı ve Literatür Özeti dokümanının teslimi.</li>
                        <li><strong>NotebookLM Entegrasyonu:</strong> Tüm referansların Google NotebookLM'e yüklenmesi.</li>
                        <li><strong>Baseline Deney Planı:</strong> Yerel ortamda depoların kurulması ve taban çizgisi koşuları.</li>
                    </ul>
                </div>
            </div>
            """,
            "md_notes": """
- 1. Ara Teslim raporu hazırlanacak.
- NotebookLM kaynakları kurulacak.
- Baseline benchmark planı yürütülecek.
"""
        }
    ]
}

# ==========================================
# HAFTA 05
# ==========================================
week05_info = {
    "week_tag": "HAFTA 05",
    "deck_title": "1. Ara Teslim Başarısı (88.3 Pekiyi) ve Baseline Planı",
    "slides": [
        {
            "kicker": "BLM403 ARAŞTIRMA PROBLEMLERİ • HAFTA 05",
            "title": "1. Ara Teslim Başarısı ve Taban Çizgisi (Baseline) Çalışma Planı",
            "lead": "Problem Tanımı ve Literatür Özeti raporunun 88.3 ile kabulü ve deneysel aşamanın başlangıcı.",
            "content": """
            <div class="grid-3">
                <div class="card success">
                    <div class="card-title">1. Ara Teslim Notu</div>
                    <div class="stat-value">88.3</div>
                    <div class="stat-desc">Pekiyi Derecesiyle Onaylandı</div>
                </div>
                <div class="card accent">
                    <div class="card-title">5. Hafta Kuralı</div>
                    <div class="stat-value">Baseline</div>
                    <div class="stat-desc">Özgün Modelden Önce Literatür Temeli</div>
                </div>
                <div class="card warning">
                    <div class="card-title">Donanım Ortamı</div>
                    <div class="stat-value">RTX / CUDA</div>
                    <div class="stat-desc">Dell G15 PyTorch GPU Hazırlığı</div>
                </div>
            </div>
            <div class="card" style="margin-top:16px;">
                <div class="card-title">5. Haftanın Altın Kuralı (Danışman Direktifi)</div>
                <p style="font-size:14px; color:#f1f5f9; line-height:1.6;">
                    "Şimdilik yeni bir model veya özgün mimari beklenmemektedir! Bu haftanın temel hedefi; literatürdeki doğrulanmış açık kaynak repoları ve veri setlerini yerel makineye indirmek, eksiksiz çalıştırmak ve sağlam bir <strong>taban çizgisi (baseline benchmark)</strong> oluşturmaktır."
                </p>
            </div>
            """,
            "md_notes": """
- **1. Ara Teslim:** Problem Tanımı ve Literatür Özeti 88.3 puan ile kabul edildi.
- **Danışman İlkesi:** Yeni model denemeden önce literatürdeki hazır açık kaynak modelleri çalıştırıp taban çizgisi oluşturmak.
"""
        },
        {
            "kicker": "VERİ ENVANTERİ",
            "title": "Veri Setleri Envanteri ve Önceliklendirme",
            "lead": "Deneylerde kullanılacak akış veri setlerinin teknik profilleri.",
            "content": """
            <table class="table-custom">
                <thead>
                    <tr><th>Veri Seti</th><th>Tür</th><th>Örnek Sayısı</th><th>Gecikme Uygunluğu</th><th>Durum</th></tr>
                </thead>
                <tbody>
                    <tr><td><strong>CIFAR-10-CD</strong></td><td>Görsel Akış (32x32x3)</td><td>50.000 (100 Chunk)</td><td>Yüksek (Markovian drift)</td><td><span class="badge badge-green">Birincil Veri Seti</span></td></tr>
                    <tr><td><strong>ELEC2</strong></td><td>Zaman Serisi (Tabüler)</td><td>45.312</td><td>Doğal fiyat gecikmesi</td><td><span class="badge badge-cyan">İkincil Veri Seti</span></td></tr>
                    <tr><td><strong>SEA Concepts</strong></td><td>Sentetik Akış Üreteci</td><td>Ayarlanabilir</td><td>Kontrollü ani kayma</td><td><span class="badge badge-amber">Doğrulama</span></td></tr>
                    <tr><td><strong>Hyperplane</strong></td><td>Sentetik Akış Üreteci</td><td>Ayarlanabilir</td><td>Dönel sürekli kayma</td><td><span class="badge badge-amber">Doğrulama</span></td></tr>
                    <tr><td><strong>Covertype</strong></td><td>Gerçek Dünya Tabüler</td><td>581.012</td><td>Kısmi gecikme</td><td><span class="badge badge-cyan">Büyük Veri Testi</span></td></tr>
                </tbody>
            </table>
            """,
            "md_notes": """
- **Birincil:** CIFAR-10-CD (Görsel akışlar için PUDD kurgusu).
- **İkincil:** ELEC2 (Elektrik piyasası zaman serisi).
- **Sentetik:** SEA ve Hyperplane üreteçleri.
"""
        },
        {
            "kicker": "ÇALIŞMA ORTAMI",
            "title": "NotebookLM Ortak Çalışma Alanı ve Gemini Protokolü",
            "lead": "Danışman ile akademik işbirliği ve kaynakların yapay zeka ile sentezlenmesi.",
            "content": """
            <div class="grid-2">
                <div class="card accent">
                    <div class="card-title">NotebookLM Çift Yönlü Entegrasyon</div>
                    <ul class="styled-list">
                        <li>Öğrencinin Gmail hesabı ile danışman arasında ortak çalışma alanı yetkilendirildi.</li>
                        <li>12 adet referans makale (PDF ve Markdown özetleri) sisteme yüklendi.</li>
                        <li>"Veri Tablosu Oluştur" özelliğiyle literatür özet tabloları çıkarıldı.</li>
                    </ul>
                </div>
                <div class="card">
                    <div class="card-title">Gemini Deep Research Protokolü</div>
                    <ul class="styled-list">
                        <li><code>Gemini_Deep_Research_Rehberi_ve_Proje_Promptlari.md</code> kılavuzu hazırlandı.</li>
                        <li>Akademik prompt kalıpları ve literatür tarama filtreleri dokümante edildi.</li>
                    </ul>
                </div>
            </div>
            """,
            "md_notes": """
- NotebookLM üzerinde danışman ile ortak çalışma alanı açıldı.
- 12 makale yüklendi.
- Gemini Deep Research kılavuzu hazırlandı.
"""
        },
        {
            "kicker": "HAFTALIK DEĞERLENDİRME",
            "title": "Hafta 05 Sonuçları ve Hafta 06 Hedefleri",
            "lead": "Taban çizgisi koşularından akademik konferans bildirisi yol haritasına.",
            "content": """
            <div class="card success">
                <div class="card-title">Hafta 05 Çıktıları</div>
                <ul class="styled-list">
                    <li>1. Ara Teslim 88.3 (Pekiyi) notu alındı.</li>
                    <li>Hafta 05 Çalışma ve Deney Planı detaylandırıldı.</li>
                    <li>Dell G15 ortamında PyTorch CUDA ortamı kuruldu.</li>
                </ul>
            </div>
            <div class="card accent" style="margin-top:16px;">
                <div class="card-title">Hafta 06 İçin Kritik Görevler</div>
                <ul class="styled-list">
                    <li>PUDD baseline (sine + GNB) kodlarının çalıştırılması ve loglanması.</li>
                    <li>River testlerinin koşulması.</li>
                    <li>IEEE SİU 2027 Konferans Bildirisi yol haritasının çıkarılması.</li>
                </ul>
            </div>
            """,
            "md_notes": """
- 88.3 Pekiyi başarısı tescillendi.
- Hafta 6'da PUDD ve River baseline koşuları ve SİU 2027 bildirisi hedeflendi.
"""
        }
    ]
}

# ==========================================
# HAFTA 06 (Markdown Notes only since HTML exists)
# ==========================================
def write_w06_md():
    md_content = """# BLM403 6. Hafta Akademik İlerleme Sunumu — Sunum Notları
**Öğrenci:** Çağatay ALTINTOPAÇ (230201072)  
**Danışman:** Doç. Dr. Alpaslan Burak İNNER  
**Dönem:** 2026–2027 Güz Yarıyılı  
**Etkileşimli HTML Sunum:** `haftalik-gorusmeler/Hafta-06/sunum/hafta06_akademik_sunum.html`

---

## Slayt 1: Yönetici Özeti
- 1. Ara Teslim'de elde edilen **88.3 (Pekiyi)** notunun ardından çalışan kodlar, resmi açık kaynak depolar (River, PUDD) ve GPU destekli derin görsel akış simülatörü hayata geçirildi.

## Slayt 2: 14 Ekim Duraksamasının Kırılması ve Alınan Aksiyonlar
- 5. Hafta raporundaki duraksama uyarısı disiplinli mühendislikle aşıldı: Modüler mimari kuruldu, birim testler yazıldı, baseline logları üretildi.

## Slayt 3: Donanım, İşletim Sistemi ve PyTorch CUDA Entegrasyonu
- Dell G15 makinesinde NVIDIA GeForce RTX GPU, PyTorch 2.6 CUDA ve 16 GB bellek üzerinde derin temsil çıkarma altyapısı doğrulandı.

## Slayt 4: Rehber Uyumlu Modüler Kod Mimarisi ve Birim Testler
- `kod/src/` altında `stream_generator.py`, `feature_extractor.py`, `drift_engine.py`, `latency_simulator.py`, `ensemble_manager.py` modülleri inşa edildi.

## Slayt 5: River Kütüphanesi ve Erken Uyarı Algoritmaları Doğrulaması
- River kütüphanesi üzerinde ADWIN, DDM, EDDM algoritmaları sentetik akışlarda başarıyla koşuldu (`river_test_log.txt`).

## Slayt 6: PUDD (Lu ve ark., 2025) Makalesi ve Kod Tabanı İncelemesi
- Lu ve ark. (2025) PUDD algoritması sine veri akışı ve Gaussian Naive Bayes üzerinde koşuldu (`pudd_baseline_log.txt`).

## Slayt 7: CIFAR-10-CD Görsel Veri Akışı ve Keşifçi Veri Analizi (EDA)
- 50.000 görsel, 100 chunk, 10 sınıf üzerinden akış dinamikleri ve sınıf ilgi geçiş matrisi görselleştirildi.

## Slayt 8: Akışa Göre Kavram Kayması ve Sınıf İlgi Geçiş Matrisi
- Chunk'lara göre değişen pozitif sınıf dağılımları ve ilgi matrisi analiz edildi.

## Slayt 9: 7. Hafta Deney Tasarımı: ResNet-18 + MMD + ADWIN
- Önceden eğitilmiş ResNet-18'den 512 boyutlu embedding çıkarımı, MMD matris mesafesi ve ADWIN erken ikaz mimarisi tasarlandı.

## Slayt 10: IEEE SİU 2027 Konferans Bildirisi Yol Haritası
- Bildiri başlığı, 4 sayfa çift sütun IEEE şablonu ve takvimi oluşturuldu (`raporlar/siu2027/`).

## Slayt 11: TÜBİTAK 2209-A Lisans Araştırma Projesi Başvurusu
- 12 ay, 12.000 TL bütçe ve 18 Kasım son başvuru tarihli TÜBİTAK 2209-A hazırlığı başlatıldı.

## Slayt 12: Gelecek Hafta (H7-H8) Kritik Eylem Planı
- 7. Hafta ResNet-18 + MMD uca uca koşusu, 8. Hafta Vize Teslimi.
"""
    p = os.path.join(BASE_DIR, "haftalik-gorusmeler", "Hafta-06", "sunum", "hafta06_sunum.md")
    with open(p, "w", encoding="utf-8") as f:
        f.write(md_content)
    print(f"Saved: {p}")

build_and_save("Hafta-03", "hafta03_sunum", week03_info)
build_and_save("Hafta-04", "hafta04_sunum", week04_info)
build_and_save("Hafta-05", "hafta05_sunum", week05_info)
write_w06_md()
