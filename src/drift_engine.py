"""
drift_engine.py
===============
Dağılım Mesafesi ve Erken Uyarı Motoru

İki veri penceresi (W_ref ve W_cur) arasındaki istatistiksel dağılım mesafelerini
(MMD ve Wasserstein) hesaplar ve etiket kullanmadan kavram kayması alarmı üretir.

İki karar mekanizması desteklenir:
  * "permutation": Her parçada MMD permütasyon testi (p-değeri < alpha -> alarm).
                   İstatistiksel olarak geçerli, parça düzeyinde karar verir.
  * "adwin"      : ADWIN'e örnek örnek beslenen bir sinyal izlenir (`adwin_signal`):
      - "cluster" (varsayılan): Referans pencere K-Means ile K bölgeye ayrılır.
        Her bölge k için ikili akış 1[x ∈ bölge k] ayrı bir ADWIN(delta/K) ile
        izlenir (Bonferroni). Herhangi biri alarm verirse kayma vardır.
        Sinyal güçlüdür: P(X) kayınca bölge frekansları ör. 0.20 -> 0.06 olur.
      - "similarity": s(x) = (1/N) * sum_j k(x, r_j). Sentetik veride çalışır,
        ancak 512-B ResNet uzayında örnek başına fark çok küçük kaldığından
        CIFAR-10-CD'de 12 kaymanın yalnızca 1'ini yakaladı (karşılaştırma için tutuldu).
    Not: Parça başına tek MMD skoru beslemek işe yaramaz; ADWIN'in Hoeffding
    sınırı [0,1] ölçeği ve bol veri varsayar, 100 noktayla küçük MMD
    sıçramalarını anlamlı bulmaz.

Hafta 7 düzeltmeleri:
  - RBF bant genişliği (gamma) referans pencereden BİR KEZ hesaplanır; böylece
    zaman içindeki skorlar aynı ölçekte ve karşılaştırılabilir olur.
  - Tüm rastgelelik `random_state` ile kontrol edilir (Monte Carlo tekrarları için).
  - Referans pencere yenilendiğinde ADWIN de sıfırlanır (eski ölçekteki skorlar
    yeni referansla karışmaz, sahte "geri dönüş" alarmı engellenir).

ÖNEMLİ: Bu motor yalnızca P(X) kaymasını görebilir. P(X) sabitken yalnızca P(Y|X)
değişiyorsa (CIFAR-10-CD "concept" senaryosu) hiçbir etiketsiz yöntem kaymayı
tespit edemez (Hu et al., 2020).

Referanslar:
- Gretton et al., "A Kernel Two-Sample Test" (JMLR 2012) - MMD
- Bifet & Gavalda, "Learning from Time-Changing Data with Adaptive Windowing" (SDM 2007)
"""

from typing import List, Optional, Tuple, Union
import numpy as np
from scipy.stats import wasserstein_distance

try:
    from river.drift import ADWIN
except ImportError:  # pragma: no cover
    ADWIN = None

RandomState = Union[None, int, np.random.Generator]


def _rng(random_state: RandomState) -> np.random.Generator:
    if isinstance(random_state, np.random.Generator):
        return random_state
    return np.random.default_rng(random_state)


# ---------------------------------------------------------------------- #
# Çekirdek ve mesafe fonksiyonları
# ---------------------------------------------------------------------- #
def sq_euclidean(X: np.ndarray, Y: np.ndarray) -> np.ndarray:
    """
    Kare Öklid uzaklık matrisi: ||x||^2 + ||y||^2 - 2 x·y (BLAS matris çarpımı).
    Yüksek boyutta (512 / 3072) scipy cdist'ten ~10-30 kat hızlıdır.
    float64'te hesaplanır; yuvarlama kaynaklı küçük negatifler 0'a kırpılır.
    """
    X = np.asarray(X, dtype=np.float64)
    Y = np.asarray(Y, dtype=np.float64)
    d = (X * X).sum(1)[:, None] + (Y * Y).sum(1)[None, :] - 2.0 * (X @ Y.T)
    return np.maximum(d, 0.0, out=d)


def median_heuristic_gamma(
    X: np.ndarray,
    Y: Optional[np.ndarray] = None,
    max_samples: int = 500,
    random_state: RandomState = None,
) -> float:
    """Medyan hilesi: gamma = 1 / (2 * medyan(||z_i - z_j||^2))."""
    Z = X if Y is None else np.vstack([X, Y])
    if len(Z) > max_samples:
        idx = _rng(random_state).choice(len(Z), size=max_samples, replace=False)
        Z = Z[idx]
    d = sq_euclidean(Z, Z)
    d = d[d > 0]
    median_dist = float(np.median(d)) if d.size else 1.0
    return 1.0 / (2.0 * median_dist) if median_dist > 0 else 1.0


def compute_rbf_kernel(X: np.ndarray, Y: np.ndarray, gamma: Optional[float] = None) -> np.ndarray:
    """İki matris arasında RBF (Gaussian) çekirdeğini hesaplar."""
    dists = sq_euclidean(X, Y)
    if gamma is None:
        median_dist = np.median(dists)
        gamma = 1.0 / (2.0 * median_dist) if median_dist > 0 else 1.0
    return np.exp(-gamma * dists)


def compute_mmd(
    X: np.ndarray,
    Y: np.ndarray,
    gamma: Optional[float] = None,
    biased: bool = False,
    random_state: RandomState = None,
) -> float:
    """
    X ve Y örneklem kümeleri arasındaki MMD^2 değerini hesaplar.
    gamma verilmezse birleşik kümeden medyan hilesiyle (tohumlu) hesaplanır.
    """
    n, m = X.shape[0], Y.shape[0]
    if gamma is None:
        gamma = median_heuristic_gamma(X, Y, random_state=random_state)

    K_XX = compute_rbf_kernel(X, X, gamma)
    K_YY = compute_rbf_kernel(Y, Y, gamma)
    K_XY = compute_rbf_kernel(X, Y, gamma)

    if biased:
        mmd2 = K_XX.sum() / (n * n) + K_YY.sum() / (m * m) - 2.0 * K_XY.sum() / (n * m)
    else:
        # Gretton et al. (2012) yansız tahminci
        np.fill_diagonal(K_XX, 0)
        np.fill_diagonal(K_YY, 0)
        sum_XX = K_XX.sum() / (n * (n - 1)) if n > 1 else 0.0
        sum_YY = K_YY.sum() / (m * (m - 1)) if m > 1 else 0.0
        mmd2 = sum_XX + sum_YY - 2.0 * K_XY.sum() / (n * m)

    return float(max(0.0, mmd2))


def mmd_permutation_test(
    X: np.ndarray,
    Y: np.ndarray,
    gamma: Optional[float] = None,
    n_permutations: int = 200,
    random_state: RandomState = None,
) -> Tuple[float, float]:
    """
    MMD iki-örneklem permütasyon testi.

    Birleşik çekirdek matrisi bir kez hesaplanır; tüm permütasyonlar tek bir
    matris çarpımıyla değerlendirilir (s^T K s, s = +1/n | -1/m işaret vektörü).

    Döndürür: (gözlenen yanlı MMD^2, p-değeri)
    """
    rng = _rng(random_state)
    n, m = len(X), len(Y)
    Z = np.vstack([X, Y])
    if gamma is None:
        gamma = median_heuristic_gamma(X, Y, random_state=rng)
    K = compute_rbf_kernel(Z, Z, gamma)

    s_obs = np.concatenate([np.full(n, 1.0 / n), np.full(m, -1.0 / m)])
    S = np.empty((n + m, n_permutations + 1))
    S[:, 0] = s_obs
    for p in range(1, n_permutations + 1):
        S[:, p] = rng.permutation(s_obs)

    stats = np.einsum("ip,ip->p", K @ S, S)
    observed = float(stats[0])
    # +1 düzeltmesi: gözlenen istatistik de permütasyon dağılımına dahil
    p_value = float((np.sum(stats[1:] >= observed) + 1) / (n_permutations + 1))
    return max(0.0, observed), p_value


def compute_multivariate_wasserstein(X: np.ndarray, Y: np.ndarray) -> float:
    """Öznitelik bazında ortalama 1-B Wasserstein mesafesi."""
    return float(np.mean([wasserstein_distance(X[:, j], Y[:, j]) for j in range(X.shape[1])]))


# ---------------------------------------------------------------------- #
# Erken uyarı motoru
# ---------------------------------------------------------------------- #
class EarlyDriftDetector:
    """
    Etiketsiz (P(X)) kayma dedektörü: MMD/Wasserstein + permütasyon testi veya ADWIN.

    Kullanım:
        det = EarlyDriftDetector(ref_embeddings, decision="permutation", random_state=0)
        for chunk in stream:
            score, drift = det.update(chunk_embeddings)
    """

    def __init__(
        self,
        reference_window: np.ndarray,
        metric: str = "mmd",
        decision: str = "permutation",
        alpha: float = 0.01,
        n_permutations: int = 200,
        delta: float = 0.002,
        adwin_signal: str = "cluster",
        n_clusters: int = 10,
        update_reference_on_drift: bool = True,
        random_state: RandomState = None,
        gamma_scale: float = 1.0,
    ):
        """
        Parametreler:
        -------------
        reference_window : (N, d) başlangıç referans penceresi.
        metric : "mmd" veya "wasserstein".
        decision : "permutation" (yalnızca metric="mmd") veya "adwin".
        alpha : permütasyon testinin anlamlılık düzeyi.
        n_permutations : permütasyon sayısı.
        delta : ADWIN güven parametresi (küçük delta = daha az yanlış alarm).
                "cluster" modunda toplam bütçedir; her bölge delta/K kullanır.
        adwin_signal : "cluster" (önerilen) veya "similarity".
        n_clusters : "cluster" modunda K (CIFAR-10-CD'de K=5..32 arası sonuç değişmedi).
        update_reference_on_drift : alarm sonrası referansı güncel pencereyle yenile.
        random_state : tohum veya np.random.Generator.
        gamma_scale : RBF bant genişliği çarpanı (Hafta 9, G2). gamma = gamma_scale / (2·medyan).
                      1.0 = önceki davranış (varsayılan); 2.0 = alibi-detect'in sigma_median ayarına denk.
        """
        if metric not in ("mmd", "wasserstein"):
            raise ValueError(f"Bilinmeyen metrik: {metric}")
        if decision not in ("permutation", "adwin"):
            raise ValueError(f"Bilinmeyen karar mekanizması: {decision}")
        if decision == "permutation" and metric != "mmd":
            raise ValueError("Permütasyon testi yalnızca metric='mmd' ile desteklenir.")
        if decision == "permutation" and alpha < 1.0 / (n_permutations + 1):
            raise ValueError(
                f"alpha={alpha} hiçbir zaman sağlanamaz: en küçük p-değeri "
                f"1/(n_permutations+1) = {1.0 / (n_permutations + 1):.4f}. "
                "n_permutations değerini artırın."
            )
        if adwin_signal not in ("cluster", "similarity"):
            raise ValueError(f"Bilinmeyen ADWIN sinyali: {adwin_signal}")
        if decision == "adwin" and adwin_signal == "similarity" and metric != "mmd":
            raise ValueError("'similarity' sinyali çekirdek kullanır; metric='mmd' olmalı.")
        if decision == "adwin" and ADWIN is None:
            raise ImportError("ADWIN için `river` kütüphanesi gerekli.")

        self.metric = metric
        self.decision = decision
        self.alpha = alpha
        self.n_permutations = n_permutations
        self.delta = delta
        self.adwin_signal = adwin_signal
        self.n_clusters = n_clusters
        self.update_reference_on_drift = update_reference_on_drift
        if gamma_scale <= 0:
            raise ValueError("gamma_scale pozitif olmalı.")
        self.gamma_scale = float(gamma_scale)
        self.rng = _rng(random_state)

        self.score_history: List[float] = []
        self.pvalue_history: List[float] = []
        self.drift_history: List[bool] = []
        self.reference_updates: List[int] = []

        self._set_reference(reference_window)

    def _set_reference(self, window: np.ndarray):
        self.ref_window = window
        # Bant genişliği yalnızca referanstan, bir kez hesaplanır
        self.gamma = (self.gamma_scale * median_heuristic_gamma(window, random_state=self.rng)
                      if self.metric == "mmd" else None)
        self.kmeans = None
        self.adwins = []
        if self.decision != "adwin":
            return
        if self.adwin_signal == "cluster":
            from sklearn.cluster import KMeans

            k = min(self.n_clusters, len(window))
            self.kmeans = KMeans(n_clusters=k, n_init=3,
                                 random_state=int(self.rng.integers(2**31 - 1))).fit(window)
            self.adwins = [ADWIN(delta=self.delta / k) for _ in range(k)]
        else:
            self.adwins = [ADWIN(delta=self.delta)]

    @property
    def adwin(self):
        """Geriye dönük uyumluluk: ilk ADWIN örneği (genişlik grafiği vb. için)."""
        return self.adwins[0] if self.adwins else None

    def _adwin_signal_rows(self, window: np.ndarray) -> np.ndarray:
        """ADWIN'lere beslenecek (n_örnek, n_adwin) sinyal matrisi."""
        if self.adwin_signal == "cluster":
            labels = self.kmeans.predict(window)
            return (labels[:, None] == np.arange(len(self.adwins))[None, :]).astype(float)
        return compute_rbf_kernel(window, self.ref_window, self.gamma).mean(axis=1, keepdims=True)

    def _score(self, window: np.ndarray) -> float:
        if self.metric == "mmd":
            return compute_mmd(self.ref_window, window, gamma=self.gamma)
        return compute_multivariate_wasserstein(self.ref_window, window)

    def update(self, current_window: np.ndarray) -> Tuple[float, bool]:
        """
        Yeni bir pencere (parça) ile günceller.
        Döndürür: (parça düzeyi mesafe skoru, alarm var mı)
        """
        drift = False
        p_value = float("nan")
        # Alarmın parça içindeki örnek sırası (0 tabanlı). Permütasyon testi kararı
        # parça tamamlanınca verdiği için son örnek kabul edilir; ADWIN'de tetiklendiği örnek.
        self.last_alarm_offset = None

        if self.decision == "permutation":
            score, p_value = mmd_permutation_test(
                self.ref_window, current_window, gamma=self.gamma,
                n_permutations=self.n_permutations, random_state=self.rng,
            )
            drift = p_value < self.alpha
            if drift:
                self.last_alarm_offset = len(current_window) - 1
        else:
            score = self._score(current_window)
            for i, row in enumerate(self._adwin_signal_rows(current_window)):
                for detector, value in zip(self.adwins, row):
                    detector.update(float(value))
                    drift = drift or detector.drift_detected
                if drift:
                    self.last_alarm_offset = i
                    break

        self.score_history.append(score)
        self.pvalue_history.append(p_value)
        self.drift_history.append(drift)

        if drift and self.update_reference_on_drift:
            self.reference_updates.append(len(self.drift_history) - 1)
            self._set_reference(current_window)  # ADWIN de burada sıfırlanır

        return score, drift


if __name__ == "__main__":
    print("=" * 60)
    print("MMD ve Drift Engine Testi")
    print("=" * 60)
    rng = np.random.default_rng(42)
    X_ref = rng.normal(size=(200, 32))
    X_same = rng.normal(size=(200, 32))
    X_drifted = rng.normal(size=(200, 32)) + 2.0

    print(f"MMD (Aynı Dağılım):   {compute_mmd(X_ref, X_same, random_state=0):.6f}")
    print(f"MMD (Kaymış Dağılım): {compute_mmd(X_ref, X_drifted, random_state=0):.6f}")
    print(f"p-değeri (aynı):  {mmd_permutation_test(X_ref, X_same, random_state=0)[1]:.4f}")
    print(f"p-değeri (kaymış): {mmd_permutation_test(X_ref, X_drifted, random_state=0)[1]:.4f}")
