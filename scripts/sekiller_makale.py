# -*- coding: utf-8 -*-
"""
Makale / dönem raporu / sunum için akademik figürler (Hafta 13)
===============================================================
Çıktı: raporlar/sekiller/sekilNN_*.{png,pdf}  (300 dpi PNG + vektörel PDF)
Bütün sayılar sonuç dosyalarından okunur; elle girilmiş sonuç yoktur.
  - results/hoca_sunucu/hoca_30tohum/   (S1 lead time, S2 rakipler, S3 ablasyon, S4 Failing Loudly)
  - Sekil 3, 5, 9: panel çekirdeği ile tek bir gerçek akış (prior, tohum 0, L = 5000) koşulur

Çalıştırma (kod/ klasöründe):  .venv\\Scripts\\python.exe scripts\\sekiller_makale.py [--sadece 1,4,7]
"""
import argparse
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch
from matplotlib.lines import Line2D

KOD = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
H30 = os.path.join(KOD, "results", "hoca_sunucu", "hoca_30tohum")
CIKTI = os.path.join(os.path.dirname(KOD), "raporlar", "sekiller")
sys.path.insert(0, KOD)

# Renkler (Okabe–Ito, renk körlüğüne dayanıklı). Renk varlığı izler: bizim yöntem hep mavi, etiketli hep turuncu.
MAVI, TURUNCU, YESIL, MOR = "#0072B2", "#D55E00", "#009E73", "#CC79A7"
GRI, KOYU, ACIK = "#8A8A8A", "#2B2B2B", "#E9EEF3"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8, "axes.titlesize": 9, "axes.labelsize": 8,
    "axes.edgecolor": "#888888", "axes.linewidth": 0.6, "xtick.color": "#444444", "ytick.color": "#444444",
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
    "grid.color": "#E5E5E5", "grid.linewidth": 0.5, "savefig.bbox": "tight", "savefig.pad_inches": 0.03,
    "pdf.fonttype": 42, "axes.axisbelow": True,
})
TEK, CIFT = 3.5, 7.16  # IEEE tek / çift sütun genişliği (inç)


def kaydet(fig, ad):
    os.makedirs(CIKTI, exist_ok=True)
    for uz in ("png", "pdf"):
        fig.savefig(os.path.join(CIKTI, f"{ad}.{uz}"), dpi=300)
    plt.close(fig)
    print("  ->", ad)


def kutu(ax, x, y, w, h, metin, renk=ACIK, kenar="#5A6B7B", yazi=KOYU, kalin=False, boyut=7.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01,rounding_size=0.02",
                                fc=renk, ec=kenar, lw=0.8))
    ax.text(x + w / 2, y + h / 2, metin, ha="center", va="center", fontsize=boyut, color=yazi,
            fontweight="bold" if kalin else "normal", linespacing=1.25)


def ok(ax, x1, y1, x2, y2, renk="#5A6B7B", stil="-|>", ls="-"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=stil, mutation_scale=9, color=renk,
                                 lw=0.9, linestyle=ls, shrinkA=1, shrinkB=1))


# ----------------------------------------------------------------------------------------------- #
# Şekil 1 — Yöntem akışı: etiketsiz yol ve gecikmeli etiketli yol
# ----------------------------------------------------------------------------------------------- #
def sekil1():
    fig, ax = plt.subplots(figsize=(CIFT, 2.75))
    ax.set_xlim(0, 13); ax.set_ylim(0, 4.3); ax.axis("off")
    B = 6.6
    for i in range(4):
        ax.add_patch(FancyBboxPatch((0.15 + i * 0.13, 1.75 + i * 0.13), 0.6, 0.6,
                                    boxstyle="round,pad=0,rounding_size=0.03", fc="#DCE6F0", ec="#5A6B7B", lw=0.6))
    ax.text(0.65, 1.6, "Görsel akış\n(500 görsellik\nparçalar)", ha="center", va="top", fontsize=B)
    ax.text(1.7, 4.05, "ETİKETSİZ YOL (bizim yöntem)", fontsize=7.5, color=MAVI, fontweight="bold")
    kutu(ax, 1.7, 2.75, 1.75, 0.95, "ResNet-18\n(ImageNet,\ndonuk)", boyut=B)
    kutu(ax, 3.8, 2.75, 1.55, 0.95, "512 boyutlu\ngömme\nvektörleri", boyut=B)
    kutu(ax, 5.75, 3.25, 2.95, 0.75, "MMD² + permütasyon testi\n(RBF çekirdek, α = 0.01)",
         renk="#D6E9F8", kenar=MAVI, boyut=B)
    kutu(ax, 5.75, 2.4, 2.95, 0.75, "Bölge-ADWIN\n(K-Means, K = 10)",
         renk="#D6F0E8", kenar=YESIL, boyut=B)
    kutu(ax, 9.15, 2.75, 1.4, 0.95, "ERKEN\nUYARI", renk=MAVI, kenar=MAVI, yazi="white", kalin=True, boyut=8)
    ok(ax, 1.2, 2.3, 1.7, 3.2); ok(ax, 3.45, 3.22, 3.8, 3.22)
    ok(ax, 5.35, 3.35, 5.75, 3.6); ok(ax, 5.35, 3.1, 5.75, 2.8)
    ok(ax, 8.7, 3.6, 9.15, 3.4, renk=MAVI); ok(ax, 8.7, 2.8, 9.15, 3.05, renk=YESIL)
    ax.text(1.7, 1.55, "ETİKETLİ YOL (karşılaştırma: MOA'daki DDM, ADWIN, HDDM, …)", fontsize=7.5, color=TURUNCU,
            fontweight="bold")
    kutu(ax, 1.7, 0.3, 1.75, 0.95, "Çevrimiçi\nsınıflandırıcı\ntahmini", boyut=B)
    kutu(ax, 3.8, 0.3, 3.1, 0.95, "insan doğrulaması:\netiket L örnek SONRA\n(L = 1 … 5000)",
         renk="#FBE3D3", kenar=TURUNCU, boyut=B)
    kutu(ax, 7.25, 0.3, 1.45, 0.95, "hata oranı\n→ DDM", boyut=B)
    kutu(ax, 9.15, 0.3, 1.4, 0.95, "GEÇ\nALARM", renk=TURUNCU, kenar=TURUNCU, yazi="white", kalin=True, boyut=8)
    ok(ax, 1.2, 1.85, 1.7, 0.8); ok(ax, 3.45, 0.78, 3.8, 0.78); ok(ax, 6.9, 0.78, 7.25, 0.78)
    ok(ax, 8.7, 0.78, 9.15, 0.78, renk=TURUNCU)
    ok(ax, 10.85, 0.78, 10.85, 3.22, renk=KOYU, stil="<|-|>")
    ax.text(11.0, 2.0, "öne geçme\n(lead time):\nL = 5000'de\n4–10 parça", fontsize=B, va="center", ha="left")
    kaydet(fig, "sekil01_yontem_akisi")


# ----------------------------------------------------------------------------------------------- #
# Şekil 2 — ResNet-18'in iç yapısı ve gömmenin alındığı yer
# ----------------------------------------------------------------------------------------------- #
def sekil2():
    fig, ax = plt.subplots(figsize=(CIFT, 2.5))
    ax.set_xlim(0, 10.4); ax.set_ylim(0, 3.2); ax.axis("off")
    katmanlar = [  # (ad, ayrıntı, çıktı boyutu, kanal -> kutu yüksekliği)
        ("Girdi", "32×32×3\nyeniden\nboyut\n224×224", "", 3),
        ("conv1", "7×7, 64\nadım 2\n+ maxpool", "56×56×64", 64),
        ("layer1", "2 × artık\nblok\n3×3, 64", "56×56×64", 64),
        ("layer2", "2 × artık\nblok\n3×3, 128", "28×28×128", 128),
        ("layer3", "2 × artık\nblok\n3×3, 256", "14×14×256", 256),
        ("layer4", "2 × artık\nblok\n3×3, 512", "7×7×512", 512),
        ("GAP", "küresel\nortalama\nhavuzlama", "512", 512),
    ]
    x = 0.1
    for i, (ad, ayr, boy, k) in enumerate(katmanlar):
        h = 0.9 + 1.2 * np.log2(k) / 9
        renk = "#DCE6F0" if i < 6 else "#D6E9F8"
        kutu(ax, x, 1.75 - h / 2, 1.0, h, f"{ad}\n\n{ayr}", renk=renk, kenar=MAVI if i == 6 else "#5A6B7B", boyut=6.3)
        if boy:
            ax.text(x + 0.5, 1.75 - h / 2 - 0.12, boy, ha="center", va="top", fontsize=6.3, color="#555555")
        if i < len(katmanlar) - 1:
            ok(ax, x + 1.0, 1.75, x + 1.2, 1.75)
        x += 1.2
    # Gömme ve kesilen FC
    kutu(ax, x, 1.35, 1.05, 0.8, "GÖMME\nz ∈ ℝ⁵¹²", renk=MAVI, kenar=MAVI, yazi="white", kalin=True)
    ok(ax, x - 0.2, 1.75, x, 1.75, renk=MAVI)
    kutu(ax, x + 0.05, 2.45, 0.95, 0.55, "FC 1000\n(atıldı)", renk="#F3F3F3", kenar="#BBBBBB", yazi="#999999", boyut=6.3)
    ax.plot([x + 0.12, x + 0.93], [2.5, 2.95], color="#BBBBBB", lw=0.8)
    ax.text(5.2, 0.05, "Ağırlıklar ImageNet ile önceden eğitilmiş ve DONDURULMUŞ; akış sırasında hiçbir etiket kullanılmaz. "
            "\nHer görsel tek bir 512 boyutlu vektöre dönüşür.", ha="center", fontsize=7, color="#444444")
    # Artık blok iç çizimi
    ax.text(1.4, 3.08, "artık blok:  x → [3×3 conv → BN → ReLU → 3×3 conv → BN] + x → ReLU",
            fontsize=6.8, color="#444444")
    kaydet(fig, "sekil02_resnet18_ic_yapi")


# ----------------------------------------------------------------------------------------------- #
# Panel çekirdeğiyle gerçek bir akış (Şekil 3, 5, 9)
# ----------------------------------------------------------------------------------------------- #
_AKIS = {}


def akis_kos(senaryo="prior", tohum=0, gecikme=5000):
    anahtar = (senaryo, tohum, gecikme)
    if anahtar not in _AKIS:
        from panel import cekirdek as k
        if "veri" not in _AKIS:
            _AKIS["veri"] = k.veri_yukle()
        X, y, _, siniflar = _AKIS["veri"]
        iz = k.Izleyici(X, y, senaryo=senaryo, tohum=tohum, gecikme=gecikme)
        while not iz.bitti:
            iz.adim()
        _AKIS[anahtar] = iz
    return _AKIS[anahtar]


def sekil3():
    from panel import cekirdek as k
    iz = akis_kos()
    d = pd.DataFrame([{kk: v for kk, v in r.items() if kk not in ("oran_ref", "oran_guncel", "indeksler", "ikili")}
                      for r in iz.kayit])
    fig, (a1, a2, a3) = plt.subplots(3, 1, figsize=(CIFT, 3.6), sharex=True,
                                     gridspec_kw=dict(height_ratios=[1.3, 0.95, 1.0], hspace=0.12))
    for a in (a1, a2, a3):
        for kk in k.KAYMALAR:
            a.axvline(kk, color=GRI, lw=0.8, ls="--", zorder=0)
    a1.plot(d.parca, d.mmd2, color=MAVI, lw=1.4)
    al = d[d.perm_alarm]
    a1.scatter(al.parca, al.mmd2, s=22, color=MAVI, ec="white", lw=0.8, zorder=3)
    a1.set_ylabel("MMD²\n(referansa göre)"); a1.grid(axis="y")
    a1.text(k.KAYMALAR[0] + 0.4, a1.get_ylim()[1] * 0.92, "gerçek kayma", fontsize=6.5, color="#555555", va="top")
    # Alarm şeridi
    satir = {"MMD-permütasyon": (2, MAVI), "Bölge-ADWIN": (1, YESIL), "DDM (etiketli)": (0, TURUNCU)}
    for ad, (yy, renk) in satir.items():
        xs = np.array(iz.alarmlar[ad]) / k.PARCA
        a2.scatter(xs, np.full(len(xs), yy), marker="|", s=160, lw=2.2, color=renk)
    a2.set_yticks([2, 1, 0]); a2.set_yticklabels(["MMD-perm.", "Bölge-ADWIN", "DDM (L = 5000)"])
    a2.set_ylim(-1.1, 2.6); a2.tick_params(axis="y", length=0)
    a2.spines["left"].set_visible(False)
    # İlk kayma için öne geçme oku
    p1 = [v / k.PARCA for v in iz.alarmlar["MMD-permütasyon"] if v / k.PARCA >= 20][0]
    dd = [v / k.PARCA for v in iz.alarmlar["DDM (etiketli)"] if v / k.PARCA >= 20][0]
    a2.annotate("", xy=(dd, -0.7), xytext=(p1, -0.7), arrowprops=dict(arrowstyle="<|-|>", color=KOYU, lw=0.8))
    a2.plot([p1, p1], [-0.7, 2], color=MAVI, lw=0.5, ls=":"); a2.plot([dd, dd], [-0.7, 0], color=TURUNCU, lw=0.5, ls=":")
    a2.text(dd + 0.8, -0.7, f"öne geçme ≈ {dd - p1:.0f} parça", ha="left", va="center", fontsize=6.8)
    a3.plot(d.parca, d.ddm_dogruluk, color=TURUNCU, lw=1.2)
    a3.set_ylabel("sınıflandırıcı\ndoğruluğu"); a3.grid(axis="y")
    a3.set_xlabel("parça (her parça 500 görsel)")
    a3.set_xlim(0, len(d) + 1)
    a1.set_title("prior senaryosu, tohum 0, etiket gecikmesi L = 5000 örnek (10 parça)", loc="left", fontsize=8)
    kaydet(fig, "sekil03_gecikme_zaman_cizelgesi")


# ----------------------------------------------------------------------------------------------- #
# Şekil 4 — MMD² izi: ResNet gömmesi vs ham piksel (S3 ablasyonunun sezgisi)
# ----------------------------------------------------------------------------------------------- #
def sekil4():
    d = pd.read_csv(os.path.join(H30, "week07", "week07_chunk_scores.csv"))
    fig, axs = plt.subplots(2, 2, figsize=(CIFT, 2.8), sharex=True)
    for j, (uzay, ad) in enumerate([("resnet", "ResNet-18 gömmesi"), ("pixel", "Ham piksel")]):
        for i, (sen, sad) in enumerate([("prior", "prior: P(X) değişiyor"), ("concept", "concept: yalnız P(Y|X)")]):
            a = axs[i, j]
            g = d[(d.space == uzay) & (d.scenario == sen)]
            for kk in (20, 40, 60, 80):
                a.axvline(kk, color=GRI, lw=0.7, ls="--", zorder=0)
            a.plot(g.chunk, g.mmd_vs_chunk0, color=MAVI if uzay == "resnet" else GRI, lw=1.2)
            a.grid(axis="y")
            if i == 0:
                a.set_title(ad, fontsize=8.5, fontweight="bold")
            if j == 0:
                a.set_ylabel(f"{sad}\nMMD²", fontsize=7)
            if i == 1:
                a.set_xlabel("parça")
    fig.text(0.5, -0.04, "Her panelin kendi y ölçeği vardır (iki gösterim uzayında MMD² aynı ölçekte değildir). "
             "Kesikli çizgiler gerçek kaymalardır.", ha="center", fontsize=6.8, color="#555555")
    fig.tight_layout()
    kaydet(fig, "sekil04_mmd_izi_resnet_vs_piksel")


# ----------------------------------------------------------------------------------------------- #
# Şekil 5 — Gömme uzayında kayma: PCA ile 3B ve 2B
# ----------------------------------------------------------------------------------------------- #
def sekil5():
    """Gömme uzayında kayma: (a) 2B PCA saçılımı, (b) 3B yoğunluk farkı yüzeyi (kayma sonrası − referans)."""
    from scipy.stats import gaussian_kde
    from sklearn.decomposition import PCA
    iz = akis_kos()
    X = _AKIS["veri"][0]
    ref = np.vstack([X[iz.parcalar[c]["indices"]] for c in range(0, 20)])        # kaymadan önceki 20 parça
    sonra = np.vstack([X[iz.parcalar[c]["indices"]] for c in range(20, 40)])     # ilk kaymadan sonraki 20 parça
    pca = PCA(n_components=2, random_state=0).fit(np.vstack([ref, sonra]))
    Zr, Zs = pca.transform(ref), pca.transform(sonra)
    rng = np.random.default_rng(0)
    fig = plt.figure(figsize=(CIFT, 3.0))
    b = fig.add_subplot(1, 2, 1)
    for Z, ad, r in [(Zr, "kaymadan önce (parça 0–19)", GRI), (Zs, "kaymadan sonra (parça 20–39)", TURUNCU)]:
        sec = rng.choice(len(Z), 1500, replace=False)
        b.scatter(Z[sec, 0], Z[sec, 1], s=2.5, alpha=0.35, color=r, label=ad, rasterized=True)
        b.scatter(*Z.mean(0), s=80, marker="X", color=r, ec="white", lw=0.8, zorder=4)
    b.set_xlabel("PC1"); b.set_ylabel("PC2"); b.set_title("(a) Gömmeler, 2B PCA izdüşümü (X = ortalama)", fontsize=8)
    b.legend(markerscale=4, fontsize=6.6, loc="upper right")
    # Yoğunluk farkı
    lim = np.percentile(np.vstack([Zr, Zs]), [1, 99], axis=0)
    gx, gy = np.meshgrid(np.linspace(lim[0, 0], lim[1, 0], 70), np.linspace(lim[0, 1], lim[1, 1], 70))
    G = np.vstack([gx.ravel(), gy.ravel()])
    fark = (gaussian_kde(Zs[rng.choice(len(Zs), 4000, replace=False)].T)(G)
            - gaussian_kde(Zr[rng.choice(len(Zr), 4000, replace=False)].T)(G)).reshape(gx.shape)
    m = np.abs(fark).max()
    a = fig.add_subplot(1, 2, 2, projection="3d")
    a.plot_surface(gx, gy, fark, cmap="RdBu_r", vmin=-m, vmax=m, linewidth=0, antialiased=True, rstride=1, cstride=1)
    a.contour(gx, gy, fark, zdir="z", offset=-m * 1.4, levels=10, cmap="RdBu_r", vmin=-m, vmax=m, linewidths=0.6)
    a.set_zlim(-m * 1.4, m * 1.1)
    a.set_xlabel("PC1", labelpad=-6); a.set_ylabel("PC2", labelpad=-6); a.set_zlabel("yoğunluk farkı", labelpad=-6)
    a.tick_params(labelsize=5, pad=-2); a.view_init(elev=28, azim=-55)
    a.set_title("(b) Yoğunluk farkı: kayma sonrası − önce", fontsize=8)
    fig.text(0.5, -0.1, "prior senaryosu, tohum 0. Kırmızı tepeler: kaymadan sonra sıklaşan bölgeler (yeni ilgi sınıfları); "
             "mavi çukurlar: seyrekleşen bölgeler.\nTek tek noktalar iç içe görünse de dağılımın ağırlığı yer değiştiriyor; "
             "MMD² bu farkı tüm 512 boyutta ölçüyor (2B izdüşüm yalnızca görselleştirme içindir).",
             ha="center", fontsize=6.5, color="#555555")
    kaydet(fig, "sekil05_gomme_uzayi_3b_2b")


# ----------------------------------------------------------------------------------------------- #
# Şekil 6 — Öne geçme: 3B çubuk (sunum) + ısı haritası (makale için daha okunaklı)
# ----------------------------------------------------------------------------------------------- #
def lead_ozet():
    p = os.path.join(KOD, "results", "week11", "leadtime_ozet.csv")
    return pd.read_csv(p)


def sekil6():
    oz = lead_ozet()
    sira = ["ADWIN", "DDM", "EDDM", "HDDM_A", "HDDM_W", "RDDM", "STEPD"]
    Ls = sorted(oz.L.unique())
    M = oz.pivot(index="moa", columns="L", values="ort").loc[sira, Ls]
    # 3B çubuk
    fig = plt.figure(figsize=(CIFT * 0.62, 3.3))
    a = fig.add_subplot(projection="3d")
    cmap = plt.get_cmap("Blues")
    vmax = M.values.max()
    for i, moa in enumerate(sira):
        for j, L in enumerate(Ls):
            v = M.loc[moa, L]
            a.bar3d(len(Ls) - 1 - j, i, min(v, 0), 0.6, 0.6, abs(v), color=cmap(0.25 + 0.7 * max(v, 0) / vmax) if v >= 0 else "#F0B8A0",
                    edgecolor="white", linewidth=0.3, shade=True)
    a.set_xticks(np.arange(len(Ls)) + 0.3); a.set_xticklabels([f"L={L}" for L in Ls[::-1]], fontsize=6.5)
    a.set_yticks(np.arange(len(sira)) + 0.3); a.set_yticklabels(sira, fontsize=6.5)
    a.set_zlabel("öne geçme (parça)", fontsize=7)
    a.view_init(elev=26, azim=-62)
    a.set_title("Etiket gecikmesi arttıkça etiketsiz uyarının avantajı büyüyor (30 tohum)", fontsize=8)
    kaydet(fig, "sekil06a_leadtime_3b")
    # Isı haritası
    fig, a = plt.subplots(figsize=(TEK, 2.4))
    im = a.imshow(M.values, cmap="Blues", vmin=0, vmax=vmax, aspect="auto")
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            v = M.values[i, j]
            a.text(j, i, f"{v:+.2f}", ha="center", va="center", fontsize=6.8,
                   color="white" if v > vmax * 0.55 else KOYU)
    a.set_xticks(range(len(Ls))); a.set_xticklabels([f"{L}" for L in Ls])
    a.set_yticks(range(len(sira))); a.set_yticklabels(sira)
    a.set_xlabel("etiket gecikmesi L (örnek)"); a.tick_params(length=0)
    for s in a.spines.values():
        s.set_visible(False)
    cb = fig.colorbar(im, ax=a, fraction=0.05, pad=0.03); cb.set_label("öne geçme (parça)", fontsize=7)
    cb.outline.set_visible(False)
    kaydet(fig, "sekil06b_leadtime_isi_haritasi")


# ----------------------------------------------------------------------------------------------- #
# Şekil 7 — Failing Loudly: test gücü (100 tekrar), ResNet gömmesi vs ham piksel
# ----------------------------------------------------------------------------------------------- #
def sekil7():
    d = pd.read_csv(os.path.join(H30, "I_fl_aile_ozet.csv"))
    aile = {"gn": "Gauss gürültüsü", "img": "Görüntü dönüşümü", "ko": "Sınıf çıkarma", "cifar10.1": "CIFAR-10.1 (doğal)"}
    ns = ["10", "20", "50", "100", "200", "500", "1000"]
    fig, axs = plt.subplots(1, 4, figsize=(CIFT, 2.0), sharey=True)
    for a, (kod, ad) in zip(axs, aile.items()):
        for ded, renk, et in [("BİZİM MMD-permütasyon (ResNet-18)", MAVI, "MMD-perm. · ResNet-18"),
                              ("BİZİM MMD-permütasyon (ham piksel)", GRI, "MMD-perm. · ham piksel"),
                              ("alibi KSDrift (ResNet-18)", YESIL, "KS · ResNet-18"),
                              ("alibi LSDDDrift (ResNet-18)", MOR, "LSDD · ResNet-18")]:
            r = d[(d.aile == kod) & (d.dedektor == ded)]
            if r.empty:
                continue
            ls = "-" if "BİZİM" in ded else (0, (3, 1.5))
            a.plot(range(len(ns)), r[ns].values[0], color=renk, lw=1.5 if "BİZİM" in ded else 1.0, ls=ls,
                   marker="o", ms=2.8, label=et)
        a.set_title(ad, fontsize=7.5); a.set_xticks(range(len(ns))); a.set_xticklabels(ns, fontsize=6, rotation=45)
        a.set_ylim(0, 1.03); a.grid(axis="y")
        a.set_xlabel("örnek sayısı n", fontsize=7)
    axs[0].set_ylabel("tespit gücü")
    h, l = axs[0].get_legend_handles_labels()
    fig.tight_layout(w_pad=0.6, rect=(0, 0.1, 1, 1))
    fig.legend(h, l, loc="lower center", ncol=4, fontsize=6.8, handlelength=2.2)
    kaydet(fig, "sekil07_failing_loudly_guc")


# ----------------------------------------------------------------------------------------------- #
# Şekil 8 — Ablasyon (S3): yakalanan kayma oranı ve gecikme, 30 tohum
# ----------------------------------------------------------------------------------------------- #
def sekil8():
    s = pd.read_csv(os.path.join(H30, "week07", "week07_drift_summary.csv"), header=[0, 1], index_col=[0, 1, 2])
    satir = [("permutation", "MMD-permütasyon"), ("adwin_cluster", "Bölge-ADWIN")]
    fig, (a, b) = plt.subplots(1, 2, figsize=(TEK * 1.25, 1.9))
    gen = 0.36
    for i, (karar, ad) in enumerate(satir):
        for j, (uzay, renk, et) in enumerate([("resnet", MAVI, "ResNet-18 gömmesi"), ("pixel", GRI, "ham piksel")]):
            r = s.loc[("prior", uzay, karar)]
            oran, sd = r[("detected", "mean")] / 4, r[("detected", "std")] / 4
            x = i + (j - 0.5) * gen
            a.bar(x, oran, gen * 0.92, color=renk, label=et if i == 0 else None)
            a.errorbar(x, oran, sd, color=KOYU, lw=0.7, capsize=2)
            a.text(x, oran + sd + 0.03, f"%{oran * 100:.1f}".replace(".0", ""), ha="center", fontsize=6.3)
            gc = r[("mean_delay_chunks", "mean")]
            b.bar(x, gc, gen * 0.92, color=renk)
            b.text(x, gc + 0.2, f"{gc:.2f}", ha="center", fontsize=6.3)
    for ax_, yl, t in [(a, "yakalanan kayma oranı", "Tespit (4 kaymadan)"), (b, "ortalama gecikme (parça)", "Gecikme")]:
        ax_.set_xticks([0, 1]); ax_.set_xticklabels([x[1] for x in satir], fontsize=7)
        ax_.set_ylabel(yl); ax_.set_title(t, fontsize=8); ax_.grid(axis="y")
    a.set_ylim(0, 1.2); a.set_yticks([0, 0.5, 1])
    h, l = a.get_legend_handles_labels()
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    fig.legend(h, l, loc="upper center", ncol=2, fontsize=6.8)
    kaydet(fig, "sekil08_ablasyon_resnet_vs_piksel")


# ----------------------------------------------------------------------------------------------- #
# Şekil 9 — Bölge oranları: kayma öncesi ve sonrası (bölge-ADWIN'in gördüğü sinyal)
# ----------------------------------------------------------------------------------------------- #
def sekil9():
    iz = akis_kos()
    once = iz.kayit[18]; sonra = iz.kayit[20]          # kayit[0] = parça 1
    K = len(once["oran_ref"])
    x = np.arange(K)
    fig, a = plt.subplots(figsize=(TEK, 1.9))
    w = 0.27
    a.bar(x - w, once["oran_ref"], w * 0.95, color=GRI, label="referans (parça 0)")
    a.bar(x, once["oran_guncel"], w * 0.95, color=MAVI, label=f"parça {once['parca']} (kaymadan önce)")
    a.bar(x + w, sonra["oran_guncel"], w * 0.95, color=TURUNCU, label=f"parça {sonra['parca']} (kayma anı)")
    a.set_xticks(x); a.set_xticklabels([f"B{i + 1}" for i in x], fontsize=6.5)
    a.set_xlabel("K-Means bölgesi (gömme uzayında, K = 10)"); a.set_ylabel("parçadaki oran")
    a.legend(fontsize=6.3, loc="upper right"); a.grid(axis="y")
    kaydet(fig, "sekil09_bolge_oranlari")


# ----------------------------------------------------------------------------------------------- #
# Şekil 10 — S2: 13 etiketsiz rakip, 5 akış ortalama F1 (30 tohum)
# ----------------------------------------------------------------------------------------------- #
def sekil10():
    satirlar = []
    for f in ("E_alibi_ozet.csv", "F_frouros_ozet.csv", "G_menelaus_ozet.csv", "H_d3_ozet.csv"):
        d = pd.read_csv(os.path.join(H30, f), header=[0, 1], index_col=[0, 1])
        f1 = d[("f1", "mean")].rename("f1").reset_index()
        f1.columns = ["akis", "dedektor", "f1"]
        if f != "E_alibi_ozet.csv":
            f1 = f1[~f1.dedektor.str.startswith("BİZİM")]
        satirlar.append(f1)
    d = pd.concat(satirlar)
    ort = d.groupby("dedektor").f1.agg(["mean", "count"])
    ort = ort[ort["count"] == 5]["mean"].sort_values()
    adlar = [s.replace("BİZİM MMD-permutasyon", "BİZİM MMD-permütasyon").replace("BİZİM MMD-ADWIN-bolge", "BİZİM bölge-ADWIN")
             for s in ort.index]
    fig, a = plt.subplots(figsize=(TEK, 3.0))
    renk = [MAVI if s.startswith("BİZİM") else "#B9C2CC" for s in adlar]
    a.barh(range(len(ort)), ort.values, color=renk, height=0.7)
    for i, v in enumerate(ort.values):
        a.text(v + 0.01, i, f"{v:.3f}", va="center", fontsize=6.3)
    a.set_yticks(range(len(ort))); a.set_yticklabels(adlar, fontsize=6.5)
    for t, s in zip(a.get_yticklabels(), adlar):
        if s.startswith("BİZİM"):
            t.set_fontweight("bold")
    a.set_xlim(0, 0.85); a.set_xlabel("F1 (5 akış ortalaması, 30 tohum)"); a.grid(axis="x")
    a.tick_params(axis="y", length=0)
    kaydet(fig, "sekil10_rakipler_f1")


# ----------------------------------------------------------------------------------------------- #
# Şekil 11 — E2: C2ST ile MMD-permütasyon (prior tespit oranı, gecikme, concept'te alarm)
# ----------------------------------------------------------------------------------------------- #
def sekil11():
    d = pd.read_csv(os.path.join(KOD, "results", "week13", "c2st_kosular.csv"))
    d["oran"] = d.detected / 4
    sira = [("MMD-permütasyon", MAVI), ("C2ST (lojistik)", GRI), ("C2ST (MLP)", MOR)]
    olc = [("prior", "oran", "Tespit oranı (prior)", "yakalanan kayma oranı"),
           ("prior", "mean_delay_chunks", "Gecikme (prior)", "parça"),
           ("concept", "total_alarms", "Alarm / koşu (concept)", "alarm sayısı (hepsi yanlış)")]
    fig, axs = plt.subplots(1, 3, figsize=(CIFT, 2.0))
    for a, (sen, kol, baslik, yl) in zip(axs, olc):
        for i, (ad, renk) in enumerate(sira):
            x = d[(d.senaryo == sen) & (d.dedektor == ad)][kol].dropna()
            m = x.mean()
            h = 1.96 * x.std(ddof=1) / np.sqrt(len(x)) if len(x) > 1 else 0
            a.bar(i, m, 0.62, color=renk)
            a.errorbar(i, m, h, color=KOYU, lw=0.7, capsize=2)
            a.text(i, m + h, (f"%{m * 100:.1f}" if kol == "oran" else f"{m:.2f}"), ha="center", va="bottom",
                   fontsize=6.3, bbox=dict(boxstyle="square,pad=0.15", fc="white", ec="none"))
        a.set_xticks(range(3)); a.set_xticklabels([s[0].replace("MMD-permütasyon", "MMD-perm.") for s in sira], fontsize=6.5)
        a.set_title(baslik, fontsize=8); a.set_ylabel(yl, fontsize=7); a.grid(axis="y")
    axs[0].set_ylim(0, 1.15)
    for a in axs[1:]:
        a.set_ylim(0, a.get_ylim()[1] * 1.18)
    fig.text(0.5, -0.06, f"{d.tohum.nunique()} tohum; hata çubukları %95 GA. Aynı gömmeler, α = 0.01, alarmdan sonra referans "
             "yenileme. Gecikme: kayma parçasından ilk alarma.", ha="center", fontsize=6.6, color="#555555")
    fig.tight_layout()
    kaydet(fig, "sekil11_c2st_karsilastirma")


# ----------------------------------------------------------------------------------------------- #
# Şekil 12 — Kavramsal hikâye: gerçek akış (prior, tohum 0, L = 5000), gerçek CIFAR-10 görüntüleri
# (raporlar/siu2027/gorseller/sekil7_kavramsal_hikaye'nin veriye bağlı sürümü — Hafta 14 / A4)
# ----------------------------------------------------------------------------------------------- #
TR_SINIF = {"airplane": "uçak", "automobile": "otomobil", "bird": "kuş", "cat": "kedi", "deer": "geyik",
            "dog": "köpek", "frog": "kurbağa", "horse": "at", "ship": "gemi", "truck": "kamyon"}


def _cifar_ornek(sinif_no, adet, tohum=0):
    import pickle
    yol = os.path.join(KOD, "data", "raw", "cifar-10-batches-py", "data_batch_1")
    with open(yol, "rb") as f:
        b = pickle.load(f, encoding="bytes")
    X = b[b"data"].reshape(-1, 3, 32, 32).transpose(0, 2, 3, 1)
    y = np.array(b[b"labels"])
    aday = np.where(y == sinif_no)[0]
    # okunaklı örnek: parlaklığı orta, kontrastı yüksek olanlardan sırayla (tohum = sıra)
    parlak, kontrast = X[aday].mean(axis=(1, 2, 3)), X[aday].std(axis=(1, 2, 3))
    uygun = aday[(parlak > 80) & (parlak < 170)]
    uygun = uygun[np.argsort(-X[uygun].std(axis=(1, 2, 3)))]
    return X[uygun[tohum:tohum + adet]]


def sekil12():
    iz = akis_kos()
    _, _, _, siniflar = _AKIS["veri"]
    kayma = 20
    once = sorted(iz.parcalar[kayma - 1]["positive_classes"]); sonra = sorted(iz.parcalar[kayma]["positive_classes"])
    cikan, giren = sorted(set(once) - set(sonra))[0], sorted(set(sonra) - set(once))[0]
    d = pd.DataFrame([{k: r[k] for k in ("parca", "perm_alarm", "ddm_alarm")} for r in iz.kayit])
    t_biz = int(d[(d.parca >= kayma) & d.perm_alarm].parca.min())
    t_ddm = int(d[(d.parca >= kayma) & d.ddm_alarm].parca.min())
    ad = lambda c: TR_SINIF[siniflar[c]]

    fig = plt.figure(figsize=(CIFT, 2.9))
    # üst: görüntü şeridi (ilgi sınıflarından gerçek örnekler)
    gorsel = [(c, False) for c in once] + [(c, True) for c in sonra]
    for i, (c, sonrasi) in enumerate(gorsel):
        ax = fig.add_axes([0.06 + i * 0.075 + (0.08 if sonrasi else 0), 0.70, 0.065, 0.22])
        ax.imshow(_cifar_ornek(c, 1, tohum=i)[0], interpolation="nearest")
        ax.set_xticks([]); ax.set_yticks([])
        renk = TURUNCU if (sonrasi and c == giren) else (GRI if (not sonrasi and c == cikan) else MAVI)
        for sp in ax.spines.values():
            sp.set_visible(True); sp.set_color(renk); sp.set_linewidth(1.6)
        ax.set_title(ad(c), fontsize=7, pad=2, color=renk if renk != MAVI else KOYU)
    fig.text(0.06 + 1.5 * 0.075 + 0.03, 0.955, f"Parça 0–{kayma - 1}: ilgi sınıfları (%60)", ha="center", fontsize=7.5)
    fig.text(0.06 + 4.5 * 0.075 + 0.11, 0.955, f"Parça {kayma}'den sonra", ha="center", fontsize=7.5)
    fig.add_artist(Line2D([0.33, 0.33], [0.66, 0.98], color=TURUNCU, lw=1.0, ls="--", transform=fig.transFigure))
    fig.text(0.62, 0.81, f"Kayma (parça {kayma}): {ad(cikan)} → {ad(giren)}\nİlgi kümesi değişti, girdi dağılımı P(X) de değişti",
             fontsize=7.5, va="center", color=KOYU)

    # alt: iki şerit (zaman ekseni parça cinsinden)
    a = fig.add_axes([0.06, 0.10, 0.92, 0.48])
    x0, x1 = kayma - 10, t_ddm + 6
    a.set_xlim(x0, x1); a.set_ylim(0, 2.2); a.set_yticks([])
    for sp in ("left", "top", "right"):
        a.spines[sp].set_visible(False)
    a.set_xlabel("Parça (500 görsel)")
    a.axvline(kayma, color=TURUNCU, lw=1.0, ls="--")
    # etiketli şerit
    y1 = 1.35
    a.add_patch(FancyBboxPatch((x0 + 0.2, y1), kayma - x0 - 0.4, 0.55, boxstyle="round,pad=0,rounding_size=0.15",
                               fc=ACIK, ec="#5A6B7B", lw=0.7))
    a.text((x0 + kayma) / 2, y1 + 0.27, "Normal çalışma", ha="center", va="center", fontsize=7)
    a.add_patch(FancyBboxPatch((kayma + 0.2, y1), t_ddm - kayma - 0.4, 0.55, boxstyle="round,pad=0,rounding_size=0.15",
                               fc="#FBE3D6", ec=TURUNCU, lw=0.7, hatch="////"))
    a.text((kayma + t_ddm) / 2, y1 + 0.27, "Sessiz bozulma (etiketler gecikmeli)",
           ha="center", va="center", fontsize=7, bbox=dict(fc="white", ec="none", pad=1))
    a.plot([t_ddm], [y1 + 0.27], marker="X", ms=9, color=TURUNCU, mec="white", mew=0.6)
    a.text(t_ddm + 0.6, y1 + 0.27, f"DDM alarmı\n(parça {t_ddm})", fontsize=7, va="center", color=TURUNCU, fontweight="bold")
    a.text(x0 + 0.2, y1 + 0.68, "Etiketli izleme (DDM, L = 5000)", fontsize=7.5, color=TURUNCU, fontweight="bold")
    # etiketsiz şerit
    y2 = 0.35
    a.add_patch(FancyBboxPatch((x0 + 0.2, y2), kayma - x0 - 0.4, 0.55, boxstyle="round,pad=0,rounding_size=0.15",
                               fc=ACIK, ec="#5A6B7B", lw=0.7))
    a.text((x0 + kayma) / 2, y2 + 0.27, "Referans pencere izleniyor", ha="center", va="center", fontsize=7)
    a.plot([t_biz + 0.5], [y2 + 0.27], marker="*", ms=12, color=MAVI, mec="white", mew=0.6)
    a.text(t_biz + 1.1, y2 + 0.27, f"Etiketsiz uyarı (parça {t_biz}): etiket beklemeden", fontsize=7, va="center",
           color=MAVI, fontweight="bold")
    a.text(x0 + 0.2, y2 + 0.68, "Önerilen: ResNet-18 + MMD²", fontsize=7.5, color=MAVI, fontweight="bold")
    # kazanılan süre
    a.add_patch(FancyArrowPatch((t_biz + 0.5, 1.12), (t_ddm, 1.12), arrowstyle="<|-|>", mutation_scale=8, color=KOYU, lw=0.9))
    a.text((t_biz + t_ddm) / 2 + 0.25, 1.17, f"kazanılan süre: {t_ddm - t_biz} parça ≈ {(t_ddm - t_biz) * 500} örnek",
           ha="center", va="bottom", fontsize=7, color=KOYU, bbox=dict(fc="white", ec="none", pad=0.5))
    fig.text(0.5, -0.07, "Gerçek akış: prior, tohum 0, L = 5000. 30 tohum ortalamasında öne geçme L = 5000'de 4.2–10.0 parça "
             "(dedektöre göre). Görüntüler CIFAR-10'dan ilgili sınıfların örnekleridir.", ha="center", fontsize=6.6,
             color="#555555")
    kaydet(fig, "sekil12_kavramsal_hikaye")


# ----------------------------------------------------------------------------------------------- #
# Şekil 13 — Dış kütüphanelerle kıyas: başarı–süre dengesi ve akış bazında F1 (S2, 30 tohum)
# (raporlar/siu2027/gorseller/sekil5_dis_kiyaslama_tradeoff'un veriye bağlı sürümü — Hafta 14 / A4)
# ----------------------------------------------------------------------------------------------- #
def sekil13():
    r = []
    for f in ("E_alibi_ozet.csv", "F_frouros_ozet.csv", "G_menelaus_ozet.csv", "H_d3_ozet.csv"):
        d = pd.read_csv(os.path.join(H30, f), header=[0, 1], index_col=[0, 1])
        x = d[[("f1", "mean"), ("sure_s", "mean")]].copy(); x.columns = ["f1", "sure"]
        x = x.reset_index(); x.columns = ["akis", "ded", "f1", "sure"]
        if f != "E_alibi_ozet.csv":
            x = x[~x.ded.str.startswith("BİZİM")]
        r.append(x)
    d = pd.concat(r)
    d["ded"] = (d.ded.str.replace("BİZİM MMD-permutasyon", "Bizim: MMD-permütasyon")
                .str.replace("BİZİM MMD-ADWIN-bolge", "Bizim: bölge-ADWIN"))
    akislar = ["prior", "owdsg_ani", "owdsg_yumusak", "owdsg_yeni_sinif", "concept"]
    etiket = ["prior", "ani", "yumuşak", "yeni\nsınıf", "concept\n(neg.\nkontrol)"]
    P = d.pivot(index="ded", columns="akis", values="f1")[akislar]
    ort = P[akislar].mean(axis=1).sort_values(ascending=False)
    sure = d.groupby("ded").sure.mean()
    fig, (a, b) = plt.subplots(1, 2, figsize=(CIFT, 3.0), gridspec_kw=dict(width_ratios=[1, 1.15]))
    for k in ort.index:
        biz = k.startswith("Bizim")
        a.scatter(sure[k], ort[k], s=34 if biz else 18, color=MAVI if biz else GRI, marker="*" if biz else "o",
                  zorder=3, ec="white", lw=0.4)
    yer = {"alibi MMDDrift": (-4, 5, "right"), "alibi LSDDDrift": (2, -11, "center"), "alibi KSDrift": (0, -11, "center"),
           "Bizim: MMD-permütasyon": (5, 2, "left"), "Bizim: bölge-ADWIN": (5, -2, "left"),
           "D3 (repo örneği w=100)": (5, -1, "left")}
    for k, (dx, dy, ha) in yer.items():
        if k in ort.index:
            a.annotate(k.replace("Bizim: ", ""), (sure[k], ort[k]), xytext=(dx, dy), textcoords="offset points",
                       fontsize=6.3, ha=ha, color=MAVI if k.startswith("Bizim") else KOYU)
    a.set_xscale("log"); a.set_xlabel("Ortalama süre / koşu (sn, log)"); a.set_ylabel("5 akış ortalama F1")
    a.set_title("(a) Başarı ve süre", fontsize=8); a.grid()
    sira = list(ort.index)
    im = b.imshow(P.loc[sira].values, cmap="Blues", vmin=0, vmax=1, aspect="auto")
    for i in range(len(sira)):
        for j in range(len(akislar)):
            v = P.loc[sira[i], akislar[j]]
            b.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=5.8, color="white" if v > 0.6 else KOYU)
    b.set_yticks(range(len(sira)), [s_.replace("Bizim: ", "★ ") for s_ in sira], fontsize=6.3)
    b.set_xticks(range(len(akislar)), etiket, fontsize=6.5)
    b.set_title("(b) Akış bazında F1", fontsize=8)
    for sp in b.spines.values():
        sp.set_visible(False)
    fig.colorbar(im, ax=b, fraction=0.04, pad=0.02).ax.tick_params(labelsize=6)
    fig.text(0.5, -0.03, "30 tohum (S2). Süreler sunucu koşularından; donanım ve kütüphane farkları nedeniyle yalnız "
             "büyüklük sırası karşılaştırılabilir. concept'te P(X) sabit: beklenen F1 = 0.", ha="center",
             fontsize=6.6, color="#555555")
    fig.tight_layout()
    kaydet(fig, "sekil13_dis_kiyaslama_denge")


SEKILLER = {1: sekil1, 2: sekil2, 3: sekil3, 4: sekil4, 5: sekil5, 6: sekil6, 7: sekil7, 8: sekil8, 9: sekil9, 10: sekil10, 11: sekil11, 12: sekil12, 13: sekil13}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sadece", default="", help="ör. 1,4,7")
    a = ap.parse_args()
    secim = [int(s) for s in a.sadece.split(",") if s] or list(SEKILLER)
    for n in secim:
        print(f"Şekil {n}")
        SEKILLER[n]()
