"""
Etiketsiz Erken Kayma Uyarısı — İzleme Paneli (Streamlit) · BLM403 · Hafta 12 (D1–D2)
==================================================================================
Çalıştırma (kod/ içinde, ana .venv):   .venv\\Scripts\\streamlit.exe run panel\\app.py
Docker:                                docker compose up   (kod/ içinde; http://localhost:8501)
Önkoşul: data/cifar10_cd/resnet18_train_features.npy ve data/raw/cifar-10-batches-py
(yoksa: python scripts/run_week07_drift_experiment.py --seeds 1)
"""
import os
import sys
import time

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

sys.path.insert(0, os.path.dirname(__file__))
import cekirdek as k  # noqa: E402

RENK = {"MMD-permütasyon": "#257de0", "Bölge-ADWIN": "#f47230", "DDM (etiketli)": "#00b894"}
KAYMA_RENK = "#6b6b6b"
SONUC = os.path.join(k.KOD, "results")

st.set_page_config(page_title="Erken Kayma Uyarısı · İzleme Paneli", page_icon="📡", layout="wide")


# --------------------------------------------------------------------------------------------- #
# Veri (bir kez yüklenir)
# --------------------------------------------------------------------------------------------- #
@st.cache_resource(show_spinner="ResNet-18 gömmeleri ve CIFAR-10 görselleri yükleniyor…")
def veri():
    return k.veri_yukle()


# --------------------------------------------------------------------------------------------- #
# Grafikler (Altair; fareyle üzerine gelince değerler görünür)
# --------------------------------------------------------------------------------------------- #
def _kayma_cizgileri(n):
    d = pd.DataFrame({"parca": [c for c in k.KAYMALAR if c <= n]})
    return alt.Chart(d).mark_rule(color=KAYMA_RENK, strokeDash=[4, 3], strokeWidth=1).encode(
        x="parca:Q", tooltip=[alt.Tooltip("parca:Q", title="Gerçek kayma (parça)")])


def grafik_mmd(kayit, n_toplam):
    d = pd.DataFrame([{"parca": r["parca"], "MMD²": r["mmd2"], "p-değeri": r["p"],
                       "alarm": "alarm (p < 0.01)" if r["perm_alarm"] else "alarm yok"} for r in kayit])
    x = alt.X("parca:Q", title="Parça (1 parça = 500 görsel)", scale=alt.Scale(domain=[0, n_toplam]))
    cizgi = alt.Chart(d).mark_line(color=RENK["MMD-permütasyon"], strokeWidth=2).encode(
        x=x, y=alt.Y("MMD²:Q", title="MMD² (referans ↔ güncel parça)"))
    nokta = alt.Chart(d[d.alarm != "alarm yok"]).mark_point(
        filled=True, size=90, color="#ec4647", stroke="white", strokeWidth=1.5).encode(x=x, y="MMD²:Q")
    hover = alt.Chart(d).mark_point(opacity=0, size=200).encode(
        x=x, y="MMD²:Q", tooltip=["parca:Q", alt.Tooltip("MMD²:Q", format=".4f"),
                                  alt.Tooltip("p-değeri:Q", format=".3f"), "alarm:N"])
    return (_kayma_cizgileri(n_toplam) + cizgi + nokta + hover).properties(height=230)


def grafik_alarmlar(alarmlar, n_toplam):
    s = [{"Dedektör": d, "parca": round(v / k.PARCA, 2), "örnek": v} for d, a in alarmlar.items() for v in a]
    d = pd.DataFrame(s if s else [{"Dedektör": k.DEDEKTORLER[0], "parca": -10, "örnek": 0}])
    x = alt.X("parca:Q", title="Parça", scale=alt.Scale(domain=[0, n_toplam]))
    nokta = alt.Chart(d).mark_tick(thickness=3, size=22).encode(
        x=x, y=alt.Y("Dedektör:N", sort=list(k.DEDEKTORLER), title=None),
        color=alt.Color("Dedektör:N", scale=alt.Scale(domain=list(RENK), range=list(RENK.values())), legend=None),
        tooltip=["Dedektör:N", alt.Tooltip("parca:Q", title="Alarm (parça)"), alt.Tooltip("örnek:Q", title="Örnek")])
    return (_kayma_cizgileri(n_toplam) + nokta).properties(height=140)


def grafik_bolge(oran_ref, oran_guncel):
    d = pd.DataFrame({"Bölge": [f"B{i}" for i in range(len(oran_ref))] * 2,
                      "Oran": np.r_[oran_ref, oran_guncel],
                      "Pencere": ["Referans"] * len(oran_ref) + ["Güncel parça"] * len(oran_ref)})
    return alt.Chart(d).mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
        x=alt.X("Bölge:N", title="K-Means bölgesi (gömme uzayı)", sort=None),
        xOffset=alt.XOffset("Pencere:N", sort=["Referans", "Güncel parça"]),
        y=alt.Y("Oran:Q", axis=alt.Axis(format="%"), title="Örnek oranı"),
        color=alt.Color("Pencere:N", scale=alt.Scale(domain=["Referans", "Güncel parça"],
                                                     range=["#b6d5f8", "#f47230"]),
                        legend=alt.Legend(orient="top", title=None)),
        tooltip=["Bölge:N", "Pencere:N", alt.Tooltip("Oran:Q", format=".1%")]).properties(height=220)


def grafik_dogruluk(kayit, n_toplam):
    d = pd.DataFrame([{"parca": r["parca"], "Doğruluk": r["ddm_dogruluk"]} for r in kayit])
    x = alt.X("parca:Q", title="Parça", scale=alt.Scale(domain=[0, n_toplam]))
    return (_kayma_cizgileri(n_toplam) + alt.Chart(d).mark_line(color=RENK["DDM (etiketli)"], strokeWidth=2).encode(
        x=x, y=alt.Y("Doğruluk:Q", scale=alt.Scale(domain=[0, 1]), axis=alt.Axis(format="%"),
                     title="Sınıflandırıcı doğruluğu"),
        tooltip=["parca:Q", alt.Tooltip("Doğruluk:Q", format=".1%")])).properties(height=220)


def ozet_tablosu(iz, bitti=True):
    oz = iz.ozet()
    satir = []
    for d in k.DEDEKTORLER:
        r = {"Dedektör": d}
        for kay, v in zip(k.KAYMALAR, oz[d]):
            if kay > iz.c:
                r[f"Kayma @ parça {kay}"] = "— (henüz gelmedi)"
            elif v is None:
                r[f"Kayma @ parça {kay}"] = "yakalanmadı" if bitti else "henüz yok"
            else:
                r[f"Kayma @ parça {kay}"] = f"+{v:.1f} parça"
        r["Toplam alarm"] = len(iz.alarmlar[d])
        satir.append(r)
    return pd.DataFrame(satir)


# --------------------------------------------------------------------------------------------- #
# Kenar çubuğu: ayarlar
# --------------------------------------------------------------------------------------------- #
st.sidebar.title("⚙️ Ayarlar")
senaryo = st.sidebar.selectbox(
    "Senaryo", ["prior", "concept"],
    format_func=lambda s: {"prior": "prior — görsel dağılımı değişir (yakalanmalı)",
                           "concept": "concept — yalnız etiket kuralı değişir (sınır durum)"}[s])
gecikme = st.sidebar.select_slider("Etiket gecikmesi L (örnek) — yalnız DDM'i etkiler",
                                   options=[1, 500, 1000, 2000, 5000], value=5000)
tohum = st.sidebar.number_input("Tohum (akışın rastgeleliği)", 0, 29, 0)
n_parca = st.sidebar.slider("İşlenecek parça sayısı", 21, k.PARCA_SAYISI - 1, k.PARCA_SAYISI - 1)
hiz = st.sidebar.slider("Hız: parça başına bekleme (saniye)", 0.0, 2.0, 0.3, 0.1)
ciz_her = st.sidebar.slider("Grafikleri her kaç parçada bir yenile", 1, 10, 1,
                            help="Bilgisayar yavaşsa artırın; hesap her parçada yapılır.")
st.sidebar.divider()
c1, c2 = st.sidebar.columns(2)
baslat = c1.button("▶ Başlat", type="primary", width="stretch")
sifirla = c2.button("↺ Sıfırla", width="stretch")
st.sidebar.caption("Çalışırken durdurmak için sağ üstteki **Stop** düğmesini kullanın; "
                   "o ana kadarki sonuçlar ekranda kalır.")

if sifirla:
    st.session_state.pop("iz", None)

# --------------------------------------------------------------------------------------------- #
# Başlık ve sekmeler
# --------------------------------------------------------------------------------------------- #
st.title("📡 Etiketsiz Erken Kayma Uyarısı — İzleme Paneli")
st.caption("Görsel veri akışında, etiketler gelmeden önce dağılım kaymasını yakalayan yöntemin canlı gösterimi. "
           "ResNet-18 gömmeleri + MMD (etiket kullanmaz) ↔ gecikmeli etiketle çalışan DDM.")
sekme_canli, sekme_kiyas, sekme_nasil = st.tabs(["🔴 Canlı izleme", "📊 Kıyaslama sonuçları", "ℹ️ Nasıl çalışır"])

# --------------------------------------------------------------------------------------------- #
# 1) Canlı izleme
# --------------------------------------------------------------------------------------------- #
with sekme_canli:
    if not k.veri_var_mi():
        st.error("Veri bulunamadı: `data/cifar10_cd/resnet18_train_features.npy` ve `data/raw/cifar-10-batches-py` "
                 "gerekli. Önce `python scripts/run_week07_drift_experiment.py --seeds 1` çalıştırın.")
        st.stop()
    X, y_cok, goruntu, sinif_adlari = veri()

    m = st.columns(6)
    ph_metrik = [c.empty() for c in m]
    ph_olay = st.empty()
    st.markdown("##### Akıştan örnek görseller (güncel parça)")
    ph_gorsel = st.empty()
    st.markdown("##### Dağılım farkı skoru — etiket kullanmadan, yalnız görsellerin derin temsilinden")
    ph_mmd = st.empty()
    st.markdown("##### Alarm zaman çizelgesi (kesikli çizgiler: gerçek kayma anları)")
    ph_alarm = st.empty()
    sol, sag = st.columns(2)
    sol.markdown("##### Bölge oranları (bölge-ADWIN'in izlediği sinyal)")
    ph_bolge = sol.empty()
    sag.markdown(f"##### Gecikmeli etiketli sınıflandırıcı (DDM'in izlediği)")
    ph_dog = sag.empty()
    st.markdown("##### Özet: her gerçek kaymayı kim, ne kadar sonra yakaladı?")
    ph_ozet = st.empty()
    with st.expander("Olay günlüğü", expanded=False):
        ph_gunluk = st.empty()

    def ciz(iz, r, rng):
        etiketli = len(iz.alarmlar["DDM (etiketli)"])
        ph_metrik[0].metric("Parça", f"{r['parca']} / {n_parca}")
        ph_metrik[1].metric("MMD²", f"{r['mmd2']:.4f}")
        ph_metrik[2].metric("p-değeri", f"{r['p']:.3f}", "alarm" if r["perm_alarm"] else None, delta_color="inverse")
        ph_metrik[3].metric("Etiketi bekleyen örnek", f"{r['bekleyen_etiket']:,}".replace(",", "."))
        ph_metrik[4].metric("Etiketsiz alarm", help="MMD-permütasyon / bölge-ADWIN", value=
                            f"{len(iz.alarmlar['MMD-permütasyon'])} / {len(iz.alarmlar['Bölge-ADWIN'])}")
        ph_metrik[5].metric("Etiketli DDM alarmı", etiketli)
        son = [o for o in iz.olaylar if o["parca"] == r["parca"]]
        if son:
            metin = "  ·  ".join(f"**{o['olay']}** ({o['ayrinti']})" for o in son)
            (ph_olay.error if any("alarm" in o["olay"] for o in son) else ph_olay.info)(f"Parça {r['parca']}: {metin}")
        secim = rng.choice(len(r["indeksler"]), 8, replace=False)
        with ph_gorsel.container():
            kol = st.columns(8)
            for c, i in zip(kol, secim):
                j = r["indeksler"][i]
                c.image(goruntu[j], width="stretch",
                        caption=f"{sinif_adlari[y_cok[j]]} · {'pozitif' if r['ikili'][i] else 'negatif'}")
        ph_mmd.altair_chart(grafik_mmd(iz.kayit, n_parca), width="stretch")
        ph_alarm.altair_chart(grafik_alarmlar(iz.alarmlar, n_parca), width="stretch")
        ph_bolge.altair_chart(grafik_bolge(r["oran_ref"], r["oran_guncel"]), width="stretch")
        ph_dog.altair_chart(grafik_dogruluk(iz.kayit, n_parca), width="stretch")
        ph_ozet.dataframe(ozet_tablosu(iz, bitti=iz.c >= n_parca or iz.bitti), hide_index=True, width="stretch")
        ph_gunluk.dataframe(pd.DataFrame(iz.olaylar[::-1]), hide_index=True, width="stretch")

    if baslat:
        st.session_state["iz"] = k.Izleyici(X, y_cok, senaryo=senaryo, tohum=int(tohum), gecikme=int(gecikme))
        st.session_state["ayar"] = dict(senaryo=senaryo, gecikme=gecikme, tohum=int(tohum))
        iz = st.session_state["iz"]
        rng = np.random.default_rng(int(tohum))
        while iz.c < n_parca:
            r = iz.adim()
            if r["parca"] % ciz_her == 0 or iz.c >= n_parca or r["gercek_kayma"]:
                ciz(iz, r, rng)
            time.sleep(hiz)
        st.success(f"Akış tamamlandı: {n_parca} parça. Ayarları değiştirip yeniden başlatabilirsiniz.")
    elif "iz" in st.session_state and st.session_state["iz"].kayit:
        iz = st.session_state["iz"]
        a = st.session_state["ayar"]
        st.caption(f"Son çalıştırma: senaryo **{a['senaryo']}**, L = **{a['gecikme']}**, tohum **{a['tohum']}** "
                   f"({iz.c} parça işlendi).")
        ciz(iz, iz.kayit[-1], np.random.default_rng(a["tohum"]))
    else:
        ph_olay.info("Soldan senaryo ve etiket gecikmesini seçip **▶ Başlat**'a basın.")

# --------------------------------------------------------------------------------------------- #
# 2) Kıyaslama sonuçları (sonuç dosyalarından)
# --------------------------------------------------------------------------------------------- #
with sekme_kiyas:
    lt = os.path.join(SONUC, "week11", "leadtime_ozet.csv")
    if os.path.exists(lt):
        st.subheader("S1 · Etiketsiz uyarı etiketli dedektörlerden ne kadar önce? (30 tohum, prior)")
        d = pd.read_csv(lt)
        secili = st.multiselect("Etiketli dedektörler", sorted(d.moa.unique()), default=sorted(d.moa.unique()))
        d = d[d.moa.isin(secili)]
        renkler = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2"]
        sc = alt.Scale(domain=sorted(d.moa.unique()), range=renkler[:d.moa.nunique()])
        x = alt.X("L:O", title="Etiket gecikmesi L (örnek)", axis=alt.Axis(labelAngle=0))
        taban = alt.Chart(d).encode(x=x, color=alt.Color("moa:N", scale=sc, title="Etiketli"))
        grafik = (taban.mark_line(point=True).encode(
            y=alt.Y("ort:Q", title="Öne geçme (parça)"),
            tooltip=[alt.Tooltip("moa:N", title="Dedektör"), "L:O", alt.Tooltip("ort:Q", format=".2f", title="ort."),
                     alt.Tooltip("alt:Q", format=".2f", title="%95 GA alt"),
                     alt.Tooltip("ust:Q", format=".2f", title="%95 GA üst"), alt.Tooltip("n:Q", title="kayma")])
                  + taban.mark_errorbar().encode(y=alt.Y("alt:Q", title="Öne geçme (parça)"), y2="ust:Q")
                  + alt.Chart(pd.DataFrame({"y": [0]})).mark_rule(color="#888").encode(y="y:Q"))
        st.altair_chart(grafik.properties(height=320), width="stretch")
        st.caption("Pozitif değer: etiketsiz MMD-permütasyon uyarısı önce gelir. Hata çubukları kayma olayı başına "
                   "%95 güven aralığı. Kaynak: hocanın sunucusu, S1.")
    try:
        sys.path.insert(0, os.path.join(k.KOD, "scripts"))
        import deney_envanteri as env
        sayfa = st.cache_data(env.hoca_sayfalari)()
    except Exception as e:  # sonuç dosyaları yoksa sekme yine açılır
        sayfa = {}
        st.info(f"Sunucu sonuçları okunamadı ({e}).")
    if sayfa:
        st.subheader("S2 · 13 etiketsiz rakip, 5 akış, 30 tohum (F1)")
        st.dataframe(sayfa["S2_Rakipler_30tohum"], hide_index=True, width="stretch")
        for baslik, ad in [("S4 · Görüntü kaymalarında tespit oranı (n = 1000, 100 tekrar)", "S4_FailingLoudly_100"),
                           ("S3 · Ham piksel ablasyonu (30 tohum)", "S3_Ablasyon_30tohum"),
                           ("S5 · PUDD kendi akışında (100 bölüm)", "S5_PUDD_100bolum"),
                           ("S6 · Çevrimiçi MMD dahil, 5 akış F1 (10 tohum)", "S6_Cevrimici_10tohum")]:
            st.subheader(baslik)
            st.dataframe(sayfa[ad], hide_index=True, width="stretch")
    t7 = os.path.join(SONUC, "week11", "pudd_gecikmeli_ozet.csv")
    if os.path.exists(t7):
        st.subheader("T7 · Etiketli PUDD'ye etiket gecikmesi (30 bölüm)")
        st.dataframe(pd.read_csv(t7)[["L", "bolum", "ort_dogruluk", "toplam_alarm", "mdt_parca_kaydirilmis"]]
                     .rename(columns={"ort_dogruluk": "canlı doğruluk", "toplam_alarm": "alarm",
                                      "mdt_parca_kaydirilmis": "tespit gecikmesi (parça)"}),
                     hide_index=True, width="stretch")
        st.caption("PUDD'nin tepkisi tam L/500 parça gecikir; L = 5000'de doğruluk 0.78 → 0.72.")

# --------------------------------------------------------------------------------------------- #
# 3) Nasıl çalışır
# --------------------------------------------------------------------------------------------- #
with sekme_nasil:
    st.markdown("""
**Sorun.** Akan görsel veride sınıflandırıcının doğruluğu veri dağılımı değişince düşer. DDM gibi yaygın
dedektörler sınıflandırıcı *hatasını* izler; bu yüzden doğru etiketi beklemek zorundadır. İnsan doğrulaması
gereken uygulamalarda etiketler binlerce örnek gecikmeyle gelir (paneldeki **L**).

**Yöntem (etiket kullanmaz).**
1. Her görsel, ImageNet'te eğitilmiş ve **dondurulmuş ResNet-18** ile 512 boyutlu bir gömmeye çevrilir.
2. Akış 500 görsellik **parçalara** bölünür; ilk parça **referans** olur.
3. **MMD-permütasyon:** Referans ile güncel parça arasındaki MMD² (RBF çekirdeği) hesaplanır; 200 permütasyonla
   p-değeri bulunur, **p < 0.01 ise alarm** ve referans yenilenir.
4. **Bölge-ADWIN:** Referans gömmeleri K-Means ile 10 bölgeye ayrılır; her bölgeye düşen örnek oranı ayrı bir
   ADWIN ile izlenir (paneldeki bölge oranları grafiği). Herhangi bir bölgede değişim olursa alarm.

**Karşılaştırma (etiketli).** Aynı gömmeler üzerinde çevrimiçi lojistik regresyon; gerçek etiket **L örnek sonra**
gelir, hatası DDM'e verilir. L büyüdükçe DDM'in alarmı o kadar gecikir.

**Senaryolar.**
- **prior:** İlgilenilen sınıflar değişir ve parçadaki oranları da değişir → görsellerin dağılımı P(X) değişir →
  etiketsiz yöntem kaymayı **etiketlerden önce** yakalar.
- **concept:** Parçalar sınıf dengeli kalır, yalnızca hangi sınıfın "pozitif" sayıldığı değişir → P(X) aynı →
  etiketsiz yöntem **kör kalır** (beklenen; yöntemin sınırı). Bu kaymayı yalnızca etiketli DDM görebilir.

**Okuma rehberi.** Kesikli dikey çizgiler gerçek kayma anlarıdır (parça 20, 40, 60, 80). Alarm zaman çizelgesinde
mavi/turuncu işaretler etiketsiz, yeşil işaretler etiketli alarmlardır. Özet tablosu her kayma için ilk alarmın
kaç parça sonra geldiğini gösterir.
""")
    st.caption("BLM403 Araştırma Problemleri · Hafta 12 · kod: panel/app.py, panel/cekirdek.py")
