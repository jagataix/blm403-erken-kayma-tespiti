"""
stream_generator.py
===================
CIFAR-10-CD (Concept Drift) Görsel Veri Akış Simülatörü

Bu modül, CIFAR-10 veri kümesini 100 parçalık (her parça 500 görsel) bir veri
akışına dönüştürür. Kullanıcı ilgisini (pozitif/negatif sınıflar) simüle etmek için
3 sınıf pozitif (Y=1) ve 7 sınıf negatif (Y=0) olarak etiketlenir.
Parçalar arasındaki kavram kayması, pozitif sınıf kümesinin zamanla değişmesiyle
modellenir.

İKİ SENARYO (Hafta 7 düzeltmesi)
--------------------------------
1) scenario="concept"  (orijinal PUDD CIFAR-10-CD kurgusu)
   Her parçada her sınıftan EŞİT sayıda görsel bulunur. Kayma anında yalnızca
   hangi sınıfların "pozitif" sayıldığı değişir:
       P(X) sabit,  P(Y|X) değişir   -> SAF GERÇEK KAVRAM KAYMASI
   Etiket kullanmayan hiçbir yöntem (MMD, Wasserstein, belirsizlik vb.) bu
   kaymayı teorik olarak göremez; ancak (gecikmeli) etiketlerle yakalanabilir.
   Deneylerde NEGATİF KONTROL olarak kullanılır.

2) scenario="prior"  (ilgiye bağlı sınıf-öncülü / kovaryat kayması)
   Kullanıcının ilgilendiği (pozitif) sınıflardan akışta DAHA FAZLA görsel
   görülür (öneri sistemi mantığı). Pozitif sınıflar parçanın `positive_share`
   kadarını oluşturur. İlgi değişince görülen görsellerin dağılımı da değişir:
       P(X) değişir,  P(Y|X) değişir -> etiketsiz tespit MÜMKÜN
   Önerilen ResNet-18 + MMD erken uyarı motorunun değerlendirildiği senaryodur.

Referanslar:
- Lu et al., PUDD (AAAI 2025) - CIFAR-10-CD kurgusu
- Hu et al., "No Free Lunch Theorem for Concept Drift Detection" (2020)
"""

import os
from typing import Dict, Generator, List, Optional, Set, Tuple
import numpy as np
import torch


CIFAR10_CLASSES = [
    "airplane", "automobile", "bird", "cat", "deer",
    "dog", "frog", "horse", "ship", "truck"
]

SCENARIOS = ("concept", "prior")


class CIFAR10StreamGenerator:
    """
    CIFAR-10 veri kümesinden kavram kayması akışı üreten simülatör.

    - 50.000 eğitim görüntüsünden `num_chunks` (varsayılan 100) parça üretir.
    - Her parça `chunk_size` (varsayılan 500) görüntü içerir.
    - `num_positive_classes` (varsayılan 3) sınıf pozitif (Y=1), kalanlar negatif.
    - Kayma anında bir pozitif sınıf çıkarılır, yerine bir negatif sınıf eklenir.
    """

    def __init__(
        self,
        data_dir: str = "./data/raw",
        num_chunks: int = 100,
        chunk_size: int = 500,
        num_positive_classes: int = 3,
        drift_probability: float = 0.25,
        drift_points: Optional[List[int]] = None,
        scenario: str = "concept",
        positive_share: float = 0.6,
        random_seed: int = 42,
        download: bool = True,
        data: Optional[Tuple[torch.Tensor, np.ndarray]] = None,
    ):
        """
        Parametreler:
        -------------
        data_dir : str
            CIFAR-10 verilerinin indirileceği / okunacağı dizin.
        num_chunks, chunk_size : int
            Parça sayısı ve parça başına görsel sayısı.
        num_positive_classes : int
            Pozitif kabul edilecek sınıf sayısı.
        drift_probability : float
            `drift_points` verilmezse her parçada kayma olasılığı (rastgele kayma).
        drift_points : Optional[List[int]]
            Deterministik kayma parçaları (örn: [20, 40, 60, 80]). Deneylerde
            zemin gerçeği net olsun diye bu kullanılmalıdır.
        scenario : str
            "concept" (yalnızca P(Y|X) kayar) veya "prior" (P(X) de kayar).
        positive_share : float
            "prior" senaryosunda pozitif sınıfların parçadaki toplam payı.
            (Dengeli durumda bu pay num_positive_classes/10 = 0.3'tür.)
        random_seed : int
            Yeniden üretilebilirlik tohumu.
        download : bool
            Veri seti yoksa indirilsin mi.
        data : Optional[(images, labels)]
            Test amaçlı hazır veri enjeksiyonu. Verilirse CIFAR-10 yüklenmez.
            images: (N, 3, H, W) float tensör, labels: (N,) int dizi.
        """
        if scenario not in SCENARIOS:
            raise ValueError(f"scenario {SCENARIOS} değerlerinden biri olmalı, alınan: {scenario}")
        if scenario == "prior" and not (0.0 < positive_share < 1.0):
            raise ValueError("positive_share (0, 1) aralığında olmalı.")

        self.data_dir = data_dir
        self.num_chunks = num_chunks
        self.chunk_size = chunk_size
        self.num_positive_classes = num_positive_classes
        self.drift_probability = drift_probability
        self.drift_points = set(drift_points) if drift_points is not None else None
        self.scenario = scenario
        self.positive_share = positive_share
        self.random_seed = random_seed
        self.download = download

        self.rng = np.random.RandomState(random_seed)

        if data is not None:
            self.images, self.multiclass_labels = data[0], np.asarray(data[1])
        else:
            self._load_cifar10()
        self._index_classes()

        # Başlangıç pozitif sınıfları (numpy int yerine düz Python int)
        self.current_positive_classes: Set[int] = set(
            int(c) for c in self.rng.choice(10, size=self.num_positive_classes, replace=False)
        )

        self.drift_history: List[Dict] = []

    # ------------------------------------------------------------------ #
    # Veri yükleme
    # ------------------------------------------------------------------ #
    def _load_cifar10(self):
        """
        CIFAR-10 eğitim kümesini yükler.
        Not: Örnekleri tek tek `cifar[i]` ile dönüştürmek yerine ham uint8 dizisi
        doğrudan tensöre çevrilir (ToTensor ile birebir aynı sonuç, ~50x hızlı).
        """
        from torchvision import datasets

        os.makedirs(self.data_dir, exist_ok=True)
        cifar = datasets.CIFAR10(root=self.data_dir, train=True, download=self.download)
        # (50000, 32, 32, 3) uint8 -> (50000, 3, 32, 32) float32 [0, 1]
        self.images = torch.from_numpy(cifar.data).permute(0, 3, 1, 2).contiguous().float().div_(255.0)
        self.multiclass_labels = np.array(cifar.targets)

    def _index_classes(self):
        """Sınıflara göre indeksleri gruplar ve karıştırır."""
        self.class_indices: Dict[int, List[int]] = {c: [] for c in range(10)}
        for idx, lbl in enumerate(self.multiclass_labels):
            self.class_indices[int(lbl)].append(idx)
        for c in range(10):
            self.rng.shuffle(self.class_indices[c])
        self.class_pointers = {c: 0 for c in range(10)}

    # ------------------------------------------------------------------ #
    # Kayma mekanizması
    # ------------------------------------------------------------------ #
    def _apply_drift(self, chunk_id: int) -> bool:
        """Bir pozitif sınıfı çıkarıp yerine bir negatif sınıf ekler."""
        if chunk_id == 0:
            return False

        if self.drift_points is not None:
            should_drift = chunk_id in self.drift_points
        else:
            should_drift = self.rng.rand() < self.drift_probability

        if not should_drift:
            return False

        negative_classes = sorted(set(range(10)) - self.current_positive_classes)
        dropped_class = int(self.rng.choice(sorted(self.current_positive_classes)))
        added_class = int(self.rng.choice(negative_classes))
        self.current_positive_classes.remove(dropped_class)
        self.current_positive_classes.add(added_class)
        return True

    def class_counts(self) -> Dict[int, int]:
        """
        Mevcut ilgi durumuna göre parça içindeki sınıf başına örnek sayıları.
        "concept": her sınıftan chunk_size/10.
        "prior"  : pozitiflere toplam positive_share, negatiflere kalan pay
                   (en büyük kalan yöntemiyle tam sayıya yuvarlanır).
        """
        if self.scenario == "concept":
            shares = np.full(10, 1.0 / 10)
        else:
            n_pos = len(self.current_positive_classes)
            shares = np.array([
                self.positive_share / n_pos if c in self.current_positive_classes
                else (1.0 - self.positive_share) / (10 - n_pos)
                for c in range(10)
            ])

        raw = shares * self.chunk_size
        counts = np.floor(raw).astype(int)
        remainder = self.chunk_size - counts.sum()
        if remainder > 0:
            order = np.argsort(-(raw - counts), kind="stable")
            counts[order[:remainder]] += 1
        return {c: int(counts[c]) for c in range(10)}

    def _take_from_class(self, c: int, needed: int) -> List[int]:
        """Sınıf c'nin karıştırılmış indeks listesinden sıradaki `needed` örneği alır."""
        ptr = self.class_pointers[c]
        pool = self.class_indices[c]
        if ptr + needed <= len(pool):
            self.class_pointers[c] = ptr + needed
            return pool[ptr:ptr + needed]
        # Liste bitti: kalanları al, yeniden karıştır, baştan devam et
        taken = pool[ptr:]
        self.rng.shuffle(pool)
        rest = needed - len(taken)
        self.class_pointers[c] = rest
        return taken + pool[:rest]

    def _sample_chunk_data(self) -> Tuple[torch.Tensor, np.ndarray, np.ndarray, np.ndarray]:
        """Döndürür: (görseller, çok sınıflı etiketler, ikili etiketler, veri indeksleri)."""
        selected: List[int] = []
        for c, n in self.class_counts().items():
            if n > 0:
                selected.extend(self._take_from_class(c, n))

        selected_arr = np.array(selected, dtype=np.int64)
        self.rng.shuffle(selected_arr)

        chunk_images = self.images[torch.from_numpy(selected_arr)]
        chunk_multiclass = self.multiclass_labels[selected_arr]
        chunk_binary = np.isin(chunk_multiclass, list(self.current_positive_classes)).astype(np.int64)
        return chunk_images, chunk_multiclass, chunk_binary, selected_arr

    # ------------------------------------------------------------------ #
    # Akış
    # ------------------------------------------------------------------ #
    def stream(self) -> Generator[Dict, None, None]:
        """
        Her adımda bir parça döndürür:
        {
            "chunk_id", "images" (chunk_size, 3, 32, 32), "multiclass_labels",
            "binary_labels", "indices" (CIFAR-10 eğitim kümesi indeksleri),
            "positive_classes", "positive_class_names", "drift_occurred"
        }
        """
        for chunk_id in range(self.num_chunks):
            drift_occurred = self._apply_drift(chunk_id)
            images, multiclass, binary, indices = self._sample_chunk_data()
            pos = sorted(self.current_positive_classes)
            names = [CIFAR10_CLASSES[c] for c in pos]

            self.drift_history.append({
                "chunk_id": chunk_id,
                "positive_classes": pos,
                "positive_class_names": names,
                "drift_occurred": drift_occurred,
                "positive_ratio": float(np.mean(binary)),
            })

            yield {
                "chunk_id": chunk_id,
                "images": images,
                "multiclass_labels": multiclass,
                "binary_labels": binary,
                "indices": indices,
                "positive_classes": set(pos),
                "positive_class_names": names,
                "drift_occurred": drift_occurred,
            }

    def get_drift_ground_truth(self) -> List[int]:
        """Kavram kaymasının gerçekleştiği parça indeksleri."""
        return [item["chunk_id"] for item in self.drift_history if item["drift_occurred"]]


if __name__ == "__main__":
    print("=" * 60)
    print("CIFAR-10-CD Akış Simülatörü Testi")
    print("=" * 60)
    for scenario in SCENARIOS:
        print(f"\n--- Senaryo: {scenario} ---")
        generator = CIFAR10StreamGenerator(
            data_dir="./data/raw", num_chunks=10, chunk_size=100,
            drift_points=[3, 7], scenario=scenario, random_seed=42,
        )
        for chunk in generator.stream():
            print(
                f"Chunk {chunk['chunk_id']:02d} | "
                f"Pozitif Oranı: {np.mean(chunk['binary_labels']):.2f} | "
                f"Pozitif Sınıflar: {chunk['positive_class_names']} | "
                f"Drift: {chunk['drift_occurred']}"
            )
    print("\nTest başarıyla tamamlandı.")
