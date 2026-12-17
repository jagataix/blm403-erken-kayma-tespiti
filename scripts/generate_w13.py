# -*- coding: utf-8 -*-
"""
Hafta 13 sunumu + final jüri sunumu iskeleti — Hafta 1–12 ile aynı şablon.
Çıktılar:
  haftalik-gorusmeler/Hafta-13/sunum/hafta13_sunum.{html,md}          (6 slayt)
  arastirma-problemleri/04_AP_Sunumu/AP_Final_Sunumu.{html,md}        (18 slayt, jüri sunumu iskeleti)
Görseller raporlar/sekiller/ ve raporlar/siu2027/anonim/ altından ilgili sunum/img klasörüne kopyalanır.
Sayılar: results/week11/leadtime_ozet.csv, results/week13/c2st_kosular.csv ve dönem raporu (30 tohum / 100 tekrar).
"""
import os
import shutil
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_all import BASE_DIR  # noqa: E402
from generate_w10_w11 import IMG, U, Y, kaydet, kart, liste, ozet_kart, stat, tablo  # noqa: E402

KOD = os.path.join(BASE_DIR, "kod")
SEK = os.path.join(BASE_DIR, "raporlar", "sekiller")
ANON = os.path.join(BASE_DIR, "raporlar", "siu2027", "anonim")
PANEL_IMG = os.path.join(BASE_DIR, "arastirma-problemleri", "03_Fizibilite_ve_Prototip", "izleme_paneli",
                         "ekran_goruntuleri")
H13 = os.path.join(BASE_DIR, "haftalik-gorusmeler", "Hafta-13", "sunum")
JURI = os.path.join(BASE_DIR, "arastirma-problemleri", "04_AP_Sunumu")


def gorsel(klasor, *yollar):
    os.makedirs(os.path.join(klasor, "img"), exist_ok=True)
    for y in yollar:
        shutil.copy2(y, os.path.join(klasor, "img", os.path.basename(y)))


def img(ad, alt):
    return f'<img src="img/{ad}" alt="{alt}" {IMG}>'


# ---------------- C2ST sonuçları (E2) ----------------
c = pd.read_csv(os.path.join(KOD, "results", "week13", "c2st_kosular.csv"))
c["oran"] = c.detected / 4
C = c.groupby(["senaryo", "dedektor"]).agg(oran=("oran", "mean"), gecikme=("mean_delay_chunks", "mean"),
                                         fa=("false_alarms", "mean"), toplam=("total_alarms", "mean"),
                                         sure=("sure_s", "mean"), n=("tohum", "nunique"))
NT = int(C.n.min())
SIRA = ["MMD-permütasyon", "C2ST (lojistik)", "C2ST (MLP)"]


def c2st_satirlari():
    r = []
    for d in SIRA:
        p, k = C.loc[("prior", d)], C.loc[("concept", d)]
        ad = f"<strong>{d}</strong>" if d.startswith("MMD") else d
        r.append([ad, f"%{p.oran * 100:.1f}", f"{p.gecikme:.2f}", f"{p.fa:.2f}", f"{k.toplam:.2f}", f"{p.sure / 99:.3f}"])
    return r


C2ST_BASLIK = ["Dedektör", "prior tespit", "gecikme (parça)", "yanlış alarm / koşu", "concept alarm / koşu",
               "sn / parça"]

lt = pd.read_csv(os.path.join(KOD, "results", "week11", "leadtime_ozet.csv"))
LT = lt.pivot(index="moa", columns="L", values="ort")
lt_satir = [[m] + [f"{LT.loc[m, L]:+.2f}" for L in (1, 1000)] + [f"<strong>{LT.loc[m, 5000]:+.2f}</strong>"]
            for m in ["ADWIN", "DDM", "EDDM", "HDDM_A", "HDDM_W", "RDDM", "STEPD"]]

# =============================================================================================== #
# HAFTA 13 SUNUMU
# =============================================================================================== #
pm, pl, pp = (C.loc[("prior", d)] for d in SIRA)
hafta13 = {
    "week_tag": "HAFTA 13",
    "deck_title": "Figürler, C2ST Karşılaştırması, Dönem Raporu ve Teslim Paketi",
    "slides": [
        {
            "kicker": "BLM403 ARAŞTIRMA PROBLEMLERİ • HAFTA 13",
            "title": "Deneyler Bitti; Sonuçlar Teslim Edilebilir Hâle Geldi",
            "lead": "Bu hafta: 10 akademik figür, C2ST testi, AP dönem raporu v1.0, teslim paketi, jüri sunumu iskeleti.",
            "content": '<div class="grid-4">'
                       + stat("accent", "Figürler", "10", "Gerçek sonuç dosyalarından; PNG + vektörel PDF")
                       + stat("success", "C2ST (E2)", f"%{pm.oran * 100:.0f} / %{pp.oran * 100:.0f}",
                              f"prior tespit: MMD-perm. / en iyi C2ST ({NT} tohum)")
                       + stat("accent", "Dönem raporu", "v1.0", "Giriş → sonuç, 8 bölüm + 7 ek")
                       + stat("success", "Teslim paketi", "bitirme/", "Kod, kurulum, demo, sonuçlar, sunumlar")
                       + "</div>"
                       + ozet_kart("Bu hafta yeni ana deney yapılmadı; literatür incelemesinde zayıf nokta olarak "
                                   "yazılan sınıflandırıcı iki örneklem testi (C2ST) ile karşılaştırma eklendi. Sonuçlar "
                                   "akademik figürlere, 25–35 sayfalık dönem raporuna ve OneDrive'a yüklenecek teslim "
                                   "paketine dönüştürüldü. Bildiride bir tutarsızlık bulunmadı."),
            "md_notes": "- Deney yok (C2ST hariç); belgeler ve paket hazır.",
        },
        {
            "kicker": "AKADEMİK FİGÜRLER",
            "title": "Yöntemi ve Gecikmeyi Anlatan Figürler",
            "lead": "kod/scripts/sekiller_makale.py · raporlar/sekiller/ (rehber: SEKILLER_REHBERI.md)",
            "content": '<div class="grid-2">'
                       + img("sekil01_yontem_akisi.png", "Yöntem akışı")
                       + img("sekil03_gecikme_zaman_cizelgesi.png", "Gecikme zaman çizelgesi")
                       + "</div>"
                       + kart("accent", "Liste", liste([
                           "Yöntem akışı, ResNet-18 iç yapısı, gecikme zaman çizelgesi (gerçek akış)",
                           "MMD izi (ResNet / piksel), gömme uzayı 2B + 3B yoğunluk farkı, bölge oranları",
                           "Lead time 3B + ısı haritası, Failing Loudly gücü, ablasyon, 13 rakip",
                           "PaperBanana (Gemini) yalnız yöntem şeması için; sonuç grafikleri gerçek veriden"])),
            "md_notes": "- 10 figür; PaperBanana ve NotebookLM rehberi.",
        },
        {
            "kicker": "E2 · SINIFLANDIRICI İKİ ÖRNEKLEM TESTİ",
            "title": "C2ST, MMD-Permütasyondan İyi mi?",
            "lead": f"Aynı akış, aynı ResNet-18 gömmeleri, α = 0.01, alarmdan sonra referans yenileme; {NT} tohum.",
            "content": tablo(C2ST_BASLIK, c2st_satirlari())
                       + kart("warning", "Okuma", liste([
                           "Gecikme: kayma parçasından ilk alarma (Hafta 7 tanımı)",
                           "C2ST: referans ve güncel parça birleştirilir, yarısında sınıflandırıcı eğitilir, diğer yarıda "
                           "doğruluk binom testiyle şansla karşılaştırılır (Lopez-Paz ve Oquab, 2017)",
                           "<<C2ST_YORUM>>"])),
            "md_notes": "- C2ST: literatürdeki 'karşılaştırılmadı' zayıflığı kapandı.",
        },
        {
            "kicker": "C · AP DÖNEM RAPORU",
            "title": "Dönem Raporu v1.0 Danışman İncelemesine Hazır",
            "lead": "arastirma-problemleri/01_AP_Raporu/AP_Donem_Raporu.{md,pdf,docx}",
            "content": tablo(["Bölüm", "İçerik"], [
                ["1–2", "Giriş, araştırma soruları, katkılar; ilgili çalışmalar ve konum tablosu"],
                ["3–4", "Yöntem ve mimari (Şekil 1–2, 9), deney kurulumu, ölçütler, iki gecikme tanımı"],
                ["5", "Bulgular: etiketsiz tespit, zaman çizelgesi, lead time, ablasyon, 13 rakip, Failing Loudly, C2ST, "
                      "sağlamlık, PUDD/T7, uyarlama, ELEC2/T3, T9"],
                ["6", "Tartışma: AS cevapları, sınırlar, geçerlilik tehditleri, pratik kullanım, gelecek"],
                ["7–8", "İzleme paneli, yerel ve Docker kurulumu, testler; sonuç"],
                ["Ekler", "Haftalık ilerleme, envanter, tekrar üretim komutları, dosya haritası, rakiplerin akış bazında sonuçları, Failing Loudly tam tablo, yapay zekâ beyanı"]]),
            "md_notes": "- Rapor taslağı Claude, okuma ve düzeltme öğrenci.",
        },
        {
            "kicker": "D · TESLİM PAKETİ",
            "title": "OneDrive'a Yüklenecek Paket Hazır",
            "lead": "kod/scripts/teslim_paketi.py ile yeniden üretilebilir.",
            "content": tablo(["Klasör", "İçerik"], [
                ["01_Tez_Raporu", "Dönem raporu (MD, PDF, DOCX)"],
                ["03_Kaynak_Kod", "kaynak_kod.zip (git'teki son commit) + OKUBENI"],
                ["04_Kurulum", "Dockerfile, compose.yaml, requirements, KURULUM.md, panel kılavuzu"],
                ["05_Demo_Kanitlari", "Panel ekran görüntüleri, demo videoları (prior / concept)"],
                ["06_Test_Deney_Sonuclari", "sonuclar.zip, envanter, figürler, birim test çıktısı"],
                ["07_Sunum", "Hafta 1–13 sunumları, jüri sunumu iskeleti, savunma soruları"]]),
            "md_notes": "- .venv, .git, data paket dışında; 08_TUBITAK boş (kapsam dışı).",
        },
        {
            "kicker": "SONRAKİ ADIMLAR",
            "title": "Hafta 14–15: İntihal, Prova, Savunma",
            "lead": "Final savunması 30 Aralık–6 Ocak; SİU son gönderim 1 Şubat 2027.",
            "content": '<div class="grid-2">'
                       + kart("accent", "Yapılacaklar", liste([
                           "Dönem raporunun okunması ve danışmana gönderilmesi",
                           "Bildiri: Overleaf derlemesi, 4 sayfa, anonim depo bağlantısı",
                           "Docker imajının derlenmesi; panel demo videosu",
                           "Hafta 14: Turnitin, jüri sunumu (iskelet hazır), prova videosu"]))
                       + kart("warning", "Hocaya sorular", liste([
                           "Dönem raporunda C2ST sonucu bildiriye de girsin mi?",
                           "9 Aralık kararları: başlık, ikinci yazarlık, adın yazımı",
                           "Sunucunun pip freeze çıktısı (T9)",
                           "Jüri sunumunda panel canlı mı gösterilsin?"]))
                       + "</div>",
            "md_notes": "- Hafta 14: intihal, jüri sunumu, prova.",
        },
    ],
}

# =============================================================================================== #
# FİNAL JÜRİ SUNUMU (İSKELET)
# =============================================================================================== #
juri = {
    "week_tag": "FİNAL",
    "deck_title": "Gecikmeli Doğrulamalı Görsel Veri Akışlarında Derin Temsil Tabanlı Etiketsiz Erken Kayma Uyarısı",
    "slides": [
        {
            "kicker": "BLM403 ARAŞTIRMA PROBLEMLERİ • FİNAL SUNUMU",
            "title": "Etiketler Gelmeden Önce Uyarı",
            "lead": "Çağatay ALTINTOPAÇ (230201072) · Danışman: Doç. Dr. Alpaslan Burak İNNER",
            "content": '<div class="grid-4">'
                       + stat("success", "Öne geçme", "4–10 parça", "L = 5000'de 7 etiketli dedektörden önce")
                       + stat("accent", "prior tespit", "%97", "neredeyse sıfır yanlış alarm (30 tohum)")
                       + stat("accent", "13 rakip", "2.", "referans MMD ile eşdeğer (0.704 / 0.717)")
                       + stat("warning", "concept", "kör", "teorik sınır; etiketli dedektörle tamamlanır")
                       + "</div>"
                       + ozet_kart("Görsel akışlarda etiketler insan doğrulamasıyla geç gelir. Dondurulmuş ResNet-18 "
                                   "gömmeleri üzerinde MMD testi, girdi dağılımı değiştiğinde kaymayı etiket beklemeden "
                                   "yakalar ve etiket gecikmesi büyüdükçe klasik dedektörlerin önüne geçer."),
            "md_notes": "- 30 sn: tek cümle problem + tek sayı sonuç.",
        },
        {
            "kicker": "PROBLEM",
            "title": "Etiket Gelmeden Hata Ölçülemez",
            "lead": "Klasik dedektörler (DDM, ADWIN, HDDM) sınıflandırıcının hatasını izler; hata ancak doğru etiketle bilinir.",
            "content": '<div class="grid-2">'
                       + kart("danger", "Sahada", liste([
                           "Röntgen: kesin tanı günler sürer",
                           "Üretim hattı: hatalı ürün müşteriden döner",
                           "Finans: gecikme yok sayılınca dedektör faydası %39.86'ya kadar abartılıyor (Simonetto 2024)",
                           "Etiket L örnek gecikirse alarm da en az L örnek gecikir"]))
                       + kart("accent", "Soru", liste([
                           "Görüntülerin kendisine bakarak, etiket beklemeden uyarı verilebilir mi?",
                           "Bu uyarı etiketli dedektörlerden ne kadar önce gelir?",
                           "Nerede işe yaramaz?"]))
                       + "</div>",
            "md_notes": "- Fabrika / hastane örneğiyle anlat.",
        },
        {
            "kicker": "ARAŞTIRMA SORULARI",
            "title": "Üç Soru, Bir Hipotez",
            "lead": "Hipotez: P(X) değişiyorsa derin MMD, gecikmeyle büyüyen bir öne geçme sağlar; yalnız P(Y|X) değişiyorsa tespit mümkün değildir.",
            "content": tablo(["", "Soru", "Kısa cevap"], [
                ["AS1", "Etiket gecikmesi altında kaç örnek önce?", "L = 5000'de 4–10 parça; gecikme yoksa avantaj yok"],
                ["AS2", "Erken alarm uyarlamayı hızlandırır mı?", "Hayır: en fazla 0.4 parça"],
                ["AS3", "Genellenir mi?", "Görüntü bozulmaları ve doğal kaymada evet; küçük yeni sınıf ve tablo verisinde zayıf"]]),
            "md_notes": "- Cevapları önden söyle; sonra kanıtla.",
        },
        {
            "kicker": "LİTERATÜRDE KONUM",
            "title": "Beş Ailenin Kesişimi",
            "lead": "Bileşenler yeni değil; bu soruya yönelik olarak birlikte ve ölçülerek kullanılmaları yeni.",
            "content": tablo(["Aile", "Görüntü", "Akış", "Gecikme", "Öne geçme ölçümü", "Etiketsiz"], [
                ["DDM, ADWIN, HDDM", "—", "Evet", "kısmen", "—", "Hayır"],
                ["Gecikmeli akış (Gomes, Alencar)", "Hayır", "Evet", "Evet", "Hayır", "kısmen"],
                ["Etiketsiz (D3, STUDD, Lukats)", "Hayır", "Evet", "Hayır", "Hayır", "Evet"],
                ["Failing Loudly, C2ST, derin çekirdek", "Evet", "Hayır", "Hayır", "Hayır", "Evet"],
                ["PUDD", "Evet", "Evet", "Hayır", "Hayır", "Hayır"],
                ["<strong>Bu çalışma</strong>", "<strong>Evet</strong>", "<strong>Evet</strong>",
                 "<strong>L = 1…5000</strong>", "<strong>7 dedektör, 30 tohum</strong>", "<strong>Evet</strong>"]]),
            "md_notes": "- 'Yöntem yeniliği yok' sorusuna burada hazırlık yap.",
        },
        {
            "kicker": "YÖNTEM",
            "title": "İki Yol: Erken Uyarı ve Geç Alarm",
            "lead": "Üst: etiketsiz yol (bizim). Alt: gecikmeli etiketli taban çizgisi. Aradaki fark: öne geçme süresi.",
            "content": img("sekil01_yontem_akisi.png", "Yöntem akışı"),
            "md_notes": "- Şekli soldan sağa anlat.",
        },
        {
            "kicker": "YÖNTEM · İÇ YAPI",
            "title": "ResNet-18 Gömmesi + MMD² + Permütasyon",
            "lead": "Ağ dondurulmuş; hiçbir etiket kullanılmıyor. 500 görsellik parça referansla karşılaştırılıyor.",
            "content": img("sekil02_resnet18_ic_yapi.png", "ResNet-18 iç yapısı")
                       + kart("accent", "Karar", liste([
                           "MMD² (RBF, medyan bant genişliği) → 200 permütasyon → p < 0.01 ise alarm",
                           "Bölge-ADWIN: K-Means (K = 10) bölge oranları, örnek örnek",
                           "Alarmdan sonra referans yenilenir"])),
            "md_notes": "- MMD'yi 'iki kümenin özellik imzaları arasındaki mesafe' diye anlat.",
        },
        {
            "kicker": "KRİTİK BULGU (HAFTA 7)",
            "title": "Yaygın CIFAR-10 Kayma Akışında P(X) Hiç Değişmiyor",
            "lead": "Her parça sınıf dengeli; değişen yalnızca hangi sınıfın 'pozitif' sayıldığı → hiçbir etiketsiz yöntem göremez.",
            "content": '<div class="grid-2">'
                       + kart("warning", "concept (negatif kontrol)", liste([
                           "Yalnız P(Y|X) değişir", "Etiketsiz yöntemden alarm beklenmez", "PUDD'nin kendi akışında da doğrulandı"]))
                       + kart("success", "prior", liste([
                           "İlgi sınıfları parçanın %60'ı", "İlgi değişince P(X) de değişir", "Etiketsiz tespitin mümkün olduğu senaryo"]))
                       + "</div>",
            "md_notes": "- Bu bulgu değerlendirmeyi iki senaryoya çevirdi.",
        },
        {
            "kicker": "DENEY KURULUMU",
            "title": "5 Akış, 30 Tohum, 9 Dış Test",
            "lead": "Cerqueira ve ark. (2026) protokolü: recall, F1, ortalama gecikme, yanlış alarm.",
            "content": tablo(["Bileşen", "Ayrıntı"], [
                ["Akışlar", "prior, concept, OWDSG ani / yumuşak / yeni sınıf; 100 parça × 500 görsel"],
                ["Etiketli rakipler", "MOA'da 7 dedektör; L = 1, 500, 1000, 5000"],
                ["Etiketsiz rakipler", "13 dedektör (alibi-detect, frouros, menelaus, D3) + C2ST"],
                ["Dış geçerlilik", "Failing Loudly (100 tekrar), CIFAR-10.1, PUDD, ELEC2"],
                ["Donanım", "Yerel Windows + danışmanın Linux sunucuları (S1–S6)"]]),
            "md_notes": "- Kısa geç.",
        },
        {
            "kicker": "SONUÇ 1 · ETİKETSİZ TESPİT",
            "title": "P(X) Değişince Kaymaların %97–100'ü Yakalanıyor",
            "lead": "30 tohum; recall / F1 / gecikme (parça) / yanlış alarm oranı.",
            "content": tablo(["Akış", "Permütasyon", "Bölge-ADWIN"], [
                ["prior", "0.97 / 0.98 / 1.15 / 0", "0.98 / 0.98 / 1.32 / 0.001"],
                ["concept (negatif kontrol)", "0 / 0 / – / 0", "0.01 / 0.01 / – / 0"],
                ["ani", "1.00 / 0.99 / 1.00 / 0.001", "1.00 / 1.00 / 0.21 / 0"],
                ["yumuşak", "1.00 / 1.00 / 6.81 / 0", "0.08 / 0.12 / 5.29 / 0.001"],
                ["yeni sınıf (%10)", "0.47 / 0.54 / 1.54 / 0.012", "0.49 / 0.54 / 2.60 / 0.017"]]),
            "md_notes": "- concept satırı: yöntem gürültüye alarm vermiyor.",
        },
        {
            "kicker": "SONUÇ 2 · GECİKMEYİ NASIL YAKALIYORUZ",
            "title": "Tek Bir Akışta: Uyarı Hemen, DDM 11 Parça Sonra",
            "lead": "prior, tohum 0, L = 5000. Üst: MMD²; orta: alarmlar; alt: sınıflandırıcı doğruluğu.",
            "content": img("sekil03_gecikme_zaman_cizelgesi.png", "Zaman çizelgesi"),
            "md_notes": "- Bu slaytta panel canlı gösterilebilir.",
        },
        {
            "kicker": "SONUÇ 3 · ÖNE GEÇME (30 TOHUM)",
            "title": "Etiket Geciktikçe Avantaj Büyüyor",
            "lead": "+ değer: etiketsiz uyarı kaç parça önce. Hata çubukları: kayma olayı başına %95 GA.",
            "content": '<div class="grid-2">'
                       + img("sekil_leadtime.png", "Lead time")
                       + tablo(["Dedektör", "L = 1", "L = 1000", "L = 5000"], lt_satir)
                       + "</div>",
            "md_notes": "- L = 1'de eş zamanlı olduğumuzu kendin söyle.",
        },
        {
            "kicker": "SONUÇ 4 · DERİN TEMSİL GEREKLİ",
            "title": "Ham Piksele Geçince Tespit %97.5 → %59",
            "lead": "Aynı akış, aynı test; yalnız gösterim değişiyor (30 tohum).",
            "content": '<div class="grid-2">'
                       + img("sekil08_ablasyon_resnet_vs_piksel.png", "Ablasyon")
                       + img("sekil05_gomme_uzayi_3b_2b.png", "Gömme uzayı")
                       + "</div>",
            "md_notes": "- Sağdaki 3B yüzey: kayma noktalarda değil yoğunlukta.",
        },
        {
            "kicker": "SONUÇ 5 · RAKİPLER",
            "title": "13 Etiketsiz Rakip İçinde 2., C2ST'den Güçlü",
            "lead": f"Sol: 5 akış ort. F1 (30 tohum). Sağ: C2ST karşılaştırması (prior / concept, {NT} tohum).",
            "content": '<div class="grid-2">'
                       + img("sekil10_rakipler_f1.png", "Rakipler")
                       + tablo(["Dedektör", "prior tespit", "gecikme", "concept alarm"],
                               [[r[0], r[1], r[2], r[4]] for r in c2st_satirlari()])
                       + "</div>",
            "md_notes": "- 'En iyi dedektör' iddiası yok; doğru araç, doğru kurulum.",
        },
        {
            "kicker": "SONUÇ 6 · GÖRÜNTÜ KAYMALARI",
            "title": "Derin Gömme Ham Pikselden 2.1–6.3 Kat Güçlü",
            "lead": "Failing Loudly protokolü, 100 tekrar; CIFAR-10.1 doğal kayması n = 1000'de %100.",
            "content": img("sekil07_failing_loudly_guc.png", "Failing Loudly"),
            "md_notes": "- Yanlış alarm 0.047 (α = 0.05): test kalibre.",
        },
        {
            "kicker": "SINIRLAR",
            "title": "Nerede İşe Yaramıyor?",
            "lead": "Olumsuz sonuçlar katkıyı doğru tanımlamamızı sağladı: erken bilgi, erken çözüm değil.",
            "content": tablo(["Sınır", "Kanıt"], [
                ["Yalnız P(Y|X) değişirse kör", "concept ve PUDD akışında 0 alarm; PUDD de etiket gecikince tam o kadar geç"],
                ["Uyarlamayı hızlandırmıyor", "7 strateji; toparlanmada en fazla 0.4 parça"],
                ["Küçük yeni sınıf", "F1 0.54; K ve bant ayarı karar kuralını sağlamadı"],
                ["Tablo verisi", "ELEC2: 88 → 2 alarm, olay yine toleransta değil"],
                ["Gerçek görsel akış yok", "CIFAR senaryoları + CIFAR-10.1 doğal kayma"]]),
            "md_notes": "- Sınırları sen söyle, jüri sormadan.",
        },
        {
            "kicker": "PROTOTİP",
            "title": "Canlı İzleme Paneli ve Docker",
            "lead": "Streamlit; senaryo, etiket gecikmesi ve tohum seçilebiliyor. docker compose up --build.",
            "content": '<div class="grid-2">'
                       + img("02_canli_kayma_aninda.png", "Panel")
                       + kart("success", "Gösterim akışı (3 dk)", liste([
                           "prior, L = 5000: etiketsiz alarm 1–1.5 parça, DDM 11.6 parça sonra",
                           "concept: etiketsiz dedektörler kör (sınır açıkça görünüyor)",
                           "Kıyaslama sekmesi: S1 grafiği ve rakip tabloları",
                           "Yedek: panel_baslat.bat ve demo videosu"]))
                       + "</div>",
            "md_notes": "- Canlı demo burada.",
        },
        {
            "kicker": "SONUÇ",
            "title": "Etiketli İzlemenin Yerine Değil, Önüne",
            "lead": "Etiketsiz uyarı, gecikme varken zaman kazandırır; gecikme yokken kazandırmaz; concept kaymasında kördür.",
            "content": '<div class="grid-2">'
                       + kart("success", "Katkılar", liste([
                           "Etiket gecikmesi altında 7 dedektör × 4 gecikme × 30 tohum ölçümü",
                           "Yaygın akışta P(X) değişmezliği ve iki senaryolu değerlendirme",
                           "13 rakip, Failing Loudly, CIFAR-10.1, C2ST, PUDD, ELEC2 ile dış geçerlilik",
                           "Canlı panel, Docker, 17 birim test, tekrar üretilebilir betikler"]))
                       + kart("accent", "Çıktılar", liste([
                           "IEEE SİU 2027 bildirisi (gönderim 1 Şubat 2027)",
                           "AP dönem raporu", "GitHub deposu"]))
                       + "</div>",
            "md_notes": "- Tek cümle özetle bitir.",
        },
        {
            "kicker": "GELECEK ÇALIŞMA",
            "title": "Sonraki Adımlar ve Teşekkür",
            "lead": "Sorularınız?",
            "content": kart("accent", "Gelecek", liste([
                "Öğrenilmiş derin çekirdekli MMD ile aynı öne geçme ölçümü",
                "Gerçek gecikmeli görsel veri (göğüs röntgeni: CheXpert, PadChest)",
                "'Değişti' ile 'kötüleşti' ayrımı: etiketsiz performans tahmini (ATC, CBPE)",
                "Etiketsiz alarm + gecikmeli etiketli doğrulama karar katmanı"])),
            "md_notes": "- Soru-cevap: Savunma_Sorulari_ve_Cevaplari.md",
        },
    ],
}

if __name__ == "__main__":
    yorum = sys.argv[1] if len(sys.argv) > 1 else ""
    for deste in (hafta13,):
        for s in deste["slides"]:
            s["content"] = s["content"].replace("<<C2ST_YORUM>>", yorum)
    gorsel(H13, *(os.path.join(SEK, f) for f in ("sekil01_yontem_akisi.png", "sekil03_gecikme_zaman_cizelgesi.png")))
    kaydet(H13, "hafta13_sunum", hafta13)
    gorsel(JURI, *(os.path.join(SEK, f) for f in (
        "sekil01_yontem_akisi.png", "sekil02_resnet18_ic_yapi.png", "sekil03_gecikme_zaman_cizelgesi.png",
        "sekil05_gomme_uzayi_3b_2b.png", "sekil07_failing_loudly_guc.png", "sekil08_ablasyon_resnet_vs_piksel.png",
        "sekil10_rakipler_f1.png")), os.path.join(ANON, "sekil_leadtime.png"), os.path.join(PANEL_IMG, "02_canli_kayma_aninda.png"))
    kaydet(JURI, "AP_Final_Sunumu", juri)
