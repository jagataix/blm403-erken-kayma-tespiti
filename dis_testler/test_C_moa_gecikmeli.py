"""
Test C — Gecikmeli etiketli denetimli dedektörler (BrennoMello / MOA) ile karşılaştırma
=======================================================================================
Soru: Etiket bekleyen klasik dedektörler (DDM, EDDM, ADWIN, HDDM, STEPD, RDDM), etiketler
L örnek gecikmeyle geldiğinde kaymayı ne zaman yakalıyor; bizim etiketsiz yöntemimiz
onlardan ne kadar ÖNCE alarm veriyor (lead time)?

Düzenek repodaki ile aynıdır:
  java moa.DoTask "EvaluatePrequentialDelayedConceptDrift
      -l (moa.classifiers.drift.DetectionConceptDriftMethodClassifier -l trees.HoeffdingTree -d <dedektör>)
      -s (ArffFileStream -f <akış.arff>) -e (BasicPartiallyLabeledConceptDriftPerformanceEvaluator)
      -i <n> -f 500 -k <L> -p 1000 -m -z <tohum>"
  (repolar/comparation-partially-delay-drift/run_delay_experiments.py; yalnızca akış
   kaynağı repodaki sentetik Agrawal yerine bizim CIFAR-10-CD ARFF dosyamızdır)

- ARFF: ResNet-18 gömmeleri referans parçada öğrenilen PCA ile `--boyut` boyuta indirilir,
  sınıf = ikili ilgi etiketi (pozitif/negatif). MOA çıktısı 500 örnekte bir (1 parça) okunur;
  alarm zamanı bu çözünürlüktedir (pencere sonu).
- Gecikmeler: L = 1 (neredeyse anında), 500, 1000, 5000 örnek (= 0, 1, 2, 10 parça).
- Kabul penceresi (max_delay) varsayılan 9500 örnek = bir sonraki kaymaya kadar; böylece
  L=5000'deki gecikmeli dedektörler de tanım gereği elenmez (adil karşılaştırma).
- Beklenen tablo: 'prior'da bizim yöntem etiket gecikmesinden bağımsız erken;
  'concept'te yalnızca etiketli dedektörler (gecikmeyle) yakalayabilir.

Çıktılar: C_moa_kosular.csv, C_moa_ozet.csv, C_lead_time.csv, C_moa_grafik.png
Çalıştırma (kod/ içinde):  python dis_testler/test_C_moa_gecikmeli.py --tohum 3
"""

import argparse
import io
import os
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
import pandas as pd

import ortak

# Repodaki adlar (run_delay_experiments.py -> drift_detectors_params)
MOA_DEDEKTORLER = {
    "DDM": "DDM",
    "EDDM": "EDDM",
    "ADWIN": "ADWINChangeDetector",
    "HDDM_A": "HDDM_A_Test",
    "HDDM_W": "HDDM_W_Test",
    "STEPD": "STEPD",
    "RDDM": "RDDM",
}
# MOA komut satırı Türkçe karakterli yolları sorunlu işleyebilir -> ARFF'ler ASCII bir geçici klasörde
ARFF_KLASORU = os.path.join(tempfile.gettempdir(), "blm403_moa_arff")


def arff_yaz(akis: ortak.Akis, X_parcalar, yol: str):
    X = np.concatenate(X_parcalar)
    y = np.concatenate(akis.ikili_etiket)
    # Not: Bu MOA derlemesinin ArffLoader'ı başlıktaki BOŞ SATIRLARI işleyemiyor
    # (ArrayIndexOutOfBoundsException: length 0). Başlık boş satırsız yazılır.
    with open(yol, "w", encoding="ascii", newline="\n") as f:
        f.write(f"@RELATION cifar10cd_{akis.ad}\n")
        for j in range(X.shape[1]):
            f.write(f"@ATTRIBUTE f{j} NUMERIC\n")
        f.write("@ATTRIBUTE class {0,1}\n@DATA\n")
        np.savetxt(f, np.column_stack([X, y]), fmt=["%.5f"] * X.shape[1] + ["%d"], delimiter=",")


def moa_calistir(arff: str, dedektor: str, gecikme: int, n: int, tohum: int, sure_dk: float,
                 java_bellek: str):
    gorev = (
        "EvaluatePrequentialDelayedConceptDrift "
        f"-l (moa.classifiers.drift.DetectionConceptDriftMethodClassifier -l trees.HoeffdingTree -d {dedektor}) "
        f"-s (ArffFileStream -f {arff.replace(os.sep, '/')}) "
        "-e (BasicPartiallyLabeledConceptDriftPerformanceEvaluator) "
        f"-i {n} -f {ortak.PARCA} -k {gecikme} -p 1000 -m -z {tohum}"
    )
    komut = ["java", f"-Xmx{java_bellek}", "-javaagent:moa/lib/sizeofag-1.0.4.jar",
             "-cp", "moa/lib/*", "moa.DoTask", gorev]
    r = subprocess.run(komut, cwd=ortak.REPO_MELLO, capture_output=True, text=True,
                       timeout=sure_dk * 60)
    satirlar = [s for s in r.stdout.splitlines() if s.strip()]
    bas = next((i for i, s in enumerate(satirlar) if s.startswith("learning evaluation instances")), None)
    if r.returncode != 0 or bas is None:
        raise RuntimeError(f"MOA hata (kod {r.returncode}): {r.stderr.strip()[-800:]}")
    df = pd.read_csv(io.StringIO("\n".join(satirlar[bas:])))
    sayac = df["detected changes"].to_numpy()
    artis = np.diff(np.concatenate([[0.0], sayac]))
    ornek = df["learning evaluation instances"].to_numpy().astype(int)
    # Pencerede birden çok alarm olabilir; hepsi pencere sonuna yazılır (çözünürlük = 1 parça)
    return [int(o) - 1 for o, a in zip(ornek, artis) for _ in range(int(round(a)))]


def ilk_tespit(alarmlar, bas, max_delay):
    aday = [a for a in alarmlar if bas <= a <= bas + max_delay]
    return aday[0] if aday else None


def calistir(args):
    out = ortak.sonuc_klasoru()
    os.makedirs(ARFF_KLASORU, exist_ok=True)
    oz, et = ortak.oznitelik_ve_etiket()
    kosular, lead = [], []

    for tohum in range(args.tohum):
        for senaryo in args.senaryolar:
            akis = ortak.bizim_akis(senaryo, tohum, oz, et)
            # Bizim etiketsiz dedektörlerimiz (tam 512 boyut)
            bizim = {d: ortak.bizim_alarmlar(akis.pencereler, d, tohum, args.n_clusters)
                     for d in ortak.BIZIM_DEDEKTORLER}
            for d, alarm in bizim.items():
                m = ortak.degerlendir(alarm, akis, args.max_delay)
                m.update(senaryo=senaryo, dedektor=d, etiket="etiketsiz", gecikme=0, tohum=tohum)
                kosular.append(m)

            arff = os.path.join(ARFF_KLASORU, f"{senaryo}_t{tohum}_pca{args.boyut}.arff")
            arff_yaz(akis, ortak.pca_donustur(akis.pencereler, args.boyut, tohum), arff)

            for ad in args.dedektorler:
                for L in args.gecikmeler:
                    t0 = time.time()
                    try:
                        alarm = moa_calistir(arff, MOA_DEDEKTORLER[ad], L, akis.n, tohum,
                                             args.moa_sure_dk, args.java_bellek)
                        hata = ""
                    except (RuntimeError, subprocess.TimeoutExpired) as e:
                        alarm, hata = [], str(e)[:300]
                        ortak.log(f"   HATA {ad} L={L}: {hata}")
                    m = ortak.degerlendir(alarm, akis, args.max_delay)
                    m.update(senaryo=senaryo, dedektor=ad, etiket="gecikmeli", gecikme=L, tohum=tohum,
                             sure_sn=round(time.time() - t0, 1), hata=hata,
                             alarm_parcalari=" ".join(str(a // ortak.PARCA) for a in alarm))
                    kosular.append(m)
                    ortak.log(f"{senaryo:<8} t={tohum} {ad:<7} L={L:<5} tespit {round(m['episode_recall']*m['n_episodes'])}/4"
                              f"  MDT={m['mdt_parca']:.2f} parça  toplam alarm={m['toplam_alarm']}  ({m['sure_sn']} sn)")

                    # Lead time: her gerçek kayma için t_MOA - t_bizim (örnek)
                    for (bas, _) in akis.gercek:
                        t_moa = ilk_tespit(alarm, bas, args.max_delay)
                        for d, b_alarm in bizim.items():
                            t_biz = ilk_tespit(b_alarm, bas, args.max_delay)
                            lead.append(dict(senaryo=senaryo, tohum=tohum, kayma=bas // ortak.PARCA,
                                             moa=ad, gecikme=L, bizim=d, t_moa=t_moa, t_bizim=t_biz,
                                             lead_ornek=(t_moa - t_biz) if (t_moa is not None and t_biz is not None) else np.nan))
            pd.DataFrame(kosular).to_csv(os.path.join(out, "C_moa_kosular.csv"), index=False)  # ara kayıt

    kos = pd.DataFrame(kosular)
    kos.to_csv(os.path.join(out, "C_moa_kosular.csv"), index=False)
    oz_df = ortak.ozet_tablo(kos, ["senaryo", "etiket", "dedektor", "gecikme"],
                             ["episode_recall", "f1", "mdt_parca", "far", "toplam_alarm"])
    oz_df.to_csv(os.path.join(out, "C_moa_ozet.csv"))

    ld = pd.DataFrame(lead)
    ld["ikisi_de"] = ld.t_moa.notna() & ld.t_bizim.notna()
    ld["yalniz_bizim"] = ld.t_moa.isna() & ld.t_bizim.notna()
    ld["yalniz_moa"] = ld.t_moa.notna() & ld.t_bizim.isna()
    ld.to_csv(os.path.join(out, "C_lead_time_ham.csv"), index=False)
    lt = (ld.groupby(["senaryo", "bizim", "moa", "gecikme"])
          .agg(lead_parca_ort=("lead_ornek", lambda s: np.nanmean(s) / ortak.PARCA if s.notna().any() else np.nan),
               ikisi_de=("ikisi_de", "sum"), yalniz_bizim=("yalniz_bizim", "sum"),
               yalniz_moa=("yalniz_moa", "sum"), kayma_sayisi=("kayma", "size")).round(2))
    lt.to_csv(os.path.join(out, "C_lead_time.csv"))
    print("\n" + oz_df.to_string() + "\n\nLEAD TIME (pozitif = biz daha erken, parça)\n" + lt.to_string())
    _grafik(kos, args, os.path.join(out, "C_moa_grafik.png"))

    hatali = int((kos.get("hata", pd.Series(dtype=str)).fillna("") != "").sum())
    if hatali:
        ortak.log(f"UYARI: {hatali} MOA koşusu HATA verdi; bu satırlar geçersizdir (C_moa_kosular.csv 'hata' sütunu).")
        sys.exit(1)


def _grafik(kos, args, yol):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, eksen = plt.subplots(1, len(args.senaryolar), figsize=(6.5 * len(args.senaryolar), 4.2), sharey=True)
    eksen = np.atleast_1d(eksen)
    for ax, sen in zip(eksen, args.senaryolar):
        k = kos[kos.senaryo == sen]
        g = k[k.etiket == "gecikmeli"].groupby(["dedektor", "gecikme"]).episode_recall.mean().unstack(0)
        isaretler = "osD^vP*X"
        for i, ded in enumerate(g.columns):
            # Aynı değeri veren dedektörler üst üste binmesin: x'te küçük çarpımsal kayma
            kayma = 1 + 0.06 * (i - (len(g.columns) - 1) / 2)
            ax.plot(g.index * kayma, g[ded], marker=isaretler[i % len(isaretler)], ms=7, lw=1.0,
                    alpha=0.85, label=ded)
        for d, stil in zip(ortak.BIZIM_DEDEKTORLER, ["--", ":"]):
            v = k[(k.etiket == "etiketsiz") & (k.dedektor == d)].episode_recall.mean()
            ax.axhline(v, color="black", ls=stil, lw=1.6, label=f"bizim: {d} (etiketsiz)")
        ax.set_xscale("symlog", linthresh=400)
        ax.set_xticks(args.gecikmeler, [str(x) for x in args.gecikmeler])
        ax.set_title(f"{sen}: tespit oranı (max_delay={args.max_delay} örnek içinde)")
        ax.set_xlabel("Etiket gecikmesi L (örnek)")
        ax.grid(alpha=0.3)
    eksen[0].set_ylabel("Yakalanan kayma oranı")
    eksen[-1].legend(fontsize=7, loc="best")
    fig.tight_layout()
    fig.savefig(yol, dpi=140)
    ortak.log(f"Grafik: {yol}")


if __name__ == "__main__":
    p = ortak.ortak_argumanlar(argparse.ArgumentParser(description=__doc__,
                                                       formatter_class=argparse.RawDescriptionHelpFormatter))
    p.add_argument("--senaryolar", nargs="+", default=["prior", "concept"], choices=["prior", "concept"])
    p.add_argument("--dedektorler", nargs="+", default=list(MOA_DEDEKTORLER), choices=list(MOA_DEDEKTORLER))
    p.add_argument("--gecikmeler", nargs="+", type=int, default=[1, 500, 1000, 5000])
    p.add_argument("--boyut", type=int, default=32, help="ARFF için PCA boyutu")
    p.add_argument("--moa_sure_dk", type=float, default=10.0, help="Tek MOA koşusu için üst süre sınırı")
    p.add_argument("--java_bellek", default="2g", help="Java -Xmx (RAM 16 GB, 2g önerilir)")
    # Adil karşılaştırma: L=5000'de etiketler 10 parça sonra gelir. Kabul penceresi 5 parça
    # olsaydı gecikmeli dedektörler tanım gereği kaçırırdı. Pencere bir sonraki kaymaya
    # (20 parça = 10000 örnek) kadar açılır.
    p.set_defaults(max_delay=9500)
    calistir(p.parse_args())
