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
# HAFTA 07
# ==========================================
week07_info = {
    "week_tag": "HAFTA 07",
    "deck_title": "Kritik Metodolojik Keşif, Çift Senaryo ve Derin Temsil Deneyleri",
    "slides": [
        {
            "kicker": "BLM403 ARAŞTIRMA PROBLEMLERİ • HAFTA 07",
            "title": "Kritik Metodolojik Keşif: P(X) Değişmezliği ve İki Senaryolu Deney Tasarımı",
            "lead": "Orijinal CIFAR-10-CD veri setindeki kuramsal açmazın çözümü, ResNet-18 + MMD mimarisi ve 12/12 erken tespit başarısı.",
            "content": """
            <div class="grid-3">
                <div class="card danger">
                    <div class="card-title">Metodolojik Keşif</div>
                    <div class="stat-value">P(X) Sabit</div>
                    <div class="stat-desc">Orijinal CIFAR-10-CD'de Etiketsiz Tespit İmkânsız</div>
                </div>
                <div class="card accent">
                    <div class="card-title">Çözüm Tasarımı</div>
                    <div class="stat-value">Çift Senaryo</div>
                    <div class="stat-desc">prior (P(X) kayar) & concept (kontrol)</div>
                </div>
                <div class="card success">
                    <div class="card-title">Tespit Başarısı</div>
                    <div class="stat-value">12 / 12</div>
                    <div class="stat-desc">prior Senaryosunda %100 Erken Uyarı</div>
                </div>
            </div>
            <div class="card" style="margin-top:16px;">
                <div class="card-title">Haftalık Yönetici Özeti</div>
                <p style="font-size:13.5px; color:var(--text-secondary); line-height:1.6;">
                    Bu hafta projenin en kritik bilimsel keşfi yapılmıştır: PUDD'nin orijinal CIFAR-10-CD akışında her parçada her sınıftan 50 örnek bulunduğu için $P(X)$ sabittir; dolayısıyla MMD ve tüm gözetimsiz yöntemler matematiksel olarak kör kalmaktadır (Hu ve ark., 2020 No Free Lunch). Çözüm olarak <strong>iki senaryolu deney mimarisi</strong> geliştirilmiş; <code>prior</code> senaryosunda ResNet-18 + MMD + ADWIN ile 12 kaymanın 12'si de etiketler beklenmeden başarıyla tespit edilmiştir.
                </p>
            </div>
            """,
            "md_notes": """
- **Kritik Keşif:** Orijinal CIFAR-10-CD'de $P(X)$ değişmiyor, sadece etiket ataması $P(Y|X)$ değişiyor. Bu nedenle etiketsiz hiçbir yöntem bu kaymayı göremez.
- **Çözüm:** İki senaryolu deney kurgulandı: `prior` (ilgi sınıflarının akıştaki oranı değişir, $P(X)$ kayar) ve `concept` (saf $P(Y|X)$ kayması, negatif kontrol).
- **Sonuç:** `prior` senaryosunda 12/12 tespit elde edildi.
"""
        },
        {
            "kicker": "BİLİMSEL METODOLOJİ",
            "title": "İki Senaryolu Deney Tasarımının Ayrıntıları",
            "lead": "Makaledeki rolü ve akademik savunma stratejisi.",
            "content": """
            <table class="table-custom">
                <thead>
                    <tr><th>Senaryo</th><th>Ne Değişir?</th><th>Etiketsiz Tespit</th><th>Akademik ve Makaledeki Rolü</th></tr>
                </thead>
                <tbody>
                    <tr>
                        <td><strong>prior (Yeni - Önerilen)</strong></td>
                        <td>İlgi duyulan sınıflar akışta daha sık görülür ($positive\_share=0.6$). İlgi değişince <strong>$P(X)$ de değişir</strong>.</td>
                        <td><span class="badge badge-green">Mümkün (12/12)</span></td>
                        <td>Önerilen yöntemin ana değerlendirmesi, lead-time erken uyarı kazancı.</td>
                    </tr>
                    <tr>
                        <td><strong>concept (Orijinal PUDD)</strong></td>
                        <td>Girdi dağılımı $P(X)$ kesinlikle sabittir, yalnızca arka plandaki $P(Y|X)$ etiket kuralı değişir.</td>
                        <td><span class="badge badge-red">İmkânsız (0/12)</span></td>
                        <td><strong>Negatif Kontrol:</strong> Etiketsiz yöntemlerin teorik sınırını ispatlar; gecikmeli etiket adaptasyonunun neden şart olduğunu gösterir.</td>
                    </tr>
                </tbody>
            </table>
            """,
            "md_notes": """
- `prior` senaryosu: Modelimizin başarısını ve lead-time avantajını gösterir.
- `concept` senaryosu: Hu et al. No Free Lunch teoremini doğrulayan negatif kontroldür.
"""
        },
        {
            "kicker": "MÜHENDİSLİK STANDARTLARI",
            "title": "Kod Mimarisi, Birim Testler ve Dış Depo Doğrulamaları",
            "lead": "Yazılım mühendisliği disiplini ve harici açık kaynak repoların testleri.",
            "content": """
            <div class="grid-2">
                <div class="card success">
                    <div class="card-title">Birim Testler: 15 / 15 Başarılı</div>
                    <ul class="styled-list">
                        <li><code>tests/test_drift_engine.py</code>: ResNet-18 tensör boyutları, MMD matris mesafeleri ve ADWIN alarm tetikleme testleri.</li>
                        <li>Önceki eksik 4 test 15 kapsayıcı teste çıkarıldı.</li>
                        <li>Tüm testler PyTorch CUDA ve CPU üzerinde tam uyumlu.</li>
                    </ul>
                </div>
                <div class="card">
                    <div class="card-title">Dış Repo Kıyaslamaları (3 Tohum)</div>
                    <ul class="styled-list">
                        <li><strong>OWDSG:</strong> Başka bir grubun akış üreteci, ResNet-18 gömmeleriyle (ani 1.00, yumuşak 1.00, yeni sınıf 0.40 F1).</li>
                        <li><strong>Cerqueira / ABCD:</strong> Gecikmesiz baseline testleri.</li>
                        <li><strong>BrennoMello / MOA:</strong> 7 etiketli dedektör, etiket gecikmesi L = 1–5000 (Java MOA).</li>
                        <li><strong>AL_delay:</strong> <span style="color:#ef4444">Çalıştırılamadı</span> — repodaki 34 modülün 33'ü yayımlanmamış.</li>
                    </ul>
                </div>
            </div>
            """,
            "md_notes": """
- 15/15 birim test eksiksiz geçiyor.
- 4 harici açık kaynak repo üzerinde 3 tohumlu ilk testler koşuldu.
"""
        },
        {
            "kicker": "HAFTALIK DEĞERLENDİRME",
            "title": "Hafta 07 Çıktıları ve Hafta 08 (Vize) Hazırlığı",
            "lead": "Prototip teslim paketi, vize sunumu ve TÜBİTAK 2209-A başvuru takvimi.",
            "content": """
            <div class="card accent">
                <div class="card-title">Hafta 08 (Vize / 2. Ara Teslim) Görevleri</div>
                <ul class="styled-list">
                    <li><strong>Repo ve Sonuçlar Excel Raporu:</strong> Tüm repoların ve deneylerin grafikli tablosu (`Hafta08_Repo_ve_Sonuclar.xlsx`).</li>
                    <li><strong>Otomatik Demo Videosu:</strong> Gecikmeli akışta erken uyarı kanıtı (mp4).</li>
                    <li><strong>TÜBİTAK 2209-A Başvuru Metni:</strong> 12 aylık resmi proje metninin tamamlanması.</li>
                </ul>
            </div>
            """,
            "md_notes": """
- Hafta 7 başarıyla tamamlandı.
- Hafta 8 Vize teslimi için Excel envanteri, demo videosu ve TÜBİTAK metni hedeflendi.
"""
        }
    ]
}

# ==========================================
# HAFTA 08
# ==========================================
week08_info = {
    "week_tag": "HAFTA 08 (VİZE)",
    "deck_title": "2. Ara Teslim: Çoklu Repo Benchmark, Erken Uyarı Demosu ve TÜBİTAK 2209-A",
    "slides": [
        {
            "kicker": "BLM403 ARAŞTIRMA PROBLEMLERİ • HAFTA 08",
            "title": "2. Ara Teslim (Vize): Kapsamlı Benchmark ve TÜBİTAK Başvurusu",
            "lead": "9 dış testlik (A–I) kıyaslama, erken uyarı (lead-time) bulgusu, çalışan prototip demosu ve TÜBİTAK 2209-A başvuru metni.",
            "content": """
            <div class="grid-4">
                <div class="card accent">
                    <div class="card-title">Excel Envanteri</div>
                    <div class="stat-value">17 Sayfa</div>
                    <div class="stat-desc">8 Grafik, 219 Doğrulanmış Formül</div>
                </div>
                <div class="card success">
                    <div class="card-title">Erken Uyarı (Lead Time)</div>
                    <div class="stat-value">~9–10 Parça</div>
                    <div class="stat-desc">L = 5000'de ADWIN/DDM/HDDM/RDDM'den önce (≈4600–5000 örnek)</div>
                </div>
                <div class="card warning">
                    <div class="card-title">TÜBİTAK 2209-A</div>
                    <div class="stat-value">Taslak Hazır</div>
                    <div class="stat-desc">12 Ay / en fazla 12.000 TL</div>
                </div>
                <div class="card">
                    <div class="card-title">Demo Videosu</div>
                    <div class="stat-value">2 Video</div>
                    <div class="stat-desc">prior & concept L=5000 Demosu</div>
                </div>
            </div>
            <div class="card" style="margin-top:16px;">
                <div class="card-title">Haftalık Yönetici Özeti</div>
                <p style="font-size:13.5px; color:var(--text-secondary); line-height:1.6;">
                    Vize haftası kapsamında proje tam teşekküllü bir Ar-Ge çalışmasına dönüştürülmüştür. 9 dış test (A–I) koşulmuş (D çalıştırılamadı), 17 sayfalık grafikli Excel raporu (`Hafta08_Repo_ve_Sonuclar.xlsx`) üretilmiş; etiket gecikmesi 5000 örnekken ResNet-18 + MMD permütasyon testinin ADWIN, DDM, HDDM_A ve RDDM'den 9.2–9.9 parça (≈4600–5000 örnek) önce alarm verdiği gösterilmiştir (Test C, 3 tohum). Otomatik demo videoları kaydedilmiş ve TÜBİTAK 2209-A proje metni yazılmıştır.
                </p>
            </div>
            """,
            "md_notes": """
- **Vize Teslimi:** 17 sayfalık Excel envanteri (`Hafta08_Repo_ve_Sonuclar.xlsx`).
- **Erken Uyarı Kazancı:** L = 5000'de ADWIN/DDM/HDDM_A/RDDM'den 9.2–9.9 parça (≈4600–5000 örnek) önce alarm (Test C, 3 tohum).
- **TÜBİTAK 2209-A:** Proje metni taslağı hazırlandı (12 ay, en fazla 12.000 TL).
"""
        },
        {
            "kicker": "DENEYSEL BULGULAR",
            "title": "Erken Uyarı (Lead Time) Metriği ve Başarısı",
            "lead": "Gecikmeli akışta neden erken uyarı hayat kurtarır?",
            "content": """
            <div class="grid-2">
                <div class="card accent">
                    <div class="card-title">Lead-Time (Öncüllük Süresi) Nedir?</div>
                    <p style="font-size:13px; color:var(--text-secondary); margin-bottom:12px;">
                        Gerçek kayma anı $t^*$, denetimli yöntemin etiket gecikmesiyle alarm verdiği an $t_{sup}$, bizim etiketsiz alarm anımız $t_{unsup}$ ise:
                    </p>
                    <pre>Lead-Time = t_{sup} - t_{unsup} ≈ L - gecikme_payı</pre>
                    <p style="font-size:12.5px; color:#10b981; margin-top:8px;">
                        Modelimiz etiketlerin gelmesini beklemeden akıştaki dağılım mesafesini yakaladığı için yüzlerce adım önce alarm üretir.
                    </p>
                </div>
                <div class="card success">
                    <div class="card-title">L=5000 Gecikme Simülasyon Sonuçları</div>
                    <table class="table-custom">
                        <thead>
                            <tr><th>Etiketli dedektör (L=5000)</th><th>MMD-perm. önde (parça)</th><th>≈ Örnek</th></tr>
                        </thead>
                        <tbody>
                            <tr><td>ADWIN</td><td>+9.45</td><td>≈4700</td></tr>
                            <tr><td>DDM</td><td>+9.75</td><td>≈4900</td></tr>
                            <tr><td>HDDM_A</td><td>+9.18</td><td>≈4600</td></tr>
                            <tr><td>RDDM</td><td>+9.92</td><td>≈5000</td></tr>
                            <tr><td colspan="3" style="font-size:12px;color:var(--text-secondary)">Kaynak: results/dis_testler/C_lead_time.csv (prior, 3 tohum). Etiketler anında gelirse etiketliler 0.1–0.6 parça önde.</td></tr>
                        </tbody>
                    </table>
                </div>
            </div>
            """,
            "md_notes": """
- MMD + ADWIN mekanizması, denetimli DDM'e kıyasla binlerce örnek önceden alarm verir.
- Bu süre zarfında sistem operatörü uyarılabilir veya veri tamponlamaya alınabilir.
"""
        },
        {
            "kicker": "AKADEMİK ÇIKTILAR",
            "title": "TÜBİTAK 2209-A Başvuru Metni ve IEEE SİU 2027 Taslağı",
            "lead": "Projenin akademik tescili ve hibe başvurusu.",
            "content": """
            <div class="grid-2">
                <div class="card">
                    <div class="card-title">TÜBİTAK 2209-A Başvuru Metni (Taslak)</div>
                    <ul class="styled-list">
                        <li><strong>Başlık:</strong> Etiketsiz ve Gecikmeli Doğrulamalı Görsel Veri Akışlarında Derin Temsil Tabanlı Erken Kavram Kayması Tespiti ve Hibrit Adaptasyon</li>
                        <li><strong>Bütçe:</strong> 12.000 TL (donanım/sarf). <strong>Süre:</strong> 12 Ay.</li>
                        <li><strong>Bölümler:</strong> 1. Bilimsel Nitelik, 2. Yöntem, 3. Proje Yönetimi ve Riskler, 4. Yaygın Etki.</li>
                    </ul>
                </div>
                <div class="card accent">
                    <div class="card-title">IEEE SİU 2027 Konferans Bildirisi</div>
                    <ul class="styled-list">
                        <li><strong>Hedef:</strong> 35. IEEE Sinyal İşleme ve İletişim Uygulamaları Kurultayı (SİU 2027).</li>
                        <li><strong>Son Gönderim:</strong> 1 Şubat 2027.</li>
                        <li><strong>Format:</strong> 4 sayfa çift sütun IEEEtran LaTeX şablonu (`raporlar/siu2027/`).</li>
                    </ul>
                </div>
            </div>
            """,
            "md_notes": """
- TÜBİTAK 2209-A metni tamamlandı.
- IEEE SİU 2027 bildiri şablonu kuruldu.
"""
        },
        {
            "kicker": "HAFTALIK DEĞERLENDİRME",
            "title": "Hafta 08 Çıktıları ve Hafta 09 Görevleri",
            "lead": "Vize aşamasından hibrit uyarlama döngüsü ve doğrulama gecikmesi deneylerine geçiş.",
            "content": """
            <div class="card success">
                <div class="card-title">Vize Teslim Paketi Başarıyla Hazırlandı</div>
                <ul class="styled-list">
                    <li>`Hafta08_Repo_ve_Sonuclar.xlsx` ve detaylı markdown raporu.</li>
                    <li>Otomatik video demoları ve grafik kanıtlar.</li>
                    <li>TÜBİTAK 2209-A proje metni taslağı.</li>
                </ul>
            </div>
            <div class="card accent" style="margin-top:16px;">
                <div class="card-title">Hafta 09 İçin Ana Görevler</div>
                <ul class="styled-list">
                    <li>Doğrulama gecikmesi ($L \in \{500, 1000, 5000\}$) altında adaptif topluluk (DWM + DynamicBuffer) hibrit uyarlama deneyleri.</li>
                    <li>Test E (alibi-detect) çevrimiçi MMD ve Test I'nın sunucuda (küme) temiz koşusu.</li>
                    <li>TÜBİTAK 2209-A başvurusunun sistemden onaya sunulması.</li>
                </ul>
            </div>
            """,
            "md_notes": """
- Vize hedefleri tamamlandı.
- Hafta 9'da hibrit uyarlama (DWM) ve Alibi-Detect deneyleri yapılacak.
"""
        }
    ]
}

# ==========================================
# HAFTA 09
# ==========================================
week09_info = {
    "week_tag": "HAFTA 09",
    "deck_title": "Doğrulama Gecikmesi, Hibrit Adaptasyon Analizi ve Alibi-Detect",
    "slides": [
        {
            "kicker": "BLM403 ARAŞTIRMA PROBLEMLERİ • HAFTA 09",
            "title": "Doğrulama Gecikmesi, Hibrit Adaptasyon Analizi ve Alibi-Detect Deneyleri",
            "lead": "Doğrulama gecikmesi simülasyonu, adaptif topluluk (DWM) sınırlarının tespiti, alibi-detect'in sunucu (küme) koşuları ve TÜBİTAK uzatması.",
            "content": """
            <div class="grid-4">
                <div class="card accent">
                    <div class="card-title">Hibrit Strateji</div>
                    <div class="stat-value">7 Strateji</div>
                    <div class="stat-desc">Tamponlama, DWM, Sürekli Öğrenme</div>
                </div>
                <div class="card warning">
                    <div class="card-title">Bilimsel Gerçeklik</div>
                    <div class="stat-value">Gecikme Limiti</div>
                    <div class="stat-desc">Uyarlama Etiket Gecikmesini Aşamıyor</div>
                </div>
                <div class="card success">
                    <div class="card-title">Ana Katkımız</div>
                    <div class="stat-value">Erken Uyarı</div>
                    <div class="stat-desc">Katkı: Lead-Time, Doğruluk Telafisi Değil</div>
                </div>
                <div class="card">
                    <div class="card-title">Monte Carlo</div>
                    <div class="stat-value">30 Tohum</div>
                    <div class="stat-desc">Alibi-Detect & K Duyarlılık Testi</div>
                </div>
            </div>
            <div class="card" style="margin-top:16px;">
                <div class="card-title">Haftalık Yönetici Özeti (21 Kasım Durumu)</div>
                <p style="font-size:13.5px; color:var(--text-secondary); line-height:1.6;">
                    9. Haftada projenin adaptasyon boyutu test edilmiştir: Erken alarm anında veriyi tamponlayıp etiketler $t+L$ anında gelince yeni uzman eğiten <strong>DWM topluluğu</strong> kurgulanmıştır. 7 strateji, 3 gecikme düzeyi ($L \in \{500, 1000, 5000\}$), 2 senaryo ve 10 tohumla koşan deneyler sonucunda; kayma etiket kuralını değiştirdiği için hiçbir uyarlamanın etiket gecikmesini aşamadığı kanıtlanmıştır. Böylece çalışmamızın akademik iddiası netleşmiştir: <strong>Temel katkımız doğruluk toparlanması değil, güvenli ve erken "Lead-Time" uyarısıdır!</strong>
                </p>
            </div>
            """,
            "md_notes": """
- **Hafta 9 Bulgusu:** Dinamik tamponlama + DWM hibrit uyarlaması test edildi.
- **Kritik Sonuç:** Kayma etiket kuralını değiştirdiğinde, etiketler $L$ adım gecikmeli geliyorsa uyarlama bu gecikmeyi aşamaz.
- **Akademik Çıkarım:** Çalışmamızın dürüst ve net bilimsel katkısı "erken uyarı / lead time" kazancıdır.
"""
        },
        {
            "kicker": "DENEYSEL ANALİZ",
            "title": "Hibrit Uyarlama Deney Sonuçları ve Sınırları",
            "lead": "scripts/run_week09_hibrit.py koşularının ayrıntılı değerlendirmesi.",
            "content": """
            <div class="grid-2">
                <div class="card">
                    <div class="card-title">Deney Kurgusu ve Stratejiler</div>
                    <ul class="styled-list">
                        <li><strong>S0:</strong> Sabit model (uyarlama yok).</li>
                        <li><strong>S1:</strong> Sürekli öğrenme (gecikmeli etiketlerle).</li>
                        <li><strong>S2:</strong> DDM tetikli yeniden eğitim.</li>
                        <li><strong>S3 / S4:</strong> MMD alarmında tampon (DWM'siz / DWM'li; 1. tur, uzmanlar güncellenmiyor).</li>
                        <li><strong>S5 / S6:</strong> Sürekli öğrenen DWM + MMD / DDM tetiği (2. tur).</li>
                    </ul>
                </div>
                <div class="card danger">
                    <div class="card-title">Neden Doğruluk Artmadı?</div>
                    <p style="font-size:13px; color:var(--text-secondary);">
                        Kayma anında eski etiket kuralı geçerliliğini yitirir. Etiketler $L$ adım sonra gelene kadar yeni kuralı öğrenmek imkânsızdır.
                    </p>
                    <p style="font-size:12.5px; color:#38bdf8; margin-top:8px;">
                        Toparlanmada en fazla 0.4 parça kazanç sağlansa da, etiket gecikmesi aşılamaz bir fiziksel sınırdır. Makalede bu durum dürüstçe raporlanacaktır.
                    </p>
                </div>
            </div>
            """,
            "md_notes": """
- 7 strateji kıyaslandı.
- Etiket gelene kadar yeni kural bilinemez.
- Bilimsel katkı erken ikaz olarak konumlandırıldı.
"""
        },
        {
            "kicker": "DIŞ KÜTÜPHANE DENEYLERİ",
            "title": "alibi-detect Sunucu (Küme) Koşuları ve Monte Carlo Tekrarı",
            "lead": "Farklı drift dedektör ailelerinin istatistiksel karşılaştırması.",
            "content": """
            <div class="grid-2">
                <div class="card accent">
                    <div class="card-title">Alibi-Detect Küme Deney Raporu</div>
                    <ul class="styled-list">
                        <li><code>Hafta09_Alibi_Detect_Kume_Deney_Raporu.md</code> hazırlandı.</li>
                        <li>"Küme" burada hesaplama sunucusu: Test E çevrimiçi MMD dahil (MMDDriftOnline F1 0.69, FAR 0.06, 402 s) ve Test I temiz tam koşu (12.880 koşu).</li>
                        <li>Detaylı loglar ve CSV özetleri üretildi (`E_alibi_ozet.csv`, `I_fl_ozet.csv`).</li>
                    </ul>
                </div>
                <div class="card success">
                    <div class="card-title">30 Tohumlu Monte Carlo Analizi</div>
                    <ul class="styled-list">
                        <li>Bizim iki dedektör 5 akış × 30 tohum: prior F1 0.98, yeni sınıf 0.54 (3 tohumda 0.40).</li>
                        <li>K = 5–32 ve bant genişliği ×0.25–4 ile sonuç belirgin değişmiyor; kayma yokken yanlış alarm 100 tekrarda 0.047 (α = 0.05).</li>
                    </ul>
                </div>
            </div>
            """,
            "md_notes": """
- alibi-detect sunucu (küme) koşuları: Test E çevrimiçi MMD ve Test I temiz koşu.
- 30 tohumlu Monte Carlo, K ve bant genişliği tekrarları; FPR 0.047.
"""
        },
        {
            "kicker": "GÜNCEL YOL HARİTASI",
            "title": "TÜBİTAK 2209-A ve IEEE SİU 2027 Güncel Takvimi",
            "lead": "Hafta 9 sonu itibarıyla projenin resmi durum takvimi.",
            "content": """
            <table class="table-custom">
                <thead>
                    <tr><th>Tarih</th><th>Olay / Milat</th><th>Durum / Aksiyon</th></tr>
                </thead>
                <tbody>
                    <tr><td>18 Kasım 2026, 17:30</td><td>TÜBİTAK 2209-A Son Başvuru (Uzatılan Tarih)</td><td><span class="badge badge-green">Proje Metni Tamamlandı</span></td></tr>
                    <tr><td>23–30 Kasım 2026</td><td>Kuruluş Yetkilisi E-İmzası Takibi</td><td><span class="badge badge-cyan">Öğrenci Takip Edecek</span></td></tr>
                    <tr><td><strong>1 Şubat 2027</strong></td><td><strong>IEEE SİU 2027 Bildiri Son Gönderim</strong></td><td><span class="badge badge-amber">Makale Yazımı Devam Ediyor</span></td></tr>
                    <tr><td>Aralık 2026 – Ocak 2027</td><td>Hafta 10–15: Bitirme Tezi Hazırlığı</td><td><span class="badge badge-cyan">Deneyler & Raporlama</span></td></tr>
                </tbody>
            </table>
            """,
            "md_notes": """
- TÜBİTAK 2209-A süreci tamamlandı/takipte.
- 1 Şubat 2027 SİU konferans bildirisi yazımı ana hedef.
"""
        }
    ]
}

build_and_save("Hafta-07", "hafta07_sunum", week07_info)
build_and_save("Hafta-08", "hafta08_vize_sunumu", week08_info)
build_and_save("Hafta-09", "hafta09_sunum", week09_info)
print("Week 7, 8, 9 presentations generated successfully.")
