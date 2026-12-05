"""İzleme paneli çekirdeği: veri varsa 25 parçalık kısa bir akışta beklenen davranış."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "panel"))
import cekirdek as k  # noqa: E402

veri_yok = pytest.mark.skipif(not k.veri_var_mi(), reason="ResNet-18 gömmeleri / CIFAR-10 yok")


@pytest.fixture(scope="module")
def veri():
    X, y, _, _ = k.veri_yukle()
    return X, y


@veri_yok
def test_prior_kaymayi_etiketsiz_yakalar(veri):
    iz = k.Izleyici(*veri, senaryo="prior", tohum=0, gecikme=5000)
    for _ in range(25):
        r = iz.adim()
    assert iz.c == 25 and len(iz.kayit) == 25
    assert iz.alarmlar["MMD-permütasyon"], "prior'da parça 20 kayması yakalanmalı"
    ilk = iz.ozet()["MMD-permütasyon"][0]
    assert ilk is not None and ilk <= 2.0
    assert not iz.alarmlar["DDM (etiketli)"], "L=5000'de DDM 25. parçaya kadar alarm veremez"
    assert abs(r["oran_ref"].sum() - 1) < 1e-9 and abs(r["oran_guncel"].sum() - 1) < 1e-9


@veri_yok
def test_concept_etiketsiz_kor(veri):
    iz = k.Izleyici(*veri, senaryo="concept", tohum=0, gecikme=1)
    for _ in range(25):
        iz.adim()
    assert not iz.alarmlar["MMD-permütasyon"]
