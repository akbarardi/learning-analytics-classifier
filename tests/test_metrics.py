import numpy as np
import pandas as pd
import pytest

import common
from conftest import ROOT
from evaluation import measure


@pytest.mark.parametrize("actual,predicted", [
    ("1100011", "1001111"), ("1110", "0000"), ("000", "111"), ("000", "000")
])
def test_metric01_independent_counts_and_zero_division(actual, predicted):
    def decode(bits):
        return ["Lulus" if bit == "1" else "Tidak Lulus" for bit in bits]
    actual, predicted = decode(actual), decode(predicted)
    expected = measure(actual, predicted)
    results = common.compute_metrics(actual, predicted)
    for metric in ["accuracy", "precision", "recall"]:
        assert results[metric] == pytest.approx(expected[metric])
    np.testing.assert_array_equal(results["confusion_matrix"],
                                  [[expected["tp"], expected["fn"]], [expected["fp"], expected["tn"]]])


@pytest.mark.full
def test_metric02_all_experiment_values_and_ranking(evaluation):
    results, work = evaluation
    tables = []
    for base in [ROOT, work]:
        table = pd.read_csv(base / "results/comparison.csv")
        table.index = table.model + "_" + table.rasio.str.split(":").str[0]
        assert table.index.is_unique and sorted(table.index) == sorted(results.index)
        assert table.test_accuracy.idxmax() == results.test_accuracy.idxmax() == "dt_90"
        tables.append(table.sort_index())
    differences = tables[0].compare(tables[1])
    assert differences.empty, differences.to_string()


@pytest.mark.full
def test_metric03_saved_models_match_published_results(evaluation):
    results, _ = evaluation
    table = pd.read_csv(ROOT / "results/comparison.csv")
    table.index = table.model + "_" + table.rasio.str.split(":").str[0]
    for column in ["train_accuracy", "test_accuracy", "test_precision", "test_recall"]:
        np.testing.assert_allclose(table.loc[results.index, column], results[f"saved_{column}"].round(4),
                                   rtol=0, atol=1e-10)
    assert table.test_accuracy.idxmax() == results.saved_test_accuracy.idxmax()


@pytest.mark.full
def test_metric04_fresh_output_matches_independent_values(evaluation):
    results, work = evaluation
    fresh = pd.read_csv(work / "results/comparison.csv")
    fresh.index = fresh.model + "_" + fresh.rasio.str.split(":").str[0]
    for metric in ["train_accuracy", "test_accuracy", "test_precision", "test_recall"]:
        assert fresh.loc[results.index, metric].equals(results[metric].round(4))
    assert fresh.test_accuracy.idxmax() == results.test_accuracy.idxmax() == "dt_90"
