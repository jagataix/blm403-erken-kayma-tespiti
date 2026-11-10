"""
Canlı demo — etiketsiz erken kayma uyarısı ile gecikmeli etiketli DDM'in karşılaştırılması
=========================================================================================
BLM403 · Çağatay ALTINTOPAÇ (230201072) · Hafta 8 prototip / demo

Ne gösterir?
  CIFAR-10-CD görsel akışı parça parça (500 görsel) ekrana gelir. Her parçada:
    1) BİZİM MMD-permütasyon : ResNet-18 gömmeleri üzerinde MMD² + permütasyon testi (etiket KULLANMAZ)
    2) BİZİM bölge-ADWIN     : K-Means bölge oranları + ADWIN (etiket KULLANMAZ)
    3) DDM (etiketli)         : çevrimiçi sınıflandırıcının hataları, etiketler L örnek GECİKMEYLE gelince
  Ekranda: o parçadan örnek görseller, MMD² skoru, alarm zaman çizelgesi ve her kayma için kimin
  ne zaman alarm verdiği. Bitince özet tablo terminale yazılır ve PNG olarak kaydedilir.

Çalıştırma (kod/ klasöründe, ana .venv):
    .venv\\Scripts\\python.exe demo\\demo_erken_uyari.py                       # prior, L=5000, canlı pencere
    .venv\\Scripts\\python.exe demo\\demo_erken_uyari.py --senaryo concept     # sınır durum: P(y|x) kayması
    .venv\\Scripts\\python.exe demo\\demo_erken_uyari.py --kaydet demo.mp4     # aynı zamanda video kaydı
    .venv\\Scripts\\python.exe demo\\demo_erken_uyari.py --gizli               # pencere açmadan (yalnızca çıktı)

Önkoşul: data/cifar10_cd/resnet18_train_features.npy (yoksa: python scripts/run_week07_drift_experiment.py --seeds 1)
"""

import argparse
import os
import sys
import time

import numpy as np

KOD = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, KOD)

OZNITELIK = os.path.join(KOD, "data", "cifar10_cd", "resnet18_train_features.npy")
CIFAR_KOK = os.path.join(KOD, "data", "raw")
CIKTI = os.path.join(KOD, "results", "demo")
PARCA, PARCA_SAYISI, KAYMALAR = 500, 100, [20, 40, 60, 80]

RENK = {"gercek": "#4A5568", "perm": "#2B6CB0", "bolge": "#90CDF4", "ddm": "#B4530F", "zemin": "#F7F6F2",
        "lacivert": "#14213D"}


# --------------------------------------------------------------------------------------------- #
# Veri
# --------------------------------------------------------------------------------------------- #
def veri_yukle():
    from torchvision import datasets
    if not os.path.exists(OZNITELIK):
        sys.exit("ResNet-18 gömmeleri yok. Önce: python scripts/run_week07_drift_experiment.py --seeds 1")
    ds = datasets.CIFAR10(root=CIFAR_KOK, train=True, download=False)
    return np.load(OZNITELIK).astype(np.float32), np.asarray(ds.targets), ds.data, ds.classes


def akis(senaryo, tohum, etiket):
    import torch
    from src.stream_generator import CIFAR10StreamGenerator
    sahte = torch.zeros((len(etiket), 1, 1, 1))          # görseller ayrıca tutuluyor; bellek için sahte tensör
    gen = CIFAR10StreamGenerator(num_chunks=PARCA_SAYISI, chunk_size=PARCA, drift_points=KAYMALAR,
                                 scenario=senaryo, random_seed=tohum, data=(sahte, etiket))
    return list(gen.stream())


# --------------------------------------------------------------------------------------------- #
# Gecikmeli etiketli taban çizgisi: çevrimiçi lojistik regresyon + DDM
# --------------------------------------------------------------------------------------------- #
class GecikmeliDDM:
    """
    Her örnek geldiğinde tahmin yapılır; gerçek etiketi L örnek SONRA gelir. Etiket gelince hata DDM'e
    verilir ve model o örnekle güncellenir. DDM alarm verirse model ve DDM sıfırlanır (MOA'daki gibi).
    """

    def __init__(self, gecikme, X0, y0, tohum):
        from river.drift.binary import DDM
        from sklearn.linear_model import SGDClassifier
        from sklearn.preprocessing import StandardScaler
        self.L, self.tohum, self._DDM, self._SGD = gecikme, tohum, DDM, SGDClassifier
        self.olcek = StandardScaler().fit(X0)
        self._yeni_model(X0, y0)
        self.ddm = DDM()
        self.bekleyen = []                  # (gelis_zamani, x, y, tahmin)
        self.alarmlar, self.dogru, self.toplam = [], 0, 0
        self._tampon_x, self._tampon_y = [], []

    def _yeni_model(self, X, y):
        self.model = self._SGD(loss="log_loss", alpha=1e-4, random_state=self.tohum)
        self.model.partial_fit(self.olcek.transform(X), y, classes=[0, 1])

    def parca(self, t0, X, y):
        """t0: parçanın ilk örneğinin zamanı. Tahmin + o ana kadar gelen etiketleri işle."""
        tahmin = self.model.predict(self.olcek.transform(X))
        for i in range(len(X)):
            self.bekleyen.append((t0 + i, X[i], int(y[i]), int(tahmin[i])))
        simdi = t0 + len(X) - 1
        while self.bekleyen and self.bekleyen[0][0] + self.L <= simdi:
            t, x, yy, p = self.bekleyen.pop(0)
            hata = int(p != yy)
            self.dogru += 1 - hata
            self.toplam += 1
            self.ddm.update(hata)
            self._tampon_x.append(x)
            self._tampon_y.append(yy)
            if self.ddm.drift_detected:
                self.alarmlar.append(t + self.L)          # alarm, etiketin geldiği anda verilebilir
                son = slice(-PARCA, None)
                Xs, ys = np.array(self._tampon_x[son]), np.array(self._tampon_y[son])
                if len(set(ys)) == 2:
                    self._yeni_model(Xs, ys)
                self.ddm = self._DDM()
                self._tampon_x, self._tampon_y = [], []
            elif len(self._tampon_y) >= PARCA:
                self.model.partial_fit(self.olcek.transform(np.array(self._tampon_x)), np.array(self._tampon_y))
                self._tampon_x, self._tampon_y = [], []
        return float((tahmin == y).mean())

    @property
    def bekleyen_sayi(self):
        return len(self.bekleyen)


# --------------------------------------------------------------------------------------------- #
# Özet: her gerçek kayma için ilk alarm
# --------------------------------------------------------------------------------------------- #
def ilk_tespitler(alarmlar, max_gecikme=2500 + 5000 + PARCA):
    """Her kayma için kaymadan sonraki ilk alarmın gecikmesi (örnek); bir sonraki kaymaya kadar aranır."""
    sonuc = []
    for k, d in enumerate(KAYMALAR):
        bas = d * PARCA
        bit = KAYMALAR[k + 1] * PARCA if k + 1 < len(KAYMALAR) else PARCA * PARCA_SAYISI
        aday = [a for a in alarmlar if bas <= a < min(bit, bas + max_gecikme)]
        sonuc.append(aday[0] - bas if aday else None)
    return sonuc


def ozet_metni(adlar, alarmlar, gecikme):
    satir = [f"{'Dedektör':34s}" + "".join(f"kayma@{d:<5d}" for d in KAYMALAR) + "  toplam alarm"]
    for ad, al in zip(adlar, alarmlar):
        ilk = ilk_tespitler(al)
        hucre = "".join(f"{('—' if v is None else f'+{v / PARCA:.1f} p'):11s}" for v in ilk)
        satir.append(f"{ad:34s}{hucre}  {len(al)}")
    satir.append(f"(+x p = kaymadan x parça sonra; 1 parça = {PARCA} görsel; DDM etiket gecikmesi L = {gecikme})")
    return "\n".join(satir)


# --------------------------------------------------------------------------------------------- #
# Ana döngü
# --------------------------------------------------------------------------------------------- #
def main(a):
    import matplotlib
    if a.gizli:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from src.drift_engine import EarlyDriftDetector

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
    print("Veri yükleniyor (ResNet-18 gömmeleri + CIFAR-10 görselleri)...", flush=True)
    X, y_cok, goruntu, sinif_adlari = veri_yukle()
    parcalar = akis(a.senaryo, a.tohum, y_cok)
    n_parca = min(a.parca, PARCA_SAYISI)

    W0 = X[parcalar[0]["indices"]]
    perm = EarlyDriftDetector(W0, decision="permutation", random_state=a.tohum)
    bolge = EarlyDriftDetector(W0, decision="adwin", adwin_signal="cluster", n_clusters=10, random_state=a.tohum)
    ddm = GecikmeliDDM(a.gecikme, W0, parcalar[0]["binary_labels"], a.tohum)

    fig = plt.figure(figsize=(15, 8.4), facecolor=RENK["zemin"])
    gs = fig.add_gridspec(3, 8, height_ratios=[1.05, 1.1, 1.0], hspace=0.55, wspace=0.12,
                          left=0.165, right=0.98, top=0.90, bottom=0.07)
    ax_img = [fig.add_subplot(gs[0, j]) for j in range(8)]
    ax_mmd = fig.add_subplot(gs[1, :])
    ax_tl = fig.add_subplot(gs[2, :])
    fig.suptitle(f"Etiketsiz erken kayma uyarısı (ResNet-18 + MMD)  vs  gecikmeli etiketli DDM (L = {a.gecikme})"
                 f"   ·   senaryo: {a.senaryo}", fontsize=13, color=RENK["lacivert"], fontweight="bold")
    durum = fig.text(0.05, 0.935, "", fontsize=10, color=RENK["lacivert"])

    yazici = None
    if a.kaydet:
        from matplotlib.animation import FFMpegWriter, PillowWriter
        os.makedirs(CIKTI, exist_ok=True)
        yol = a.kaydet if os.path.isabs(a.kaydet) else os.path.join(CIKTI, a.kaydet)
        yazici = (PillowWriter(fps=a.fps) if yol.lower().endswith(".gif") else FFMpegWriter(fps=a.fps, bitrate=2400))
        yazici.setup(fig, yol, dpi=100)
        print("Video kaydı:", yol, flush=True)
    if not a.gizli:
        plt.ion()
        plt.show(block=False)

    skor, p_deg, al_perm, al_bolge, dogruluk = [], [], [], [], []
    rng = np.random.default_rng(a.tohum)
    bas = time.time()
    for c in range(1, n_parca):
        p = parcalar[c]
        W = X[p["indices"]]
        s, d1 = perm.update(W)
        if d1:
            al_perm.append(c * PARCA + perm.last_alarm_offset)
        _, d2 = bolge.update(W)
        if d2:
            al_bolge.append(c * PARCA + bolge.last_alarm_offset)
        n_ddm_once = len(ddm.alarmlar)
        dogruluk.append(ddm.parca(c * PARCA, W, p["binary_labels"]))
        skor.append(s)
        p_deg.append(perm.pvalue_history[-1])

        olaylar = []
        if c in KAYMALAR:
            olaylar.append("GERÇEK KAYMA")
        if d1:
            olaylar.append("MMD-perm ALARM")
        if d2:
            olaylar.append("bölge-ADWIN ALARM")
        if len(ddm.alarmlar) > n_ddm_once:
            olaylar.append("DDM ALARM")
        satir = (f"parça {c:3d}/{n_parca - 1}  ·  pozitif sınıflar: {', '.join(p['positive_class_names'])}  ·  "
                 f"pozitif oranı {np.mean(p['binary_labels']):.2f}  ·  MMD² {s:.4f}  p = {p_deg[-1]:.3f}  ·  "
                 f"etiketi bekleyen örnek: {ddm.bekleyen_sayi}")
        print(satir + ("   <<< " + " | ".join(olaylar) if olaylar else ""), flush=True)

        if a.gizli and not yazici and c < n_parca - 1:
            continue
        # ---- çizim
        durum.set_text(satir)
        secim = rng.choice(len(p["indices"]), 8, replace=False)
        for ax, i in zip(ax_img, secim):
            ax.clear()
            ax.imshow(goruntu[p["indices"][i]], interpolation="nearest")
            poz = p["binary_labels"][i] == 1
            ax.set_title(f"{sinif_adlari[y_cok[p['indices'][i]]]}\n{'pozitif' if poz else 'negatif'}", fontsize=8,
                         color=RENK["ddm"] if poz else RENK["gercek"])
            ax.set_xticks([]), ax.set_yticks([])
        ax_mmd.clear()
        x = np.arange(1, c + 1)
        ax_mmd.plot(x, skor, color=RENK["perm"], lw=1.6, label="MMD² (referans ↔ güncel parça)")
        alarm_c = [v // PARCA for v in al_perm]
        ax_mmd.scatter(alarm_c, [skor[k - 1] for k in alarm_c], color="#C53030", zorder=3, s=36,
                       label="MMD-perm alarmı (p < 0.01)")
        for d in KAYMALAR:
            if d <= c:
                ax_mmd.axvline(d, color=RENK["gercek"], ls="--", lw=1)
        ax_mmd.set_xlim(0, n_parca)
        ax_mmd.set_ylabel("MMD²")
        ax_mmd.set_title("Dağılım farkı skoru — etiket kullanılmadan, yalnızca görsellerin derin temsilinden",
                         fontsize=10, loc="left")
        ax_mmd.legend(loc="upper right", fontsize=8, frameon=False)
        ax_mmd.grid(alpha=0.25)

        ax_tl.clear()
        izler = [("Gerçek kayma", [d * PARCA for d in KAYMALAR if d <= c], RENK["gercek"], "|"),
                 ("BİZİM MMD-perm (etiketsiz)", al_perm, RENK["perm"], "v"),
                 ("BİZİM bölge-ADWIN (etiketsiz)", al_bolge, RENK["bolge"], "v"),
                 (f"DDM (etiketli, L={a.gecikme})", ddm.alarmlar, RENK["ddm"], "s")]
        for k, (ad, al, renk, im) in enumerate(izler):
            yk = len(izler) - k
            ax_tl.axhline(yk, color="#CBD5E0", lw=0.6)
            ax_tl.scatter([v / PARCA for v in al], [yk] * len(al), marker=im, s=70 if im != "|" else 220,
                          color=renk, zorder=3)
        ax_tl.axvline(c + 1, color=RENK["lacivert"], lw=1.2, alpha=0.6)
        ax_tl.axvspan(max(0, c + 1 - a.gecikme / PARCA), c + 1, color=RENK["ddm"], alpha=0.07)
        ax_tl.text(c + 1, 0.35, f" ← etiketi henüz gelmemiş {a.gecikme} örnek", fontsize=7.5, color=RENK["ddm"],
                   ha="right" if c > 25 else "left")
        ax_tl.set_yticks(range(len(izler), 0, -1), [i[0] for i in izler])
        ax_tl.set_ylim(0.2, len(izler) + 0.6)
        ax_tl.set_xlim(0, n_parca)
        ax_tl.set_xlabel("zaman (parça; 1 parça = 500 görsel)")
        ax_tl.set_title("Alarm zaman çizelgesi", fontsize=10, loc="left")
        ax_tl.grid(axis="x", alpha=0.25)

        if yazici:
            yazici.grab_frame()
        if not a.gizli:
            plt.pause(a.bekle)

    adlar = ["BİZİM MMD-permütasyon (etiketsiz)", "BİZİM bölge-ADWIN (etiketsiz)", f"DDM (etiketli, L={a.gecikme})"]
    ozet = ozet_metni(adlar, [al_perm, al_bolge, ddm.alarmlar], a.gecikme)
    print("\n" + "=" * 90 + "\nÖZET — her gerçek kaymadan sonraki ilk alarm\n" + ozet)
    print(f"Sınıflandırıcı ortalama doğruluğu (DDM tarafı): {np.mean(dogruluk):.3f}  ·  süre {time.time() - bas:.0f} s")
    fig.text(0.98, 0.935, "bitti ✓", ha="right", fontsize=10, color="#2F855A", fontweight="bold")
    os.makedirs(CIKTI, exist_ok=True)
    png = os.path.join(CIKTI, f"demo_{a.senaryo}_L{a.gecikme}_t{a.tohum}.png")
    fig.savefig(png, dpi=120, facecolor=fig.get_facecolor())
    with open(png.replace(".png", "_ozet.txt"), "w", encoding="utf-8") as f:
        f.write(ozet + "\n")
    print("Kaydedildi:", png)
    if yazici:
        for _ in range(a.fps * 3):          # son kare 3 sn kalsın
            yazici.grab_frame()
        yazici.finish()
    if not a.gizli:
        plt.ioff()
        plt.show()


if __name__ == "__main__":
    pr = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    pr.add_argument("--senaryo", choices=["prior", "concept"], default="prior")
    pr.add_argument("--gecikme", type=int, default=5000, help="DDM için etiket gecikmesi L (örnek)")
    pr.add_argument("--tohum", type=int, default=0)
    pr.add_argument("--parca", type=int, default=100, help="gösterilecek parça sayısı (en fazla 100)")
    pr.add_argument("--bekle", type=float, default=0.05, help="kareler arası bekleme (sn)")
    pr.add_argument("--kaydet", default="", help="video dosyası (.mp4 veya .gif), results/demo/ altına")
    pr.add_argument("--fps", type=int, default=6)
    pr.add_argument("--gizli", action="store_true", help="pencere açma")
    main(pr.parse_args())
