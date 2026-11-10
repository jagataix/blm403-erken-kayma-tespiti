"""
ensemble_manager.py
===================
FIFO Dinamik Tamponlama ve DWM Adaptif Topluluk Yöneticisi

Erken uyarı sinyali alındığında etiketsiz örnekler FIFO tamponunda tutulur;
doğrulama gecikmesi (latency) dolup etiketler geldiğinde yeni bir uzman
sınıflandırıcı eğitilerek DWM topluluğuna eklenir.

Hafta 7 düzeltmeleri (Kolter & Maloof, 2007'ye uygun hale getirildi):
  - Ağırlık güncellemesi: her uzman, yaptığı HER hata için beta ile çarpılır
    (w_i <- w_i * beta^{hata_sayısı}). Önceki sürüm yalnızca doğruluk < %50 ise
    tek seferlik ceza veriyordu; bu DWM değildir.
  - Sayısal taşmayı önlemek için ağırlıklar log-uzayında tutulur ve en büyük
    ağırlık 1 olacak şekilde normalize edilir.
  - Normalize ağırlığı `theta` altına düşen uzmanlar budanır (en az 1 uzman kalır).
  - Tek sınıf içeren etiket partilerinde SGDClassifier hata veriyordu; artık
    sabit tahminci kullanılır ve olasılıklar sınıf sırasından bağımsız okunur.

Referans:
- Kolter & Maloof, "Dynamic Weighted Majority" (JMLR 2007)
"""

from collections import deque
from typing import Dict, List
import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import SGDClassifier
from sklearn.metrics import accuracy_score


class DynamicBuffer:
    """Erken uyarı anından sonra gelen verileri depolayan dinamik FIFO tamponu."""

    def __init__(self, max_size: int = 2000):
        self.max_size = max_size
        self.buffer = deque(maxlen=max_size)

    def add(self, sample_id: int, features: np.ndarray, prediction: int):
        self.buffer.append({"sample_id": sample_id, "features": features, "prediction": prediction})

    def get_all(self) -> List[Dict]:
        return list(self.buffer)

    def clear(self):
        self.buffer.clear()

    def __len__(self):
        return len(self.buffer)


def _positive_proba(clf, X: np.ndarray) -> np.ndarray:
    """Sınıflandırıcının Y=1 olasılığını, classes_ sırasından bağımsız döndürür."""
    proba = clf.predict_proba(X)
    classes = list(clf.classes_)
    if 1 in classes:
        return proba[:, classes.index(1)]
    return np.zeros(len(X))


class DWMEnsemble:
    """
    Dynamic Weighted Majority (parti tabanlı) ikili sınıflandırma topluluğu.

    Parametreler:
    -------------
    beta : float      Hata başına ağırlık çarpanı (0 < beta < 1).
    theta : float     Budama eşiği (normalize ağırlık < theta ise uzman silinir).
    max_experts : int Topluluktaki en fazla uzman sayısı.
    """

    def __init__(self, beta: float = 0.5, theta: float = 0.01, max_experts: int = 5, random_state: int = 42):
        if not 0.0 < beta < 1.0:
            raise ValueError("beta (0, 1) aralığında olmalı.")
        self.beta = beta
        self.theta = theta
        self.max_experts = max_experts
        self.random_state = random_state
        self.experts: List = []
        self.log_weights: List[float] = []

    @property
    def weights(self) -> List[float]:
        return list(np.exp(self.log_weights))

    def add_expert(self, X: np.ndarray, y: np.ndarray):
        """Gecikmeli gelen etiketli veriyle yeni uzman eğitir ve topluluğa katar."""
        if len(np.unique(y)) < 2:
            clf = DummyClassifier(strategy="most_frequent").fit(X, y)
        else:
            clf = SGDClassifier(loss="log_loss", random_state=self.random_state).fit(X, y)

        if len(self.experts) >= self.max_experts:
            worst = int(np.argmin(self.log_weights))
            self.experts.pop(worst)
            self.log_weights.pop(worst)

        self.experts.append(clf)
        self.log_weights.append(0.0)  # yeni uzman ağırlığı = 1 (normalize ölçekte en yüksek)

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        """Ağırlıklı ortalama Y=1 olasılığı."""
        if not self.experts:
            return np.zeros(len(X))
        w = np.exp(np.array(self.log_weights) - max(self.log_weights))
        w = w / w.sum()
        return sum(wi * _positive_proba(clf, X) for wi, clf in zip(w, self.experts))

    def predict(self, X: np.ndarray) -> np.ndarray:
        return (self.predict_proba(X) >= 0.5).astype(int)

    def update_weights(self, X: np.ndarray, y: np.ndarray):
        """
        Doğrulanmış (gecikmeli) etiketlerle DWM ağırlık güncellemesi:
        log w_i += hata_sayısı_i * log(beta), ardından normalize ve budama.
        """
        if not self.experts:
            return
        log_beta = np.log(self.beta)
        for i, clf in enumerate(self.experts):
            n_errors = int(np.sum(clf.predict(X) != y))
            self.log_weights[i] += n_errors * log_beta

        top = max(self.log_weights)
        self.log_weights = [lw - top for lw in self.log_weights]

        keep = [i for i, lw in enumerate(self.log_weights) if lw >= np.log(self.theta)]
        if not keep:
            keep = [int(np.argmax(self.log_weights))]
        self.experts = [self.experts[i] for i in keep]
        self.log_weights = [self.log_weights[i] for i in keep]


# Geriye dönük uyumluluk
SimpleEnsembleClassifier = DWMEnsemble


if __name__ == "__main__":
    print("=" * 60)
    print("DWM Adaptif Topluluk Testi")
    print("=" * 60)
    rng = np.random.default_rng(42)
    ens = DWMEnsemble()

    X1 = rng.normal(size=(200, 10)); y1 = (X1[:, 0] > 0).astype(int)
    ens.add_expert(X1, y1)
    print(f"Kavram 1 | Doğruluk: {accuracy_score(y1, ens.predict(X1)):.2f}")

    # Kavram kayması: karar sınırı ters döner
    X2 = rng.normal(size=(200, 10)); y2 = (X2[:, 0] < 0).astype(int)
    print(f"Kayma sonrası (adaptasyonsuz) doğruluk: {accuracy_score(y2, ens.predict(X2)):.2f}")
    ens.add_expert(X2, y2)
    ens.update_weights(X2, y2)
    print(f"Adaptasyon sonrası doğruluk: {accuracy_score(y2, ens.predict(X2)):.2f} | "
          f"Uzman sayısı: {len(ens.experts)} | Ağırlıklar: {np.round(ens.weights, 3)}")
