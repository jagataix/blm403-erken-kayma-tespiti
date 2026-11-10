"""
test_drift_engine.py
====================
Erken Kavram Kayması Motoru, Akış Üreteci ve DWM Birim Testleri
"""

import numpy as np
import pytest
import torch

from src.drift_engine import (
    EarlyDriftDetector,
    compute_mmd,
    compute_multivariate_wasserstein,
    mmd_permutation_test,
)
from src.ensemble_manager import DWMEnsemble
from src.stream_generator import CIFAR10StreamGenerator


# ---------------------------------------------------------------------- #
# MMD / Wasserstein
# ---------------------------------------------------------------------- #
def test_mmd_identical_distributions():
    rng = np.random.default_rng(42)
    X = rng.normal(0, 1, size=(100, 16))
    Y = rng.normal(0, 1, size=(100, 16))
    mmd_score = compute_mmd(X, Y, random_state=0)
    assert 0.0 <= mmd_score < 0.05


def test_mmd_shifted_distribution():
    rng = np.random.default_rng(42)
    X = rng.normal(0, 1, size=(100, 16))
    Y = rng.normal(3, 1, size=(100, 16))
    assert compute_mmd(X, Y, random_state=0) > 0.5


def test_mmd_is_reproducible_with_seed():
    """Aynı tohumla aynı sonuç (Monte Carlo tekrarlanabilirliği)."""
    rng = np.random.default_rng(1)
    X = rng.normal(size=(400, 8))
    Y = rng.normal(0.3, 1, size=(400, 8))
    assert compute_mmd(X, Y, random_state=7) == compute_mmd(X, Y, random_state=7)


def test_wasserstein_distance():
    rng = np.random.default_rng(42)
    X = rng.normal(0, 1, size=(100, 8))
    Y = rng.normal(2, 1, size=(100, 8))
    assert compute_multivariate_wasserstein(X, Y) > 1.0


def test_permutation_test_pvalues():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(150, 16))
    _, p_same = mmd_permutation_test(X, rng.normal(size=(150, 16)), random_state=0)
    _, p_shift = mmd_permutation_test(X, rng.normal(0.7, 1, size=(150, 16)), random_state=0)
    assert p_same > 0.05
    assert p_shift < 0.01


# ---------------------------------------------------------------------- #
# Erken uyarı motoru
# ---------------------------------------------------------------------- #
@pytest.mark.parametrize("decision,signal", [
    ("permutation", "cluster"), ("adwin", "cluster"), ("adwin", "similarity"),
])
def test_early_drift_detector_detects_shift(decision, signal):
    """Kararlı dönemde alarm vermemeli, kayma sonrası en geç 2 parçada alarm vermeli."""
    rng = np.random.default_rng(42)
    det = EarlyDriftDetector(
        reference_window=rng.normal(0, 1, size=(200, 16)),
        decision=decision, adwin_signal=signal, alpha=0.01, delta=0.002, random_state=0,
    )

    stable_alarms = [det.update(rng.normal(0, 1, size=(200, 16)))[1] for _ in range(10)]
    assert not any(stable_alarms), f"Kararlı dönemde yanlış alarm: {stable_alarms}"

    drift_alarms = [det.update(rng.normal(1.0, 1, size=(200, 16)))[1] for _ in range(2)]
    assert any(drift_alarms), "Kayma tespit edilemedi"


@pytest.mark.parametrize("signal", ["cluster", "similarity"])
def test_reference_reset_prevents_repeated_alarms(signal):
    """Alarm sonrası referans yenilenince yeni rejimde sürekli alarm olmamalı."""
    rng = np.random.default_rng(3)
    det = EarlyDriftDetector(rng.normal(size=(200, 16)), decision="adwin",
                             adwin_signal=signal, random_state=0)
    for _ in range(5):
        det.update(rng.normal(size=(200, 16)))
    alarms = [det.update(rng.normal(1.0, 1, size=(200, 16)))[1] for _ in range(10)]
    assert sum(alarms) == 1, f"Beklenen tek alarm, alınan: {alarms}"


def test_cluster_adwin_detects_class_prior_shift_without_mean_shift():
    """
    CIFAR-10-CD 'prior' senaryosunun sentetik karşılığı: 5 ayrık küme, kümelerin
    oranı değişir (0.2'şer -> biri 0.6). Örnek başına benzerlik zayıf kalsa da
    küme-üyeliği ADWIN'i bu kaymayı yakalamalı.
    """
    rng = np.random.default_rng(0)
    centers = rng.normal(0, 4, size=(5, 32))

    def chunk(p):
        lab = rng.choice(5, size=300, p=p)
        return centers[lab] + rng.normal(size=(300, 32))

    uniform, skewed = [0.2] * 5, [0.6, 0.1, 0.1, 0.1, 0.1]
    det = EarlyDriftDetector(chunk(uniform), decision="adwin", adwin_signal="cluster",
                             n_clusters=5, random_state=0)
    assert not any(det.update(chunk(uniform))[1] for _ in range(10))
    assert any(det.update(chunk(skewed))[1] for _ in range(2))


# ---------------------------------------------------------------------- #
# Akış üreteci (sahte veriyle, CIFAR indirmeden)
# ---------------------------------------------------------------------- #
def _fake_data(n_per_class=300):
    labels = np.repeat(np.arange(10), n_per_class)
    images = torch.zeros(len(labels), 3, 4, 4)
    return images, labels


def _class_hist(chunk):
    return np.bincount(chunk["multiclass_labels"], minlength=10)


def test_concept_scenario_keeps_px_constant():
    """'concept' senaryosunda sınıf dağılımı (P(X)) her parçada aynı kalmalı."""
    gen = CIFAR10StreamGenerator(num_chunks=10, chunk_size=100, drift_points=[5],
                                 scenario="concept", data=_fake_data())
    hists = [_class_hist(c) for c in gen.stream()]
    assert all((h == 10).all() for h in hists)
    assert gen.get_drift_ground_truth() == [5]


def test_prior_scenario_shifts_px_at_drift():
    """'prior' senaryosunda kayma anında sınıf dağılımı değişmeli."""
    gen = CIFAR10StreamGenerator(num_chunks=10, chunk_size=100, drift_points=[5],
                                 scenario="prior", positive_share=0.6, data=_fake_data())
    chunks = list(gen.stream())
    hists = [_class_hist(c) for c in chunks]
    assert all(h.sum() == 100 for h in hists)
    assert (hists[0] == hists[4]).all()
    assert not (hists[4] == hists[5]).all()
    assert np.isclose(np.mean(chunks[0]["binary_labels"]), 0.6)


# ---------------------------------------------------------------------- #
# DWM
# ---------------------------------------------------------------------- #
def test_dwm_adapts_after_concept_flip():
    rng = np.random.default_rng(0)
    ens = DWMEnsemble(beta=0.5)
    X1 = rng.normal(size=(300, 5)); ens.add_expert(X1, (X1[:, 0] > 0).astype(int))
    X2 = rng.normal(size=(300, 5)); y2 = (X2[:, 0] < 0).astype(int)
    ens.add_expert(X2, y2)
    ens.update_weights(X2, y2)
    assert np.mean(ens.predict(X2) == y2) > 0.9
    assert len(ens.experts) == 1  # eski kavramın uzmanı budanmalı


def test_dwm_single_class_batch_does_not_crash():
    ens = DWMEnsemble()
    X = np.random.default_rng(0).normal(size=(20, 3))
    ens.add_expert(X, np.ones(20, dtype=int))
    assert (ens.predict(X) == 1).all()
