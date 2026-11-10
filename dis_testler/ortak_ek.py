"""
ortak_ek.py
===========
Hafta 8 ek dış testlerinin (E–I) ortak altyapısı. `ortak.py`'yi (Hafta 7) olduğu gibi kullanır,
üstüne şunları ekler:

- Akış listesi: bizim prior/concept + OWDSG ani/yumuşak/yeni sınıf (Test A ile aynı üreteçler)
- Parça bazlı rakip dedektörleri bizim protokolümüzle koşturan ortak döngü
  (referans = parça 0; alarm olursa referans o parçayla yenilenir; alarm zamanı = parçanın son örneği)
- Bizim iki dedektörümüzün sonuçları için disk önbelleği (her testte yeniden hesaplanmasın)
- D3 (Gözüaçık ve ark., 2019) kodunun repodan DEĞİŞTİRİLMEDEN, yalnızca ilgili tanımlar
  okunarak yüklenmesi

Bu testler AYRI bir sanal ortamda koşar (alibi-detect numpy<2 istiyor, ana .venv numpy 2.x):
    C:\\Users\\cagat\\.venvs\\blm403_ek\\Scripts\\python.exe
"""

from __future__ import annotations

import ast
import json
import os
import sys
import time
from typing import Callable, Dict, List, Sequence

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import ortak  # noqa: E402

REPO_ALIBI = os.path.join(ortak.REPOLAR, "alibi-detect")
REPO_FROUROS = os.path.join(ortak.REPOLAR, "frouros")
REPO_MENELAUS = os.path.join(ortak.REPOLAR, "menelaus")
REPO_D3 = os.path.join(ortak.REPOLAR, "d3-discriminative-drift-detector-concept-drift")
REPO_FL = os.path.join(ortak.REPOLAR, "failing-loudly")
REPO_C101 = os.path.join(ortak.REPOLAR, "CIFAR-10.1")

AKISLAR = ("prior", "concept", "owdsg_ani", "owdsg_yumusak", "owdsg_yeni_sinif")
ALFA = 0.01                     # bizim permütasyon testimizle aynı anlamlılık düzeyi
B_PERM = 200                    # bizim permütasyon sayımızla aynı
_ONBELLEK = os.path.join(ortak.SONUC, "_bizim_onbellek.json")


def akis_uret(ad: str, tohum: int, X: np.ndarray, y: np.ndarray) -> "ortak.Akis":
    if ad in ("prior", "concept"):
        return ortak.bizim_akis(ad, tohum, X, y)
    return ortak.owdsg_akis(ad, tohum, X, y)


def akislari_hazirla(adlar: Sequence[str], tohum_sayisi: int):
    """{(akış, tohum): Akis} — tüm testlerde aynı akışlar."""
    X, y = ortak.oznitelik_ve_etiket()
    return {(a, t): akis_uret(a, t, X, y) for a in adlar for t in range(tohum_sayisi)}


# ---------------------------------------------------------------------- #
# Parça bazlı rakipler için ortak döngü
# ---------------------------------------------------------------------- #
def parca_bazli_alarmlar(pencereler: Sequence[np.ndarray],
                         kur: Callable[[np.ndarray], Callable[[np.ndarray], bool]]) -> List[int]:
    """
    kur(referans) -> test(parca) -> bool.
    Bizim permütasyon testimizle AYNI protokol: referans parça 0, alarm sonrası referans yenilenir,
    alarm zamanı parçanın son örneği.
    """
    parca = len(pencereler[0])
    test = kur(pencereler[0])
    alarmlar = []
    for c in range(1, len(pencereler)):
        if test(pencereler[c]):
            alarmlar.append(c * parca + parca - 1)
            test = kur(pencereler[c])
    return alarmlar


def ornek_bazli_alarmlar(pencereler: Sequence[np.ndarray], guncelle: Callable[[np.ndarray], bool]) -> List[int]:
    """Örnek örnek çalışan dedektörler için: guncelle(x) -> alarm mı."""
    X = np.concatenate(pencereler)
    return [i for i, x in enumerate(X) if guncelle(x)]


# ---------------------------------------------------------------------- #
# Bizim dedektörlerimiz (önbellekli)
# ---------------------------------------------------------------------- #
ANA_PYTHON = os.path.join(ortak.KOD, ".venv", "Scripts", "python.exe")
ANA_RIVER = "0.26.1"


def _bellek_oku() -> Dict:
    try:
        with open(_ONBELLEK, encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def _anahtar(akis_adi, tohum, ded, n_clusters):
    return f"{akis_adi}|{tohum}|{ded}|k{n_clusters}"


def onbellegi_doldur(akis_adlari: Sequence[str], tohumlar: Sequence[int], n_clusters: int = 10):
    """ANA ortamda çağrılır: eksik (akış, tohum, dedektör) sonuçlarını hesaplar ve yazar."""
    import river
    assert river.__version__ == ANA_RIVER, f"river {river.__version__}: bu işlev ana .venv'de çalışmalı"
    bellek = _bellek_oku()
    X = y = None
    for a in akis_adlari:
        for t in tohumlar:
            eksik = [d for d in ortak.BIZIM_DEDEKTORLER if _anahtar(a, t, d, n_clusters) not in bellek]
            if not eksik:
                continue
            if X is None:
                X, y = ortak.oznitelik_ve_etiket()
            akis = akis_uret(a, t, X, y)
            for d in eksik:
                bas = time.time()
                al = ortak.bizim_alarmlar(akis.pencereler, d, t, n_clusters=n_clusters)
                bellek[_anahtar(a, t, d, n_clusters)] = {"alarmlar": [int(v) for v in al],
                                                          "sure_s": time.time() - bas, "river": ANA_RIVER}
                ortak.log(f"   önbellek: {a} t={t} {d} -> {len(al)} alarm")
            os.makedirs(os.path.dirname(_ONBELLEK), exist_ok=True)
            with open(_ONBELLEK, "w", encoding="utf-8") as f:
                json.dump(bellek, f)


def bizim_sonuclar(akis: "ortak.Akis", akis_adi: str, tohum: int, max_delay: int,
                   n_clusters: int = 10) -> List[Dict]:
    """Bizim iki dedektörümüz (ana ortamda hesaplanıp önbellekten okunur)."""
    bellek = _bellek_oku()
    if any(_anahtar(akis_adi, tohum, d, n_clusters) not in bellek for d in ortak.BIZIM_DEDEKTORLER):
        import subprocess
        komut = [ANA_PYTHON, "-u", os.path.join(os.path.dirname(__file__), "bizim_onbellek.py"),
                 "--akislar", akis_adi, "--tohumlar", str(tohum), "--n_clusters", str(n_clusters)]
        subprocess.run(komut, check=True, cwd=ortak.KOD, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        bellek = _bellek_oku()
    satirlar = []
    for ded in ortak.BIZIM_DEDEKTORLER:
        k = bellek[_anahtar(akis_adi, tohum, ded, n_clusters)]
        m = ortak.degerlendir(k["alarmlar"], akis, max_delay)
        satirlar.append(dict(akis=akis_adi, tohum=tohum, dedektor=f"BİZİM {ded}", aile="bizim",
                             sure_s=round(k["sure_s"], 2), **m))
    return satirlar


# ---------------------------------------------------------------------- #
# D3 — repodaki D3.py'den yalnızca drift_detector() ve D3 sınıfı okunur
# ---------------------------------------------------------------------- #
def d3_modulu(auc_esigi: float):
    """
    repolar/d3-.../D3.py dosyası içe aktarılınca komut satırı deneyini başlatır ve kurulamayan
    scikit-multiflow'u ister. Bu yüzden dosya AST ile okunur ve yalnızca `drift_detector`
    fonksiyonu ile `D3` sınıfı (ve pandas/numpy/sklearn importları) çalıştırılır. Kod değiştirilmez.

    Not: Repodaki D3.driftCheck eşiği `self.auc` yerine global `auc` değişkeninden okur
    (orijinal betikte komut satırından gelir). Aynı davranış için global `auc` tanımlanır.
    """
    yol = os.path.join(REPO_D3, "D3.py")
    agac = ast.parse(open(yol, encoding="utf-8").read())
    secilen = []
    for dugum in agac.body:
        if isinstance(dugum, (ast.Import, ast.ImportFrom)):
            modul = dugum.module if isinstance(dugum, ast.ImportFrom) else dugum.names[0].name
            if modul and modul.split(".")[0] in ("pandas", "numpy", "sklearn", "time", "sys"):
                secilen.append(dugum)
        elif isinstance(dugum, ast.FunctionDef) and dugum.name == "drift_detector":
            secilen.append(dugum)
        elif isinstance(dugum, ast.ClassDef) and dugum.name == "D3":
            secilen.append(dugum)
    ad_alani = {"__name__": "d3_repo", "auc": auc_esigi}
    exec(compile(ast.Module(body=secilen, type_ignores=[]), yol, "exec"), ad_alani)
    assert "D3" in ad_alani and "drift_detector" in ad_alani, "D3.py beklenen tanımları içermiyor"
    return ad_alani


def kaydet(df, ad: str, gruplar=("akis", "dedektor")):
    """Koşu ve özet CSV'lerini yazar; özeti döndürür."""
    klasor = ortak.sonuc_klasoru()
    df.to_csv(os.path.join(klasor, f"{ad}_kosular.csv"), index=False)
    ozet = ortak.ozet_tablo(df, list(gruplar), ["episode_recall", "f1", "mdt_parca", "far", "toplam_alarm", "sure_s"])
    ozet.to_csv(os.path.join(klasor, f"{ad}_ozet.csv"))
    return ozet


def ortak_argumanlar(p):
    ortak.ortak_argumanlar(p)
    p.add_argument("--akislar", nargs="+", default=list(AKISLAR), choices=list(AKISLAR))
    return p
