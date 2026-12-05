"""
Hafta 11 / T7 — PUDD'ye etiket gecikmesi (L > 0)
=================================================
Soru: Etiketli PUDD'ye etiketler L örnek (D = L/500 parça) gecikmeyle verilirse kaymayı ne kadar geç yakalar ve
sınıflandırıcı doğruluğu ne kadar düşer? (Etiketsiz yöntemle adil karşılaştırma: bizim yöntem bu akışta kör,
çünkü P(X) sabit — bkz. S5. Bu test etiketli yöntemin gecikmeye duyarlılığını ölçer.)

Gecikme modeli (PUDD/main.py bellekte; repo değişmez — run_pudd_light.py ile aynı yaklaşım):
  t anında yalnızca s = t − D parçasına kadar etiket vardır. RealEnv.step yerine aşağıdaki `__gecikmeli_step__`:
    - Alarm (action = 1) varsa yeniden eğitim son etiketli parçalarla: X[s − bölünme : s]   (orijinal: X[t − b : t])
    - Canlı doğruluk: güncel model ile X[t] (etiket yalnızca DEĞERLENDİRME için; dedektöre verilmez)
    - Dedektör: s ≥ 1 ise X[s] tahmin edilir, artıkları EI-kmeans'e eklenir, p-değeri hesaplanır, X[s] ile eğitilir
  D = 0 iken orijinal step ile birebir aynı sıradır (tahmin → p-değeri → eğitim).
Alarm zamanı: i. eylem, i. adımdaki durumdan seçilir → alarm parçası i (akış zamanı).
Değerlendirme: Cerqueira, max_delay = 2500 (standart) ve 2500 + L (gecikmeye göre kaydırılmış tolerans).

Çalıştırma (kod/ içinde, ana .venv, GPU):
  .venv\\Scripts\\python.exe scripts\\run_week11_pudd_gecikmeli.py --bolum 30 --gecikmeler 0 500 5000
Çıktı: results/week11/pudd_gecikmeli_{kosular,ozet}.csv (her gecikme bitince yazılır; kaldığı yerden devam eder)
"""
import argparse
import contextlib
import os
import sys
import time

import numpy as np
import pandas as pd

KOD = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, KOD)
sys.path.insert(0, os.path.join(KOD, "dis_testler"))
sys.path.insert(0, os.path.dirname(__file__))
import run_pudd_light as rpl  # noqa: E402

CIKTI = os.path.join(KOD, "results", "week11")
PARCA = rpl.PARCA

GECIKMELI_STEP = '''
def __gecikmeli_step__(self, action):
    D = __D__
    t = self.timestep
    if t == 0:
        self.classifier.train(self.X[0], self.y[0], self.y)
        min_pvalue = 1
        acc = 0.5
        reward = acc * 100
        state = torch.FloatTensor([acc, np.log10(min_pvalue + 1e-100)]).to(device)
        self.accs.append(acc)
        self.timestep += 1
        return np.log10(min_pvalue + 1e-100), reward, False, {}, state
    s = t - D
    if action == 1 and s >= 1:
        self.ei_detector.residuals_chunks = []
        self.ei_detector.accs = []
        self.ei_detector.correct_pred = []
        b = max(0, s - self.ei_detector.ei_split_point)
        recent_x = self.X[b:s].reshape((-1, 3, 32, 32))
        recent_y = self.y[b:s].reshape((-1))
        self.classifier.train(recent_x, recent_y, self.y)
        self.classifier.finetune(recent_x, recent_y, self.y)
    _, acc_canli, res_t, cor_t, _ = self.classifier.predict(self.X[t], self.y[t])
    if s >= 1:
        if D == 0:
            acc_e, residuals, correct = acc_canli, res_t, cor_t
        else:
            _, acc_e, residuals, correct, _ = self.classifier.predict(self.X[s], self.y[s])
        self.ei_detector.accs.append(acc_e)
        self.ei_detector.residuals_chunks.append(residuals)
        self.ei_detector.correct_pred.append(correct)
        min_pvalue = self.ei_detector.compute_pvalue(self.dataset_name) if acc_e >= 0.01 else 0
        if args.continual:
            self.classifier.train(self.X[s], self.y[s], self.y)
    else:
        min_pvalue = 1
    reward = acc_canli * 100
    self.accs.append(acc_canli)
    self.timestep += 1
    done = self.timestep >= self.n_chunks
    state = torch.FloatTensor([acc_canli, np.log10(min_pvalue + 1e-100)]).to(device)
    return np.log10(min_pvalue + 1e-100), reward, done, {}, state

RealEnv.step = __gecikmeli_step__

'''


def pudd_gecikmeli(goruntu, etiket, bolum, D, log):
    import torch
    akislar = {}

    def yukleyici(name, chunk_size, n_chunks, seed, drift_every_k_chunks):
        idx, y, ilgi = rpl.akis_uret(etiket, int(seed))
        akislar[int(seed)] = (idx, y, ilgi)
        return rpl.LazyChunks(goruntu, idx), torch.from_numpy(y), len(idx)

    kaynak = open(os.path.join(rpl.PUDD, "main.py"), encoding="utf-8").read()
    degisim = [("from load_dataset import load_dataset_with_drift", "load_dataset_with_drift = __yukleyici__"),
               ("num_episodes = 100", f"num_episodes = {bolum}"),
               ("file_path='./result.csv'", f"file_path={os.path.join(CIKTI, 'pudd_gecikmeli_result.csv')!r}"),
               ("class NormalizeSecondTerm(", GECIKMELI_STEP.replace("__D__", str(D)) + "class NormalizeSecondTerm(")]
    for a, b in degisim:
        assert kaynak.count(a) == 1, f"PUDD/main.py beklenen satırı içermiyor: {a}"
        kaynak = kaynak.replace(a, b)
    sys.argv = ["main.py", "--dataset_name", "cifar10", "--classifier_name", "resnet18", "--continual", "True",
                "--threshold", "-3"]
    if rpl.PUDD not in sys.path:
        sys.path.insert(0, rpl.PUDD)
    ad = {"__name__": "pudd_main", "__yukleyici__": yukleyici}
    with contextlib.redirect_stdout(log):
        exec(compile(kaynak, os.path.join(rpl.PUDD, "main.py"), "exec"), ad)
    return ad["record"], akislar


def main(a):
    import ortak
    from torchvision import datasets
    os.makedirs(CIKTI, exist_ok=True)
    yol = os.path.join(CIKTI, "pudd_gecikmeli_kosular.csv")
    eski = pd.read_csv(yol) if os.path.exists(yol) else pd.DataFrame()
    ds = datasets.CIFAR10(root=os.path.join(KOD, "data", "raw"), train=True, download=False)
    goruntu, etiket = ds.data, np.asarray(ds.targets)
    gomme = np.load(ortak.OZNITELIK).astype(np.float32)
    for L in a.gecikmeler:
        if len(eski) and ((eski.L == L).sum() >= a.bolum):
            print(f"L={L}: zaten var, atlandı", flush=True)
            continue
        D = L // PARCA
        bas = time.time()
        with open(os.path.join(CIKTI, f"pudd_gecikmeli_log_L{L}.txt"), "w", encoding="utf-8") as log:
            record, akislar = pudd_gecikmeli(goruntu, etiket, a.bolum, D, log)
        satir = []
        for e in range(a.bolum):
            idx, y, ilgi = akislar[e]
            kaymalar = rpl.gercek_kaymalar(ilgi)
            pen = [gomme[p] for p in idx]
            al = [i for i, ac in enumerate(record.actions_selected_by_agent[e]) if ac == 1]
            dog = record.timestep_acc[e]
            r = dict(L=L, D_parca=D, bolum_tohum=e, kayma_sayisi=len(kaymalar), ort_dogruluk=float(np.mean(dog[1:])),
                     alarm_parcalari=" ".join(map(str, al)), kayma_parcalari=" ".join(map(str, kaymalar)))
            for ad, md in [("std", 2500), ("kaydirilmis", 2500 + L)]:
                akis = ortak.Akis(ad="pudd", pencereler=pen, gercek=[(k * PARCA, k * PARCA) for k in kaymalar],
                                  gercek_parca=kaymalar)
                m = ortak.degerlendir([c * PARCA + PARCA - 1 for c in al], akis, md)
                for k in ["episode_recall", "f1", "mdt_parca", "far"]:
                    r[f"{k}_{ad}"] = m[k]
            r["toplam_alarm"] = len(al)
            satir.append(r)
        eski = pd.concat([eski[eski.L != L] if len(eski) else eski, pd.DataFrame(satir)], ignore_index=True)
        eski.to_csv(yol, index=False)
        print(f"[{time.strftime('%H:%M:%S')}] L={L} (D={D}) {a.bolum} bölüm: {time.time() - bas:.0f} s", flush=True)
    oz = eski.groupby("L")[["ort_dogruluk", "toplam_alarm", "episode_recall_std", "f1_std", "mdt_parca_std", "far_std",
                            "episode_recall_kaydirilmis", "f1_kaydirilmis", "mdt_parca_kaydirilmis"]].mean().round(3)
    oz.insert(0, "bolum", eski.groupby("L").bolum_tohum.nunique())
    oz.to_csv(os.path.join(CIKTI, "pudd_gecikmeli_ozet.csv"))
    print(oz.T.to_string())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--bolum", type=int, default=30)
    p.add_argument("--gecikmeler", type=int, nargs="+", default=[0, 500, 5000])
    main(p.parse_args())
