# -*- coding: utf-8 -*-
"""
Hafta 11 sunumu — Hafta 1–10 ile aynı şablon.
Çıktı: haftalik-gorusmeler/Hafta-11/sunum/hafta11_sunum.html + .md
Sayılar: results/week11/t4_ozet.csv, Hafta11_GitHub_Repo_Durum_Analizi.xlsx, Hafta11_Tum_Raporlar_Bilgi_Tablosu.xlsx.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_all import BASE_DIR  # noqa: E402
from generate_w10_w11 import B, H, U, Y, kaydet, kart, liste, ozet_kart, stat, tablo  # noqa: E402

hafta11 = {
    "week_tag": "HAFTA 11",
    "deck_title": "On Haftanın Bilançosu, Belge Denetimi ve Yeni Sınıf Testi",
    "slides": [
        {
            "kicker": "BLM403 ARAŞTIRMA PROBLEMLERİ • HAFTA 11",
            "title": "On Haftanın Bilançosu ve Testlere Devam",
            "lead": "Genel rapor ve sunum, depo durum analizi, bütün belgelerin denetimi ve ilk Hafta 11 testi (T4).",
            "content": '<div class="grid-4">'
                       + stat("accent", "Genel Rapor", "Hafta 1–10", "MD + PDF (5 sayfa) + 12 slaytlık sunum")
                       + stat("success", "Depo Analizi", "15 Depo", "6 sorunsuz · 8 uyarlamayla · 1 çalışmadı")
                       + stat("warning", "Belge Denetimi", "101 Belge", "9 sunum ifadesi düzeltildi; 7 dosyada hata kaldı")
                       + stat("danger", "T4 (30 tohum)", "RET", "K=5 ve γ×4 yeni sınıfı güvenilir iyileştirmiyor")
                       + "</div>"
                       + ozet_kart("Bu hafta önce on haftanın tamamı tek raporda toplandı ve bütün belgeler sonuç dosyalarıyla "
                                   "karşılaştırıldı. Hafta 7–9 sunumlarındaki veriye uymayan 9 ifade düzeltildi; otomatik tarama "
                                   "TÜBİTAK nihai metni dahil 7 dosyada hâlâ düzeltilmemiş sayı buldu. Ardından testlere devam edildi: "
                                   "küçük oranlı yeni sınıf zayıflığı için iki ayar 30 tohumla sınandı ve önceden yazılan karar "
                                   "kuralına göre ikisi de reddedildi. Bu, zayıflığın ayarla değil yöntemin doğasıyla ilgili "
                                   "olduğunu gösteriyor."),
            "md_notes": "- Genel rapor/sunum, depo analizi, belge denetimi, T4.\n- T4: iki ayar da ret; varsayılan değişmedi.",
        },
        {
            "kicker": "T4 · YENİ SINIF (30 TOHUM, EŞLEŞTİRİLMİŞ)",
            "title": "Yeni Sınıf Zayıflığı Ayarla Çözülmüyor",
            "lead": "Karar kuralı önceden yazıldı: yeni sınıf F1 ≥ +0.05, diğer akışlar ≥ −0.02, yanlış alarm artmamalı.",
            "content": '<div class="grid-2">'
                       + kart("danger", "Bölge-ADWIN K=5 (K=10'a karşı)", tablo(
                           ["Akış", "F1 eski → yeni", "Fark [%95 GA]"],
                           [["Yeni sınıf", "0.54 → 0.61", "+0.07 [−0.05, +0.20]"],
                            ["prior", "0.98 → 0.92", "<strong>−0.06</strong> [−0.11, −0.02]"],
                            ["Yumuşak", "0.12 → 0.02", "<strong>−0.10</strong> [−0.19, −0.01]"],
                            ["Ani", "1.00 → 1.00", "0"]]))
                       + kart("danger", "Permütasyon γ×4 (γ×1'e karşı)", tablo(
                           ["Akış", "F1 eski → yeni", "Fark [%95 GA]"],
                           [["Yeni sınıf", "0.54 → 0.59", "+0.05 [−0.04, +0.13]"],
                            ["Yumuşak", "1.00 → 0.98", "<strong>−0.02</strong> [−0.03, −0.01]"],
                            ["prior", "0.98 → 0.97", "−0.01"],
                            ["Ani", "0.99 → 0.99", "−0.005"]]))
                       + "</div>"
                       + ozet_kart("İki ayarda da yeni sınıftaki artışın güven aralığı sıfırı içeriyor; K=5 prior ve yumuşak "
                                   "kaymayı, γ×4 yumuşak kaymayı anlamlı biçimde bozuyor. 10 tohumda görülen iyileşme 30 tohumda "
                                   "belirsizleşti. Sonuç: varsayılan ayar (K=10, γ×1) korunuyor; yeni sınıf (%10 pay) yöntemin "
                                   "gerçek bir sınırı olarak raporlanıyor. γ×4 reddedildiği için T5 gereksiz."),
            "md_notes": "- K=5: yeni sınıf +0.07 (belirsiz), prior −0.06, yumuşak −0.10.\n- γ×4: yeni sınıf +0.05 (belirsiz), yumuşak −0.02.\n- İkisi de RET.",
        },
        {
            "kicker": "GENEL RAPOR VE SUNUM",
            "title": "Hafta 1–10 Tek Belgede",
            "lead": "Hafta-11/dokumanlar: Hafta01_10_Genel_Rapor (MD + PDF) ve Hafta01_10_Genel_Sunum (12 slayt).",
            "content": '<div class="grid-2">'
                       + kart("accent", "Raporun bölümleri", liste([
                           "Yönetici özeti, problem ve hipotez, haftalık ilerleme",
                           "Yöntem ve P(X) bulgusu",
                           "Ana sonuçlar: 30 tohum, lead time, dış geçerlilik (A–I), hibrit, PUDD, ELEC2",
                           "Depo durumu, akademik çıktılar",
                           "Sunumların gözden geçirilmesi (düzeltme tablosu)",
                           "Sınırlar ve sonraki adımlar, dosya haritası"]))
                       + kart("success", "Ana mesaj", liste([
                           "Katkı: etiketler gelmeden önce güvenilir erken uyarı.",
                           "Çalıştığı yer: P(X) değişince (prior F1 0.98).",
                           "Sustuğu yer: yalnız P(Y|X) değişince (doğru davranış).",
                           "Yetmediği yer: uyarlama, gerçek tablo verisi, küçük oranlı yeni sınıf."]))
                       + "</div>",
            "md_notes": "- Genel rapor 11 bölüm; genel sunum 12 slayt.",
        },
        {
            "kicker": "AÇIK KAYNAK DEPOLAR",
            "title": "15 Depoda Nerede Takıldık, Nasıl Çözdük?",
            "lead": "Hafta11_GitHub_Repo_Durum_Analizi.xlsx — adres ve commit depolardan okunuyor.",
            "content": tablo(["Takılma türü", "Etkilenen", "Çözüm"], [
                ["Python 3.12 uyumsuzluğu", "PUDD, AL_delay, D3, failing-loudly", "AST ile seçici okuma, scipy eşdeğeri"],
                ["Bağımlılık çakışması (numpy<2, river)", "alibi-detect, river", "Ayrı sanal ortam + önbellek"],
                ["Bellek (yerel 16 GB)", "alibi çevrimiçi, PUDD CIFAR, Test I", "Sunucu, uint8, artımlı kayıt"],
                ["Yüksek boyutta yavaşlık / varsayılan", "ABCD, PCA-CD, frouros MMD, kdq", "PCA-32/8, hariç tutma"],
                ["Yayımlanmamış kod", "AL_delay " + H, "Kapsam dışı"],
                ["Tasarım hatası (bizim) / üreteç artefaktı", "Test I sabit bölme, PUDD sıralı akış", "Yeni bölme, karıştırılmış varyant"]]),
            "md_notes": "- En sık: Python 3.12 uyumsuzluğu ve bellek.\n- Repo kodu yalnızca PUDD'de (classifiers.py, 2 import) değişti.",
        },
        {
            "kicker": "BELGE DENETİMİ",
            "title": "101 Belge Tarandı: Düzeltilenler ve Kalanlar",
            "lead": "Hafta11_Tum_Raporlar_Bilgi_Tablosu.xlsx → Belgeler ve Duzeltmeler sayfaları.",
            "content": '<div class="grid-2">'
                       + kart("success", "Düzeltildi (Hafta 7–9 sunumları)", liste([
                           "Kaynaksız lead-time sayıları → Test C: 9.2–9.9 parça (3 tohum; 30 tohumda 8.0–9.9)",
                           "L = 500, 2000, 5000 → 500, 1000, 5000",
                           "'Alibi kümeleme' → sunucu (küme) koşuları",
                           "'AL_delay entegre' → çalıştırılamadı",
                           "Strateji adları S0–S6, 'en fazla 0.4 parça'"]))
                       + kart("warning", "Hâlâ hatalı sayı içeren dosyalar", liste([
                           "TÜBİTAK nihai metni (2 kopya): 12/12 (%100), 1800–4750, bozuk LaTeX",
                           "Hafta 9 güncel proje önerisi (2 kopya): L=2000, bozuk LaTeX",
                           "Hafta 8 proje önerisi güncellemesi: kaynaksız lead-time",
                           "Hafta 6 sunumu ve görüşme notu: %84.25 (geçmiş belge)",
                           "<em>Tarama, düzeltme amacıyla alıntılayan belgeleri ayrı işaretliyor (ℹ️).</em>"]))
                       + "</div>",
            "md_notes": "- 7 dosyada düzeltilmemiş sayı; TÜBİTAK sonuç raporunda düzeltilecek.",
        },
        {
            "kicker": "TÜM RAPORLAR BİLGİ TABLOSU",
            "title": "Bütün Raporların Bilgisi Tek Excel'de",
            "lead": "Hafta11_Tum_Raporlar_Bilgi_Tablosu.xlsx — kod/scripts/tum_raporlar_excel.py ile yeniden üretilebilir.",
            "content": tablo(["Sayfa", "İçerik", "Satır"], [
                ["Haftalar", "Hafta hafta odak, çıktı, teslim", "11"],
                ["Belgeler", "Her rapor/doküman; hatalı ifade işaretli", "101"],
                ["Sonuclar", "Ana sayısal sonuçlar ve kaynak dosyası", "82"],
                ["Deneyler / Deneme_Gecmisi", "Envanter ve adım adım geçmiş", "34 / 34"],
                ["Depolar", "Depo durum analizi", "15"],
                ["Akademik_Takvim / Duzeltmeler / Acik_Isler / Referanslar", "Tarihler, düzeltmeler, açık işler, makaleler", "8 / 17 / 9 / 12"]]),
            "md_notes": "- 11 sayfa; sayılar sonuç dosyalarından okunuyor.",
        },
        {
            "kicker": "HAFTA 11 TEST PLANI",
            "title": "T1–T8 Durumu",
            "lead": "Hafta11_Test_Plani.md — her koşu anında diske, kaldığı yerden devam.",
            "content": tablo(["Test", "Konu", "Durum"], [
                ["T1–T2", "Test C (MOA) 30 tohum + Şekil 2 (lead time güven aralığı)", B + " Gece koşusu"],
                ["T3", "ELEC2 etki büyüklüğü eşiği (referanstan kalibre)", B],
                ["T4", "Yeni sınıf: K=5, γ×4, 30 tohum", Y + " Ret"],
                ["T5", "γ×4 yanlış alarm kontrolü", "Gereksiz (T4 ret)"],
                ["T6", "Ham piksel ablasyonu 30 tohum", B + " Sunucu"],
                ["T7", "PUDD etiket gecikmeli (L > 0)", B],
                ["T8", "OWDSG akışlarında lead time", U + " İsteğe bağlı"]]),
            "md_notes": "- T4 bitti (ret); sırada T3 ve T1.",
        },
        {
            "kicker": "SONRAKİ ADIMLAR",
            "title": "Hafta 11'in Kalanı ve Hocaya Sorular",
            "lead": "Bildiri için 30 tohumlu lead time en kritik iş.",
            "content": '<div class="grid-2">'
                       + kart("accent", "Yapılacaklar", liste([
                           "T3 ELEC2 eşiği → T1 Test C 30 tohum (gece) → Şekil 2",
                           "Bildiride lead time paragrafı ve kırmızı notun kapanması",
                           "Overleaf derlemesi ve 4 sayfa kontrolü (öğrenci)",
                           "T7 PUDD gecikmeli; T6 sunucuya",
                           "TÜBİTAK metnindeki 3 hatalı sayının sonuç raporu için not edilmesi"]))
                       + kart("warning", "Hocaya sorular", liste([
                           "SİU kulvarı: 4 (ML ve YZ) mi, 2 (Görüntü İşleme) mi?",
                           "Yeni sınıf sınırı bildiride nasıl çerçevelensin?",
                           "ELEC2 sonucu bildiride mi, yalnız dönem raporunda mı?",
                           "Sunucu erişimi (T6) için takvim"]))
                       + "</div>",
            "md_notes": "- Sıra: T3, T1 (gece), Şekil 2, bildiri.\n- Sorular: kulvar, yeni sınıf çerçevesi, ELEC2'nin yeri, sunucu.",
        },
    ],
}

if __name__ == "__main__":
    kaydet(os.path.join(BASE_DIR, "haftalik-gorusmeler", "Hafta-11", "sunum"), "hafta11_sunum", hafta11)
