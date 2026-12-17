import math
import shutil
import subprocess
import sys

import pandas as pd
import pytest

from conftest import KEY, RATIOS, ROOT


@pytest.mark.parametrize("ratio", RATIOS)
def test_split01_partition_and_stratification(dataset, splits, ratio):
    train, test = splits[ratio]
    assert len(test) == math.ceil(len(dataset) * (100-ratio) / 100)
    assert len(train) == len(dataset) - len(test)
    assert train.merge(test, on=KEY).empty
    combined = pd.concat([train, test]).set_index(KEY).sort_index()
    pd.testing.assert_frame_equal(combined, dataset.set_index(KEY).sort_index(), check_exact=True)
    expected = dataset.final_result.value_counts(normalize=True) * len(test)
    assert (test.final_result.value_counts() - expected).abs().le(1).all()
    overlap = set(train.id_student) & set(test.id_student)
    print("Repeated students:", len(overlap), "test records:", test.id_student.isin(overlap).sum())


@pytest.mark.full
def test_split02_replay_seeded_script(tmp_path, splits):
    for name in ["split.py", "oulad_final.csv"]:
        shutil.copy(ROOT / name, tmp_path)
    subprocess.run([sys.executable, "split.py"], cwd=tmp_path, check=True)
    for ratio, pair in splits.items():
        for name, expected in zip([f"train_{ratio}", f"test_{100-ratio}"], pair):
            actual = pd.read_csv(tmp_path / f"splits/{name}.csv")
            pd.testing.assert_frame_equal(expected, actual, check_exact=True)
