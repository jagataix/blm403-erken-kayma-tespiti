"""
Hafta 10 — G4: PUDD (Lu ve ark., 2025) CIFAR-10 hafif kıyaslama koşusu
=====================================================================
Sorun (Hafta 9): PUDD'nin cifar10_preprocess.ipynb'si 50.000 normalize görseli tek bir float32 x.pth dosyasında
tutuyor (~600 MB; yükleyince bellekte bir kopya daha). Yerelde boş RAM 0.8–2 GB.

Çözüm (repo DEĞİŞTİRİLMEDEN):
  1) Akış, notebook'taki mantıkla birebir üretilir (her parça 10 sınıftan 50'şer görsel = 500, tekrarsız; "ilgi"
     sınıfları [0, 1, 2] ile başlayıp Markov zinciriyle değişir; etiket = görselin sınıfı ilgi kümesinde mi).
     Farklar: (a) tohum verilir (notebook tohumsuz), (b) görseller bellekte uint8 tutulur ve her parça yalnızca
     istendiğinde normalize float32'ye çevrilir (LazyChunks). Bellek ~150 MB.
  2) PUDD/main.py kaynak metni okunur ve yalnızca üç satır bellekte değiştirilerek çalıştırılır:
       - load_dataset_with_drift -> LazyChunks döndüren yükleyici
       - num_episodes = 100      -> --bolum (varsayılan 3; her bölüm farklı tohumla yeni akış)
       - result.csv yolu         -> kod/results/week10/pudd_result.csv (repodaki dosyaya yazılmaz)
     Sınıflandırıcı (önceden eğitilmiş ResNet-18, her parçada 10 adım eğitim), EI-kmeans p-değeri ve eşik
     (threshold = -3) PUDD'nin kendi varsayılanlarıdır.
  3) Aynı akışta (aynı görseller) BİZİM iki etiketsiz dedektörümüz de koşar (ResNet-18 gömme önbelleği).

Not: Bu akışta her parça sınıf-dengeli olduğu için P(X) sabittir; kayma yalnızca etiket kuralında (P(Y|X)).
Bizim "concept" senaryomuzun eşdeğeridir: etiketsiz yöntemin görememesi, etiketli PUDD'nin görmesi beklenir.
PUDD etiketleri ANINDA alır (gecikme yok).

Çalıştırma (kod/ içinde, ana .venv, GPU):  .venv\\Scripts\\python.exe scripts\\run_pudd_light.py --bolum 3
Çıktı: results/week10/pudd_kosular.csv, pudd_parca_dogruluk.csv, pudd_ozet.csv, pudd_log.txt
"""

import argparse
import contextlib
import io
import os
import sys
import time

import numpy as np

KOD = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PROJE = os.path.dirname(KOD)
PUDD = os.path.join(PROJE, "PUDD")
CIKTI = os.path.join(KOD, "results", "week10")
sys.path.insert(0, KOD)
sys.path.insert(0, os.path.join(KOD, "dis_testler"))
PARCA, PARCA_SAYISI = 500, 100
ORT, STD = (0.4914, 0.4822, 0.4465), (0.2023, 0.1994, 0.2010)   # notebook'taki Normalize


class Interest:
    """cifar10_preprocess.ipynb'deki Interest sınıfı (birebir)."""

    def __init__(self):
        self.current = [0, 1, 2]
        self.markov = self.generate_markov_matrix(10)
        self.interest_history = [[0, 1, 2]]

    def generate_markov_matrix(self, size=10):
        matrix = np.random.rand(size, size)
        np.fill_diagonal(matrix, matrix.diagonal() + 100)
        return matrix / matrix.sum(axis=1)[:, np.newaxis]

    def one_hot_encode(self, index, size=10):
        v = np.zeros(size)
        v[index] = 1
        return v

    def sample_new_interests(self):
        yeni = []
        for interest in self.current:
            p = np.dot(self.one_hot_encode(interest), self.markov)
            yeni.append(np.random.choice(range(self.markov.shape[1]), p=p))
        self.current = yeni
        self.interest_history.append(yeni)
        return yeni


def akis_uret(etiket, tohum):
    """Notebook mantığı: parça indeksleri, ikili etiketler, her parçanın ilgi kümesi."""
    np.random.seed(tohum)
    sinif = {i: list(np.where(etiket == i)[0]) for i in range(10)}
    idx = []
    for _ in range(len(etiket) // PARCA):
        parca = []
        for c in sinif:
            sec = np.random.choice(sinif[c], PARCA // 10, replace=False)
            parca.extend(sec)
            s = set(sec.tolist())
            sinif[c] = [i for i in sinif[c] if i not in s]        # notebook ile aynı sıra korunur
        idx.append(parca)
    idx = np.array(idx)
    interest = Interest()
    y, ilgi = [], []
    for p in idx:
        ilgi.append(sorted(int(v) for v in interest.current))
        y.append((np.isin(etiket[p], interest.current)).astype(np.int64))
        interest.sample_new_interests()
    return idx, np.stack(y), ilgi


class LazyChunks:
    """PUDD'nin self.X[t] ve self.X[a:b].reshape(...) erişimleri için, uint8'den istendiğinde normalize eder."""

    def __init__(self, goruntu, idx):
        import torch
        self.torch, self.g, self.idx = torch, goruntu, idx
        self.ort = torch.tensor(ORT).view(1, 3, 1, 1)
        self.std = torch.tensor(STD).view(1, 3, 1, 1)
        self.shape = (len(idx), PARCA, 3, 32, 32)

    def _parca(self, t):
        x = self.torch.from_numpy(self.g[self.idx[t]]).permute(0, 3, 1, 2).float() / 255.0
        return (x - self.ort) / self.std

    def __len__(self):
        return len(self.idx)

    def __getitem__(self, k):
        if isinstance(k, slice):
            return self.torch.stack([self._parca(t) for t in range(*k.indices(len(self)))])
        return self._parca(k)


def gercek_kaymalar(ilgi):
    return [c for c in range(1, len(ilgi)) if set(ilgi[c]) != set(ilgi[c - 1])]


def pudd_calistir(goruntu, etiket, bolum, log):
    """PUDD/main.py'yi bellekte üç değişiklikle çalıştırır; record nesnesini ve akışları döndürür."""
    import torch
    akislar = {}

    def yukleyici(name, chunk_size, n_chunks, seed, drift_every_k_chunks):
        idx, y, ilgi = akis_uret(etiket, int(seed))
        akislar[int(seed)] = (idx, y, ilgi)
        return LazyChunks(goruntu, idx), torch.from_numpy(y), len(idx)

    kaynak = open(os.path.join(PUDD, "main.py"), encoding="utf-8").read()
    degisim = [("from load_dataset import load_dataset_with_drift", "load_dataset_with_drift = __yukleyici__"),
               ("num_episodes = 100", f"num_episodes = {bolum}"),
               ("file_path='./result.csv'", f"file_path={os.path.join(CIKTI, 'pudd_result.csv')!r}")]
    for a, b in degisim:
        assert kaynak.count(a) == 1, f"PUDD/main.py beklenen satırı içermiyor: {a}"
        kaynak = kaynak.replace(a, b)
    sys.argv = ["main.py", "--dataset_name", "cifar10", "--classifier_name", "resnet18", "--continual", "True",
                "--threshold", "-3"]
    sys.path.insert(0, PUDD)
    ad_alani = {"__name__": "pudd_main", "__yukleyici__": yukleyici}
    with contextlib.redirect_stdout(log):
        exec(compile(kaynak, os.path.join(PUDD, "main.py"), "exec"), ad_alani)
    return ad_alani["record"], akislar


def degerlendir(alarm_parcalari, kaymalar, oznitelik_parcalari):
    import ortak
    akis = ortak.Akis(ad="pudd_cifar", pencereler=oznitelik_parcalari,
                      gercek=[(d * PARCA, d * PARCA) for d in kaymalar], gercek_parca=kaymalar)
    return ortak.degerlendir([c * PARCA + PARCA - 1 for c in alarm_parcalari], akis, 2500)


def main(a):
    import csv
    import ortak
    from src.drift_engine import EarlyDriftDetector
    from torchvision import datasets
    os.makedirs(CIKTI, exist_ok=True)
    ds = datasets.CIFAR10(root=os.path.join(KOD, "data", "raw"), train=True, download=False)
    goruntu, etiket = ds.data, np.asarray(ds.targets)
    gomme = np.load(ortak.OZNITELIK).astype(np.float32)
    bas = time.time()
    with open(os.path.join(CIKTI, "pudd_log.txt"), "w", encoding="utf-8") as log:
        record, akislar = pudd_calistir(goruntu, etiket, a.bolum, log)
    print(f"PUDD {a.bolum} bölüm: {time.time() - bas:.0f} s", flush=True)

    satir, parca_dog = [], []
    for e in range(a.bolum):
        idx, y, ilgi = akislar[e]
        kaymalar = gercek_kaymalar(ilgi)
        pencereler = [gomme[p] for p in idx]
        eylem = record.actions_selected_by_agent[e]          # i. eylem, parça i gözlendikten sonra seçilir
        pudd_al = [i for i, ac in enumerate(eylem) if ac == 1]
        dog = record.timestep_acc[e]
        for c, v in enumerate(dog):
            parca_dog.append([e, c, round(float(v), 4)])
        m = degerlendir(pudd_al, kaymalar, pencereler)
        satir.append(dict(bolum_tohum=e, dedektor="PUDD (etiketli, anında etiket)", kayma_sayisi=len(kaymalar),
                          ort_dogruluk=round(float(np.mean(dog[1:])), 4), alarm_parcalari=" ".join(map(str, pudd_al)),
                          kayma_parcalari=" ".join(map(str, kaymalar)), **_m(m)))
        # PUDD üreteci parça içini sınıfa göre SIRALI bırakıyor (notebook'ta shuffle yorum satırı). Örnek örnek
        # çalışan bölge-ADWIN bunu kayma sanıyor; parça bazlı PUDD ve permütasyon testi etkilenmez. Bu yüzden
        # bölge-ADWIN hem orijinal sırada hem parça içi karıştırılmış sırada raporlanır.
        rng = np.random.default_rng(e)
        karisik = [w[rng.permutation(len(w))] for w in pencereler]
        for ded, ayar, pen in [("BİZİM MMD-permutasyon", dict(decision="permutation"), pencereler),
                               ("BİZİM MMD-ADWIN-bolge (PUDD sırası)", dict(decision="adwin", adwin_signal="cluster"),
                                pencereler),
                               ("BİZİM MMD-ADWIN-bolge (parça içi karıştırılmış)",
                                dict(decision="adwin", adwin_signal="cluster"), karisik)]:
            det = EarlyDriftDetector(pen[0], random_state=e, **ayar)
            al = [c for c in range(1, len(pen)) if det.update(pen[c])[1]]
            m = degerlendir(al, kaymalar, pencereler)
            satir.append(dict(bolum_tohum=e, dedektor=ded, kayma_sayisi=len(kaymalar), ort_dogruluk=None,
                              alarm_parcalari=" ".join(map(str, al)), kayma_parcalari=" ".join(map(str, kaymalar)),
                              **_m(m)))
    import pandas as pd
    d = pd.DataFrame(satir)
    d.to_csv(os.path.join(CIKTI, "pudd_kosular.csv"), index=False)
    pd.DataFrame(parca_dog, columns=["bolum_tohum", "parca", "dogruluk"]).to_csv(
        os.path.join(CIKTI, "pudd_parca_dogruluk.csv"), index=False)
    oz = d.groupby("dedektor")[["kayma_sayisi", "episode_recall", "f1", "mdt_parca", "far", "toplam_alarm",
                                "ort_dogruluk"]].mean().round(3)
    oz.to_csv(os.path.join(CIKTI, "pudd_ozet.csv"))
    print(oz.to_string())
    print(d[["bolum_tohum", "dedektor", "kayma_parcalari", "alarm_parcalari"]].to_string())


def _m(m):
    return {k: m[k] for k in ["episode_recall", "f1", "mdt_parca", "far", "toplam_alarm"]}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--bolum", type=int, default=3, help="PUDD bölüm sayısı (her biri farklı tohumla yeni akış)")
    main(p.parse_args())
