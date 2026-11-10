"""
ortak.py
========
Dış repo testlerinin ortak altyapısı (Hafta 7).

- Yollar ve sonuç klasörü
- Dış repolardan iki dosyanın DOSYA YOLUYLA yüklenmesi (kopyalanmadan, değiştirilmeden):
    * Cerqueira ve ark. (2026)  -> repolar/experiments-drift_evaluation/src/eval_detector.py
    * Komorniczak (OWDSG)        -> repolar/OWDSG/OWDSG.py
- ResNet-18 gömmelerinin ve CIFAR-10 etiketlerinin yüklenmesi
- Akışlar: bizim CIFAR-10-CD senaryolarımız (prior / concept) ve OWDSG akışları
- Bizim dedektörlerimizin örnek indeksi düzeyinde alarm üretmesi
- Cerqueira protokolüyle değerlendirme (precision, recall, F1, MDT, NDT, FAR)

Zaman birimi: ÖRNEK İNDEKSİ. Parça c, [c*parca, (c+1)*parca) örneklerini kapsar.
"""

from __future__ import annotations

import importlib.util
import os
import sys
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np

KOD = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PROJE = os.path.abspath(os.path.join(KOD, ".."))
REPOLAR = os.path.join(PROJE, "repolar")
SONUC = os.environ.get("BLM403_SONUC") or os.path.join(KOD, "results", "dis_testler")  # deneme koşuları için geçersiz kılınabilir
OZNITELIK = os.path.join(KOD, "data", "cifar10_cd", "resnet18_train_features.npy")
CIFAR_KOK = os.path.join(KOD, "data", "raw")

REPO_CERQUEIRA = os.path.join(REPOLAR, "experiments-drift_evaluation")
REPO_OWDSG = os.path.join(REPOLAR, "OWDSG")
REPO_MELLO = os.path.join(REPOLAR, "comparation-partially-delay-drift")
REPO_AL_DELAY = os.path.join(REPOLAR, "AL_delay")

sys.path.insert(0, KOD)
from src.drift_engine import EarlyDriftDetector  # noqa: E402

PARCA = 500
PARCA_SAYISI = 100
KAYMA_NOKTALARI = [20, 40, 60, 80]          # bizim akışımızda (parça)


def sonuc_klasoru() -> str:
    os.makedirs(SONUC, exist_ok=True)
    return SONUC


def log(*a):
    print(time.strftime("[%H:%M:%S]"), *a, flush=True)


# ---------------------------------------------------------------------- #
# Dış repolardan dosya yoluyla modül yükleme
# ---------------------------------------------------------------------- #
def _dosyadan_modul(ad: str, yol: str):
    if not os.path.exists(yol):
        raise FileNotFoundError(f"Bulunamadı: {yol}  (repolar/ klasörü klonlandı mı?)")
    spec = importlib.util.spec_from_file_location(ad, yol)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def cerqueira_degerlendirici(max_delay: int, rate_period: int = 1000):
    """Cerqueira ve ark. (2026) EvaluateDriftDetector sınıfı (repodan, değiştirilmeden)."""
    mod = _dosyadan_modul("cerqueira_eval_detector",
                          os.path.join(REPO_CERQUEIRA, "src", "eval_detector.py"))
    return mod.EvaluateDriftDetector(max_delay=max_delay, rate_period=rate_period)


def owdsg_sinifi():
    """Komorniczak OWDSG üreteci (repodan, değiştirilmeden)."""
    return _dosyadan_modul("owdsg_repo", os.path.join(REPO_OWDSG, "OWDSG.py")).OWDSG


# ---------------------------------------------------------------------- #
# Veri
# ---------------------------------------------------------------------- #
def oznitelik_ve_etiket() -> Tuple[np.ndarray, np.ndarray]:
    """ResNet-18 gömmeleri (50000x512) ve CIFAR-10 sınıf etiketleri (50000,)."""
    if not os.path.exists(OZNITELIK):
        raise FileNotFoundError(
            "ResNet-18 önbelleği yok. Önce: python scripts/run_week07_drift_experiment.py --seeds 1")
    from torchvision import datasets
    etiket = np.array(datasets.CIFAR10(root=CIFAR_KOK, train=True, download=False).targets)
    return np.load(OZNITELIK), etiket


@dataclass
class Akis:
    """Parçalara bölünmüş bir akış ve yer gerçeği."""
    ad: str
    pencereler: List[np.ndarray]                      # her parça: (parca, d)
    gercek: List[Tuple[int, int]]                     # kayma aralıkları, örnek indeksi (başlangıç, bitiş)
    gercek_parca: List[int]                           # kayma parçaları
    ikili_etiket: Optional[List[np.ndarray]] = None   # MOA testi için (bizim akışlar)
    bilgi: Dict = field(default_factory=dict)

    @property
    def parca(self) -> int:
        return len(self.pencereler[0])

    @property
    def n(self) -> int:
        return sum(len(w) for w in self.pencereler)


def bizim_akis(senaryo: str, tohum: int, oznitelik: np.ndarray, etiket: np.ndarray,
               positive_share: float = 0.6) -> Akis:
    """Hafta 7 CIFAR-10-CD akışı ('prior' veya 'concept'), ResNet-18 gömmeleriyle."""
    import torch
    from src.stream_generator import CIFAR10StreamGenerator

    # Görseller gerekmez (gömmeler önbellekte): bellek için 1x1 sahte tensör
    sahte = torch.zeros((len(etiket), 1, 1, 1))
    gen = CIFAR10StreamGenerator(num_chunks=PARCA_SAYISI, chunk_size=PARCA, drift_points=KAYMA_NOKTALARI,
                                 scenario=senaryo, positive_share=positive_share,
                                 random_seed=tohum, data=(sahte, etiket))
    parcalar = list(gen.stream())
    assert gen.get_drift_ground_truth() == KAYMA_NOKTALARI
    return Akis(
        ad=senaryo,
        pencereler=[oznitelik[c["indices"]] for c in parcalar],
        gercek=[(d * PARCA, d * PARCA) for d in KAYMA_NOKTALARI],
        gercek_parca=list(KAYMA_NOKTALARI),
        ikili_etiket=[c["binary_labels"] for c in parcalar],
    )


OWDSG_TURLERI = ("owdsg_ani", "owdsg_yumusak", "owdsg_yeni_sinif")


def owdsg_akis(tur: str, tohum: int, oznitelik: np.ndarray, etiket: np.ndarray,
               drift_magnitude: float = 0.5) -> Akis:
    """
    OWDSG (Komorniczak) ile ResNet-18 gömmelerinden akış üretir. Kayma kurgusu tamamen
    OWDSG'ye aittir; biz yalnızca gerçek veriyi (X=gömmeler, y=CIFAR sınıfı) veriyoruz.

      owdsg_ani        : ani kayma; her bilinen sınıfın görselleri başka bir CIFAR sınıfıyla
                         değiştirilir (2 sınıf, 3 kayma -> 8 kaynak sınıf)
      owdsg_yumusak    : yumuşak kayma; 4 bilinen sınıf gömme uzayında rastgele bir yönde
                         kademeli kaydırılır (drift_magnitude x ortalama merkez uzaklığı)
      owdsg_yeni_sinif : kayma yok; 3 kez yeni (bilinmeyen) bir sınıf belirir (parçanın %10'u)
    Sınıfların hangi role düşeceği tohumla rastgele seçilir (class_order).
    """
    OWDSG = owdsg_sinifi()
    sira = np.random.default_rng(1000 + tohum).permutation(10)
    ortak = dict(n_chunks=PARCA_SAYISI, chunk_size=PARCA, random_state=tohum,
                 X=oznitelik, y=etiket, class_order=sira, hide_label=False)
    if tur == "owdsg_ani":
        ak = OWDSG(n_drifts=3, n_novel=0, n_classes=2, smooth_drift=False, **ortak)
        olay = list(map(int, ak.get_drift_gt()))
        gercek = [(d * PARCA, d * PARCA) for d in olay]
    elif tur == "owdsg_yumusak":
        ak = OWDSG(n_drifts=3, n_novel=0, n_classes=4, smooth_drift=True,
                   drift_magnitude=drift_magnitude, **ortak)
        olay = list(map(int, ak.get_drift_gt()))
        sonraki = olay[1:] + [PARCA_SAYISI]
        # OWDSG'de kayma d'den (d + sonraki)/2'ye kadar doğrusal büyür
        gercek = [(d * PARCA, (d + (s - d) // 2) * PARCA) for d, s in zip(olay, sonraki)]
    elif tur == "owdsg_yeni_sinif":
        ak = OWDSG(n_drifts=0, n_novel=3, n_classes=4, percentage_novel=0.1, **ortak)
        olay = list(map(int, ak.get_novel_gt()))
        gercek = [(d * PARCA, d * PARCA) for d in olay]
    else:
        raise ValueError(tur)
    pencereler = [ak.get_chunk(i)[0].astype(np.float32) for i in range(PARCA_SAYISI)]
    return Akis(ad=tur, pencereler=pencereler, gercek=gercek, gercek_parca=olay,
                bilgi={"class_order": sira.tolist()})


# ---------------------------------------------------------------------- #
# Öznitelik dönüşümleri (yalnızca referans parçadan öğrenilir: geleceğe bakış yok)
# ---------------------------------------------------------------------- #
def pca_donustur(pencereler: Sequence[np.ndarray], boyut: int, tohum: int = 0) -> List[np.ndarray]:
    from sklearn.decomposition import PCA
    pca = PCA(n_components=boyut, random_state=tohum).fit(pencereler[0])
    return [pca.transform(w).astype(np.float32) for w in pencereler]


def minmax_01(pencereler: Sequence[np.ndarray]) -> List[np.ndarray]:
    """Referans parçanın min/max'ı ile [0,1]'e ölçekle ve kırp (ABCD [0,1] bekler)."""
    lo, hi = pencereler[0].min(0), pencereler[0].max(0)
    olcek = np.where(hi > lo, hi - lo, 1.0)
    return [np.clip((w - lo) / olcek, 0.0, 1.0).astype(np.float32) for w in pencereler]


# ---------------------------------------------------------------------- #
# Bizim dedektörlerimiz
# ---------------------------------------------------------------------- #
BIZIM_DEDEKTORLER = {
    "MMD-permutasyon": dict(decision="permutation"),
    "MMD-ADWIN-bolge": dict(decision="adwin", adwin_signal="cluster"),
}


def bizim_alarmlar(pencereler: Sequence[np.ndarray], dedektor: str, tohum: int,
                   n_clusters: int = 10) -> List[int]:
    """Referans = parça 0. Döndürür: alarm örnek indeksleri (artan)."""
    det = EarlyDriftDetector(pencereler[0], random_state=tohum, n_clusters=n_clusters,
                             **BIZIM_DEDEKTORLER[dedektor])
    parca = len(pencereler[0])
    alarmlar = []
    for c in range(1, len(pencereler)):
        _, kayma = det.update(pencereler[c])
        if kayma:
            alarmlar.append(c * parca + int(det.last_alarm_offset))
    return alarmlar


# ---------------------------------------------------------------------- #
# Değerlendirme
# ---------------------------------------------------------------------- #
def degerlendir(alarmlar: Sequence[int], akis: Akis, max_delay: int) -> Dict:
    """
    Cerqueira ve ark. protokolü + iki ek sütun:
      toplam_alarm : tüm alarmlar (Cerqueira, son kaymanın max_delay sonrasındaki alarmları saymaz)
      mdt_parca    : ortalama tespit süresi, parça cinsinden
    """
    ev = cerqueira_degerlendirici(max_delay=max_delay)
    m = ev.calc_performance(trues=np.array(akis.gercek), preds=np.array(sorted(alarmlar), dtype=float),
                            tot_n_instances=akis.n)
    m = {k: (float(v) if isinstance(v, (np.floating, float)) else v) for k, v in m.items()}
    m["toplam_alarm"] = len(alarmlar)
    m["mdt_parca"] = m["mdt"] / akis.parca if m["mdt"] == m["mdt"] else float("nan")
    return m


def ozet_tablo(df, gruplar: List[str], sutunlar: Optional[List[str]] = None):
    sutunlar = sutunlar or ["episode_recall", "f1", "precision", "mdt_parca", "ndt", "far", "toplam_alarm"]
    return df.groupby(gruplar)[sutunlar].agg(["mean", "std"]).round(3)


def ortak_argumanlar(p):
    p.add_argument("--tohum", type=int, default=3, help="Monte Carlo tekrar sayısı")
    p.add_argument("--max_delay", type=int, default=2500,
                   help="Cerqueira: kaymadan sonra kabul penceresi (örnek). Varsayılan 5 parça.")
    p.add_argument("--n_clusters", type=int, default=10)
    return p
