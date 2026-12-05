"""
Hafta 11 — hocanın sunucularda koştuğu S1–S6 sonuçlarının bağımsız doğrulaması
============================================================================
Girdi: results/hoca_sunucu/{hoca_30tohum,hoca_online} (hocanın gönderdiği Hafta-11/dokumanlar/sonuclar kopyası)
Kontroller: satır/tohum sayıları, özet sayıların ham koşulardan yeniden hesaplanması, %95 güven aralıkları,
ve bizim dedektörlerin sunucudaki alarmlarının yerel 30 tohumluk koşuyla (results/week09) birebir aynılığı.
Çalıştırma (kod/ içinde): .venv\\Scripts\\python.exe scripts\\dogrula_hoca_sonuclari.py
"""
import json
import os

import numpy as np
import pandas as pd
from scipy import stats

KOD = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
S = os.path.join(KOD, "results", "hoca_sunucu")   # kopya: Hafta-11/dokumanlar/sonuclar
H30, ONL = os.path.join(S, "hoca_30tohum"), os.path.join(S, "hoca_online")


def ga(x):
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    if len(x) < 2:
        return np.nan, np.nan, np.nan, len(x)
    h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return x.mean(), x.mean() - h, x.mean() + h, len(x)


print("=" * 90, "\nS1 — Test C (MOA) lead time, prior, MMD-permütasyon")
k = pd.read_csv(os.path.join(H30, "C_moa_kosular.csv"))
print("koşu satırı:", len(k), "| tohum:", k.tohum.nunique(), "| senaryo:", sorted(k.senaryo.unique()))
ham = pd.read_csv(os.path.join(H30, "C_lead_time_ham.csv"))
print("lead_time_ham sütunları:", list(ham.columns))
lc = [c for c in ham.columns if "lead" in c][0]
for L in sorted(ham.gecikme.unique()):
    alt = ham[(ham.senaryo == "prior") & (ham.bizim == "MMD-permutasyon") & (ham.gecikme == L)]
    sat = []
    for moa, g in alt.groupby("moa"):
        m, lo, hi, n = ga(g[lc])
        sat.append(f"{moa} {m:+.2f} [{lo:+.2f},{hi:+.2f}] n={n}")
    print(f"  L={L}: " + " | ".join(sat))
for bz in ["MMD-ADWIN-bolge"]:
    alt = ham[(ham.senaryo == "prior") & (ham.bizim == bz) & (ham.gecikme == 5000)]
    print(f"  {bz} L=5000: " + " | ".join(f"{m} {g[lc].mean():+.2f}" for m, g in alt.groupby("moa")))
oz = pd.read_csv(os.path.join(H30, "C_moa_ozet.csv"), header=[0, 1], index_col=[0, 1, 2, 3])
print("  concept, etiketsiz F1:", oz.xs("concept").xs("etiketsiz")[("f1", "mean")].round(3).to_dict())

print("=" * 90, "\nS2 — Dış rakipler, 5 akış ortalaması F1 (koşulardan yeniden hesap)")
tablo = []
for f, test in [("E_alibi_kosular.csv", "E"), ("F_frouros_kosular.csv", "F"), ("G_menelaus_kosular.csv", "G"),
                ("H_d3_kosular.csv", "H")]:
    d = pd.read_csv(os.path.join(H30, f))
    print(f"  {test}: {len(d)} satır, tohum {d.tohum.nunique()}, akış {d.akis.nunique()}, dedektör {d.dedektor.nunique()}")
    for ded, g in d.groupby("dedektor"):
        if ded.startswith("BİZİM") and test != "E":
            continue
        akis_f1 = g.groupby("akis").f1.mean()
        tablo.append((ded, test, akis_f1.mean(), g.far.mean(), akis_f1.round(2).to_dict()))
for ded, test, f1, far, ak in sorted(tablo, key=lambda x: -x[2]):
    print(f"  {f1:.3f}  FAR {far:.3f}  [{test}] {ded}  {ak}")

print("=" * 90, "\nTekrarlanabilirlik — bizim dedektörler: sunucu önbelleği vs yerel 30 tohum (results/week09)")
onb = json.load(open(os.path.join(H30, "_bizim_onbellek.json"), encoding="utf-8"))
yerel = pd.read_csv(os.path.join(KOD, "results", "week09", "tekrar_kosular.csv"))
yerel = yerel[(yerel.K == 10) & (yerel.gamma_scale == 1.0)]
ayni = farkli = 0
ornek = []
for r in yerel.itertuples():
    a = onb.get(f"{r.akis}|{r.tohum}|{r.dedektor}|k10")
    if a is None:
        continue
    y = [int(v) for v in str(r.alarmlar).split()] if isinstance(r.alarmlar, str) else []
    if a["alarmlar"] == y:
        ayni += 1
    else:
        farkli += 1
        if len(ornek) < 4:
            ornek.append((r.akis, r.tohum, r.dedektor, y[:6], a["alarmlar"][:6]))
print(f"  karşılaştırılan {ayni + farkli}: birebir aynı {ayni}, farklı {farkli}")
for o in ornek:
    print("   fark:", o)

print("=" * 90, "\nS3 — Ham piksel ablasyonu (week07, 30 tohum)")
w = pd.read_csv(os.path.join(H30, "week07", "week07_drift_runs.csv"))
print("  satır", len(w), "| tohum", w[[c for c in w.columns if "seed" in c.lower() or "tohum" in c.lower()][0]].nunique(),
      "| sütunlar:", list(w.columns)[:12])
print(pd.read_csv(os.path.join(H30, "week07", "week07_drift_summary.csv")).to_string(index=False)[:2500])

print("=" * 90, "\nS4 — Failing Loudly (100 tekrar)")
i = pd.read_csv(os.path.join(H30, "I_fl_kosular.csv"))
print("  satır", len(i), "| tekrar", i.tekrar.nunique(), "| kayma", i.kayma.nunique())
i["aile"] = i.kayma.str.extract(r"^(rand|gn|img|ko|cifar10\.1)")[0]
p = i[i.n == 1000].groupby(["aile", "dedektor"]).tespit.mean().unstack().round(3)
print(p.to_string())
r = i[i.kayma == "rand"].groupby(["dedektor", "n"]).tespit.mean().unstack().round(3)
print("  rand (yanlış alarm) n'e göre:\n" + r.to_string())

print("=" * 90, "\nS5 — PUDD 100 bölüm")
pk = pd.read_csv(os.path.join(H30, "pudd", "pudd_kosular.csv"))
print("  bölüm:", pk.bolum_tohum.nunique())
print(pk.groupby("dedektor")[["episode_recall", "f1", "mdt_parca", "far", "toplam_alarm", "ort_dogruluk"]].mean().round(3).to_string())

print("=" * 90, "\nS6 — Çevrimiçi MMD (10 tohum, 5 akış)")
o = pd.read_csv(os.path.join(ONL, "E_alibi_kosular.csv"))
print("  satır", len(o), "| sütunlar:", list(o.columns))
on = o[o.dedektor.str.contains("Online")]
print(on.groupby("akis")[["episode_recall", "f1", "mdt_parca", "far", "toplam_alarm", "sure_s"]].mean().round(3).to_string())
if "tamamlandi" in o.columns:
    print("  tamamlanmayan:", o[o.tamamlandi == False][["akis", "tohum", "dedektor"]].to_string(index=False))
print("  karşılaştırma (aynı 10 tohum), 5 akış ort. F1:")
print(o.groupby(["dedektor", "akis"]).f1.mean().unstack().assign(ort=lambda x: x.mean(axis=1)).round(3).to_string())
