# -*- coding: utf-8 -*-
"""
Hafta 10 sunumu ve Hafta 1–10 genel sunumu — Hafta 1–9 ile aynı şablon (build_all.make_html / make_md).
Çıktılar:
  haftalik-gorusmeler/Hafta-10/sunum/hafta10_sunum.html + .md
  haftalik-gorusmeler/Hafta-11/dokumanlar/Hafta01_10_Genel_Sunum.html + .md
Bütün sayılar kod/results/ ve Hafta 9–10 sonuç dosyalarından alınmıştır (2 Aralık 2026).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_all import BASE_DIR, make_html, make_md  # noqa: E402

IMG = 'style="width:100%; max-height:330px; object-fit:contain; background:#fff; border-radius:8px;"'


def kaydet(klasor, ad, info):
    os.makedirs(klasor, exist_ok=True)
    for uzanti, icerik in (("html", make_html(info)), ("md", make_md(info))):
        with open(os.path.join(klasor, f"{ad}.{uzanti}"), "w", encoding="utf-8") as f:
            f.write(icerik)
    print("Kaydedildi:", os.path.join(klasor, ad))


def stat(sinif, baslik, deger, aciklama):
    return (f'<div class="card {sinif}"><div class="card-title">{baslik}</div>'
            f'<div class="stat-value">{deger}</div><div class="stat-desc">{aciklama}</div></div>')


def ozet_kart(metin):
    return ('<div class="card" style="margin-top:16px;"><div class="card-title">Yönetici Özeti</div>'
            f'<p style="font-size:13.5px; color:var(--text-secondary); line-height:1.6;">{metin}</p></div>')


def tablo(baslik, satirlar):
    th = "".join(f"<th>{h}</th>" for h in baslik)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in satirlar)
    return f'<table class="table-custom"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>'


def liste(maddeler):
    return '<ul class="styled-list">' + "".join(f"<li>{m}</li>" for m in maddeler) + "</ul>"


def kart(sinif, baslik, ic):
    return f'<div class="card {sinif}"><div class="card-title">{baslik}</div>{ic}</div>'


Y = '<span class="badge badge-green">✅</span>'
U = '<span class="badge badge-amber">⚠️</span>'
H = '<span class="badge badge-red">❌</span>'
B = '<span class="badge badge-cyan">⏳</span>'

# =====================================================================================================
# HAFTA 10
# =====================================================================================================
hafta10 = {
    "week_tag": "HAFTA 10",
    "deck_title": "PUDD Kendi Akışında, ELEC2 Gerçek Veride ve SİU Bildirisi Şablonda",
    "slides": [
        {
            "kicker": "BLM403 ARAŞTIRMA PROBLEMLERİ • HAFTA 10",
            "title": "Etiketli Rakip, Gerçek Veri ve Çift Kör Bildiri",
            "lead": "PUDD'yi kendi CIFAR-10 akışında koşturduk, yöntemi ELEC2'de sınadık ve SİU bildirisini resmi şablona taşıdık.",
            "content": '<div class="grid-4">'
                       + stat("success", "PUDD (anında etiket)", "F1 0.68", "Kaymaların %74'ü; bizim yöntem 0 alarm (P(X) sabit)")
                       + stat("danger", "ELEC2", "12 / 89", "Bilinen olayın etki büyüklüğü sırası; her parçada alarm")
                       + stat("accent", "SİU Bildirisi", "Şablonda", "Çift kör, 13 atıf, ~1.430 kelime")
                       + stat("warning", "Deney Envanteri", "33 Deney", "23 ✅ · 5 ⚠️ · 3 ❌ · 2 ⏳")
                       + "</div>"
                       + ozet_kart("Bu hafta yöntemin <strong>çalıştığı, doğru olarak sustuğu ve yetmediği</strong> yerler netleşti. "
                                   "PUDD'nin kendi akışı sınıf dengeli olduğu için P(X) sabit; etiketli PUDD kaymaları görürken "
                                   "etiketsiz yöntemimiz beklendiği gibi alarm vermedi (No Free Lunch, bağımsız doğrulama). "
                                   "ELEC2'de ise anlamlılık testi her 10 günlük parçada alarm verdi; bilinen tek olay arka plan "
                                   "değişiminden ayrışmadı. Bildiri resmi SİU şablonuna, yazarlar gizli olarak taşındı."),
            "md_notes": "- PUDD F1 0.68 (anında etiket); bizim 0 alarm — P(X) sabit, beklenen.\n"
                        "- ELEC2: her parçada alarm; olay 12/89 → etki büyüklüğü eşiği gerekli.\n"
                        "- SİU bildirisi şablonda, çift kör; Overleaf'te derlenecek.",
        },
        {
            "kicker": "G4 · PUDD (Lu ve ark., 2025)",
            "title": "PUDD'nin Kendi Akışında Etiketsiz Yöntem Doğru Olarak Susuyor",
            "lead": "scripts/run_pudd_light.py — 5 bölüm, ~150 MB bellek, repo kodu değiştirilmeden.",
            "content": '<div class="grid-2">'
                       + kart("accent", "Sonuçlar (5 bölüm, ort. 10.4 kayma)", tablo(
                           ["Dedektör", "Recall", "F1", "FAR", "Alarm"],
                           [["PUDD (etiketli, anında)", "0.74", "0.68", "0.14", "16.8"],
                            ["<strong>BİZİM MMD-permütasyon</strong>", "0", "0", "0", "0"],
                            ["<strong>BİZİM bölge-ADWIN (karıştırılmış)</strong>", "0", "0", "0", "0"],
                            ["BİZİM bölge-ADWIN (PUDD sırası)", "0.97", "0.61", "1.03", "99"]]))
                       + kart("warning", "Yorum", liste([
                           "Her parça sınıf dengeli → P(X) sabit, kayma yalnızca P(Y|X)'te: bizim <em>concept</em> senaryomuzun bağımsız kopyası.",
                           "Son satır üreteç artefaktı: notebook'ta parça içi karıştırma kapalı; sıralı akışı ADWIN kayma sanıyor.",
                           "Bellek: görseller uint8, parça istendiğinde normalize; main.py bellekte 3 satır değiştirilerek çalıştı."]))
                       + "</div>",
            "md_notes": "- PUDD recall 0.74, F1 0.68, FAR 0.14 (anında etiket).\n- Bizim iki dedektör 0 alarm (doğru davranış).\n"
                        "- Sıralı akış artefaktı ayrıca raporlandı.",
        },
        {
            "kicker": "G3 · ELEC2 (Harries, 1999)",
            "title": "Gerçek Tablo Verisinde Anlamlılık Testi Her Yerde Alarm Veriyor",
            "lead": "45.000 örnek, 90 parça (≈10.4 gün); tek bilinen olay: örnek 17.424'te Victoria verisi başlıyor.",
            "content": '<img src="img/elec2_zaman.png" alt="ELEC2 özellikleri, ardışık MMD² ve alarmlar" ' + IMG + '>'
                       + '<div class="grid-3" style="margin-top:12px;">'
                       + stat("danger", "Bizim alarm", "88–89 / 89", "Her parça 'anlamlı' değişiyor")
                       + stat("warning", "Olayın sırası", "12 / 89", "Ardışık MMD², z = 1.43")
                       + stat("accent", "DDM (L=0/500/5000)", "65–159", "Etiketlilerde de tanımsız")
                       + "</div>",
            "md_notes": "- Olay 'yakalandı' ama ayırt edici değil.\n- Yöntemi tabloya taşımak için etki büyüklüğü eşiği / uzun pencere gerekli.",
        },
        {
            "kicker": "G2 · IEEE SİU 2027",
            "title": "Bildiri Resmi Şablonda, Çift Kör ve Sayıları Doğrulanmış",
            "lead": "raporlar/siu2027/anonim/ — siu2027_latex_yazarlar_gizli.zip şablonu.",
            "content": '<div class="grid-2">'
                       + kart("success", "Tablo 1 · 30 tohum (F1)", tablo(
                           ["Akış", "Permütasyon", "Bölge-ADWIN"],
                           [["prior", "0.98", "0.98"], ["concept (neg. kontrol)", "0", "0.01"], ["ani", "0.99", "1.00"],
                            ["yumuşak", "1.00", "0.12"], ["yeni sınıf (%10)", "0.54", "0.54"]]))
                       + kart("accent", "İçerik ve Denetim", liste([
                           "Tablo 2: görüntü kaymaları — derin gömme ham piksele göre 1.9–6.7 kat güçlü.",
                           "Şekil: L = 5000'de hibrit uyarlama.",
                           "PUDD ve ELEC2 bulguları; sınırlar dürüstçe yazıldı.",
                           "13 atıf bib'de; yazar/kurum/ders/GitHub izi yok.",
                           "Kalan: Overleaf derlemesi + 4 sayfa kontrolü; anonim depo; lead time 30 tohum."]))
                       + "</div>",
            "md_notes": "- Tablo 1 (30 tohum), Tablo 2 (Failing Loudly), hibrit şekli.\n- Derleme ve sayfa kontrolü öğrencide.",
        },
        {
            "kicker": "HAFTA 9 BULGUSU · BİLDİRİDEKİ ŞEKİL",
            "title": "Uyarlama Etiket Gecikmesini Kısaltamıyor; Katkı Erken Uyarı",
            "lead": "Etiket gecikmesi L = 5000; 10 tohum ortalaması.",
            "content": '<div class="grid-2">'
                       + '<img src="img/sekil_hibrit.png" alt="L=5000 altında strateji doğrulukları" ' + IMG + '>'
                       + kart("danger", "Neden?", liste([
                           "Her kaymadan sonra doğruluk ≈10 parça (= L/500) düşük kalıyor.",
                           "MMD tetikli DWM ≈ sürekli öğrenme; toparlanmada en fazla 0.4 parça kazanç.",
                           "Kayma etiket kuralını değiştirdiği için yeni kural etiket gelmeden öğrenilemez.",
                           "<strong>Bildiri iddiası:</strong> etiketlerden ~9 parça önce uyarı (Test C)."]))
                       + "</div>",
            "md_notes": "- Doğruluk düşüşü L/500 parça sürüyor.\n- Katkı: erken uyarı.",
        },
        {
            "kicker": "SONRAKİ ADIMLAR",
            "title": "Sunum Gözden Geçirmesi ve Hafta 11 Planı",
            "lead": "Önceki sunumlardaki veriye uymayan ifadeler düzeltildi; Hafta 11 testleri planlandı.",
            "content": '<div class="grid-2">'
                       + kart("warning", "Hafta 7–9 sunumlarında düzeltilenler", liste([
                           "'+1800 / 1800–4200 / +4.750 örnek' → Test C: ADWIN/DDM/HDDM_A/RDDM'den 9.2–9.9 parça önce.",
                           "'L ∈ {500, 2000, 5000}' → {500, 1000, 5000}.",
                           "'Alibi kümeleme deneyleri' → sunucu (küme) koşuları.",
                           "'AL_delay entegre edildi' → çalıştırılamadı.",
                           "Hibrit strateji adları S0–S6 olarak düzeltildi."]))
                       + kart("accent", "Hafta 11", liste([
                           "Test C (MOA) 30 tohum → lead time paragrafı ve Şekil 2.",
                           "ELEC2 etki büyüklüğü eşiği (referans dalgalanmasından kalibre).",
                           "Yeni sınıf için γ×4 ve K=5'in 30 tohumla sınanması.",
                           "Ham piksel ablasyonu ve PUDD L>0 (sunucu).",
                           "Hocaya soru: SİU kulvarı 4 mü 2 mi?"]))
                       + "</div>",
            "md_notes": "- Hafta 7–9 sunumları düzeltildi.\n- Hafta 11: Test C 30 tohum, ELEC2 eşik, yeni sınıf, sunucu koşuları.",
        },
    ],
}

# =====================================================================================================
# HAFTA 1–10 GENEL SUNUM
# =====================================================================================================
genel = {
    "week_tag": "HAFTA 1–10",
    "deck_title": "On Haftalık Genel Değerlendirme",
    "slides": [
        {
            "kicker": "BLM403 ARAŞTIRMA PROBLEMLERİ • HAFTA 1–10 GENEL RAPOR",
            "title": "Gecikmeli Doğrulamalı Görsel Akışlarda Etiketsiz Erken Kayma Uyarısı",
            "lead": "Problem tanımından çalışan prototipe, 9 dış teste, 30 tohumlu tekrara ve SİU bildirisine: 10 haftanın özeti.",
            "content": '<div class="grid-4">'
                       + stat("accent", "1. Ara Teslim", "88.3", "Problem tanımı ve literatür")
                       + stat("success", "prior, 30 tohum", "F1 0.98", "Etiketsiz, FAR ≈ 0")
                       + stat("warning", "Lead time (L=5000)", "4–10 parça", "7 etiketli dedektörden önce (30 tohum)")
                       + stat("danger", "Sınır", "P(Y|X)", "Yalnız etiket kuralı kayınca kör")
                       + "</div>"
                       + ozet_kart("Dondurulmuş ResNet-18 gömmeleri üzerinde MMD tabanlı iki etiketsiz karar mekanizması "
                                   "(permütasyon testi ve bölge-ADWIN) geliştirildi. Girdi dağılımının değiştiği akışlarda "
                                   "yöntem, etiket beklemeden kaymaları yakalıyor ve etiket gecikmesi büyüdükçe etiketli "
                                   "dedektörlerin önüne geçiyor. 15 açık kaynak depo ile dış geçerlilik sınandı, prototip "
                                   "GitHub'da, bildiri SİU şablonunda. Teorik sınır (yalnız P(Y|X) kayması) ve gerçek tablo "
                                   "verisindeki yetersizlik (ELEC2) açıkça belgelendi."),
            "md_notes": "- 10 haftada: prototip, 33 deney, 15 depo, bildiri taslağı.\n- Katkı: etiketsiz erken uyarı; sınırlar belgelendi.",
        },
        {
            "kicker": "PROBLEM VE HİPOTEZ",
            "title": "Etiketler Geç Gelince Klasik Dedektörler Geç Kalır",
            "lead": "DDM, ADWIN gibi dedektörler sınıflandırıcı hatasını izler; hata ancak etiket gelince ölçülebilir.",
            "content": '<div class="grid-2">'
                       + kart("danger", "Problem", liste([
                           "Etiket gecikmesi L: örnek t'nin etiketi t + L anında gelir.",
                           "Bu sürede model sessizce hata yapar.",
                           "Görsel akışta ham piksel uzayı yüksek boyutlu ve gürültülü."]))
                       + kart("success", "Hipotez", liste([
                           "Girdi dağılımı P(X) değişiyorsa, derin temsil üzerinde dağılım farkı (MMD) etiketsiz erken uyarı verir.",
                           "Uyarının öne geçme süresi etiket gecikmesiyle büyür.",
                           "Yalnız P(Y|X) değişirse etiketsiz tespit ilkesel olarak imkânsızdır (Hu ve ark., 2020)."]))
                       + "</div>",
            "md_notes": "- Problem: gecikmeli etiket.\n- Hipotez: P(X) kayıyorsa derin MMD erken uyarır.",
        },
        {
            "kicker": "ZAMAN ÇİZELGESİ",
            "title": "On Haftanın Kilometre Taşları",
            "lead": "Haftalık sunumlar ve dokümanlardan derlendi.",
            "content": tablo(["Hafta", "Odak", "Ana çıktı"], [
                ["1–2", "Konu seçimi, proje önerisi", "ap_öneri.pdf"],
                ["3–4", "Literatür, matematiksel temel, açık kaynak depolar", "ap_öneri_2.pdf, repo taraması"],
                ["5", "1. Ara Teslim, baseline planı", "88.3 (Pekiyi)"],
                ["6", "Ortam, River ve PUDD baseline, akış üreteci, EDA", "Çalışan veri hattı"],
                ["7", "P(X) bulgusu, iki senaryo, ResNet-18 + MMD, bölge-ADWIN; Test A–D", "prior 12/12, 0 yanlış alarm"],
                ["8 (Vize)", "Test E–I, prototip demosu, TÜBİTAK taslağı, GitHub", "Demo + depo + Excel"],
                ["9", "30 tohum, K, bant genişliği, hibrit uyarlama, FPR kalibrasyonu", "Hibrit: olumsuz sonuç"],
                ["10", "PUDD kendi akışında, ELEC2, SİU şablonu", "Bildiri taslağı"]]),
            "md_notes": "- H1–5 kuramsal, H6–10 deneysel.",
        },
        {
            "kicker": "YÖNTEM",
            "title": "Dört Katmanlı Mimari",
            "lead": "Görsel → dondurulmuş ResNet-18 (512-d) → MMD → karar → (gecikmeli etiketle doğrulama).",
            "content": '<div class="grid-4">'
                       + kart("accent", "1 · Temsil", "<p style='font-size:13px'>32×32 görsel → ImageNet'te eğitilmiş, dondurulmuş ResNet-18 → 512-d gömme.</p>")
                       + kart("accent", "2 · Mesafe", "<p style='font-size:13px'>Referans parça ile güncel parça arasında RBF çekirdekli MMD²; γ medyan hilesiyle.</p>")
                       + kart("success", "3 · Karar", "<p style='font-size:13px'>Permütasyon testi (B=200, α=0.01) veya K-Means bölge oranları + ADWIN(δ/K).</p>")
                       + kart("warning", "4 · Uyarlama", "<p style='font-size:13px'>Alarm sonrası referans yenilenir; gecikmeli etiketle DWM (H9: sınırlı fayda).</p>")
                       + "</div>",
            "md_notes": "- ResNet-18 + MMD + permütasyon / bölge-ADWIN.",
        },
        {
            "kicker": "KRİTİK KEŞİF (HAFTA 7)",
            "title": "Yaygın CIFAR-10 Kayma Akışında P(X) Sabit",
            "lead": "Her parça sınıf dengeli olduğu için kayma yalnızca etiket kuralında; etiketsiz yöntemler ilkesel olarak kör.",
            "content": '<div class="grid-2">'
                       + kart("danger", "concept (orijinal akış)", "<p style='font-size:13px'>Yalnız P(Y|X) değişir. Negatif kontrol: 30 tohumda permütasyon 0 alarm. H10'da PUDD'nin kendi akışında da aynı sonuç.</p>")
                       + kart("success", "prior (yeni senaryo)", "<p style='font-size:13px'>İlgi sınıfları parçanın %60'ı; ilgi değişince P(X) de değişir. Yöntemin ana değerlendirmesi.</p>")
                       + "</div>",
            "md_notes": "- İki senaryolu tasarım projenin metodolojik katkısı.",
        },
        {
            "kicker": "ANA SONUÇ (30 TOHUM)",
            "title": "Girdi Dağılımı Kayınca Etiketsiz Tespit Güçlü",
            "lead": "Cerqueira ve ark. protokolü; recall / F1 / MDT (parça) / FAR.",
            "content": tablo(["Akış", "Permütasyon", "Bölge-ADWIN"], [
                ["prior", "0.97 / 0.98 / 1.15 / 0", "0.98 / 0.98 / 1.32 / 0.001"],
                ["concept (neg. kontrol)", "0 / 0 / – / 0", "0.01 / 0.01 / – / 0"],
                ["OWDSG ani", "1.00 / 0.99 / 1.00 / 0.001", "1.00 / 1.00 / 0.21 / 0"],
                ["OWDSG yumuşak", "1.00 / 1.00 / 6.81 / 0", "0.08 / 0.12 / 5.29 / 0.001"],
                ["OWDSG yeni sınıf (%10)", "0.47 / 0.54 / 1.54 / 0.012", "0.49 / 0.54 / 2.60 / 0.017"]]),
            "md_notes": "- prior F1 0.98; yumuşakta permütasyon, anide bölge-ADWIN güçlü; yeni sınıf zayıf (0.54).",
        },
        {
            "kicker": "ETİKET GECİKMESİ (TEST C)",
            "title": "Etiket Geciktikçe Etiketsiz Uyarı Öne Geçiyor",
            "lead": "MOA'da 7 etiketli dedektör; permütasyon testinin öne geçme süresi (parça, + = biz önde). 30 tohum (S1, hocanın sunucusu).",
            "content": tablo(["Etiket gecikmesi", "ADWIN", "DDM", "HDDM_A", "RDDM"], [
                ["L = 1", "−0.14", "+1.00", "+0.22", "−0.07"], ["L = 500", "+0.87", "+2.00", "+1.22", "+0.93"],
                ["L = 1000", "+1.87", "+2.76", "+2.22", "+1.91"],
                ["<strong>L = 5000</strong>", "<strong>+9.51</strong>", "<strong>+9.86</strong>", "<strong>+8.82</strong>",
                 "<strong>+7.97</strong>"]]),
            "md_notes": "- L=5000'de bu dört dedektörden 8.0–9.9 parça, 7 dedektörün tamamından 4.2–10.0 parça önce (30 tohum).",
        },
        {
            "kicker": "DIŞ GEÇERLİLİK (TEST A–I)",
            "title": "MMD Ailesi En İyi; Derin Temsil Belirleyici",
            "lead": "13 etiketsiz rakip dedektör (alibi-detect, frouros, menelaus, D3) ve Failing Loudly protokolü.",
            "content": '<div class="grid-2">'
                       + '<img src="img/I_fl_grafik.png" alt="Failing Loudly tespit oranı eğrileri" ' + IMG + '>'
                       + kart("success", "Bulgular", liste([
                           "5 akış ort. F1 (30 tohum, 13 rakip): alibi MMD 0.717, bizim 0.704.",
                           "Yumuşak kaymada boyut başına testlerden ~2 kat erken (6.8'e karşı 12.8 parça).",
                           "Görüntü kaymalarında ham piksele göre 2.1–6.3 kat güçlü (100 tekrar); CIFAR-10.1'de n=500 ile %100.",
                           "Kayma yokken yanlış alarm 0.047 (α = 0.05, 100 tekrar)."]))
                       + "</div>",
            "md_notes": "- MMD en iyi aile; bizim uygulama referansla eşdeğer.\n- Derin temsil kritik.",
        },
        {
            "kicker": "SINIRLAR",
            "title": "Uyarlama, Gerçek Tablo Verisi ve Etiketli Rakip",
            "lead": "Hafta 9–10'un dürüst olumsuz sonuçları.",
            "content": '<div class="grid-3">'
                       + kart("danger", "Hibrit uyarlama (H9)", "<p style='font-size:13px'>7 strateji: doğruluk düşüşü ≈ L/500 parça; MMD tetiği toparlanmada en fazla 0.4 parça kazandırıyor.</p>")
                       + kart("danger", "ELEC2 (H10)", "<p style='font-size:13px'>Anlamlılık testi her parçada alarm veriyor; bilinen olay 12/89. Kalibre eşik alarmları 88 → 2'ye indiriyor ama olay yine kaçıyor (T3).</p>")
                       + kart("warning", "PUDD (H10)", "<p style='font-size:13px'>Kendi akışında (P(X) sabit) etiketli PUDD F1 0.63 (100 bölüm), bizim 0 alarm — beklenen davranış.</p>")
                       + "</div>",
            "md_notes": "- Katkı erken uyarı; uyarlama ve tablo verisi sınırlı.",
        },
        {
            "kicker": "AÇIK KAYNAK DEPOLAR",
            "title": "15 Depo: 6 Sorunsuz, 8 Uyarlamayla, 1 Çalıştırılamadı",
            "lead": "Hafta11_GitHub_Repo_Durum_Analizi.xlsx — takılma noktaları ve çözümler.",
            "content": tablo(["Depo", "Durum", "Takıldığı nokta → çözüm"], [
                ["PUDD", U, "skmultiflow yok; RAM; sıralı üreteç → uint8, bellekte yama"],
                ["OWDSG, Cerqueira, BrennoMello (MOA), CIFAR-10.1, CapyMOA", Y, "512-d yavaşlık → PCA-32"],
                ["alibi-detect", U, "numpy<2, çevrimiçi kurulum, bellek → ayrı venv + sunucu"],
                ["frouros, menelaus", U, "anlamsız varsayılanlar, yavaşlık → hariç / PCA-8"],
                ["D3 (Bilkent)", U, "içe aktarınca deney başlıyor → AST ile seçici okuma"],
                ["failing-loudly", U, "TF1/Keras yok; tasarım hatası → scipy; yeni bölme"],
                ["AL_delay", H, "33/34 modül yayımlanmamış → kapsam dışı"]]),
            "md_notes": "- 15 depo; en sık takılma Python 3.12 uyumsuzluğu ve bellek.",
        },
        {
            "kicker": "AKADEMİK ÇIKTILAR",
            "title": "Prototip, TÜBİTAK ve SİU",
            "lead": "2 Aralık 2026 durumu.",
            "content": tablo(["Çıktı", "Durum", "Not"], [
                ["Çalışan prototip + demo", Y, "github.com/jagataix/blm403-erken-kayma-tespiti, 15/15 birim test"],
                ["TÜBİTAK 2209-A", B, "Başvuru ve kurum e-imzası öğrencide takip; sonuç tahmini Mayıs 2027"],
                ["IEEE SİU 2027 bildirisi", U, "Şablonda, çift kör; Overleaf derlemesi ve lead time 30 tohum kaldı"],
                ["Deney envanteri", Y, "33 deney, Hafta10_Deney_Envanteri.xlsx"]]),
            "md_notes": "- SİU son gönderim 1 Şubat 2027 (iç hedef 27–28 Ocak).",
        },
        {
            "kicker": "HAFTA 11–15",
            "title": "Kalan Yol",
            "lead": "Testlere devam; bildiri ve dönem raporu.",
            "content": '<div class="grid-2">'
                       + kart("accent", "Hafta 11 testleri", liste([
                           "Test C 30 tohum (lead time, Şekil 2).",
                           "ELEC2 etki büyüklüğü eşiği.",
                           "Yeni sınıf: γ×4 ve K=5, 30 tohum.",
                           "Sunucu: ham piksel 30 tohum, PUDD L>0."]))
                       + kart("success", "Hafta 12–15", liste([
                           "Streamlit paneli (plan).",
                           "AP dönem raporu, intihal kontrolü, jüri sunumu.",
                           "Bildiri v1.0 → danışman (H13); anonimleştirme (Ocak).",
                           "SİU gönderimi 27–28 Ocak 2027."]))
                       + "</div>",
            "md_notes": "- Ayrıntı: Hafta-11/dokumanlar/Hafta_11_Gorevler.md ve Hafta11_Test_Plani.md.",
        },
    ],
}

if __name__ == "__main__":
    kaydet(os.path.join(BASE_DIR, "haftalik-gorusmeler", "Hafta-10", "sunum"), "hafta10_sunum", hafta10)
    kaydet(os.path.join(BASE_DIR, "haftalik-gorusmeler", "Hafta-11", "dokumanlar"), "Hafta01_10_Genel_Sunum", genel)
