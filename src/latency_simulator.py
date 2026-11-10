"""
latency_simulator.py
====================
Doğrulama Gecikmesi (Verification Latency) Simülatörü

Bu modül, akan veride etiketlerin sisteme anında değil, L adımlık gecikmeyle
(verification latency / delayed feedback) ulaştığı gerçekçi senaryoyu modeller.
Örnekler geldikçe bir kuyruğa (queue) alınır ve ancak t + L anında etiketi
doğrulama için serbest bırakılır.

Referanslar:
- Cerqueira et al., "Evaluating Concept Drift Detectors Under Verification Latency" (TKDE 2026)
- BLM403 Araştırma Problemleri 9. Hafta Planı
"""

from collections import deque
from typing import Any, Dict, List, Optional, Tuple


class LatencyQueue:
    """
    Doğrulama gecikmesi (verification latency) kuyruğu.
    Örnekler t anında girer, t + latency anında dışarı verilir.
    """

    def __init__(self, latency: int = 1000):
        """
        Parametreler:
        -------------
        latency : int
            Gecikme adım sayısı (L). Örn: 500, 1000, 5000 adım.
        """
        self.latency = latency
        self.queue = deque()
        self.current_step = 0

    def push(self, sample_id: int, features: Any, true_label: int, timestamp: Optional[int] = None):
        """Kuyruğa yeni bir örnek ekler."""
        t = self.current_step if timestamp is None else timestamp
        release_time = t + self.latency
        self.queue.append({
            "sample_id": sample_id,
            "features": features,
            "true_label": true_label,
            "arrival_time": t,
            "release_time": release_time
        })
        self.current_step += 1

    def pop_ready(self, current_time: Optional[int] = None) -> List[Dict]:
        """Gecikme süresi dolmuş ve etiketi açığa çıkmış örnekleri döndürür."""
        now = self.current_step if current_time is None else current_time
        ready_samples = []

        while self.queue and self.queue[0]["release_time"] <= now:
            ready_samples.append(self.queue.popleft())

        return ready_samples

    def pending_count(self) -> int:
        """Kuyrukta bekleyen (etiketi henüz gelmemiş) örnek sayısı."""
        return len(self.queue)


if __name__ == "__main__":
    print("=" * 60)
    print("Doğrulama Gecikmesi (Latency) Simülatörü Testi")
    print("=" * 60)
    sim = LatencyQueue(latency=5)

    for step in range(10):
        sim.push(sample_id=step, features=[step * 0.1], true_label=step % 2)
        ready = sim.pop_ready()
        ready_ids = [r["sample_id"] for r in ready]
        print(f"Adım {step:02d} | Kuyruktaki: {sim.pending_count():02d} | Etiketi Gelenler: {ready_ids}")

    print("Test başarıyla tamamlandı.")
