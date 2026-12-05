"""
İzleme paneli çekirdeği — arayüzden bağımsız akış ve dedektör mantığı (Hafta 12, D1)
================================================================================
Panel (panel/app.py) her parçada `Izleyici.adim()` çağırır. Mantık demo/demo_erken_uyari.py ile aynıdır:
  - BİZİM MMD-permütasyon : ResNet-18 gömmeleri + MMD² + permütasyon testi (etiket KULLANMAZ)
  - BİZİM bölge-ADWIN     : K-Means bölge oranları + bölge başına ADWIN (etiket KULLANMAZ)
  - DDM (etiketli)        : çevrimiçi lojistik regresyon hatası; etiketler L örnek GECİKMEYLE gelir
"""
import os
import sys
from dataclasses import dataclass, field
from typing import Dict, List

import numpy as np

KOD = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
for yol in (KOD, os.path.join(KOD, "demo")):
    if yol not in sys.path:
        sys.path.insert(0, yol)

import demo_erken_uyari as demo  # noqa: E402

PARCA, PARCA_SAYISI, KAYMALAR = demo.PARCA, demo.PARCA_SAYISI, demo.KAYMALAR
DEDEKTORLER = ("MMD-permütasyon", "Bölge-ADWIN", "DDM (etiketli)")


def veri_var_mi() -> bool:
    return os.path.exists(demo.OZNITELIK) and os.path.isdir(os.path.join(demo.CIFAR_KOK, "cifar-10-batches-py"))


def veri_yukle():
    """(gömmeler [50000×512], sınıf etiketleri, görseller [50000×32×32×3 uint8], sınıf adları)."""
    return demo.veri_yukle()


@dataclass
class Izleyici:
    X: np.ndarray
    y_cok: np.ndarray
    senaryo: str = "prior"
    tohum: int = 0
    gecikme: int = 5000
    n_clusters: int = 10
    alarmlar: Dict[str, List[int]] = field(default_factory=lambda: {d: [] for d in DEDEKTORLER})
    kayit: List[dict] = field(default_factory=list)
    olaylar: List[dict] = field(default_factory=list)

    def __post_init__(self):
        from src.drift_engine import EarlyDriftDetector
        self.parcalar = demo.akis(self.senaryo, self.tohum, self.y_cok)
        W0 = self.X[self.parcalar[0]["indices"]]
        self.perm = EarlyDriftDetector(W0, decision="permutation", random_state=self.tohum)
        self.bolge = EarlyDriftDetector(W0, decision="adwin", adwin_signal="cluster", n_clusters=self.n_clusters,
                                        random_state=self.tohum)
        self.ddm = demo.GecikmeliDDM(self.gecikme, W0, self.parcalar[0]["binary_labels"], self.tohum)
        self.c = 0

    @property
    def bitti(self) -> bool:
        return self.c >= len(self.parcalar) - 1

    def bolge_oranlari(self, W: np.ndarray):
        """Referans ve güncel parçada her K-Means bölgesine düşen örnek oranı (bölge-ADWIN'in izlediği sinyal)."""
        k = self.bolge.kmeans
        ref = np.bincount(k.predict(self.bolge.ref_window), minlength=k.n_clusters) / len(self.bolge.ref_window)
        guncel = np.bincount(k.predict(W), minlength=k.n_clusters) / len(W)
        return ref, guncel

    def adim(self) -> dict:
        """Bir sonraki parçayı işler; o parçanın kaydını döndürür."""
        self.c += 1
        c, p = self.c, self.parcalar[self.c]
        W = self.X[p["indices"]]
        oran_ref, oran_guncel = self.bolge_oranlari(W)        # alarm öncesi referansa göre
        skor, a1 = self.perm.update(W)
        _, a2 = self.bolge.update(W)
        n_ddm = len(self.ddm.alarmlar)
        dogruluk = self.ddm.parca(c * PARCA, W, p["binary_labels"])
        if a1:
            self.alarmlar["MMD-permütasyon"].append(c * PARCA + int(self.perm.last_alarm_offset))
        if a2:
            self.alarmlar["Bölge-ADWIN"].append(c * PARCA + int(self.bolge.last_alarm_offset))
        yeni_ddm = self.ddm.alarmlar[n_ddm:]
        self.alarmlar["DDM (etiketli)"].extend(yeni_ddm)
        olay = []
        if c in KAYMALAR:
            olay.append(("Gerçek kayma", "Yeni sınıflar: " + ", ".join(p["positive_class_names"])))
        if a1:
            olay.append(("MMD-permütasyon alarmı", f"p = {self.perm.pvalue_history[-1]:.3f}"))
        if a2:
            olay.append(("Bölge-ADWIN alarmı", "bölge oranları değişti"))
        for v in yeni_ddm:
            olay.append(("DDM alarmı", f"etiketi örnek {v - self.gecikme} civarında olan hatalar"))
        for tur, ayrinti in olay:
            self.olaylar.append(dict(parca=c, olay=tur, ayrinti=ayrinti))
        r = dict(parca=c, mmd2=float(skor), p=float(self.perm.pvalue_history[-1]), perm_alarm=bool(a1),
                 bolge_alarm=bool(a2), ddm_alarm=bool(yeni_ddm), ddm_dogruluk=dogruluk,
                 bekleyen_etiket=self.ddm.bekleyen_sayi, pozitif_orani=float(np.mean(p["binary_labels"])),
                 pozitif_siniflar=", ".join(p["positive_class_names"]), gercek_kayma=c in KAYMALAR,
                 oran_ref=oran_ref, oran_guncel=oran_guncel, indeksler=p["indices"],
                 ikili=p["binary_labels"])
        self.kayit.append(r)
        return r

    def ozet(self):
        """Her gerçek kayma için dedektörlerin ilk alarm gecikmesi (parça); None = yakalanmadı."""
        return {d: [None if v is None else round(v / PARCA, 1) for v in demo.ilk_tespitler(a)]
                for d, a in self.alarmlar.items()}
