# -*- coding: utf-8 -*-
"""
Hafta 12 sunumu — Hafta 1–11 ile aynı şablon.
Çıktı: haftalik-gorusmeler/Hafta-12/sunum/hafta12_sunum.html + .md (görseller: sunum/img/)
Sayılar: results/hoca_sunucu (S1–S6), results/week11 (leadtime_ozet, elec2_esik, pudd_gecikmeli, t9_ozet).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_all import BASE_DIR  # noqa: E402
from generate_w10_w11 import IMG, U, Y, kaydet, kart, liste, ozet_kart, stat, tablo  # noqa: E402

hafta12 = {
    "week_tag": "HAFTA 12",
    "deck_title": "Sunucu Testleri Sonuçları Doğruladı; İzleme Paneli Hazır",
    "slides": [
        {
            "kicker": "BLM403 ARAŞTIRMA PROBLEMLERİ • HAFTA 12",
            "title": "Kanıt Güçlendi, Prototip Panele Dönüştü",
            "lead": "Danışmanın sunucusunda S1–S6 (30 tohum / 100 tekrar), yerelde T3–T7–T9, Streamlit paneli ve Docker.",
            "content": '<div class="grid-4">'
                       + stat("success", "S1 Lead time", "4–10 parça", "L = 5000'de 7 etiketli dedektörden önce (30 tohum)")
                       + stat("accent", "S2 Rakipler", "0.704", "13 rakip içinde 2.; alibi MMD 0.717")
                       + stat("warning", "S3 Ablasyon", "%97.5 → %59", "Ham piksele geçince tespit düşüyor")
                       + stat("success", "Panel", "Streamlit", "Canlı izleme + kıyaslama + Docker")
                       + "</div>"
                       + ozet_kart("Hafta 11'de istenen testler danışmanın sunucusunda 30 tohum ve 100 tekrarla koşuldu; "
                                   "bütün sonuçlar bağımsız bir betikle yeniden hesaplandı ve doğrulandı. Hiçbir ana iddia "
                                   "zayıflamadı; birkaç sayı küçük ölçüde değişti (PUDD F1 0.68 → 0.63, sınıf çıkarma "
                                   "0.42 → 0.39). Öneride değişiklik gerekmiyor. Matplotlib demosu, tarayıcıda çalışan "
                                   "ayarlanabilir bir izleme paneline ve Docker paketine dönüştürüldü."),
            "md_notes": "- S1–S6 doğrulandı; öneri değişmedi, kanıt güçlendi.\n- Panel + Docker + kılavuz hazır.",
        },
        {
            "kicker": "S1 · ETİKET GECİKMESİ ALTINDA ÖNE GEÇME (30 TOHUM)",
            "title": "Etiket Geciktikçe Etiketsiz Uyarının Avantajı Büyüyor",
            "lead": "MOA'da 7 etiketli dedektör; + değer = etiketsiz permütasyon testi kaç parça önce alarm verdi. Hata çubukları: kayma olayı başına %95 GA.",
            "content": '<div class="grid-2">'
                       + '<img src="img/sekil_leadtime.png" alt="Öne geçme - etiket gecikmesi grafiği" ' + IMG + '>'
                       + tablo(["Dedektör", "L = 1", "L = 1000", "L = 5000"], [
                           ["ADWIN", "−0.14", "+1.87", "<strong>+9.51</strong>"],
                           ["DDM", "+1.00", "+2.76", "<strong>+9.86</strong>"],
                           ["EDDM", "+3.86", "+5.77", "<strong>+10.00</strong>"],
                           ["HDDM_A", "+0.22", "+2.22", "<strong>+8.82</strong>"],
                           ["HDDM_W", "+0.52", "+2.00", "<strong>+7.13</strong>"],
                           ["RDDM", "−0.07", "+1.91", "<strong>+7.97</strong>"],
                           ["STEPD", "+0.57", "+1.75", "<strong>+4.23</strong>"]])
                       + "</div>",
            "md_notes": "- L=1'de ADWIN/RDDM/HDDM_A ile eş zamanlı; L=5000'de 4.2–10.0 parça önce.\n- 3 tohumdaki 3.3–11.7 aralığı daraldı. Şekil 2 bildiride.",
        },
        {
            "kicker": "S2–S6 · SUNUCU SONUÇLARI",
            "title": "Dış Geçerlilik 30 Tohum / 100 Tekrarla",
            "lead": "Sonuçlar kod/scripts/dogrula_hoca_sonuclari.py ile ham dosyalardan yeniden hesaplandı.",
            "content": tablo(["Test", "Ölçek", "Sonuç", "Önceki"], [
                ["S2 · 13 etiketsiz rakip", "30 tohum × 5 akış", "5 akış ort. F1: alibi MMD 0.717, <strong>bizim 0.704</strong>, LSDD 0.668, KS 0.660", "bizim 30, alibi 3 tohum"],
                ["S3 · Ham piksel ablasyonu", "30 tohum", "prior tespit <strong>%97.5 → %59</strong>; gecikme 0.19 → 3.76 parça", "12/12 → 8/12"],
                ["S4 · Failing Loudly", "100 tekrar", "n = 1000: gürültü 0.81, dönüşüm 0.81, sınıf çıkarma 0.39, CIFAR-10.1 1.00; ham piksel 0.16–0.33", "0.83 / 0.42 (20 tekrar)"],
                ["S5 · PUDD orijinal", "100 bölüm", "PUDD (anında etiket) F1 <strong>0.63</strong>; bizim 0 alarm (P(X) sabit)", "F1 0.68 (5 bölüm)"],
                ["S6 · Çevrimiçi MMD", "10 tohum × 5 akış", "MMDDriftOnline F1 0.55, FAR 0.03–0.10; aynı tohumlarda bizim 0.68", "yalnız prior"]]),
            "md_notes": "- Hiçbir iddia zayıflamadı; PUDD ve sınıf çıkarma biraz düştü.\n- S6 prior tohum 0 zaman sınırına takıldı (not edildi).",
        },
        {
            "kicker": "T3 · T7 · T9 (YEREL TESTLER)",
            "title": "Tablo Verisi, Gecikmeli PUDD ve Platform Farkı",
            "lead": "Hafta 11 test planının kalan üç maddesi.",
            "content": '<div class="grid-3">'
                       + kart("danger", "T3 · ELEC2 eşiği", liste([
                           "Referanstan (ilk 10.000 örnek) kalibre medyan + k·MAD eşiği",
                           "Alarm sayısı <strong>88 → 2</strong>",
                           "W = 2000'de olay en büyük değişim, ama farkla değil (0.064 / 0.062)",
                           "İlk alarm olaydan 5.15 parça sonra → <strong>sınır olarak kalıyor</strong>"]))
                       + kart("accent", "T7 · PUDD etiket gecikmeli", liste([
                           "Etiket D parça gecikince PUDD'nin tepkisi tam D parça kayıyor (0 / 1 / 10)",
                           "Canlı doğruluk 0.78 / 0.77 / 0.72",
                           "L = 500'de recall artışı ölçüm artefaktı (kaydırılmış alarmlarla gösterildi)",
                           "PUDD kendisi deterministik değil (torch tohumu yok)"]))
                       + kart("warning", "T9 · Platform farkı", liste([
                           "Yerelde 150/150 tekrar; tek iş parçacığında da 150/150",
                           "Göreli gürültü 1e-5 / 1e-4 / 1e-3 → bölge-ADWIN 0 / 6 / 39 koşu değişiyor",
                           "Permütasyon testi 1e-3'te bile 150/150",
                           "Sunucu farkı (19/150) girdi farkı 1e-4–1e-3 ile uyumlu; <code>requirements-lock.txt</code> eklendi"]))
                       + "</div>",
            "md_notes": "- T3: tablo verisi sınırı kesinleşti.\n- T7: gecikme PUDD'yi tam D parça geciktiriyor.\n- T9: sunucunun pip freeze çıktısı isteniyor.",
        },
        {
            "kicker": "D · İZLEME PANELİ VE DOCKER",
            "title": "Tarayıcıda Çalışan Canlı İzleme Paneli",
            "lead": "kod/panel (Streamlit 1.68): senaryo, etiket gecikmesi, tohum ve hız ayarlanabiliyor; yalnızca localhost.",
            "content": '<div class="grid-2">'
                       + '<img src="img/panel_canli.png" alt="Panelde parça 24: iki etiketsiz alarm, DDM 5000 etiket bekliyor" ' + IMG + '>'
                       + kart("success", "Ne gösteriyor?", liste([
                           "<strong>Canlı izleme:</strong> görseller, MMD², alarm çizelgesi, bölge oranları, gecikmeli DDM doğruluğu, kayma başına özet",
                           "<strong>Kıyaslama:</strong> S1 grafiği, S2–S6 ve T7 tabloları (sonuç dosyalarından)",
                           "prior, L = 5000: bizim +1.0 / +1.5 parça, DDM +11.6 parça",
                           "concept: etiketsiz dedektörler kör (sınır açıkça gösteriliyor)",
                           "99 parça ~8 sn; ~0.9 GB bellek; 2 birim test (toplam 17/17)",
                           "Docker: <code>docker compose up --build</code> " + U + " imaj derlemesi bekliyor",
                           "Adım adım kılavuz + 5 dakikalık gösterim akışı: <code>03_Fizibilite_ve_Prototip/izleme_paneli</code>"]))
                       + "</div>",
            "md_notes": "- Panel: canlı izleme, kıyaslama, nasıl çalışır.\n- Kılavuz MD + PDF; başlatıcı .bat.",
        },
        {
            "kicker": "E · BELGELER",
            "title": "Belgeler 30 Tohumlu Sayılara Bağlandı",
            "lead": "Eski (3 tohumluk) sayılar güncellendi; geçmiş haftaların sunumları kayıt olarak korunuyor.",
            "content": tablo(["Belge", "Durum"], [
                ["SİU 2027 bildirisi (özet, kurulum, ablasyon, lead time + Şekil 2, Tablo 2, PUDD, sınırlar)", Y + " Overleaf derlemesi öğrencide"],
                ["Hafta 1–10 genel rapor + genel sunum, Hafta 11 anlatım notu", Y + " 30 tohum / 100 tekrar değerleri"],
                ["AP öneri formu v3.3 (MD, PDF, DOCX)", Y + " Öneri değişikliği yok; kanıt güçlendi"],
                ["TÜBİTAK düzeltme notu (sonuç raporu için 7 madde)", Y + " Nihai metin değiştirilmedi"],
                ["Deney envanteri (44 deney) + Neredeyiz sayfası (16 iddia)", Y],
                ["Hafta 12 görev belgesi (A–F)", Y + " A–E tamam"]]),
            "md_notes": "- TÜBİTAK: 12/12 (%100) → %96.7; 1800–4750 örnek → 4.2–10.0 parça.",
        },
        {
            "kicker": "SONRAKİ ADIMLAR",
            "title": "Hafta 13'e Doğru",
            "lead": "SİU son gönderim 1 Şubat 2027 (iç hedef 27–28 Ocak).",
            "content": '<div class="grid-2">'
                       + kart("accent", "Yapılacaklar", liste([
                           "Bildiri: Overleaf derlemesi, 4 sayfa kontrolü, anonim depo bağlantısı",
                           "Docker imajının derlenmesi; panelin demo videosu",
                           "Hafta 13: SİU v1.0 ve AP dönem raporu taslağı",
                           "İsteğe bağlı: OWDSG akışlarında lead time (T8)"]))
                       + kart("warning", "Hocaya sorular", liste([
                           "Sunucu ortamının <code>pip freeze</code> çıktısı (T9 kök neden)",
                           "Bildiri 4 sayfayı aşarsa S6 cümlesi mi, ilgili çalışmalar mı kısalsın?",
                           "ELEC2 sonucu bildiride kalsın mı, yalnız dönem raporunda mı?",
                           "Panel demosu dönem sunumunda canlı mı, video mu?"]))
                       + "</div>",
            "md_notes": "- Sorular: pip freeze, sayfa sınırı, ELEC2'nin yeri, demo biçimi.",
        },
    ],
}

if __name__ == "__main__":
    kaydet(os.path.join(BASE_DIR, "haftalik-gorusmeler", "Hafta-12", "sunum"), "hafta12_sunum", hafta12)
